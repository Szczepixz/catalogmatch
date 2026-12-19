"""Synthetic controls for the model-conflict diagnostic."""

import unittest

from monitor_model_conflict import compare_model_conflict
from monitor_shortlists import compare_shortlists


class ModelConflictTests(unittest.TestCase):
    def run_pair(self, catalog, roles, title="Screen AX12", part=True, model="PN98"):
        inputs = title, "Example", model, catalog
        result = compare_model_conflict(
            *inputs, offer_is_product_number=part, commercial_model_rows=roles
        )
        self.assertEqual(result["A"]["rows"], compare_shortlists(*inputs)["A"])
        return result

    def test_only_documented_roles_skip_the_veto(self):
        catalog = {9: ("AX12", "AX12"), 2: ("AX12", "AX12"), 7: ("AX12", "PN98")}
        result = self.run_pair(catalog, [9])
        self.assertEqual(result["A"]["before_limit"], [7])
        self.assertEqual(result["role_aware"]["rows"], [9, 7])
        for part in (False, None):
            self.assertEqual(self.run_pair(catalog, [9], part=part)["role_aware"]["rows"], [7])
        self.assertEqual(self.run_pair(catalog, [])["role_aware"]["rows"], [7])

    def test_full_sets_and_suffixes_still_required(self):
        catalog = {1: ("AX12v", "AX12v"), 2: ("AX12 ZX99", "AX12"), 3: ("AX12", None)}
        result = self.run_pair(catalog, [1, 2])
        self.assertEqual(result["role_aware"]["rows"], [3])

    def test_no_code_preserves_exact_fallback_and_missing_values(self):
        catalog = {1: ("Screen", "pn98"), 2: ("Screen", "PN98-B"), 3: (None, None)}
        self.assertEqual(self.run_pair(catalog, [1, 2], title=None)["role_aware"]["rows"], [1])
        result = self.run_pair(catalog, [1], title="Screen", model=None)
        self.assertEqual(result["role_aware"]["rows"], [])
        self.assertEqual(self.run_pair(catalog, [1])["role_aware"]["rows"], [])

    def test_separate_certifications_and_overflow_can_lose_a_hit(self):
        catalog = {8: ("AX12", "AX12"), 3: ("AX12", "PN98"),
                   6: ("AX12", "AX12"), 4: ("AX12", "AX12")}
        self.assertEqual(self.run_pair(catalog, [8, 6])["role_aware"]["rows"], [8, 3, 6])
        result = self.run_pair(catalog, iter([8, 6, 4]))
        self.assertEqual(result["A"]["rows"], [3])
        self.assertEqual(result["role_aware"], {"before_limit": [8, 3, 6, 4], "rows": []})
        self.assertEqual(catalog[8], ("AX12", "AX12"))

    def test_reject_foreign_role_keys(self):
        with self.assertRaises(ValueError):
            self.run_pair({1: ("AX12", "AX12")}, [22])
