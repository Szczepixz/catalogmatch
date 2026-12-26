"""Synthetic integrity checks for M2.1D without a browser or a real register."""

import json
from pathlib import Path
import tempfile
import unittest

from monitor_pilot_rehearsal import check_download, check_export, job_for


class RehearsalTests(unittest.TestCase):
    def setUp(self):
        self.offer = {"model name": "XZ240", "condition": "", "response time": "4 ms"}
        self.catalog = {f"0{i}": {**self.offer, "condition": f"Condition {i}"} for i in range(4)}
        self.aliases = {f"R{i}": cid for i, cid in enumerate(self.catalog, 1)}
        self.pairs = {"model": "XZ240", "sibling_1": "00:model", "sibling_2": "01:condition_unknown",
                      "sibling_3": "02:model", "sibling_4": "03:model"}
        self.key = {"offer_id": "0001", "group": "insufficient", "action": "unresolved",
                    "catalog_id": ""}

    def job(self, **changes):
        return job_for(1, self.offer, self.catalog, self.aliases, ["03"],
                       {**self.key, **changes}, self.pairs)

    def test_inspection_follows_frozen_evidence_even_outside_suggestions(self):
        unresolved = self.job()
        self.assertEqual(unresolved["options"][0][0], "R4")
        self.assertEqual(unresolved["alias"], "R2")
        self.assertFalse(unresolved["match"])
        self.assertIsNone(unresolved["comparison"]["condition"]["offer"]["value"])
        absent = self.job(group="absent")
        self.assertEqual(absent["alias"], "R1")
        self.assertFalse(absent["match"])
        self.pairs["sibling_3"] = "02:agree"
        supported = self.job(group="supported", action="match", catalog_id="02")
        self.assertEqual(supported["alias"], "R3")
        self.assertTrue(supported["match"])

    def test_reference_labels_keep_aliases_and_ids_in_suggestion_and_catalog_order(self):
        suggested = self.job()["options"]
        self.assertEqual(suggested, [
            ["R4", "R4 · 03 · Suggestion"],
            ["R1", "R1 · 00 · Other Reference"],
            ["R2", "R2 · 01 · Other Reference"],
            ["R3", "R3 · 02 · Other Reference"],
        ])
        manual = job_for(1, self.offer, self.catalog, self.aliases, [], self.key, self.pairs)
        self.assertEqual(manual["options"], [
            [alias, f"{alias} · {cid} · Catalog"] for alias, cid in self.aliases.items()
        ])

    def test_reject_lost_evidence_or_snapshot_even_when_unresolved(self):
        job = self.job()
        entry = {"match": False, "left": ["model name", "response time"],
                 "right": list(self.offer)}
        item = {"format": "catalogmatch-decision-v1", "packet": "v", "query": "0001",
                "action": "unresolved", "inspected": "R2", "references": [],
                "catalog_ids": self.aliases, "reason": job["reason"],
                "comparisons": {"R2": job["comparison"]}, "evidence": {"R2": entry}}
        check_download(item, job, self.aliases, "v")
        for change in ({"comparisons": {}}, {"references": ["R2"]}, {"inspected": "R1"},
                       {"evidence": {"R2": {**entry, "right": []}}},
                       {"evidence": {"R2": {**entry, "left": list(self.offer)}}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_download({**item, **change}, job, self.aliases, "v")

    def test_resume_only_pending_ids_and_reject_order_or_reason_drift(self):
        keys = [self.key, {**self.key, "offer_id": "0002"}]
        decisions = {"0002": {"reason": "Unknown condition"}}
        pending = {"offer_id": "0001", "status": "pending", "catalog_ids": [], "reason": None}
        done = {"offer_id": "0002", "status": "unresolved", "catalog_ids": [],
                "reason": "Unknown condition"}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "partial.json"

            def resume(results):
                path.write_text(json.dumps({"format": "catalogmatch-results-v1",
                                            "packet": "v", "results": results}), encoding="utf-8")
                return check_export(path, "v", keys, decisions)

            self.assertEqual(resume([pending, done]), ["0001"])
            for rows in ([done, pending], [pending, pending], [pending, {**done, "reason": None}]):
                with self.assertRaises(ValueError):
                    resume(rows)
