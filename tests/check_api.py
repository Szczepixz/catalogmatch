"""Run explicitly with the optional API and api-test dependencies installed."""

import asyncio
from contextlib import closing
import json
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from catalogmatch.api import create_app
from catalogmatch.batch_store import initialize_store, load_batch, store_batch
from catalogmatch.workflow import record_decision
from tests.test_operator_contracts import CATALOG, CURRENT, LEGACY, OFFERS, PACKET


URL = "/v1/batches/" + PACKET


def expected(first="pending", second="pending"):
    return {
        "packet": PACKET,
        "processing_version": "monitor-review-1",
        "offers": [
            {"position": 1, "offer_id": "20", "status": first},
            {"position": 2, "offer_id": "003", "status": second},
        ],
    }


class ProgressTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(tempfile.TemporaryDirectory())
        self.database = Path(directory) / "private-store #1.sqlite"
        self.token = secrets.token_urlsafe(32)
        self.headers = {"Authorization": "Bearer " + self.token}
        self.app = create_app(self.database, self.token)
        self.client = self.enterContext(TestClient(self.app, follow_redirects=False))

    def seed(self):
        initialize_store(self.database)
        key, _ = store_batch(self.database, OFFERS, CATALOG)
        self.assertEqual(key, PACKET)
        return load_batch(self.database, key)

    def get(self, url=URL):
        return self.client.get(url, headers=self.headers)

    def assert_json(self, response, status, body):
        self.assertEqual(response.status_code, status)
        self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(response.headers["content-type"], "application/json")
        self.assertEqual(response.json(), body)

    def assert_error(self, response, status, code):
        self.assert_json(response, status, {"error": {"code": code}})

    def test_progress_revalidates_current_snapshot_without_modifying_store(self):
        batch = self.seed()
        for payload, progress in (
            (None, expected()),
            (CURRENT, expected(second="match")),
            (LEGACY, expected("unresolved", "match")),
        ):
            if payload:
                record_decision(batch, payload.encode(), self.database)
            before = self.database.read_bytes()
            self.assert_json(self.get(), 200, progress)
            self.assertEqual(self.database.read_bytes(), before)

    def test_fresh_interpreter_recovers_from_store_in_isolated_mode(self):
        record_decision(self.seed(), CURRENT.encode(), self.database)
        script = """
import secrets, sys
from fastapi.testclient import TestClient
from catalogmatch.api import create_app
token = secrets.token_urlsafe(32)
with TestClient(create_app(sys.argv[1], token)) as client:
    response = client.get(sys.argv[2], headers={"Authorization": "Bearer " + token})
    response.raise_for_status()
    print(response.text)
"""
        child = subprocess.run(
            [sys.executable, "-I", "-c", script, self.database, URL],
            cwd=self.database.parent, capture_output=True, text=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(json.loads(child.stdout), expected(second="match"))

    def test_configuration_is_required_and_no_store_is_created(self):
        for token in (None, "", " ", "two words", "tökén", "secret\n"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                create_app(self.database, token)
        with self.assertRaises(ValueError):
            create_app("", self.token)
        self.assert_error(self.get(), 500, "store_failure")
        self.assertFalse(self.database.exists())

    def test_authentication_precedes_parameters_body_and_storage(self):
        valid = ("Authorization", "Bearer " + self.token)
        for headers in (
            [], [valid, valid], [valid, ("Authorization", "Bearer other")],
            [("Authorization", "Basic " + self.token)], [("Authorization", "Bearer")],
            [("Authorization", "Bearer wrong")], [("Authorization", "Bearer  " + self.token + ",other")],
        ):
            for url in (URL, "/v1/batches/private-invalid"):
                response = self.client.request("GET", url, headers=headers, content=b"private-body")
                self.assert_error(response, 401, "unauthorized")
                self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.assertFalse(self.database.exists())

    def test_receive_stops_before_unauthorized_body_or_after_first_nonempty_chunk(self):
        async def probe(headers, chunks):
            scope = {
                "type": "http", "method": "GET", "path": URL, "query_string": b"",
                "headers": headers, "scheme": "http", "http_version": "1.1",
            }
            messages = []

            async def receive():
                self.assertTrue(chunks, "unexpected body read")
                return {"type": "http.request", "body": chunks.pop(0), "more_body": True}

            async def send(message):
                messages.append(message)

            await self.app(scope, receive, send)
            self.assertEqual(chunks, [])
            return messages[0]["status"]

        self.assertEqual(asyncio.run(probe([], [])), 401)
        header = (b"authorization", b"Bearer " + self.token.encode())
        self.assertEqual(asyncio.run(probe([header], [b"", b"unexpected"])), 400)

    def test_parameter_errors_unknown_packet_and_routing(self):
        self.seed()
        for packet in ("private-invalid", PACKET.upper(), PACKET[:-1], PACKET + "0", PACKET + "%0A"):
            self.assert_error(self.get("/v1/batches/" + packet), 400, "invalid_parameters")
        body = self.client.request("GET", URL, headers=self.headers, content=b"private-body")
        self.assert_error(body, 400, "invalid_parameters")
        self.assert_error(self.get("/v1/batches/monitor-batch-v1-" + "0" * 64), 404, "not_found")
        for path in (URL + "/", "/openapi.json", "/docs", "/redoc", "/v1/batches"):
            self.assert_error(self.get(path), 404, "not_found")
        wrong_method = self.client.post(URL, headers=self.headers)
        self.assert_error(wrong_method, 405, "method_not_allowed")
        self.assertEqual(wrong_method.headers["allow"], "GET")

    def test_openapi_describes_only_authenticated_progress(self):
        schema = self.app.openapi()
        self.assertEqual(list(schema["paths"]), ["/v1/batches/{packet}"])
        path = schema["paths"]["/v1/batches/{packet}"]
        self.assertEqual(list(path), ["get"])
        operation = path["get"]
        self.assertNotIn("requestBody", operation)
        self.assertEqual(operation["security"], [{"HTTPBearer": []}])
        self.assertEqual(schema["components"]["securitySchemes"]["HTTPBearer"]["scheme"], "bearer")
        responses = operation["responses"]
        self.assertEqual(set(responses), {"200", "400", "401", "404", "409", "4XX", "500", "503"})
        for status, response in responses.items():
            ref = response["content"]["application/json"]["schema"]["$ref"]
            name = "BatchProgress" if status == "200" else "ErrorResponse"
            self.assertEqual(ref, "#/components/schemas/" + name)
        models = schema["components"]["schemas"]
        self.assertEqual(set(models["BatchProgress"]["properties"]), set(expected()))
        self.assertEqual(set(models["OfferProgress"]["properties"]), set(expected()["offers"][0]))

    def test_cli_register_and_damaged_store_are_never_adopted(self):
        batch = self.seed()
        register = self.database.with_name("cli.sqlite")
        record_decision(batch, CURRENT.encode(), register)
        before = register.read_bytes()
        with TestClient(create_app(register, self.token)) as client:
            self.assert_error(client.get(URL, headers=self.headers), 500, "invalid_stored_data")
        self.assertEqual(register.read_bytes(), before)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("DROP TABLE operator_decisions")
        before = self.database.read_bytes()
        self.assert_error(self.get(), 500, "invalid_stored_data")
        self.assertEqual(self.database.read_bytes(), before)

    def test_incompatible_version_corrupt_inputs_and_invalid_decisions_fail_closed(self):
        batch = self.seed()
        for decision in (CURRENT, LEGACY):
            record_decision(batch, decision.encode(), self.database)
        for statement, status, code in (
            ("UPDATE batches SET processing_version='other'", 409, "incompatible_batch"),
            ("UPDATE batches SET processing_version='monitor-review-1', offers_csv=x'FF'",
             500, "invalid_stored_data"),
        ):
            with closing(sqlite3.connect(self.database)) as db, db:
                db.execute(statement)
            self.assert_error(self.get(), status, code)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE batches SET offers_csv=?", (OFFERS,))
            db.execute("UPDATE operator_decisions SET payload='private-payload' WHERE query_id='20'")
        self.assert_error(self.get(), 500, "invalid_stored_data")

    def test_busy_read_can_be_retried_after_lock_release(self):
        self.seed()
        connect = sqlite3.connect
        with closing(connect(self.database)) as blocker:
            blocker.execute("BEGIN EXCLUSIVE")
            with patch("sqlite3.connect", lambda *a, **kw: connect(*a, timeout=0, **kw)):
                self.assert_error(self.get(), 503, "store_busy")
        self.assert_json(self.get(), 200, expected())

    def test_storage_errors_are_classified_by_primary_code(self):
        self.database.write_bytes(b"private-invalid-database" * 10)
        self.assert_error(self.get(), 500, "invalid_stored_data")
        busy = sqlite3.OperationalError("private-message")
        busy.sqlite_errorcode = sqlite3.SQLITE_BUSY_SNAPSHOT
        with patch("catalogmatch.api.load_batch", side_effect=busy):
            self.assert_error(self.get(), 503, "store_busy")

    def test_invalid_projected_status_fails_without_exposing_a_partial_view(self):
        self.seed()
        invalid = {"packet": PACKET, "results": expected(second="private-invalid")["offers"]}
        with patch("catalogmatch.api.project_results", return_value=invalid):
            with TestClient(self.app, raise_server_exceptions=False) as client:
                self.assert_error(client.get(URL, headers=self.headers), 500, "internal_error")

    def test_private_data_stays_out_of_errors_and_application_logs(self):
        with self.assertLogs("catalogmatch.api", level="INFO") as logs:
            self.assert_error(self.get(), 500, "store_failure")
            self.assert_error(self.get("/v1/batches/private-invalid"), 400, "invalid_parameters")
            with patch("catalogmatch.api.load_batch", side_effect=ValueError("private-detail")):
                with TestClient(self.app, raise_server_exceptions=False) as client:
                    self.assert_error(client.get(URL, headers=self.headers), 500, "internal_error")
        captured = "\n".join(logs.output)
        self.assertIn("/v1/batches/{packet}", captured)
        for private in (PACKET, self.token, self.database.name, "private-invalid", "private-detail"):
            self.assertNotIn(private, captured)
