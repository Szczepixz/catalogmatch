"""Offline replay of the pinned synthetic review. Never prepare a packet."""

from collections import Counter
import csv
import hashlib
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import monitor_pilot
from monitor_pilot_freeze import freeze, verify


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, strict=True))


class PilotFreezeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.inputs = Path(directory.name) / "inputs"
        self.output = Path(directory.name) / "evidence"
        # Recreate the historical manifest field even on other Python patch releases.
        with patch("monitor_pilot.platform.python_version", return_value="3.12.4"):
            monitor_pilot.generate(self.inputs)
        self.digest = freeze(self.inputs, self.output)

    def test_every_pair_and_offer_joins_by_original_id(self):
        offers = [o["offer_id"] for o in rows(self.inputs / "offers.csv")]
        catalog = [c["catalog_id"] for c in rows(self.inputs / "catalog.csv")]
        pairs = rows(self.output / "judgments.csv")
        self.assertEqual([(p["offer_id"], p["catalog_id"]) for p in pairs],
                         list(itertools.product(offers, catalog)))
        self.assertEqual(Counter(p["label"] for p in pairs),
                         {"same_variant": 60, "different_variant": 19878,
                          "insufficient_evidence": 62})
        ledger = json.loads((self.inputs / "construction.json").read_bytes())
        sources = {o["offer_id"]: ledger["inventory"][o["source"]]["catalog_id"]
                   for o in ledger["offers"]}
        key = rows(self.output / "answer_key.csv")
        self.assertEqual([o["offer_id"] for o in key], offers)
        self.assertEqual(Counter(o["group"] for o in key),
                         {"supported": 60, "absent": 20, "insufficient": 20})
        for outcome, block in zip(key, itertools.batched(pairs, 200), strict=True):
            source = sources[outcome["offer_id"]]
            same = [p["catalog_id"] for p in block if p["label"] == "same_variant"]
            unknown = [p["catalog_id"] for p in block if p["label"] == "insufficient_evidence"]
            if same:
                self.assertEqual(same, [source])
                self.assertFalse(unknown)
                expected = ("supported", "match", source)
            elif unknown:
                self.assertIn(source, unknown)
                expected = ("insufficient", "unresolved", "")
            else:
                self.assertIsNone(source)
                expected = ("absent", "unresolved", "")
            self.assertEqual((outcome["group"], outcome["action"], outcome["catalog_id"]), expected)

    def test_refresh_conflict_breakdown_by_original_ids(self):
        offers = {r["offer_id"]: r["refresh"] for r in rows(self.output / "pairs.csv")}
        catalog = {r["catalog_id"]: r["description"].splitlines()[0].split(", ")[1]
                   for r in rows(self.inputs / "catalog.csv")}
        rates = Counter((offers[r["offer_id"]], catalog[r["catalog_id"]])
                        for r in rows(self.output / "judgments.csv") if r["reason"] == "refresh_conflict")
        self.assertEqual(rates, {("120 Hz", "75 Hz"): 4, ("144 Hz", "165 Hz"): 1, ("75 Hz", "120 Hz"): 1})

    def test_repeat_and_refuse_overwrite(self):
        repeat = self.output.with_name("repeat")
        self.assertEqual(freeze(self.inputs, repeat), self.digest)
        verify(self.inputs, repeat, self.digest)
        with self.assertRaises(FileExistsError):
            freeze(self.inputs, self.output)
        verify(self.inputs, self.output, self.digest)

    def test_reject_changed_inputs_or_incomplete_artifacts(self):
        for folder in (self.inputs, self.output):
            for path in folder.iterdir():
                with self.subTest(path=path.name):
                    original = path.read_bytes()
                    path.write_bytes(original[:-1])
                    with self.assertRaises(ValueError):
                        verify(self.inputs, self.output, self.digest)
                    path.write_bytes(original)
        extra = self.output / "unexpected"
        extra.touch()
        with self.assertRaisesRegex(ValueError, "membership"):
            verify(self.inputs, self.output, self.digest)
        extra.unlink()
        (self.output / "pairs.csv").unlink()
        with self.assertRaisesRegex(ValueError, "membership"):
            verify(self.inputs, self.output, self.digest)

    def test_reject_changed_answer_even_with_rewritten_manifest(self):
        key = self.output / "answer_key.csv"
        key.write_bytes(key.read_bytes().replace(b"absent", b"insufficient", 1))
        path = self.output / "freeze.json"
        manifest = json.loads(path.read_bytes())
        manifest["artifacts"][key.name] = hashlib.sha256(key.read_bytes()).hexdigest()
        path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", newline="\n")
        for digest in (self.digest, hashlib.sha256(path.read_bytes()).hexdigest()):
            with self.assertRaises(ValueError):
                verify(self.inputs, self.output, digest)

    def test_stop_if_visible_review_cannot_be_reproduced(self):
        with patch.dict("monitor_pilot_freeze.LABELS", refresh_conflict="same_variant"):
            with self.assertRaisesRegex(ValueError, "outcomes.csv"):
                freeze(self.inputs, self.output.with_name("changed"))
        self.assertFalse(self.output.with_name("changed").exists())
