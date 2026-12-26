# CatalogMatch

CatalogMatch helps a catalog operator decide whether a supplier is offering the exact monitor variant in the catalog. A model code can retrieve a promising candidate even when its condition differs. The operator can inspect the original fields, record decisions in SQLite and export the entire batch as JSON.

## Try the offline demo

From the repository root, run these commands in PowerShell with Python 3.12. The first builds a self-contained HTML file using the Python standard library. The demo uses three fictional offers, the project's deterministic shortlist and the same review form used in development. It runs without a model download, API key or supplier data.

```powershell
py -3.12 -m operator_demo review.html
Start-Process ./review.html
```

Start with **open-box**. The rule suggests reference A because both titles name the LX24. The supplier describes an open-box monitor and the catalog lists a new one. Select the condition field on both sides, choose **Nierozstrzygnięte** (unresolved), enter a reason and click **Zapisz decyzję** (save). The other two offers demonstrate a supported match and a missing model code.

![The review form compares the open-box offer with a new catalog monitor. Both condition fields support the operator's unresolved decision.](docs/operator-review.png)

Use **Pobierz zapisaną decyzję (JSON)** to download the saved decision. With the JSON in the repository root, run the command below. Substitute the download path if you saved it elsewhere. The first import prints `Imported`. Repeating it prints `Already imported` and leaves one row in the register.

```powershell
py -3.12 -m operator_decision_import catalogmatch-open-box-decision.json review.html decisions.sqlite
```

## Review a CSV batch offline

From the repository root, use Python 3.12 and the [synthetic offers](examples/synthetic-monitors/offers.csv) and [catalog](examples/synthetic-monitors/catalog.csv). Use a new HTML path throughout if the demo already created `review.html`.

```powershell
py -3.12 -m monitor_batch prepare examples/synthetic-monitors/offers.csv examples/synthetic-monitors/catalog.csv review.html
Start-Process ./review.html
```

Choose offer **0002**. The form shows one suggestion, **R1 · screen-21**, and reminds you to check the specifications, condition and contents. Compare the condition fields, select both, choose **Nierozstrzygnięte** and save a reason. Download the saved JSON. For **0001**, inspect the same reference, select the matching model and condition fields on both sides, choose **Ta referencja pasuje**, enter a reason, save and download. The filename uses the offer's position in the file. The decision retains the original ID. Import each file with the matching HTML, substituting the actual download paths.

```powershell
py -3.12 -m operator_decision_import catalogmatch-offer-2-decision.json review.html decisions.sqlite
py -3.12 -m operator_decision_import catalogmatch-offer-1-decision.json review.html decisions.sqlite
```

Browser saves are drafts until imported. Check each selection before importing because the register rejects replacements. For a match you can select several references and cite fields on both sides for each.

### Understand an empty shortlist

The batch form explains the result below the selectors. An empty list leaves the full catalog available and cannot establish that the product is absent.

| What the form reports | What to check |
| --- | --- |
| No usable code in the offer title | Inspect the model, part number and description, then browse the catalog. |
| No catalog title has the same code set | Check the complete code and regional suffix. Offer **0003** illustrates this case. |
| Identifier differences excluded every title match | The message gives the number of excluded rows and names the conflicting fields. Compare the original spellings, spaces and hyphens. |
| More than three rows qualified | The message gives the count after identifier checks and the limit. Compare condition, quantity and package contents in the full catalog. |

Regenerate older forms with the same input bytes and a new HTML path to see the [explanations](docs/plans/001-monitor-workflow.md#m22a-explanation-results-revision-21). The batch identity and existing imported decisions remain valid. Browser drafts may stay with the original file. Keep that file until you have reviewed and downloaded any drafts you need.

### Export and resume

After at least one import, export a snapshot using the original CSVs and register. The command opens SQLite read-only and rechecks the decisions against the inputs.

```powershell
py -3.12 -m monitor_batch export examples/synthetic-monitors/offers.csv examples/synthetic-monitors/catalog.csv decisions.sqlite catalogmatch-results-partial.json
```

The UTF-8 JSON contains `format` (`catalogmatch-results-v1`), the batch identifier `packet` and a `results` array. The walkthrough produces these rows in offer order.

| offer_id | status | catalog_ids | reason |
| --- | --- | --- | --- |
| `0001` | `match` | `["screen-21"]` | Saved rationale |
| `0002` | `unresolved` | `[]` | Saved rationale |
| `0003` | `pending` | `[]` | `null` |

To resume, find the `pending` IDs in the snapshot. Reopen the form or regenerate it from unchanged CSVs and select those offers manually. The form cannot read SQLite. Offer **0003** shows the full catalog without suggestions. Inspect the model fields, record an unresolved decision with supporting evidence and download it. An unresolved decision does not establish catalog absence.

```powershell
py -3.12 -m operator_decision_import catalogmatch-offer-3-decision.json review.html decisions.sqlite
py -3.12 -m monitor_batch export examples/synthetic-monitors/offers.csv examples/synthetic-monitors/catalog.csv decisions.sqlite catalogmatch-results.json
```

The final snapshot contains all three offers and no pending rows. Multiple selected IDs follow catalog order. Use a new output path each time. Export fails if the register has no decisions for this batch or a stored decision fails validation.

For your own small batches, follow the [CSV headers and validation rules](docs/plans/001-monitor-workflow.md#m2-batch-contracts-revision-11). Any byte change in either CSV starts a separate batch, including a change in line endings. Keep inputs, forms, decisions, databases and results private. The form embeds the full catalog for every offer.

## What happened when the correct product was missing?

We compared title-based matching with local Qwen3.5-4B and Qwen3.5-27B models on 17 ALASKA Monitor development offers against a catalog of 15 references. Each offer was also evaluated with its target removed, leaving 14 references. An empty list was the correct response in that controlled-absence condition.

| Method | Target ranked first when present | Correct empty list when absent |
| --- | ---: | ---: |
| Title-token similarity (Jaccard) | 9/17 | Ranking only |
| Qwen3.5-4B, original instruction | 17/17 | 3/17 |
| Qwen3.5-27B, original instruction | 17/17 | 16/17 |
| Qwen3.5-4B, strict instruction | 10/17 | 17/17 |
| Qwen3.5-27B, strict instruction | 14/17 | 17/17 |
| Deterministic title-identifier rule | 15/17 | 17/17 |

With the original instruction, 4B suggested a wrong product in **14 of 17** absence cases and 27B in **one**. In the [matched RTX 3090 runs](docs/m11-model-comparison.md), the 27B batch took 3.94 times as long. The strict 4B result changed from 9/17 present hits in the [historical run](docs/m1-decision-simulation.md) to 10/17 in this replay.

The title rule was designed after inspecting these development cases. On a subsequent four-query challenge it missed both confirmed present cases. The development labels include AI-assisted judgments. Automatic acceptance on supplier traffic remains unevaluated. [Ranking diagnostic](docs/plans/000-feasibility.md#f2-d1-development-ranking-results-revision-23-2026-11-18) · [Title rule](docs/plans/000-feasibility.md#deterministic-title-identifier-baseline-revision-53) · [Fresh challenge](docs/plans/000-feasibility.md#fresh-challenge-review-reconciliation-revision-55)

In the separate [synthetic monitor pilot](docs/m21-synthetic-pilot.md), the review shortlist included **22 of 60 supported variants**. All 38 misses had empty lists. Six of 28 suggestions had conflicting refresh rates. The scripted [browser rehearsal](docs/m21-synthetic-pilot.md#operator-rehearsal) preserved all 100 supplied decisions across a restart and two identical exports. This checks data handling. Supplier accuracy and human review effort remain unknown.

## How the prototype works

- **Prepare the data.** The offline ALASKA loader preserves the original fields and flags conflicting source assignments. The annotation ledger records who judged each pair and keeps unresolved cases visible. [Data audit](docs/data-audit.md)
- **Suggest candidates.** The manual shortlist compares complete model-like tokens in titles, preserves suffixes, and rejects conflicting structured identifiers. The operator can inspect the full catalog even when the shortlist is empty. [Shortlist implementation](title_review_shortlist.py)
- **Record the decision.** The form saves selected references, source fields and rationale. The importer validates the export against the original review packet and rejects a conflicting replacement for an existing decision. [Decision importer](operator_decision_import.py)

With the strict instruction, 27B recovered one correct match missed by the rule but lost two of its hits. The [batch workflow](docs/plans/001-monitor-workflow.md#m2--complete-the-local-batch-workflow) keeps the deterministic shortlist and operator approval for every offer. The demo and offline tests require no GPU.

The [Acer audit](docs/plans/000-feasibility.md#acer-part-audit-and-f4-decision-revision-132) supports using manufacturer pages as supplementary evidence. A supplier pilot still needs an offer batch and its corresponding catalog. Final quality validation needs independently reviewed matches, absences and ambiguous cases. An interruption left focused operator time unmeasured. [Current state](docs/STATE.md) · [Evaluation contract](docs/EVALUATION.md)

## Run locally

### Generate the synthetic monitor pilot

From the repository root with Python 3.12, replace the example output path with a **new directory under an existing private folder**. The [generator](monitor_pilot.py) uses the standard library and refuses to reuse a directory.

```powershell
py -3.12 -m monitor_pilot "path/to/new-pilot"
py -3.12 -m unittest discover -s tests -p test_monitor_pilot.py -v
```

The [pilot recipe](docs/plans/001-monitor-workflow.md#m21a-generation-results-revision-16) produces `catalog.csv` (200 variants) and `offers.csv` (100 offers from three fictional suppliers). Keep the original bytes and text IDs, including leading zeros. The separate `construction.json` records sources and transformations. Keep it out of evidence review and matching. It contains no verified answers.

The generator writes `manifest.json` last with the recipe, seed, Python version, counts and SHA-256 digests of the other files. Discard incomplete runs from consideration. For a byte comparison, use the same Python patch version and another new directory. The focused tests repeat generation in temporary directories. This step produces no suggestions or decisions.

### Verify the synthetic pilot key

Use **CPython 3.12.4** for the generation step above to reproduce the pinned input manifest. Use its directory as the first path and a separate new private directory as the second. Run `freeze` once. Run `verify` before each subsequent use with the published digest below. Stop on any failure.

```powershell
py -3.12 -m monitor_pilot_freeze freeze "path/to/new-pilot" "path/to/new-evidence"
py -3.12 -m monitor_pilot_freeze verify "path/to/new-pilot" "path/to/new-evidence" 3f1b6a10fedae4b004d2d677c52ace705606d22dc96caab214e8b3db909f4ebc
py -3.12 -m unittest discover -s tests -p test_monitor_pilot_freeze.py -v
```

The [replay](monitor_pilot_freeze.py) reproduces the [visible review](docs/data/monitor-pilot-review-v1.txt) for these exact inputs, checks its original digests and then reconciles source membership. The [frozen key](docs/plans/001-monitor-workflow.md#m21b-evidence-freeze-revision-17) contains 60 supported variants, 20 controlled absences and 20 unresolved evidence cases. Only the supported group has a scripted match. Keep all evidence, keys and ledger data private and out of inference. These are AI-assisted development judgments.

### Measure the synthetic shortlist

Use the two directories above and a new private run directory. The [evaluator](monitor_pilot_shortlist.py) verifies the freeze, captures suggestions from the two CSVs and seals them before scoring. It creates no review form or operator decisions.

```powershell
py -3.12 -m monitor_pilot_shortlist "path/to/new-pilot" "path/to/new-evidence" "path/to/new-run"
py -3.12 -m unittest discover -s tests -p test_monitor_pilot_shortlist.py -v
```

Compare both printed SHA-256 digests with the [published run](docs/m21-synthetic-pilot.md#reproduction-and-integrity). For a repeat, use a different output directory. Stop on failure or drift and preserve the files. Inspect `metrics.json` for counts and rates by supplier and scenario, and `audit.json` for individual cases. A null rate indicates a zero denominator.

### Rehearse the synthetic batch in Chromium

This optional [rehearsal](monitor_pilot_rehearsal.py) uses the three private directories above, in order, and a fourth **new** directory. It only accepts the frozen synthetic pilot. The [browser driver](monitor-pilot-browser.cjs) requires Node.js and the `playwright` package with Chromium available locally. The recorded run used Node.js 24.19.0 and Playwright 1.62.1. For a separate tools installation, point `NODE_PATH` at its `node_modules` directory. Set `CHROMIUM_EXECUTABLE` to an existing Chromium executable to override Playwright's default browser.

```powershell
py -3.12 -m monitor_pilot_rehearsal "path/to/new-pilot" "path/to/new-evidence" "path/to/new-run" "path/to/new-rehearsal"
py -3.12 -m unittest discover -s tests -p test_monitor_pilot_rehearsal.py -v
```

The command rechecks the shortlist, prepares the full HTML, saves and downloads decisions through Chromium, and calls the normal importer. It starts another browser after the 50th import and resumes from `partial.json`. Check for `complete 100` and compare the two final JSON files with the [recorded outputs](docs/m21-synthetic-pilot.md#rehearsal-artifacts). Keep the entire directory private. On failure retain the error, `events.jsonl` if present and any partial files. Use a fresh path for a new attempt. The focused tests use only Python.

### Try the decision simulator

To try the decision simulator, run the synthetic example with Python 3.12 from the repository root.

```powershell
py -3.12 -m decision_simulation --synthetic
```

The [simulator](decision_simulation.py) prints JSON for three fictional offers, each with its target present and removed. All suggestions are invented. The command runs no model and saves no decisions. It simulates accepting the first choice of a valid list. Empty lists, invalid outputs and failed attempts go to review. The `review_all` control sends every offer to review.

For example, the synthetic `present.original` results include two acceptances and one review. One acceptance is wrong even though the correct product appears second. Coverage is 2/3 and error among accepted is 1/2. For absent products, the false acceptance rate uses all absence cases. A JSON `null` marks an undefined or inapplicable metric, including error when nothing was accepted.

Run the offline software tests from the repository root with Python 3.12. They use synthetic inputs. The research replay commands below require separate data files.

```powershell
py -3.12 -m unittest discover -s tests -v
```

<details>
<summary>Research replay commands and input requirements</summary>

Supply your archive path using the acquisition recipe and expected SHA-256 in the [data audit](docs/data-audit.md).

```powershell
py -3.12 -m alaska_monitor "path/to/monitor.tar.gz"
```

The CLI writes deterministic JSON to stdout. Exit 0 means structural inspection completed. Inspect the issues and quarantine sections even on success. Duplicate entries give the entity, record locator and total occurrences. Missing references are excluded from candidates. Exit 1 reports an unreadable, malformed or oversized input as a single JSON error. Redirect stdout to a private path to retain the report. The loader reads members in memory under the audit limits and preserves original attributes and ER rows for subsequent local review. Ordinary tests use synthetic archives.

To replay the [F1 diagnostic manifest](docs/data/alaska-monitor-diagnostic.json), run the first command below. For independent review, give the reviewer the second command's worksheet and local access to the referenced archive records. Keep the manifest, ER assignments and pilot judgments separate until judgments are recorded.

```powershell
py -3.12 -m diagnostic_pairs "path/to/monitor.tar.gz"
py -3.12 -m diagnostic_pairs "path/to/monitor.tar.gz" --worksheet > review.csv
```

For each pair, record each offer's eligibility under D15, then apply monitor identity policy D17 using the raw attributes. Enter `same_variant`, `different_variant` or `insufficient_evidence`, a short evidence-based rationale and reviewer origin. Preserve uncertain cases and join completed reviews by ID. See the [evaluation contract](docs/EVALUATION.md).

### Replay the F1 annotation ledger

The ledger verifies the archive, replays diagnostic selection and the masked-review ID mapping, preserves observations, and applies the [versioned adjudications](docs/data/alaska-monitor-adjudications.json). Supply the two preserved private review CSVs and mapping explicitly:

```powershell
py -3.12 -m annotation_ledger "path/to/monitor.tar.gz" "path/to/first-review.csv" "path/to/second-review.csv" "path/to/private-key.csv" > "path/to/ledger.json"
```

Use an existing output directory and a new output path, never an input CSV. Exit 0 emits one complete deterministic JSON ledger; exit 1 emits one JSON error without a partial ledger. Inspect exit status before consuming a redirected file. All processing is offline; nothing is uploaded. No personal notes or private default paths are loaded.

Both review CSVs have the exact header `id,eligibility_left,eligibility_right,judgment,rationale,reviewer_origin`; the key has `id,original_id,first_judgment`. This release imports the preserved AI reviews only: origin `AI`, eligibility `eligible`, and the three D17 judgment values. It is not a general annotation importer. The configuration pins the archive and private CSV hashes to exact bytes. Public JSON hashes normalize CRLF to LF so Git checkout line endings do not change provenance; substantive changes still fail verification. A fresh clone can run synthetic tests but needs the original private CSVs to reproduce these annotations.

The ledger retains 120 oriented pairs, 149 observation events and 15 adjudication events; effective counts are **18 same / 45 different / 57 insufficient**. Original rationale text stays in the input CSVs and is referenced by SHA-256 of its decoded UTF-8 text. Output includes categorical observations, sanitized adjudication reasons, evidence field names, provenance hashes, source structure, exposure/hold blocks and identity warnings, but no raw offer attributes or reviewer prose. An unknown historical event date is `null`; plan revision order determines supersession. The pinned ID mapping binds assessments to the original side orientation; it cannot independently establish how reviewers interpreted their inputs or their isolation.

All 11 held groups remain separate from pair judgments. D013 is still a positive pair in held group 075, and D066/D068 are disconnected positive pairs in group 122. Conservative blocks join shared memberships and exact duplicate JSON objects among assigned records; they do not establish semantic aliases or validated identities. The output is a provisional AI-assisted diagnostic artifact, not a catalog, final split or gold set. Treat its locators and annotations according to the [publication policy](docs/DOCUMENTATION.md) before sharing.

### Validate the bounded F1-I development proposal

The [development manifest](docs/data/alaska-monitor-development.json) records an explicit AI-assisted membership review of the 34 endpoints of 17 non-held positive pairs. It proposes **15 identities, 15 original-record references and 17 cross-source queries**. D066/D068 share a reviewed identity based on record evidence, separately from their leakage block. D013 remains held; D019 is deferred because an offer contains unexplained FH/FWH identifier disagreement. Original pair labels remain unchanged. This is development material, not human gold, a final split or archive-wide alias certification.

```powershell
py -3.12 -m development_identities "path/to/monitor.tar.gz" "path/to/first-review.csv" "path/to/second-review.csv" "path/to/private-key.csv"
py -3.12 -m unittest discover -s tests -v
```

The CLI rebuilds F1-L from the original hash-pinned inputs on every run; it never trusts a saved ledger. It checks the manifest's provenance, explicit endpoints/source memberships, evidence fields and canonical object hashes, holds, internal nonpositive edges, scoped alias-review coverage, duplicates, and reference/query selection. `--manifest "path/to/proposal.json"` selects an explicit alternative. Exit 0 emits a compact validation report and normalized manifest SHA-256; exit 1 emits a single error without a partial report or raw records. Semantic findings are preserved annotations, not generated or proved by this validator. A fresh clone can run synthetic checks but requires the original private inputs to reproduce the real-data validation.

Reference selection uses the owner-approved `capacity-information-hash-v2` rule: maximize nonduplicate cross-host query capacity, then maximize the number of reviewed information categories, then choose the lowest SHA-256 of UTF-8 `f1-catalog-v1|reference|locator`, then locator. Exact duplicates use canonical JSON objects (sorted keys, compact separators, ASCII escaping, UTF-8); choose the lowest eligible query locator per identical payload and retain every member in the audit. Reference/query entries contain locators, not raw descriptions; load the selected original record locally without merging descriptions. No exact duplicates occur in this bounded pool. A review trigger flags at least three common non-title fields with at least 90% identical values; its five findings are explicitly reviewed, not automatically collapsed. D112 retains one correlated cross-source query with 38 matching specification fields. Four other template-overlap pairs have different model identities. Different hostnames are not proof of independent suppliers.

The owner confirmed membership within the 15 displayed sections and reported no noticed aliases between them. This separate event is bound to the [preserved revision-20 snapshot](docs/data/alaska-monitor-development-v1.json); no per-field rationale or approval of individual references was supplied. The original AI annotations remain intact. `human_verified: false` means full independent verification is not claimed; the scoped human assessment is recorded in `owner_review`. Completeness annotations remain AI-assisted, with one point per explicit usable category and field locators, without rewarding repetition. See the [reference rule](docs/EVALUATION.md#development-reference-selection).

The validator preserves all 11 holds, D099 and other unresolved judgments. Independent test checking, broader alias coverage and protocol agreement remain separate work. See [revision 20](docs/plans/000-feasibility.md#bounded-f1-i-development-identities-revision-20-2026-11-13) for scope and validation evidence.

### Run the F2-D1 development ranking diagnostic

Use the original private archive, review CSVs and mapping from the validator command. The CLI checks the accepted development manifest and the owner-review snapshot against a freshly rebuilt ledger. Supply an existing private output directory and a new report filename.

```powershell
py -3.12 -m development_baseline "path/to/monitor.tar.gz" "path/to/first-review.csv" "path/to/second-review.csv" "path/to/private-key.csv" --manifest "docs/data/alaska-monitor-development.json" --output "path/to/private-report.json"
```

Exit 0 writes a deterministic UTF-8 JSON report with both rankings, target outcomes, aggregates and provenance. The output uses exclusive creation to protect existing files. Exit 1 emits a sanitized JSON error for invalid inputs or a failed write. Treat the report as private because it contains source locators and per-query results. To compare report bytes, rerun with a second new filename and the same inputs, working source files, Git provenance and Python/platform.

</details>

## Project documentation

The [project brief](docs/PROJECT_BRIEF.md) defines the product scope. The [decision register](docs/DECISIONS.md) and [feasibility plan](docs/plans/000-feasibility.md) record the choice of methods, experiments and failures. A separate [TV listing experiment](docs/plans/000-feasibility.md#fresh-trailing-inclusion-listing-comparison-revision-82) shows how a compatibility mention can admit an accessory when searching for a television.

AI assistance contributed to implementation, synthetic tests, documentation and development annotations. The evaluation records distinguish AI judgments, human review and unresolved cases. Research replay requires the original private inputs. The demo and offline software tests can be run from the repository alone.

