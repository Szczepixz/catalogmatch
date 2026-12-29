# CatalogMatch

[![CI](https://github.com/Szczepixz/catalogmatch/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Szczepixz/catalogmatch/actions/workflows/ci.yml)

CatalogMatch helps a catalog operator match supplier offers to exact monitor variants. An **open-box LX24** and a **new LX24** share a model code. The app shows both records side by side so the operator can spot the difference and leave the case unresolved.

- **Offline workflow.** Python 3.12 validates CSVs and suggests candidates. An operator reviews each offer in a self-contained HTML/JavaScript form. SQLite stores decisions so the operator can resume a batch and export the results as JSON.
- **Model evaluation.** A separate [experiment with 136 requests](docs/m11-model-comparison.md) compared local Qwen3.5 models using llama.cpp. When the target was removed, the original prompt led 4B to pick a wrong alternative in **14/17** development cases and 27B in **1/17**.

[Try the demo](#try-the-offline-demo) · [Run the API walkthrough](#optional-review-api) · [Compare models](#what-happened-when-the-correct-product-was-missing) · [Explore the code](#how-the-prototype-works) · [Run tests](#run-locally) · [Review a CSV batch](#review-a-csv-batch-offline)

## Try the offline demo

From the repository root, create a review form for three fictional offers. The demo needs only Python 3.12 and a browser. It runs offline without a GPU, API key or package installation.

| Platform | Command |
| --- | --- |
| Windows | `py -3.12 -m operator_demo catalogmatch-demo.html` |
| Linux or macOS | `python3.12 -m operator_demo catalogmatch-demo.html` |

Open `catalogmatch-demo.html` in your browser and choose **open-box** under **Supplier Offer**. Compare **Product Condition** on both sides. The other offers show a supported match and a missing model code. To rerun the demo, reopen the file or choose a new output path.

<img src="docs/operator-review.png" width="620" alt="The operator selects both condition fields and saves the open-box LX24 offer as unresolved because the catalog unit is new.">

<details>
<summary>Save a decision and check that importing it twice leaves one SQLite record</summary>

1. Check **condition** on both sides. Choose **Leave Unresolved**, explain the difference under **Decision Rationale** and click **Save Decision**.
2. Click **Download Decision (JSON)**. The browser saves a local draft. Importing the download records the decision in SQLite.
3. Run this command twice, substituting the download path as needed. On Linux and macOS, use `python3.12` in place of `py -3.12`.

```powershell
py -3.12 -m operator_decision_import catalogmatch-open-box-decision.json catalogmatch-demo.html decisions.sqlite
```

The first import prints `Imported`. A repeat prints `Already imported`. The register rejects a different decision for the same offer and packet.

</details>

## What happened when the correct product was missing?

Both models ranked the correct product first on all 17 [ALASKA Monitor](docs/data-audit.md) development offers with the original prompt. Each offer appeared twice per prompt, once with all 15 references and once with the target removed. In the second case the desired response was an empty list.

| Method | Target first when present | Empty list when absent |
| --- | ---: | ---: |
| Title-token similarity (Jaccard) | 9/17 | Ranking only |
| Deterministic title-identifier rule | 15/17 | 17/17 |
| Qwen3.5-4B, original prompt | 17/17 | 3/17 |
| Qwen3.5-27B, original prompt | 17/17 | 16/17 |
| Qwen3.5-4B, strict prompt | 10/17 | 17/17 |
| Qwen3.5-27B, strict prompt | 14/17 | 17/17 |

**The trade-off.** With the strict prompt, both models avoided wrong suggestions after removal on this sample. They also missed more present targets than the rule. On an [RTX 3090](docs/m11-model-comparison.md#matched-performance), the 68 requests per model took 78.75 seconds for 27B and 19.97 seconds for 4B. The app keeps the deterministic shortlist and lets an operator inspect the full catalog.

**Limits.** The rule was developed on these cases and missed both confirmed matches in a [later four-offer challenge](docs/plans/000-feasibility.md#fresh-challenge-review-reconciliation-revision-55). The strict 4B result changed from 9/17 in the [original run](docs/m1-decision-simulation.md) to 10/17 on replay. The development labels include AI-assisted judgments. These small, exposed samples cannot establish supplier accuracy or a safe threshold for automatic acceptance.

[Ranking diagnostic](docs/plans/000-feasibility.md#f2-d1-development-ranking-results-revision-23-2026-11-18) · [Title rule](docs/plans/000-feasibility.md#deterministic-title-identifier-baseline-revision-53) · [Model comparison and latency](docs/m11-model-comparison.md) · [Evaluation contract](docs/EVALUATION.md)

### How did the offline workflow perform?

The [synthetic pilot](docs/m21-synthetic-pilot.md) used 100 offers from three fictional suppliers and 200 catalog variants. We replayed the same inputs to [verify the English review form](docs/m22-form-verification.md).

| Question | Observed result |
| --- | --- |
| Did the shortlist include the supported variant? | **22/60 (36.7%)**. All 38 misses had empty lists. Six other offers received a single suggestion despite conflicting refresh rates. |
| Did the form explain the results and show the right variants? | **100/100** explanations matched the frozen audit. For 34 offers above the limit, the comparison showed all **136/136** qualifying references in order. These rows earned no shortlist credit. |
| Did the app preserve the supplied decisions? | Two separate Playwright rehearsals each imported **100/100 scripted decisions**, resumed after 50 imports and reproduced the [original exports](docs/m21-synthetic-pilot.md#rehearsal-artifacts) byte for byte. |

The read-only browser check captured the display before comparison with the audit. The separate decision rehearsal used an AI-assisted reference key to test data handling. Human review time and accuracy remain unknown.

## How the prototype works

```text
Offers + catalog (CSV) → Validate → Suggest candidates → Operator review (HTML)
                                                              ↓
   Batch results (JSON) ← Revalidate ← SQLite register ← Decision (JSON)
```

| Stage | Implementation |
| --- | --- |
| [Read the batch](catalogmatch/csv_input.py) | Validate CSV rows, preserve text IDs and bind each [review packet](catalogmatch/batch.py) to the exact input bytes. |
| [Find candidates](title_review_shortlist.py) | Compare complete model codes, preserve suffixes and exclude conflicting identifiers. Explain why a shortlist is empty. |
| [Review the evidence](catalogmatch/templates/operator-review.template.html) | Compare raw fields, cite evidence from both sides and record a match or an unresolved case. |
| [Register decisions](catalogmatch/workflow.py) | Check the JSON against the review packet, reject blank citations and prevent conflicting replacements in [SQLite](catalogmatch/register.py). |
| [Review a batch through FastAPI](catalogmatch/api.py) | Upload two CSVs to a [private SQLite store](catalogmatch/batch_store.py), inspect the full catalog, submit decisions, resume and export the same JSON as the CLI. |
| [Evaluate models](model_comparison_report.py) | In a separate [simulation](decision_simulation.py), accept the first choice from each valid nonempty list and count errors, abstentions and review volume. |

## Run locally

Run commands from the repository root with Python 3.12. The examples below use the Windows launcher. On Linux or macOS replace `py -3.12` with `python3.12` and open generated HTML files in your browser.

```powershell
py -3.12 -m unittest discover -s tests -v
```

The tests use synthetic inputs and the standard library. The [GitHub Actions workflow](.github/workflows/ci.yml) runs them from source on Linux before installing the [lint tools](ruff.toml) and checking the base wheel. A final step checks the same wheel with locked API dependencies in isolated runtime and test environments and runs the [upload and read](tests/check_api.py) and [decision and export](tests/check_api_decisions.py) suites explicitly. Pushes and pull requests use this Python job. A manual run also checks Chromium in a separate job.

### Optional Python installation

The [private package](pyproject.toml) includes the offline commands, the [batch workflow](catalogmatch/workflow.py), matching rules and [review form](catalogmatch/form.py). The base install has no third-party runtime dependencies. Only the [optional review API](#optional-review-api) requires the `api` extra. Use the repository checkout for tests, experiments, browser tools and sample CSVs. The wheel and [source distribution](MANIFEST.in) exclude these files.

<details>
<summary>Set up development tools and test an installed wheel</summary>

Use CPython 3.12 and fresh environments. Setup and isolated builds may download tools. Use the editable installation for development or replace `-e .` with `.` for a regular install. The `dev` group supplies Ruff. You can skip that group and the lint command for a product-only install.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .venv\Scripts\python.exe).Path
& $python -m pip install --only-binary=:all: pip==26.3.1
& $python -m pip install --only-binary=:all: --group dev
& $python -m pip install -e .
& $python -m ruff check .
```

**Linux or macOS**

```sh
python3.12 -m venv .venv
python="$PWD/.venv/bin/python"
"$python" -m pip install --only-binary=:all: pip==26.3.1
"$python" -m pip install --only-binary=:all: --group dev
"$python" -m pip install -e .
"$python" -m ruff check .
```

Build into an empty output directory. Install the wheel alone in a second environment. The [wheel check](tests/check_wheel.py) verifies the installed files and dependencies, copies the sample CSVs to a temporary directory, runs the CLI there and compares the export with the Python workflow. Isolated mode (`-I`) keeps the checkout and `PYTHONPATH` off the import path.

**Windows PowerShell**

```powershell
& $python -m pip wheel --no-deps --wheel-dir dist .
$check = Join-Path $env:TEMP (New-Guid).ToString()
& $python -m venv $check
$installed = Join-Path $check 'Scripts\python.exe'
& $installed -I -m pip install --no-index (Get-Item dist\*.whl).FullName
& $installed -I -m pip check
& $installed -I tests/check_wheel.py -v
```

**Linux or macOS**

```sh
"$python" -m pip wheel --no-deps --wheel-dir dist .
check=$(mktemp -d)
"$python" -m venv "$check"
"$check/bin/python" -I -m pip install --no-index dist/*.whl
"$check/bin/python" -I -m pip check
"$check/bin/python" -I tests/check_wheel.py -v
```

</details>

### Optional review API

[`create_app(database, token)`](catalogmatch/api.py) exposes five operations in process. Initialize a private [batch store](catalogmatch/batch_store.py) once and supply a random bearer token. The token grants access to every batch in that store, including permission to submit final decisions. Keep the store separate from standalone CLI registers. Use synthetic inputs. There is no network listener. The HTML form still works separately offline.

- `POST /v1/batches` accepts [multipart/form-data](docs/plans/003-fastapi-review-api.md#m24c3-upload-design) with exactly one `offers` file and one `catalog` file in either order. Both need nonempty filenames, which the API discards. Send the original CSV bytes without content encoding. Limits are 64 KiB per CSV, 144 KiB including all multipart framing, 100 offers and 200 references.
- `GET /v1/batches/{packet}` returns positions, original offer IDs and statuses in CSV order after checking stored decisions.
- `GET /v1/batches/{packet}/offers/{position}` uses a one-based position from progress. Use `2` for the second row even when its ID is `0002`. The response preserves the ID as `query` and includes the raw offer, full catalog, alias map, suggestions and shortlist context. Inspection reads the verified originals independently of decisions and leaves progress unchanged.
- `POST /v1/batches/{packet}/decisions` accepts one [v1 decision](docs/plans/003-fastapi-review-api.md#decision-and-result-integrity) as `application/json` in UTF-8 without a BOM or content encoding. The limit is **524,288 bytes inclusive**. The API and CLI accept up to 1,000 nested JSON objects and arrays, counting the decision object itself. Omit optional comparison snapshots if needed before the first submission. The API validates any supplied snapshots against the original CSVs.
- `GET /v1/batches/{packet}/export` returns the CLI's UTF-8 JSON bytes, including pending offers. Before the first decision it returns `409 no_decisions`.

A successful decision returns `200` with outcome `inserted` or `unchanged`. After a lost response retry the original submission. A different valid decision for the same offer returns `409 decision_conflict`. Refresh progress and check the recorded result. Each offer needs an explicit decision. An unresolved offer remains uncertain.

The first upload returns `201` with `packet`, `processing_version` and a relative progress URL in `Location`. If the upload response is lost, resend both files byte for byte. An existing pair returns `200` with the same receipt and preserves decisions. Even a newline or BOM change starts a separate batch. Keep the complete store private and backed up. Reupload cannot restore lost decisions.

Follow `catalog_order` to display every reference. Compare `comparisons.offer` with `comparisons.references[alias]` for condition and response time. Each attribute identifies its source field and value, or contains two nulls when unavailable. The [inspection format](docs/plans/003-fastapi-review-api.md#m24c2-inspection) shares the offer attributes across references. The offline v1 decision format keeps its original pair snapshots.

<details>
<summary>Run the locked API checks and review three synthetic offers on Windows</summary>

Use a fresh PowerShell session in the repository root with pip 26.3.1 in `.venv` as above. The initial setup downloads tools, an isolated CPython 3.12.16 and packages. Keep uv's exact sync in its own environment outside the checkout. The offline commands and historical interpreter stay separate.

```powershell
$root = Join-Path $env:TEMP (New-Guid).ToString()
py -3.12 -m venv --without-pip "$root/tools"
.\.venv\Scripts\python.exe -m pip --python "$root/tools" install --only-binary=:all: uv==0.14.0
$uv = "$root/tools/Scripts/uv.exe"
$env:UV_PYTHON_INSTALL_DIR = "$root/python"
$env:UV_PROJECT_ENVIRONMENT = "$root/source"
& $uv python install 3.12.16 --no-bin --no-registry
$cp = & $uv python find --managed-python 3.12.16 --no-python-downloads
& $uv lock --check --python $cp --no-python-downloads
& $uv sync --locked --no-default-groups --extra api --group api-test --python $cp --no-python-downloads
$src = "$root/source/Scripts/python.exe"
& $src -m unittest tests.check_api tests.check_api_decisions -v
```

The checks and walkthrough run offline after setup. These scripted choices demonstrate persistence and export only. Offer `0002` is open box while `R1` is new. After restarting the app, expect `pending, unresolved, pending`. The final export shows `match, unresolved, unresolved`. The temporary store is discarded on exit.

```powershell
@'
from pathlib import Path
import secrets
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from catalogmatch.api import create_app
from catalogmatch.batch_store import initialize_store

def submit(client, position, alias, field, reason, match=False):
    view = client.get(f"{url}/offers/{position}").raise_for_status().json()
    print(view["query"], view["offer"][field], view["catalog"][alias][field])
    decision = {
        "format": "catalogmatch-decision-v1", "packet": view["packet"], "query": view["query"],
        "catalog_ids": view["catalog_ids"], "inspected": alias, "reason": reason,
        "action": "match" if match else "unresolved", "references": [alias] if match else [],
        "evidence": {alias: {"left": [field], "right": [field]}},
    }
    print(client.post(url + "/decisions", json=decision).raise_for_status().json())

samples = Path("examples/synthetic-monitors")
with TemporaryDirectory() as directory:
    db = Path(directory) / "batch.sqlite"
    initialize_store(db)
    token = secrets.token_urlsafe(32)
    headers = {"Authorization": f"Bearer {token}"}
    with TestClient(create_app(db, token), headers=headers) as client:
        files = {k: (k + ".csv", (samples / (k + ".csv")).read_bytes()) for k in ("offers", "catalog")}
        url = client.post("/v1/batches", files=files).raise_for_status().headers["Location"]
        print(client.get(url).raise_for_status().json()["offers"])
        submit(client, 2, "R1", "condition", "Open box differs from new.")

    with TestClient(create_app(db, token), headers=headers) as client:
        print(client.get(url).raise_for_status().json()["offers"])
        submit(client, 1, "R1", "model name", "Same LX24, condition and response time.", match=True)
        submit(client, 3, "R2", "model name", "LX27 differs from LX24-P.")
        print(client.get(url + "/export").raise_for_status().text)
'@ | & $src -
```

For the runtime alone, sync into another fresh `UV_PROJECT_ENVIRONMENT` without `--group api-test`. The example uses the test client. See [Stage 003](docs/plans/003-fastapi-review-api.md#dependencies-and-packaging) for installation checks and limits.

</details>

### Optional browser checks

Only the browser checks need Node.js. Use Node.js 24 (24.4.0 or later in that series). The tested setup uses Node.js 24.19.0, npm 12.1.0 and Playwright 1.62.1.

Run the first two commands from the repository root to install the locked development dependencies and [matching Chromium build](https://playwright.dev/docs/browsers#install-browsers). Both steps may download files. The `--include=dev` flag installs Playwright even when `NODE_ENV=production`. On Linux, use `npx playwright install --with-deps chromium` for the second step if system libraries are missing.

```sh
npm ci --include=dev
npx playwright install chromium
npm run test:variants
```

Repeat just `npm run test:variants` to run the [variant check](tests/operator-variants.cjs) offline. It creates fictional CSVs, downloads two decisions and imports them into a temporary register.

The variant check defaults to `py -3.12` on Windows and `python3.12` elsewhere. Set `CATALOGMATCH_PYTHON` to **one Python 3.12 executable path** without arguments to override it. For the pilot commands below, invoke that interpreter directly.

| Existing virtual environment | Set before running the variant check |
| --- | --- |
| Windows PowerShell | `$env:CATALOGMATCH_PYTHON = (Resolve-Path .venv\Scripts\python.exe).Path` |
| POSIX shell | `export CATALOGMATCH_PYTHON="$PWD/.venv/bin/python"` |

Leave `NODE_PATH` and `CHROMIUM_EXECUTABLE` unset for the locked setup. For a separate tools installation, point `NODE_PATH` at its `node_modules` directory in a checkout without local dependencies. To check a different browser build, set `CHROMIUM_EXECUTABLE` to an existing Chrome or Chromium executable.

### Try the decision simulator

```powershell
py -3.12 -m decision_simulation --synthetic
```

The [simulator](decision_simulation.py) uses invented responses for three fictional offers, with and without their targets. Empty lists, invalid outputs and failures go to review. The `review_all` control sends every case to review.

In `present.original` the simulator accepts two first choices and sends one case to review. One acceptance is wrong even though the correct product appears second. Coverage is 2/3 and error among accepted is 1/2. A JSON `null` marks an undefined or inapplicable metric. The command runs no model and saves no decisions.

## Review a CSV batch offline

Use the [sample offers](examples/synthetic-monitors/offers.csv) and [catalog](examples/synthetic-monitors/catalog.csv) to create a review form for three offers. Choose a new output path if the file already exists.

```powershell
py -3.12 -m monitor_batch prepare examples/synthetic-monitors/offers.csv examples/synthetic-monitors/catalog.csv review.html
```

Open `review.html` in your browser. The form embeds the full catalog for every offer, so use small batches and keep generated files private.

Choose **0002** and expand **Compare Variants**. Compare the open-box offer with the new **R1**. Choose **R2** under **Catalog Reference** to see it separately under **Outside the Group**. Use **Inspect** to view **R1** again. Only **Mark as a Match** selects a match.

The table shows all qualifying references in catalog order, even when the three-suggestion limit suppresses the list. With no group it shows the offer and the inspected reference. Scroll horizontally on narrow screens. Check the original title and description for quantities, accessories and refresh rates (Hz). Response time (ms) is a separate field.

Use the [file importer](operator_decision_import.py) only with an unchanged form you trust. It uses the evidence embedded in the HTML. The packet version alone cannot detect an edited form. [Python callers](#process-a-batch-from-bytes) can validate decisions directly against the original CSVs.

In this example from the [synthetic pilot](docs/m21-synthetic-pilot.md#why-the-shortlist-was-empty), four references share the same model and part number. Only **R193** includes the dock listed in the offer. The operator is inspecting it and has yet to select a match.

<img src="docs/operator-variants.png" width="900" alt="Compare Variants shows four LU241 packages side by side. They include an extra desk arm, a webcam, the monitor alone or a dock.">

<details>
<summary>Review two offers, export a partial result and resume the batch</summary>

1. Choose **0002** and inspect the suggested **R1 · screen-21**. Select the condition on both sides, choose **Leave Unresolved**, enter a rationale, save and download the decision.
2. Choose **0001** and the same reference. Select the matching model and condition fields on both sides, choose **Mark as a Match**, enter a rationale, save and download.
3. Check both drafts before importing. Substitute the download paths if needed. The filename uses the offer's position in the file. The decision retains the original ID.

```powershell
py -3.12 -m operator_decision_import catalogmatch-offer-2-decision.json review.html decisions.sqlite
py -3.12 -m operator_decision_import catalogmatch-offer-1-decision.json review.html decisions.sqlite
```

For each match, cite at least one populated field on each side. For an unresolved offer, cite both sides of the inspected pair. The importer rejects blank citations, duplicate JSON keys and non-finite numbers before opening SQLite.

### Understand an empty shortlist

The batch form explains the result below the selectors. An empty list leaves the full catalog available and cannot establish that the product is absent.

| What the form reports | What to check |
| --- | --- |
| No usable code in the offer title | Inspect the model, part number and description, then browse the catalog. |
| No catalog title has the same code set | Check the complete code and regional suffix. Offer **0003** illustrates this case. |
| Identifier differences excluded every title match | The message gives the number of excluded rows and names the conflicting fields. Compare the original spellings, spaces and hyphens. |
| More than three rows qualified | The message gives the count after identifier checks and the limit. Expand **Compare Variants** to compare condition, quantity and package contents. |

To use the English interface with an older batch, regenerate the form from the same input bytes at a new HTML path. The batch identity stays the same. Source values and decision rationales retain their original language. Browser drafts may stay with the original file. Keep that file until you have reviewed and downloaded any drafts you need.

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

For your own small batches, follow the [CSV headers and validation rules](docs/plans/001-monitor-workflow.md#m2-batch-contracts-revision-11). Any byte change in either CSV starts a separate batch, including a change in line endings. Keep the original inputs, forms, decisions, databases and results private.

</details>

### Process a batch from bytes

The [Python workflow](catalogmatch/workflow.py) accepts the original CSV bytes and raw v1 decision bytes. It needs no HTML or CSV paths. The SQLite register still uses a database path.

```python
from catalogmatch.workflow import build_results, prepare_batch, record_decision


def process_batch(offers_bytes, catalog_bytes, decisions, database):
    packet = prepare_batch(offers_bytes, catalog_bytes)
    for decision_bytes in decisions:
        record_decision(packet, decision_bytes, database)
    return build_results(packet, database)
```

Treat the packet as read-only. Keep the original bytes to rebuild it after a restart. Even a change in line endings creates a different batch. `build_results` returns the ordered snapshot after revalidating all stored decisions for this batch. It requires at least one decision. [The CLI](monitor_batch.py) handles file paths and writes the snapshot to JSON.

## Reproduce the experiments

<details>
<summary>Reproduce the synthetic pilot, check the review form and rehearse a restart</summary>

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

### Verify the English form in Chromium

Use the [browser setup](#optional-browser-checks) and the three directories above. Give the read-only check its own **new** private directory. Keep it separate from the rehearsal below.

```powershell
py -3.12 -m monitor_pilot_form "path/to/new-pilot" "path/to/new-evidence" "path/to/new-run" "path/to/new-observation"
py -3.12 -m unittest discover -s tests -p test_monitor_pilot_form.py -v
```

The [browser script](monitor-pilot-form.cjs) reads the selectors and rendered comparison cells without saving decisions. Once the browser exits, the [verifier](monitor_pilot_form.py) checks the observations against the sealed audit and CSVs. Expect 100 offers and no failures in `report.json`. Compare the [recorded results](docs/m22-form-verification.md) before continuing. On failure, retain the directory including any browser log and partial observations. Always retry in a fresh directory.

### Rehearse the synthetic batch in Chromium

This optional [rehearsal](monitor_pilot_rehearsal.py) uses the same [browser setup](#optional-browser-checks). It takes the pilot, evidence and shortlist directories plus a **new** output directory. It only accepts the frozen synthetic pilot.

```powershell
py -3.12 -m monitor_pilot_rehearsal "path/to/new-pilot" "path/to/new-evidence" "path/to/new-run" "path/to/new-rehearsal"
py -3.12 -m unittest discover -s tests -p test_monitor_pilot_rehearsal.py -v
```

The command rechecks the shortlist, prepares the full HTML, saves and downloads decisions through Chromium, and calls the normal importer. It starts another browser after the 50th import and resumes from `partial.json`. Check for `complete 100` and compare the two final JSON files with the [recorded outputs](docs/m21-synthetic-pilot.md#rehearsal-artifacts). Keep the entire directory private. On failure retain the error, `events.jsonl` if present and any partial files. Use a fresh path for a new attempt. The focused tests use only Python.

</details>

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

[Project brief](docs/PROJECT_BRIEF.md) · [Current state](docs/STATE.md) · [Decision register](docs/DECISIONS.md) · [Data audit](docs/data-audit.md) · [Feasibility experiments](docs/plans/000-feasibility.md) · [Monitor workflow](docs/plans/001-monitor-workflow.md)

AI assistance contributed to implementation, synthetic tests, documentation and development annotations. The [evaluation policy](docs/EVALUATION.md#review-by-evaluation-purpose) distinguishes AI-assisted judgments, independent human review and unresolved cases. A supplier pilot still needs a permitted offer batch and its corresponding catalog. Final quality validation requires independent human review.

