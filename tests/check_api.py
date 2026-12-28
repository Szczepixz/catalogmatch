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
from catalogmatch.review import comparison
from catalogmatch.workflow import record_decision
from tests.test_operator_contracts import CATALOG, COLUMNS, CURRENT, LEGACY, OFFERS, PACKET


URL = "/v1/batches/" + PACKET
INSPECT = URL + "/offers/2"


def expected(first="pending", second="pending"):
    return {
        "packet": PACKET,
        "processing_version": "monitor-review-1",
        "offers": [
            {"position": 1, "offer_id": "20", "status": first},
            {"position": 2, "offer_id": "003", "status": second},
        ],
    }


def inspection(query):
    a1 = {
        "<page title>": "Orbit A1", "manufacturer": "Orbit", "model name": "A1",
        "manufacturer part number": "", "condition": "New", "response time": "5 ms", "description": "",
    }
    b2 = {**a1, "<page title>": "Orbit B2", "model name": "B2", "response time": "1 ms"}
    new = {
        "response time": {"field": "response time", "value": "5 ms"},
        "condition": {"field": "condition", "value": "New"},
    }
    if query == "20":
        offer = {**a1, "condition": "Open box"}
        attributes = {**new, "condition": {"field": "condition", "value": "Open box"}}
    else:
        offer = {**a1, "<page title>": "Orbit A1 5 ms", "response time": "", "description": "\u0085"}
        attributes = {**new, "response time": {"field": "<page title>", "value": "5 ms"}}
    return {
        "packet": PACKET, "query": query, "offer": offer,
        "catalog_order": ["R1", "R2", "R3"],
        "catalog": {"R1": a1, "R2": a1, "R3": b2},
        "catalog_ids": {"R1": "Ż-07", "R2": "A-02", "R3": "B-03"},
        "suggestions": [],
        "shortlist_context": {
            "empty_reason": "no_code", "limit": 3, "title_match_count": 0,
            "qualified": [], "conflict_fields": [],
        },
        "comparisons": {
            "offer": attributes,
            "references": {
                "R1": new, "R2": new,
                "R3": {**new, "response time": {"field": "response time", "value": "1 ms"}},
            },
        },
    }


def snapshots(view):
    sides = view["comparisons"]
    return {
        alias: {
            field: {"offer": sides["offer"][field], "reference": attributes[field]}
            for field in ("response time", "condition")
        }
        for alias, attributes in sides["references"].items()
    }


class BatchReadTests(unittest.TestCase):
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

    def test_inspection_is_exact_and_independent_of_decisions(self):
        batch = self.seed()
        for decision in (None, CURRENT, LEGACY):
            if decision:
                record_decision(batch, decision.encode(), self.database)
            before = self.database.read_bytes()
            self.assert_json(self.get(URL + "/offers/1"), 200, inspection("20"))
            response = self.get(INSPECT)
            self.assert_json(response, 200, inspection("003"))
            self.assertEqual(snapshots(response.json()), json.loads(CURRENT)["comparisons"])
            self.assertEqual(self.database.read_bytes(), before)

    def test_large_offer_attribute_does_not_repeat_per_reference(self):
        initialize_store(self.database)
        catalog = (f"catalog_id,{COLUMNS}\n" + "".join(f"{i},,,,,,,example\n" for i in range(200))).encode()
        sizes = []
        for length in (61440, 61441):
            value = "x" * length
            offers = f"offer_id,{COLUMNS}\nQ,,,,,{value},,\n".encode()
            key, _ = store_batch(self.database, offers, catalog)
            response = self.get(f"/v1/batches/{key}/offers/1")
            self.assertEqual(response.status_code, 200)
            self.assertNotIn("content-encoding", response.headers)
            self.assertEqual(response.content.count(value.encode()), 2)
            sizes.append(len(response.content))
            view = response.json()
            self.assertEqual(view["catalog_order"], [f"R{i}" for i in range(1, 201)])
            self.assertEqual(view["offer"]["condition"], value)
            pairs = snapshots(view)
            self.assertEqual(set(pairs), set(view["catalog_order"]))
            for alias, pair in pairs.items():
                self.assertEqual(pair, comparison(view["offer"], view["catalog"][alias]))
        self.assertEqual(sizes[1] - sizes[0], 2)

    def test_inspection_preserves_raw_text_ids_and_shortlist_context(self):
        initialize_store(self.database)
        offers = (
            f"offer_id,{COLUMNS}\n"
            '00Ż/?#a,"Orbit LX24 1 ms or 2 ms",Orbit,,,  Used  , Item type: ,"</script>\r\nline"\n'
            "3,Orbit LX25,Orbit,,,,,\n"
            "4,Orbit LX24,Other,,,,,\n"
        ).encode()
        for count in (1, 2, 3, 10):
            catalog = (f"catalog_id,{COLUMNS}\n" + "".join(
                f"00{i},Orbit LX24,Orbit,,,,,\n" for i in range(count)
            )).encode()
            key, _ = store_batch(self.database, offers, catalog)
            url = f"/v1/batches/{key}/offers/"
            response = self.get(url + "1")
            self.assertEqual(response.status_code, 200)
            view = response.json()
            self.assertEqual(view["query"], "00Ż/?#a")
            self.assertEqual(view["offer"]["description"], "</script>\r\nline")
            self.assertEqual(view["offer"]["response time"], " Item type: ")
            self.assertEqual(view["comparisons"]["offer"], {
                "condition": {"field": "condition", "value": "  Used  "},
                "response time": {"field": None, "value": None},
            })
            aliases = [f"R{i}" for i in range(1, count + 1)]
            self.assertEqual(view["catalog_order"], aliases)
            self.assertEqual(view["catalog_ids"], {r: f"00{i}" for i, r in enumerate(aliases)})
            self.assertEqual(set(view["catalog"]), set(aliases))
            self.assertEqual(set(view["comparisons"]["references"]), set(aliases))
            self.assertEqual(view["suggestions"], aliases if count <= 3 else [])
            self.assertEqual(view["shortlist_context"], {
                "empty_reason": None if count <= 3 else "overflow", "limit": 3,
                "title_match_count": count, "qualified": aliases, "conflict_fields": [],
            })
        for position, reason, conflicts in (
            ("2", "no_title_match", []), ("3", "identifier_conflict", ["manufacturer"]),
        ):
            view = self.get(url + position).json()
            self.assertEqual(view["suggestions"], [])
            self.assertEqual(view["shortlist_context"]["empty_reason"], reason)
            self.assertEqual(view["shortlist_context"]["conflict_fields"], conflicts)

    def test_position_syntax_and_bounds(self):
        for position in ("0", "01", "-1", "+1", "%201", "1%0A", "1.0", "１", "x"):
            self.assert_error(self.get(URL + "/offers/" + position), 400, "invalid_parameters")
        self.seed()
        for position in ("3", "9" * 5000):
            self.assert_error(self.get(URL + "/offers/" + position), 404, "not_found")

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
import json, secrets, sys
from fastapi.testclient import TestClient
from catalogmatch.api import create_app
token = secrets.token_urlsafe(32)
with TestClient(create_app(sys.argv[1], token)) as client:
    results = []
    for url in sys.argv[2:]:
        response = client.get(url, headers={"Authorization": "Bearer " + token})
        response.raise_for_status()
        results.append(response.json())
    print(json.dumps(results))
"""
        child = subprocess.run(
            [sys.executable, "-I", "-c", script, self.database, URL, INSPECT],
            cwd=self.database.parent, capture_output=True, text=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(json.loads(child.stdout), [expected(second="match"), inspection("003")])

    def test_configuration_is_required_and_no_store_is_created(self):
        for token in (None, "", " ", "two words", "tökén", "secret\n"):
            with self.subTest(token=token), self.assertRaises(ValueError):
                create_app(self.database, token)
        with self.assertRaises(ValueError):
            create_app("", self.token)
        self.assert_error(self.get(), 500, "store_failure")
        self.assert_error(self.get(INSPECT), 500, "store_failure")
        self.assertFalse(self.database.exists())

    def test_authentication_precedes_parameters_body_and_storage(self):
        valid = ("Authorization", "Bearer " + self.token)
        for headers in (
            [], [valid, valid], [valid, ("Authorization", "Bearer other")],
            [("Authorization", "Basic " + self.token)], [("Authorization", "Bearer")],
            [("Authorization", "Bearer wrong")], [("Authorization", "Bearer  " + self.token + ",other")],
        ):
            for url in (URL, INSPECT, "/v1/batches/private-invalid", "/v1/batches/private-invalid/offers/0"):
                response = self.client.request("GET", url, headers=headers, content=b"private-body")
                self.assert_error(response, 401, "unauthorized")
                self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.assertFalse(self.database.exists())

    def test_receive_stops_before_unauthorized_body_or_after_first_nonempty_chunk(self):
        async def probe(url, headers, chunks):
            scope = {
                "type": "http", "method": "GET", "path": url, "query_string": b"",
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

        header = (b"authorization", b"Bearer " + self.token.encode())
        for url in (URL, INSPECT):
            self.assertEqual(asyncio.run(probe(url, [], [])), 401)
            self.assertEqual(asyncio.run(probe(url, [header], [b"", b"unexpected"])), 400)

    def test_parameter_errors_unknown_packet_and_routing(self):
        self.seed()
        for suffix in ("", "/offers/2"):
            for packet in ("private-invalid", PACKET.upper(), PACKET[:-1], PACKET + "0", PACKET + "%0A"):
                self.assert_error(self.get("/v1/batches/" + packet + suffix), 400, "invalid_parameters")
            body = self.client.request("GET", URL + suffix, headers=self.headers, content=b"private-body")
            self.assert_error(body, 400, "invalid_parameters")
            unknown = "/v1/batches/monitor-batch-v1-" + "0" * 64 + suffix
            self.assert_error(self.get(unknown), 404, "not_found")
            wrong_method = self.client.post(URL + suffix, headers=self.headers)
            self.assert_error(wrong_method, 405, "method_not_allowed")
            self.assertEqual(wrong_method.headers["allow"], "GET")
        for path in (URL + "/", INSPECT + "/", URL + "/offers/", "/openapi.json", "/docs", "/redoc", "/v1/batches"):
            self.assert_error(self.get(path), 404, "not_found")

    def test_openapi_describes_only_authenticated_reads(self):
        schema = self.app.openapi()
        batch = "/v1/batches/{packet}"
        offer = batch + "/offers/{position}"
        self.assertEqual(set(schema["paths"]), {batch, offer})
        self.assertEqual(schema["components"]["securitySchemes"]["HTTPBearer"]["scheme"], "bearer")
        for route, model in ((batch, "BatchProgress"), (offer, "OfferInspection")):
            path = schema["paths"][route]
            self.assertEqual(list(path), ["get"])
            operation = path["get"]
            self.assertNotIn("requestBody", operation)
            self.assertEqual(operation["security"], [{"HTTPBearer": []}])
            patterns = {"packet": "^monitor-batch-v1-[0-9a-f]{64}$"}
            if route == offer:
                patterns["position"] = "^[1-9][0-9]*$"
            self.assertEqual({p["name"]: p["schema"]["pattern"] for p in operation["parameters"]}, patterns)
            responses = operation["responses"]
            self.assertEqual(set(responses), {"200", "400", "401", "404", "409", "4XX", "500", "503"})
            for status, response in responses.items():
                ref = response["content"]["application/json"]["schema"]["$ref"]
                name = model if status == "200" else "ErrorResponse"
                self.assertEqual(ref, "#/components/schemas/" + name)
        models = schema["components"]["schemas"]
        self.assertEqual(set(models["BatchProgress"]["properties"]), set(expected()))
        self.assertEqual(set(models["OfferProgress"]["properties"]), set(expected()["offers"][0]))
        view = inspection("003")
        for name, obj in (
            ("OfferInspection", view), ("Product", view["offer"]), ("ShortlistContext", view["shortlist_context"]),
            ("Comparisons", view["comparisons"]), ("ComparisonSide", view["comparisons"]["offer"]),
            ("Attribute", view["comparisons"]["offer"]["condition"]),
        ):
            self.assertEqual(set(models[name]["properties"]), set(obj))
            self.assertEqual(set(models[name]["required"]), set(obj))
            self.assertFalse(models[name]["additionalProperties"])

    def test_cli_register_and_damaged_store_are_never_adopted(self):
        batch = self.seed()
        register = self.database.with_name("cli.sqlite")
        record_decision(batch, CURRENT.encode(), register)
        before = register.read_bytes()
        with TestClient(create_app(register, self.token)) as client:
            self.assert_error(client.get(URL, headers=self.headers), 500, "invalid_stored_data")
            self.assert_error(client.get(INSPECT, headers=self.headers), 500, "invalid_stored_data")
        self.assertEqual(register.read_bytes(), before)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("DROP TABLE operator_decisions")
        before = self.database.read_bytes()
        self.assert_error(self.get(), 500, "invalid_stored_data")
        self.assert_error(self.get(INSPECT), 500, "invalid_stored_data")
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
            self.assert_error(self.get(INSPECT), status, code)
        with closing(sqlite3.connect(self.database)) as db, db:
            db.execute("UPDATE batches SET offers_csv=?", (OFFERS,))
            db.execute("UPDATE operator_decisions SET payload='private-payload' WHERE query_id='20'")
        self.assert_error(self.get(), 500, "invalid_stored_data")
        self.assert_json(self.get(URL + "/offers/1"), 200, inspection("20"))

    def test_busy_read_can_be_retried_after_lock_release(self):
        self.seed()
        connect = sqlite3.connect
        with closing(connect(self.database)) as blocker:
            blocker.execute("BEGIN EXCLUSIVE")
            with patch("sqlite3.connect", lambda *a, **kw: connect(*a, timeout=0, **kw)):
                self.assert_error(self.get(), 503, "store_busy")
                self.assert_error(self.get(INSPECT), 503, "store_busy")
        self.assert_json(self.get(), 200, expected())
        self.assert_json(self.get(INSPECT), 200, inspection("003"))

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

    def test_invalid_inspection_never_exposes_partial_records_or_logs_private_values(self):
        batch = self.seed()
        case = batch["cases"]["003"]
        case["offer"]["description"] = "private-cell"
        case["catalog_ids"]["R1"] = "private-id"
        with self.assertLogs("catalogmatch.api", level="INFO") as logs:
            self.assert_error(self.get(URL + "/offers/private-position"), 400, "invalid_parameters")
            with patch("catalogmatch.api.load_batch", return_value=batch):
                with TestClient(self.app, raise_server_exceptions=False) as client:
                    case["offer"]["private-extra"] = "private-detail"
                    self.assert_error(client.get(INSPECT, headers=self.headers), 500, "internal_error")
                    del case["offer"]["private-extra"]
                    del case["catalog_ids"]["R2"]
                    self.assert_error(client.get(INSPECT, headers=self.headers), 500, "internal_error")
        captured = "\n".join(logs.output)
        self.assertIn("/v1/batches/{packet}/offers/{position}", captured)
        for private in (PACKET, self.token, self.database.name, "private-", "Orbit"):
            self.assertNotIn(private, captured)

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
