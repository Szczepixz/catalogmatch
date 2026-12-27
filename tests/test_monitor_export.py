"""Batch export checks using only synthetic offers and operator decisions."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from monitor_batch import build_packet, build_results
from operator_decision_import import import_decision
from operator_review import render_form


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples" / "synthetic-monitors"


class ExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.offers = self.root / "offers.csv"
        self.catalog = self.root / "catalog.csv"
        for path in (self.offers, self.catalog):
            path.write_bytes((EXAMPLES / path.name).read_bytes())
        self.database = self.root / "register #1.sqlite"
        self.packet = build_packet(self.offers, self.catalog)
        self.form = self.root / "form.html"
        self.form.write_text(render_form(self.packet), encoding="utf-8")

    def decision(self, query, references, reason):
        return {
            "format": "catalogmatch-decision-v1", "packet": self.packet["version"],
            "query": query, "catalog_ids": self.packet["cases"][query]["catalog_ids"],
            "action": "match" if references else "unresolved", "references": references,
            "inspected": "R1", "reason": reason,
            "evidence": {key: {"left": ["model name"], "right": ["model name"]}
                         for key in references or ["R1"]},
        }

    def submit(self, query, references, reason):
        decision = self.decision(query, references, reason)
        source = self.root / "decision.json"
        source.write_text(json.dumps(decision), encoding="utf-8")
        self.assertEqual(import_decision(source, self.form, self.database), "Imported")
        return decision

    def export(self, filename="results.json", *, error=None):
        output = self.root / filename
        process = subprocess.run(
            [sys.executable, "-m", "monitor_batch", "export", self.offers,
             self.catalog, self.database, output],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(process.returncode, 1 if error else 0, process.stderr)
        if error:
            self.assertIn(error, process.stderr)
            self.assertNotIn("Traceback", process.stderr)
            self.assertNotIn("private", process.stderr)
        return output

    def test_blank_citations_are_rejected_on_either_side_before_import(self):
        self.catalog.write_bytes(self.catalog.read_bytes().replace(b"LX24,,New", b"LX24, \t ,New"))
        self.packet = build_packet(self.offers, self.catalog)
        self.form.write_text(render_form(self.packet), encoding="utf-8")
        source = self.root / "decision.json"
        blank = "manufacturer part number"
        citations = [([blank], [blank]), ([blank], ["model name"]),
                     (["model name"], ["model name", blank])]
        for references in (["R1"], []):
            for index, (left, right) in enumerate(citations):
                with self.subTest(references=references, left=left, right=right):
                    database = self.root / f"decision-{len(references)}-{index}.sqlite"
                    decision = self.decision("0001", references, "Compare model and part number")
                    decision["evidence"]["R1"] = {"left": left, "right": right}
                    source.write_text(json.dumps(decision), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "evidence"):
                        import_decision(source, self.form, database)
                    self.assertFalse(database.exists())

    def test_empty_draft_for_an_unselected_reference_survives_import_and_export(self):
        decision = self.decision("0001", ["R1"], "Same model")
        decision["evidence"]["R2"] = {"left": [], "right": [], "match": False}
        source = self.root / "decision.json"
        source.write_text(json.dumps(decision), encoding="utf-8")
        self.assertEqual(import_decision(source, self.form, self.database), "Imported")
        self.assertEqual(build_results(self.packet, self.database)["results"][0]["catalog_ids"],
                         ["screen-21"])

    def test_ambiguous_or_nonfinite_json_cannot_block_a_later_valid_decision(self):
        self.submit("0001", ["R1"], "Same model")
        original = self.database.read_bytes()
        source = self.root / "decision.json"
        decision = json.dumps(self.decision("0002", [], "Condition conflict"))
        for extra in ('"extra":NaN', '"reason":"duplicate"', '"extra":{"a":1,"a":2}',
                      '"extra":Infinity', '"extra":-Infinity', '"extra":1e999'):
            with self.subTest(extra=extra):
                source.write_text("{" + extra + "," + decision[1:], encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "JSON"):
                    import_decision(source, self.form, self.database)
                self.assertEqual(self.database.read_bytes(), original)
        self.submit("0002", [], "Condition conflict")
        self.assertEqual(build_results(self.packet, self.database)["results"][1]["status"],
                         "unresolved")

    def test_partial_review_restart_and_completion(self):
        self.submit("0002", [], "Różny stan produktu")
        self.submit("0001", ["R1"], "Same model")
        before = self.database.read_bytes()
        partial = self.export()
        expected = {
            "format": "catalogmatch-results-v1", "packet": self.packet["version"],
            "results": [
                {"offer_id": "0001", "status": "match", "catalog_ids": ["screen-21"],
                 "reason": "Same model"},
                {"offer_id": "0002", "status": "unresolved", "catalog_ids": [],
                 "reason": "Różny stan produktu"},
                {"offer_id": "0003", "status": "pending", "catalog_ids": [], "reason": None},
            ],
        }
        self.assertEqual(json.loads(partial.read_text(encoding="utf-8")), expected)
        self.assertEqual(self.export("repeat.json").read_bytes(), partial.read_bytes())
        self.assertEqual(self.database.read_bytes(), before)
        self.submit("0003", [], "No supported match")
        self.export(error="already exists")
        self.assertEqual(json.loads(partial.read_bytes()), expected)
        expected["results"][2].update(status="unresolved", reason="No supported match")
        self.assertEqual(json.loads(self.export("final.json").read_bytes()), expected)

    def test_multiple_ids_follow_catalog_order_and_other_packets_are_ignored(self):
        self.offers.write_bytes(self.offers.read_bytes().replace(b"0001,", b"20,")
                                .replace(b"0002,", b"3,"))
        header, first, _ = self.catalog.read_text(encoding="utf-8").splitlines()
        second = first.replace("screen-21", "screen-01")
        self.catalog.write_bytes(f"{header}\n{first}\n{second}\n".encode())
        self.packet = build_packet(self.offers, self.catalog)
        self.form.write_text(render_form(self.packet), encoding="utf-8")
        self.submit("20", ["R2", "R1"], "Two entries for the same variant")
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("INSERT INTO operator_decisions VALUES ('other', '20', 'invalid')")
        rows = build_results(self.packet, self.database)["results"]
        self.assertEqual([row["offer_id"] for row in rows], ["20", "3", "0003"])
        self.assertEqual(rows[0]["catalog_ids"], ["screen-21", "screen-01"])
        self.assertEqual([row["status"] for row in rows], ["match", "pending", "pending"])

    def test_missing_or_unrelated_register_never_creates_output(self):
        self.assertFalse(self.export(error="Export failed").exists())
        self.assertFalse(self.database.exists())
        self.submit("0001", ["R1"], "Same model")
        for path in (self.offers, self.catalog):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                path.write_bytes(b"\xef\xbb\xbf" + original)
                self.assertFalse(self.export(error="No imported decisions").exists())
                path.write_bytes(original)

    def test_export_errors_hide_output_paths_and_undecodable_register_text(self):
        self.submit("0001", ["R1"], "Same model")
        with self.subTest(problem="missing output directory"):
            self.assertFalse(self.export("private-directory/out.json", error="Export failed").exists())
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE operator_decisions SET payload=CAST(? AS TEXT)", (b"private-\xff",))
        with self.subTest(problem="invalid SQLite text"):
            self.assertFalse(self.export(error="Export failed").exists())

    def test_stored_decisions_are_revalidated_before_writing_any_rows(self):
        self.submit("0001", ["R1"], "Same model")
        decision = self.submit("0002", [], "private reason")
        original = json.dumps(decision)
        for index, (key, payload) in enumerate([
            ("unknown", original),
            ("0002", "private malformed JSON"),
            ("0002", '{"reason":"duplicate",' + original[1:]),
            ("0002", '{"extra":NaN,' + original[1:]),
            ("0002", '{"extra":1e999,' + original[1:]),
            ("0002", json.dumps(dict(decision, extra={"\ud800": "invalid key"}))),
            ("0002", json.dumps(dict(decision, evidence={
                "R1": {"left": ["manufacturer part number"], "right": ["model name"]},
            }))),
            ("0002", json.dumps(dict(decision, query="0001"))),
            ("0002", json.dumps(dict(decision, packet="other"))),
            ("0002", json.dumps(dict(decision, catalog_ids={"R1": "private"}))),
            ("0002", json.dumps(dict(decision, comparisons={}))),
            ("0002", json.dumps(dict(decision, evidence={}))),
            ("0002", json.dumps(dict(decision, action="match"))),
        ]):
            with self.subTest(key=key, payload=payload):
                with closing(sqlite3.connect(self.database)) as db, db:
                    db.execute("UPDATE operator_decisions SET query_id=?, payload=? WHERE query_id != ?",
                               (key, payload, "0001"))
                self.assertFalse(self.export(f"invalid-{index}.json", error="Export failed").exists())
