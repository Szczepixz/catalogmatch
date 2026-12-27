"""Compatibility checks for v1 decisions, SQLite rows and batch exports."""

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
COLUMNS = "title,manufacturer,model,part_number,condition,response_time,description"
OFFERS = (
    f"offer_id,{COLUMNS}\n"
    "20,Orbit A1,Orbit,A1,,Open box,5 ms,\n"
    "003,Orbit A1 5 ms,Orbit,A1,,New,,\u0085\n"
).encode()
CATALOG = (
    f"catalog_id,{COLUMNS}\n"
    "Ż-07,Orbit A1,Orbit,A1,,New,5 ms,\n"
    "A-02,Orbit A1,Orbit,A1,,New,5 ms,\n"
    "B-03,Orbit B2,Orbit,B2,,New,1 ms,\n"
).encode()
# Precomputed from the two LF-terminated CSVs using the v1 packet contract.
PACKET = "monitor-batch-v1-faf91b30e6ed1603814ca41edb664914b7506a52fea24edbbc2baf8c25ae9c93"

# Specify the exact stored text independently of the importer and renderer.
IDS = '{"R1": "Ż-07", "R2": "A-02", "R3": "B-03"}'
LEGACY = (
    '{"action": "unresolved", '
    f'"catalog_ids": {IDS}, '
    '"evidence": {"R1": {"left": ["condition"], "right": ["condition"]}}, '
    '"extra": 1.25, "format": "catalogmatch-decision-v1", "inspected": "R1", '
    f'"packet": "{PACKET}", "query": "20", '
    '"reason": "Różny stan", "references": []}'
)


def snapshot(reference_time: str) -> str:
    return (
        '{"condition": {"offer": {"field": "condition", "value": "New"}, '
        '"reference": {"field": "condition", "value": "New"}}, '
        '"response time": {"offer": {"field": "<page title>", "value": "5 ms"}, '
        '"reference": {"field": "response time", '
        f'"value": "{reference_time}"' + '}}}'
    )


CURRENT = (
    '{"action": "match", '
    f'"catalog_ids": {IDS}, '
    '"comparisons": {'
    f'"R1": {snapshot("5 ms")}, "R2": {snapshot("5 ms")}, "R3": {snapshot("1 ms")}'
    '}, '
    '"evidence": {"R1": {"left": ["model name", "condition"], "match": true, "right": ["model name"]}, '
    '"R2": {"left": ["model name"], "match": true, "right": ["model name"]}, '
    '"R3": {"left": [], "match": false, "right": []}}, '
    '"format": "catalogmatch-decision-v1", "inspected": "R3", '
    f'"packet": "{PACKET}", "query": "003", '
    '"reason": "Dwa wpisy – A1", "references": ["R2", "R1"]}'
)


def reordered_json(payload: str) -> str:
    """Reverse object members at every depth, preserving all array positions."""
    decision = json.loads(payload, object_pairs_hook=lambda pairs: dict(reversed(pairs)))
    return json.dumps(decision, ensure_ascii=False)


def cli(module, *args):
    return subprocess.run(
        [sys.executable, "-m", module, *args], cwd=ROOT, capture_output=True, text=True,
    )


def rows(database):
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as connection:
        return connection.execute(
            "SELECT packet, query_id, payload FROM operator_decisions ORDER BY query_id"
        ).fetchall()


class OperatorContractTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.offers = self.root / "offers.csv"
        self.catalog = self.root / "catalog.csv"
        self.offers.write_bytes(OFFERS)
        self.catalog.write_bytes(CATALOG)
        self.packet = build_packet(self.offers, self.catalog)
        self.form = self.root / "review.html"
        self.form.write_text(render_form(self.packet), encoding="utf-8")
        self.source = self.root / "decision.json"
        self.database = self.root / "register.sqlite"

    def submit(self, text):
        self.source.write_text(text, encoding="utf-8")
        return cli("operator_decision_import", self.source, self.form, self.database)

    def export(self, output):
        return cli("monitor_batch", "export", self.offers, self.catalog, self.database, output)

    def assert_cli(self, result, code=0, stdout="", stderr=""):
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(result.stdout, stdout)
        self.assertEqual(result.stderr, stderr)

    def assert_import_rejected(self, text):
        result = self.submit(text)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertTrue(result.stderr.startswith("Import failed: "), result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_python_and_cli_store_exact_legacy_and_current_rows(self):
        direct = self.root / "direct.sqlite"
        expected = []
        for query, payload in (("003", CURRENT), ("20", LEGACY)):
            with self.subTest(query=query):
                self.assert_cli(self.submit(reordered_json(payload)), stdout="Imported\n")
                self.assertEqual(import_decision(self.source, self.form, direct), "Imported")
                expected.append((PACKET, query, payload))
                self.assertEqual(rows(self.database), expected)
                self.assertEqual(rows(direct), expected)

    def test_retry_reordered_keys_and_conflict_keep_one_original_row(self):
        original = [(PACKET, "003", CURRENT)]
        self.assert_cli(self.submit(CURRENT), stdout="Imported\n")
        for text in (CURRENT, reordered_json(CURRENT)):
            with self.subTest(reordered=text != CURRENT):
                self.assert_cli(self.submit(text), stdout="Already imported\n")
                self.assertEqual(rows(self.database), original)
        replacement = dict(json.loads(CURRENT), reason="Replacement")
        self.assert_cli(self.submit(json.dumps(replacement)), 1,
                        stderr="Import failed: A different decision already exists for this query\n")
        self.assertEqual(rows(self.database), original)

    def test_export_rebuilds_partial_and_final_results_in_csv_order(self):
        pending = {"offer_id": "20", "status": "pending", "catalog_ids": [], "reason": None}
        unresolved = {"offer_id": "20", "status": "unresolved", "catalog_ids": [], "reason": "Różny stan"}
        match = {"offer_id": "003", "status": "match", "catalog_ids": ["Ż-07", "A-02"],
                 "reason": "Dwa wpisy – A1"}
        for name, payload, first in (("partial", CURRENT, pending), ("final", LEGACY, unresolved)):
            with self.subTest(stage=name):
                self.assert_cli(self.submit(payload), stdout="Imported\n")
                expected = {"format": "catalogmatch-results-v1", "packet": PACKET,
                            "results": [first, match]}
                self.assertEqual(build_results(self.packet, self.database), expected)
                output = self.root / f"{name}.json"
                self.assert_cli(self.export(output))
                expected_text = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
                self.assertEqual(output.read_bytes(), expected_text.encode("utf-8"))

        repeat = self.root / "repeat.json"
        self.assert_cli(self.export(repeat))
        self.assertEqual(repeat.read_bytes(), (self.root / "final.json").read_bytes())

    def test_changed_line_ending_cannot_reuse_the_register(self):
        self.assert_cli(self.submit(LEGACY), stdout="Imported\n")
        self.offers.write_bytes(OFFERS.replace(b"\n", b"\r\n", 1))
        output = self.root / "invalid.json"
        self.assert_cli(self.export(output), 1,
                        stderr="Export failed: No imported decisions for these CSV files\n")
        self.assertFalse(output.exists())
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])

    def test_invalid_imports_fail_before_register_creation(self):
        invalid = {
            "array instead of decision": "[]",
            "malformed evidence": json.dumps(dict(json.loads(LEGACY), evidence=[])),
            "nested duplicate": LEGACY.replace('"left":', '"left": ["condition"], "left":'),
            "non-finite constant": LEGACY.replace("1.25", "NaN"),
            "float overflow": LEGACY.replace("1.25", "1e999"),
            "blank Unicode citation": CURRENT.replace('["model name", "condition"]', '["description"]'),
            "empty required side": LEGACY.replace('"right": ["condition"]', '"right": []'),
            "unknown evidence field": LEGACY.replace('["condition"]', '["catalog_id"]', 1),
        }
        for problem, text in invalid.items():
            with self.subTest(problem=problem):
                self.assert_import_rejected(text)
                self.assertFalse(self.database.exists())

    def test_bad_inspected_snapshot_preserves_prior_rows_and_allows_correction(self):
        decision = json.loads(CURRENT)
        decision["comparisons"]["R3"]["response time"]["reference"]["value"] = "5 ms"
        invalid = json.dumps(decision)
        self.assert_import_rejected(invalid)
        self.assertFalse(self.database.exists())

        self.assert_cli(self.submit(LEGACY), stdout="Imported\n")
        self.assert_import_rejected(invalid)
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])
        self.assert_cli(self.submit(CURRENT), stdout="Imported\n")
        self.assertEqual(rows(self.database), [(PACKET, "003", CURRENT), (PACKET, "20", LEGACY)])

    def test_missing_packet_rejects_a_valid_decision_without_creating_a_register(self):
        self.form.write_text("<html></html>", encoding="utf-8")
        self.assert_import_rejected(LEGACY)
        self.assertFalse(self.database.exists())

    def test_multiline_form_packet_uses_strict_json_before_register_creation(self):
        packet = json.dumps(self.packet, indent=2)
        template = '<script type="application/json" id="packet">{}</script>'
        duplicate = '{"version": "ignored",' + packet[1:]
        self.form.write_text(template.format(duplicate), encoding="utf-8")
        self.assert_cli(self.submit(LEGACY), 1, stderr="Import failed: Duplicate JSON attribute\n")
        self.assertFalse(self.database.exists())

        self.form.write_text(template.format(packet), encoding="utf-8")
        self.assert_cli(self.submit(LEGACY), stdout="Imported\n")
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])
