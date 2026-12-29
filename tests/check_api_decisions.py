"""Exercise the authenticated review workflow from source and the installed wheel."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
import sqlite3
import subprocess
import sys
from threading import Barrier
from unittest.mock import patch

from fastapi.testclient import TestClient

from catalogmatch.api import create_app
from catalogmatch.batch_store import initialize_store
from catalogmatch.review import validate
from tests.check_api import ApiCase, INSPECT, LENGTH, UPLOAD, URL, expected, inspection
from tests.test_operator_contracts import CATALOG, CURRENT, LEGACY, OFFERS, PACKET, cli, reordered_json, rows


DECISIONS = URL + "/decisions"
EXPORT = URL + "/export"
JSON = (b"content-type", b"application/json")
LIMIT = 524288


class DecisionTests(ApiCase):
    def post(self, source=LEGACY, path=DECISIONS):
        body = source.encode() if isinstance(source, str) else source
        return self.client.post(path, headers={**self.headers, "Content-Type": "application/json"}, content=body)

    def send(self, chunks, headers=(JSON,), **kwargs):
        return self.send_events(chunks, headers, path=DECISIONS, **kwargs)

    def test_api_only_restart_completion_and_cli_parity(self):
        initialize_store(self.database)
        files = {"offers": ("offers.csv", OFFERS), "catalog": ("catalog.csv", CATALOG)}
        receipt = self.client.post(UPLOAD, headers=self.headers, files=files)
        self.assertEqual(receipt.status_code, 201)
        self.assertEqual(receipt.headers["location"], URL)
        self.assert_json(self.get(), 200, expected())
        for position, query in enumerate(("20", "003"), 1):
            self.assert_json(self.get(f"{URL}/offers/{position}"), 200, inspection(query))
        self.assert_error(self.get(EXPORT), 409, "no_decisions")
        self.assert_json(self.post(CURRENT), 200, {"outcome": "inserted"})
        for retry in (CURRENT, "\n" + reordered_json(CURRENT)):
            self.assert_json(self.post(retry), 200, {"outcome": "unchanged"})
        for change in ({"reason": "Changed"}, {"references": ["R1", "R2"]}, {"extra": True}):
            self.assert_error(self.post(json.dumps({**json.loads(CURRENT), **change})), 409, "decision_conflict")
        self.assert_json(self.get(), 200, expected(second="match"))
        partial = self.get(EXPORT)
        pending = {"offer_id": "20", "status": "pending", "catalog_ids": [], "reason": None}
        match = {"offer_id": "003", "status": "match", "catalog_ids": ["Ż-07", "A-02"], "reason": "Dwa wpisy – A1"}
        self.assert_json(partial, 200, {"format": "catalogmatch-results-v1", "packet": PACKET,
                                       "results": [pending, match]})

        # A fresh interpreter gets only the store, URL and remaining submission.
        script = """
import secrets, sys
from fastapi.testclient import TestClient
from catalogmatch.api import create_app
database, url = sys.argv[1:]
token = secrets.token_urlsafe(32)
with TestClient(create_app(database, token), headers={"Authorization": "Bearer " + token}) as client:
    def statuses():
        return [r["status"] for r in client.get(url).json()["offers"]]
    assert statuses() == ["pending", "match"]
    response = client.post(url + "/decisions", content=sys.stdin.buffer.read(),
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 200 and response.json() == {"outcome": "inserted"}
    assert statuses() == ["unresolved", "match"]
    export = client.get(url + "/export")
    assert export.status_code == 200 and client.get(url + "/export").content == export.content
    sys.stdout.buffer.write(export.content)
"""
        child = subprocess.run(
            [sys.executable, "-I", "-c", script, self.database, URL],
            cwd=self.database.parent, input=LEGACY.encode(), capture_output=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(self.get(EXPORT).content, child.stdout)
        self.assert_json(self.get(), 200, expected("unresolved", "match"))
        self.compare_cli_exports(partial.content, child.stdout)

    def compare_cli_exports(self, partial, final):
        root = self.database.parent
        offers, catalog = root / "offers.csv", root / "catalog.csv"
        offers.write_bytes(OFFERS)
        catalog.write_bytes(CATALOG)
        form, db = root / "form.html", root / "offline.sqlite"
        result = cli("monitor_batch", "prepare", offers, catalog, form)
        self.assertEqual(result.returncode, 0, result.stderr)
        for label, decision, content in (("partial", CURRENT, partial), ("final", LEGACY, final)):
            source, output = root / "decision.json", root / f"{label}.json"
            source.write_bytes(decision.encode())
            result = cli("operator_decision_import", source, form, db)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = cli("monitor_batch", "export", offers, catalog, db, output)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(content, output.read_bytes())
            self.assertTrue(content.endswith(b"\n"))
            self.assertIn("Ż-07".encode(), content)
        self.assertEqual(rows(db), rows(self.database))

    def test_authentication_and_transport_rejection_precede_receive_and_lookup(self):
        valid = (b"authorization", b"Bearer " + self.token.encode())
        oversized = (LENGTH, b"524289")
        for auth in ([], [valid, valid], [(b"authorization", b"Bearer wrong")]):
            response = self.send([], [oversized], auth=auth)
            self.assert_error(response, 401, "unauthorized")
            self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.assert_error(self.client.get(EXPORT), 401, "unauthorized")
        for headers in ([], [JSON, JSON], [(b"content-type", b"text/json")],
                        [JSON, (b"content-encoding", b"identity")], [JSON, (b"content-encoding", b"gzip")],
                        [(JSON[0], JSON[1] + b"; charset=utf-16")], [(JSON[0], JSON[1] + b"; x=1")]):
            self.assert_error(self.send([], headers), 415, "unsupported_media_type")
        for raw in (b"", b"+0", b"-1", b"0,0", b"\xff", b"1\n", b"0" * 5000 + b"x"):
            self.assert_error(self.send([], [JSON, (LENGTH, raw)]), 400, "invalid_parameters")
        self.assert_error(self.send([], [JSON, oversized, oversized]), 400, "invalid_parameters")
        for length in (oversized, (LENGTH, b"9" * 5000)):
            self.assert_error(self.send([], [JSON, length]), 413, "limit_exceeded")
        self.assertFalse(self.database.exists())

    def test_byte_ceiling_fragmentation_length_mismatch_and_disconnect(self):
        self.seed()
        raw = LEGACY.encode()
        for length in (len(raw) - 1, len(raw) + 1):
            self.assert_error(self.send([raw], [JSON, (LENGTH, str(length).encode())]), 400, "invalid_parameters")
        self.assert_error(self.send([raw, {"type": "http.disconnect"}]), 400, "invalid_json")
        for chunks in ([b"\xff" * (LIMIT + 1)], [raw.ljust(LIMIT), b"", b"x"]):
            for headers in ([JSON], [JSON, (LENGTH, b"1")]):
                self.assert_error(self.send(chunks, headers, more=True), 413, "limit_exceeded")
        self.assertEqual(rows(self.database), [])
        pieces = [raw[i:i+1] for i in range(len(raw))]
        pieces += [{"type": "http.request", "more_body": True}, b" " * (LIMIT - 1 - len(raw))]
        self.assert_json(self.send(pieces), 200, {"outcome": "inserted"})
        headers = [(JSON[0], b'Application/JSON; charset="UTF-8"'), (LENGTH, b"0" * 5000 + b"524288")]
        self.assert_json(self.send([raw.ljust(LIMIT)], headers), 200, {"outcome": "unchanged"})
        self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])

    def test_json_is_strict_utf8_without_bom_or_duplicate_keys(self):
        self.seed()
        ascii_json = json.dumps(json.loads(LEGACY))
        for encoding in ("utf-8-sig", "utf-16", "utf-16-le", "utf-16-be", "utf-32", "utf-32-le", "utf-32-be"):
            self.assert_error(self.post(ascii_json.encode(encoding)), 400, "invalid_json")
        for raw in (b"", b"\xff", b"{", LEGACY + "{}", LEGACY.replace('"extra":', '"extra":0,"extra":')):
            self.assert_error(self.post(raw), 400, "invalid_json")
        for value in ("NaN", "Infinity", "-Infinity", "1e999", r'{"a":1,"\u0061":2}', r'"\ud800"',
                      r'{"\udfff":0}', "[" * 2000 + "]" * 2000):
            self.assert_error(self.post(LEGACY.replace("1.25", value)), 400, "invalid_json")
        self.assertEqual(rows(self.database), [])

    def test_nested_extras_round_trip_or_fail_before_writing_in_both_encodings(self):
        self.seed()
        self.assert_json(self.post(CURRENT), 200, {"outcome": "inserted"})
        partial = self.get(EXPORT).raise_for_status().content
        escaped = json.dumps(json.loads(LEGACY))
        too_deep = "[" * 1000 + "0" + "]" * 1000
        for source in (LEGACY, escaped):
            self.assert_error(self.post(source.replace("1.25", too_deep)), 400, "invalid_json")
            self.assertEqual(rows(self.database), [(PACKET, "003", CURRENT)])
            self.assert_json(self.get(), 200, expected(second="match"))
            self.assertEqual(self.get(EXPORT).content, partial)

        # The decision object itself occupies the first level.
        extra = "[" * 999 + "0" + "]" * 999
        literal = LEGACY.replace("1.25", extra)
        self.assert_json(self.post(escaped.replace("1.25", extra)), 200, {"outcome": "inserted"})
        self.assertEqual(rows(self.database), [(PACKET, "003", CURRENT), (PACKET, "20", literal)])
        final = self.get(EXPORT).raise_for_status().content
        with TestClient(create_app(self.database, self.token), headers=self.headers) as restarted:
            self.assert_json(restarted.get(URL), 200, expected("unresolved", "match"))
            retry = restarted.post(DECISIONS, content=literal.encode(), headers={"Content-Type": "application/json"})
            self.assert_json(retry, 200, {"outcome": "unchanged"})
            self.assertEqual(restarted.get(EXPORT).content, final)

    def test_required_evidence_and_snapshots_use_verified_inputs(self):
        self.seed()
        for source in ("null", "[]", "{}", LEGACY.replace(PACKET, PACKET[:-1] + "0"),
                       LEGACY.replace('"20"', '"0033"'), LEGACY.replace("Ż-07", "private"),
                       LEGACY.replace("Różny stan", " "), LEGACY.replace('"condition"', '"unknown"'),
                       CURRENT.replace("1 ms", "invented"), CURRENT.replace("5 ms", "4 ms"),
                       CURRENT.replace('["R2", "R1"]', '["R1", "R1"]')):
            self.assert_error(self.post(source), 422, "invalid_decision")
        forged = json.loads(LEGACY)
        forged["offer"] = {"manufacturer part number": "invented"}
        forged["evidence"]["R1"]["left"] = ["manufacturer part number"]
        self.assert_error(self.post(json.dumps(forged)), 422, "invalid_decision")
        self.assertEqual(rows(self.database), [])
        decision = json.loads(CURRENT)
        del decision["comparisons"]
        self.assert_json(self.post(json.dumps(decision)), 200, {"outcome": "inserted"})

    def test_route_errors_and_incompatible_batch(self):
        self.seed()
        for key, status, code in (("bad", 400, "invalid_parameters"),
                                  ("monitor-batch-v1-" + "0" * 64, 404, "not_found")):
            self.assert_error(self.post(path=DECISIONS.replace(PACKET, key)), status, code)
            self.assert_error(self.get(EXPORT.replace(PACKET, key)), status, code)
        self.assert_error(self.client.request("GET", EXPORT, headers=self.headers, content=b"x"),
                          400, "invalid_parameters")
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE batches SET processing_version='other'")
        for response in (self.get(EXPORT), self.post()):
            self.assert_error(response, 409, "incompatible_batch")
        self.assertEqual(rows(self.database), [])

    def test_bad_rows_block_whole_snapshots_but_allow_inspection(self):
        self.seed()
        for source in (CURRENT, LEGACY):
            self.assert_json(self.post(source), 200, {"outcome": "inserted"})
        for payload in (LEGACY.encode(), "private-payload", CURRENT, LEGACY.replace("R1", "unknown")):
            with closing(sqlite3.connect(self.database)) as db, db:
                db.execute("UPDATE operator_decisions SET payload=? WHERE query_id='20'", (payload,))
            self.assert_error(self.get(), 500, "invalid_stored_data")
            self.assert_error(self.get(EXPORT), 500, "invalid_stored_data")
            if isinstance(payload, bytes):
                self.assert_error(self.post(), 500, "invalid_stored_data")
                self.assertEqual(rows(self.database)[1], (PACKET, "20", payload))
            self.assert_json(self.get(INSPECT), 200, inspection("003"))
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE operator_decisions SET payload=CAST(x'FF' AS TEXT) WHERE query_id='20'")
        self.assert_error(self.post(), 500, "invalid_stored_data")
        self.assert_error(self.get(EXPORT), 500, "invalid_stored_data")

    def test_missing_store_between_validation_and_write_is_never_recreated(self):
        self.seed()

        def move_database(decision, packet):
            validate(decision, packet)
            self.database.rename(self.database.with_suffix(".backup"))

        with patch("catalogmatch.workflow.validate", move_database):
            self.assert_error(self.post(), 500, "store_failure")
        self.assert_error(self.get(EXPORT), 500, "store_failure")
        self.assertFalse(self.database.exists())

    def test_concurrent_retries_and_conflicts_have_one_winner_per_offer(self):
        self.seed()
        ready = Barrier(2, timeout=10)

        def synchronize(decision, packet):
            validate(decision, packet)
            ready.wait()

        changed = CURRENT.replace("Dwa wpisy", "Changed")
        with patch("catalogmatch.workflow.validate", synchronize), ThreadPoolExecutor(max_workers=2) as pool:
            for first, second in ((LEGACY, LEGACY), (CURRENT, changed)):
                jobs = [pool.submit(self.send, [text.encode()]) for text in (first, second)]
                responses = [job.result() for job in jobs]
                winner = next(i for i, r in enumerate(responses) if r.json().get("outcome") == "inserted")
                self.assert_json(responses[winner], 200, {"outcome": "inserted"})
                if first == second:
                    self.assert_json(responses[1 - winner], 200, {"outcome": "unchanged"})
                else:
                    self.assert_error(responses[1 - winner], 409, "decision_conflict")
                    self.assertEqual(rows(self.database), [
                        (PACKET, "003", (first, second)[winner]), (PACKET, "20", LEGACY),
                    ])

    def test_busy_begin_and_commit_roll_back_before_retry(self):
        self.seed()
        self.assert_json(self.post(), 200, {"outcome": "inserted"})
        connect = sqlite3.connect
        with closing(connect(self.database)) as blocker:
            for begin in ("BEGIN IMMEDIATE", "BEGIN"):
                with self.subTest(begin=begin), blocker:
                    blocker.execute(begin)
                    blocker.execute("SELECT * FROM batches").fetchall()
                    with patch("sqlite3.connect", lambda *a, **kw: connect(*a, timeout=0, **kw)):
                        self.assert_error(self.post(CURRENT), 503, "store_busy")
                self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])
        self.assert_json(self.post(CURRENT), 200, {"outcome": "inserted"})

    def test_failure_after_insert_rolls_back_without_exposing_sql_details(self):
        self.seed()
        self.assert_json(self.post(), 200, {"outcome": "inserted"})
        # RAISE(FAIL) leaves the insert in the transaction until the caller rolls back.
        with closing(sqlite3.connect(self.database)) as db:
            db.execute("""
                CREATE TRIGGER fail_write AFTER INSERT ON operator_decisions
                BEGIN SELECT RAISE(FAIL, 'private-storage-error'); END
            """)
            self.assert_error(self.post(CURRENT), 500, "store_failure")
            self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])
            db.execute("DROP TRIGGER fail_write")
        self.assert_json(self.post(CURRENT), 200, {"outcome": "inserted"})

    def test_lost_success_is_safe_to_retry_after_commit(self):
        self.seed()
        sent = []

        async def disconnect(message):
            sent.append(message["type"])
            self.assertEqual(rows(self.database), [(PACKET, "20", LEGACY)])
            raise OSError("private-disconnect")

        with self.assertRaises(OSError):
            self.send([LEGACY.encode()], send=disconnect)
        self.assertEqual(sent, ["http.response.start"])
        self.assert_json(self.post(), 200, {"outcome": "unchanged"})

    def test_error_logs_and_responses_exclude_private_data(self):
        self.seed()
        with self.assertLogs("catalogmatch.api", level="INFO") as logs:
            self.assert_error(self.post("private-body"), 400, "invalid_json")
            self.assert_error(self.post(LEGACY.replace("20", "private-query")), 422, "invalid_decision")
            self.assert_error(self.get(EXPORT), 409, "no_decisions")
            with TestClient(self.app, raise_server_exceptions=False) as client:
                for name, method, path in (("record_batch_decision", "POST", DECISIONS),
                                           ("build_results", "GET", EXPORT)):
                    with patch("catalogmatch.api." + name, side_effect=ValueError("private-detail")):
                        headers = {**self.headers, "Content-Type": "application/json"}
                        response = client.request(method, path, headers=headers,
                                                  content=LEGACY.encode() if method == "POST" else b"")
                        self.assert_error(response, 500, "internal_error")
        captured = "\n".join(logs.output)
        for route in ("decisions", "export"):
            self.assertIn("/v1/batches/{packet}/" + route, captured)
        for private in (PACKET, self.token, self.database.name, "private-", "Różny", "Ż-07"):
            self.assertNotIn(private, captured)

    def test_openapi_decision_and_export_contracts(self):
        schema = self.app.openapi()
        batch = "/v1/batches/{packet}"
        models = schema["components"]["schemas"]
        for route, method, model in (("/decisions", "post", "DecisionReceipt"), ("/export", "get", "BatchResults")):
            path = schema["paths"][batch + route]
            self.assertEqual(list(path), [method])
            operation = path[method]
            self.assertEqual(operation["security"], [{"HTTPBearer": []}])
            self.assertEqual(operation["parameters"][0]["schema"]["pattern"], "^monitor-batch-v1-[0-9a-f]{64}$")
            statuses = {"200", "400", "401", "404", "409", "500", "503"}
            if method == "post":
                statuses.update({"413", "415", "422"})
                body = operation["requestBody"]
                self.assertTrue(body["required"])
                self.assertEqual(list(body["content"]), ["application/json"])
                fields = body["content"]["application/json"]["schema"]
                self.assertEqual(set(fields["required"]), set(json.loads(LEGACY)) - {"extra"})
                self.assertEqual(fields["properties"]["format"]["const"], "catalogmatch-decision-v1")
                self.assertIn("comparisons", fields["properties"])
            else:
                statuses.add("4XX")
                self.assertNotIn("requestBody", operation)
            self.assertEqual(set(operation["responses"]), statuses)
            for status, response in operation["responses"].items():
                name = model if status == "200" else "ErrorResponse"
                self.assertEqual(response["content"]["application/json"]["schema"]["$ref"],
                                 "#/components/schemas/" + name)
                self.assertEqual(response["headers"]["Cache-Control"]["schema"]["const"], "no-store")
                if status == "401":
                    self.assertEqual(response["headers"]["WWW-Authenticate"]["schema"]["const"], "Bearer")
        self.assertEqual(models["DecisionReceipt"]["properties"]["outcome"]["enum"], ["inserted", "unchanged"])
        self.assertEqual(models["BatchResults"]["properties"]["format"]["const"], "catalogmatch-results-v1")
        self.assertEqual(set(models["ResultRow"]["required"]), {"offer_id", "status", "reason", "catalog_ids"})
