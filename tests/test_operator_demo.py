import json
import re
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from operator_decision_import import import_decision
from operator_demo import render_demo


class OperatorDemoTests(unittest.TestCase):
    def test_suggested_open_box_unit_can_be_recorded_as_unresolved(self):
        with tempfile.TemporaryDirectory() as directory:
            form = Path(directory) / "review.html"
            export = Path(directory) / "decision.json"
            database = Path(directory) / "decisions.sqlite"
            html = render_demo()
            form.write_text(html, encoding="utf-8")
            embedded = re.search(r'<script type="application/json" id="packet">(.*?)</script>', html, re.S)
            self.assertIsNotNone(embedded)
            packet = json.loads(embedded[1])
            case = packet["cases"]["open-box"]
            self.assertEqual(case["suggestions"], ["A"])
            self.assertNotEqual(case["offer"]["condition"], case["catalog"]["A"]["condition"])
            self.assertEqual(packet["cases"]["model-unknown"]["suggestions"], [])

            decision = {
                "format": "catalogmatch-decision-v1", "packet": packet["version"],
                "query": "open-box", "catalog_ids": case["catalog_ids"],
                "action": "unresolved", "inspected": "A", "references": [],
                "reason": "The suggested reference is new and the offer is open box.",
                "evidence": {"A": {"left": ["condition"], "right": ["condition"], "match": False}},
            }
            export.write_text(json.dumps(decision), encoding="utf-8")
            self.assertEqual(import_decision(export, form, database), "Imported")
            self.assertEqual(import_decision(export, form, database), "Already imported")
            with closing(sqlite3.connect(database)) as connection:
                rows = connection.execute("SELECT payload FROM operator_decisions").fetchall()
            self.assertEqual([json.loads(payload) for payload, in rows], [decision])
