"""Run explicitly with the optional API and api-test dependencies installed."""

import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import json
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
import tempfile
from threading import Barrier
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from httpx2 import Response
from python_multipart import MultipartParser
from python_multipart.exceptions import FormParserError

from catalogmatch.api import create_app
from catalogmatch.batch_store import BatchNotFound, initialize_store, load_batch, store_batch
from catalogmatch.review import comparison
from catalogmatch.workflow import record_decision
from tests.test_operator_contracts import CATALOG, COLUMNS, CURRENT, LEGACY, OFFERS, PACKET


TYPE = (b"content-type", b"multipart/form-data; boundary=Ab")
LENGTH = b"content-length"
UPLOAD = "/v1/batches"
URL = UPLOAD + "/" + PACKET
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


class ApiCase(unittest.TestCase):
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
        self.assertNotIn("location", response.headers)

    def send_events(self, chunks, headers=(TYPE,), *, path=UPLOAD, auth=None, more=False, send=None, app=None):
        """One receive per supplied event. No drain or implicit EOF after the last event."""
        scope = {
            "type": "http", "method": "POST", "path": path, "query_string": b"",
            "headers": [*(auth if auth is not None else [(b"authorization", b"Bearer " + self.token.encode())]),
                        *headers],
            "scheme": "http", "http_version": "1.1",
        }
        events = iter(enumerate(chunks, 1))
        messages = []

        async def receive():
            index, chunk = next(events, (None, None))
            self.assertIsNotNone(index, "unexpected receive")
            if isinstance(chunk, BaseException):
                raise chunk
            if callable(chunk):
                return chunk()
            if isinstance(chunk, dict):
                return chunk
            return {"type": "http.request", "body": chunk, "more_body": more or index < len(chunks)}

        async def collect(message):
            messages.append(message)

        asyncio.run((app or self.app)(scope, receive, send or collect))
        self.assertIsNone(next(events, None), "unread test event")
        self.assertEqual([m["type"] for m in messages], ["http.response.start", "http.response.body"])
        start, end = messages
        return Response(start["status"], headers=start["headers"], content=end["body"])


class BatchReadTests(ApiCase):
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
        for path in (URL + "/", INSPECT + "/", URL + "/offers/", "/openapi.json", "/docs", "/redoc", UPLOAD + "/"):
            self.assert_error(self.get(path), 404, "not_found")
        self.assert_error(self.client.post(UPLOAD + "/"), 404, "not_found")
        response = self.get(UPLOAD)
        self.assert_error(response, 405, "method_not_allowed")
        self.assertEqual(response.headers["allow"], "POST")

    def test_openapi_describes_authenticated_reads(self):
        schema = self.app.openapi()
        batch = "/v1/batches/{packet}"
        offer = batch + "/offers/{position}"
        self.assertEqual(set(schema["paths"]), {UPLOAD, batch, offer, batch + "/decisions", batch + "/export"})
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


RECEIPT = {"packet": PACKET, "processing_version": "monitor-review-1"}


def part(name, data, extra=b"", filename=b'"sample.csv"'):
    return (
        b'--Ab\r\nContent-Disposition: form-data; name="' + name + b'"; filename=' + filename
        + b"\r\n" + extra + b"\r\n" + data + b"\r\n"
    )


FIRST = part(b"offers", OFFERS)
SECOND = part(b"catalog", CATALOG)
CLOSE = b"--Ab--"
BODY = FIRST + SECOND + CLOSE


def table(sample, rows=1, size=0):
    header = sample.splitlines(keepends=True)[0]
    return (header + b"\n".join(f"{i},,,,,,,example".encode() for i in range(rows))).ljust(size)


class UploadTests(ApiCase):
    def post(self, offers=OFFERS, catalog=CATALOG):
        return self.client.post(UPLOAD, headers=self.headers, files={
            "offers": ("a.csv", offers, "text/csv"), "catalog": ("b.csv", catalog, "text/csv"),
        })

    def rows(self):
        with closing(sqlite3.connect(self.database)) as db:
            return (
                db.execute("SELECT * FROM batches ORDER BY packet").fetchall(),
                db.execute("SELECT * FROM operator_decisions ORDER BY packet, query_id").fetchall(),
            )

    def assert_receipt(self, response, status, packet=PACKET):
        self.assert_json(response, status, {**RECEIPT, "packet": packet})
        self.assertEqual(response.headers["location"], UPLOAD + "/" + packet)

    def test_authentication_and_envelope_never_touch_body_or_store(self):
        valid = (b"authorization", b"Bearer " + self.token.encode())
        oversized = (LENGTH, b"147457")
        with (
            patch("catalogmatch.upload.MultipartParser") as parser,
            patch("catalogmatch.api.store_batch") as store,
        ):
            with patch("catalogmatch.api.read_upload") as reader:
                for auth in (
                    [], [valid, valid], [valid, (b"authorization", b"Bearer other")],
                    *([(b"authorization", value)] for value in (
                        b"Bearer", b"Basic " + self.token.encode(), b"Bearer wrong", b"Bearer \xff",
                        b"Bearer  " + self.token.encode() + b",other",
                    )),
                ):
                    for headers in ((TYPE, oversized), (TYPE, TYPE, oversized, (b"content-encoding", b"gzip"))):
                        response = self.send_events([], headers, auth=auth)
                        self.assert_error(response, 401, "unauthorized")
                        self.assertEqual(response.headers["www-authenticate"], "Bearer")
                reader.assert_not_called()
            for headers in ([], [(b"content-type", b"text/csv")], [TYPE, (b"content-encoding", b"identity")]):
                self.assert_error(self.send_events([], headers), 415, "unsupported_media_type")
            self.assert_error(self.send_events([], [TYPE, TYPE]), 400, "invalid_multipart")
            for params in (
                b"", b";", b"; boundary=", b'; boundary=""', b"; boundary=a; BOUNDARY=b",
                b"; boundary=a; x=y", b"; boundary*=a", b"; boundary=a:b", b"; boundary=" + b"x" * 71,
                b'; boundary="Ab "', b'; boundary="Ab', b'; boundary="Ab";', b'; boundary="\xff"',
                b'; boundary="a;b"', b'; boundary="a@b"', b'; boundary="a"b',
            ):
                header = (b"content-type", b"multipart/form-data" + params)
                self.assert_error(self.send_events([], [header, oversized]), 400, "invalid_multipart")
            for length in (b"", b"+0", b"-1", b"34,34", b"1 0", b"\xff", b"1\n", b"0" * 5000 + b"x"):
                self.assert_error(self.send_events([], [TYPE, (LENGTH, length)]), 400, "invalid_parameters")
            zero = (LENGTH, b"0")
            self.assert_error(self.send_events([], [TYPE, zero, zero]), 400, "invalid_parameters")
            for length in (b"147457", b"9" * 5000):
                self.assert_error(self.send_events([], [TYPE, (LENGTH, length)]), 413, "limit_exceeded")
            parser.assert_not_called()
            store.assert_not_called()
        self.assertFalse(self.database.exists())

    def test_invalid_framing_headers_and_parts_never_reach_store(self):
        invalid = [
            b"", CLOSE, FIRST + CLOSE, SECOND + CLOSE, FIRST + FIRST + CLOSE, BODY[:-1], BODY + b"\r",
            BODY + b"\n", BODY + b"\r\n\r\n", BODY + b"extra" + CLOSE, BODY + SECOND + CLOSE,
            FIRST + SECOND + b"--Ab\r\nCont", FIRST + SECOND + FIRST + CLOSE,
            FIRST + b"--Ab\r\nBad@private: header\r\n\r\n" + CLOSE,
            FIRST + SECOND.replace(b"\r\n\r\n", b"\r\n\n") + CLOSE,
            BODY.replace(b"--Ab\r\n", b"--Ab\n", 1),
            BODY.replace(b"Content-Disposition:", b"Other:", 1),
            BODY.replace(b"form-data", b"attachment", 1),
            BODY.replace(b"; filename=", b"; filename*=", 1),
            BODY.replace(b"; filename=", b'; name="offers"; filename=', 1),
            BODY.replace(b"; filename=", b'; FILENAME=a; filename=', 1),
            BODY.replace(b"; filename=", b'; unexpected=a; filename=', 1),
            BODY.replace(b'name="offers"', b'name="Offers"'),
            BODY.replace(b'name="offers"', b'name="unknown"'),
            BODY.replace(b'name="offers"', b'name="offers'),
            BODY.replace(b'filename="sample.csv"', b'filename=""', 1),
            BODY.replace(b'; filename="sample.csv"', b"", 1),
            FIRST + SECOND.replace(b'; filename="sample.csv"', b"") + CLOSE,
        ]
        for extra in (
            b"content-disposition: form-data; name=offers; filename=x", b"Content-Encoding: gzip",
            b"Content-Transfer-Encoding: base64", b"Transfer-Encoding: chunked", b"Content-Type: Multipart/mixed",
            b"Content-Type: bad", b"Content-Type: text/csv; x=", b"Content-Type: text/plain\r\ncontent-type: x/y",
            b"X: \x00", b"X: a\nb", b"X: " + b"a" * 4222, b"X: a\r\n" * 7 + b"X: a",
        ):
            invalid.append(FIRST + part(b"catalog", CATALOG, extra + b"\r\n") + CLOSE)
        with patch("catalogmatch.api.store_batch") as store:
            for index, body in enumerate(invalid):
                with self.subTest(case=index):
                    self.assert_error(self.send_events([body]), 400, "invalid_multipart")
            for ending in (b"wrong", b"\rX", b"\r\n--Ab--"):
                self.assert_error(self.send_events([BODY, ending], more=True), 400, "invalid_multipart")
            store.assert_not_called()

    def test_fragmentation_metadata_padding_and_byte_identity(self):
        offers = OFFERS.replace(b"Open box", b'"line\r\n--Ab-Z\r\n--Ab!x\r\n--A\r\nend"')
        extra = b"X: " + b"a" * 4221 + b"\r\n" + b"X: a\r\n" * 5 + b'Content-Type: text/csv; x="a;b"\r\n'
        left = part(b"offers", offers, extra, b"token").replace(
            b'form-data; name="offers"; filename=token', b'FORM-DATA; FILENAME=token; Name=offers'
        )
        right = part(b"catalog", CATALOG, b"--Ab--note: ignored\r\n", filename=b'"../private;name.csv"')
        body = b"preamble\r\n" + left.replace(b"--Ab\r\n", b"--Ab \t\r\n", 1) + right + CLOSE + b"\r\n"
        headers = [(b"content-type", b'Multipart/Form-Data; BOUNDARY="Ab"'),
                   (LENGTH, b"\t" + b"0" * 5000 + str(len(body)).encode() + b" ")]
        for index, chunks in enumerate((
            [body], [bytes([byte]) for byte in body],
            [body[:17], b"", body[17:-4], body[-4:-1], body[-1:], {"type": "http.request"}],
        )):
            self.database = self.database.with_name(f"parts-{index}.sqlite")
            initialize_store(self.database)
            with patch("catalogmatch.api.store_batch", wraps=store_batch) as store:
                response = self.send_events(chunks, headers, app=create_app(self.database, self.token))
                store.assert_called_once_with(self.database, offers, CATALOG)
            packet = response.json()["packet"]
            self.assert_receipt(response, 201, packet)
            self.assertEqual(self.rows(), ([(packet, "monitor-review-1", offers, CATALOG)], []))
        boundary = b"a b:?"
        self.assert_receipt(self.send_events(
            [BODY.replace(b"--Ab", b"--" + boundary)],
            [(b"content-type", b'multipart/form-data; boundary="a b:?"')],
            app=create_app(self.database, self.token),
        ), 201)

    def test_actual_body_limit_including_framing_and_length_mismatch(self):
        initialize_store(self.database)
        offers, catalog = table(OFFERS, 100, 65536), table(CATALOG, 200, 65536)
        boundary = b"b" * 70
        header = (b"content-type", b"multipart/form-data; boundary=" + boundary)
        mime = b"Content-Type: application/octet-stream; x="

        def maximum(name, data, char, pad):
            return part(name, data, mime + char * pad + b"\r\n", b'"' + char * 4000 + b'"')

        def body(delta):
            raw = (maximum(b"offers", offers, b"a", 3971)
                   + maximum(b"catalog", catalog, b"b", 3972 + delta) + CLOSE + b"\r\n")
            return raw.replace(b"--Ab", b"--" + boundary)

        below, exact, excess = (body(i) for i in (-1, 0, 1))
        self.assertEqual(list(map(len, (below, exact, excess))), [147455, 147456, 147457])
        response = self.send_events([below], [header])
        packet = response.json()["packet"]
        self.assert_receipt(response, 201, packet)
        for headers in ([header], [header, (LENGTH, b"147456")]):
            self.assert_receipt(self.send_events([exact[:-1], b"", exact[-1:]], headers), 200, packet)
        before = self.rows()
        self.assertEqual(before, ([(packet, "monitor-review-1", offers, catalog)], []))

        writes = []
        write = MultipartParser.write

        def track(parser, chunk):
            writes.append(len(chunk))
            return write(parser, chunk)

        with patch.object(MultipartParser, "write", track), patch("catalogmatch.api.store_batch") as store:
            for headers in ([header], [header, (LENGTH, b"1")]):
                for chunks in ([excess], [excess[:-1], b"", excess[-1:]], [exact, b"x"], [excess[:500], excess[500:]]):
                    writes.clear()
                    self.assert_error(self.send_events(chunks, headers, more=True), 413, "limit_exceeded")
                    self.assertEqual(sum(writes), sum(map(len, chunks[:-1])))
            for payload, length in ((below, b"147456"), (exact, b"147455"), (below, b"0")):
                response = self.send_events([payload], [header, (LENGTH, length)])
                self.assert_error(response, 400, "invalid_parameters")
            store.assert_not_called()
        self.assertEqual(self.rows(), before)

    def test_independent_byte_and_row_limits_and_preparation_order(self):
        initialize_store(self.database)
        for size in (65535, 65536):
            for pair in ((table(OFFERS, size=size), CATALOG), (OFFERS, table(CATALOG, size=size))):
                response = self.post(*pair)
                self.assert_receipt(response, 201, response.json()["packet"])
        for offers, catalog in ((99, 199), (100, 200)):
            response = self.post(table(OFFERS, offers), table(CATALOG, catalog))
            self.assert_receipt(response, 201, response.json()["packet"])
        before = self.rows()
        with patch("catalogmatch.api.store_batch") as store:
            for prefix, role in ((b"", b"offers"), (FIRST, b"catalog")):
                chunk = prefix + part(role, b"x" * 65537)[:-2]
                self.assert_error(self.send_events([chunk[:-1], chunk[-1:]], more=True), 413, "limit_exceeded")
            store.assert_not_called()
        with patch("catalogmatch.batch_store.assemble_packet") as assemble:
            self.assert_error(self.post(table(OFFERS, 101), CATALOG), 413, "limit_exceeded")
            self.assert_error(self.post(OFFERS, table(CATALOG, 201)), 413, "limit_exceeded")
            self.assert_error(self.post(table(OFFERS, 101), b"bad"), 422, "invalid_csv")
            assemble.assert_not_called()
        self.assertEqual(self.rows(), before)

    def test_invalid_csv_never_inserts_either_file(self):
        batch = self.seed()
        record_decision(batch, CURRENT.encode(), self.database)
        before = self.rows()
        for bad in (
            b"", CATALOG, b"wrong\n", OFFERS.splitlines(keepends=True)[0], OFFERS + b"bad,width\n",
            OFFERS + b'5,"unclosed', OFFERS + b'5,qu"ote,,,,,,\n', OFFERS + b"5,,,,,,,\n",
            OFFERS + b"003,private-id,,,,,,\n", OFFERS + b" 1,x,,,,,,\n", OFFERS + b"1,x,,,,,,\r",
            OFFERS.replace(b"Orbit", b"\x00"), OFFERS.replace(b"Orbit", b"\xff"),
        ):
            self.assert_error(self.post(bad), 422, "invalid_csv")
        for bad in (b"", OFFERS, CATALOG + b"\xff"):
            self.assert_error(self.post(OFFERS, bad), 422, "invalid_csv")
        self.assert_error(self.post(CATALOG, OFFERS), 422, "invalid_csv")
        self.assertEqual(self.rows(), before)

    def test_parser_closed_on_every_exit_and_no_transaction_during_receive(self):
        initialize_store(self.database)
        closed = []
        close = MultipartParser.close

        def track(parser):
            closed.append(parser)
            return close(parser)

        def stalled():
            with closing(sqlite3.connect(self.database, timeout=0)) as writer:
                writer.execute("BEGIN EXCLUSIVE")
            return {"type": "http.request"}

        with (
            patch.object(MultipartParser, "close", track),
            patch("tempfile.SpooledTemporaryFile", side_effect=AssertionError("unexpected spool")),
            patch("catalogmatch.api.store_batch", wraps=store_batch) as store,
        ):
            for prefix in (b"", FIRST[:-20], FIRST + b"--Ab\r\n", FIRST + SECOND[:-10], BODY):
                for event in ({"type": "http.disconnect"}, asyncio.CancelledError(), OSError("private-io")):
                    count = len(closed)
                    if isinstance(event, BaseException):
                        with self.assertRaises(type(event)):
                            self.send_events([prefix, event])
                    else:
                        self.assert_error(self.send_events([prefix, event]), 400, "invalid_multipart")
                    self.assertEqual(len(closed), count + 1)
            for body, status, code in (
                (b"--Ab\r\n@: x", 400, "invalid_multipart"), (FIRST, 400, "invalid_multipart"),
                (BODY + b"x", 400, "invalid_multipart"), (b"x" * 147457, 413, "limit_exceeded"),
                (part(b"offers", b"x" * 65537), 413, "limit_exceeded"),
            ):
                count = len(closed)
                self.assert_error(self.send_events([body]), status, code)
                self.assertEqual(len(closed), count + 1)
            store.assert_not_called()
            self.assertEqual(self.rows(), ([], []))
            self.assert_receipt(self.send_events([BODY, stalled]), 201)
            self.assertEqual(len(closed), count + 2)
            self.assertEqual(len(set(closed)), len(closed))
            store.assert_called_once_with(self.database, OFFERS, CATALOG)
        self.assertEqual(list(self.database.parent.iterdir()), [self.database])

    def test_parser_short_write_and_failed_finalization(self):
        with patch("catalogmatch.api.store_batch") as store:
            with patch.object(MultipartParser, "write", return_value=len(BODY) - 1):
                self.assert_error(self.send_events([BODY]), 400, "invalid_multipart")
            with patch.object(MultipartParser, "finalize", side_effect=FormParserError("private")):
                self.assert_error(self.send_events([BODY]), 400, "invalid_multipart")
            store.assert_not_called()

    def test_exact_commit_reordered_retries_and_fresh_process(self):
        initialize_store(self.database)
        self.headers.update({"Host": "private-host", "X-Forwarded-Host": "private-forwarded"})
        response = self.post()
        self.assert_receipt(response, 201)
        location = response.headers["location"]
        self.assert_json(self.get(location), 200, expected())
        self.assert_json(self.get(location + "/offers/2"), 200, inspection("003"))
        batch = load_batch(self.database, PACKET)
        decisions = []
        for decision in (CURRENT, LEGACY):
            record_decision(batch, decision.encode(), self.database)
            decisions.append((PACKET, json.loads(decision)["query"], decision))
            retry = self.client.post(UPLOAD, headers=self.headers, files=[
                ("catalog", ("../../private", CATALOG, "application/octet-stream")),
                ("offers", ("other.txt", OFFERS, "text/plain")),
            ])
            self.assert_receipt(retry, 200)
            self.assertEqual(self.rows(), ([(PACKET, "monitor-review-1", OFFERS, CATALOG)], decisions))
        script = """
import json, secrets, sys
from fastapi.testclient import TestClient
from catalogmatch.api import create_app
token = secrets.token_urlsafe(32)
with TestClient(create_app(sys.argv[1], token)) as client:
    r = client.post("/v1/batches", content=sys.stdin.buffer.read(), headers={
        "Authorization": "Bearer " + token, "Content-Type": "multipart/form-data; boundary=Ab",
    })
    print(json.dumps([r.status_code, r.headers["location"], r.headers["cache-control"], r.json()]))
"""
        child = subprocess.run(
            [sys.executable, "-I", "-c", script, self.database], cwd=self.database.parent,
            input=SECOND + FIRST + CLOSE, capture_output=True,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(json.loads(child.stdout), [200, URL, "no-store", RECEIPT])
        self.assertEqual(self.rows(), ([(PACKET, "monitor-review-1", OFFERS, CATALOG)], decisions))
        self.assert_json(self.get(), 200, expected("unresolved", "match"))

    def test_originals_define_distinct_batches(self):
        batch = self.seed()
        record_decision(batch, CURRENT.encode(), self.database)
        originals = {PACKET: (OFFERS, CATALOG)}
        for index, sample in enumerate((OFFERS, CATALOG)):
            for change in (
                b"\xef\xbb\xbf" + sample, sample.replace(b"\n", b"\r\n"),
                sample.replace(b"Orbit A1", b'"a\r\nb"', 1), sample.replace(b"Orbit", "Łódź".encode(), 1),
                sample.replace(b"Orbit", b"Other", 1),
            ):
                pair = [OFFERS, CATALOG]
                pair[index] = change
                response = self.post(*pair)
                self.assertEqual(response.status_code, 201)
                packet = response.json()["packet"]
                self.assert_receipt(response, 201, packet)
                self.assertNotIn(packet, originals)
                originals[packet] = tuple(pair)
                self.assert_json(self.get(response.headers["location"]), 200, {**expected(), "packet": packet})
        batches, decisions = self.rows()
        self.assertEqual({key: (left, right) for key, _, left, right in batches}, originals)
        self.assertEqual(decisions, [(PACKET, "003", CURRENT)])

    def test_simultaneous_requests_converge(self):
        initialize_store(self.database)
        ready = Barrier(2, timeout=10)

        def synchronized_write(*args):
            ready.wait()
            return store_batch(*args)

        with patch("catalogmatch.api.store_batch", synchronized_write), ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(self.send_events, [BODY]) for _ in range(2)]
            responses = sorted((job.result() for job in jobs), key=lambda r: r.status_code)
        self.assert_receipt(responses[0], 200)
        self.assert_receipt(responses[1], 201)
        self.assertEqual(self.rows(), ([(PACKET, "monitor-review-1", OFFERS, CATALOG)], []))

    def test_busy_begin_and_commit_preserve_prior_rows_and_allow_retry(self):
        batch = self.seed()
        record_decision(batch, LEGACY.encode(), self.database)
        before = self.rows()
        connect = sqlite3.connect
        other = table(OFFERS)
        with closing(connect(self.database)) as blocker:
            for begin in ("BEGIN IMMEDIATE", "BEGIN"):
                with blocker:
                    blocker.execute(begin)
                    blocker.execute("SELECT * FROM batches").fetchall()
                    with patch("sqlite3.connect", lambda *a, **kw: connect(*a, timeout=0, **kw)):
                        self.assert_error(self.post(other), 503, "store_busy")
                self.assertEqual(self.rows(), before)
        response = self.post(other)
        self.assert_receipt(response, 201, response.json()["packet"])
        self.assertEqual(self.rows()[1], before[1])

    def test_storage_and_decision_isolation(self):
        self.assert_error(self.post(), 500, "store_failure")
        self.assertFalse(self.database.exists())
        batch = self.seed()
        register = self.database.with_name("cli.sqlite")
        record_decision(batch, CURRENT.encode(), register)
        before = register.read_bytes()
        self.assert_error(self.send_events([BODY], app=create_app(register, self.token)), 500, "invalid_stored_data")
        self.assertEqual(register.read_bytes(), before)
        record_decision(batch, CURRENT.encode(), self.database)
        with closing(sqlite3.connect(self.database)) as db:
            with db:
                db.execute("UPDATE operator_decisions SET payload='private-payload'")
            original = self.rows()
            self.assert_receipt(self.post(), 200)
            self.assertEqual(self.rows(), original)
            self.assert_error(self.get(), 500, "invalid_stored_data")
            with patch("catalogmatch.batch_store._read_pair", side_effect=BatchNotFound):
                self.assert_error(self.post(), 500, "invalid_stored_data")
            for sql, status, code in (
                ("UPDATE batches SET processing_version='private-version'", 409, "incompatible_batch"),
                ("UPDATE batches SET processing_version='monitor-review-1', catalog_csv=x'FF'", 500, "invalid_stored_data"),
                ("ALTER TABLE batches RENAME COLUMN offers_csv TO wrong", 500, "invalid_stored_data"),
            ):
                with db:
                    db.execute(sql)
                before = self.rows()
                self.assert_error(self.post(), status, code)
                self.assertEqual(self.rows(), before)

    def test_safe_errors_and_logs_including_parser_warnings_and_failed_projection(self):
        initialize_store(self.database)
        with self.assertLogs(level="INFO") as logs:
            for body in (b"--Ab\r\nBad@: private-header", FIRST + b"--Ab\r\nBad@: private-header"):
                self.assert_error(self.send_events([body]), 400, "invalid_multipart")
            private = part(b"offers", b"private-cell", filename=b'"private-file"')
            self.assert_error(self.send_events([private + SECOND + CLOSE]), 422, "invalid_csv")
            with TestClient(self.app, raise_server_exceptions=False) as client:
                def post():
                    return client.post(UPLOAD, content=BODY, headers={
                        **self.headers, "Content-Type": "multipart/form-data; boundary=Ab",
                    })

                with patch("catalogmatch.api.store_batch", side_effect=ValueError("private-SQL")):
                    self.assert_error(post(), 500, "internal_error")
                self.assertEqual(self.rows(), ([], []))
                with patch("catalogmatch.api.PROCESSING_VERSION", "private-version"):
                    self.assert_error(post(), 500, "internal_error")
                self.assertEqual(self.rows(), ([(PACKET, "monitor-review-1", OFFERS, CATALOG)], []))
                self.assert_receipt(post(), 200)
        captured = "\n".join(logs.output)
        self.assertIn("/v1/batches 400 invalid_multipart", captured)
        for value in (PACKET, self.token, "private-", "Orbit", "python_multipart", "Found invalid character"):
            self.assertNotIn(value, captured)
        for record in logs.records:
            if record.name.startswith("catalogmatch"):
                self.assertRegex(record.getMessage(), r"^/v1/batches (400 invalid_multipart|422 invalid_csv|500 internal_error)$")
                self.assertIsNone(record.exc_info)

    def test_lost_response_after_commit_never_sends_twice(self):
        initialize_store(self.database)
        sent = []

        async def drop(message):
            sent.append(message["type"])
            raise OSError("private-disconnect")

        with self.assertRaises(OSError):
            self.send_events([BODY], send=drop)
        self.assertEqual(sent, ["http.response.start"])
        self.assertEqual(self.rows(), ([(PACKET, "monitor-review-1", OFFERS, CATALOG)], []))
        self.assert_receipt(self.post(), 200)

    def test_openapi_upload_contract(self):
        schema = self.app.openapi()
        path = schema["paths"][UPLOAD]
        self.assertEqual(list(path), ["post"])
        operation = path["post"]
        self.assertEqual(operation["security"], [{"HTTPBearer": []}])
        self.assertEqual(operation["requestBody"], {
            "required": True, "content": {"multipart/form-data": {"schema": {
                "type": "object", "required": ["offers", "catalog"], "additionalProperties": False,
                "properties": {k: {"type": "string", "format": "binary"} for k in ("offers", "catalog")},
            }}},
        })
        responses = operation["responses"]
        self.assertEqual(set(responses), {"200", "201", "400", "401", "409", "413", "415", "422", "500", "503"})
        for status, response in responses.items():
            success = status in ("200", "201")
            model = "BatchReceipt" if success else "ErrorResponse"
            self.assertEqual(response["content"]["application/json"]["schema"]["$ref"], "#/components/schemas/" + model)
            headers = response["headers"]
            self.assertEqual(headers["Cache-Control"]["schema"]["const"], "no-store")
            self.assertEqual("Location" in headers, success)
            self.assertEqual("WWW-Authenticate" in headers, status == "401")
        self.assertEqual(responses["401"]["headers"]["WWW-Authenticate"]["schema"]["const"], "Bearer")
        receipt = schema["components"]["schemas"]["BatchReceipt"]
        self.assertFalse(receipt["additionalProperties"])
        self.assertEqual(set(receipt["properties"]), set(RECEIPT))
        self.assertEqual(set(receipt["required"]), set(RECEIPT))
        self.assertEqual(receipt["properties"]["packet"]["pattern"], "^monitor-batch-v1-[0-9a-f]{64}$")
        self.assertEqual(receipt["properties"]["processing_version"]["const"], "monitor-review-1")
