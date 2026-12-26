"""Synthetic DOM records for the read-only pilot verifier. No browser required."""

from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from monitor_pilot_form import check_form, differences, displayed_rates, displayed_shortlist


class FormObservationTests(unittest.TestCase):
    def setUp(self):
        self.case = {"offer_id": "001", "qualified": ["01"], "empty_reason": None,
                     "suggested_pairs": [{"catalog_id": "01"}]}
        self.offer = {"<page title>": "LX24 120 Hz", "description": "Monitor\n+ dock",
                      "response time": "4 ms", "manufacturer": "Luma", "model name": "LX24",
                      "manufacturer part number": "", "condition": ""}
        self.catalog = {"1": {**self.offer, "<page title>": "LX24 90 Hz"},
                        "01": {**self.offer, "<page title>": "LX24 75 Hz"}}
        self.aliases = {"1": "R1", "01": "R2"}
        state = {"inspected": "R2", "open": False, "rows": 0, "checked": [],
                 "summary": "No matches selected.", "reason": "", "status": "", "stored": 0}
        table = {
            "state": {**state, "open": True, "rows": 8}, "scope": "1 in this group",
            "guidance": ("Check the title and description for refresh rate (Hz). Review response "
                         "time (ms) separately. Inspecting a reference does not mark it as a match."),
            "headers": ["Source Field", "Supplier Offer\n001", "R2 · 01\nCurrently Viewing"],
            "fields": [
                ["Title\n<page title>", "LX24 120 Hz", "LX24 75 Hz"],
                ["Description", "Monitor\n+ dock", "Monitor\n+ dock"],
                ["Product Condition\ncondition", "Not Provided", "Not Provided"],
                ["Response Time", "4 ms", "4 ms"], ["Manufacturer", "Luma", "Luma"],
                ["Model\nmodel name", "LX24", "LX24"],
                ["Part Number\nmanufacturer part number", "Not Provided", "Not Provided"],
            ],
        }
        manual = deepcopy(table)
        manual["state"]["inspected"] = "R1"
        manual["scope"] += " · R1 outside the group"
        manual["headers"][2:] = ["R2 · 01\nInspect", "Outside the Group\nR1 · 1\nCurrently Viewing"]
        for field in manual["fields"]:
            field.append(field[-1])
        manual["fields"][0][-1] = "LX24 90 Hz"
        self.observed = {
            "id": "001", "label": "001", "available": True, "toggle": "Compare Variants 1 in this group",
            "options": [["R2", "R2 · 01 · Suggestion"], ["R1", "R1 · 1 · Other Reference"]],
            "explanation": ("1 suggestion to review.\nCheck the specifications, product condition "
                            "and package contents before deciding."),
            "state": state, "expanded": table, "manual": manual, "closed": {**state, "inspected": "R1"},
        }

    def issues(self):
        return differences(self.observed, self.case, self.offer, self.catalog, self.aliases)

    def test_accept_original_ids_distinct_units_and_manual_inspection(self):
        self.assertEqual(self.issues(), [])
        self.assertEqual(displayed_rates(self.observed), "120 Hz vs 75 Hz")

    def test_comparison_access_never_counts_as_a_shortlist_hit(self):
        case = {"group": "supported", "target": "01"}
        snapshot = {"packet": "test", "catalog_ids": ["1", "01"]}
        shown = displayed_shortlist([self.observed], [case], snapshot)
        self.assertEqual((shown["hits"], shown["supported"]), (1, 1))
        self.observed["options"] = [["R1", "R1 · 1 · Catalog"], ["R2", "R2 · 01 · Catalog"]]
        manual = displayed_shortlist([self.observed], [case], snapshot)
        self.assertEqual((manual["hits"], manual["supported"]), (0, 1))
        self.assertNotEqual(shown["sha256"], manual["sha256"])

    def test_report_independent_display_and_decision_failures(self):
        self.observed["explanation"] = "No suggestions."
        self.observed["options"].reverse()
        self.observed["expanded"]["state"]["checked"] = ["pairMatch"]
        self.observed["expanded"]["fields"][0][2] = "LX24 120 Hz"
        self.observed["manual"]["fields"][3][1] = "120 Hz"
        self.observed["manual"]["headers"][-1] = "R2 · 01\nCurrently Viewing"
        self.observed["closed"]["stored"] = 1
        self.assertCountEqual(self.issues(), [
            "offer or explanation", "catalog or suggestion order", "expanded decision state",
            "expanded <page title>", "manual response time", "manual comparison headers",
            "initial or closed decision state",
        ])

    def test_stop_before_preparation_on_unrecognized_shortlist(self):
        with tempfile.TemporaryDirectory() as name, patch("monitor_pilot_form.verify"):
            path = Path(name)
            (path / "run.json").write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "M2.1C"):
                check_form(path, path, path, path / "output")
            self.assertFalse((path / "output").exists())
