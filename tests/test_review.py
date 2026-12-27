"""Operator comparisons and v1 validation with small in-memory records."""

import subprocess
import sys
import unittest
from pathlib import Path

from catalogmatch.review import attribute, comparison, validate


class ApplicationImportTests(unittest.TestCase):
    def test_application_entry_points_do_not_load_the_archive_reader(self):
        # Use a fresh interpreter because other test modules exercise the archive.
        result = subprocess.run(
            [sys.executable, "-S", "-c",
             "import sys, monitor_batch, operator_decision_import, operator_demo, operator_review\n"
             "sys.exit(int('alaska_monitor' in sys.modules))"],
            cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr or "Archive loader imported")


class ComparisonTests(unittest.TestCase):
    def test_comparison_preserves_raw_values_and_uses_a_single_unicode_title_time(self):
        offer = {"<page title>": "Display 2,5\u00a0MS", "response time": " Item type: ",
                 "condition": "  Używany  "}
        reference = {"<page title>": "Display 1 ms", "response time": " 5 ms ", "condition": "\u0085"}
        self.assertEqual(comparison(offer, reference), {
            "response time": {
                "offer": {"field": "<page title>", "value": "2,5 ms"},
                "reference": {"field": "response time", "value": " 5 ms "},
            },
            "condition": {
                "offer": {"field": "condition", "value": "  Używany  "},
                "reference": {"field": None, "value": None},
            },
        })

    def test_no_response_time_guess_for_missing_or_ambiguous_values(self):
        for title in ("", "144 Hz", "1 ms or 2 ms", "LX24ms"):
            with self.subTest(title=title):
                self.assertEqual(attribute({"<page title>": title}, "response time"),
                                 {"field": None, "value": None})


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.case = {
            "offer": {"condition": "New", "description": "\u0085"},
            "catalog": {"A": {"condition": "New"}, "B": {"condition": "Used"}},
            "catalog_ids": {"A": "01", "B": "02"},
        }
        self.packet = {"version": "batch", "cases": {"01": self.case}}
        self.entry = {"left": ["condition"], "right": ["condition"], "match": True}
        self.decision = {
            "format": "catalogmatch-decision-v1", "packet": "batch", "query": "01",
            "catalog_ids": {"A": "01", "B": "02"}, "references": ["A"], "action": "match",
            "inspected": "B", "reason": "Same condition", "evidence": {"A": self.entry},
        }

    def test_drafts_and_optional_fields_remain_compatible(self):
        self.decision["evidence"]["B"] = {"left": [], "right": [], "match": False}
        validate(self.decision, self.packet)
        del self.entry["match"]
        del self.case["catalog_ids"]
        del self.decision["catalog_ids"]
        validate(self.decision, self.packet)

    def test_rejects_malformed_decisions_without_exposing_values(self):
        for field, value in (
            ("query", "private-query"), ("query", []), ("inspected", {}),
            ("catalog_ids", []), ("catalog_ids", {"A": "01"}), ("references", "A"),
            ("references", ["A", "A"]), ("references", [{}]), ("references", [True]),
            ("action", "unresolved"), ("reason", True), ("reason", "\u0085"),
            ("evidence", []), ("evidence", {"A": None}),
            ("evidence", {"A": self.entry, "private-alias": self.entry}),
        ):
            with self.subTest(field=field, value=value):
                with self.assertRaises(ValueError) as error:
                    validate({**self.decision, field: value}, self.packet)
                self.assertNotIn("private", str(error.exception))

    def test_missing_and_malformed_packet_objects_are_validation_errors(self):
        for packet in (None, {}, {"version": "batch", "cases": []},
                       {"version": "batch", "cases": {"01": {"catalog": []}}}):
            with self.subTest(packet=packet), self.assertRaises(ValueError):
                validate(self.decision, packet)
        for decision in (None, [], {}):
            with self.subTest(decision=decision), self.assertRaises(ValueError):
                validate(decision, self.packet)

    def test_match_flags_require_booleans_and_must_follow_selection(self):
        for flag in (1, "true", None, False):
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                self.entry["match"] = flag
                validate(self.decision, self.packet)
        self.entry["match"] = 0
        self.decision.update(action="unresolved", references=[], inspected="A")
        with self.assertRaises(ValueError):
            validate(self.decision, self.packet)

    def test_every_required_side_needs_a_list_of_populated_fields(self):
        for fields in ([], "condition", [False], [[]], ["condition", "description"]):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                self.entry["left"] = fields
                validate(self.decision, self.packet)

    def test_snapshots_are_recomputed_for_selected_and_inspected_references(self):
        snapshots = {alias: comparison(self.case["offer"], record)
                     for alias, record in self.case["catalog"].items()}
        self.decision["comparisons"] = snapshots
        validate(self.decision, self.packet)
        snapshots["A"]["condition"]["offer"]["value"] = "Used"
        self.case["comparisons"] = snapshots
        with self.assertRaisesRegex(ValueError, "Comparison differs"):
            validate(self.decision, self.packet)
