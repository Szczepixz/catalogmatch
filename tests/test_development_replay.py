"""Synthetic checks for the historical development input boundary."""

import hashlib
import json
from pathlib import Path
from string import ascii_uppercase
from tempfile import TemporaryDirectory
import unittest

from development_replay import check_removal, check_response, keyed, verified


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
