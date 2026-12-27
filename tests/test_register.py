"""Real SQLite transactions and competing writers on temporary registers."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from catalogmatch.register import DecisionConflict, WriteResult, read_rows, store_decision


class RegisterTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.database = Path(directory.name) / "decisions #1.sqlite"

    def test_missing_register_is_not_created_by_a_read(self):
        with self.assertRaises(sqlite3.OperationalError):
            read_rows(self.database, "batch")
        self.assertFalse(self.database.exists())

    def test_failed_statement_rolls_back_even_after_the_row_was_inserted(self):
        store_decision(self.database, "batch", "1", "original")
        with closing(sqlite3.connect(self.database)) as db:
            # FAIL leaves earlier changes in this statement for the caller to roll back.
            db.execute("""CREATE TRIGGER reject AFTER INSERT ON operator_decisions
                          BEGIN SELECT RAISE(FAIL, 'rejected'); END""")
            with self.assertRaises(sqlite3.IntegrityError):
                store_decision(self.database, "batch", "2", "new")
            self.assertEqual(read_rows(self.database, "batch"), [("1", "original")])
            db.execute("DROP TRIGGER reject")
        self.assertEqual(store_decision(self.database, "batch", "2", "new"), WriteResult.INSERTED)

    def test_busy_writer_and_blocked_commit_leave_no_partial_decision(self):
        store_decision(self.database, "batch", "1", "original")
        connect = sqlite3.connect
        with closing(connect(self.database)) as blocker:
            for begin in ("BEGIN IMMEDIATE", "BEGIN"):
                with self.subTest(begin=begin), blocker:
                    blocker.execute(begin)
                    blocker.execute("SELECT * FROM operator_decisions").fetchall()
                    # Only the competing connection fails fast. Keep real file locks.
                    with patch("sqlite3.connect", lambda path: connect(path, timeout=0)):
                        with self.assertRaises(sqlite3.OperationalError) as busy:
                            store_decision(self.database, "batch", "2", "new")
                    self.assertEqual(busy.exception.sqlite_errorcode, sqlite3.SQLITE_BUSY)
                self.assertEqual(read_rows(self.database, "batch"), [("1", "original")])
        self.assertEqual(store_decision(self.database, "batch", "2", "new"), WriteResult.INSERTED)

    def test_operations_close_connections_on_success_and_error(self):
        connect = sqlite3.connect
        opened = []

        def track(*args, **kwargs):
            db = connect(*args, **kwargs)
            opened.append(db)
            return db

        with patch("sqlite3.connect", track):
            store_decision(self.database, "batch", "1", "original")
            read_rows(self.database, "batch")
            with self.assertRaises(DecisionConflict):
                store_decision(self.database, "batch", "1", "replacement")
            empty = self.database.with_name("empty.sqlite")
            empty.touch()
            with self.assertRaises(sqlite3.OperationalError):
                read_rows(empty, "batch")
        self.assertEqual(len(opened), 4)
        for connection in opened:
            with self.assertRaises(sqlite3.ProgrammingError):
                connection.execute("SELECT 1")

    def compete(self, first, second):
        ready = Barrier(2, timeout=10)

        def write(row):
            ready.wait()
            try:
                return store_decision(self.database, *row)
            except DecisionConflict:
                return DecisionConflict

        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(write, (first, second)))

    def test_concurrent_retries_and_conflicts_preserve_the_winning_payload(self):
        row = ("batch", "1", "same")
        self.assertCountEqual(self.compete(row, row), [WriteResult.INSERTED, WriteResult.UNCHANGED])
        contenders = [("batch", "2", text) for text in ("first", "second")]
        outcomes = self.compete(*contenders)
        self.assertCountEqual(outcomes, [WriteResult.INSERTED, DecisionConflict])
        winner = contenders[outcomes.index(WriteResult.INSERTED)]
        self.assertCountEqual(read_rows(self.database, "batch"), [row[1:], winner[1:]])

    def test_independent_offers_and_packets_do_not_conflict(self):
        both = [WriteResult.INSERTED] * 2
        self.assertEqual(self.compete(("a", "1", "one"), ("a", "2", "two")), both)
        self.assertEqual(self.compete(("a", "3", "three"), ("b", "3", "other")), both)
        self.assertCountEqual(read_rows(self.database, "a"), [("1", "one"), ("2", "two"), ("3", "three")])
        self.assertEqual(read_rows(self.database, "b"), [("3", "other")])
