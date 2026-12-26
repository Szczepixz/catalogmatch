"""Import an offline operator decision into a local SQLite register."""
import argparse
import json
import math
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from alaska_monitor import invalid_constant, unique_keys
from operator_review import comparison


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _finite_float(token):
    # A numeric literal such as 1e999 bypasses the JSON constant hook.
    value = float(token)
    require(math.isfinite(value), "Invalid JSON number")
    return value


def parse_json(payload):
    """Apply the same JSON checks before import and during batch export."""
    return json.loads(payload, object_pairs_hook=unique_keys, parse_constant=invalid_constant,
                      parse_float=_finite_float)


def validate(decision, packet):
    require(decision["format"] == "catalogmatch-decision-v1", "Unsupported decision format")
    require(decision["packet"] == packet["version"], "Packet mismatch")
    case = packet["cases"][decision["query"]]
    catalog = case["catalog"]
    if "catalog_ids" in case or "catalog_ids" in decision:
        require(decision.get("catalog_ids") == case.get("catalog_ids"), "Catalog ID mismatch")
    refs = decision["references"]
    require(isinstance(refs, list) and len(set(refs)) == len(refs)
            and set(refs) <= catalog.keys(), "Invalid selected references")
    require(decision["action"] == ("match" if refs else "unresolved"), "Inconsistent action")
    inspected = decision["inspected"]
    require(inspected in catalog and isinstance(decision["reason"], str)
            and decision["reason"].strip(), "Missing inspected reference or rationale")
    evidence = decision["evidence"]
    required = refs or [inspected]
    require(set(required) <= evidence.keys(), "Missing decision evidence")
    for letter, entry in evidence.items():
        reference = catalog[letter]
        if "match" in entry:
            require(entry["match"] is (letter in refs), "Inconsistent evidence selection")
        for side, record in (("left", case["offer"]), ("right", reference)):
            fields = entry[side]
            require(isinstance(fields, list) and set(fields) <= record.keys()
                    and (fields or letter not in required), "Invalid evidence fields")
            require(all(isinstance(record[field], str) and record[field].strip() for field in fields),
                    "Blank or invalid evidence value")
    if "comparisons" in decision:
        expected = {
            letter: comparison(case["offer"], catalog[letter]) for letter in {*refs, inspected}
        }
        require(decision["comparisons"] == expected, "Comparison differs from packet")


def import_decision(export, form, database):
    html = form.read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
    require(match, "Missing operator packet")
    decision = parse_json(export.read_bytes())
    validate(decision, parse_json(match[1]))
    payload = json.dumps(decision, ensure_ascii=False, sort_keys=True, allow_nan=False)
    identity = (decision["packet"], decision["query"])
    with closing(sqlite3.connect(database)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS operator_decisions (
            packet TEXT NOT NULL, query_id TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY (packet, query_id))""")
        inserted = connection.execute(
            "INSERT INTO operator_decisions VALUES (?, ?, ?) ON CONFLICT(packet, query_id) DO NOTHING",
            (*identity, payload))
        if inserted.rowcount:
            return "Imported"
        previous, = connection.execute(
            "SELECT payload FROM operator_decisions WHERE packet=? AND query_id=?", identity).fetchone()
        require(previous == payload, "A different decision already exists for this query")
        return "Already imported"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("export", "form", "database"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        print(import_decision(args.export, args.form, args.database))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Import failed: {error}\n")
