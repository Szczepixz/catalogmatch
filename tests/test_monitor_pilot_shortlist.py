"""Offline checks for the synthetic M2.1C measurement and its evidence boundary."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from deterministic_baseline import project
import monitor_pilot
import monitor_pilot_freeze
from monitor_pilot_shortlist import _diagnose, _snapshot, _summary, capture, score


class ShortlistTests(unittest.TestCase):
    def test_validate_aliases_membership_and_limit(self):
        catalog = {f"0{i}": {"model": str(i)} for i in range(1, 5)}
        offers = {"00": {"model": "3"}}
        aliases = {f"R{i}": cid for i, cid in enumerate(catalog, 1)}
        case = {"offer": offers["00"], "catalog_ids": aliases,
                "catalog": {a: catalog[k] for a, k in aliases.items()},
                "suggestions": ["R3", "R2"]}
        packet = {"query_order": ["00"], "version": "fixture", "cases": {"00": case}}
        result = _snapshot(packet, offers, catalog)
        self.assertEqual(result["offers"], [{"offer_id": "00", "suggestions": ["03", "02"]}])
        for change in ({"suggestions": ["R1", "R1"]}, {"suggestions": ["R0"]},
                       {"suggestions": list(aliases)}, {"catalog": {}},
                       {"catalog_ids": {**aliases, "R2": "03"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                _snapshot({**packet, "cases": {"00": {**case, **change}}}, offers, catalog)
        with self.assertRaises(ValueError):
            _snapshot({**packet, "query_order": []}, offers, catalog)

    def test_empty_list_explanations_require_rule_agreement(self):
        def product(title, model=""):
            return project({"<page title>": title, "model name": model})

        ref = product("AX240", "AX240")
        for offer, count, reason in ((product(""), 1, "no_code"),
                                     (product("AX240-B"), 1, "no_title_match"),
                                     (product("AX240", "AX241"), 1, "identifier_conflict"),
                                     (ref, 4, "overflow")):
            catalog = {str(i): ref for i in range(count)}
            self.assertEqual(_diagnose(offer, catalog, [])["empty_reason"], reason)
        with self.assertRaises(ValueError):
            _diagnose(ref, {"01": ref}, [])

    def test_unranked_hits_misses_and_undefined_denominators(self):
        other = {"catalog_id": "b", "label": "different_variant"}
        same = {"catalog_id": "a", "label": "same_variant"}
        hit = {"group": "supported", "target": "a", "suggested_pairs": [other, same],
               "empty_reason": None}
        metrics = _summary([hit, {**hit, "suggested_pairs": [other]},
                            {**hit, "suggested_pairs": [], "empty_reason": "no_code"}])
        self.assertEqual(metrics["hits"], {"count": 1, "total": 3, "rate": 1 / 3})
        self.assertEqual(metrics["nonempty_misses"], 1)
        self.assertEqual(metrics["empty_misses"], 1)
        self.assertEqual(metrics["pair_labels"]["different_variant"]["rate"], 2 / 3)
        self.assertIsNone(metrics["absent_with_suggestions"]["rate"])
        self.assertIsNone(metrics["automatic_error"]["rate"])
        self.assertIsNone(_summary([])["pair_labels"]["same_variant"]["rate"])


class PilotRunTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        self.paths = root / "batch", root / "key", root / "run"
        with patch("monitor_pilot.platform.python_version", return_value="3.12.4"):
            monitor_pilot.generate(self.paths[0])
        monitor_pilot_freeze.freeze(*self.paths[:2])

    def test_capture_before_join_and_no_overwrite(self):
        output = self.paths[2]
        digest = capture(*self.paths)
        self.assertEqual({p.name for p in output.iterdir()}, {"suggestions.json", "suggestions.sha256"})
        data = (output / "suggestions.json").read_bytes()
        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
        snapshot = json.loads(data)
        self.assertEqual(len(snapshot["offers"]), 100)
        self.assertTrue(all(set(r) == {"offer_id", "suggestions"} for r in snapshot["offers"]))
        score(*self.paths, digest)
        report = json.loads((output / "metrics.json").read_bytes())
        self.assertEqual(report["overall"]["pairs"], sum(len(r["suggestions"]) for r in snapshot["offers"]))
        for field in ("supplier", "scenario"):
            for metric in ("eligible", "pairs", "empty_misses", "nonempty_misses"):
                self.assertEqual(sum(r[metric] for r in report[field].values()),
                                 report["overall"][metric])
        with self.assertRaises(FileExistsError):
            capture(*self.paths)

    def test_reject_drift_before_prediction_and_before_join(self):
        inputs, evidence, output = self.paths
        path = evidence / "answer_key.csv"
        original = path.read_bytes()
        path.write_bytes(original[:-1])
        with patch("monitor_pilot_shortlist.build_packet") as build:
            with self.assertRaises(ValueError):
                capture(inputs, evidence, output)
            build.assert_not_called()
        path.write_bytes(original)
        digest = capture(*self.paths)
        path.write_bytes(original[:-1])
        with self.assertRaises(ValueError):
            score(*self.paths, digest)
        path.write_bytes(original)
        (output / "suggestions.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "snapshot"):
            score(*self.paths, digest)
        self.assertFalse((output / "metrics.json").exists())
