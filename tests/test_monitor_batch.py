"""Offline tests using fictional monitor offers and catalog entries."""

import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing

from deterministic_baseline import project
from monitor_batch import build_packet
from operator_decision_import import import_decision, validate
from title_review_shortlist import suggest_for_review


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "synthetic-monitors"
FIELDS = ",title,manufacturer,model,part_number,condition,response_time,description\n"
OFFERS = "offer_id" + FIELDS
CATALOG = "catalog_id" + FIELDS


class MonitorBatchTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.offers = Path(directory.name) / "offers.csv"
        self.catalog = Path(directory.name) / "catalog.csv"
        for path in (self.offers, self.catalog):
            path.write_bytes((EXAMPLES / path.name).read_bytes())

    def packet(self):
        return build_packet(self.offers, self.catalog)

    def test_examples_keep_full_catalog_and_allow_unresolved_suggestion(self):
        packet = json.loads(json.dumps(self.packet()))
        cases = packet["cases"]
        self.assertEqual(list(cases), ["0001", "0002", "0003"])
        self.assertEqual([case["suggestions"] for case in cases.values()], [["R1"], ["R1"], []])
        for case in cases.values():
            self.assertEqual(case["catalog_ids"], {"R1": "screen-21", "R2": "screen-22"})
            self.assertEqual(list(case["catalog"]), ["R1", "R2"])
            self.assertEqual(case["catalog"]["R2"]["model name"], "LX24-P")
        self.assertEqual(cases["0001"]["offer"]["<page title>"], "Luma LX24, 5 ms")
        conflict = cases["0002"]
        self.assertEqual(conflict["offer"]["condition"], "Open box")
        self.assertEqual(conflict["catalog"]["R1"]["condition"], "New")
        validate({
            "format": "catalogmatch-decision-v1", "packet": packet["version"],
            "query": "0002", "catalog_ids": conflict["catalog_ids"],
            "action": "unresolved", "inspected": "R1", "references": [],
            "reason": "Condition conflict",
            "evidence": {"R1": {"left": ["condition"], "right": ["condition"]}},
        }, packet)

    def test_preserves_decoded_fields_and_distinct_text_ids(self):
        self.offers.write_bytes((
            "\ufeff" + OFFERS.replace("\n", "\r\n")
            + 'Ł1," Ekran ""Luma"", LX24 ",Luma,LX24,000-A,,5 ms,"foo\r\nbar\nbaz "\r\n'
            + "ł1,,,,,,,Minimal description\r\n"
            + "screen-21,,,,,,,Minimal description"
        ).encode())
        cases = self.packet()["cases"]
        self.assertEqual(list(cases), ["Ł1", "ł1", "screen-21"])
        self.assertEqual(cases["Ł1"]["offer"], {
            "<page title>": ' Ekran "Luma", LX24 ', "manufacturer": "Luma",
            "model name": "LX24", "manufacturer part number": "000-A", "condition": "",
            "response time": "5 ms", "description": "foo\r\nbar\nbaz ",
        })
        self.assertEqual(cases["ł1"]["offer"], cases["screen-21"]["offer"])
        self.assertEqual(cases["screen-21"]["suggestions"], [])

    def test_version_binds_exact_bytes_in_role_order_and_ignores_paths(self):
        original = self.packet()
        offers, catalog = self.offers.read_bytes(), self.catalog.read_bytes()
        hashes = [hashlib.sha256(data).hexdigest() for data in (offers, catalog)]
        expected = hashlib.sha256(":".join(hashes).encode("ascii")).hexdigest()
        self.assertEqual(original["version"], "monitor-batch-v1-" + expected)
        self.offers = self.offers.rename(self.offers.with_name("renamed.csv"))
        self.assertEqual(self.packet(), original)
        self.assertEqual(self.offers.read_bytes(), offers)
        self.assertEqual(self.catalog.read_bytes(), catalog)
        for path, data in ((self.offers, offers), (self.catalog, catalog)):
            path.write_bytes(b"\xef\xbb\xbf" + data)
            changed = self.packet()
            self.assertEqual(changed["cases"], original["cases"])
            self.assertNotEqual(changed["version"], original["version"])
            path.write_bytes(data)

    def test_catalog_order_conflicts_and_shortlist_overflow(self):
        rows = [f"item-{i},Other XX90,,,,,,\n" for i in range(26)]
        rows.append("conflict,Luma LX24,Luma,LX24-P,,,,\n")
        for count, expected in ((1, ["R28"]), (2, ["R28", "R29"]),
                                (3, ["R28", "R29", "R30"]), (4, []), (5, [])):
            matches = [f"{i},Luma LX24,,,,,,\n" for i in range(count)]
            self.catalog.write_bytes((CATALOG + "".join(rows + matches)).encode())
            case = self.packet()["cases"]["0001"]
            self.assertEqual(case["suggestions"], expected)
            self.assertEqual(case["shortlist_context"], {
                "empty_reason": None if expected else "overflow", "limit": 3,
                "title_match_count": count + 1, "conflict_fields": ["model"],
                "qualified": [f"R{i}" for i in range(28, 28 + count)],
            })
            self.assertEqual(len(case["catalog"]), 27 + count)
            self.assertEqual(case["catalog_ids"]["R28"], "0")
            self.assertEqual(case["catalog"]["R27"]["model name"], "LX24-P")

    def test_title_code_sets_distinguish_missing_and_unequal_codes(self):
        self.offers.write_bytes((OFFERS + "blank,,Luma,LX24,,,,\n"
                                 "plain,Monitor 1920x1080,Luma,LX24,,,,\n"
                                 "suffix,LX24-UK,Luma,LX24,,,,\n"
                                 "extra,LX24 ZX90,Luma,LX24,,,,\n").encode())
        self.catalog.write_bytes((CATALOG + "base,LX24,Luma,LX24,,,,\n"
                                  "region,LX24-EU,Luma,LX24,,,,\n"
                                  "both,ZX90 LX24 LX24,Luma,LX24,,,,\n").encode())
        cases = self.packet()["cases"]
        for oid, reason in (("blank", "no_code"), ("plain", "no_code"),
                            ("suffix", "no_title_match")):
            with self.subTest(offer=oid):
                self.assertEqual(cases[oid]["suggestions"], [])
                self.assertEqual(cases[oid]["shortlist_context"], {
                    "empty_reason": reason, "title_match_count": 0, "limit": 3,
                    "qualified": [], "conflict_fields": [],
                })
        self.assertEqual(cases["extra"]["suggestions"], ["R3"])
        self.assertEqual(cases["extra"]["shortlist_context"]["title_match_count"], 1)

    def test_conflicts_count_rows_once_and_collect_all_comparable_fields(self):
        self.offers.write_bytes((OFFERS + "q,LX24,Luma,LX24,PN LX24,,,\n").encode())
        self.catalog.write_bytes((CATALOG + "a,LX24,Other,LX24-X,PN LX24,,,\n"
                                  "b,LX24,Luma,LX24,PN-LX24,,,\n"
                                  "c,LX24-X,Other,LX24-X,OTHER,,,\n").encode())
        case = self.packet()["cases"]["q"]
        self.assertEqual(case["suggestions"], [])
        self.assertEqual(case["shortlist_context"], {
            "empty_reason": "identifier_conflict", "title_match_count": 2, "limit": 3,
            "qualified": [], "conflict_fields": ["manufacturer", "model", "part_number"],
        })

    def test_existing_list_api_keeps_missing_and_ambiguous_identifiers_in_order(self):
        offer = project({"<page title>": "LX24", "manufacturer": "Luma"})
        catalog = {
            "R9": project({"<page title>": "LX24", "brand": "A", "manufacturer": "B"}),
            "R1": project({"<page title>": "LX24", "manufacturer": "Other"}),
            "R3": project({"<page title>": "LX24", "manufacturer": "N/A"}),
        }
        self.assertEqual(suggest_for_review(offer, catalog), ["R9", "R3"])

    def test_rejects_bad_headers_swapped_inputs_and_empty_tables(self):
        with self.assertRaisesRegex(ValueError, "offers record 1: expected header"):
            build_packet(self.catalog, self.offers)
        for header in ("", CATALOG.replace("model,", "title,"), CATALOG.replace(",", ";")):
            self.catalog.write_bytes(header.encode())
            with self.assertRaisesRegex(ValueError, "catalog record 1: expected header"):
                self.packet()
        self.catalog.write_bytes(CATALOG.encode())
        with self.assertRaisesRegex(ValueError, "catalog record 2: expected at least one"):
            self.packet()

    def test_invalid_records_report_logical_position_without_data(self):
        prefix = (OFFERS + 'private,"Line one\nLine two",,,,,,\n').encode()
        for row, cause in [
            (b"\n", "expected 8 fields"),
            (b"secret,too few\n", "expected 8 fields"),
            (b"secret,extra,,,,,,,\n", "expected 8 fields"),
            (b"secret,  ,,,,,,\n", "missing product evidence"),
            (b"secret,\x00,,,,,,\n", "NUL"),
            (b"secret,\xff,,,,,,\n", "invalid UTF-8"),
            (b"private,title,,,,,,\n", "duplicate offer_id"),
            (b",title,,,,,,\n", "invalid offer_id"),
            (b" secret,title,,,,,,\n", "invalid offer_id"),
            (b"secret ,title,,,,,,\n", "invalid offer_id"),
            (b"s\tecret,title,,,,,,\n", "invalid offer_id"),
            (b"secret,title,,,,,,\r", "expected LF or CRLF"),
            (b'secret,a"b",,,,,,\n', "quote in unquoted field"),
            (b'secret,"unfinished', "unexpected end"),
            (b'secret,"bad"tail,,,,,,\n', "expected after"),
        ]:
            with self.subTest(row=row):
                self.offers.write_bytes(prefix + row)
                with self.assertRaises(ValueError) as error:
                    self.packet()
                message = str(error.exception)
                self.assertIn("offers record 3:", message)
                self.assertIn(cause, message)
                self.assertNotRegex(message, "private|secret")

    def test_missing_input_identifies_role_without_disclosing_path(self):
        with self.assertRaises(OSError) as error:
            build_packet(self.offers, self.catalog.with_name("confidential.csv"))
        self.assertIn("catalog", str(error.exception))
        self.assertNotIn("confidential", str(error.exception))

    def test_duplicate_catalog_id_fails_even_for_different_products(self):
        self.catalog.write_bytes((CATALOG + "a,LX24,,,,,,\na,LX24-P,,,,,,\n").encode())
        with self.assertRaisesRegex(ValueError, "catalog record 3: duplicate catalog_id"):
            self.packet()


class PrepareTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.form = self.root / "operator form.html"

    def prepare(self, offers=EXAMPLES / "offers.csv", catalog=EXAMPLES / "catalog.csv"):
        return subprocess.run(
            [sys.executable, "-m", "monitor_batch", "prepare", offers, catalog, self.form],
            cwd=EXAMPLES.parents[1], capture_output=True, text=True,
        )

    def read_packet(self):
        html = self.form.read_text(encoding="utf-8")
        match = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
        self.assertIsNotNone(match)
        return json.loads(match[1])

    def test_bad_catalog_leaves_no_html_and_existing_file_is_preserved(self):
        catalog = self.root / "catalog.csv"
        catalog.write_bytes((CATALOG + "private,wrong width\n").encode())
        result = self.prepare(catalog=catalog)
        self.assertEqual(result.returncode, 1)
        self.assertIn("catalog record 2", result.stderr)
        self.assertNotIn("private", result.stderr)
        self.assertFalse(self.form.exists())
        self.form.write_bytes(b"previous review")
        result = self.prepare()
        self.assertEqual(result.returncode, 1)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(self.form.read_bytes(), b"previous review")

    def test_preserves_query_order_and_escapes_html_in_ids_and_fields(self):
        marker = "</script><script>alert(1)</script>"
        offers = self.root / "offers.csv"
        names = ["20", "3", "__proto__", marker]
        offers.write_bytes((OFFERS + "".join(f"{key},Ż5 ms,,,,,,{marker}\n" for key in names)).encode())
        catalog = self.root / "catalog.csv"
        catalog.write_bytes((CATALOG + f"{marker},Display,,,,,,\n").encode())
        result = self.prepare(offers, catalog)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn(marker, self.form.read_text(encoding="utf-8"))
        packet = self.read_packet()
        self.assertEqual(packet["query_order"], names)
        case = packet["cases"][marker]
        self.assertEqual(case["offer"]["description"], marker)
        self.assertEqual(case["catalog_ids"], {"R1": marker})
        self.assertEqual(case["comparisons"]["R1"]["response time"]["offer"],
                         {"field": None, "value": None})

    def test_decision_round_trip_checks_evidence_and_rejects_replacement(self):
        result = self.prepare()
        self.assertEqual(result.returncode, 0, result.stderr)
        packet = self.read_packet()
        case = packet["cases"]["0001"]
        self.assertEqual(case["shortlist_context"]["qualified"], ["R1"])
        self.assertEqual(packet["cases"]["0003"]["shortlist_context"]["empty_reason"],
                         "no_title_match")
        self.assertEqual(set(case["comparisons"]["R1"]), {"condition", "response time"})
        self.assertEqual(case["comparisons"]["R1"]["response time"]["offer"],
                         {"field": "<page title>", "value": "5 ms"})
        decision = {
            "format": "catalogmatch-decision-v1", "packet": packet["version"],
            "query": "0001", "catalog_ids": case["catalog_ids"], "action": "match",
            "references": ["R1"], "inspected": "R1", "reason": "Same model and condition",
            "evidence": {"R1": {"left": ["model name"], "right": ["model name"], "match": True}},
            "comparisons": {"R1": case["comparisons"]["R1"]},
        }
        source = self.root / "decision.json"
        database = self.root / "register.sqlite"

        def submit(**changes):
            source.write_text(json.dumps({**decision, **changes}), encoding="utf-8")
            return import_decision(source, self.form, database)

        with self.assertRaisesRegex(ValueError, "Comparison differs"):
            submit(comparisons={})
        with self.assertRaisesRegex(ValueError, "Missing decision evidence"):
            submit(evidence={})
        self.assertFalse(database.exists())
        self.assertEqual(submit(), "Imported")
        self.assertEqual(submit(), "Already imported")
        with self.assertRaisesRegex(ValueError, "different decision"):
            submit(reason="Changed")
        with closing(sqlite3.connect(database)) as connection:
            rows = connection.execute("SELECT payload FROM operator_decisions").fetchall()
        self.assertEqual([json.loads(payload) for payload, in rows], [decision])
