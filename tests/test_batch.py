"""Byte-based preparation and export against the path adapter and v1 fixtures."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from catalogmatch.review import comparison
from catalogmatch.workflow import WriteResult, build_results, prepare_batch, read_decisions, record_decision
import monitor_batch
from tests.test_operator_contracts import CATALOG, CURRENT, LEGACY, OFFERS, PACKET


class BatchTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.database = self.root / "register.sqlite"

    def from_paths(self, offers, catalog):
        left, right = self.root / "supplier data.csv", self.root / "references.csv"
        left.write_bytes(offers)
        right.write_bytes(catalog)
        return monitor_batch.build_packet(left, right)

    def test_file_importer_does_not_load_csv_or_matching_modules(self):
        # A fresh interpreter is part of the cost of each offline submission.
        check = (
            "import operator_decision_import, sys\n"
            "loaded = {'catalogmatch.csv_input', 'deterministic_baseline', 'title_review_shortlist'}"
            " & sys.modules.keys()\n"
            "if loaded: sys.exit(str(loaded))"
        )
        result = subprocess.run(
            [sys.executable, "-S", "-c", check], cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_raw_cells_order_shared_catalog_and_shortlist_context(self):
        hostile = '</script><img src=x onerror=alert(1)>'
        offers = (
            b"\xef\xbb\xbf" + OFFERS.splitlines(keepends=True)[0]
            + f'20,"Orbit LX24, ""new""",Orbit,LX24,,New,,"{hostile}\r\nend "\r\n'.encode()
            + b"3,Orbit LX27,Orbit,LX27,,New,,\n"
            + b"003,,,,,,,No title"
        )
        catalog = CATALOG.replace(b"A1", b"LX24")
        packet = prepare_batch(offers, catalog)
        self.assertEqual(packet, self.from_paths(offers, catalog))
        self.assertEqual(packet["query_order"], ["20", "3", "003"])
        cases = packet["cases"]
        first = cases["20"]
        self.assertEqual(first["offer"]["<page title>"], 'Orbit LX24, "new"')
        self.assertEqual(first["offer"]["description"], hostile + "\r\nend ")
        self.assertEqual(list(first["catalog_ids"].items()), [("R1", "Ż-07"), ("R2", "A-02"), ("R3", "B-03")])
        for case in cases.values():
            self.assertIs(case["catalog"], first["catalog"])
            self.assertIs(case["catalog_ids"], first["catalog_ids"])
        self.assertEqual(first["suggestions"], ["R1", "R2"])
        self.assertEqual(first["shortlist_context"]["qualified"], ["R1", "R2"])
        self.assertEqual(cases["3"]["shortlist_context"]["empty_reason"], "no_title_match")
        self.assertEqual(cases["003"]["shortlist_context"]["empty_reason"], "no_code")

    def test_changed_bytes_disconnect_decisions_even_when_cells_are_equal(self):
        original = prepare_batch(OFFERS, CATALOG)
        self.assertEqual(original["version"], PACKET)
        record_decision(original, LEGACY.encode(), self.database)
        versions = {PACKET}
        for change, offers, catalog in (
            ("offers BOM", b"\xef\xbb\xbf" + OFFERS, CATALOG),
            ("catalog BOM", OFFERS, b"\xef\xbb\xbf" + CATALOG),
            ("offers CRLF", OFFERS.replace(b"\n", b"\r\n", 1), CATALOG),
            ("catalog CRLF", OFFERS, CATALOG.replace(b"\n", b"\r\n", 1)),
        ):
            with self.subTest(change=change):
                changed = prepare_batch(offers, catalog)
                self.assertEqual(changed, self.from_paths(offers, catalog))
                self.assertEqual(changed["cases"], original["cases"])
                self.assertNotIn(changed["version"], versions)
                versions.add(changed["version"])
                self.assertEqual(read_decisions(changed, self.database), {})
                with self.assertRaisesRegex(ValueError, "No imported decisions"):
                    build_results(changed, self.database)
                with self.assertRaisesRegex(ValueError, "Packet mismatch"):
                    record_decision(changed, LEGACY.encode(), self.database)
        self.assertEqual(read_decisions(original, self.database), {"20": json.loads(LEGACY)})

    def test_decoded_text_cannot_substitute_for_original_bytes(self):
        with self.assertRaisesRegex(TypeError, "offers: expected CSV bytes"):
            prepare_batch(OFFERS.decode(), CATALOG)
        with self.assertRaisesRegex(TypeError, "catalog: expected CSV bytes"):
            prepare_batch(OFFERS, CATALOG.decode())

    def test_errors_identify_the_role_and_logical_record_without_echoing_data(self):
        multiline = b'private,"one\ntwo",,,,,,\n'
        bad = b'private,\xff,,,,,,\n'
        for offers, catalog, expected in (
            (CATALOG, OFFERS, "offers record 1: expected header"),
            (OFFERS, OFFERS, "catalog record 1: expected header"),
            (OFFERS + multiline + bad, CATALOG, "offers record 5: invalid UTF-8"),
            (OFFERS, CATALOG + multiline + bad, "catalog record 6: invalid UTF-8"),
            (OFFERS + b"\n", CATALOG, "offers record 4: expected 8 fields"),
        ):
            with self.subTest(expected=expected):
                with self.assertRaisesRegex(ValueError, expected) as direct:
                    prepare_batch(offers, catalog)
                with self.assertRaises(ValueError) as files:
                    self.from_paths(offers, catalog)
                self.assertEqual(str(direct.exception), str(files.exception))
                self.assertNotIn("private", str(direct.exception))

    def test_invalid_offers_take_precedence_over_a_missing_catalog_file(self):
        offers = self.root / "offers.csv"
        offers.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "offers record 1: expected header"):
            monitor_batch.build_packet(offers, self.root / "missing.csv")

    def test_resume_from_bytes_and_export_in_offer_and_catalog_order(self):
        packet = prepare_batch(OFFERS, CATALOG)
        case = packet["cases"]["003"]
        current = json.loads(CURRENT)
        for alias, snapshot in current["comparisons"].items():
            self.assertEqual(comparison(case["offer"], case["catalog"][alias]), snapshot)
        self.assertEqual(record_decision(packet, CURRENT.encode(), self.database), WriteResult.INSERTED)
        pending = {"offer_id": "20", "status": "pending", "catalog_ids": [], "reason": None}
        match = {"offer_id": "003", "status": "match", "catalog_ids": ["Ż-07", "A-02"],
                 "reason": "Dwa wpisy – A1"}
        partial = {"format": "catalogmatch-results-v1", "packet": PACKET, "results": [pending, match]}
        self.assertEqual(build_results(packet, self.database), partial)
        del packet

        resumed = prepare_batch(OFFERS, CATALOG)
        self.assertEqual(build_results(resumed, self.database), partial)
        self.assertEqual(record_decision(resumed, LEGACY.encode(), self.database), WriteResult.INSERTED)
        unresolved = {"offer_id": "20", "status": "unresolved", "catalog_ids": [], "reason": "Różny stan"}
        expected = {**partial, "results": [unresolved, match]}
        self.assertEqual(build_results(resumed, self.database), expected)
        self.assertEqual(monitor_batch.build_results(self.from_paths(OFFERS, CATALOG), self.database), expected)
