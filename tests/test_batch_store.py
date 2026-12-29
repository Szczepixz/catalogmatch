"""Verify durable batch ownership, recovery and SQLite failure handling."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from catalogmatch.batch import project_results
from catalogmatch.batch_store import (
    BatchLimitExceeded, BatchNotFound, IncompatibleBatch, InvalidBatchStore, InvalidStoredBatch,
    initialize_store, load_batch, record_batch_decision, store_batch,
)
from catalogmatch.review import comparison, validate
from catalogmatch.workflow import (
    InvalidStoredDecision, WriteResult, build_results, prepare_batch, read_decisions, record_decision,
)
from tests.test_operator_contracts import CATALOG, CURRENT, LEGACY, OFFERS, PACKET, cli, rows


class BatchStoreTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.database = self.root / "batches #1.sqlite"
        initialize_store(self.database)

    def batches(self):
        with closing(sqlite3.connect(self.database.as_uri() + "?mode=ro", uri=True)) as db:
            return db.execute(
                "SELECT packet, processing_version, offers_csv, catalog_csv FROM batches"
            ).fetchall()

    def test_explicit_creation_never_adopts_an_existing_file_or_cli_register(self):
        other = self.root / "other.sqlite"
        with closing(sqlite3.connect(other)) as db:
            db.execute("CREATE TABLE unrelated (id INTEGER PRIMARY KEY)")
        register = self.root / "decisions.sqlite"
        packet = prepare_batch(OFFERS, CATALOG)
        record_decision(packet, LEGACY.encode(), register)
        for path in (other, register, self.database):
            with self.subTest(path=path.name):
                original = path.read_bytes()
                with self.assertRaises(FileExistsError):
                    initialize_store(path)
                if path != self.database:
                    with self.assertRaises(InvalidBatchStore):
                        store_batch(path, OFFERS, CATALOG)
                    with self.assertRaises(InvalidBatchStore):
                        load_batch(path, PACKET)
                self.assertEqual(path.read_bytes(), original)
        self.assertEqual(record_decision(packet, CURRENT.encode(), register), WriteResult.INSERTED)
        self.assertEqual(rows(register), [(PACKET, "003", CURRENT), (PACKET, "20", LEGACY)])

    def test_denied_second_table_rolls_back_initialization(self):
        path = self.root / "denied.sqlite"
        connect = sqlite3.connect
        tables = []

        def deny_second_table(action, name, *_):
            if action == sqlite3.SQLITE_CREATE_TABLE:
                tables.append(name)
                if len(tables) == 2:
                    return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        def restricted(*args, **kwargs):
            db = connect(*args, **kwargs)
            db.set_authorizer(deny_second_table)
            return db

        with patch("sqlite3.connect", restricted), self.assertRaises(sqlite3.DatabaseError) as error:
            initialize_store(path)
        self.assertEqual(error.exception.sqlite_errorcode, sqlite3.SQLITE_AUTH)
        with closing(connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            self.assertEqual(db.execute("PRAGMA application_id").fetchone(), (0,))
            self.assertEqual(db.execute("SELECT name FROM sqlite_master").fetchall(), [])
        with self.assertRaises(InvalidBatchStore):
            load_batch(path, PACKET)

    def test_missing_database_unknown_packet_and_damaged_schema_are_distinct(self):
        missing = self.root / "missing.sqlite"
        with self.assertRaises(sqlite3.OperationalError):
            load_batch(missing, PACKET)
        with self.assertRaises(sqlite3.OperationalError):
            store_batch(missing, OFFERS, CATALOG)
        self.assertFalse(missing.exists())
        with self.assertRaises(BatchNotFound):
            load_batch(self.database, PACKET)
        for table in ("batches", "operator_decisions"):
            with self.subTest(table=table):
                damaged = self.root / f"{table}.sqlite"
                initialize_store(damaged)
                with closing(sqlite3.connect(damaged)) as db:
                    db.execute(f"DROP TABLE {table}")
                before = damaged.read_bytes()
                with self.assertRaises(InvalidBatchStore):
                    load_batch(damaged, PACKET)
                with self.assertRaises(InvalidBatchStore):
                    store_batch(damaged, OFFERS, CATALOG)
                self.assertEqual(damaged.read_bytes(), before)

    def test_raw_inputs_are_immutable_and_byte_changes_isolate_decisions(self):
        offers = b"\xef\xbb\xbf" + OFFERS.replace(b"\n", b"\r\n").replace(b"5 ms,\r\n", b'5 ms,"a\r\nb"\r\n')
        catalog = CATALOG.replace(b"\n", b"\r\n")
        self.assertEqual(store_batch(self.database, OFFERS, CATALOG), (PACKET, WriteResult.INSERTED))
        record_decision(load_batch(self.database, PACKET), LEGACY.encode(), self.database)
        expected = [(PACKET, "monitor-review-1", OFFERS, CATALOG)]
        for left, right in (
            (b"\xef\xbb\xbf" + OFFERS, CATALOG), (OFFERS, b"\xef\xbb\xbf" + CATALOG),
            (OFFERS.replace(b"\n", b"\r\n"), CATALOG), (OFFERS, catalog), (offers, catalog),
        ):
            key, outcome = store_batch(self.database, left, right)
            self.assertEqual(outcome, WriteResult.INSERTED)
            expected.append((key, "monitor-review-1", left, right))
            rebuilt = load_batch(self.database, key)
            self.assertEqual(rebuilt, prepare_batch(left, right))
            self.assertEqual(read_decisions(rebuilt, self.database), {})
            if left == offers:
                self.assertEqual(rebuilt["cases"]["20"]["offer"]["description"], "a\r\nb")
        self.assertEqual(store_batch(self.database, OFFERS, CATALOG), (PACKET, WriteResult.UNCHANGED))
        self.assertCountEqual(self.batches(), expected)
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])

    def test_restart_with_only_database_and_packet_reproduces_cli_exports(self):
        key, _ = store_batch(self.database, OFFERS, CATALOG)
        self.assertEqual(key, PACKET)
        packet = load_batch(self.database, key)
        initial = project_results(packet, read_decisions(packet, self.database))
        self.assertEqual([(r["offer_id"], r["status"]) for r in initial["results"]],
                         [("20", "pending"), ("003", "pending")])
        with self.assertRaisesRegex(ValueError, "No imported decisions"):
            build_results(packet, self.database)
        record_decision(packet, CURRENT.encode(), self.database)

        # This interpreter gets neither fixtures, CSV paths nor a rendered packet.
        script = """
import json, sys
from catalogmatch.batch_store import load_batch
from catalogmatch.workflow import build_results
database, key = sys.argv[1:]
packet = load_batch(database, key)
print(json.dumps([packet, build_results(packet, database)]))
"""
        child = subprocess.run(
            [sys.executable, "-S", "-c", script, self.database, key],
            cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        resumed, partial = json.loads(child.stdout)
        self.assertEqual(resumed, packet)
        self.assertEqual(resumed["query_order"], ["20", "003"])
        case = resumed["cases"]["003"]
        self.assertEqual(list(case["catalog_ids"].items()), [("R1", "Ż-07"), ("R2", "A-02"), ("R3", "B-03")])
        self.assertEqual(case["suggestions"], [])
        self.assertEqual(case["shortlist_context"]["empty_reason"], "no_code")
        for alias, snapshot in json.loads(CURRENT)["comparisons"].items():
            self.assertEqual(comparison(case["offer"], case["catalog"][alias]), snapshot)
        self.assertEqual(partial["results"][0]["status"], "pending")
        self.assertEqual(partial["results"][1]["catalog_ids"], ["Ż-07", "A-02"])
        record_decision(resumed, LEGACY.encode(), self.database)
        final = build_results(resumed, self.database)
        self.assertEqual(rows(self.database), [(PACKET, "003", CURRENT), (PACKET, "20", LEGACY)])
        self.check_cli_exports(partial, final)

    def check_cli_exports(self, partial, final):
        """Use the offline path and a separate register for byte comparisons."""
        offers, catalog = self.root / "offers.csv", self.root / "catalog.csv"
        offers.write_bytes(OFFERS)
        catalog.write_bytes(CATALOG)
        form, register = self.root / "form.html", self.root / "cli.sqlite"
        result = cli("monitor_batch", "prepare", offers, catalog, form)
        self.assertEqual(result.returncode, 0, result.stderr)
        for name, payload, snapshot in (("partial", CURRENT, partial), ("final", LEGACY, final)):
            decision, output = self.root / "decision.json", self.root / f"{name}.json"
            decision.write_bytes(payload.encode())
            result = cli("operator_decision_import", decision, form, register)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = cli("monitor_batch", "export", offers, catalog, register, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            expected = (json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n").encode()
            self.assertEqual(output.read_bytes(), expected)
        self.assertEqual(rows(register), rows(self.database))

    def test_validation_and_limits_apply_only_to_the_store(self):
        def table(sample, count):
            header = sample.splitlines(keepends=True)[0]
            return header + b"\n".join(f"{i},,,,,,,example".encode() for i in range(count))

        offers, catalog = table(OFFERS, 100), table(CATALOG, 200)
        max_offers, max_catalog = offers.ljust(65536), catalog.ljust(65536)
        with self.assertRaises(TypeError):
            store_batch(self.database, OFFERS.decode(), CATALOG)
        for left, right in ((OFFERS, OFFERS), (CATALOG, CATALOG), (OFFERS, CATALOG + b"\xff")):
            with self.assertRaises(ValueError):
                store_batch(self.database, left, right)
        for left, right in (
            (max_offers + b"x", CATALOG), (OFFERS, max_catalog + b"x"),
            (table(OFFERS, 101), CATALOG), (OFFERS, table(CATALOG, 201)),
        ):
            prepare_batch(left, right)
            with self.assertRaises(BatchLimitExceeded):
                store_batch(self.database, left, right)
        self.assertEqual(self.batches(), [])
        self.assertEqual(rows(self.database), [])
        key, _ = store_batch(self.database, max_offers, max_catalog)
        cases = load_batch(self.database, key)["cases"]
        self.assertEqual(len(cases), 100)
        self.assertEqual(len(cases["0"]["catalog"]), 200)

    def test_corruption_and_incompatible_processing_never_replace_inputs(self):
        store_batch(self.database, OFFERS, CATALOG)
        for column, value, error in (
            ("offers_csv", b"\xef\xbb\xbf" + OFFERS, InvalidStoredBatch),
            ("catalog_csv", CATALOG + b"\xff", InvalidStoredBatch),
            ("offers_csv", OFFERS.decode(), InvalidStoredBatch),
            ("processing_version", "other", IncompatibleBatch),
        ):
            with self.subTest(column=column), closing(sqlite3.connect(self.database)) as db:
                with db:
                    db.execute(f"UPDATE batches SET {column} = ?", (value,))
                before = self.batches()
                with self.assertRaises(error):
                    load_batch(self.database, PACKET)
                with self.assertRaises(error):
                    store_batch(self.database, OFFERS, CATALOG)
                self.assertEqual(self.batches(), before)
                with db:
                    db.execute("UPDATE batches SET processing_version=?, offers_csv=?, catalog_csv=?",
                               ("monitor-review-1", OFFERS, CATALOG))

    def test_invalid_stored_text_does_not_expose_data(self):
        store_batch(self.database, OFFERS, CATALOG)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE batches SET catalog_csv=CAST(? AS TEXT)", (b"private\xff",))
        with self.assertRaises(InvalidStoredBatch) as error:
            load_batch(self.database, PACKET)
        self.assertNotIn("private", str(error.exception))

    def test_recovered_inputs_do_not_mask_invalid_decisions(self):
        store_batch(self.database, OFFERS, CATALOG)
        record_decision(load_batch(self.database, PACKET), LEGACY.encode(), self.database)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE operator_decisions SET query_id='003'")
        packet = load_batch(self.database, PACKET)
        for read in (read_decisions, build_results):
            with self.assertRaises(InvalidStoredDecision):
                read(packet, self.database)

    def test_service_write_cannot_recreate_store_lost_after_validation(self):
        store_batch(self.database, OFFERS, CATALOG)

        def lose_store(decision, packet):
            validate(decision, packet)
            self.database.rename(self.root / "original.sqlite")

        with patch("catalogmatch.workflow.validate", lose_store), self.assertRaises(sqlite3.OperationalError):
            record_batch_decision(self.database, PACKET, LEGACY)
        self.assertFalse(self.database.exists())

    def test_service_rechecks_store_and_originals_under_write_lock(self):
        for index, (damage, error) in enumerate((
            ("PRAGMA application_id=0", InvalidBatchStore),
            ("DROP TABLE batches", InvalidBatchStore),
            ("DROP TABLE operator_decisions", InvalidBatchStore),
            ("DELETE FROM batches", InvalidStoredBatch),
            ("UPDATE batches SET processing_version='new'", IncompatibleBatch),
            ("UPDATE batches SET offers_csv=x'00'", InvalidStoredBatch),
            ("UPDATE batches SET catalog_csv=x'01'", InvalidStoredBatch),
        )):
            path = self.root / f"case-{index}.sqlite"
            initialize_store(path)
            store_batch(path, OFFERS, CATALOG)

            def change_store(decision, packet):
                validate(decision, packet)
                with closing(sqlite3.connect(path, timeout=0)) as db, db:
                    db.execute("BEGIN EXCLUSIVE")
                    db.execute(damage)

            with self.subTest(damage=damage), patch("catalogmatch.workflow.validate", change_store):
                with self.assertRaises(error):
                    record_batch_decision(path, PACKET, CURRENT)
                if damage == "DROP TABLE operator_decisions":
                    with self.assertRaises(sqlite3.OperationalError):
                        rows(path)
                else:
                    self.assertEqual(rows(path), [])

    def test_two_simultaneous_uploads_create_one_batch(self):
        ready = Barrier(2, timeout=10)

        def submit():
            ready.wait()
            return store_batch(self.database, OFFERS, CATALOG)

        with ThreadPoolExecutor(max_workers=2) as pool:
            pending = [pool.submit(submit) for _ in range(2)]
            self.assertCountEqual([job.result() for job in pending],
                                  [(PACKET, WriteResult.INSERTED), (PACKET, WriteResult.UNCHANGED)])
        self.assertEqual(self.batches(), [(PACKET, "monitor-review-1", OFFERS, CATALOG)])

    def test_busy_writer_and_failed_commit_roll_back_and_allow_retry(self):
        connect = sqlite3.connect
        with closing(connect(self.database)) as blocker:
            for begin in ("BEGIN IMMEDIATE", "BEGIN"):
                with self.subTest(begin=begin), blocker:
                    blocker.execute(begin)
                    blocker.execute("SELECT * FROM batches").fetchall()
                    with patch("sqlite3.connect", lambda *a, **kw: connect(*a, timeout=0, **kw)):
                        with self.assertRaises(sqlite3.OperationalError) as busy:
                            store_batch(self.database, OFFERS, CATALOG)
                    self.assertEqual(busy.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
                self.assertEqual(self.batches(), [])
                self.assertEqual(rows(self.database), [])
        self.assertEqual(store_batch(self.database, OFFERS, CATALOG), (PACKET, WriteResult.INSERTED))
