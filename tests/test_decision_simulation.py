"""Offline decision checks with fictional catalog letters and completions."""

import json
import unittest

from decision_simulation import evaluate, synthetic_example


def example():
    def attempt(letters):
        return {
            "letters": tuple(letters),
            "rule": [],
            "original": {"content": '{"candidates":[]}'},
            "strict": {"content": '{"candidates":[]}'},
        }

    return {("present", "x"): attempt("ABCD"), ("absent", "x"): attempt("ACD")}


class DecisionSimulationTests(unittest.TestCase):
    def setUp(self):
        self.rows = example()
        self.present = self.rows["present", "x"]
        self.absent = self.rows["absent", "x"]

    def evaluate(self):
        return evaluate({"x": "B"}, self.rows)

    def test_only_first_choice_is_accepted(self):
        self.present["original"]["content"] = '{"candidates":["D","C","B"]}'
        result = self.evaluate()["present"]["original"]
        self.assertEqual((result["top_one"], result["top_three"]), (0, 1))
        self.assertEqual((result["correct"], result["wrong"], result["reviews"]), (0, 1, 0))
        self.assertEqual(result["error_among_accepted"], 1)
        self.assertIsNone(result["false_accept_rate"])

    def test_absence_distinguishes_wrong_suggestion_and_removed_letter(self):
        self.absent["original"]["content"] = '{"candidates":["C"]}'
        self.absent["strict"]["content"] = '{"candidates":["B"]}'
        result = self.evaluate()["absent"]
        self.assertEqual(result["original"]["false_accepts"], 1)
        self.assertEqual(result["original"]["false_accept_rate"], 1)
        self.assertIsNone(result["original"]["top_one"])
        self.assertEqual(result["strict"]["invalid"], 1)
        self.assertEqual(result["strict"]["reviews"], 1)
        self.assertEqual(result["strict"]["false_accepts"], 0)

    def test_empty_and_failed_are_separate_with_undefined_error(self):
        self.present["strict"]["content"] = None
        result = self.evaluate()["present"]
        self.assertEqual(result["strict"]["failed"], 1)
        self.assertEqual(result["strict"]["abstained"], 0)
        self.assertEqual(result["original"]["abstained"], 1)
        for method in ("original", "strict", "rule", "review_all"):
            self.assertEqual(result[method]["coverage"], 0)
            self.assertEqual(result[method]["review_rate"], 1)
            self.assertIsNone(result[method]["error_among_accepted"])

    def test_invalid_completion_never_salvages_a_candidate(self):
        for content in (
            "", "not JSON", '["B"]', '{"candidates":["B"]} trailing',
            '{"candidates":[],"candidates":["B"]}', '{"candidates":["B"],"other":0}',
            '{"candidates":null}', '{"candidates":"B"}', '{"candidates":["B","B"]}',
            '{"candidates":["B",{}]}', '{"candidates":["B","Z"]}',
            '{"candidates":["B","C","A","D"]}',
        ):
            with self.subTest(content=content):
                self.present["original"]["content"] = content
                result = self.evaluate()["present"]["original"]
                self.assertEqual((result["invalid"], result["reviews"], result["accepted"]), (1, 1, 0))

    def test_rule_must_give_at_most_one_available_letter(self):
        self.present["rule"] = ["B", "A"]
        self.absent["rule"] = ["B"]
        for condition in self.evaluate().values():
            self.assertEqual(condition["rule"]["invalid"], 1)
            self.assertEqual(condition["rule"]["accepted"], 0)

    def test_mismatched_catalog_or_target_is_rejected(self):
        for letters in ("ABCD", "ADC", "AC", "ACC", "BCD"):
            with self.subTest(letters=letters), self.assertRaises(ValueError):
                self.absent["letters"] = tuple(letters)
                self.evaluate()
        with self.assertRaises(ValueError):
            evaluate({"x": None}, example())

    def test_missing_attempt_is_not_a_recorded_failure(self):
        del self.present["original"]
        with self.assertRaises(ValueError):
            self.evaluate()
        with self.assertRaises(ValueError):
            evaluate({"x": "B"}, {("absent", "x"): self.absent})

    def test_synthetic_counts_use_paired_changes_and_separate_denominators(self):
        report = synthetic_example()
        self.assertEqual(report["source"], "synthetic")
        present = report["conditions"]["present"]
        absent = report["conditions"]["absent"]
        self.assertEqual(present["strict"]["vs_rule"],
                         {"gained_correct": 1, "lost_correct": 1, "extra_wrong": 0})
        self.assertEqual(present["original"]["vs_rule"],
                         {"gained_correct": 1, "lost_correct": 2, "extra_wrong": 1})
        self.assertEqual(present["original"]["coverage"], 2 / 3)
        self.assertEqual(present["original"]["error_among_accepted"], 1 / 2)
        self.assertEqual(absent["original"]["false_accept_rate"], 1 / 3)
        self.assertEqual(absent["original"]["error_among_accepted"], 1)
        for condition in (present, absent):
            self.assertEqual(condition["attempts_per_method"], 3)
            self.assertEqual(condition["review_all"]["reviews"], 3)
            self.assertIsNone(condition["review_all"]["error_among_accepted"])

    def test_aggregate_output_excludes_input_identifiers_and_completions(self):
        self.present["original"]["content"] = "private response"
        rows = {(condition, "private key"): row for (condition, _), row in self.rows.items()}
        result = evaluate({"private key": "B"}, rows)
        self.assertNotIn("private", json.dumps(result, allow_nan=False))
