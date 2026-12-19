"""Synthetic controls for the gated model-cell fallback."""

import unittest

from deterministic_baseline import TITLE, project
from monitor_model_fallback import review_with_model_fallback
from monitor_review_warnings import review_with_warnings
from monitor_shortlists import compare_shortlists


class ModelFallbackTests(unittest.TestCase):
    def replay(self, catalog, model, title="Display"):
        offer = project({TITLE: title, "product model": model})
        refs = {r: project({TITLE: name, "product model": number})
                for r, (name, number) in catalog.items()}
        control = review_with_warnings(offer, refs)
        result = review_with_model_fallback(offer, refs)
        if result["fallback"]:
            self.assertEqual(result["rows"], compare_shortlists(title, None, model, catalog)["B"])
        else:
            self.assertEqual(result, {**control, "fallback": False})
        return result

    def test_tokens_preserve_complete_suffixes_and_warning_values(self):
        catalog = {9: (" AX12-B ", "Ax12b"), 3: ("AX12", "other"),
                   1: ("X34", None), 8: ("AX12-B panel", "other")}
        result = self.replay(catalog, "Large\tAx12-b X34")
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rows"], [9, 1])
        self.assertEqual(result["warnings"], {9: {"model": {
            "offer": ["Large\tAx12-b X34"], "reference": ["Ax12b"],
            "normalized_offer": "large ax12-b x34", "normalized_reference": "ax12b",
        }}})

    def test_missing_values_punctuation_and_invalid_codes(self):
        catalog = {1: ("AX12", "other"), 2: ("1920x1080", None),
                   3: ("X1", None), 4: (None, None), 5: ("123", None)}
        for model in (None, " ", "AX12, X1 123 1920x1080", "ax12-b", "Tax12"):
            with self.subTest(model=model):
                result = self.replay(catalog, model)
                self.assertTrue(result["fallback"])
                self.assertEqual(result["before_limit"], [])

    def test_coded_title_miss_and_warning_hit_preserve_d(self):
        catalog = {1: ("AX12", "other"), 2: ("ZX98", "other")}
        for title, expected in (("AX12 Pro", [1]), ("AX12 Pro TX88", [])):
            result = self.replay(catalog, "ZX98", title)
            self.assertFalse(result["fallback"])
            self.assertEqual(result["rows"], expected)

    def test_existing_model_match_and_overflow_never_trigger_fallback(self):
        for size in (1, 4):
            catalog = dict.fromkeys(range(size), ("other", "AX12"))
            catalog[9] = ("AX12", "ZX98")
            result = self.replay(catalog, "AX12")
            self.assertFalse(result["fallback"])
            self.assertEqual(result["before_limit"], list(range(size)))

    def test_fallback_keeps_repeated_certifications_and_suppressed_warnings(self):
        for size in (3, 4):
            order = [6, 8, 2, 1][:size]
            result = self.replay(dict.fromkeys(order, ("AX12", "ZX98")), "Panel AX12")
            self.assertTrue(result["fallback"])
            self.assertEqual(result["before_limit"], order)
            self.assertEqual(result["rows"], order if size == 3 else [])
            self.assertEqual(list(result["warnings"]), order)


if __name__ == "__main__":
    unittest.main()
