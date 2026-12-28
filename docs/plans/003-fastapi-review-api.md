# Stage 003 — FastAPI for operator review

| Revision | Date | Selected task | Status | Baseline |
| --- | --- | --- | --- | --- |
| 8 | 2026-12-28 | M2.4C2 inspection and Linux API check | review | `8338b96` |

**Authorization.** The owner accepted M2.4A, [M2.4B](#sqlite-recovery-verification), [M2.4C1](#c1-verification) and all three revision 7 handoff items. A covers one Linux CI step, B approves the C2 contract and C authorizes the in-process inspection GET, tests and documentation. No workflow dispatch, new dependencies, listener, other operations or Git publication.

**Accepted direction.** Keep the modular monolith and the five operations for one local operator. M2.4B demonstrated recovery from immutable CSVs and decisions in SQLite. C1 and C2 expose [in-process progress and offer inspection](../../catalogmatch/api.py).

[HTTP](#http-contract) · [Dependencies](#dependencies-and-packaging) · [C1](#c1-verification) · [GitHub Actions](#publication-and-ci) · [Linux CI](#linux-api-check) · [C2](#m24c2-inspection) · [Size measurements](#inspection-size-experiment) · [Handoff](#handoff)

## Goal and scope

An operator can submit a pair of CSVs, inspect any offer against the entire catalog, record an explicit decision, resume after a restart and export the same result as the [offline workflow](../../README.md#review-a-csv-batch-offline). The [project brief](../PROJECT_BRIEF.md#first-complete-product-slice) also calls for a review interface. This plan defines what a client needs. The standalone form keeps its current behavior.

**Preserve** the [M2 batch contracts](001-monitor-workflow.md#m2-batch-contracts-revision-11), [monitor identity v1.1](../EVALUATION.md#monitor-identity-policy-v1), [review policy](../EVALUATION.md#review-by-evaluation-purpose), CLI commands, SQLite decision rows, JSON formats, historical artifacts and seals. Keep the file importer restricted to trusted local forms. No changes to matching, evaluation, data rights or replacement policy. Keep F1-S sealed and [M3 blocked](001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release). No model, paid service or quality study.

## Current evidence and assumptions

| Observed at the baseline | Consequence for the design |
| --- | --- |
| [CSV input](../../catalogmatch/csv_input.py) preserves cells and hashes the original bytes. [Batch assembly](../../catalogmatch/batch.py) binds the two hashes in role order and shares catalog objects across cases. | A BOM or newline change starts a new packet. A rule change can leave its ID untouched. Store the bytes and a separate processing version. |
| [The store](../../catalogmatch/batch_store.py) reopens a packet by ID. [The workflow](../../catalogmatch/workflow.py) revalidates stored decisions. [The register](../../catalogmatch/register.py) still creates its table on write. | HTTP reads can use the existing code with no schema changes. The CLI writer remains unsuitable for service writes until M2.4D. |
| A [modified form](002-application-architecture.md#review-findings) admitted a citation to an invented value. Direct validation against the originals rejected it. [The strict decoder](../../catalogmatch/decision_json.py) checks duplicate keys before a dictionary can hide them. | Accept original files and raw decision bytes. Never reconstruct evidence from a client view, HTML or reserialized JSON. |
| The [synthetic rehearsal](../m21-synthetic-pilot.md#rehearsal-artifacts) exercised 100 offers and 200 references. [Windows timings](002-application-architecture.md#final-decision-timings) put preparation near 87–89 ms and a median direct write near 4 ms with a prepared packet. | Rebuilding on each request can dominate a write. Start there for simple recovery. Measure end-to-end requests before adding a cache. These offline figures establish no HTTP latency target. |

**Assumptions for review.** Start with synthetic data, one trusted operator, one local process and one private on-disk database. Requests may overlap. The operator keeps the returned batch URL or the two original files. No batch directory, server-side drafts, correction endpoint, shared accounts, remote access or background jobs. Revisit these assumptions before supporting multiple owners or real supplier data.

## Decisions and constraints

[D11, D20 and D21](../DECISIONS.md) cover the HTTP boundary, local persistence and the O03 toolchain decision. The five operations and top-level fields below are the accepted target. The [nested inspection format and position rules](#m24c2-inspection) are approved for C2. D06 requires human review where evidence is insufficient. The stricter current M2 policy requires a decision for **every** offer.

### HTTP contract

`{packet}` is the full `monitor-batch-v1-` identifier with its 64 lowercase hex digits. It identifies inputs within the operator's store and grants no access. Use [UTF-8 JSON](https://www.rfc-editor.org/rfc/rfc8259.html#section-8.1) and `Cache-Control: no-store` on responses. The table shows field names for each response.

| Method and path | Request | Success |
| --- | --- | --- |
| `POST /v1/batches` | `multipart/form-data` with exactly two file parts named `offers` and `catalog`, once each | `201` on first commit, `200` for the same pair. Both return `{packet, processing_version}` and the progress URL in `Location`. |
| `GET /v1/batches/{packet}` | No body | `200` with `{packet, processing_version, offers: [{position, offer_id, status}]}` in CSV order. Before any decision every row is `pending`. |
| `GET /v1/batches/{packet}/offers/{position}` | One-based position in this packet's `query_order` | `200` with `{packet, query, offer, catalog_order, catalog, catalog_ids, suggestions, shortlist_context, comparisons}` for this offer only. |
| `POST /v1/batches/{packet}/decisions` | Raw `application/json` body containing one `catalogmatch-decision-v1` object | `200` with `{"outcome":"inserted"}` or `{"outcome":"unchanged"}`. The body identifies the offer through `query`. |
| `GET /v1/batches/{packet}/export` | No body | `200` with the exact `catalogmatch-results-v1` JSON bytes, partial or complete. Zero decisions gives `409 no_decisions`. |

**Addressing.** A valid offer ID can contain `/`, `?` or `#`. Use the position only to locate a case in an immutable packet. Return the original case-sensitive ID as `query`, including leading zeros. The decision has a single offer identifier in its body. The server checks the submitted packet against the route and the query against that packet. It cannot tell whether a person inspected the intended offer. The client must show it and require an explicit submission.

**Inspection.** Return the [full catalog and alias map](../../catalogmatch/batch.py) once per case. Provide aliases in a `catalog_order` array because [JSON objects have no ordering guarantee](https://www.rfc-editor.org/rfc/rfc8259.html#section-1). Show all seven raw fields under their existing evidence names as text. Include [up to three unranked suggestions](../../title_review_shortlist.py), the reason for an empty list and all qualifying aliases even on overflow. Compute [condition and response-time comparisons](../../catalogmatch/review.py) for this offer against every reference.

**Progress.** Inspection and suggestions leave an offer `pending`. The operator can submit a `match` with one or more aliases from anywhere in the catalog or `unresolved` with an empty selection. Both decisions are final for this packet and offer. Neither an empty shortlist nor `unresolved` establishes absence.

**Walkthrough.** Upload the [sample CSVs](../../examples/synthetic-monitors). Inspect position 2 (`0002`) and compare the open-box offer with new `R1`. Submit the [example unresolved decision](../../tests/check_wheel.py) with both condition citations and a reason. After restart the progress URL shows `pending, unresolved, pending`. Retrying the same decision changes nothing. A different rationale conflicts. Export includes all three rows. Continue with positions 1 and 3.

### Ownership and recovery

1. **Initialize explicitly.** Use a configured local path outside source, installation and public files. Create a fresh service store with two tables in one schema transaction. Keep `operator_decisions(packet, query_id, payload)` and its composite key unchanged. Add `batches(packet TEXT PRIMARY KEY NOT NULL, processing_version TEXT NOT NULL, offers_csv BLOB NOT NULL, catalog_csv BLOB NOT NULL)`. Never adopt, upgrade or share a live CLI register. Verify an existing store on reopen. Missing files or schema are failures. Only explicit initialization may create them.
2. **Admit both files together.** Ignore filenames and reject client paths, URLs, extra parts and duplicate roles. Bound and validate the raw bytes in role order. Use the existing `read_table` for each role, enforce row limits before the offer-by-catalog scan, then call `assemble_packet` as in `prepare_batch`. Never normalize or rewrite CSVs. Only after both pass, insert one row with both originals and a server-owned processing version. A memory-only packet would disappear on restart. Two separate files would require coordinating their publication with the database.
3. **Reuse safely.** The existing packet ID is the batch key. Use [SQLite UPSERT](https://sqlite.org/lang_upsert.html) with `ON CONFLICT(packet) DO NOTHING`, then compare both BLOBs and the processing version on collision in the same transaction. Identical retries return the existing batch with decisions intact. Different bytes under the same key indicate an integrity failure. Never replace a row. A changed input normally produces a different key with independent progress.
4. **Reopen on demand.** Load a single row read-only, verify the processing version, close the connection and rebuild from the two BLOBs with the [same limits as admission](#sqlite-recovery-verification). Require the recomputed packet ID to equal the lookup key before serving a case, validating a decision or returning results. Keep the packet read-only for that request. Fail closed on invalid stored inputs. No dependence on original client paths, temporary uploads, a CLI subprocess or process memory.
5. **Keep semantics stable.** Start with a marker such as `monitor-review-1` for the current CSV, projection, retrieval, comparison and decision rules. Change it on incompatible behavior, independently of the HTTP prefix, package release and packet digest. Refuse incompatible reads, retries and writes with `409 incompatible_batch`. An explicit migration or compatible reader would require a separate decision. Reupload cannot silently reinterpret prior decisions.

After commit the service owns both originals and the register. Keep the store private, with no external writers, live file replacement, automatic expiry or HTTP deletion. The digest checks consistency with the admitted bytes. It cannot authenticate the supplier or protect against an administrator rewriting the database. Keep a recoverable copy of the complete store. Reupload alone cannot recover lost decisions. Agree retention, access, capacity and recovery policy before admitting private supplier inputs.

### Request handling and limits

- **Access.** Exercise the adapter in process first. For a future local listener, bind only to loopback and require a locally configured bearer token on every operation before processing bodies. Refuse startup without a credential. [FastAPI's bearer helper](https://fastapi.tiangolo.com/reference/security/#fastapi.security.HTTPBearer) extracts credentials. The application must verify them. One token grants access to the whole store. Avoid browser cookies, permissive CORS and remote documentation assets. Shared or network use requires a new access design.
- **Limits.** Reuse the store limits of 64 KiB per CSV, 100 offers and 200 references. The initial scan covers at most 20,000 pairs. Proposed transport budgets are 144 KiB including multipart overhead and 512 KiB per decision. Verify boundaries before accepting them. The [size experiment](#inspection-size-experiment) shows that valid inspections and decisions with snapshots can exceed 512 KiB. Keep offline limits unchanged.
- **Transport.** Reject unsupported media types and content encodings. Count bytes [at ASGI receive](https://starlette.dev/middleware/#requestbodylimitmiddleware) before buffering beyond the limit, even without `Content-Length`. Apply the [upload checks](#remaining-m24c-scope) separately from the bounded, single [decision stream](https://starlette.dev/requests/#body).
- **Execution.** Let async dependencies read the request. Use [synchronous endpoints](https://fastapi.tiangolo.com/async/#path-operation-functions) for blocking workflow calls. Open and close each SQLite connection inside its operation. Avoid sharing connections across threads or holding transactions during upload, packet preparation, validation or response delivery.

### Decision and result integrity

Pass untouched decision bytes and the server-rebuilt packet through the [shared `record_decision` workflow](../../catalogmatch/workflow.py). Never call `request.json()`, declare a parsed body model or re-encode a client object first. [Ordinary JSON decoding](https://docs.python.org/3.12/library/json.html#repeated-names-within-an-object) can discard earlier keys. [Direct request access](https://fastapi.tiangolo.com/advanced/using-request-directly/) also bypasses automatic request documentation. Describe both request formats and errors explicitly in [OpenAPI](https://fastapi.tiangolo.com/advanced/path-operation-advanced-configuration/#custom-openapi-path-operation-schema).

1. Retain `parse_json → validate → serialize_decision` before the decision write. Reject duplicate keys at any depth, non-finite numbers including overflow and invalid Unicode. The [one validator](../../catalogmatch/review.py) checks format, packet, query, full alias map, distinct known selections, action, inspection and nonblank rationale. Require populated citations on both sides for every match or the inspected unresolved pair. Preserve empty drafts where allowed, optional match flags and optional comparison snapshots. Recompute supplied snapshots for selected plus inspected aliases. Preserve extra fields in the stored text without treating them as evidence.
2. Keep the [register transaction](../../catalogmatch/register.py). For `(packet, query_id)` the first committed valid payload wins. A retry compares the exact canonical text inside the same write transaction. Object key order and whitespace can differ. Array order, extra fields and rationale matter. A different valid payload gives `409 decision_conflict`. Never overwrite or perform a separate existence check to decide the race. A lost response is safe to retry with the same input. No extra idempotency key or client lock.
3. Keep the CLI's create-on-write behavior. For service writes reuse the same validation and transaction with an existing-store opening policy ([SQLite URI `mode=rw`](https://docs.python.org/3.12/library/sqlite3.html#how-to-work-with-sqlite-uris), no lazy DDL). This requires a small internal separation before HTTP writes. Otherwise the current writer could create an empty register if the file disappears after packet lookup.
4. For progress use `read_decisions` and `project_results` on a single snapshot, including zero rows. For export preserve `build_results` and the [CLI serializer](../../monitor_batch.py) including UTF-8, two-space indentation and final LF. Return the [bytes directly](https://fastapi.tiangolo.com/advanced/custom-response/#response) without a second JSON encoding. Distinguish zero rows with a specific `ValueError` subtype preserving CLI text. Both reads revalidate all matching rows, including membership and stored key agreement. Reject a bad snapshot in full. Preserve offer order and selected original IDs in catalog order. A later commit appears on refresh.

### Errors and contention

Use a small response such as `{"error":{"code":"invalid_csv","role":"offers","record":3}}`. Today CSV errors carry text only. Include a logical record number only when available as a typed field, preserving the CLI message. Never parse exception text. Handle [framework validation errors](https://fastapi.tiangolo.com/tutorial/handling-errors/#override-request-validation-exceptions) consistently. Log route templates, status and error codes. Exclude bodies, identifiers, credentials, paths, SQL and exception details from errors and logs.

| HTTP | Proposed code and client behavior |
| --- | --- |
| 400 / 415 | `invalid_multipart` for missing, repeated or unexpected parts, `invalid_json` for strict decoding failures, `invalid_parameters` for malformed route values. Use 415 `unsupported_media_type` for unsupported transport. |
| 401 / 404 | `unauthorized` before resource lookup. `not_found` for an unknown packet or position in a healthy store. |
| 413 / 422 | `limit_exceeded` for byte or row limits. `invalid_csv` or `invalid_decision` for content errors, including a submitted packet or query mismatch. No partial import. |
| 409 | `decision_conflict` requires rereading progress. `no_decisions` requires a decision before export. `incompatible_batch` requires processing-version review. |
| 503 | `store_busy` after a bounded SQLite wait. A client may retry the same request with bounded backoff. |
| 500 | `invalid_stored_data` for detected corruption, `store_failure` for other storage failures, `internal_error` otherwise. Stop and investigate. Never substitute empty progress or automatically repair the store. |

[SQLite serializes writers](https://www.sqlite.org/lang_transaction.html). Use short transactions, rollback on failure and acknowledge only after commit. Classify contention by SQLite error code. Do not treat every `OperationalError` as transient. Catch `DecisionConflict`, `InvalidStoredDecision` and `InvalidJSON` before generic `ValueError`. An invalid CSV from storage is a server failure even when the same bytes from an upload would give 422.

### Dependencies and packaging

**D11 accepted.** Decide the HTTP adapter separately from storage. FastAPI provides [validated response schemas](https://fastapi.tiangolo.com/tutorial/response-model/) and OpenAPI for the review client. Restrict Pydantic v2 to the boundary. Keep D20 and the existing SQLite transactions. PostgreSQL would add a service, driver and migration work without a multi-host, isolation or measured contention requirement. Reopen storage on that evidence. No ORM or D12 infrastructure.

**D21 closes O03.** Retain [`>=3.12,<3.13` and setuptools 84.2.1](../../pyproject.toml), the [offline venv/pip path](../../README.md#optional-python-installation) with pip 26.3.1 and the Ruff-only `dev` group (0.17.0). Preserve CPython 3.12.4 for historical replay. Target [3.12.16](https://www.python.org/downloads/release/python-31216/) for API checks. Upstream now ships source-only security fixes.

[uv's interpreter catalog](https://github.com/astral-sh/uv/blob/0.14.0/crates/uv-python-managed/download-metadata.json) lists [Astral builds](https://docs.astral.sh/uv/concepts/python-versions/#managed-python-distributions) for Windows x64 and Linux x86-64. Prefer an existing patched interpreter. For the approved managed copy, avoid changing launcher discovery with [`--no-bin` and on Windows `--no-registry`](https://docs.astral.sh/uv/reference/cli/#uv-python-install--no-registry). Verify `py -3.12` still resolves as before. Record interpreter origin, patch and SQLite version.

**Versions checked 2026-12-28.** Use narrow [FastAPI release bounds](https://fastapi.tiangolo.com/deployment/versions/) in metadata and exact resolutions in the lock. See [C1 verification](#c1-verification) for the actual installations.

| Placement | Requirement or candidate | Why |
| --- | --- | --- |
| [`api` extra](https://packaging.python.org/en/latest/specifications/pyproject-toml/#optional-dependencies) | [`fastapi>=0.169.1,<0.170`](https://pypi.org/pypi/fastapi/0.169.1/json), [`pydantic>=2.14.4,<2.15`](https://pypi.org/pypi/pydantic/2.14.4/json) | Direct imports only. Bare FastAPI already requires Starlette, Pydantic and `opentelemetry-api` among others. Avoid `[standard]`, both HTTP clients, CLI bundles and server extras in runtime. No telemetry SDK or exporter. |
| [`api-test` group](https://packaging.python.org/en/latest/specifications/dependency-groups/) | [`httpx2==2.18.3`](https://pypi.org/project/httpx2/2.18.3/) | The [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/testing/) still suggests `httpx`. Its [TestClient re-export](https://github.com/fastapi/fastapi/blob/0.169.1/fastapi/testclient.py) uses [Starlette](https://starlette.dev/testclient/), whose [1.11.2 implementation](https://github.com/Kludex/starlette/blob/1.11.2/starlette/testclient.py) prefers `httpx2` and deprecates the fallback. Use `unittest`. Keep test tooling out of wheel dependencies. |
| Lock only | [Starlette 1.11.2](https://pypi.org/project/starlette/1.11.2/) and [pydantic-core 2.50.5](https://pypi.org/project/pydantic-core/2.50.5/) | Let FastAPI select Starlette. Check the actual TestClient backend after resolution. Pydantic pins its native core. PyPI lists CPython 3.12 wheels for both targets. Reassess direct requirements if importing another package. |
| Deferred | [python-multipart 0.0.37](https://pypi.org/project/python-multipart/0.0.37/) for [upload](https://fastapi.tiangolo.com/tutorial/request-files/), minimal [Uvicorn](https://uvicorn.dev/installation/) for a future listener | Neither is needed to read a batch in process. Recheck releases at those boundaries. |

#### Lock and environments

Use [uv 0.14.0](https://pypi.org/project/uv/0.14.0/) as a separately pinned development tool. One reviewed [lockfile](../../uv.lock) [covers the project and extras](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile) together with [groups](https://docs.astral.sh/uv/concepts/projects/dependencies/#default-groups). This costs one bootstrap tool. [`pip lock`](https://pip.pypa.io/en/stable/cli/pip_lock/) is still experimental and guarantees only the current platform and Python. Direct pins alone leave transitives open. Avoid parallel lock owners. Keep the Node lock independent.

1. Isolate uv and point [`UV_PROJECT_ENVIRONMENT`](https://docs.astral.sh/uv/concepts/projects/config/#project-environment-path) at a dedicated, fresh absolute path outside the checkout per profile. Default exact sync can remove packages from the existing `.venv`. Use `--python <interpreter> --no-python-downloads` for lock and sync.
2. Generate once with `uv lock`. Review sources, markers, hashes, native wheels, advisories and unexpected packages before sync. Use [`uv lock --check` and `uv sync --locked`](https://docs.astral.sh/uv/concepts/projects/sync/) for consumers. These checks detect stale metadata. Upgrades require a deliberate lock update, diff review and tests on both platforms.
3. Use `--no-default-groups --extra api` for runtime, add `--group api-test` for tests. Run each environment's interpreter directly to avoid implicit resync. The lock does not govern plain pip installs, the isolated build backend, Python or SQLite.

#### Distribution

The private `0.2.0` wheel adds the first optional API to `0.1.0`. Keep `/v1`, `monitor-review-1`, packet and decision formats unchanged. Leave `dependencies = []` and `catalogmatch/__init__.py` untouched. A single `catalogmatch/api.py` fits the explicit package list. Keep the template and all seven root modules. Keep tests under [the existing sdist exclusion](../../MANIFEST.in).

The [wheel check](../../tests/check_wheel.py) now performs an exact [metadata](https://packaging.python.org/en/latest/specifications/core-metadata/#provides-extra-multiple-use) check for `Provides-Extra: api` and the two approved `Requires-Dist` entries conditional on `extra == "api"`. Fail on missing, unconditional, additional or test requirements. The exact product list grew from 17 to 18 entries. Verify the base installation remains usable with no third-party runtime packages.

## Tasks

| ID | Status | Outcome | Depends on |
| --- | --- | --- | --- |
| M2.4A | done | This design, constraints and next task | Accepted M2.3H and authorization to design |
| M2.4B | done | Persist and recover the original pair locally | Accepted M2.4A, SQLite and B scope |
| M2.4C1 | done | In-process progress for an existing batch | B and accepted revision 4 handoff |
| C1 Linux check | review | Exercise the optional API from the installed wheel in CI | Accepted A, hosted run pending |
| M2.4C2 | review | Inspect one offer against the entire catalog in process | C1 and accepted B and C |
| M2.4C3 | draft | Bounded upload | C2 and separate approval |
| M2.4D | draft | Submit decisions and export through HTTP with offline parity | C and approval of the existing-store write path |

### M2.4C implementation

**First increment (C1).** Given a previously initialized store, packet ID and operator token, a caller can recover ordered progress through `GET /v1/batches/{packet}` in a fresh process. This tests a real review operation, the security boundary, validated projection and optional installation without admitting untrusted files. It requires a batch already stored by Python. The five-operation [target contract](#http-contract) stands. C1 alone cannot start or complete a review.

**Change boundary.** The adapter, optional dependencies and tests leave the core, CLI, register, schema, form, matching and evaluation unchanged. Keep CI changes separate.

1. Expose `create_app(database, token)`. Require a fixed local path and nonempty high-entropy ASCII bearer secret from the caller. No default, per-request path, schema initialization, import-time I/O or global connection. Disable debug, slash redirects and [public schema and docs routes](https://fastapi.tiangolo.com/tutorial/metadata/#openapi-url). No listener, CORS, cookies or health endpoint.
2. Use [HTTPBearer](https://fastapi.tiangolo.com/reference/security/#fastapi.security.HTTPBearer) and verify the sole credential with [`secrets.compare_digest`](https://docs.python.org/3.12/library/secrets.html#secrets.compare_digest) on bytes. Reject missing, malformed, repeated or wrong credentials before reading a body, validating the packet or touching storage. Return [`401` with `WWW-Authenticate: Bearer`](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2). Accept only the full packet syntax. Reject a nonempty GET body as `400 invalid_parameters` on the first nonempty chunk without accumulating it.
3. Use a [synchronous route](https://fastapi.tiangolo.com/async/#path-operation-functions) for `load_batch(database, packet)` → `read_decisions(rebuilt, database)` → `project_results(rebuilt, decisions)`. Existing reads open independent read-only connections. One immutable packet and one decision snapshot suffice. `build_results` rejects empty progress. Use the verified packet version as `packet` and `batch_store.PROCESSING_VERSION` as `processing_version`.
4. Enumerate `results` from 1. Construct [strict output models](https://docs.pydantic.dev/latest/concepts/strict_mode/) for the progress envelope and its rows, with string IDs and the three allowed statuses. Expose only [the specified fields](#http-contract). No reasons, references, internal cases or raw CSVs. A response validation failure is a server error.

**Error handling.** Use `Cache-Control: no-store` on every response. Return [the error envelope](#errors-and-contention) for failures, including routing errors. Use [status handlers](https://starlette.dev/exceptions/) for `404 not_found` and `405 method_not_allowed` (preserve [`Allow`](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.6)). Map [request validation](https://fastapi.tiangolo.com/tutorial/handling-errors/#override-request-validation-exceptions) to `400 invalid_parameters`. Return fixed codes without exception text. Log only status, code and route template. Unhandled exceptions can propagate after a 500 response. Review server logging separately before any listener.

| Observed condition | Required response |
| --- | --- |
| `BatchNotFound` in a healthy store | `404 not_found` |
| `IncompatibleBatch` | `409 incompatible_batch` |
| `InvalidStoredBatch`, `InvalidStoredDecision`, `InvalidBatchStore`, SQLite corruption or invalid database | `500 invalid_stored_data`. Never expose a partial list. |
| SQLite [primary code](https://www.sqlite.org/rescode.html) `SQLITE_BUSY` after the [existing bounded wait](https://docs.python.org/3.12/library/sqlite3.html#sqlite3.connect) | `503 store_busy`. Use `sqlite_errorcode` including extended busy codes. No adapter retry. |
| Missing file or other database error, unexpected application failure | `500 store_failure` for storage, `500 internal_error` otherwise. No broad `ValueError` to 400 mapping. |

#### Acceptance and validation for C1

Use synthetic data, temporary stores and no network during tests. Keep [check_api.py](../../tests/check_api.py) outside `test*.py` discovery. Run explicitly with `python -m unittest tests.check_api -v` in the test profile. Missing API dependencies must fail that command.

| Check | Evidence required |
| --- | --- |
| In-process integration | Use [`TestClient`](https://starlette.dev/testclient/) as a context manager, redirects off, normal exception propagation. Seed through `initialize_store` and `store_batch` with [fixed LF fixtures](../../tests/test_operator_contracts.py). Assert exact JSON for `PACKET`, positions 1 and 2, IDs `20` and `003`, both pending. Seed `CURRENT` then `LEGACY` through the existing workflow in the temporary store. Expect pending/match then unresolved/match. Reopen in a child with the same store and no CSVs. Assert reads leave both tables unchanged. |
| Boundary | Verify missing configuration, wrong/duplicate auth even with malformed packet or absent store, bad path values, nonempty body, unknown packet, 404/405, no redirects and no public docs. Use a small [ASGI receive probe](https://asgi.readthedocs.io/en/latest/specs/www.html#request-receive-event) to prove no unauthorized body read. Check the in-memory `app.openapi()` path, security, [responses](https://fastapi.tiangolo.com/advanced/additional-responses/) and schema against actual JSON. Explicitly document a `4XX` envelope to suppress the [automatic 422](https://github.com/fastapi/fastapi/blob/0.169.1/fastapi/openapi/utils.py) on this route. |
| Failure recovery | Reuse [store failure cases](../../tests/test_batch_store.py), including a CLI register, missing schema, changed BLOB, bad decision, version mismatch and a real exclusive lock followed by successful retry. No file creation or repair. Check safe errors, headers and captured logs with unique private sentinels. Set `raise_server_exceptions=False` only to inspect the unexpected 500 response. |
| Offline regression | Run [standard discovery, Ruff and isolated wheel checks](../../README.md#run-locally) with the API absent. Inspect wheel and sdist contents. Preserve the clean base `--no-index` install, `pip check`, CLI, template and recovery tests outside the checkout with `-I`. Verify no HTTP packages are installed or imported by the base workflow. |
| Locked API on Windows and Linux | Use fresh runtime and test profiles. For installed checks [add `--no-install-project`](https://docs.astral.sh/uv/reference/cli/#uv-sync--no-install-project) to locked sync. Install the same wheel with `--no-index --find-links <wheel-dir> "catalogmatch[api]==0.2.0"` via [pip targeting the environment](https://pip.pypa.io/en/stable/topics/python-option/). Check dependencies and actual import paths. Outside the tree use `-I` to create the app and inspect its schema without test tools, then run an installed GET smoke test with the test group. Record the OS, versions, lock, checks and any platform gap. |

### Linux API check

**Implemented locally.** One named step runs in [`checks`](../../.github/workflows/ci.yml) after the isolated base-wheel check on all current triggers. Reuse its Linux runner, pip 26.3.1 and the single wheel in `$RUNNER_TEMP/dist`. Keep discovery before installs, Ruff, the dependency-free wheel environment, permissions, timeouts and manual Chromium unchanged. A separate job would need another build or artifact transfer. The added step shares the job timeout and runs only after earlier checks pass.

1. Follow the [locked setup](../../README.md#optional-review-api) in fresh directories under `$RUNNER_TEMP`. Bootstrap binary `uv==0.14.0` in a tools venv via pip. Select managed CPython 3.12.16 with [`uv python install 3.12.16 --no-bin`](https://docs.astral.sh/uv/reference/cli/#uv-python-install--no-bin). Record interpreter origin, Python, SQLite and uv versions. Run `uv lock --check` from the checkout. Pass the chosen interpreter and `--no-python-downloads` to lock and sync.
2. Set a distinct absolute `UV_PROJECT_ENVIRONMENT` for each of two [locked profiles](#lock-and-environments). Run `uv sync --locked --no-default-groups --extra api --no-install-project`, adding `--group api-test` only for tests. Use [`python -m pip --python <env>`](https://pip.pypa.io/en/stable/topics/python-option/) for `install --no-index --find-links "$RUNNER_TEMP/dist" "catalogmatch[api]==0.2.0"` and `check` in both. This exercises the built distribution over the locked dependencies without an editable install.
3. Outside the checkout, clear `PYTHONPATH` and use each environment's interpreter directly. Under `-I` assert the API imports from that environment, create the app and check its schema. Require no HTTP test client in runtime. In the test profile copy only [check_api.py](../../tests/check_api.py) and [test_operator_contracts.py](../../tests/test_operator_contracts.py) into a temporary `tests/` under an empty working directory. From its parent run `python -m unittest tests.check_api -v` explicitly. The suite imports its fixtures through `tests` and already exercises an isolated child GET.

**Pass condition.** Require the existing offline checks, both installed profiles and all API tests (13 at C1) to pass in a hosted run for the reviewed SHA. Fail on stale lock, missing dependencies, source imports or skipped API execution. Record the run and step results. No new action, lock, project dependency or additional source/API matrix. See the [CI description](../../README.md#run-locally).

### M2.4C2 inspection

**Approved scope.** Add only `GET /v1/batches/{packet}/offers/{position}` to [create_app](../../catalogmatch/api.py), with strict response models, [explicit API tests](../../tests/check_api.py) and the corresponding README, plan and STATE updates. Reuse the optional stack and domain functions. No client, upload, decision write, export, storage change, cache or server. Keep `monitor-review-1` and the offline form and decision formats unchanged.

1. On a matched GET reuse `Depends(check_request)` and the packet pattern. Require exactly one valid bearer credential before reading ASGI chunks, validating parameters or touching SQLite. Return 401 with the bearer challenge on failure. Reject the first nonempty body chunk with 400. Keep the route segments as strings so a router converter cannot bypass these checks.
2. Require the decoded position to match `^[1-9][0-9]*$` (ASCII). Zero, signs, whitespace, leading zeros, fractions and non-ASCII digits give `400 invalid_parameters`. In the synchronous handler call [`load_batch`](../../catalogmatch/batch_store.py) once. A missing packet or positive position beyond `len(query_order)` gives `404 not_found` in a healthy store. Compare digit count with the length of the decimal row count before [integer conversion](https://docs.python.org/3.12/library/stdtypes.html#integer-string-conversion-length-limitation). Index only after the range check.
3. Resolve `query = query_order[position - 1]` and project only `cases[query]` without mutating its shared dictionaries. Recovery rechecks the schema, version, limits and byte identity and rebuilds all shortlists. Compute comparisons only for this case. Inspection depends on the originals alone. Do not read decision payloads or call `project_results`. A corrupt decision still blocks progress and export. A damaged store schema blocks inspection too.

#### Inspection response

Use the [nine agreed fields](#http-contract) with strict types and forbidden extra fields on fixed objects. Use [Pydantic aliases](https://docs.pydantic.dev/latest/concepts/fields/#field-aliases) for the exact external keys. Keep required nullable fields present in JSON and OpenAPI. Build an explicit projection. Exclude other offers, status, decisions, operator rationales, source files, paths and internal features.

| Fields | Meaning and invariants |
| --- | --- |
| `packet`, `query` | Verified `rebuilt["version"]` and the exact offer ID string, including case, leading zeros and punctuation. Position is a locator only. |
| `offer`, `catalog` | One record and a map from every alias to a record. Each record contains exactly the [seven raw strings](../../catalogmatch/csv_input.py) `<page title>`, `manufacturer`, `model name`, `manufacturer part number`, `condition`, `response time`, `description`. Preserve empty strings, whitespace and Unicode. |
| `catalog_order`, `catalog_ids` | List the keys of [the original alias map](../../catalogmatch/batch.py) in CSV order, once each, and return that full alias-to-original-ID map. Require the same keys in `catalog` and `comparisons.references`. Never sort aliases lexically. |
| `suggestions`, `shortlist_context` | Copy [the existing result](../../title_review_shortlist.py). Return 1–3 unranked aliases in catalog order when `empty_reason` is null, otherwise `[]`. Reasons are `no_code`, `no_title_match`, `identifier_conflict` or `overflow`. Include `limit` (3), `title_match_count`, every `qualified` alias in order even on overflow and sorted `conflict_fields` in the existing identifier namespaces. |
| `comparisons` | One `offer` object and a `references` map indexed by alias. Each side has exactly `response time` and `condition`. For each attribute use [`review.attribute(record, field)`](../../catalogmatch/review.py) once to get `{field, value}`. Keep direct values verbatim, the single time inferred from `<page title>` with its source, or two nulls for unavailable evidence. |

For example, the [`003` fixture](../../tests/test_operator_contracts.py) gives `comparisons.offer["response time"] = {"field":"<page title>","value":"5 ms"}` while `comparisons.references.R1["response time"]` cites `response time`. For alias `r` and attribute `f`, the v1 pair at `[r][f]` is `{offer: comparisons.offer[f], reference: comparisons.references[r][f]}`. The [offline renderer](../../catalogmatch/form.py) keeps its per-alias pairs. A future decision may omit optional snapshots or supply the original v1 pairs for selected plus inspected aliases. Always validate against rebuilt evidence.

#### C2 acceptance and validation

| Check | Required evidence before acceptance |
| --- | --- |
| Contract and parity | Assert exact independent JSON for LF positions 1 and 2 (`20`, `003`), including the full alias map and title fallback. Check restored pairs against `CURRENT` and [review tests](../../tests/test_review.py). Cover ambiguous times, placeholders, raw multiline and markup-like text, non-ASCII and `/?#` IDs, and order through `R10`. Cover all four empty reasons, 1–3 suggestions, overflow and a reference outside the shortlist. |
| Read isolation | Seed temporary stores and reopen in a fresh process. Compare responses before and after decisions and database bytes around each GET. An invalid decision payload alone leaves inspection available while C1 rejects progress. Verify no unrelated offer or rationale leaks. Use inert text in any future UI. |
| Boundary and failures | Repeat C1 auth, ASGI receive, malformed packet, routing and [failure checks](#acceptance-and-validation-for-c1). Add invalid positions, last row, first absent row and a 5,000-digit position. Reuse the [C1 mappings](#m24c-implementation), including 409, real lock 503 with recovery and safe 500 on invalid projection. Require JSON and `Cache-Control: no-store` on success and errors. Keep tokens, packet, position values, raw fields, IDs, paths and exceptions out of errors and application logs. |
| Schema and size | Extend the one-path OpenAPI assertion to exactly two authenticated GETs. Preserve all C1 checks. Verify aliased nested keys, patterns, no request body, common error schemas and no automatic 422. Measure actual uncompressed response bytes on the [large cases](#inspection-size-experiment). Require all pairs to survive. In the 60 KiB case the long condition occurs only twice, in raw evidence and the offer attribute. Increasing it by one ASCII byte should add only two bytes. |

Run [the locked API suite](../../README.md#optional-review-api) from source and the installed wheel, then offline discovery, Ruff and [base wheel checks](#acceptance-and-validation-for-c1). Record Windows and Linux separately. Report any missing platform result. Revisit the contract before adding fields, truncation, new limits or changing domain rules.

#### Remaining M2.4C scope

- **C3 — upload.** Authenticate before parsing. [FastAPI 0.169.1](https://github.com/fastapi/fastapi/blob/0.169.1/fastapi/routing.py) reads declared form bodies before solving dependencies. Use direct request access after auth and document multipart explicitly. Use [`request.form(max_files=2, max_fields=0)`](https://starlette.dev/requests/#request-files) as a context manager. Check all occurrences, names and file types. `max_part_size` applies only to text fields. Read up to `MAX_CSV_BYTES + 1` per file, close both and pass original bytes to `store_batch` once. Preserve `201/200` and relative `Location`. Map `BatchLimitExceeded` to 413. Isolate input validation errors from storage corruption without parsing messages.
- **Upload tests.** Verify total size including framing on actual ASGI chunks, absent or understated length, byte and row boundaries, disconnect, malformed and extra parts, cleanup and retry. The [built-in limiter](https://github.com/Kludex/starlette/blob/1.11.2/starlette/middleware/body_limit.py) can send plain-text 413 on declared length. Verify auth precedence, JSON errors and headers before relying on it. Use a small receive wrapper if necessary. TestClient alone does not establish chunk boundaries. No files or rows from a rejected upload.

### M2.4B — Recover a batch from SQLite

**Outcome.** A new process given only a service database path and packet ID can reconstruct the original batch and resume existing decisions.

**Read and change scope.** Use [workflow](../../catalogmatch/workflow.py), [CSV validation](../../catalogmatch/csv_input.py), [packet assembly](../../catalogmatch/batch.py), [register](../../catalogmatch/register.py) and the [v1 contract fixtures](../../tests/test_operator_contracts.py). Add a small internal `catalogmatch/batch_store.py` with explicit initialization, insert-or-reuse from bytes and load by packet ID. Share the existing register table definition. Keep the offline entry points and create-on-write behavior intact. Add `tests/test_batch_store.py`, extend the wheel file allowlist and test installed recovery. Update this plan and [STATE](../STATE.md). Use only synthetic fixtures, temporary databases and the standard library. No HTTP, dependency, CLI, template or CI changes.

**Acceptance**

- Initialize a fresh store explicitly. Reject an existing unrelated or CLI database without changing it. Both inputs survive byte-for-byte, including BOM, quoted newlines and CRLF. Invalid or over-limit inputs and failed commits leave no batch or decisions behind.
- Insert the LF fixtures and check the fixed `PACKET`, order `["20","003"]`, aliases and initially pending state. Confirm export still fails with no decisions. Record `CURRENT` through the existing workflow in the temporary store. In a fresh interpreter reopen using only path and packet ID. Verify references, suggestions, comparisons, pending `20`, original IDs in catalog order and partial export. Add `LEGACY` and compare rows and final bytes with the independent [CLI contract](../../tests/test_operator_contracts.py).
- Retry the pair after a decision and race two independent connections on a fresh pair. Require one row, one creation and one reuse when both complete. A changed BOM or line ending on either input yields a new packet without inherited decisions. Exercise busy and rollback recovery with real locks as in [register tests](../../tests/test_register.py).
- Distinguish an unknown packet, missing store, missing schema, altered BLOB, incompatible version and invalid stored decision. Never recreate, overwrite or silently reset data on read. Verify existing CLI registers remain usable. Stop for review if this needs a change to an offline contract, migration or new dependency.

**Validation.** Start with `py -3.12 -m unittest tests.test_batch_store -v`. Run the existing batch, workflow, register and operator contract tests, then [offline discovery, Ruff and isolated wheel checks](../../README.md#run-locally). Inspect the diff, new files and local links. Apply the relevant [replay checks](002-application-architecture.md#validation-matrix) if shared behavior or distribution changes. Record actual checks and gaps here.

**Later HTTP verification.** Send real multipart bodies and raw decision bytes through the adapter. Cover missing, repeated and excess parts, chunked over-limit input, unauthorized requests, safe errors and cleanup. Exercise the edited-evidence case, nested duplicate keys, overflow, reordered keys versus reordered arrays, simultaneous identical and conflicting decisions, lost responses and process restarts. Compare initial progress, partial and repeated final exports with offline expectations. Test failures against corrupt storage separately. Verify OpenAPI and test that logs and errors omit private sentinels. These are future checks.

## Execution record

**M2.4A · 2026-12-28.** Started on clean local `main` at `d7d06e3`, one commit ahead of the local tracking ref. Only STATE and Stage 002 documentation differed from `a38cdae`. The [recorded Linux CI](002-application-architecture.md#linux-and-github-actions) covers that earlier commit, including the wheel and two Chromium runs. The [full frozen replay](002-application-architecture.md#windows-results) was on Windows. No remote refresh or new CI run.

- Inspected the workflow, CLI, template, tests and packaging against the [readiness checks](002-application-architecture.md#readiness-for-fastapi). On Windows with CPython 3.12.4 and SQLite 3.45.3, 36 tests passed across `test_batch`, `test_workflow`, `test_register`, `test_operator_contracts` and `test_review`. Another 14 passed in `test_decision_json` and `test_monitor_export`.
- Local probes using the public v1 fixtures confirmed that ordinary decoding hid a duplicate nested citation key and produced a decision that passed semantic validation. Strict decoding rejected it. An offer ID containing `/`, `?` and `#` was accepted. A missing database and a database without tables raised different SQLite errors. An initialized empty register yielded two pending rows and refused export.
- Generated [fictional pilot inputs](../../monitor_pilot.py) in a temporary directory. The CSVs measured 10,330 bytes for 100 offers and 22,059 bytes for 200 references. Both matched the [published input digests](../../monitor_pilot_freeze.py) and preparation matched the [published packet](../m21-synthetic-pilot.md#reproduction-and-integrity). No scoring or replay of the full pilot.
- Added this plan, linked it from the Stage 002 handoff and updated STATE. Reviewed the diff and new file, checked whitespace, tables, public paths and local links including heading targets. Documentation only. No API, browser, wheel build, dependency install, model or final-test run in this task.

### SQLite recovery verification

**M2.4B · 2026-12-28 · accepted.** Started at `d7d06e3` with the M2.4A documentation changes still present. The owner accepted A and the SQLite design, and authorized B. Recorded [D20](../DECISIONS.md) and updated [STATE](../STATE.md). The implementation adds [batch_store.py](../../catalogmatch/batch_store.py), shares the decision table definition in [register.py](../../catalogmatch/register.py), adds [store tests](../../tests/test_batch_store.py) and extends [the wheel check](../../tests/check_wheel.py).

| Internal operation | Behavior |
| --- | --- |
| `initialize_store(database)` | Reserve a new path exclusively. Create both tables and the [SQLite application ID](https://www.sqlite.org/pragma.html#pragma_application_id) in one transaction. Refuse an existing path. Failed initialization can leave an empty reserved file. Use a fresh path for a retry. |
| `store_batch(database, offers_bytes, catalog_bytes)` | Validate before locking. Open the existing store with `mode=rw`. Use [BEGIN IMMEDIATE](https://www.sqlite.org/lang_transaction.html) before reading the schema to avoid contention on a read-to-write upgrade. Return the packet ID and `WriteResult.INSERTED` or `UNCHANGED` after commit. Reuse requires the exact pair and `monitor-review-1`. |
| `load_batch(database, packet)` | Use `mode=ro`, check store identity, both table layouts, processing version and input types. Rebuild and verify the packet after closing SQLite. Pass the result to `read_decisions` or `build_results` for decision validation. |

**Implementation detail.** Both admission and recovery call `read_table` and `assemble_packet` with the store limits between parsing and matching. Calling the unbounded `prepare_batch` wrapper on recovery would scan an oversized pair before checking row counts. The store accepts up to 64 KiB per CSV, 100 offers and 200 references. The CLI and Python offline workflow retain their original limits.

**Checks on Windows.** CPython 3.12.4, SQLite 3.45.3, Ruff 0.17.0, Node 24.19.0, Playwright 1.62.1 and Chromium 151.0.7922.34.

| Check | Result |
| --- | --- |
| Source | 27 existing batch, register, workflow and operator contract tests passed before and after the change. All 11 store tests, 204 offline tests in total and Ruff passed. Verified byte identity, limits, fresh-process recovery, simultaneous retries, blocked writes and commits, invalid stored text, input corruption, incompatible versions and CLI register isolation. Denying the second table creation rolled back the first table and file marker. |
| Installed wheel | Built from a copy of the working files excluding ignored artifacts. All 17 product entries matched the checkout byte for byte. Fresh install with `--no-index`, `pip check` and all three isolated wheel tests passed, including reopening from a new interpreter without the source tree on the import path. |
| Synthetic regression | Variant passed. Generation, freeze, verification, packet ID and [four run digests](../m21-synthetic-pilot.md#reproduction-and-integrity) matched. [Display](../m22-form-verification.md#reproduction-and-limits) matched both hashes with zero failures across 100 offers. Transport reached `complete 100`, including restart at 50, retry, conflict, changed-input rejection and [partial and final export hashes](../m21-synthetic-pilot.md#rehearsal-artifacts). |
| Installed recovery | Stored the 100 × 200 pilot pair once. Two isolated wheel processes each loaded the packet from SQLite and submitted 50 original browser downloads in rehearsal order. Both passed integrity, retry and conflict checks. Canonical rows matched the CLI at both checkpoints. Export bytes matched at 30 matches, 20 unresolved and 50 pending, then at 60 matches, 40 unresolved and none pending. |

**Environment limits.** The sandbox could not resolve PyPI for the pinned build backend and could not locate the installed Chromium. The isolated wheel build and browser checks passed on retry with approved access. Hosted checks were pending at B acceptance. These are synthetic software checks. No independent quality review, F1-S access, HTTP implementation or new runtime dependency.

### Publication and CI

**C1 · 2026-12-28, around 14:14 UTC.** The checkout was clean. Local `HEAD`, `origin/main` and GitHub's live [main ref](https://api.github.com/repos/Szczepixz/catalogmatch/git/ref/heads/main) all pointed to [`8338b96e8a8afd794359ca0b3dcd6f0be9fbb410`](https://github.com/Szczepixz/catalogmatch/commit/8338b96e8a8afd794359ca0b3dcd6f0be9fbb410). After a sandbox DNS failure, read-only GitHub REST queries confirmed one [push run](https://github.com/Szczepixz/catalogmatch/actions/runs/52312293552) for the full SHA, completed successfully. Checked [all job attempts](https://api.github.com/repos/Szczepixz/catalogmatch/actions/runs/52312293552/jobs?filter=all) and manual run history. No workflow was triggered during review.

- GitHub reports success for Python 3.12 on Linux in [attempt 1](https://github.com/Szczepixz/catalogmatch/actions/runs/52312293552/job/161785644774) and [attempt 2](https://github.com/Szczepixz/catalogmatch/actions/runs/52312293552/job/161785919586). Offline discovery, Ruff and the isolated base-wheel build and tests passed. Chromium was skipped in both. The only manual run listed still covers `a38cdae`.
- At that SHA [CI](https://github.com/Szczepixz/catalogmatch/blob/8338b96e8a8afd794359ca0b3dcd6f0be9fbb410/.github/workflows/ci.yml) ran default `test*.py` discovery and [check_wheel.py](../../tests/check_wheel.py) explicitly. The latter requires HTTP packages to be absent. Neither ran [check_api.py](../../tests/check_api.py) or consumed [uv.lock](../../uv.lock). **Linux API installation and execution remain unverified.** See the [new local step](#linux-api-check).

**2026-12-28 13:01 UTC.** GitHub's `refs/heads/main` matched the clean local baseline [`f21b4b4a301dd5dd93a1734bcbd97a7dfb9791c3`](https://github.com/Szczepixz/catalogmatch/commit/f21b4b4a301dd5dd93a1734bcbd97a7dfb9791c3). Checked runs by full SHA, job steps and manual run history against [ci.yml](../../.github/workflows/ci.yml).

- [Push run 52298465243](https://github.com/Szczepixz/catalogmatch/actions/runs/52298465243) succeeded. The Python 3.12 Linux job passed offline tests, Ruff and the isolated wheel build/install checks.
- Chromium was **skipped** on push by design. No `workflow_dispatch` run was listed for this SHA. The [previous successful dispatch](https://github.com/Szczepixz/catalogmatch/actions/runs/52190884968) covers `a38cdae`. Hosted Chromium for B remains unverified. No workflow was triggered during review.

### Design checks

**M2.4C planning · 2026-12-28.** Reviewed the code, tests, package metadata, CI, official docs, release sources and PyPI metadata. On Windows the launcher exposed CPython 3.12.4 with SQLite 3.45.3. The existing `.venv` has pip 26.3.1 and Ruff 0.17.0, with no FastAPI stack. No uv on PATH or Python lock in the checkout. The first sandboxed GitHub query failed DNS resolution. Read-only verification succeeded on retry.

- `py -3.12 -B -m unittest tests.test_batch_store tests.test_batch tests.test_workflow tests.test_review tests.test_operator_contracts` passed all 41 tests. A temporary store using `PACKET`, `CURRENT` then `LEGACY` reproduced the three expected progress states in CSV order through the existing functions.
- A synthetic offer with 60 KiB of `x` in `condition` and 200 references with only `description=example` passed storage and recovery (61,531 and 3,574 CSV bytes). Repeating the offer attribute in [`comparison`](../../catalogmatch/review.py) for each alias produced **12,327,493 bytes** for the comparison map alone in compact UTF-8 JSON. This is one valid input. Actual HTTP size and worst-case cost remain unmeasured.
- Only this plan and [STATE](../STATE.md) changed. Reviewed the diff, whitespace, tables, tracked relative paths and local heading targets. No dependency resolution, installation, lock generation, build, API, local browser or Linux tests in this review. No configuration changes or Git publication.

### C1 verification

**2026-12-28 · Windows x64.** Started at `f21b4b4` with the revision 4 plan and STATE edits present. Added [api.py](../../catalogmatch/api.py), [check_api.py](../../tests/check_api.py) and [uv.lock](../../uv.lock). Updated [project metadata](../../pyproject.toml), [wheel checks](../../tests/check_wheel.py), [README](../../README.md#optional-review-api), [decisions](../DECISIONS.md), [brief](../PROJECT_BRIEF.md#architecture-direction), this plan and [STATE](../STATE.md). The brief still listed the approved framework as a candidate.

| Check | Result |
| --- | --- |
| Environment | Isolated uv 0.14.0, managed CPython 3.12.16 (Astral build 20261215) and SQLite 3.55.0. No launcher registration. `py -3.12` still resolves to 3.12.4. Separate editable, runtime-only, test and base wheel environments. |
| Resolution before implementation | `uv lock --check` passed. Inspected `uv tree --locked --all-groups` after `tree` rejected `--extra`. Verified PyPI origins, SHA-256 metadata, markers and wheel availability. Experimental `uv audit --locked` reported no known vulnerabilities or adverse statuses in 17 external packages. Locked sync and dependency checks passed for 11 runtime packages and four additional test packages. FastAPI 0.169.1, Pydantic 2.14.4, Starlette 1.11.2 and TestClient using httpx2 2.18.3. |
| API | All 13 tests passed with the editable installation and again outside the checkout with only the tests and installed wheel. Covered ordered snapshots, fresh interpreter, unchanged database bytes, auth before ASGI receive, body rejection, private error/log sentinels, OpenAPI, real locks, corruption and invalid projected output. The README example returned three pending offers. |
| Offline | All 204 standard-library tests passed on CPython 3.12.4. Ruff 0.17.0 passed. No changes to the historical interpreter or offline dependency set. |
| Distributions | Built sdist and wheel offline from a clean copy of the working files. The first sandbox temporary directory disappeared between commands. Rebuilt and verified in one run. All 18 product files matched the working tree byte for byte in the wheel. The sdist contained only those files, build metadata, manifest and README. Clean `--no-index` base install passed `pip check` and all three `-I` wheel tests without HTTP packages. |
| Installed API | Installed that same wheel with `[api]` and `--no-index` over the two locked dependency sets. Both passed `pip check` and isolated import and schema checks. Confirmed no HTTP test client in runtime. The test environment also served the sample GET under `-I`. |

**Gap.** Neither WSL nor a Docker executable was available. Two offline `uv sync --locked --dry-run` checks targeting `x86_64-unknown-linux-gnu` selected the same 11 and 15 packages. These validate resolution only. Linux installation and execution remain outstanding. No CI changes, hosted workflows, browser runs, network listener, real supplier data or quality evaluation in C1.

### Inspection size experiment

**2026-12-28 · Windows, CPython 3.12.4, SQLite 3.45.3.** Used synthetic CSVs through `initialize_store`, `store_batch` and `load_batch` in a temporary directory. Reads left database bytes unchanged. For each query measured `len(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))`. These are **complete modeled JSON bodies in bytes** for one inspection unless marked as a sum. No HTTP, headers, compression, time or peak memory measurements are implied.

Use the [inspection envelope](#inspection-response) for every variant. **Pairs** uses the [form's](../../catalogmatch/form.py) `{alias: comparison(offer, record)}` map. **By side** uses `comparisons.offer` once and `comparisons.references` for all aliases. **Field references** uses the same split but replaces direct attributes with the raw field name and missing attributes with null. Only derived title times retain `{field, value}`.

| Synthetic input | Pairs | By side | Field references |
| --- | ---: | ---: | ---: |
| [LF fixture](../../tests/test_operator_contracts.py), position 2, 3 references | 1,704 | 1,473 | 1,302 |
| [Pilot](../m21-synthetic-pilot.md#reproduction-and-integrity), largest body per variant | 106,323 | 75,487 | 64,767 |
| Pilot, sum of 100 separate inspections × 200 references | 9,834,745 | 7,538,389 | 6,469,642 |
| 60 KiB condition, 200 references | 12,422,741 | 175,295 | 104,611 |
| 60 KiB response time instead | 12,423,541 | 175,299 | 104,615 |
| Both CSVs at 64 KiB, ASCII padding | 13,351,675 | 307,234 | 170,585 |
| Both CSVs at 64 KiB, U+0001 padding | 79,743,520 | 1,581,304 | 807,620 |

**Reproduction.** Generate the [pilot](../../monitor_pilot.py) with the [published command](../../README.md#generate-the-synthetic-monitor-pilot). Both [CSV digests](../../monitor_pilot_freeze.py) and the packet matched. For the large case use LF headers from the fixture, offer row `Q,,,,,<padding>,,\n` with 61,440 ASCII `x` characters and rows `{i},,,,,,,example\n` for decimal IDs 0 through 199. The files are 61,531 and 3,574 bytes. Move padding one column right for the time case. For both 64 KiB cases fill the offer condition and reference 0 condition to exactly 65,536 bytes per file with the indicated character. Keep every other cell unchanged.

**Cause and trade-off.** The original [comparison map alone](#design-checks) reproduced **12,327,493 bytes**, versus **80,047** by side. The original body repeats the condition in 200 pairs plus raw evidence. The proposed body removes 199 copies (12,226,560 bytes) plus repeated structure. Adding one `x` to the 60 KiB condition grew the three bodies by 201, 2 and 1 bytes respectively. The eight other fields already occupy 95,233 bytes. The by-side layout cuts this full example by 98.59% and the pilot total by 23.35%. The catalog still travels once per inspection. Escaping one control byte as six JSON bytes demonstrates why the large ASCII example gives no universal bound.

**Recommendation.** Keep both sides as uniform attributes. Field references save another 14.18% across the pilot but require clients to distinguish null, a field name and a derived object and resolve raw values. Omitting comparisons pushes inference into clients. Pagination or lazy fetching adds calls and changes full-catalog inspection. Gzip at level 6 reduced the repeated map to 26,345 bytes in a separate probe, leaving the full decompressed structure. Keep existing input limits. Require [real response checks](#c2-acceptance-and-validation) before considering any transport cap.

**Compatibility.** Recombining the two sides after a JSON round trip reproduced [`review.comparison`](../../catalogmatch/review.py) on all 20,000 pilot pairs. The LF fixture also reproduced the independently specified `CURRENT` snapshots and passed `validate`. A separate offer ID containing `/?#` retained all 200 qualifying aliases with `overflow` and no suggestions. A malformed stored decision left `load_batch` unchanged and failed `read_decisions` as expected.

**M2.4D risk.** The same long-condition fixture with all 200 aliases selected, `R1` inspected, `condition` and `description` citations and reason `synthetic` passed v1 validation both with snapshots (12,342,115 compact bytes) and without (14,607). The proposed 512 KiB decision budget would exclude the first. Keep snapshots optional. Resolve the write budget separately before D. Changing the GET cannot resolve this limit.

**Planning checks.** `py -3.12 -B -m unittest tests.test_batch_store tests.test_batch tests.test_review tests.test_workflow tests.test_operator_contracts tests.test_monitor_shortlists` passed 48 tests. Repeated the experiment and checked all table values and percentages. Reviewed the diff, whitespace, tables, tracked relative paths and heading targets. Only this plan and [STATE](../STATE.md) changed. No local API suite, Linux run, browser, build, install, lock update, quality evaluation or F1-S access in this review.

### C2 verification

**2026-12-28 · Windows x64.** Started at `8338b96` with the revision 7 plan and STATE edits present. Updated [CI](../../.github/workflows/ci.yml), [the adapter](../../catalogmatch/api.py), [API checks](../../tests/check_api.py), [README](../../README.md#optional-review-api), the [brief](../PROJECT_BRIEF.md#architecture-direction), this plan and [STATE](../STATE.md). The brief described progress alone. No changes to dependencies, the lock, package version, offline or storage contracts.

| Check | Observed result |
| --- | --- |
| Source API | On managed CPython 3.12.16 and SQLite 3.55.0, 13 C1 tests passed before changes. Both new fixture and size tests first failed with 404. All 18 tests then passed, including both routes after restart, auth before receive, exact JSON, all empty reasons, alias order, error privacy, real contention and the two-path schema. The README example returned three pending offers and `0002 Open box New`. |
| Response bytes | Measured uncompressed `TestClient` bodies from verified stored pairs. Every [by-side measurement](#inspection-size-experiment) matched the model. The long condition produced 175,295 bytes and one extra ASCII character added two bytes. The two 64 KiB inputs with U+0001 padding produced 1,581,304 bytes. These examples establish no upper bound or latency guarantee. |
| Pilot | Generated inputs on CPython 3.12.4 and verified both digests. Inspected positions 1–100 through the API. All raw records, original IDs, order, suggestions and context matched recovery. All 20,000 reconstructed pairs equaled `review.comparison`. Responses totaled 7,538,389 bytes (75,313–75,487 each). Database bytes stayed unchanged. |
| Offline and distributions | All 204 offline tests passed on CPython 3.12.4. Ruff passed. Built sdist and wheel offline from a clean copy of product files. Inspected the sdist and verified all 18 wheel entries against the checkout. The isolated base install passed `pip check` and all three [wheel tests](../../tests/check_wheel.py) without HTTP dependencies. |
| Installed API | uv 0.14.0 passed `lock --check`. Fresh locked profiles selected 11 runtime and 15 test dependencies. Both accepted the same wheel with `[api]` and `--no-index`, passed `pip check` and ran the CI import and schema probe under `-I`. No test client in runtime. All 18 tests passed outside the checkout with only the two test files copied. |
| CI | Parsed YAML and compared with HEAD after removing the single added step in memory. All other configuration matched. Git Bash `-n` accepted the new script. Sandbox restrictions on uv cache writes and Git Bash initialization required approved retries. Windows checks used the existing C1 tools and offline cache. No installed WSL distribution or Docker executable. **Linux execution and hosted verification are pending.** |

## Review

**M2.4A accepted.** The highest risks are losing decision information during JSON decoding and accepting a different batch after restart. The controls are raw-byte validation and verified reconstruction before use. Local access, retention, limits, processing-version discipline and cost per request remain assumptions. The probes verify current Python behavior only. They provide no evidence of HTTP safety, operator usability or matching quality.

**M2.4B implementation review.** AI-assisted review covered the changed files, failure paths, package contents, local links and synthetic evidence. No outstanding B blocker found. The existing `record_decision` still creates a register on demand. The B checks use it only on an initialized temporary store. Keep the [existing-store write policy](#decision-and-result-integrity) as a prerequisite for HTTP decision submission.

**M2.4C1 implementation review.** AI-assisted review covered code and dependency changes, new files, package contents, local links and the offline import graph. The editable versions matched the lock. A separate synthetic probe preserved UTF-8, leading zeros and `/?#` in an offer ID. The caller must generate a high-entropy secret. The factory checks [bearer syntax](https://www.rfc-editor.org/rfc/rfc6750#section-2.1) and cannot establish randomness. Application log checks do not cover a future server or proxy. The Linux gap remains open.

**M2.4C2 implementation review.** Inspected the diff, package contents, local links, heading targets, tables and whitespace. The API preserves v1 evidence on the synthetic checks without repeating offer attributes for each reference. Inspection still rebuilds all shortlists and returns the full catalog per request. No network server, browser, production workload or quality evaluation was exercised. The installed Windows checks cover the workflow's Python probes. The Linux runner, tool bootstrap and complete Bash step still need a hosted run.

## Handoff

**Revision 8 is ready for review.** The owner approved A, B and C. Review the [Windows results](#c2-verification) and the [Linux step](#linux-api-check). After separately authorized publication, verify the run for that exact SHA including the installed API step. The [C1 run](#publication-and-ci) predates the new step.

The [next endpoint](#remaining-m24c-scope) is bounded upload, subject to separate approval. Keep the decision-size question open for M2.4D. No upload, listener, write policy, workflow dispatch or Git publication is authorized here.

## Revision notes

- 2026-12-28 · Revision 1 records design-only authorization, the initial API proposal and the restart acceptance criteria.
- 2026-12-28 · Revision 2 records acceptance of M2.4A and local SQLite persistence, and authorization to implement M2.4B.
- 2026-12-28 · Revision 3 records owner acceptance of M2.4B after Windows verification.
- 2026-12-28 · Revision 4 records hosted CI evidence and proposes a read-only first increment, dependency policy and installation checks for owner review.
- 2026-12-28 · Revision 5 records owner approval of C1, D11 and D21, including the toolchain and packaging changes.
- 2026-12-28 · Revision 6 records owner acceptance of the C1 implementation with Linux API execution still outstanding.
- 2026-12-28 · Revision 7 verifies C1 publication and CI, proposes the missing Linux check and prepares C2 for owner review using measured JSON sizes and v1 parity.
- 2026-12-28 · Revision 8 records approval of A, B and C, the Linux CI step, C2 implementation and Windows verification.
