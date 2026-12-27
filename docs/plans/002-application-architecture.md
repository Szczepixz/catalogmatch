# Stage 002 — Application architecture and dependency management

| Revision | Date | Selected task | Status | Baseline |
| --- | --- | --- | --- | --- |
| 3 | 2026-12-27 | M2.3C review logic and strict JSON | review | `d712d90` plus accepted local M2.3B changes |

**Approved direction**

Keep the offline commands working from a checkout. Extract a small Python package next to them. A caller with the authoritative batch in memory should be able to validate and store a decision without reading HTML. Keep the file importer for local use. [M2.3C verification](#review-and-json-verification) covers the first extraction.

**Why this matters.** The median CLI import took 263.6 ms across 100 synthetic decisions. Validation against a decoded packet took a fraction of a millisecond in a separate probe. More importantly, a modified form could admit an invalid row and prevent a later export. Reuse the validator and control the source of the packet.

[Evidence](#current-system) · [Findings](#findings-and-priorities) · [Design](#proposed-design) · [Reproduction](#reproduction-boundaries) · [Environment](#environment-proposal) · [Tasks](#migration-plan) · [Checks](#validation-matrix) · [Handoff](#handoff)

## Goal and scope

[Stage 001](001-monitor-workflow.md#m22c-execution-revision-25) owns the evaluated monitor workflow and its historical results. This plan owns reuse, packaging and migration before an HTTP adapter. [M3](001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release) stays blocked. The owner accepted M2.3A, the migration plan and option B, a modular monolith with a flat application package. After accepting the M2.3B tests, the owner authorized M2.3C including the Unicode fix. Further stages, installations and configuration changes still require approval.

Preserve the [approved batch contracts](001-monitor-workflow.md#m2-batch-contracts-revision-11), [monitor identity v1.1](../EVALUATION.md#monitor-identity-policy-v1), [review policy](../EVALUATION.md#review-by-evaluation-purpose) and [decisions](../DECISIONS.md) D01, D03, D05–D10, D13–D19. D11 is provisional, D12 deferred and O03 remains open until approval. No automatic decision, new retrieval rule, new quality study, final-test access, model execution, new data rights, paid use, API, database migration or deployment. One writer, one selected slice at a time. Follow the [workflow](../WORKFLOW.md) and [publication rules](../DOCUMENTATION.md).

## Current system

The diagram, inventory and findings below describe the M2.3A baseline. Since [M2.3C](#review-and-json-verification), the renderer and importer use the same in-memory review module. Batch export uses the review and JSON modules directly. Application imports no longer load the archive reader.

At review start the working tree was clean. Local main included 4fdfa65 and 1648e17 beyond the local tracking ref 509321d. No fetch or live publication check. The CI result [recorded for 509321d](001-monitor-workflow.md#decision-validation-and-offline-ci-revision-22) predates both commits. 2ff92a8 combined pilot tools with M2.2A, 509321d tightened decision checks and added CI, 4fdfa65 carries the English comparison, and 1648e17 adds verification.

An AST walk of all 57 tracked Python files found 33 root modules, 24 test modules, 55 distinct directed root-to-root import edges, no cycles and no third-party imports. Count one edge per importing/imported module pair, including imports inside functions. The analysis also inspected template loading, subprocesses, CLI names, tests, manifests and sibling paths. These dependencies do not appear in the Python graph.

```mermaid
flowchart TD
    CSV["Offers + catalog CSV bytes"] --> B["monitor_batch.build_packet"]
    B --> T["project + review_shortlist"]
    T --> P["Cases, aliases, lists and context"]
    D["operator_demo"] --> R["operator_review.render_form"]
    P --> R
    H["operator-review.template.html"] --> R
    R --> F["Offline HTML with embedded packet"]
    F --> UI["Browser and local drafts"]
    UI --> J["Downloaded decision JSON"]
    F --> I["operator_decision_import"]
    J --> I
    A["alaska_monitor JSON hooks"] --> I
    C["operator_review.comparison"] --> R
    C --> I
    I --> S[("SQLite operator_decisions")]
    S --> E["monitor_batch export"]
    P -->|"Rebuilt from CSV"| E
    I -->|"parse_json + validate"| E
    E --> O["Ordered JSON snapshot"]
    P --> Q["Pilot capture then sealed scoring"]
    F --> V["Read-only DOM verification"]
```

Arrows show data and functions supplied to a consumer. The pilot also drives the real CLI and browser for transport. The model simulations never write operator decisions.

### Responsibilities and dependencies

| Files in the checkout | Actual role and coupling |
| --- | --- |
| [monitor_batch.py](../../monitor_batch.py) | Lines 19–85 define seven fields, strict CSV decoding and input digests. Lines 88–106 project, alias and assemble cases in explicit query order. Lines 109–147 open SQLite read-only, revalidate through the importer and project results. Lines 150–180 dispatch CLI, serialize and exclusively create outputs. |
| [deterministic_baseline.py](../../deterministic_baseline.py), [title_identifier_baseline.py](../../title_identifier_baseline.py), [title_review_shortlist.py](../../title_review_shortlist.py) | The first supplies projection, NFC/case folding, transport removal and identifier handling. The second uses them to extract intact code sets and veto disagreements in comparable identifiers. The third collects the ordered unranked survivors, reasons and conflicts in one pass. Its list-only entry point also serves the demo. F2-D1 Jaccard ranking and the unique-result diagnostic are separate experiments. Neither decides a batch match. |
| [operator_demo.py](../../operator_demo.py), [operator_review.py](../../operator_review.py), [template](../../operator-review.template.html) | The demo has its own synthetic version, A/B aliases and list-only cases. Python compares condition and response time, including a single title fallback, and generates all pair snapshots. The renderer reads a sibling file and escapes the script data. Inline CSS and JS support the selectors, seven-field variant table, citations, drafts, explicit save and download. Inspection does not select. |
| [operator_decision_import.py](../../operator_decision_import.py), [alaska_monitor.py](../../alaska_monitor.py) | Import reads HTML and JSON, validates, serializes and owns the write. It imports two JSON hooks from an archive loader and comparison from the renderer. Export imports the same parser and validator. The loader never needs to open an archive to run the application. |
| [monitor_pilot.py](../../monitor_pilot.py), [monitor_pilot_freeze.py](../../monitor_pilot_freeze.py), [monitor_pilot_shortlist.py](../../monitor_pilot_shortlist.py) | Generate fictional inventory, CSVs and ledger. Replay the visible review and reconcile the key. Verify, capture lists using only CSV paths, seal, then diagnose and score. The scorer imports the application and shared inference functions. The product never imports the key or scorer. |
| [monitor_pilot_rehearsal.py](../../monitor_pilot_rehearsal.py), [monitor-pilot-browser.cjs](../../monitor-pilot-browser.cjs) | Recheck the sealed run, use scripted answers to drive downloads, subprocess imports, restart and exports. The driver checks CLI messages, snapshots and rows independently. |
| [monitor_pilot_form.py](../../monitor_pilot_form.py), [monitor-pilot-form.cjs](../../monitor-pilot-form.cjs) | Reuse driver helpers and seals. The worker sees only the form and logs rendered state. The verifier joins observations after capture. Keep this separate from scripted decisions. |
| [diagnostic_pairs.py](../../diagnostic_pairs.py), [annotation_ledger.py](../../annotation_ledger.py), [development_identities.py](../../development_identities.py), [f1_pool.py](../../f1_pool.py) | Historical ALASKA selection, adjudication, provenance, membership and pool construction. Depend on archive preparation, manifests and original inputs. No application role. |
| [development_baseline.py](../../development_baseline.py), [development_replay.py](../../development_replay.py), [decision_simulation.py](../../decision_simulation.py) | F2-D1 rankings and provenance, M1 verified attempts and offline simulated acceptance. The simulator also imports the archive duplicate-key hook. Its control and first-choice policies are research only. |
| [model_comparison_freeze.py](../../model_comparison_freeze.py), [model_comparison_run.py](../../model_comparison_run.py), [model_comparison_report.py](../../model_comparison_report.py), [comparison_gpu.py](../../comparison_gpu.py), [launcher](../../run_model_comparison.ps1), [guard](../../comparison_firewall.ps1) | M1.1 paired request freeze, isolated Windows execution, telemetry and sealed aggregate reporting. The report imports runner helpers. Importing the module does not run inference. |
| `monitor_shortlists.py`, `monitor_model_conflict.py`, `monitor_review_warnings.py`, `monitor_review_groups.py`, `monitor_model_fallback.py`, `monitor_upc_fallback.py`, `tv_title_context_filter.py`, `tv_trailing_inclusion.py`, `tv_compatibility_guard.py` | Historical retrieval alternatives, warnings, grouping and TV filters. Some reuse title and projection functions. None are active batch fallbacks. |
| [tests](../../tests), [examples](../../examples/synthetic-monitors) | Python unit tests, synthetic integration and real CLI/SQLite subprocess tests share unittest discovery. [Variant fixtures](../../tests/operator-variants.cjs) run a separate offline browser round trip. [PowerShell tests](../../tests/test_comparison_firewall.ps1) use in-memory doubles. Public CSVs support smoke tests. |

## Findings and priorities

P1 blocks reuse by a backend. P2 is worthwhile during preparation. P3 belongs with backend design. P4 needs evidence of a bottleneck or a separate product decision. Severity concerns the proposed use. The current tool assumes small, locally controlled batches.

| Priority and location | Observed cause and effect | Proposed action | Change risk and verification |
| --- | --- | --- | --- |
| P1 · importer 66–86, renderer 26–37 | One CLI process reads the whole HTML, searches it with a multiline expression and strictly decodes the complete packet for **one** decision. A server calling this entry point would repeat presentation work per request. | Split the HTML reader from a callable packet-based write. Prepare a trusted batch once per processing scope. | High. Exercise the same invalid cases on both paths, compare persisted bytes and exports, prove the direct path needs no form or CLI, measure each path separately. |
| P1 · importer 32–63, batch 88–106 and 109–130 | The embedded version is asserted by the form. It cannot authenticate its own evidence. Changing a blank offer part number in a synthetic form while keeping its version allowed a citation. Export from the originals rejected that row, then the valid replacement conflicted. | Require server-owned input bytes or a verified reconstruction for the direct path. Keep file mode for trusted local forms. Document the limitation. | High. Test the changed-evidence case against the original batch before any DB access. Never silently replace the existing row. See [trust boundary](#decision-path-and-trust-boundary). |
| P1 · importer 10–29, 89–97, batch 13–16, 120–126 | Export imports an executable adapter. Duplicate-key and non-finite handling crosses into the archive loader. Malformed structures can surface as KeyError, TypeError or AttributeError. The CLI printed the supplied unknown query in a diagnostic probe. | Give the application its own strict JSON codec, explicit input errors and one semantic validator. Separate expected conflicts, corrupt stored data and I/O failures. | High. Preserve rejection before DB creation, exact retry/conflict behavior and safe error text. Test unknown IDs with a sentinel, malformed shapes and non-finite values. Never expose raw exception strings over HTTP. |
| P1 · batch 109–147 and importer 72–86 | Read policy, row validation and business output are intertwined. The writer has a good atomic conflict check but can only be reached through file import. Calling both paths from HTTP would invite a second validator or unsafe read-then-write. | Put parameterized reads and writes in one SQLite module, with a connection per operation. Keep validation and result mapping outside SQL. | High. Test rollback, two independent connections, retries, packet isolation, existing register compatibility and missing database in read-only mode. |
| P2 · batch 31–106 and 150–176 | Inputs are path-bound even though the reader already works from bytes. The CLI also owns output formatting. A second adapter could normalize bytes before hashing, or reorder IDs. | Expose preparation from the exact two byte sequences and ordered results from validated decisions. Retain the path functions and CLI. | Medium. Compare BOM, LF/CRLF, quoted newlines, numeric IDs, empty rows, swapped headers, output bytes and non-overwrite behavior. |
| P2 · template 83–94, 227, 331 and importer 44–58 | JavaScript `trim()` and Python `strip()` disagree. Chrome allowed a citation containing only U+0085, saved and downloaded the draft, then import failed. | Track a separate UI correction. Align evidence availability and blank-rationale checks with Python while preserving raw cells. No relaxation in the importer. | Medium. Add a failing browser example first, cover U+0085, U+FEFF, normal spaces and mixed text, then compare DOM, citations and old downloads. A template edit changes HTML bytes. Keep it out of a behavior-preserving move. |
| P2 · root layout, renderer 27, tests/operator-variants.cjs 4–12 | Application, diagnostics and experiments share one search path. The template is a sibling. There is no distribution allowlist. Browser checks depend on ambient Playwright and a hard-coded Python launcher. | Introduce an explicit package, resource lookup, wheel test away from the checkout and optional npm lock. Pass the test interpreter explicitly. | Medium. Verify imports, template and full CLI in an isolated install. Test Node resolution without global paths on Windows and Linux. |
| P3 · batch version, SQLite key, browser local storage | Only decisions persist in SQLite. An API restart would lose a memory-only batch. The current form cannot query the register. Identical bytes identify the same packet across rule or UI changes. | Decide batch ownership, durable raw storage, access, size limits, expiry and processing-version policy with the backend. Retain original bytes and version binding. | High if guessed now. Reopen after restart, compare aliases and pending state, test changed bytes, concurrent requests and incompatible versions before exposing HTTP. |
| P4 · renderer 29–37, shortlist 9–26, batch export | Catalog objects are shared in Python but repeated in serialized cases. The form contains all pair comparisons. Title codes are recomputed while scanning the catalog per offer. Export rebuilds suggestions it does not display. | Retain the small-batch representation. Profile larger workloads first. Consider one prepared catalog, lazy views or a versioned compact form only when measured. | Medium to high. Compare memory, latency, full ordered predictions, all reasons, snapshots and historical forms. Avoid an unbounded global cache. |

**Keep as designed.** No Python import cycle or eager model dependency was found. Retrieval and comparison already work without SQLite, HTTP or CLI. The product uses deterministic evidence, retains unknowns, exposes the full catalog, caps suggestions at three and requires an operator. Preserve HTML escaping, text rendering, raw fields, explicit ordering, separate drafts, strict validation on both sides of persistence, exclusive output creation and SQL uniqueness. Keep the independent checks in `monitor_pilot_shortlist._diagnose` and `monitor_pilot_rehearsal.compare` even where they resemble application code. Reusing the implementation as its own oracle could conceal drift.

### Decision path and trust boundary

1. **Prepare.** Hash each original byte sequence before changing line endings or decoding. The version is `monitor-batch-v1-` plus SHA-256 of ASCII `<offers_sha256>:<catalog_sha256>`. Use the same bytes for parsing. Preserve raw decoded cells, unique case-sensitive IDs, order including integer-like strings, aliases R1 onwards, and the complete alias map. Treat the resulting shared dictionaries as read-only. IDs, ledger and key are outside inference.
2. **Display.** The offline renderer enriches cases with pair comparisons and embeds escaped JSON in the script element with ID `packet`. Comparison derives condition and response time from original fields using Python rules. The seven-field comparison table is a different view. Drafts are local browser state. Never trust a client-supplied catalog, comparison, shortlist or packet version as the underlying batch.
3. **Decode.** Keep the legacy HTML extraction confined to one adapter, including strict packet parsing. Keep the original importer arguments. For direct use pass the already prepared, trusted packet and raw decision bytes. Reject duplicate keys at every depth, NaN, infinities and float overflow such as `1e999` before conversion to a plain object loses evidence. A future HTTP schema can check the transport shape but cannot recover duplicates after a permissive decode. [Python JSON behavior](https://docs.python.org/3.12/library/json.html#repeated-names-within-an-object)
4. **Validate once per submission.** Require the v1 format, packet and known query, matching map where applicable, unique known references, action consistent with selections, valid inspection and nonblank reason. Require nonblank citations on both sides for every selected match or the inspected unresolved pair. Check optional match flags and allow empty drafts only where permitted. Recompute supplied snapshots for selected plus inspected references. Existing v1 accepts omitted snapshots. Do not silently make them mandatory, sort selection arrays or drop unknown payload fields. These checks cannot prove what a person saw or whether a match is correct.
5. **Write.** Serialize the same sorted-key, Unicode, finite JSON before opening the register. Keep `operator_decisions(packet, query_id, payload)`, composite primary key and `INSERT … ON CONFLICT(packet, query_id) DO NOTHING`. On collision compare the existing serialized payload in the same write transaction. Identical means `Already imported`. A different payload must fail. Preserve `Imported` for a new row. The adapter owns creation, commit/rollback and close. A Python connection context alone does not close it. Keep table initialization distinct from the DML guarantee. No lock across rendering, file I/O or model work. [Python 3.12 connection context](https://docs.python.org/3.12/library/sqlite3.html#how-to-use-the-connection-context-manager) and [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html)
6. **Resume and export.** Read by packet with `mode=ro`, validate row membership, uniqueness, stored query vs key, strict JSON and every decision against the authoritative packet. Reuse an ordered projection for state and export. Preserve the current export error for zero matching rows. A future initial progress view may show all pending separately. Emit exactly one row per query in input order, selected original IDs in catalog order, and distinct `pending`, `match` and `unresolved`. No negative catalog conclusion. Preserve UTF-8, indentation, final LF and exclusive creation.

**Performance evidence.** [M2.2C](../m22-form-verification.md#timings) measured 263.3 ms p50 and 269.7 ms p95 including process startup. The 80-import control isolated the importer revision. HTML grew only 0.23%. In this review a 9,894,295-byte form was parsed on every separate CLI import. The existing rehearsal measured 263.6 / 276.8 ms and 26.51 s for 100 first imports. In a separate in-process diagnostic on downloads 1, 11, …, 91, median HTML read was 6.0 ms, regex search 57.6 ms, strict packet decode 82.7 ms and semantic validation 0.036 ms. Timed sequentially with `perf_counter`, ten samples, no CLI startup or SQL in this breakdown. These medians are not additive or a promised speedup. The benefit to verify is **zero HTML reads and zero full packet decodes per direct decision**. A separate CLI invocation still pays the old cost. A cache keyed only by a user-supplied version would preserve neither integrity nor process lifetime.

## Proposed design

### Options compared

| Criterion | A · minimum extraction at root | B · flat application package, explicit modules | C · src/catalogmatch and full install |
| --- | --- | --- | --- |
| Simplicity | Fewest edits, more peer scripts | One package and a small set of stable root names | Familiar install model, more bootstrap steps |
| Maintenance | Rules can drift between scripts | Ownership visible, one validator and register | Strongest physical boundary after migration |
| Testability | Fast source tests, weak install signal | Direct function tests plus a real wheel smoke test | Installed imports by default, still test resources |
| Migration cost | Low | Medium, selective extraction and one resource move | Higher, adjust every interpreter, worker and replay environment |
| Regression risk | Low initially, higher with a second adapter | Moderate, names and historical source paths survive | Higher for zero-install demo, historical imports and script launchers |
| FastAPI reuse | Possible if callable seams are extracted | Shared workflow callable from both adapters | Equally good after install |
| AI development | Research and runtime easy to confuse | Inference inputs isolated, experiments remain callable | Good isolation with a separate migration of shared code |
| First clone | Immediate, unclear entry points | Immediate, clear package and reproducible optional setup | Installation required, standard once set up |
| Engineering demonstration | Small diff, few visible boundaries | Explains data integrity, tests and packaging with a working demo | Strong packaging signal, harder to justify breaking the walkthrough |

**Prefer B.** This is a modular monolith with one product workflow. Keep related batch and review behavior together and separate actual I/O at the edges. A solves part of the performance problem but leaves distribution and imports ambiguous. C reduces accidental imports from the checkout, a [real packaging advantage](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/). Here a clean checkout already runs without installation. C would require an installation before invoking root tools, or path injection. Revisit C when an installed application becomes the primary interface. For B, explicitly verify the installed wheel outside the checkout to catch shadowed or missing modules. No service split, framework-specific domain classes, generic repository or dependency container.

### Target checkout before HTTP

```text
catalogmatch/
    __init__.py
    csv_input.py
    batch.py
    review.py
    decision_json.py
    register.py
    workflow.py
    form.py
    templates/
        operator-review.template.html
monitor_batch.py                  # CLI and compatibility functions
operator_decision_import.py        # legacy file import and CLI
operator_review.py                # compatibility imports
operator_demo.py                  # demo fixture and CLI
deterministic_baseline.py         # shared inference source
title_identifier_baseline.py
title_review_shortlist.py
monitor_pilot*.py                 # unchanged replay tools
monitor-pilot-*.cjs
...                               # remaining research modules and PowerShell at root
tests/                            # existing discovery and separate browser script
examples/synthetic-monitors/
docs/
    data/
    plans/
pyproject.toml                    # proposed
package.json                      # proposed, browser checks only
package-lock.json                 # proposed, generated
ruff.toml
.github/workflows/ci.yml
```

```mermaid
flowchart TD
    CLI["Root CLI and compatibility functions"] --> W["catalogmatch.workflow"]
    CLI --> F["form + packaged template"]
    F --> J["decision_json"]
    F --> R["review: compare and validate"]
    API["Future HTTP adapter"] -.-> W
    W --> X["csv_input"]
    W --> B["batch: cases and ordered results"]
    W --> J
    W --> R
    W --> S["register: SQLite only"]
    B --> T["Shared projection and shortlist modules"]
    S --> DB[("Existing SQLite register")]
    E["Historical tools and tests"] --> CLI
    E --> T
```

Arrows here mean **depends on**. The workflow may use the concrete SQLite module. No product import of the CLI, HTML from the workflow, evaluation tools, archive loader, model runners or HTTP framework. A future adapter may read trusted case data and call pure comparison directly. Check this by invoking the direct workflow without a template and inspecting the actual shipped modules.

### File mapping and limits

| Current symbols or files | Proposed destination and responsibility |
| --- | --- |
| `monitor_batch.PRODUCT_FIELDS`, `_records`, decoding and row checks in `_read_table` | `csv_input.py` accepts bytes, returns decoded records and digest. Keep path reading, safe role errors and an explicit compatibility function for `_read_table` at root while [test_monitor_pilot.py](../../tests/test_monitor_pilot.py) imports it. |
| `monitor_batch.build_packet` and projection loop in `build_results` | `batch.py` assembles the packet from decoded snapshots and projects ordered results from validated decisions. Retain the existing nested shape. Keep `monitor_batch.build_packet(offers_path, catalog_path)`, `PRODUCT_FIELDS`, `build_results(packet, database)` and CLI entry points. |
| `operator_review.attribute`, `operator_review.comparison` and `operator_decision_import.validate` | Combine the related pure checks in `review.py`. Share comparison between rendering and validation. Retain existing names for callers. No parser, database or template access here. |
| `operator_decision_import.parse_json`, numeric and key checks, payload encoding | `decision_json.py` owns strict decoding and register serialization. Keep two small product-local JSON hooks to avoid editing the historical ALASKA loader. Preserve ValueError compatibility and messages used by callers. Test behavior directly. No generic serialization framework. |
| SQL in `operator_decision_import.import_decision` and `monitor_batch._read_decisions` | `register.py` handles connections, schema initialization, read-only row loading and transactional insert/compare. Move row and packet validation to `workflow.py` using `review` and `decision_json`. Root importer keeps path arguments, legacy decoding and CLI output. |
| Application steps currently embedded in root functions | `workflow.py` coordinates `prepare_batch(offers_bytes, catalog_bytes)`, `record_decision(packet, decision_bytes, database)` and `build_results(packet, database)`. Proposed internal names. Avoid a second object graph. Keep output file handling at the CLI. |
| `operator_review.render_form`, template and importer HTML lookup | `form.py` renders and extracts the legacy packet. Single resource `templates/operator-review.template.html`. Move without editing the inline CSS/JS. Keep a root compatibility import. Fix relative links in README, M2.1 report, plans 000, 001 and this plan during the move. |
| `operator_demo.py`, the three shared inference modules | Leave in place. Keep the demo version and compatibility calls. Explicitly ship the three pure modules, even though some helpers serve research. This avoids copying algorithms or rewriting pinned imports. Their top-level names are a collision risk, so use isolated installs. |
| All other files in the responsibility table, `docs/data/`, `docs/EVALUATION.md`, existing examples and historical reports | Leave unchanged except the link-only updates above. Do not move or merge runners, scorers, guards or historical diagnostics. Keep test paths. Add targeted tests, adjust only the Node interpreter selection in the browser fixture. Keep `ruff.toml` and `.gitattributes` unchanged. |

**For the backend design session.** Use raw CSV snapshots under application control and rebuild once on load or restart. Retrieve offers by original query, references by alias and original ID. Derive lists and explanations during preparation and compare only requested pairs for an interactive view. Keep the offline form self-contained. Run the same validation before persistence and use the register for progress and export. Distinguish invalid inputs, unknown cases, conflicts, storage faults and invalid stored data without returning paths or payloads. Scope a batch to its owner before any cross-request reuse. Define retention, maximum input sizes, transaction contention and consistency across workers before choosing any storage or cache. Do not accept client file paths. SQLite supports [one concurrent writer](https://www.sqlite.org/lang_transaction.html). Start from short synchronous operations and measure contention before changing database or execution model.

A future model can produce a separate candidate or score from projected fields with a recorded version, latency and evaluation against the same candidate pool. It must not read keys, write operator decisions or silently change packet semantics. Only add an integration interface when an evaluated second implementation needs it.

## Reproduction boundaries

A recorded hash, a runtime-enforced check and a versioned public interface have different jobs. A version computed from the original CSVs binds two input byte sequences. It says nothing about code, suggestions or the authenticity of submitted HTML. Compare the appropriate outputs separately.

| Evidence | What is bound and how to preserve it |
| --- | --- |
| ALASKA and F1 | `diagnostic_pairs.PILOT` and `annotation_ledger.DATA` resolve relative to the source file. Keep all [data files](../data) at their paths. Adjudications pin diagnostic and pilot JSON with LF normalization and private reviews/key with exact bytes. Archive and provenance checks stay in the historical flow. `development_identities.load_validated_manifest` checks the v1 owner snapshot. `development_baseline.DEVELOPMENT_SHA256` pins the accepted manifest. `f1_pool.py` checks a normalized ledger digest. Do not run pool construction or open F1-S. |
| [F2-D1](000-feasibility.md#f2-d1-development-ranking-results-revision-23-2026-11-18) | `development_baseline.SOURCE_FILES` records raw bytes for `alaska_monitor.py`, `annotation_ledger.py`, `deterministic_baseline.py`, `development_baseline.py`, `development_identities.py` and `diagnostic_pairs.py`, plus Git commit, dirty state, Python and platform. The same algorithm can produce different provenance bytes on a different checkout. Preserve originals including newline policy. |
| Historical F3, [M1](../m1-decision-simulation.md#reproduction) | Keep `docs/data/f3-development-request.json` with its [explicit LF rule](../../.gitattributes) and `f3-exact-evidence-prompt.txt` with its recorded stripping convention. `development_replay` verifies R45, R46_INDEX, R47, R48, R49_GRADES, R51, R51_GRADES, R53 and R53_PREDICTIONS including nested bodies and responses. Eight private directories are required. The R46 index was first pinned retrospectively. Preserve the published aggregate stdout hash with final LF. |
| [M1.1](../m11-model-comparison.md#reproduce-the-aggregates-offline) | `model_comparison_freeze.WEIGHTS/RUNTIME` bind models and runtime inventory. `model_comparison_run.FREEZE` binds the manifest. `model_comparison_report.SEALS` bind both runs and transitively requests, responses and telemetry. Preserve sibling PowerShell paths, aliases, isolation and report digest. Replay of saved results is distinct from live inference. Neither is required during routine migration. |
| [Revision 86](000-feasibility.md#fresh-monitor-shortlist-protocol-revision-86) and later monitor work | At `92f9687` the LF digests match all three named inference modules. Today only `deterministic_baseline.py` still matches R86. The title modules changed for explanations in `2ff92a8`. For R86 use the recorded sources. Subsequent protocols combine these with the specifically frozen `monitor_shortlists` (120), `monitor_model_conflict` (124), `monitor_review_warnings` (126), `monitor_review_groups` (127), `monitor_model_fallback` (128) and `monitor_upc_fallback` (130). These six LF digests match this checkout. Some helpers were still uncommitted at measurement time. Check their hashes individually. |
| TV diagnostics | [Revisions 75–84](000-feasibility.md#frozen-tv-title-context-filter-revision-75) record working-file digests for `tv_title_context_filter.py`, `tv_trailing_inclusion.py` and `tv_compatibility_guard.py`. All three raw hashes match this working tree, which has mixed newlines. The first two also have published LF hashes. A Git blob can differ from raw working bytes. Preserve the declared convention for each check. |
| [M2.1A–B](001-monitor-workflow.md#m21b-evidence-freeze-revision-17) | Actual CPython **3.12.4** for exact generation. `platform.python_version()` enters `manifest.json`. `INPUTS` checks both CSVs, construction and manifest exactly. `FIRST_PASS` checks pairs, outcomes and protocol from LF-normalized `docs/data/monitor-pilot-review-v1.txt`. `_artifacts` embeds LF hashes keyed by **path** for `monitor_pilot.py`, `monitor_pilot_freeze.py` and `docs/EVALUATION.md`. Even a prose edit to the last file can invalidate `freeze.json`. `verify` rebuilds and checks all seven evidence files and membership. Keep the published digest externally fixed. |
| [M2.1C](../m21-synthetic-pilot.md#reproduction-and-integrity) | `monitor_pilot_shortlist.FREEZE` checks B. `capture` imports `monitor_batch.build_packet` and `PRODUCT_FIELDS`, writes suggestions and their seal before joining the key. `score` checks the seal and evidence, then writes audit, metrics and run. The evaluator LF source hash is published. `monitor_pilot_rehearsal.RUN` pins the run manifest, also checked by the form verifier. |
| [M2.1D](../m21-synthetic-pilot.md#rehearsal-artifacts) and [M2.2C](../m22-form-verification.md#reproduction-and-limits) | For historical D, the application was `b01583f`. The two measured driver files `monitor_pilot_rehearsal.py` and `monitor-pilot-browser.cjs` match LF blobs in `2ff92a8`, which already changes the app. For the English form use application `4fdfa65` and verification tools in `1648e17`. Current LF hashes match the English pair plus `monitor_pilot_form.py` and `monitor-pilot-form.cjs`. Both drivers resolve sibling CJS files and call root modules via `sys.executable -m`. Keep the distinct HTML and driver hashes for each run. Partial and final export hashes agree across both versions. |

**Preservation procedure.** Keep historical reports, seals, private artifacts and tracked paths intact. For source archaeology inspect a specific Git blob without switching the working tree. For example, from Python in the repository root compare `hashlib.sha256(subprocess.check_output(["git", "show", "92f9687:title_identifier_baseline.py"]).replace(b"\r\n", b"\n")).hexdigest()` with R86. Only use LF replacement for conventions that specify it. Reassemble a historical run in an isolated location from its own application and verified helper versions when the original authorized inputs exist. A missing original remains an explicit limitation.

For current compatibility retain the README invocations, exact CLI status/messages tested by the rehearsal, module exports, template script marker, v1 payloads and shared SQLite files. Never copy a historical expected hash from the output under test. Stop on unexplained drift and keep both outputs private. A future intentional change to a bound source, format, rule, protocol or form gets a separate approved version or dated regression reference, with code revision, relative source inventory, newline policy, runtime, original inputs, outputs, rationale and cross-version checks. Do not edit prior seals to make a new run pass.

## Environment proposal

### What is actually needed today

| Scope | Dependencies and evidence |
| --- | --- |
| Python product | CPython 3.12 with standard library including csv, hashlib, json, sqlite3, Unicode handling, pathlib and argparse. No Python runtime package to install. Check `sqlite3.sqlite_version` on a different build. The current [UPSERT syntax](https://www.sqlite.org/lang_upsert.html) requires SQLite 3.24.0 or newer. A browser opens the standalone form. No Node or separate SQLite executable is required for an operator. |
| Development and correctness tests | Standard-library unittest, temporary files, mock and subprocesses. [CI](../../.github/workflows/ci.yml) installs Ruff 0.17.0 separately. No pytest, format gate, type checker or coverage dependency. Git is useful for source provenance. Windows also has the optional PowerShell double test. |
| Browser regression | Node built-ins plus `playwright` only, no Playwright Test runner. The [1.62.1 manifest](https://raw.githubusercontent.com/microsoft/playwright/v1.62.1/packages/playwright/package.json) accepts Node >=20, but [mkdtempDisposableSync](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsmkdtempdisposablesyncprefix-options) in the fixture needs **24.4.0** or newer. Use the tested 24.19.0 line for reproduction. Chromium needs its browser binary and on Linux possibly OS libraries. `CHROMIUM_EXECUTABLE` can select an existing Chrome for a separate check. |
| Research only | Standard-library replay with approved private inputs. Some earlier extraction records name pypdf 6.9.2 and pdfplumber 0.11.9, with no tracked Python imports. [M1.1](001-monitor-workflow.md#m11-local-inventory-revision-6) live execution used Windows PowerShell, firewall controls, llama.cpp server and tokenizer, DLLs, model weights, CUDA and nvidia-smi. Keep all of this outside the product, ordinary CI and default development install. |

There is no tracked Python project manifest, requirements file, environment lock, npm manifest or npm lock at the baseline. A clean checkout is sufficient for the demo and tests. The browser scripts presently need a separately discoverable installation. The existing CI job on Ubuntu uses Python 3.12, read-only contents permission, pinned actions, no persisted checkout credentials, push and pull request triggers, a ten-minute timeout, discovery and Ruff. It does not install or inspect the product wheel, test Windows, or run browsers.

### Tool choice

| Mechanism | Role and decision for CatalogMatch |
| --- | --- |
| [venv](https://docs.python.org/3.12/library/venv.html) and [pip](https://pip.pypa.io/en/stable/topics/local-project-installs/) | Default. venv isolates packages for an already selected interpreter. pip installs projects, wheels and dependency groups. Recreate environments per OS. Neither pins the interpreter, SQLite or browser. Keep source-only commands. Editable installation is useful for development outside the root. A regular install is essential to test distribution contents. |
| [pyproject.toml](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/) and [dependency groups](https://packaging.python.org/en/latest/specifications/dependency-groups/) | One standard metadata source for the interpreter range, build backend and direct dependencies. Put Ruff in dev, outside published runtime metadata. This file alone does not resolve or lock transitives. Keep Ruff settings in one existing file. |
| [Requirements and hashes](https://pip.pypa.io/en/stable/topics/repeatable-installs/) | Straightforward pip input for a pinned environment, especially one platform. Hand-maintained runtime/dev lists would duplicate metadata. No empty requirements files. If a target later requires pip-only deployments, generate its fully pinned, hash-checked requirements from one approved resolution and verify clean installs per platform. |
| [uv lockfile](https://docs.astral.sh/uv/concepts/projects/layout/) and [sync](https://docs.astral.sh/uv/concepts/projects/sync/) | Strong candidate **when the first runtime dependency graph arrives**. A cross-platform lock plus `uv sync --locked` detects stale metadata. `uv sync --locked --no-dev --no-editable` fits a runtime install. Today a new required bootstrap tool solves little. If approved later, pin uv itself in CI, maintain one reviewed `uv.lock`, check both platforms, separate build requirements and test a fresh production-only sync. |
| [Poetry](https://python-poetry.org/docs/basic-usage/#installing-with-poetrylock) | Viable integrated environment, resolution and lock workflow. No existing Poetry investment or publishing requirement offsets another required CLI. Do not mix lock owners. |
| [npm ci](https://docs.npmjs.com/cli/v12/commands/npm-ci/) | Use a private root manifest for the three CommonJS scripts. Generate and version the lock with one recorded npm version. CI should fail on manifest/lock disagreement. The Python environment does not manage these tools. |

**Policy.** Keep CPython 3.12.x as the tested application range pending compatibility evidence. Use actual CPython 3.12.4 in a separate historical replay environment. A test patch of `platform.python_version` in the pilot fixtures exercises the manifest field on other patch releases. It cannot certify exact runtime reproduction. Log Python, SQLite, OS, pip/build backend, Node, npm, Playwright and browser versions where relevant. Exact tool pins below do not guarantee identical system libraries or byte-identical wheels.

### Proposed configuration excerpts only

The following fragments and future commands are **unexecuted proposals**. Do not add them in M2.3A. The explicit distribution list prevents accidental installation of experimental modules alongside the product. Use [setuptools configuration](https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html), [package data](https://setuptools.pypa.io/en/latest/userguide/datafiles.html) and [importlib.resources](https://docs.python.org/3.12/library/importlib.resources.html#importlib.resources.files). Keep the distribution private. Version `0.1.0` is illustrative and independent of packet v1.

```toml
[build-system]
requires = ["setuptools==84.2.1"]
build-backend = "setuptools.build_meta"

[project]
name = "catalogmatch"
version = "0.1.0"
requires-python = ">=3.12,<3.13"
dependencies = []

[dependency-groups]
dev = ["ruff==0.17.0"]

[tool.setuptools]
packages = ["catalogmatch"]
py-modules = [
    "monitor_batch", "operator_decision_import", "operator_review", "operator_demo",
    "deterministic_baseline", "title_identifier_baseline", "title_review_shortlist",
]
include-package-data = false

[tool.setuptools.package-data]
catalogmatch = ["templates/operator-review.template.html"]
```

Read the resource as UTF-8 via `files("catalogmatch").joinpath("templates", "operator-review.template.html").read_text(encoding="utf-8")`. Confirm actual form bytes because the working template may be CRLF. Inspect the built wheel and metadata, including accidental data files. Verify candidate [setuptools](https://pypi.org/project/setuptools/84.2.1/) and [pip](https://pypi.org/project/pip/26.3.1/) pins on clean builds before adoption. Keep the build isolated and version build inputs separately. The [pip group option](https://pip.pypa.io/en/stable/user_guide/#dependency-groups) needs pip >=25.1. The inspected base pip was 24.0.

```json
{
  "name": "catalogmatch-browser-checks",
  "private": true,
  "engines": { "node": ">=24.4.0 <25" },
  "scripts": { "test:variants": "node tests/operator-variants.cjs" },
  "devDependencies": { "playwright": "1.62.1" }
}
```

The upper bound is a proposed tested major, not an observed incompatibility. [engines is advisory by default](https://docs.npmjs.com/cli/v12/configuring-npm/package-json/#engines). Select the interpreter explicitly in CI. Generate `package-lock.json` using [`npm install --package-lock-only`](https://docs.npmjs.com/cli/v12/commands/npm-install/#package-lock-only) at adoption, inspect registry URLs and integrity entries, then test `npm ci` in a clean environment. A lock does not install [matching browsers](https://playwright.dev/docs/browsers#install-browsers). Keep the recorded Chrome override optional and avoid global resolution. Ignore only generated environments and outputs such as `.venv/`, `node_modules/`, `build/`, `dist/` and `*.egg-info/`. Keep both manifests and the npm lock visible.

### Future setup and release checks

The [existing walkthrough](../../README.md#run-locally) remains the zero-install path. After packaging, create a new development environment from the root. No activation or global installation is necessary.

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .venv\Scripts\python.exe).Path
& $python -m pip install "pip==26.3.1"
& $python -m pip install --only-binary=:all: --group dev
& $python -m pip install -e .
& $python -m unittest discover -s tests -v
& $python -m ruff check .
& $python -m pip wheel --no-deps --wheel-dir dist .
$env:CATALOGMATCH_PYTHON = $python
```

```sh
python3.12 -m venv .venv
export CATALOGMATCH_PYTHON="$PWD/.venv/bin/python"
"$CATALOGMATCH_PYTHON" -m pip install "pip==26.3.1"
"$CATALOGMATCH_PYTHON" -m pip install --only-binary=:all: --group dev
"$CATALOGMATCH_PYTHON" -m pip install -e .
"$CATALOGMATCH_PYTHON" -m unittest discover -s tests -v
"$CATALOGMATCH_PYTHON" -m ruff check .
"$CATALOGMATCH_PYTHON" -m pip wheel --no-deps --wheel-dir dist .
```

Use a fresh output directory for each [wheel build](https://pip.pypa.io/en/stable/cli/pip_wheel/). In a second empty 3.12 environment install only the resulting wheel with `python -m pip install --no-index /absolute/path/to/the-built.whl`, run `python -m pip check`, then test outside the checkout with no injected paths. For a regular source install use `python -m pip install .` without the dev group. Setup may download tools. The application and ordinary tests must still run offline.

After Node configuration, optionally run `npm ci`, `npx playwright install chromium` and `npm run test:variants`. On a suitable Linux CI runner use `npx playwright install --with-deps chromium` during setup. These installs are separate from offline test execution. Set `CATALOGMATCH_PYTHON` to an executable path so the fixture can pass it directly to `execFileSync`. Preserve the existing OS fallback when unset. Run the two pilot drivers with the same selected Python. Their use of `sys.executable` already propagates it.

**Later only.** At the API decision declare direct dependencies actually imported or run, such as FastAPI, Pydantic if used directly and an [ASGI server](https://fastapi.tiangolo.com/deployment/manually/#asgi-servers) such as Uvicorn. Choose versions and a reviewed lock then. Keep HTTP test tooling in dev. A future container should install the verified wheel and locked runtime in a clean stage, keep batch inputs and SQLite on writable persistent storage outside the image, and exclude browser tooling, research, model weights, private inputs and local artifacts. No container, deployment target or ORM decision is needed here.

## Quality controls

- **Keep now.** Standard-library unittest already exercises pure functions, fixtures, corrupt inputs, subprocesses, real SQLite and recovery. Keep discovery and focused filename patterns. Separate the fast offline suite, PowerShell doubles, browser fixture, exact synthetic replay and private research by commands. No directory reshuffle or pytest conversion is justified.
- **Improve on touched boundaries.** All 33 root modules have module docstrings. Of 202 Python function definitions including nested helpers, 45 have docstrings and none have return annotations. Type new entry points, bytes vs text, IDs, decisions, nullable results and the register outcome. Use small TypedDict or Literal definitions for genuinely reused shapes. Document ordering, ownership, idempotency, accepted legacy fields and failure modes. Avoid annotating every historical helper or using assertions for untrusted input.
- **Lint and formatting.** Keep [Ruff](../../ruff.toml) at py312 and E4, E7, E9, F. The [initial trial](001-monitor-workflow.md#decision-validation-and-offline-ci-revision-22) reported 87 default diagnostics. Keep a single [Ruff configuration](https://docs.astral.sh/ruff/configuration/). Trial import sorting and format checks only on new package files as a separate review if they improve consistency. No bulk auto-fixes on hash-bound sources.
- **Later if useful.** Trial one of mypy or Pyright when the typed workflow has multiple callers. Choose based on actual missed errors and maintenance effort. Use targeted branch coverage for rejection and transaction gaps if needed. No percentage threshold, mandatory pre-commit, redundant test framework or second checker. A narrow CI wheel smoke and separate optional browser check address demonstrated gaps first.
- **What another engineer should see.** Lead with one runnable demo, an explicit path through the package, a worked retry/conflict example and a measured replay. Explain why a title hit needs review, how a missing target differs from an empty list, why raw bytes define a packet, why validation runs again on export, why product code cannot import answer keys, and how wheel contents are verified. Preserve negative results and distinguish scripted transport from independent human validation.

## Migration plan

Each row is a separately reviewable change. S denotes a narrow test or setup change and M spans a few collaborating files. All future stages are draft until selected. Stop after the chosen stage. Apply the [validation matrix](#validation-matrix) and update this plan and [STATE](../STATE.md) with the actual base, changed files, results, limitations and next action. Rollback below means restore the prior implementation of the affected slice through a reviewed change, preserving other work and all user data. No Git operation or destructive cleanup is implied.

| Stage | Size | Status | Depends on | Deliverable |
| --- | --- | --- | --- | --- |
| M2.3A | M | done | M2.2C | This review, baseline and handoff |
| [M2.3B](#m23b--pin-the-application-boundary) | S | done | A and approval | [Compatibility and rejection tests](#operator-contract-verification) |
| [M2.3C](#m23c--extract-review-and-strict-json) | M | review | B and approval | [Pure review and independent strict JSON](#review-and-json-verification) |
| [M2.3D](#m23d--reuse-the-register-without-html) | M | draft | C | Direct decision workflow and SQLite adapter |
| [M2.3E](#m23e--prepare-and-read-a-batch-without-paths) | M | draft | D | Byte preparation and shared result projection |
| [M2.3F](#m23f--make-browser-checks-reproducible) | S | draft | B and configuration approval | Optional npm setup and interpreter selection |
| [M2.3G](#m23g--package-and-test-the-product) | M | draft | E, F and packaging/CI approval | Shippable resource and tested wheel |
| [M2.3H](#m23h--verify-the-handoff) | S | draft | G | Fresh-environment verification and readiness decision |

### M2.3B — Pin the application boundary

**Baseline.** Check [the contracts](001-monitor-workflow.md#m2-batch-contracts-revision-11), [decision fixes](001-monitor-workflow.md#decision-validation-and-offline-ci-revision-22), [test_monitor_batch.py](../../tests/test_monitor_batch.py), [test_monitor_export.py](../../tests/test_monitor_export.py), [test_operator_demo.py](../../tests/test_operator_demo.py) and the four root operator/batch modules. Confirm `git status --short --branch` and inspect intervening changes. Run the existing focused tests first. Do not start package work.

- **Scope and reason.** Add only uncovered cases in `tests/test_operator_contracts.py` or the nearest existing test. Current tests cover rejection, draft handling and order well. The next extraction needs observable parity between the real CLI and in-process calls. Use tiny synthetic CSV bytes and temporary paths. No production, template, manifest, CI or historical changes.
- **Cases.** Exercise the real `python -m operator_decision_import` via `sys.executable` for a legacy decision without snapshots and a current multi-selection with snapshots. Check canonical stored text against an independently specified expectation, including Unicode, nested key order and unchanged list order. Retry with reordered JSON object members, then attempt a conflicting replacement. Cross-check explicit results from the original CSVs in a new process. Verify no register creation on invalid input including malformed shape, missing packet, duplicate nested keys, overflow and snapshot mismatch. Reuse existing coverage instead of duplicating every case.
- **Acceptance.** Distinguish exit code, stdout, stderr, row count, original payload and exported bytes. Lock the exact retry, conflict and changed-input diagnostics used by the driver. Do not freeze accidental raw exception text or record acceptance of altered HTML as a desired behavior. Establish the two negative probes in the [execution record](#execution-record) as migration risks. An unexpected baseline failure gets a separate finding and a scoped fix decision.
- **Validation and fallback.** Run the new file and existing focused tests, then Core and Example below. Review the diff for tautological assertions. No matching evaluation or browser replay needed. Risk is overspecifying private helpers. If a new assertion relies on internals, replace it with an equivalent observation at the CLI or register boundary. Keep the existing suite intact. The output is a passing compatibility baseline and a list of any unresolved failures.

### M2.3C — Extract review and strict JSON

- **Scope.** Create `catalogmatch/__init__.py`, `review.py`, `decision_json.py` and focused tests. Redirect imports in `operator_review.py`, `operator_decision_import.py` and `monitor_batch.py`. Leave HTML, register SQL, all historical sources and packaging alone.
- **Decision.** Accept the flat package and small independent product JSON hooks. Move comparison and validation unchanged first, then normalize malformed input errors at the boundary. Preserve the supported CLI outcomes and v1 optional fields. Use narrow ValueError subclasses where callers must distinguish failure. Keep paths, raw values and exceptions out of user-facing malformed-input details.
- **Acceptance.** Direct comparisons and validation require no filesystem or database. No application import of `alaska_monitor`. A sentinel unknown query produces a safe error. Test booleans, malformed mappings, lists, finite numbers, empty citations and drafts, Unicode fallback and tampered snapshots. Keep current example HTML and pilot bytes. Run Core, Example, Pilot and Variant.
- **Risk and fallback.** Accidental changes to strict parsing or comparison affect both import and export. Compare old/new outputs, revert only the import switch and extraction together on drift. Do not touch the historical loader to remove a few duplicated lines.

### M2.3D — Reuse the register without HTML

- **Scope.** Add `register.py` and `workflow.py` inside the package, update the two root CLI adapters and add direct-vs-file integration tests. Move SQL and the stored row checks into their respective owners. Keep input parsing, template, table, keys, payload representation, export format and file CLI intact. No batch cache or durable batch schema.
- **Decision.** A caller supplies an authoritative prepared packet and raw decision bytes. A file caller separately obtains a packet from the existing form. Both call the same workflow. Expose a distinct conflict outcome for later mapping while retaining existing CLI wording. Keep connections local and read rows from one consistent statement.
- **Acceptance.** Record multiple decisions with the same packet and no HTML present. Compare accepted rows, conflict and retry outcomes and partial/final exports to the old path using separate fresh registers. Reject mismatched maps, snapshots and a citation blank in the authoritative source even when an edited HTML copy claims otherwise. Test locked/failed writes, independent connections, no partial replacement, close on error, missing register and corrupt stored data. Run Core, Example, Variant, Transport and Timing.
- **Risk and fallback.** The main risk is accepting a decision before validation or losing an existing one. Compare with a synthetic register populated by the baseline under the same schema. Restore the former code path on mismatch, retain failed files privately, never rewrite a register. No legacy CLI speed claim.

### M2.3E — Prepare and read a batch without paths

- **Scope.** Extract `csv_input.py` and `batch.py`, extend `workflow.py` and keep path/CLI functions in `monitor_batch.py`. Test byte preparation and result projection. No changes to retrieval, template, aliases, data formats, ordering or empty-export semantics.
- **Decision.** Use the exact bytes both for identity and decoding. Keep role-specific errors. Reuse query order, the full alias map and a single catalog object for all cases. Workflow returns data to its caller. CLI writes files exclusively after complete validation.
- **Acceptance.** Compare direct and existing entry points for byte changes, filenames, quoted newlines, BOM and hostile input. Exercise direct preparation, case access, suggestions/context, comparison, write, discard memory, reconstruct and export from the same raw bytes. Verify all pilot digests, including ordered suggestions. Run Core, Example, Pilot, Display and Transport.
- **Risk and fallback.** A changed byte source or alias order silently disconnects the register. Retain input bytes and inspect the first changed case before restoring the former packet builder and export projection. Preserve the `_read_table` compatibility call until its consumer is separately migrated.

### M2.3F — Make browser checks reproducible

- **Scope.** After approval add the private npm files, targeted ignore rule and README setup. In `tests/operator-variants.cjs` allow `CATALOGMATCH_PYTHON` to select one executable, defaulting to current Windows/Linux behavior. No CJS worker, Python pilot driver, frontend build or global installation changes.
- **Decision.** Start with Node 24.19.0, npm 12.1.0 and Playwright 1.62.1 from the inspected setup. Inspect lock provenance. Keep optional browser downloads separate from normal Python setup.
- **Acceptance.** On clean Windows and Linux paths, including spaces, run `npm ci` without `NODE_PATH`, install the matching Chromium, run Variant and confirm interpreter selection. Check Display on an exact replay environment, and Core without Node. Record unavailable platforms honestly.
- **Risk and fallback.** A browser package alone may leave the executable missing. Retain the existing browser override. Test the fallback in a clean checkout without a local npm installation so local modules cannot mask resolution errors. Restore the previous fixture launcher and setup as one slice if necessary.

### M2.3G — Package and test the product

- **Scope.** After approval use the proposed `pyproject.toml`, ignore rules, `catalogmatch/form.py` and single package resource. Move rendering and HTML extraction, retain the two root imports, update affected relative links and README setup. Add an installed-wheel smoke check and adjust `.github/workflows/ci.yml`. Keep `ruff.toml`, CSS, JS, matching code, frozen files and historical commands intact. No HTTP dependency, lock for an empty runtime or publishing.
- **Sequence.** First verify the resource move and link changes from source. Then test regular/editable installs and wheel contents. Finally use the dev group in CI, keeping the offline test job independent of browser setup. Use [setup-python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python) and, for an optional separate fixture job, [setup-node](https://docs.github.com/en/actions/tutorials/build-and-test-code/nodejs). Pin any new action to a reviewed full commit. Preserve existing least privileges. Use a lightweight Windows smoke or record independent Windows evidence.
- **Acceptance.** Run Core, Example, Install, Variant, Display and Transport. No runtime import of research, tooling or private files. Existing commands work in the checkout. The wheel alone renders the template and supports preparation, decision import and export from another directory. Check normal and editable installs separately. CI must lint with the approved version.
- **Risk and fallback.** A source checkout can hide a missing resource or module. Inspect the artifact rather than relying on editable tests. If the switch fails, return template and lookup together, restore configuration and links as one change, keep the already tested workflow.

### M2.3H — Verify the handoff

- **Scope.** Review the actual plan, README, CI, changed tests and distribution. Record results here and update STATE. Record O03 in [the register](../DECISIONS.md) only if settled and authorized. No new features, release, HTTP design, refactoring or edits to historical findings.
- **Acceptance.** Run the full relevant matrix once on the final candidate and reconcile [readiness](#readiness-for-fastapi). Use one complete transport rehearsal plus independent repeat when behavior, nondeterminism or an intentional new reference is at issue. Compare to the published pair. Verify hosted checks on the actual revision if available.
- **Risk and fallback.** Conflating local and hosted evidence or a synthetic pass with quality approval. Mark missing checks explicitly and reopen only the affected stage if a gate fails. Output a go/no-go for API design, never implicit permission to implement it.

### Separate UI follow-up

After the unchanged-form baseline, scope the U+0085 correction as a small behavior change in the template and `tests/operator-variants.cjs`. Reproduce in Chrome and Chromium before changing it. Keep raw text intact, assert that unusable fields cannot be cited and a saved draft remains importable. Compare old and new visuals, downloads, DOM observations and exports. Keep the historical HTML digest and record an intentional new reference separately. Restore the prior template if broader behavior changes. This edge case does not require changing product identity or blocking the direct workflow.

## Validation matrix

Use [README commands](../../README.md#run-locally) from the root with CPython 3.12. On Windows substitute `py -3.12` for `python` outside a virtual environment. On Linux use `python3.12`. In a virtual environment select its own executable. For focused discovery replace the filename as appropriate.

```sh
python -m unittest discover -s tests -p test_monitor_export.py -v
python -m unittest discover -s tests -v
ruff check .
```

| Check | Trigger | Required observations |
| --- | --- | --- |
| Core | Every implementation stage | Focused tests first, then all offline Python tests and Ruff with the existing selectors. Baseline 150, preserve all original cases and add meaningful ones. Review Git diff including untracked files, secrets, relative links and artifacts. Documentation-only revisions need proportionate checks. |
| Example | Any product, CLI or installation change | [Demo](../../README.md#try-the-offline-demo), [synthetic simulator](../../README.md#try-the-decision-simulator) in the source checkout, [CSV walkthrough](../../README.md#review-a-csv-batch-offline). Verify 0001 and 0002 suggest R1, 0003 has none, 0002 can be unresolved. Retry, conflict, partial and final results, no overwrite and no output on invalid input. Keep hostile values as text. |
| Pilot | Changes to preparation, matching, freeze or their imports, plus before Display or Transport | Follow [generate](../../README.md#generate-the-synthetic-monitor-pilot), [freeze and verify](../../README.md#verify-the-synthetic-pilot-key) and [capture/score](../../README.md#measure-the-synthetic-shortlist) with real 3.12.4. Use new private directories. Verify the external freeze digest, 4 inputs, 7 evidence files, 5 run files, 60/20/20 key, 20,000 pairs, [packet and four JSON hashes](../m21-synthetic-pilot.md#reproduction-and-integrity) and the pre-join seal. Expect 22/60, 38 empty misses, 72 empty and 28 singleton lists. Stop on any drift even if totals agree. |
| Variant | Browser, renderer, decision or packaging changes | `node tests/operator-variants.cjs` using pinned tooling. Check overflow, conflicts, keyboard, narrow views, hostile strings, drafts, multiple selections, unresolved, downloads and real imports. Prefer Playwright Chromium, add a Chrome check at the final handoff. |
| Display | Template/resource, packet, comparison, explanations or browser environment changes | Run the [DOM verifier](../../README.md#verify-the-english-form-in-chromium) **before** rehearsal. Check [HTML and observation hashes](../m22-form-verification.md#reproduction-and-limits), no failures, 100 explanations split 12/18/8/34/28, 200 aliases per case, 136 ordered overflow rows, six refresh conflicts, no unrequested selections, identical suggestions. |
| Transport | Write path, register, preparation/export, download or final distribution changes | [Rehearsal](../../README.md#rehearse-the-synthetic-batch-in-chromium) with a fresh register. Require complete 100, probes, identical retry, rejected replacement, restart at 50, partial 30/20/50, final 60/40/0 twice, [published export hashes](../m21-synthetic-pilot.md#rehearsal-artifacts) and rejection of changed input. Check actual row payloads and references. |
| Timing | D and final candidate, or performance-sensitive changes | Use identical downloads and fresh independent registers. Time baseline CLI and direct path for 100 first writes on the same machine. Report preparation separately, p50/p95 by sorted positions 50/95, total, retry and conflict. Verify equal rows and exports first. Use a missing form and no HTML reader on the direct path. Investigate regressions without weakening checks or inventing a latency target. |
| Install | F for Node, G and H for both ecosystems | Clean tracked checkout without private tools or path injection. Source, editable and normal wheel in separate environments. Invoke shipped modules from an unrelated directory with copied synthetic CSVs. Inspect archive allowlist, package resource, actual import paths and `pip check`. Confirm standard-library runtime, no research, dev or Node requirement. Record Windows/Linux, hosted workflow and exact revision separately. |
| Historical | Only when a protected dependency or provenance contract may be affected | Verify applicable source digests and focused synthetic tests. Use the PowerShell doubles on Windows if relevant. Require permission and the original inputs for private replay. Do not rerun M1/M1.1 inference or acquire data to validate a structural change. |

### Readiness for FastAPI

Before starting backend implementation, check each outcome against the candidate revision.

- A Python caller can prepare from raw bytes, inspect and compare a case, decide, resume from the original inputs and export without rendering HTML or launching a CLI.
- Both entry points enforce the same decision checks. Submitted evidence cannot override the trusted batch in the direct workflow. The legacy file mode remains local and its trust assumption is documented.
- Existing commands, schemas, SQLite rows, hashes and pilot results remain compatible. The installed wheel needs no research runner, key or local tooling.
- Record the core suite, relevant pilot checks, runtime-only install, cross-platform evidence and any unresolved defects. Distinguish an unavailable hosted run from a pass. Confirm the new workflow on the actual candidate before treating CI as verified.
- Resolve batch ownership, durability, concurrency, error mapping and dependency locking during backend design. Obtain specific approval for production dependencies or infrastructure before using them. D11 and M3 remain separate decisions.

## Execution record

**M2.3A, 2026-12-26.** AI-assisted source review, official tool documentation checks and local diagnostics at `1648e17`. Changed only this new plan and the current-state pointer. No implementation, installation, configuration change or edit to protected files.

- Windows, CPython 3.12.4 and SQLite 3.45.3. All 150 offline tests passed. Ruff 0.17.0 passed with `ruff check --no-cache .`. Four PowerShell double cases passed without changing firewall policy. A temporary copy of all 96 tracked HEAD blobs outside the checkout, without Git or local materials, passed 150 tests, demo generation, sample preparation and synthetic simulation. The parent interpreter used `-S`. This was not a Linux run, a wheel build or a remote clone.
- Ruff and Playwright were absent from the default interpreter/module resolution. Used existing tools with explicit paths, Node 24.19.0, npm 12.1.0, Playwright 1.62.1 and Chrome 159.0.8154.113. Variant passed. Exact A–C replay verified the published key, suggestion, audit, metrics and run digests, including 22/60. Display reproduced the published HTML and observations with 100/100 explanations and 136/136 overflow rows. One new transport rehearsal passed all 100 imports, restart, duplicate/conflict and changed-input controls. The partial and both final export digests matched M2.1D. Two earlier runs and Chromium 153 are [historical evidence](../m22-form-verification.md), not additional runs in this review.
- Checked source hashes against the named public reports and historical Git blobs. Measured CLI and component timings as recorded [above](#decision-path-and-trust-boundary). Confirmed shared in-memory catalogs. No claim about larger batches, human review accuracy, deployed performance or model quality.
- **Negative probes, left open.** On example 0001, use a temporary altered form that fills the originally blank manufacturer part number without changing version. Cite that field against R1. The authoritative packet rejected it, the file importer accepted it, the original export failed and a corrected decision conflicted. An unknown query appeared verbatim in CLI stderr. On a separate synthetic copy set the offer description to U+0085 alone, cite it and a populated catalog field, choose unresolved and supply a reason. Chrome saved and downloaded the draft, import rejected it before DB creation. The [Python whitespace definition](https://docs.python.org/3.12/library/stdtypes.html#str.isspace) and [ECMAScript trim rules](https://tc39.es/ecma262/multipage/text-processing.html#sec-trimstring) differ.
- Documentation checks covered both diffs including the untracked plan, 106 local links including 58 heading targets, Markdown parsing, the embedded TOML and JSON, PowerShell syntax, whitespace and publication scope. The first Git Bash launch was blocked in the sandbox. A syntax-only retry passed for both shell examples. Mermaid blocks received a structural check only.
- No hosted CI or remote status check, bundled Chromium run, package install, Linux execution, live inference, private historical data replay, new matching experiment or F1-S access. Proposed configuration and future commands remain untested.

### Operator contract verification

**M2.3B · 2026-12-27 · done.** Started on clean local main at `d712d90`, three commits ahead of the local tracking ref `509321d`. The only change since `1648e17` was the committed M2.3A plan and state update. Added [test_operator_contracts.py](../../tests/test_operator_contracts.py) and updated this plan and [STATE](../STATE.md). No changes to existing tests, product code, template, configuration, datasets or seals.

**Gaps and checks.** Existing tests covered direct imports, blank fields, corrupt stored rows, drafts and result order. They decoded stored JSON or compared repeated exports. None invoked the importer CLI. Run `python -m unittest discover -s tests -p test_operator_contracts.py -v` with Python 3.12 from the root.

- Two synthetic offers and three references exercise legacy unresolved and current multi-match decisions. Separate Python and CLI registers must contain the same explicit v1 rows. Handwritten payload text fixes Unicode, nested key order, a finite extra field, citations, title fallback and snapshots for selected and inspected references. Reversing object members must preserve arrays and retry identity. A conflicting rationale must leave the original row intact.
- Independent result rows check partial and completed exports against direct calls and fresh CLI processes. Selection order differs from catalog order. The tests compare UTF-8 bytes including indentation and final LF, repeat the final export and change one CSV line ending. They check both streams and exit codes, including the exact [rehearsal](../../monitor_pilot_rehearsal.py) messages.
- Invalid shapes, missing embedded packet, duplicate nested keys, NaN, `1e999`, missing or unusable citations and a changed snapshot for the inspected but unselected reference must fail before register creation. The snapshot test also checks an existing register and a subsequent valid submission. Malformed-input checks allow safer diagnostics in C.

**Validation.** Windows, CPython 3.12.4, SQLite 3.45.3. All 22 focused tests passed before and after. The full offline suite passed 150 before and 157 after. All seven new tests also passed in reverse order in a temporary directory with only their source dependencies, no checkout metadata or `PYTHONPATH`. Ruff 0.17.0 passed `ruff check --no-cache .` before and after via an existing executable outside PATH.

**Example.** Scripted JSON submissions against CLI-generated forms verified the demo retry, synthetic simulator controls and the README CSV walkthrough. Suggestions were R1, R1 and empty. The partial result showed match, unresolved and pending. After identical form regeneration the last offer became unresolved. Two final exports were byte-identical. Checked non-overwrite, invalid inputs, escaped hostile text, conflict preservation and rejection of changed CSV bytes. No browser, full pilot, timing, hosted CI, Linux, model run, matching evaluation or F1-S access.

**Open findings.** Temporary probes reconfirmed the unknown ID in stderr (C) and the altered form that admitted a row, blocked export and prevented correction (D). The importer rejects a U+0085-only citation. The browser discrepancy remains a [separate UI follow-up](#separate-ui-follow-up). No test requires these defects to persist.

**Unicode finding, corrected in [M2.3C](#review-and-json-verification).** An otherwise valid decision for example 0001 with the JSON reason `"\ud800"` caused import to exit 1 during UTF-8 binding, after creating an empty SQLite table. With a prior valid row, the same probe for 0002 left the database byte-identical and a valid retry succeeded.

**Assessment.** The scoped B checks passed and the owner accepted the stage. AI-assisted implementation and local review covered the diff including the new file, publication scope, Markdown and 112 local links including 61 heading targets. The direct call here still takes a form path. The trusted in-memory workflow belongs to D.

### Review and JSON verification

**M2.3C · 2026-12-27 · review.** Local main still pointed to `d712d90` with both B documents modified and its test file untracked. Preserved that test byte for byte. The owner authorized this extraction, safe diagnostics and the Unicode correction. No changes to the template, SQL, matching, historical code, data, configuration or dependencies.

**Implementation.** Added [the package](../../catalogmatch/__init__.py), [review.py](../../catalogmatch/review.py) and [decision_json.py](../../catalogmatch/decision_json.py). Switched [operator_review.py](../../operator_review.py), [operator_decision_import.py](../../operator_decision_import.py) and [monitor_batch.py](../../monitor_batch.py) while retaining the existing root functions. The first mechanical extraction passed the 29 existing focused tests before error handling changed.

- Validate decoded objects, string lists, strict boolean flags and citations in memory. Recompute submitted snapshots from the offer and references, including the inspected reference. Keep optional fields and empty unselected drafts. The CLI reports controlled errors for malformed structures, unknown offers, unreadable files and storage failures.
- Both read paths use independent JSON hooks for duplicates, non-finite constants and float overflow. Check decoded keys and values for unpaired surrogates, skipping a second traversal of ASCII packets without possible surrogate escapes. Check UTF-8 encoding of the canonical text before opening SQLite. Arrays, extra fields, raw Unicode and sorted object keys retain their v1 representation.
- Added [test_review.py](../../tests/test_review.py) and [test_decision_json.py](../../tests/test_decision_json.py). Extended [stored decision checks](../../tests/test_monitor_export.py) with a lone surrogate in a nested key. New tests reproduced raw lookup and type errors, the disclosed query and file path, and the empty table left by a lone surrogate before the fixes. A test initially assumed valid JSON nested 2,000 levels must fail. Python accepted it. The malformed-input test now uses unclosed arrays without imposing a new nesting limit.

**Checks on Windows.** CPython 3.12.4, SQLite 3.45.3, Node 24.19.0, Playwright 1.62.1 and existing Chromium 153.0.8010.12 via the executable override.

| Check | Observed result |
| --- | --- |
| Core | 157 tests before, 172 after. All 44 focused tests passed. Ruff 0.17.0 passed before and after. All 22 B and C tests passed in a temporary source copy without the archive reader or research files. The two pure modules imported without SQLite or CLI adapters. |
| Unicode and errors | The unknown query disappeared from stderr. An escaped lone surrogate failed before database creation and left an existing database byte-identical. A valid pair survived SQLite as Unicode. Three corrupt stored payloads failed export without output. |
| Example | Demo and sample form SHA-256 values matched the pre-extraction files. Verified the synthetic simulator, suggestions, unresolved decision, retry, conflict, restart, both export states, non-overwrite, hostile text and changed inputs. |
| Pilot | Regenerated 4 inputs, 7 evidence files and 5 run files. Verified the external freeze digest, 60/20/20 key, 20,000 pairs, [packet, evaluator and four digests](../m21-synthetic-pilot.md#reproduction-and-integrity) and the pre-join seal. Still 22/60 hits, 38 empty misses and 72 empty / 28 singleton lists. |
| Variant and Display | The browser fixture passed. The full display replay reproduced the [HTML and observation digests](../m22-form-verification.md#reproduction-and-limits), all 100 explanations, 136 overflow rows, six refresh conflicts and the suggestion seal. |
| Transport | One full rehearsal completed 100 imports including retry, conflict, restart and changed-input checks. The 30/20/50 partial and both 60/40/0 final exports matched the [published hashes](../m21-synthetic-pilot.md#rehearsal-artifacts). |

**Assessment.** C acceptance checks passed locally. Display and Transport supplemented the planned checks because comparison, decoding and serialization affect both the browser and the register. Reviewed the diff including untracked files, the updated [STATE](../STATE.md), Markdown and relative links. This AI-assisted change awaits owner review. No hosted CI, Linux, installation, new quality study, model execution or F1-S access. The file adapter still trusts embedded evidence. The altered-form probe still blocks a later export and belongs to D. The [UI whitespace discrepancy](#separate-ui-follow-up) remains open.

## Handoff

The main risk is treating the rendered packet as authoritative across a new trust boundary. Performance work must preserve strict validation. The second risk is breaking an earlier freeze while adjusting imports or checkout paths. The selected migration keeps historical code in place and verifies behavior separately from source provenance.

**Approval points.** The architecture direction is accepted. Before F and G approve the npm files, Python packaging and CI changes, including supported versions and the build backend. Changes to v1 contracts, existing data, replacement rules, matching policy, identity, evaluation, deployment or significant production dependencies require separate scope. No such change is proposed for B–H.

**Next action.** Review C before authorizing [M2.3D](#m23d--reuse-the-register-without-html). Start D with a trusted prepared packet and a register compatibility check against the file workflow. Keep the SQL transaction and v1 payload unchanged.

**Revision 1.** Separated the completed monitor workflow from preparation for the first reusable application package.

**Revision 2.** Recorded approval of the direction, the test-only baseline and the Unicode rejection issue.

**Revision 3.** Recorded B acceptance, the review and JSON extraction, Unicode correction and replay results.
