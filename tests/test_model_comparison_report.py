"""Synthetic tests for the sealed M1.1 comparison. No inference or private inputs."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from model_comparison_report import load_session, paired_changes


def changes(old_lists, new_lists, condition="present"):
    targets = {i: "A" for i in range(len(old_lists))}

    def attempts(lists):
        return {(condition, i): {
            "letters": tuple("ABC" if condition == "present" else "BC"),
            "strict": {"content": json.dumps({"candidates": choices})},
        } for i, choices in enumerate(lists)}

    return paired_changes(targets, attempts(old_lists), attempts(new_lists), condition, "strict")


class ComparisonReportTests(unittest.TestCase):
    def test_equal_totals_can_hide_changes_in_both_directions(self):
        delta = changes([["A"], [], ["B"], ["A", "B"]], [[], ["A"], ["C"], ["A"]])
        self.assertEqual((delta["gained_correct"], delta["lost_correct"]), (1, 1))
        self.assertEqual((delta["gained_wrong"], delta["lost_wrong"]), (0, 0))
        self.assertEqual((delta["changed_first"], delta["changed_list"]), (3, 4))

    def test_removed_target_is_invalid_and_never_a_correct_abstention(self):
        delta = changes([["B"], ["C"], []], [[], ["A"], ["B"]], "absent")
        self.assertEqual(delta["gained_abstained"], 1)
        self.assertEqual(delta["lost_abstained"], 1)
        self.assertEqual(delta["lost_wrong"], 2)
        self.assertEqual(delta["gained_wrong"], 1)
        self.assertEqual(delta["gained_correct"], 0)

    def test_wrong_session_rejected_before_reading_attempts(self):
        with TemporaryDirectory() as directory:
            p = Path(directory)
            (p / "seal.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                load_session(p, p, "27b", {})
