# Stage 003 — FastAPI for operator review

| Revision | Date | Selected task | Status | Baseline |
| --- | --- | --- | --- | --- |
| 3 | 2026-12-28 | M2.4B recover a batch from SQLite | done | `d7d06e3` |

**Authorization.** The owner accepted [M2.3H](002-application-architecture.md#handoff-verification), the M2.4A design and the [M2.4B SQLite implementation](#sqlite-recovery-verification). HTTP implementation, new dependencies, configuration changes, infrastructure and deployment remain outside this authorization.

**Accepted direction.** Keep the modular monolith. Give one local operator five operations on small monitor batches. Store both original CSVs in one immutable SQLite row alongside the existing decision table. Prove that a fresh Python process can resume a batch before adding FastAPI.

[Evidence](#current-evidence-and-assumptions) · [HTTP](#http-contract) · [Storage](#ownership-and-recovery) · [Dependencies](#dependencies-and-packaging) · [M2.4B](#m24b--recover-a-batch-from-sqlite) · [Verification](#sqlite-recovery-verification) · [Handoff](#handoff)

## Goal and scope

An operator can submit a pair of CSVs, inspect any offer against the entire catalog, record an explicit decision, resume after a restart and export the same result as the [offline workflow](../../README.md#review-a-csv-batch-offline). The [project brief](../PROJECT_BRIEF.md#first-complete-product-slice) also calls for a review interface. This plan defines what a client needs. The standalone form keeps its current behavior.

**Preserve** the [M2 batch contracts](001-monitor-workflow.md#m2-batch-contracts-revision-11), [monitor identity v1.1](../EVALUATION.md#monitor-identity-policy-v1), [review policy](../EVALUATION.md#review-by-evaluation-purpose), CLI commands, SQLite decision rows, JSON formats, historical artifacts and seals. Keep the file importer restricted to trusted local forms. No changes to matching, evaluation, data rights or replacement policy. Keep F1-S sealed and [M3 blocked](001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release). No model, paid service or quality study.

## Current evidence and assumptions

| Observed at the baseline | Consequence for the design |
| --- | --- |
| [CSV input](../../catalogmatch/csv_input.py) preserves cells and hashes the original bytes. [Batch assembly](../../catalogmatch/batch.py) binds the two hashes in role order and shares catalog objects across cases. | A BOM or newline change starts a new packet. A rule change can leave its ID untouched. Store the bytes and a separate processing version. |
| [The workflow](../../catalogmatch/workflow.py) can prepare, decide, read and export without a form. [The register](../../catalogmatch/register.py) creates its table on write and opens an existing database read-only on resume. | The caller currently supplies both CSVs again. A new service needs durable inputs and an initialized, empty register before the first progress read. |
| A [modified form](002-application-architecture.md#review-findings) admitted a citation to an invented value. Direct validation against the originals rejected it. [The strict decoder](../../catalogmatch/decision_json.py) checks duplicate keys before a dictionary can hide them. | Accept original files and raw decision bytes. Never reconstruct evidence from a client view, HTML or reserialized JSON. |
| The [synthetic rehearsal](../m21-synthetic-pilot.md#rehearsal-artifacts) exercised 100 offers and 200 references. [Windows timings](002-application-architecture.md#final-decision-timings) put preparation near 87–89 ms and a median direct write near 4 ms with a prepared packet. | Rebuilding on each request can dominate a write. Start there for simple recovery. Measure end-to-end requests before adding a cache. These offline figures establish no HTTP latency target. |

**Assumptions for review.** Start with synthetic data, one trusted operator, one local process and one private on-disk database. Requests may overlap. The operator keeps the returned batch URL or the two original files. No batch directory, server-side drafts, correction endpoint, shared accounts, remote access or background jobs. Revisit these assumptions before supporting multiple owners or real supplier data.

## Decisions and constraints

[D20](../DECISIONS.md) covers local persistence. D11 remains provisional and O03 remains open. The HTTP contract below is the accepted design for later work. D06 requires human review where evidence is insufficient. The stricter current M2 policy requires a decision for **every** offer.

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
- **Proposed HTTP limits.** Allow 64 KiB per CSV, 144 KiB for the complete multipart body, 100 offers, 200 references and 512 KiB per decision. This bounds the initial scan at 20,000 pairs and leaves room for the alias map and evidence. The [synthetic inputs](#execution-record) fit. Verify real boundary cases and decision sizes before accepting these limits. They leave the offline contract unchanged.
- **Transport.** Reject unsupported media types and content encodings. Count actual bytes [at ASGI receive](https://www.starlette.io/middleware/#inspecting-or-modifying-the-request) before buffering or spooling beyond the total limit, even without `Content-Length`. For uploads use the [form multidict](https://www.starlette.io/requests/#request-files) with two files, zero text fields, bounded file reads and cleanup on failure. Check all occurrences. For decisions collect the bounded [request stream](https://www.starlette.io/requests/#body) exactly once. Keep multipart and JSON on separate routes.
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

| Review point | Recommendation and trade-off |
| --- | --- |
| D11 | Use FastAPI for HTTP and [Pydantic response models](https://fastapi.tiangolo.com/tutorial/response-model/) for explicit views. Keep SQLite for this single-owner workload. PostgreSQL would introduce a service, driver, migrations and a second persistence path without evidence of need. Reconsider for multiple hosts, access isolation or measured write contention. Keep D12 deferred. |
| O03 | Retain CPython 3.12, standard-library core, [venv, pip and setuptools](002-application-architecture.md#python-package-and-installation). Keep 3.12.4 for exact historical replay. Propose a [project extra](https://packaging.python.org/en/latest/specifications/pyproject-toml/#optional-dependencies) named `api` with FastAPI, Pydantic when imported, [python-multipart](https://fastapi.tiangolo.com/tutorial/request-files/) and minimal [Uvicorn](https://uvicorn.dev/installation/) for local serving. Declare other directly imported packages explicitly. Isolate [HTTPX for TestClient](https://fastapi.tiangolo.com/tutorial/testing/) in API test tooling. Keep HTTP imports out of the offline import graph and HTTP tests outside standard discovery. |
| Locking | When API dependencies are authorized, prefer one reviewed [uv.lock](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile) over parallel platform-specific pin lists. This adds a tool for API development. Pin its version, review the resolved graph and test [locked sync](https://docs.astral.sh/uv/concepts/projects/sync/) in fresh Windows and Linux environments with the API extra alone and with test tools. Keep existing offline pip commands. No framework versions, tool install or lock approved yet. |
| Wheel | [The wheel check](../../tests/check_wheel.py) asserts an exact file list and no `Requires-Dist` metadata. Even optional dependencies produce conditional entries. At the extra approval point require exactly the approved conditional entries, zero unconditional dependencies, a clean base install with no HTTP packages, and a separate locked API install. Preserve the isolated CLI and register checks. |

## Tasks

| ID | Status | Outcome | Depends on |
| --- | --- | --- | --- |
| M2.4A | done | This design, constraints and next task | Accepted M2.3H and authorization to design |
| M2.4B | done | Persist and recover the original pair locally | Accepted M2.4A, SQLite and B scope |
| M2.4C | draft | In-process FastAPI upload, progress and case inspection with bounded inputs | B, HTTP contract, dependency, lock and packaging approval |
| M2.4D | draft | Submit decisions and export through HTTP with offline parity | C and approval of the existing-store write path |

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

**Environment limits.** The sandbox could not resolve PyPI for the pinned build backend and could not locate the installed Chromium. The isolated wheel build and browser checks passed on retry with approved access. No Linux or hosted CI run for B. These are synthetic software checks. No independent quality review, F1-S access, HTTP implementation or new runtime dependency.

## Review

**M2.4A accepted.** The highest risks are losing decision information during JSON decoding and accepting a different batch after restart. The controls are raw-byte validation and verified reconstruction before use. Local access, retention, limits, processing-version discipline and cost per request remain assumptions. The probes verify current Python behavior only. They provide no evidence of HTTP safety, operator usability or matching quality.

**M2.4B implementation review.** AI-assisted review covered the changed files, failure paths, package contents, local links and synthetic evidence. No outstanding B blocker found. The existing `record_decision` still creates a register on demand. The B checks use it only on an initialized temporary store. Keep the [existing-store write policy](#decision-and-result-integrity) as a prerequisite for HTTP decision submission.

## Handoff

M2.4B is complete. M2.4C remains a draft. Before HTTP work, settle the scope of D11 and O03, versions, lock tooling and packaging approval. Preserve the separate CLI register and shared validator.

## Revision notes

- 2026-12-28 · Revision 1 records design-only authorization, the initial API proposal and the restart acceptance criteria.
- 2026-12-28 · Revision 2 records acceptance of M2.4A and local SQLite persistence, and authorization to implement M2.4B.
- 2026-12-28 · Revision 3 records owner acceptance of M2.4B after Windows verification.
