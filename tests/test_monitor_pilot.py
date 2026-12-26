"""Offline construction checks for the fictional M2.1 monitor batch."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unittest

from monitor_batch import _read_table
from monitor_pilot import construct, generate, validate


FIELDS = ["title", "manufacturer", "model", "part_number", "condition", "response_time",
          "description"]
MATRIX = {
    "clean": (4, 4, 4), "format": (4, 4, 4), "typo": (4, 4, 4),
    "partial": (4, 4, 4), "sibling": (4, 4, 4), "removed_model": (4, 4, 4),
    "removed_package_or_condition": (3, 3, 2), "truncated": (2, 2, 2),
    "conflict": (2, 2, 2), "missing_condition": (2, 1, 1), "unclear_package": (1, 1, 2),
}


class MonitorPilotTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_cli_reproduces_every_byte_and_refuses_existing_destinations(self):
        def run(name):
            return subprocess.run([sys.executable, "-m", "monitor_pilot", self.root / name],
                                  capture_output=True)

        def snapshot(name):
            return {p.name: p.read_bytes() for p in (self.root / name).iterdir()}

        for name in ("first", "second"):
            result = run(name)
            self.assertEqual(result.returncode, 0, result.stderr)
        files = snapshot("first")
        self.assertEqual(files.keys(), {"catalog.csv", "offers.csv", "construction.json",
                                        "manifest.json"})
        self.assertEqual(files, snapshot("second"))
        self.assertNotEqual(run("first").returncode, 0)
        self.assertEqual(files, snapshot("first"))
        manifest = json.loads(files.pop("manifest.json"))
        self.assertEqual(manifest, {
            "recipe": "synthetic-monitors-v1", "seed": 43, "python": platform.python_version(),
            "inventory": 220, "catalog": 200, "offers": 100,
            "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
        })

    def test_both_csv_readers_preserve_cells_order_and_opaque_ids(self):
        for name in ("one", "two"):
            directory = self.root / name
            generate(directory)
            ledger = json.loads((directory / "construction.json").read_bytes())
            catalog = {row["catalog_id"]: row for row in ledger["inventory"].values()
                       if row["catalog_id"] is not None}
            ordered = [catalog[key] for key in ledger["catalog_order"]]
            self.assertNotEqual(list(catalog), ledger["catalog_order"])
            self.assertEqual(len(ordered), 200)
            self.assertEqual(len(ledger["offers"]), 100)
            all_ids = set()
            products = []
            for role, key, expected in (("catalog", "catalog_id", ordered),
                                        ("offers", "offer_id", ledger["offers"])):
                path = directory / f"{role}.csv"
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw)
                self.assertTrue(raw.endswith(b"\n"))
                with path.open(encoding="utf-8", newline="") as stream:
                    header, *rows = csv.reader(stream, strict=True)
                self.assertEqual(header, [key, *FIELDS])
                ids = [row[0] for row in rows]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertTrue(any(value.startswith("0") for value in ids))
                self.assertTrue(all_ids.isdisjoint(ids))
                all_ids.update(ids)
                records, digest = _read_table(path, role, key)
                self.assertEqual(digest, hashlib.sha256(raw).hexdigest())
                self.assertEqual(list(records), ids)
                for row, entry in zip(rows, expected, strict=True):
                    self.assertRegex(row[0], r"^[0-9]{8}$")
                    self.assertTrue(any(cell.strip() for cell in row[1:]))
                    self.assertEqual(row, [entry[key], *(entry["product"][k] for k in FIELDS)])
                    self.assertEqual(row[1:], list(records[row[0]].values()))
                text = raw.decode("utf-8")
                products.extend(",".join(row[1:]) for row in rows)
                for token in ("×", '""', ", ", "\n"):
                    self.assertIn(token, text)
                self.assertTrue(any("\n" in row[-1] for row in rows))
                for token in (*MATRIX, "source-", "supplier", "supported", "unresolved", "absent"):
                    self.assertNotIn(token, text.lower())
            visible = "\n".join(products)
            self.assertFalse(any(key in visible for key in all_ids))

    def test_inventory_removals_and_all_supplier_scenario_cells(self):
        ledger = construct()
        inventory, offers = ledger["inventory"], ledger["offers"]
        retained = {k for k, v in inventory.items() if v["catalog_id"] is not None}
        removed = inventory.keys() - retained
        self.assertEqual((len(retained), len(removed)), (200, 20))
        families = Counter(inventory[k]["family"] for k in retained)
        self.assertEqual(Counter(families.values()), {4: 50})
        self.assertEqual(len({inventory[k]["family"] for k in removed}), 20)
        self.assertTrue(all(inventory[k]["family"] in families for k in removed))
        identities = set()
        for source in inventory.values():
            product = source["product"]
            identities.add((product["manufacturer"], product["model"].lower().replace("-", ""),
                            product["condition"], product["description"].splitlines()[-1]))
        self.assertEqual(len(identities), 220)
        self.assertEqual(len({o["source"] for o in offers}), 100)
        self.assertEqual({o["source"] for o in offers if o["scenario"].startswith("removed_")},
                         removed)
        self.assertEqual(Counter(o["supplier"] for o in offers), {"A": 34, "B": 33, "C": 33})
        self.assertEqual(Counter((o["scenario"], o["supplier"]) for o in offers),
                         {(name, supplier): n for name, counts in MATRIX.items()
                          for supplier, n in zip("ABC", counts, strict=True)})

    def test_transformations_only_expose_intended_source_fields(self):
        ledger = construct()
        blank_title = shared_code = False
        for offer in ledger["offers"]:
            source = ledger["inventory"][offer["source"]]
            original, product = source["product"], offer["product"]
            visible = "\n".join(product.values())
            scenario = offer["scenario"]
            with self.subTest(scenario=scenario, supplier=offer["supplier"]):
                if scenario == "truncated":
                    self.assertIn(source["family"], visible)
                    self.assertNotIn(original["model"], visible)
                    self.assertFalse(product["part_number"])
                else:
                    self.assertIn(original["model"].lower(), visible.lower())
                if scenario == "missing_condition":
                    self.assertEqual(source["kind"], "condition")
                    self.assertNotIn(original["condition"], visible)
                else:
                    self.assertIn(original["condition"], visible)
                package = original["description"].splitlines()[-1]
                if scenario == "unclear_package":
                    self.assertEqual(source["kind"], "package")
                    self.assertNotIn(package, visible)
                else:
                    self.assertIn(package, visible)
                if scenario == "conflict":
                    rates = {"75 Hz", "120 Hz", "144 Hz", "165 Hz"}
                    original_rate = original["description"].splitlines()[0].split(", ")[1]
                    self.assertNotIn(original_rate, visible)
                    self.assertEqual(sum(rate in visible for rate in rates), 1)
                if scenario == "typo":
                    self.assertIn("Monitr", visible)
                if scenario == "format":
                    self.assertRegex(visible, r"\d+x\d+")
                    self.assertIn(original["model"].lower(), visible)
                if not product["title"]:
                    self.assertEqual(scenario, "partial")
                    self.assertTrue(product["model"] and product["part_number"])
                    blank_title = True
                if scenario == "sibling" and source["kind"] == "package":
                    self.assertIn(source["family"], product["title"])
                    self.assertIn(package, product["description"])
                    shared_code = True
        self.assertTrue(blank_title and shared_code)

    def test_rejects_damaged_construction(self):
        for error in ("Invalid source link", "Duplicate public ID", "Scenario count mismatch",
                      "Invalid catalog membership", "Duplicate inventory variant",
                      "Offer differs from recorded transformation"):
            with self.subTest(error=error):
                ledger = construct()
                offers = ledger["offers"]
                if error == "Invalid source link":
                    offers[0]["source"] = "missing"
                elif error == "Duplicate public ID":
                    offers[0]["offer_id"] = ledger["catalog_order"][0]
                elif error == "Scenario count mismatch":
                    offers.pop()
                elif error == "Invalid catalog membership":
                    ledger["catalog_order"].pop()
                elif error == "Duplicate inventory variant":
                    first, second, *_ = ledger["inventory"].values()
                    first["product"] = second["product"]
                else:
                    offers[0]["product"]["description"] = offers[0]["source"]
                with self.assertRaisesRegex(ValueError, error):
                    validate(ledger)
