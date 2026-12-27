# Stage 002 — Application architecture and dependency management

| Revision | Date | Selected task | Status | Baseline |
| --- | --- | --- | --- | --- |
| 11 | 2026-12-28 | M2.3H verify the handoff | done | `a38cdae` |

**Approved direction**

Keep the offline commands working from a checkout. [M2.3E](#batch-preparation-and-export-verification) supports a complete workflow from CSV bytes without HTML. Keep the file importer for trusted local forms. [M2.3F](#browser-setup-verification) pins optional browser tools separately from Python. [M2.3G](#package-verification) ships the offline workflow and form in a private wheel.

**Why this matters.** In M2.3A the median CLI import took 263.6 ms across 100 synthetic decisions. More importantly, a modified form could admit an invalid row and prevent a later export. Control the source of the packet and reuse the validator. See the [paired measurements](#decision-timings) for the cost of each path.

[Evidence](#current-system) · [Findings](#findings-and-priorities) · [Design](#proposed-design) · [Reproduction](#reproduction-boundaries) · [Environment](#environment) · [Tasks](#migration-plan) · [Checks](#validation-matrix) · [Handoff](#handoff)

## Goal and scope

[Stage 001](001-monitor-workflow.md#m22c-execution-revision-25) owns the evaluated monitor workflow and its historical results. This plan owns reuse, packaging and migration before an HTTP adapter. [M3](001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release) stays blocked. The owner accepted M2.3A, the migration plan and option B, a modular monolith with a flat application package. The owner accepted B through H, including packaging, local tool installation, the resource move, CI configuration and handoff verification. API design requires separate approval.

Preserve the [approved batch contracts](001-monitor-workflow.md#m2-batch-contracts-revision-11), [monitor identity v1.1](../EVALUATION.md#monitor-identity-policy-v1), [review policy](../EVALUATION.md#review-by-evaluation-purpose) and [decisions](../DECISIONS.md) D01, D03, D05–D10, D13–D19. D11 is provisional, D12 deferred and O03 remains open until approval. No automatic decision, new retrieval rule, new quality study, final-test access, model execution, new data rights, paid use, API, database migration or deployment. One writer, one selected slice at a time. Follow the [workflow](../WORKFLOW.md) and [publication rules](../DOCUMENTATION.md).

## Current system

The diagram, inventory and findings below describe the M2.3A baseline. Since [M2.3C](#review-and-json-verification), the renderer and importer use the same in-memory review module. Application imports no longer load the archive reader. [M2.3D](#register-and-workflow-verification) centralizes decision handling and SQLite access.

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
| [operator_demo.py](../../operator_demo.py), [operator_review.py](../../operator_review.py), [template](../../catalogmatch/templates/operator-review.template.html) | The demo has its own synthetic version, A/B aliases and list-only cases. Python compares condition and response time, including a single title fallback, and generates all pair snapshots. The renderer reads a sibling file and escapes the script data. Inline CSS and JS support the selectors, seven-field variant table, citations, drafts, explicit save and download. Inspection does not select. |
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
pyproject.toml                    # product, build backend and development group
MANIFEST.in                       # exclude checkout tests from the source distribution
package.json                      # optional browser checks
package-lock.json                 # generated by npm
ruff.toml
.github/workflows/ci.yml
```

```mermaid
flowchart TD
    CLI["Root CLI and compatibility functions"] --> W["catalogmatch.workflow"]
    CLI --> F["form + packaged template"]
    CLI --> J["decision_json"]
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

## Environment

### What is actually needed today

| Scope | Dependencies and evidence |
| --- | --- |
| Python product | CPython 3.12 with standard library including csv, hashlib, json, sqlite3, Unicode handling, pathlib and argparse. No Python runtime package to install. Check `sqlite3.sqlite_version` on a different build. The current [UPSERT syntax](https://www.sqlite.org/lang_upsert.html) requires SQLite 3.24.0 or newer. A browser opens the standalone form. No Node or separate SQLite executable is required for an operator. |
| Development and correctness tests | Standard-library unittest, temporary files, mock and subprocesses. [CI](../../.github/workflows/ci.yml) installs Ruff 0.17.0 from the dev group after source tests. No pytest, format gate, type checker or coverage dependency. Git is useful for source provenance. Windows also has the optional PowerShell double test. |
| Browser regression | Node built-ins plus `playwright` only, no Playwright Test runner. The [1.62.1 manifest](https://raw.githubusercontent.com/microsoft/playwright/v1.62.1/packages/playwright/package.json) accepts Node >=20, but [mkdtempDisposableSync](https://nodejs.org/docs/latest-v24.x/api/fs.html#fsmkdtempdisposablesyncprefix-options) in the fixture needs **24.4.0** or newer. Use the tested 24.19.0 line for reproduction. Chromium needs its browser binary and on Linux possibly OS libraries. `CHROMIUM_EXECUTABLE` can select an existing Chrome for a separate check. |
| Research only | Standard-library replay with approved private inputs. Some earlier extraction records name pypdf 6.9.2 and pdfplumber 0.11.9, with no tracked Python imports. [M1.1](001-monitor-workflow.md#m11-local-inventory-revision-6) live execution used Windows PowerShell, firewall controls, llama.cpp server and tokenizer, DLLs, model weights, CUDA and nvidia-smi. Keep all of this outside the product, ordinary CI and default development install. |

A clean checkout is sufficient for the demo and Python tests. The [browser setup](../../README.md#optional-browser-checks) uses a local npm installation. The Ubuntu workflow specifies Python 3.12, read-only contents permission, pinned actions, no persisted checkout credentials and ten-minute job timeouts. Pushes and pull requests run the source suite, lint and an isolated wheel check. Manual dispatch also runs the browser job.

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

### Python package and installation

The [manifest](../../pyproject.toml) lists the product package and seven root modules explicitly. [Setuptools](https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html) includes one [HTML resource](https://setuptools.pypa.io/en/latest/userguide/datafiles.html). The private version `0.1.0` is independent of packet v1. The [private classifier](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#classifiers) guards against accidental PyPI publication. The wheel has no third-party runtime dependencies. Keep research tools, tests, credentials, data and Node outside the distribution.

Use the [README instructions](../../README.md#optional-python-installation) for development and wheel verification. The [dev group](https://pip.pypa.io/en/stable/user_guide/#dependency-groups) requires pip 25.1 or later. The tested build uses [pip 26.3.1](https://pypi.org/project/pip/26.3.1/) and isolated [setuptools 84.2.1](https://pypi.org/project/setuptools/84.2.1/). Use a new output directory and a separate environment for each install mode. Run [the wheel check](../../tests/check_wheel.py) with the installed interpreter and `-I`. An editable install can mask a missing resource. Inspect archive contents and metadata as well as running the CLI.

For the [optional browser checks](../../README.md#optional-browser-checks), set `CATALOGMATCH_PYTHON` to an executable path and run the pilot drivers with the intended interpreter. Keep browser installation separate from offline tests.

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
| [M2.3C](#m23c--extract-review-and-strict-json) | M | done | B and approval | [Pure review and independent strict JSON](#review-and-json-verification) |
| [M2.3D](#m23d--reuse-the-register-without-html) | M | done | C and approval | [Direct decision workflow and SQLite adapter](#register-and-workflow-verification) |
| [M2.3E](#m23e--prepare-and-read-a-batch-without-paths) | M | done | D and approval | [Byte preparation and shared result projection](#batch-preparation-and-export-verification) |
| [M2.3F](#m23f--make-browser-checks-reproducible) | S | done | B and configuration approval | [Optional npm setup and interpreter selection](#browser-setup-verification) |
| [M2.3G](#m23g--package-and-test-the-product) | M | done | E, F and packaging/CI approval | [Packaged resource and tested wheel](#package-verification) |
| [M2.3H](#m23h--verify-the-handoff) | S | done | G | [Fresh-environment verification and readiness decision](#handoff-verification) |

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
| Variant | Browser, renderer, decision or packaging changes | `npm run test:variants` after [browser setup](../../README.md#optional-browser-checks). Check overflow, conflicts, keyboard, narrow views, hostile strings, drafts, multiple selections, unresolved, downloads and real imports. Prefer Playwright Chromium, add a Chrome check at the final handoff. |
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

**M2.3C · 2026-12-27 · done.** Local main still pointed to `d712d90` with both B documents modified and its test file untracked. Preserved that test byte for byte. The owner authorized this extraction, safe diagnostics and the Unicode correction. No changes to the template, SQL, matching, historical code, data, configuration or dependencies.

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

**Assessment.** C acceptance checks passed locally. Display and Transport supplemented the planned checks because comparison, decoding and serialization affect both the browser and the register. Reviewed the diff including untracked files, the updated [STATE](../STATE.md), Markdown and relative links. The owner accepted this AI-assisted change. No hosted CI, Linux, installation, new quality study, model execution or F1-S access. The altered-form probe motivated the direct path in D. The [UI whitespace discrepancy](#separate-ui-follow-up) remains open.

### Register and workflow verification

**M2.3D · 2026-12-27 · done.** The owner accepted C and authorized D only, including local compatibility, timing and frozen replay checks. Clean local `main` and `origin/main` both pointed to `9573d59` (B and C). No fetch. All 44 focused and 172 offline tests passed before extraction, as did Ruff 0.17.0. Created a private synthetic register and partial export using that commit in isolation.

**Implementation and trust.** Pass the read-only result of [monitor_batch.build_packet](../../monitor_batch.py) from the original CSV paths to [workflow.record_decision](../../catalogmatch/workflow.py) with each download's raw bytes and the register path. Strict decode, one semantic validation and canonical UTF-8 checking precede SQLite. [operator_decision_import.py](../../operator_decision_import.py) extracts the embedded packet for the same workflow and translates the result to CLI text. Updated the [README](../../README.md#review-a-csv-batch-offline) to explain why this adapter needs a trusted form.

- On example 0001, filling the blank offer part number in the form without changing the version still allowed a citation through file import. Export from the originals rejected the row and a correction conflicted. The authoritative path rejected the same citation before database creation and accepted the correction. It trusts its caller to supply the original packet. No new authentication or repair of prior rows.
- [register.py](../../catalogmatch/register.py) owns the existing table, parameterized insert with conflict suppression, exact comparison and read-only query. A trace on [Python 3.12](https://docs.python.org/3.12/library/sqlite3.html#transaction-control-via-the-isolation-level-attribute) showed schema initialization before the implicit transaction. The insert and collision lookup shared that transaction. Success committed, conflict rolled back and `closing` released each connection. A failed first write may leave an initialized table. No change to isolation, timeout or journal mode.
- `WriteResult.INSERTED` and `UNCHANGED` distinguish a first write from an identical retry. Catch `DecisionConflict` and `InvalidStoredDecision` before general input `ValueError`. SQLite access failures propagate as `sqlite3.Error`. A single `mode=ro` statement loads the packet's rows before the connection closes. `workflow.read_decisions` checks membership, duplicates, strict JSON, semantics and the stored key. An empty mapping is valid for this read. `monitor_batch.build_results` retains the empty-export error, ordered projection and existing output format.
- Two new [export error checks](../../tests/test_monitor_export.py) failed on C. SQLite included private invalid UTF-8 text in its decoding error, and failed file creation printed the destination path. A strict SQLite text decoder now reports invalid stored data. The batch CLI controls register and output errors. The rehearsal's messages, streams and exit codes are unchanged.

**Local verification.** Windows, CPython 3.12.4, SQLite 3.45.3, Node 24.19.0, Playwright 1.62.1 and Chromium 153.0.8010.12. Used existing tools with process-local overrides.

| Check | Evidence |
| --- | --- |
| Core | 57 focused and 185 total offline tests passed. Ruff 0.17.0 passed with `check --no-cache .`. [Register tests](../../tests/test_register.py) use real concurrent connections, barrier starts, identical and competing writes, different offers and packets, a trigger failure, held locks on insert and commit, recovery, closure and missing read-only input. Only the test contender uses a zero timeout. |
| Workflow | [Direct tests](../../tests/test_workflow.py) reuse [B's independent rows](../../tests/test_operator_contracts.py) for both formats, multiple selections, empty drafts, retries with reordered keys, conflicts and both export states. Checked reuse after CSV removal, packet immutability, edited evidence on both sides, IDs, map, inspected snapshot, strict numbers, Unicode and invalid stored data. |
| Compatibility | D read the legacy unresolved row created by C and repeated its partial export byte for byte. Reordered retry preserved it, replacement failed and D appended the current multi-match row. The schema, column metadata and schema version were unchanged. Integrity checks passed and C exported the extended register identically to D. |
| Example and Variant | Demo and sample HTML matched C. Verified the synthetic simulator, R1/R1/empty suggestions, unresolved 0002, restart, retry, conflict, partial and repeated final exports, hostile text, exclusive outputs and invalid inputs. Variant passed in Chromium and Chrome 159.0.8154.113. |
| Pilot | Reproduced 4 inputs, 7 evidence and 5 run files. Verified the external freeze digest, 100 offers, 200 references, 20,000 pairs, 60/20/20 key, pre-join seal, [packet, evaluator and four JSON hashes](../m21-synthetic-pilot.md#reproduction-and-integrity). Still 22/60 hits, 38 empty misses and 72 empty / 28 singleton lists. |
| Display | Before Transport, matched the [English form, observations and driver hashes](../m22-form-verification.md#reproduction-and-limits). Verified 100 explanations (12/18/8/34/28), all 200 aliases per offer, 136 overflow rows, six refresh conflicts, no unexpected selections and the suggestion seal. |
| Transport | One full rehearsal reached `complete 100`. Six probes, retry, conflict, restart at 50 and changed-input rejection passed. Checked 100 canonical rows against downloads, original IDs, citations, scripted references and 72 empty drafts separately. The 30/20/50 partial and both byte-identical 60/40/0 final exports matched the [published hashes](../m21-synthetic-pilot.md#rehearsal-artifacts). |

#### Decision timings

On the same Windows machine, repeat the [frozen rehearsal](../../README.md#rehearse-the-synthetic-batch-in-chromium) to obtain the 100 downloads. Use the original CSVs. For C, copy the root application modules, template and package from `git show 9573d59:<path>` into an isolated directory. Use a separate source copy for D. Run each CLI with the same `sys.executable -m`, its own working directory and no injected Python paths. Checked the module locations and baseline blobs. The direct copy omitted the template, generated forms and file importer.

1. Use a fresh register per path and series. Process the `decision` events in `events.jsonl` order, starting with positions 1, 50, 51, 100, 23 and 36. Rotate the first path per offer in the order C, D, direct. Reverse C and D for the second series. After six first writes retry the sixth download and reject the rehearsal's changed rationale. Time each operation with `perf_counter_ns`.
2. CLI preparation times the full `monitor_batch prepare` subprocess, including packet building, rendering and writing the 9,894,295-byte form. Probe `build_packet` separately inside a process for each CLI. Direct preparation calls it once. Each import includes strict decision decoding, validation, serialization, connection, schema check, transactional write or comparison and close. CLI also includes process lifetime, reading both files and extracting and decoding the whole packet. Direct timing starts with bytes in memory.
3. Before comparing times, check actual outcomes and exact rows after probes and at 50 and 100. Compare the partial and both final export bytes against the rehearsal. Both series passed. Exclude audits, exports, browser work and the two probes from first-write totals. Use sorted positions 50 and 95. Batch cost adds preparation once. The initial copy script confused the checkout and package directory names before measurement. Corrected the path check and used fresh directories.

| Series and path | Packet ms | Full HTML preparation ms | 100 first writes s | p50 ms | p95 ms | Retry ms | Conflict ms | Batch s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · C CLI | 84.52 | 270.24 | 25.474 | 254.12 | 261.90 | 248.66 | 253.70 | 25.744 |
| 1 · D CLI | 88.66 | 291.34 | 25.699 | 256.26 | 265.11 | 248.74 | 253.34 | 25.991 |
| 1 · D direct | 87.33 | — | 0.390 | 3.85 | 4.43 | 1.00 | 0.91 | 0.478 |
| 2 · C CLI | 88.95 | 272.12 | 25.681 | 256.05 | 266.72 | 252.92 | 248.99 | 25.953 |
| 2 · D CLI | 87.85 | 300.55 | 25.784 | 257.15 | 264.54 | 251.17 | 255.67 | 26.085 |
| 2 · D direct | 90.87 | — | 0.410 | 3.99 | 4.93 | 0.76 | 0.81 | 0.501 |

Including `Path.read_bytes()` for each direct submission gave 0.410 / 0.430 s for the 100 writes and 0.497 / 0.521 s per batch. These timings describe one scripted size and local disk, with a single retry and conflict per path per series. They exclude human effort, HTTP and concurrent load.

**Cost checks.** D CLI first writes took 0.9% and 0.4% longer. In separate C / D probes, median process start through exit with only the importer loaded was 66.03 / 67.11 ms (10 each). Median in-process file import was 160.07 / 160.36 ms (every fifth download from the first, 20 per fresh register). Six more alternating preparations per CLI gave medians of 273.66 / 272.76 ms. The initial preparation gap did not persist. Startup and import overhead could explain part of the small CLI difference. These independent medians cannot isolate a single cause.

A separate instrumented direct replay spent 343.48 of 359.78 ms inside `store_decision` across 100 writes. Counted 100 semantic validations on submission and another 100 on readback. The main saving comes from reusing the packet and removing repeated process and HTML work. SQLite still opens and commits per decision.

**Assessment.** D passed its local acceptance checks and the owner accepted the stage. All 57 focused tests also passed in a temporary source copy without Git metadata or research modules. AI-assisted review covered tracked and new files, publication scope, [STATE](../STATE.md), the timing table against both measurement series, Markdown and 212 local links including 97 heading targets. The caller still owns packet provenance and lifetime. SQLite retains decisions only. The [UI whitespace discrepancy](#separate-ui-follow-up) remains separate. No hosted CI, Linux run, installation, new quality study, model use, F1-S access or work on E.

### Batch preparation and export verification

**M2.3E · 2026-12-27 · done.** The owner accepted D and authorized E only. Started on clean local `main` at `360b919`, one commit ahead of local `origin/main` at `9573d59`. All 40 focused and 185 offline tests passed before extraction, as did Ruff 0.17.0. Captured a synthetic packet, register and partial and final results using an isolated copy of that commit.

**Implementation.** [csv_input.py](../../catalogmatch/csv_input.py) validates each original byte sequence and returns the ordered records and its SHA-256 digest. Rejecting predecoded text prevents callers from accidentally supplying normalized input. [batch.py](../../catalogmatch/batch.py) uses the two digests in role order and shares the full catalog and alias map across cases. It projects validated decisions in offer order and selected IDs in catalog order. The result types describe existing v1 dictionaries.

- [workflow.prepare_batch](../../catalogmatch/workflow.py) accepts the two CSV byte sequences. After a restart, reconstruct the packet from the exact same bytes. `read_decisions` can return an empty mapping. `build_results` revalidates the stored rows and requires at least one decision before producing an export snapshot. The database path is still required.
- [monitor_batch.py](../../monitor_batch.py) retains path handling, `PRODUCT_FIELDS`, `_read_table`, `build_packet`, the `build_results` import and exclusive output creation. Both paths call the same parser and assembler. The file adapter validates offers before opening the catalog, preserving error priority if the first input is invalid and the second is missing.
- [test_batch.py](../../tests/test_batch.py) covers input types, BOM and line endings on either side, quoted multiline and hostile cells, text IDs, shared objects, suggestions and context, logical record errors, import dependencies, comparison, restart and ordered partial and final results. The [README example](../../README.md#process-a-batch-from-bytes) reproduced D's exact export bytes and read its register.

**Verification on Windows.** CPython 3.12.4, SQLite 3.45.3, Node 24.19.0, Playwright 1.62.1 and Chromium 153.0.8010.12. Repeated the pilot, Display, Transport and direct restart checks after adjusting imports.

| Check | Result |
| --- | --- |
| Core and Example | All 47 focused and 192 offline tests passed. Ruff 0.17.0 passed with `check --no-cache .`. Matched D's demo and sample forms. Checked the synthetic simulator, R1/R1/empty suggestions, unresolved 0002, retry, conflict, partial and repeated final exports, restart, exclusive creation, invalid and hostile input. Variant passed. |
| Pilot | Both generations reproduced the same 4 input, 7 evidence and 5 run files. Verified the external freeze digest, 100 offers, 200 references, 20,000 pairs, 60/20/20 key, [packet, evaluator and four hashes](../m21-synthetic-pilot.md#reproduction-and-integrity). The direct packet matched D's full serialized packet. Rebuilding the ordered lists from aliases reproduced the pre-join seal. Still 22/60 hits, 38 empty misses and 72 empty / 28 singleton lists. |
| Display | Before each rehearsal, the [form and observations](../m22-form-verification.md#reproduction-and-limits) matched their published hashes. Verified 100 explanations (12/18/8/34/28), 200 aliases per case, 136 overflow rows, six refresh conflicts and no unrequested selections. |
| Transport | Both runs reached `complete 100`. All six probes, retry, conflict, restart at 50 and changed-input rejection passed. Checked canonical payloads, citations, scripted references and 72 empty drafts. The 30/20/50 partial and both identical 60/40/0 final exports matched the [published hashes](../m21-synthetic-pilot.md#rehearsal-artifacts). |
| Direct restart | Sent the original CSV bytes and downloads in rehearsal order to two fresh Python processes, 50 decisions each. Each source copy contained only the package and three shared inference modules. Rebuilt the packet after restart, checked pending IDs, comparisons, retry and conflict. The register rows and export bytes at 50 and 100 matched Transport without CLI modules, HTML or CSV files in either worker. |

**Importer cost and correction.** The first extraction loaded CSV and inference modules for every file import. In 20 alternating pairs against D (every fifth download starting with the first), E took longer in 19 pairs. Median paired overhead was 18.46 ms for imports and 18.32 ms for startup with only the importer loaded. The workflow now imports batch operations inside the two functions that need them. A fresh-interpreter regression test checks the dependency boundary. The first 20-pair repeat was slower in 9 pairs and the next in 11.

The two Transport runs took 28.43 and 43.58 s for imports. Local timings varied substantially even for unchanged D. To compare under the same conditions, repeated the earlier timing procedure with D from `360b919` and final E, alternating which CLI ran first for each of the 100 downloads. Used independent registers and verified exact rows, probe outcomes and export bytes at both checkpoints before comparison. The direct copy used `prepare_batch` and omitted CLI and rendering modules. Packet preparation includes reading both CSVs once.

| Path | Preparation ms | 100 first writes s | p50 ms | p95 ms | Retry ms | Conflict ms | Batch s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D CLI | 457.17 | 42.427 | 424.73 | 460.60 | 429.03 | 432.88 | 42.884 |
| E CLI | 487.27 | 42.263 | 422.41 | 467.75 | 444.83 | 429.12 | 42.750 |
| E direct | 172.50 | 0.454 | 4.26 | 6.36 | 1.09 | 1.18 | 0.627 |

CLI preparation includes HTML generation. Direct writes start with decision bytes in memory. Including their file reads gave 0.479 s for writes and 0.652 s for the batch. E CLI was slower in 49 of 100 pairs, with a higher p95. Six extra alternating preparations per CLI gave medians of 287.71 ms for D and 293.07 ms for E. There is no consistent CLI speedup or latency guarantee.

**Assessment.** E met the local acceptance criteria. The owner accepted the implementation at `b68117d`. AI-assisted review covered the diff, new files, README example, STATE, Markdown and local links. Keep the original inputs under caller control. SQLite still stores decisions only and the offline importer still requires a trusted form. No changes to matching, browser code, historical sources, schemas, configuration or dependencies. No Linux or hosted CI run, new quality study, model use, F1-S access or work on F.

### Browser setup verification

**M2.3F · 2026-12-27 · done.** Started at `b68117d` on local `main`, two commits ahead of the local tracking ref. Preserved the existing E acceptance edits in this plan and [STATE](../STATE.md). The owner authorized the npm configuration, browser launcher and local development tool installation and accepted the result.

The private [manifest](../../package.json) pins Playwright 1.62.1 as the sole direct development dependency. Node 24.4.0 supplies the temporary directory API used by the fixture. The upper bound records the tested major and [npm treats engines as advisory by default](https://docs.npmjs.com/cli/v12/configuring-npm/package-json/#engines). Generated the [lock](../../package-lock.json) with npm 12.1.0 using `npm install --package-lock-only --ignore-scripts`. Verified public npm registry URLs and SHA-512 entries for Playwright, playwright-core 1.62.1 and optional macOS-only fsevents 2.3.2. The install audit reported zero known vulnerabilities. Only root `node_modules/` was added to [.gitignore](../../.gitignore).

**Checks on Windows 11.** CPython 3.12.4, SQLite 3.45.3, Node 24.19.0 and npm 12.1.0. Used separate copies of the tracked files plus the two npm files, with spaces in the paths. The working checkout also passed Variant with the default browser cache.

| Check | Result |
| --- | --- |
| Install | Before setup, Playwright resolution failed as expected. With `NODE_PATH` unset, `npm ci` preserved the lock. All three scripts resolved local Playwright 1.62.1. Its [matching browser](https://playwright.dev/docs/browsers#install-browsers) is Chromium 151.0.7922.34 (revision 1234). The earlier 153 run used an override. A separate empty cache reproduced the missing-browser diagnostic. |
| Variant | [The fixture](../../tests/operator-variants.cjs) passed with the default Windows launcher and with `CATALOGMATCH_PYTHON` pointing to a virtual environment with spaces while `py` was absent from PATH. A missing executable and the string `py -3.12` both failed with `ENOENT`. In a second copy without local modules, confirmed resolution failed before setting `NODE_PATH`. The external package and `CHROMIUM_EXECUTABLE` override passed with Chrome 159.0.8154.113 before and after the launcher change. |
| Core and Example | With Node and npm absent from PATH, 24 focused tests, all 192 offline tests and Ruff 0.17.0 passed. Checked the simulator and real demo and sample downloads, R1/R1/empty suggestions, retry, conflict, partial and final results, resume, exclusive creation and invalid inputs. |
| Pilot and Display | Reproduced the 4 inputs, 7 evidence and 5 run files. Verified the freeze, [packet, four run hashes](../m21-synthetic-pilot.md#reproduction-and-integrity), suggestion seal, 60/20/20 key, 20,000 pairs, 22/60 hits, 38 empty misses and 72 empty / 28 singleton lists. The [HTML and observation hashes](../m22-form-verification.md#reproduction-and-limits) matched. All 100 explanations passed (12/18/8/34/28), with 200 aliases per case, 136 overflow rows, six refresh conflicts and no unexpected selections. |
| Transport | Ran the second pilot driver as an extra check of local module resolution and the new browser build. Reached `complete 100` with six probes, retry, conflict, restart at 50 and changed-input rejection. Verified SQLite integrity, downloads, references and [export hashes](../m21-synthetic-pilot.md#rehearsal-artifacts) for the 30/20/50 checkpoint and both 60/40/0 final exports. |

**Review correction.** In another clean copy with `NODE_ENV=production`, plain `npm ci` succeeded but omitted Playwright. The [README setup](../../README.md#optional-browser-checks) explicitly includes development dependencies. With [`npm ci --include=dev`](https://docs.npmjs.com/cli/v12/commands/npm-ci/#include) and the cached packages, the same environment resolved local Playwright 1.62.1 and passed Variant.

**Limits.** AI-assisted review found no remaining blocker on Windows. The fixture passes the override as one executable to `execFileSync`, preserving spaces and the default platform commands. No changes to the pilot drivers, browser workers, product, Python dependencies or CI. WSL was not installed and Docker was unavailable. No Linux or hosted CI run. Repeat Install and Variant on Linux with spaces and an explicit interpreter before claiming cross-platform support.

### Package verification

**M2.3G · 2026-12-27 · done.** Started on local `main` at `b68117d` with the accepted F changes still in the working tree. The owner approved G, including the build backend, tooling, resource move and CI, and accepted the result. Before the move, 43 focused and all 192 source tests passed. Saved fresh demo and sample forms for comparison.

**Implementation.** [form.py](../../catalogmatch/form.py) reads the [single template](../../catalogmatch/templates/operator-review.template.html) through [importlib.resources](https://docs.python.org/3.12/library/importlib.resources.html#importlib.resources.files) only when rendering. [operator_review.py](../../operator_review.py) retains its exports. [The file importer](../../operator_decision_import.py) extracts the JSON text, reads the decision and then strictly decodes the packet, preserving error order. A [regression test](../../tests/test_operator_contracts.py) checks multiline packets and rejects duplicate keys before SQLite creation. Updated the ten template links, with link-only edits to the historical documents. The [manifest](../../pyproject.toml) and [ignore rules](../../.gitignore) separate shipped files from local build products.

**Windows 11 verification.** CPython 3.12.4, SQLite 3.45.3, pip 26.3.1 for builds, isolated setuptools 84.2.1 and Ruff 0.17.0. Used cached wheels from PyPI, fresh environments and paths with spaces. The first editable build failed because setuptools interpreted braces in the sandbox temporary path as variable names. Repeated with a process-local temporary directory without braces. No machine setting or build isolation change.

| Check | Result |
| --- | --- |
| Core and Example | 44 focused and 193 offline tests passed after the move. Repeated discovery in the editable environment. Ruff passed. Verified demo, simulator, CSV walkthrough, R1/R1/empty suggestions, unresolved 0002, actual downloads, retry, conflict, partial and final export, restart, non-overwrite and invalid input. The original template bytes and both rendered forms were unchanged. |
| Install | Tested editable, regular source and wheel installs separately. Verified actual import paths, absent research modules, identical demo and batch HTML and `pip check`. The [installed checks](../../tests/check_wheel.py) passed from outside the checkout for both regular installs. They rejected the editable package as a wheel. Also ran the [PowerShell walkthrough](../../README.md#optional-python-installation) on a fresh copy. The wheel environment contained only pip and CatalogMatch. |
| Archive | Compared the working tree build against a separate source build. The ZIP hashes differed, but all 20 extracted entries matched byte for byte. Verified 15 Python files, the template and four metadata files, the Python range, private classifier and no runtime requirements. No tests, data, Node, research tools or dev group in the wheel. |
| Variant, Pilot and Display | Node 24.19.0, npm 12.1.0, Playwright 1.62.1 and Chromium 151.0.7922.34. Variant passed with both editable and wheel interpreters, the latter away from the checkout. Verified 4/7/5 files, the freeze, [packet and run hashes](../m21-synthetic-pilot.md#reproduction-and-integrity), 20,000 pairs, 60/20/20 key, 22/60 hits, 38 empty misses and 72 empty / 28 singleton lists. The [HTML and observation hashes](../m22-form-verification.md#reproduction-and-limits) matched, with 100 explanations (12/18/8/34/28), 200 aliases per offer, 136 overflow rows, six refresh conflicts and no unexpected selections. |
| Transport | Reached `complete 100`. Verified six probes, retry, conflict, restart at 50, SQLite integrity, downloads and references, changed-input rejection and [published export hashes](../m21-synthetic-pilot.md#rehearsal-artifacts) at 30/20/50 and twice at 60/40/0. Two fresh processes using the installed wheel replayed the same downloads directly from the CSVs and reproduced partial and final bytes without importing the form or CLI. |

**CI and review.** The [workflow](../../.github/workflows/ci.yml) tests the source before setup, lints with the dev group and checks the wheel in a fresh environment outside the checkout. A separate manual Linux job covers both interpreter paths with spaces. Reviewed the [setup-node release](https://github.com/actions/setup-node/releases/tag/v7.2.0) and [pinned action inputs](https://github.com/actions/setup-node/blob/8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce/action.yml). The job requests npm 12.1.0 explicitly for installation because [Node 24.19.0 bundles npm 11.17.0](https://github.com/nodejs/node/blob/v24.19.0/deps/npm/package.json). The pinned npm install command, actionlint 1.7.12 and Bash syntax checks passed locally. No Linux or hosted Actions run. AI-assisted review found no blocking issue locally. The offline importer still requires trusted forms. Matching, protected inputs and the UI are unchanged.

### Handoff verification

**M2.3H · verified 2026-12-27 · accepted 2026-12-28 · done.** The owner accepted the handoff with Linux and hosted CI still unverified for this candidate. Independently reviewed the implementation, tests, installation instructions and workflow against the [matrix](#validation-matrix). This was AI-assisted software verification on synthetic inputs. No new quality evaluation, model execution or F1-S access.

**Candidate.** Local `main` at `b68117d5a9876448d6d673098002e40c010db952` plus the working changes. H added [MANIFEST.in](../../MANIFEST.in) and updated the [README](../../README.md#optional-python-installation), this plan and [STATE](../STATE.md). Tested copies of the 116 public files, including untracked files and excluding deleted paths, Git metadata, existing builds, environments and private directories. For comparison across checkouts, SHA-256 of the 82 code and configuration files was `943c3f11b5904b1fd64ac6bc76742a9d6ba8e1c1bfb4d273274a6d57c8e16e43`. Sort the public paths ending in `.py`, `.cjs`, `.html`, `.toml` or `.yml` plus `MANIFEST.in`, `package.json` and `package-lock.json`. For each, hash its UTF-8 path with forward slashes, NUL, file bytes with CRLF replaced by LF, then NUL, in a single stream. The pilot has separate raw input seals.

#### Review findings

- **Transfer verified.** Before publication, copying only tracked working paths omitted seven files and broke `import catalogmatch.form`. Commit `a38cdae` includes the form module, moved template, Python and npm manifests, npm lock, source archive rule and wheel check. Its 116 tracked files include all 82 code and configuration files with the same combined digest as the reviewed candidate.
- **Packaging defect fixed.** The original wheel was complete. The [setuptools default file selection](https://setuptools.pypa.io/en/latest/userguide/miscellaneous.html) also put 30 test modules into the source archive without their research modules or examples. Discovery there produced 39 errors and two failures. `prune tests` keeps those tests in the checkout. Built the source archive with `setuptools.build_meta.build_sdist` in a separate environment and rebuilt a wheel from it with isolated `pip wheel --no-deps`. The final archive contained exactly 25 files, including the 16 product files. All 20 wheel entries were byte-identical across the original build, corrected build and rebuild from source archive. ZIP hashes varied. Repeated installation, discovery and lint after the fix. All product and replay inputs were unchanged.
- **Trust boundary confirmed.** A synthetic form with an invented part number and unchanged version admitted an invalid citation in file mode. Export using the originals rejected the stored row. Direct submission against the original packet rejected the citation before SQLite access, even with the invented offer in the payload. Keep file mode restricted to trusted local forms. The [UI whitespace issue](#separate-ui-follow-up) remains separate.

#### Windows results

Windows 11, CPython 3.12.4, SQLite 3.45.3, pip 26.3.1 for builds, setuptools 84.2.1, Ruff 0.17.0, Node 24.19.0, npm 12.1.0, Playwright 1.62.1. Used fresh environments with spaces in their paths, no Python path injection and no Node in the Python checks. Verified cached Python wheels against PyPI digests and npm packages against the lock. A shared Playwright cache install and a pip rebuild using the sandbox cache stalled and were stopped. Separate writable caches worked, including a fresh Chromium download with network access. The PowerShell doubles and Git Bash syntax checks required execution outside the sandbox.

| Check | Observations |
| --- | --- |
| Core | 50 focused cases passed. All 193 passed from source without installed packages, with editable installation and in a separate LF copy on Windows. Ruff and all four PowerShell doubles passed. Reviewed the diff and untracked files, checked relative links and scanned changed files for credentials and machine paths. The moved template matches the original with LF normalization. Historical document changes were link-only. |
| Install | Editable, regular, wheel and rebuilt wheel passed `pip check`. Checked all 15 module origins and the HTML resource from outside the checkout with `-I`. The [installed checks](../../tests/check_wheel.py) passed for regular installs. Wheel RECORD hashes, sizes, metadata, Python range, file list and dependency graph checked. Only pip and CatalogMatch in the runtime environments. No third-party runtime imports, cycles, research modules, tests or Node files in the wheel. |
| Example and Variant | Simulator reproduced one error in two acceptances. Real demo and sample downloads, R1/R1/empty suggestions, unresolved 0002, retry, conflict, partial and final results, resume, exclusive creation and invalid-input rejection passed. `npm ci --include=dev` preserved the lock under `NODE_ENV=production`. Confirmed local resolution for all three scripts. Variant passed with the default and explicit interpreter, Chromium 151.0.7922.34 and Chrome 159.0.8154.113, including the external tools fallback and installed Python outside the checkout. |
| Pilot and Display | Reproduced 4 inputs, 7 evidence files, 5 run files, the freeze, [packet and four JSON digests](../m21-synthetic-pilot.md#reproduction-and-integrity), pre-join seal and five LF verifier/driver digests. Checked 20,000 distinct pairs and the 60/20/20 key. Hits 22/60, 38 empty misses, 72 empty and 28 singleton lists. [Form and observation digests](../m22-form-verification.md#reproduction-and-limits) matched before rehearsal. Zero failures across 100 explanations (12/18/8/34/28), 200 aliases per case, 136 overflow rows, six refresh conflicts, no unexpected selections and identical suggestions. |
| Transport | One full Chromium rehearsal reached `complete 100`. Six probes, identical retry, rejected replacement, restart at 50 and changed-input rejection passed. Verified SQLite integrity, canonical payloads, original IDs and references against downloads and the frozen key. [Published export digests](../m21-synthetic-pilot.md#rehearsal-artifacts) matched at 30/20/50 and twice at 60/40/0. Two fresh installed Python processes rebuilt the packet, compared the inspected pairs, resumed at 50 and reproduced the rows and export bytes with HTML access and subprocess creation blocked. |

#### Final decision timings

Repeated the [paired procedure](#decision-timings) using the C sources from `9573d59`, candidate CLI sources and the installed workflow. Rotated first writer per offer and reversed CLI order for the second series. Direct preparation used bytes in memory after one warm-up. CLI preparation includes process start and writing the form. Separate registers, same 100 downloads per series, matching rows after probes and at 50 and 100, matching partial and both final exports. First-write totals exclude preparation, probes and audits.

| Series and path | Preparation ms | 100 first writes s | p50 ms | p95 ms | Retry ms | Conflict ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · C CLI | 292.48 | 27.090 | 269.32 | 282.91 | 264.46 | 267.58 |
| 1 · H CLI | 327.27 | 27.207 | 271.07 | 282.73 | 268.27 | 267.78 |
| 1 · H direct | 88.93 | 0.404 | 3.96 | 4.51 | 1.54 | 0.99 |
| 2 · C CLI | 290.80 | 26.774 | 267.21 | 274.53 | 257.85 | 263.40 |
| 2 · H CLI | 328.18 | 27.000 | 268.94 | 278.00 | 268.81 | 264.97 |
| 2 · H direct | 87.06 | 0.396 | 3.94 | 4.49 | 1.51 | 0.90 |

**Cost of packaging.** Nine further rotating trials per path confirmed a one-time increase in median CLI preparation from 290.53 ms to 324.44 ms (installed 325.24 ms). Nine fresh processes measured medians of 27.48 ms for the first `importlib.resources` import and 9.21 ms for resource lookup and reading. This is consistent with the increase. Retain the packaged lookup. It runs only when rendering. CLI first-write totals rose by under 1% in both series. These local sequential timings do not predict HTTP latency, throughput or human review time.

#### Linux and GitHub Actions

**At acceptance.** The [previous Linux run](https://github.com/Szczepixz/catalogmatch/actions/runs/52117415915) covered only source tests and lint at `9573d59`. Local checks covered the three action SHAs, actionlint 1.7.12 and Git Bash syntax. The candidate had no hosted result yet.

**After publication · 2026-12-28.** Local HEAD, remote `main` and both [CI](../../.github/workflows/ci.yml) runs matched [`a38cdaea672fa0c22d41b82dfb9061bfc96fad99`](https://github.com/Szczepixz/catalogmatch/commit/a38cdaea672fa0c22d41b82dfb9061bfc96fad99). Checked the job conclusions, steps and logs.

| Trigger | Python 3.12.16 on Ubuntu 26.04 | Chromium |
| --- | --- | --- |
| [Push](https://github.com/Szczepixz/catalogmatch/actions/runs/52190736260) | 193 source tests, Ruff, isolated wheel build, `pip check` and two installed tests passed | Skipped by the event condition |
| [Manual dispatch](https://github.com/Szczepixz/catalogmatch/actions/runs/52190884968) | All the same checks passed again | [Both Variant runs passed](https://github.com/Szczepixz/catalogmatch/actions/runs/52190884968/job/161390093047) |

The browser job used Ubuntu 26.04, CPython 3.12.16 and Node 24.19.0. It installed the locked dependencies with npm 12.1.0 and `NODE_PATH` unset. The log confirmed two passes on Chromium 151.0.7922.34 from a checkout path containing a space. The first used the default `python3.12` and the second used `CATALOGMATCH_PYTHON` pointing to a virtual environment under `fixture python`.

**Coverage limits.** The Linux jobs cover source execution, a regular wheel install and the [Variant fixture](../../tests/operator-variants.cjs). Linux editable installation and the full frozen Display and Transport replay remain unverified. The Windows replay used CPython 3.12.4 for exact reproduction.

## Handoff

The main risk is treating the rendered packet as authoritative across a new trust boundary. Performance work must preserve strict validation. The second risk is breaking an earlier freeze while adjusting imports or checkout paths. The selected migration keeps historical code in place and verifies behavior separately from source provenance.

**Approval points.** The architecture direction, F setup and G packaging and CI changes are approved. Changes to v1 contracts, existing data, replacement rules, matching policy, identity, evaluation, deployment or significant production dependencies require separate scope. No such change is proposed for B–H.

**GO for API design only.** The [readiness checks](#readiness-for-fastapi) establish a reusable trusted-input workflow. The installed wheel and browser fixture passed on Windows and [Linux](#linux-and-github-actions). Stage 002 is complete. Await separate owner approval before starting API design. D11 remains provisional and the broader O03 decision remains open. Future design must address input ownership, durability across restarts, concurrency, error mapping and dependency locking.

**Revision 1.** Separated the completed monitor workflow from preparation for the first reusable application package.

**Revision 2.** Recorded approval of the direction, the test-only baseline and the Unicode rejection issue.

**Revision 3.** Recorded B acceptance, the review and JSON extraction, Unicode correction and replay results.

**Revision 4.** Recorded C acceptance, the shared decision workflow, register compatibility, export diagnostic fixes and paired timing runs.

**Revision 5.** Recorded D acceptance, byte-based preparation, shared projection and restart verification in separate Python processes.

**Revision 6.** Recorded owner acceptance of E. F through H remain drafts.

**Revision 7.** Recorded F authorization, browser setup, Windows verification and the outstanding Linux check.

**Revision 8.** Recorded F acceptance, the private wheel, installed checks and CI configuration. Hosted verification remains open.

**Revision 9.** Recorded G acceptance, H verification, the source archive correction, measured costs and the design decision.

**Revision 10.** Recorded owner acceptance of H and completion of Stage 002. Linux and hosted verification remain open.

**Revision 11.** Verified the published candidate and recorded both hosted Linux runs, including the manual Chromium results and coverage limits.
