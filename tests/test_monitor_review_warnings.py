"""Synthetic controls for review-only retrieval and structured warnings."""

import unittest

from deterministic_baseline import TITLE, project
from monitor_review_warnings import identifier_warnings, review_with_warnings
from monitor_shortlists import compare_shortlists
from title_identifier_baseline import field_conflict


class ReviewWarningTests(unittest.TestCase):
    def replay(self, catalog, title="Screen AX12", model="PN98"):
        offer = project({TITLE: title, "manufacturer": "Example", "product model": model})
        refs = {row: project({TITLE: name, "product model": number})
                for row, (name, number) in catalog.items()}
        baseline = compare_shortlists(title, "Example", model, catalog)["A"]
        return baseline, review_with_warnings(offer, refs)

    def test_title_conflict_is_visible_with_original_and_compared_values(self):
        baseline, result = self.replay({9: ("ax12", " AX12 "), 2: ("AX12", "pn98"),
                                        7: ("AX12", None)})
        self.assertEqual(baseline, [2, 7])
        self.assertEqual(result["before_limit"], [9, 2, 7])
        self.assertEqual(result["rows"], [9, 2, 7])
        self.assertEqual(result["warnings"], {9: {"model": {
            "offer": ["PN98"], "reference": [" AX12 "],
            "normalized_offer": "pn98", "normalized_reference": "ax12",
        }}})

    def test_all_comparable_namespaces_and_ambiguous_values(self):
        offer = project({TITLE: "AX12", "brand": "A", "product model": "X",
                         "manufacturer part number": "P"})
        ref = project({TITLE: "AX12", "manufacturer": "B", "product model": "Y",
                       "manufacturer part number": "Q"})
        self.assertTrue(field_conflict(offer, ref))
        flags = review_with_warnings(offer, {4: ref})["warnings"][4]
        self.assertEqual(set(flags), {"manufacturer", "model", "part_number"})
        partial = project({"brand": "B", "manufacturer": "C", "product model": "N/A"})
        self.assertFalse(field_conflict(offer, partial))
        self.assertEqual(identifier_warnings(offer, partial), {})

    def test_exact_sets_only_and_no_fallback_even_with_equal_model(self):
        for name in ("AX12", "AX12-20", "AX12-10v", "AX1210", "AX12-10 ZX99", None):
            with self.subTest(name=name):
                baseline, result = self.replay({1: (name, "PN98")}, title="AX12-10")
                self.assertEqual(baseline, [])
                self.assertEqual(result, {"before_limit": [], "rows": [], "warnings": {}})
        _, result = self.replay({4: ("AX12", None), 8: ("AX12 ZX99", None)},
                                title="ZX99 AX12 AX12")
        self.assertEqual(result["rows"], [8])

    def test_no_code_preserves_full_model_comparison_and_limit(self):
        catalog = {8: ("PN98", "PN98-B"), 2: (None, " pn98 "), 4: (None, None)}
        for title, model, expected in [(None, "PN98", [2]), ("Screen", None, []),
                                       ("1920x1080", "N/A", [])]:
            baseline, result = self.replay(catalog, title, model)
            self.assertEqual(baseline, expected)
            self.assertEqual(result, {"before_limit": expected, "rows": expected, "warnings": {}})
        baseline, result = self.replay(dict.fromkeys([4, 1, 3, 2], (None, "PN98")), None)
        self.assertEqual(baseline, [])
        self.assertEqual(result, {"before_limit": [4, 1, 3, 2], "rows": [], "warnings": {}})

    def test_distinct_certifications_in_order_and_overflow_can_hide_a_known_hit(self):
        catalog = {9: ("AX12", "PN98"), 3: ("AX12", "AX12"), 1: ("AX12", "AX12")}
        self.assertEqual(self.replay(catalog)[1]["rows"], [9, 3, 1])
        catalog[6] = ("AX12", "AX12")
        baseline, result = self.replay(catalog)
        self.assertEqual(baseline, [9])
        self.assertEqual(result["before_limit"], [9, 3, 1, 6])
        self.assertEqual(result["rows"], [])
        self.assertEqual(list(result["warnings"]), [3, 1, 6])


if __name__ == "__main__":
    unittest.main()
