"""Strict JSON and error handling at the operator file boundary."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from catalogmatch.decision_json import InvalidJSON, parse_json, serialize_decision
from operator_demo import render_demo


ROOT = Path(__file__).resolve().parents[1]


class DecisionJsonTests(unittest.TestCase):
    def test_strict_decoding_checks_nested_members_and_numbers(self):
        self.assertEqual(parse_json(b'{"values":[-1.25,1e308,0,true,null]}'),
                         {"values": [-1.25, 1e308, 0, True, None]})
        for token in ("NaN", "Infinity", "-Infinity", "1e999", "-1e999", r'{"a":1,"\u0061":2}'):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, "JSON"):
                parse_json('{"values":[' + token + ']}')

    def test_malformed_input_never_echoes_the_source(self):
        for data in (b'{"private": "\xff"}', '{"private":', '{"private":1,"private":2}',
                     "[" * 2000):
            with self.subTest(prefix=data[:12]):
                with self.assertRaises(ValueError) as error:
                    parse_json(data)
                self.assertNotIn("private", str(error.exception))

    def test_surrogates_in_nested_keys_and_values_must_form_valid_pairs(self):
        for text in (r'{"\ud800":1}', r'{"other":[{"text":"\udfff"}]}', '["\ud800"]'):
            with self.subTest(text=ascii(text)), self.assertRaises(ValueError):
                parse_json(text)
        decision = parse_json(rb'{"reason":"\ud83d\udda5","literal":"\\ud800"}')
        self.assertEqual(decision, {"reason": "🖥", "literal": r"\ud800"})
        self.assertEqual(serialize_decision(decision), r'{"literal": "\\ud800", "reason": "🖥"}')

    def test_register_serialization_rejects_unencodable_or_nonfinite_values(self):
        for value in ("\ud800", float("inf"), float("nan")):
            with self.subTest(value=ascii(value)), self.assertRaises(ValueError):
                serialize_decision({"extra": [value]})

    def test_nesting_counts_arrays_and_objects_independently_of_unicode_spelling(self):
        for leaf in ('"z"', '"ż"', r'"\u017c"'):
            nested = '{"x":[' * 500 + leaf + ']}' * 500
            for source in (nested, nested.encode()):
                with self.subTest(leaf=leaf, source_type=type(source)):
                    canonical = serialize_decision(parse_json(source))
                    self.assertEqual(serialize_decision(parse_json(canonical)), canonical)
            for extra in ("[" + nested + "]", '{"x":' + nested + "}"):
                with self.subTest(leaf=leaf, container=extra[0]), self.assertRaises(InvalidJSON):
                    parse_json(extra)


class ImportErrorTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.form = Path(directory.name) / "form.html"
        self.form.write_text(render_demo(), encoding="utf-8")
        self.source = Path(directory.name) / "private-file.json"
        self.database = Path(directory.name) / "register.sqlite"
        self.decision = {
            "format": "catalogmatch-decision-v1", "packet": "synthetic-monitors-v1",
            "query": "open-box", "catalog_ids": {"A": "LX24", "B": "LX24-P"},
            "action": "unresolved", "references": [], "inspected": "A", "reason": "Open box",
            "evidence": {"A": {"left": ["condition"], "right": ["condition"]}},
        }

    def run_import(self):
        return subprocess.run(
            [sys.executable, "-m", "operator_decision_import", self.source, self.form, self.database],
            cwd=ROOT, capture_output=True, text=True,
        )

    def assert_rejected(self):
        result = self.run_import()
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertFalse(self.database.exists())
        self.assertTrue(result.stderr.startswith("Import failed: "), result.stderr)
        self.assertNotRegex(result.stderr, r"private|Traceback|codec|surrogate|KeyError")
        self.assertNotIn(str(self.source.parent), result.stderr)

    def test_unknown_query_and_missing_file_have_safe_diagnostics(self):
        self.source.write_bytes(json.dumps(dict(self.decision, query="private-query")).encode())
        with self.subTest(problem="unknown query"):
            self.assert_rejected()
        with self.subTest(problem="missing file"):
            self.source = self.source.with_name("private-missing.json")
            self.assert_rejected()

    def test_lone_surrogate_fails_before_sqlite_and_valid_pair_round_trips(self):
        self.source.write_bytes(json.dumps(dict(self.decision, reason="\ud800")).encode())
        self.assert_rejected()
        self.source.write_bytes(json.dumps(dict(self.decision, reason="Open box 🖥")).encode())
        result = self.run_import()
        self.assertEqual(result.returncode, 0, result.stderr)
        with closing(sqlite3.connect(self.database)) as db:
            [(payload,)] = db.execute("SELECT payload FROM operator_decisions").fetchall()
        self.assertIn('"reason": "Open box 🖥"', payload)
