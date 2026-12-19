"""Synthetic certifications for the grouped review experiment."""

import unittest
from copy import deepcopy

from deterministic_baseline import TITLE, project
from monitor_review_groups import group_for_review
from monitor_review_warnings import review_with_warnings


class ReviewGroupTests(unittest.TestCase):
    def replay(self, rows, title="AX12", model="PN98"):
        query = project({TITLE: title, "product model": model})
        catalog = {row: project({TITLE: name, "product model": number})
                   for row, name, number in rows}
        control = review_with_warnings(query, catalog)
        original = deepcopy((control, catalog))
        result = group_for_review(control, catalog)
        self.assertEqual((control, catalog), original)
        for group in result["before_limit"]:
            for member in group:
                row = member["row"]
                self.assertEqual(member["reference"], catalog[row])
                self.assertEqual(member["warnings"], control["warnings"].get(row, {}))
        return control, result

    @staticmethod
    def rows(groups):
        return [[member["row"] for member in group] for group in groups]

    def test_interleaved_repeats_recover_overflow_with_all_original_warnings(self):
        control, result = self.replay([
            (9, "Café AX12", "M-1"), (1, "AX12", "M-1"),
            (3, " Cafe\u0301\tax12 ", " m-1 "), (7, "ax12", "M-1"),
            (2, "AX12 ZX99", "PN98"),
        ])
        self.assertEqual(control["rows"], [])
        self.assertEqual(self.rows(result["groups"]), [[9, 3], [1, 7]])
        self.assertEqual(result["groups"], result["before_limit"])
        self.assertEqual(result["groups"][0][1]["warnings"]["model"]["reference"], [" m-1 "])

    def test_complete_fields_preserve_punctuation_suffixes_and_first_order(self):
        rows = [(6, "AX12", "A-1"), (2, "AX12", "A1"), (4, "AX12", "A-1B"),
                (3, "AX12", "A-1")]
        self.assertEqual(self.rows(self.replay(rows)[1]["groups"]), [[6, 3], [2], [4]])
        result = self.replay(rows + [(5, "AX12 Pro", "A-1")])[1]
        self.assertEqual(self.rows(result["before_limit"]), [[6, 3], [2], [4], [5]])
        self.assertEqual(result["groups"], [])

    def test_unavailable_fields_never_form_a_shared_key(self):
        for value in (None, " ", "N/A", "unknown", "https://example.org"):
            with self.subTest(value=value):
                for name, number, title in (("AX12", value, "AX12"), (value, "PN98", None)):
                    _, result = self.replay([(i, name, number) for i in range(2)], title)
                    self.assertEqual(self.rows(result["groups"]), [[0], [1]])

    def test_fallback_groups_all_rows_and_title_miss_stays_empty(self):
        rows = [(i, "Screen", "PN98") for i in range(4)]
        self.assertEqual(self.rows(self.replay(rows, None)[1]["groups"]), [[0, 1, 2, 3]])
        self.assertEqual(self.replay(rows)[1], {"before_limit": [], "groups": []})


if __name__ == "__main__":
    unittest.main()
