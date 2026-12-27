"""Prepare an offline monitor review form or export registered decisions."""

import argparse
import json
from pathlib import Path
import sqlite3

from catalogmatch.batch import assemble_packet
from catalogmatch.csv_input import PRODUCT_FIELDS, Table, read_table
from catalogmatch.workflow import build_results
from operator_review import render_form

__all__ = ["PRODUCT_FIELDS", "build_packet", "build_results"]


def _read_table(path: str | Path, role: str, id_field: str) -> Table:
    """Read one CSV for the CLI and the pilot compatibility check."""
    try:
        payload = Path(path).read_bytes()
    except OSError as error:
        raise OSError(f"{role}: {error.strerror}") from None
    return read_table(payload, role, id_field)


def build_packet(offers_path, catalog_path):
    """Validate offers before opening the catalog and return the shared review packet."""
    offers = _read_table(offers_path, "offers", "offer_id")
    catalog = _read_table(catalog_path, "catalog", "catalog_id")
    return assemble_packet(offers, catalog)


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
    action = "Preparation" if args.command == "prepare" else "Export"
    try:
        packet = build_packet(args.offers, args.catalog)
        if args.command == "prepare":
            content = render_form(packet)
        else:
            results = build_results(packet, args.database)
            content = json.dumps(results, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        data = content.encode("utf-8")
    except sqlite3.Error:
        parser.exit(1, "Export failed: Cannot access decision register\n")
    except (ValueError, OSError) as error:
        parser.exit(1, f"{action} failed: {error}\n")
    try:
        with args.output.open("xb") as output:
            output.write(data)
    except FileExistsError:
        parser.exit(1, "Output already exists. Choose a new path.\n")
    except OSError:
        parser.exit(1, f"{action} failed: Cannot write output file\n")


if __name__ == "__main__":
    main()
