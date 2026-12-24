"""Prepare an offline monitor review form or export registered decisions."""

import argparse
from contextlib import closing
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3

from alaska_monitor import invalid_constant, unique_keys
from deterministic_baseline import project
from operator_decision_import import validate
from operator_review import render_form
from title_review_shortlist import suggest_for_review


PRODUCT_FIELDS = {
    "title": "<page title>",
    "manufacturer": "manufacturer",
    "model": "model name",
    "part_number": "manufacturer part number",
    "condition": "condition",
    "response_time": "response time",
    "description": "description",
}
QUOTED_CELL = re.compile(r'(?:^|,)"(?:[^"]|"")*"')


def _records(payload, role):
    # Defer reporting undecodable bytes until we know the logical CSV record.
    text = payload.decode("utf-8-sig", errors="surrogateescape")
    stream = io.StringIO(text, newline="")
    reader = csv.reader(stream, strict=True)
    number = 1
    while True:
        location = f"{role} record {number}"
        start = stream.tell()
        try:
            row = next(reader, None)
        except csv.Error as error:
            raise ValueError(f"{location}: {error}") from None
        if row is None:
            return
        raw = text[start:stream.tell()]
        if re.search(r"[\udc80-\udcff]", raw):
            raise ValueError(f"{location}: invalid UTF-8")
        if "\0" in raw:
            raise ValueError(f"{location}: NUL character")
        if raw.endswith("\r"):
            raise ValueError(f"{location}: expected LF or CRLF")
        # csv.reader accepts literal quotes in unquoted cells even in strict mode.
        if '"' in QUOTED_CELL.sub("", raw):
            raise ValueError(f"{location}: quote in unquoted field")
        yield row
        number += 1


def _read_table(path, role, id_field):
    try:
        payload = Path(path).read_bytes()
    except OSError as error:
        raise OSError(f"{role}: {error.strerror}") from None
    rows = _records(payload, role)
    header = [id_field, *PRODUCT_FIELDS]
    if next(rows, None) != header:
        raise ValueError(f"{role} record 1: expected header {','.join(header)}")

    products = {}
    for number, row in enumerate(rows, start=2):
        location = f"{role} record {number}"
        if len(row) != len(header):
            raise ValueError(f"{location}: expected {len(header)} fields, got {len(row)}")
        key, *values = row
        if not key or key != key.strip() or re.search(r"[\x00-\x1f\x7f-\x9f]", key):
            raise ValueError(f"{location}: invalid {id_field}")
        if key in products:
            raise ValueError(f"{location}: duplicate {id_field}")
        if not any(value.strip() for value in values):
            raise ValueError(f"{location}: missing product evidence")
        products[key] = dict(zip(PRODUCT_FIELDS.values(), values, strict=True))
    if not products:
        raise ValueError(f"{role} record 2: expected at least one product")
    return products, hashlib.sha256(payload).hexdigest()


def build_packet(offers_path, catalog_path):
    """Validate both snapshots and return the packet consumed by the operator form."""
    offers, offers_hash = _read_table(offers_path, "offers", "offer_id")
    references, catalog_hash = _read_table(catalog_path, "catalog", "catalog_id")
    fingerprint = hashlib.sha256(f"{offers_hash}:{catalog_hash}".encode("ascii")).hexdigest()
    catalog_ids = {f"R{i}": key for i, key in enumerate(references, start=1)}
    catalog = {alias: references[key] for alias, key in catalog_ids.items()}
    features = {alias: project(record) for alias, record in catalog.items()}
    cases = {
        key: {
            "offer": offer,
            "catalog": catalog,
            "catalog_ids": catalog_ids,
            "suggestions": suggest_for_review(project(offer), features),
        }
        for key, offer in offers.items()
    }
    # JavaScript enumerates integer-like object keys in numeric order.
    return {"version": "monitor-batch-v1-" + fingerprint, "query_order": list(cases), "cases": cases}


def _read_decisions(packet, database):
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    decisions = {}
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        rows = connection.execute(
            "SELECT query_id, payload FROM operator_decisions WHERE packet = ?",
            (packet["version"],),
        )
        for query, payload in rows:
            if query not in packet["cases"] or query in decisions:
                raise ValueError("Unknown or duplicate offer in the register")
            try:
                decision = json.loads(payload, object_pairs_hook=unique_keys,
                                      parse_constant=invalid_constant)
                if decision["query"] != query:
                    raise ValueError("Decision key mismatch")
                validate(decision, packet)
            except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
                raise ValueError("Stored decision is invalid for this batch") from None
            decisions[query] = decision
    if not decisions:
        raise ValueError("No imported decisions for these CSV files")
    return decisions


def build_results(packet, database):
    """Keep offer and catalog order independent of the order of operator actions."""
    decisions = _read_decisions(packet, database)
    results = []
    for query in packet["query_order"]:
        decision = decisions.get(query)
        row = {"offer_id": query, "status": "pending", "catalog_ids": [], "reason": None}
        if decision is not None:
            selected = set(decision["references"])
            ids = packet["cases"][query]["catalog_ids"]
            row["status"] = decision["action"]
            row["catalog_ids"] = [key for alias, key in ids.items() if alias in selected]
            row["reason"] = decision["reason"]
        results.append(row)
    return {"format": "catalogmatch-results-v1", "packet": packet["version"], "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="Build a self-contained HTML review form")
    export = commands.add_parser("export", help="Export all offers and their review status as JSON")
    for command in (prepare, export):
        command.add_argument("offers", type=Path, help="Supplier offers CSV")
        command.add_argument("catalog", type=Path, help="Reference catalog CSV")
    prepare.add_argument("output", type=Path, help="New HTML file in an existing directory")
    export.add_argument("database", type=Path, help="Existing SQLite decision register")
    export.add_argument("output", type=Path, help="New JSON file in an existing directory")
    args = parser.parse_args()
    try:
        packet = build_packet(args.offers, args.catalog)
        if args.command == "prepare":
            content = render_form(packet)
        else:
            results = build_results(packet, args.database)
            content = json.dumps(results, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        data = content.encode("utf-8")
        with args.output.open("xb") as output:
            output.write(data)
    except FileExistsError:
        parser.exit(1, "Output already exists. Choose a new path.\n")
    except (ValueError, OSError, sqlite3.Error) as error:
        action = "Preparation" if args.command == "prepare" else "Export"
        parser.exit(1, f"{action} failed: {error}\n")


if __name__ == "__main__":
    main()
