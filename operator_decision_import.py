"""Import an offline operator decision into a local SQLite register."""
import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def attribute(record, field):
    raw = record.get(field)
    if isinstance(raw, str) and raw.strip() and raw.strip() != "Item type:":
        return {"field": field, "value": raw}
    if field == "response time":
        times = re.findall(r"\b(\d+(?:[.,]\d+)?)\s*ms\b", record.get("<page title>", ""), re.I)
        if len(times) == 1:
            return {"field": "<page title>", "value": times[0] + " ms"}
    return {"field": None, "value": None}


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
    if "comparisons" in decision:
        expected = {
            letter: {
                field: {"offer": attribute(case["offer"], field),
                        "reference": attribute(catalog[letter], field)}
                for field in ("response time", "condition")
            } for letter in {*refs, inspected}
        }
        require(decision["comparisons"] == expected, "Comparison differs from packet")


def import_decision(export, form, database):
    html = form.read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
    require(match, "Missing operator packet")
    decision = json.loads(export.read_bytes())
    validate(decision, json.loads(match[1]))
    payload = json.dumps(decision, ensure_ascii=False, sort_keys=True)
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
    except (ValueError, KeyError, TypeError, AttributeError, OSError, sqlite3.Error) as error:
        parser.exit(1, f"Import failed: {error}\n")
