"""Import an offline operator decision into a local SQLite register."""
import argparse
import re
import sqlite3
from pathlib import Path

from catalogmatch.decision_json import parse_json, serialize_decision
from catalogmatch.review import validate
from catalogmatch.workflow import WriteResult, record_decision

__all__ = ["import_decision", "parse_json", "serialize_decision", "validate"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def import_decision(export, form, database):
    """Import a download using the evidence embedded in a trusted local form."""
    html = form.read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
    require(match, "Missing operator packet")
    decision_bytes = export.read_bytes()
    result = record_decision(parse_json(match[1]), decision_bytes, database)
    return "Imported" if result is WriteResult.INSERTED else "Already imported"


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
