"""Synthetic cases for the frozen monitor shortlist comparison."""

import unittest

from monitor_shortlists import compare_shortlists


class MonitorShortlistTests(unittest.TestCase):
    def test_title_code_keeps_title_result_including_conflict_or_miss(self):
        catalog = {8: ("AX12", "other"), 9: ("Display", "model")}
        self.assertEqual(compare_shortlists("AX12", None, "model", catalog)["A"], [])
        self.assertEqual(compare_shortlists("XX12", None, "model", catalog)["A"], [])
        self.assertEqual(compare_shortlists("AX12", None, None, catalog)["A"], [8])

    def test_structured_equality_keeps_suffix_and_punctuation(self):
        catalog = {5: ("Display", "AX12-B"), 6: (None, "AX12"), 7: (None, "AX12B")}
        self.assertEqual(compare_shortlists("Screen", None, " ax12-b ", catalog)["A"], [5])

    def test_full_code_and_original_whitespace_tokens(self):
        catalog = {1: (" ax12-B ", None), 2: ("AX12", None), 3: ("1920x1080", None),
                   4: ("Screen AX12-B", None), 5: ("X1", None), 6: ("XZ98", None),
                   7: ("12AB", None), 8: ("XZ98,", None)}
        result = compare_shortlists(None, None, "Screen\tAX12-B 1920x1080 X1 XZ98, 12AB", catalog)
        self.assertEqual(result["B"], [1])

    def test_missing_fields_never_match_each_other(self):
        empty = {"A": [], "B": [], "union": [], "C": []}
        self.assertEqual(compare_shortlists(None, None, None, {1: (None, None)}), empty)

    def test_union_keeps_certifications_in_input_order_and_collapses_shared_rows(self):
        catalog = {8: ("AX12", "other"), 4: ("AX12", "AX12"), 2: ("AX12", "AX12")}
        self.assertEqual(compare_shortlists(None, None, "AX12", catalog),
                         {"A": [4, 2], "B": [8, 4, 2], "union": [8, 4, 2], "C": [8, 4, 2]})

    def test_union_overflow_returns_nothing_and_preserves_audit_list(self):
        catalog = {7: ("AX12", None), 2: (None, "AX12"), 5: ("AX12", None), 1: (None, "AX12")}
        self.assertEqual(compare_shortlists(None, None, "AX12", catalog),
                         {"A": [2, 1], "B": [7, 5], "union": [7, 2, 5, 1], "C": []})

    def test_individual_caps_apply_before_union(self):
        for name, number, method in [("AX12", "other", "A"), ("other", "AX12", "B")]:
            catalog = {1: ("AX12", "AX12"), **{r: (name, number) for r in (2, 3, 4)}}
            result = compare_shortlists(None, None, "AX12", catalog)
            self.assertEqual(result[method], [1])
            self.assertEqual(result["union"], [1])
            self.assertEqual(result["C"], [1])
