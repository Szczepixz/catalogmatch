"""Use the v1 contract examples to compare direct submissions with local imports."""

from contextlib import closing
from copy import deepcopy
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from catalogmatch.decision_json import InvalidJSON
from catalogmatch.workflow import (
    DecisionConflict, InvalidStoredDecision, WriteResult, read_decisions, record_decision,
)
from monitor_batch import build_packet, build_results
from operator_decision_import import import_decision
from operator_review import render_form
from tests.test_operator_contracts import CATALOG, CURRENT, LEGACY, OFFERS, PACKET, reordered_json, rows


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        with tempfile.TemporaryDirectory() as inputs:
            offers, catalog = Path(inputs) / "offers.csv", Path(inputs) / "catalog.csv"
            offers.write_bytes(OFFERS)
            catalog.write_bytes(CATALOG)
            self.packet = build_packet(offers, catalog)
        self.database = self.root / "direct.sqlite"

    def record(self, payload):
        return record_decision(self.packet, payload.encode(), self.database)

    def test_one_packet_supports_multiple_decisions_without_files_or_mutation(self):
        original = deepcopy(self.packet)
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual(self.record(CURRENT), WriteResult.INSERTED)
        self.assertEqual(self.record(LEGACY), WriteResult.INSERTED)
        self.assertEqual(read_decisions(self.packet, self.database),
                         {"20": json.loads(LEGACY), "003": json.loads(CURRENT)})
        self.assertEqual(self.packet, original)

    def test_direct_and_file_paths_preserve_exact_rows_and_both_export_states(self):
        form = self.root / "form.html"
        form.write_text(render_form(self.packet), encoding="utf-8")
        source = self.root / "decision.json"
        local = self.root / "file.sqlite"
        expected = []
        for key, text, status in (("003", CURRENT, "pending"), ("20", LEGACY, "unresolved")):
            with self.subTest(key=key):
                source.write_bytes(text.encode())
                self.assertEqual(import_decision(source, form, local), "Imported")
                self.assertEqual(self.record(text), WriteResult.INSERTED)
                expected.append((PACKET, key, text))
                for retry in (text, reordered_json(text)):
                    source.write_bytes(retry.encode())
                    self.assertEqual(import_decision(source, form, local), "Already imported")
                    self.assertEqual(self.record(retry), WriteResult.UNCHANGED)
                different = json.dumps(dict(json.loads(text), reason="Changed"))
                source.write_bytes(different.encode())
                with self.assertRaises(DecisionConflict):
                    import_decision(source, form, local)
                with self.assertRaises(DecisionConflict):
                    self.record(different)
                self.assertEqual(rows(local), expected)
                self.assertEqual(rows(self.database), expected)
                result = build_results(self.packet, self.database)
                self.assertEqual(result, build_results(self.packet, local))
                self.assertEqual(result, build_results(self.packet, self.database))
                first, second = result["results"]
                self.assertEqual((first["offer_id"], first["status"]), ("20", status))
                self.assertEqual(second["catalog_ids"], ["Ż-07", "A-02"])

    def test_neither_an_edited_form_nor_submitted_fields_supply_missing_evidence(self):
        field = "manufacturer part number"
        altered = deepcopy(self.packet)
        case = altered["cases"]["20"]
        case["offer"][field] = case["catalog"]["R1"][field] = "Invented"
        (self.root / "review.html").write_text(render_form(altered), encoding="utf-8")
        decision = dict(json.loads(LEGACY), offer=case["offer"], catalog=case["catalog"])
        for side in ("left", "right"):
            with self.subTest(side=side):
                citation = {"left": ["condition"], "right": ["condition"]}
                citation[side] = [field]
                decision["evidence"]["R1"] = citation
                with self.assertRaisesRegex(ValueError, "Blank"):
                    self.record(json.dumps(decision))
                self.assertFalse(self.database.exists())
        self.assertEqual(self.record(LEGACY), WriteResult.INSERTED)

    def test_bad_identifiers_map_and_inspected_snapshot_never_open_the_register(self):
        self.record(LEGACY)
        before = self.database.read_bytes()
        decision = json.loads(CURRENT)
        snapshots = deepcopy(decision["comparisons"])
        snapshots["R3"]["condition"]["reference"]["value"] = "Used"
        for changes in ({"query": "other"}, {"packet": "other"}, {"references": ["R4"]},
                        {"catalog_ids": {**decision["catalog_ids"], "R1": "other"}},
                        {"comparisons": snapshots}, {"evidence": {}}):
            with self.subTest(fields=list(changes)), patch("sqlite3.connect", side_effect=AssertionError):
                with self.assertRaises(ValueError):
                    self.record(json.dumps({**decision, **changes}))
        self.assertEqual(self.database.read_bytes(), before)
        self.assertEqual(self.record(CURRENT), WriteResult.INSERTED)

    def test_strict_bytes_and_unicode_before_the_first_write(self):
        for token in ("NaN", "Infinity", "-Infinity", "1e999", r'{"a":1,"\u0061":2}', r'"\ud800"'):
            with self.subTest(token=token), self.assertRaises(InvalidJSON):
                self.record(LEGACY.replace("1.25", token))
        for raw in (b"", b"\xff", b'{"missing":'):
            with self.subTest(raw=raw), self.assertRaises(InvalidJSON):
                record_decision(self.packet, raw, self.database)
        self.assertFalse(self.database.exists())
        self.record(LEGACY.replace("1.25", r'"\ud83d\udda5"'))
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY.replace("1.25", '"🖥"'))])

    def test_blob_is_never_a_stored_decision_even_when_valid_json(self):
        self.record(CURRENT)
        self.record(LEGACY)
        for encoding in ("utf-8", "utf-16", "utf-32"):
            blob = LEGACY.encode(encoding)
            with closing(sqlite3.connect(self.database)) as db, db:
                db.execute("UPDATE operator_decisions SET payload=? WHERE query_id='20'", (blob,))
            for read in (read_decisions, build_results):
                with self.subTest(encoding=encoding, read=read), self.assertRaises(InvalidStoredDecision):
                    read(self.packet, self.database)
            with self.subTest(encoding=encoding, retry=True), self.assertRaises(InvalidStoredDecision):
                self.record(LEGACY)
            self.assertEqual(rows(self.database), [(PACKET, "003", CURRENT), (PACKET, "20", blob)])

    def test_file_decoding_still_accepts_utf16_and_utf32(self):
        for encoding, outcome in (("utf-16", WriteResult.INSERTED), ("utf-32", WriteResult.UNCHANGED)):
            self.assertEqual(record_decision(self.packet, LEGACY.encode(encoding), self.database), outcome)
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])

    def test_stored_data_errors_are_distinct_from_input_and_access_failures(self):
        with self.assertRaises(sqlite3.OperationalError):
            record_decision(self.packet, LEGACY.encode(), self.root / "missing" / "db")
        self.record(LEGACY)
        for query, text in (("unknown", LEGACY), ("003", LEGACY), ("20", "private"),
                            ("20", LEGACY.replace("1.25", "1e999")),
                            ("20", LEGACY.replace("unresolved", "match"))):
            with self.subTest(query=query, text=text):
                with closing(sqlite3.connect(self.database)) as db, db:
                    db.execute("UPDATE operator_decisions SET query_id=?, payload=?", (query, text))
                with self.assertRaises(InvalidStoredDecision) as error:
                    read_decisions(self.packet, self.database)
                self.assertNotIn("private", str(error.exception))
