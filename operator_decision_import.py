"""Import an offline operator decision into a local SQLite register."""
import argparse
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from catalogmatch.decision_json import parse_json, serialize_decision
from catalogmatch.review import validate


def require(condition, message):
    if not condition:
        raise ValueError(message)


def import_decision(export, form, database):
    html = form.read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
    require(match, "Missing operator packet")
    decision = parse_json(export.read_bytes())
    validate(decision, parse_json(match[1]))
    payload = serialize_decision(decision)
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
    except UnicodeError:
        parser.exit(1, "Import failed: Invalid text encoding\n")
    except OSError:
        parser.exit(1, "Import failed: Cannot read decision or operator form\n")
    except sqlite3.Error:
        parser.exit(1, "Import failed: Cannot access decision register\n")
    except ValueError as error:
        parser.exit(1, f"Import failed: {error}\n")
