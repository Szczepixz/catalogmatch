"""Synthetic checks for the historical development input boundary."""

from contextlib import redirect_stderr, redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
from string import ascii_uppercase
from tempfile import TemporaryDirectory
import unittest

from development_replay import (
    check_removal, check_response, keyed, main, replay_report, request_timing, verified,
)


def request(letters, offer="fictional monitor"):
    data = {"offer": offer, "catalog": {letter: f"Item {letter}" for letter in letters}}
    return {"messages": [{"role": "system"}, {"role": "user", "content": json.dumps(data)}]}


class DevelopmentReplayTests(unittest.TestCase):
    def test_digest_covers_exact_bytes(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.json"
            path.write_bytes(b"[]")
            digest = hashlib.sha256(b"[]").hexdigest()
            self.assertEqual(verified(path, digest), [])
            path.write_bytes(b"[]\n")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                verified(path, digest)

    def test_join_by_key_rejects_duplicate_missing_and_unexpected_attempts(self):
        def index(keys):
            return keyed([{"file": key} for key in keys], ["a", "b"])

        self.assertEqual(index("ba")["a"], {"file": "a"})
        for keys in ("aba", "a", "ac"):
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                index(keys)

    def test_removal_preserves_offer_letter_gaps_and_candidate_order(self):
        full = request(ascii_uppercase[:15])
        kept = "ACDEFGHIJKLMNO"
        self.assertEqual(check_removal(full, request(kept), "B"), tuple(kept))
        for reduced in (request(kept[::-1]), request(kept, "other"), request(kept[1:]),
                        request(ascii_uppercase[:14])):
            with self.assertRaises(ValueError):
                check_removal(full, reduced, "B")

    def test_response_must_match_grade_and_have_a_unique_id(self):
        body = {"model": "synthetic", "max_tokens": 10}
        saved = {
            "seconds": 0.1,
            "response": {
                "id": "test", "model": "synthetic",
                "usage": {"prompt_tokens": 15, "completion_tokens": 5},
                "choices": [{"message": {"content": '{"candidates":["A"]}'}}],
            },
        }
        seen = set()
        with self.assertRaises(ValueError):
            check_response(saved, body, 15, ["B"], seen)
        check_response(saved, body, 15, ["A"], seen)
        with self.assertRaises(ValueError):
            check_response(saved, body, 15, ["A"], seen)

    def test_timing_uses_nearest_rank_and_total_request_seconds(self):
        timing = request_timing(range(20, 0, -1))
        self.assertEqual(timing["p50_seconds"], 10)
        self.assertEqual(timing["p95_seconds"], 19)
        self.assertEqual(timing["total_seconds"], 210)
        self.assertEqual(timing["requests_per_second"], 0.095)
        self.assertIsNone(request_timing([]))

    def test_replay_separates_recorded_times_and_omits_private_keys(self):
        def row(letters, seconds):
            return {
                "letters": tuple(letters), "rule": [],
                "original": {"content": '{"candidates":["B"]}', "seconds": seconds},
                "strict": {"content": '{"candidates":[]}', "seconds": 2 * seconds},
            }

        report = replay_report({"private": "A"}, {
            ("present", "private"): row("AB", 1),
            ("absent", "private"): row("B", 3),
        })
        self.assertNotIn("private", json.dumps(report))
        present = report["conditions"]["present"]
        absent = report["conditions"]["absent"]
        self.assertEqual(present["original"]["recorded_requests"]["total_seconds"], 1)
        self.assertEqual(absent["strict"]["recorded_requests"]["total_seconds"], 6)
        self.assertEqual(absent["original"]["false_accepts"], 1)
        self.assertNotIn("recorded_requests", present["rule"])

    def test_missing_freeze_produces_no_report_or_private_paths(self):
        with TemporaryDirectory() as directory:
            args = []
            for name in ("r45", "r46", "r47", "r48", "r49", "r51-freeze", "r51-results", "r53"):
                args.extend(["--" + name, directory])
            output, error = StringIO(), StringIO()
            with redirect_stdout(output), redirect_stderr(error):
                self.assertEqual(main(args), 1)
            self.assertEqual(output.getvalue(), "")
            self.assertIn("unavailable", error.getvalue())
            self.assertNotIn(directory, error.getvalue())
