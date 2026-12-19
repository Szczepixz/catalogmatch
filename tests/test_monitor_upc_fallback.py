"""Synthetic controls for manual UPC retrieval."""

import unittest

from deterministic_baseline import TITLE, project
from monitor_review_warnings import review_with_warnings
from monitor_upc_fallback import review_with_upc_fallback


CODE = "012345678905"


def record(title="Panel", model="AX12"):
    return project({TITLE: title, "product model": model})


class UpcFallbackTests(unittest.TestCase):
    def test_exact_membership_preserves_zeros_and_catalog_order(self):
        refs = dict.fromkeys([7, 9, 3, 5, 6, 8, 2, 1], record(model=None))
        cells = {3: CODE, 7: f"other; {CODE} ;{CODE}", 9: "0" + CODE,
                 5: CODE[1:], 6: None, 8: CODE + ",other", 2: int(CODE)}
        result = review_with_upc_fallback(record(), refs, " " + CODE, cells)
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rows"], [7, 3])
        self.assertEqual(result["warnings"], {})

    def test_invalid_queries_cannot_match_identical_cells(self):
        for value in (None, "", 123456789012, CODE[:-1] + "4", "0" * 12,
                      "０" + CODE[1:], "0" + CODE, CODE[1:], CODE + ";" + CODE):
            with self.subTest(value=value):
                result = review_with_upc_fallback(record(), {1: record(model=None)}, value, {1: value})
                self.assertEqual(result["before_limit"], [])

    def test_d_hits_warnings_and_overflow_take_precedence(self):
        for size in (1, 4):
            refs = dict.fromkeys(range(size), record("XY12", "Other"))
            refs[9] = record()
            for query in (record("XY12"), record(model="Other")):
                with self.subTest(size=size, title=query["title"]):
                    result = review_with_upc_fallback(query, refs, CODE, {9: CODE})
                    self.assertEqual(result, {**review_with_warnings(query, refs), "fallback": False})

    def test_coded_miss_and_uncoded_miss_keep_warnings_even_on_overflow(self):
        for title in ("Panel", "AB12"):
            for size in (3, 4):
                order = [6, 2, 5, 1][:size]
                refs = dict.fromkeys(order, record(model="Other"))
                result = review_with_upc_fallback(record(title), refs, CODE, dict.fromkeys(order, CODE))
                self.assertTrue(result["fallback"])
                self.assertEqual(result["before_limit"], order)
                self.assertEqual(result["rows"], order if size == 3 else [])
                self.assertEqual(list(result["warnings"]), order)
                self.assertEqual(result["warnings"][6]["model"]["reference"], ["Other"])
