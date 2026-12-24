# Stage 001: evaluated monitor review workflow

- Revision: 14, 2026-12-24
- Status: M1, M1.1 and M2 complete. M3 blocked for release.
- Goal: process a batch against a supplied catalog, explain which offers require review and measure what would happen if suggestions were accepted.

## Direction

[Stage 000](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132) closed with incomplete quality evidence. Follow [D19](../DECISIONS.md) and the [evaluation contract](../EVALUATION.md). Keep the existing Python 3.12 offline demo, HTML review form and SQLite importer. No new framework, production dependency, hosted inference, infrastructure or model download is needed for M1. The owner authorized the audit, direction decision and planning. No new spend or external data processing is authorized.

Use one outcome and one evidence summary per milestone. Stop at each decision below. Reopen a data or algorithm question only if its answer could change the next decision.

## M1 — Compare decision outcomes offline

**Outcome.** The [decision report](../m1-decision-simulation.md) supports keeping the deterministic shortlist, full-catalog fallback and operator approval for M2. No hybrid experiment or automatic acceptance threshold is justified by these exposed cases.

**Deliverable.** One reproducible offline report and a small tested evaluator. Use explicit input paths for private research files and synthetic examples for the public command. Keep labels separate from inference. Do not collect another batch or tune the methods.

1. Reuse the ALASKA Monitor development comparison. Pair the same 17 queries with the original 15 references and the 14 left after [reviewed removal](000-feasibility.md#f3-controlled-absence-review-reconciliation-revision-48). Verify the [request freeze](000-feasibility.md#f3-development-request-freeze-revision-45), target key, ordered candidates, [local Qwen outputs](000-feasibility.md#f3-paired-exact-evidence-prompt-experiment-revision-51) and [rule predictions](000-feasibility.md#deterministic-title-identifier-baseline-revision-53) by digest and request ID. Reject mismatched keys, duplicates or missing attempts. Report any unavailable evidence explicitly.
2. Compare the deterministic [title rule](../../title_identifier_baseline.py) with the original and strict prompts over identical candidate pools. Reproduce the [published ranking and abstention counts](../../README.md#what-happened-when-the-correct-product-was-missing) first. Then simulate accepting the first valid suggestion and sending empty, invalid or failed responses to review. Include a review-all control. This stress test writes no decisions and sets no release threshold.
3. Per condition report correct and wrong simulated acceptances, coverage, error among accepted, review volume, failures and false accepts on known absences. Give counts, denominators and undefined rates. Keep the two conditions paired and separate. The constructed mix cannot estimate live coverage. Report observed latency, throughput and cost where recorded, with hardware and timing boundaries. Separate model execution from cached replay. Mark missing measures unknown.
4. Count per-query gains, lost correct suggestions and extra wrong suggestions relative to the rule. Inspect the [fresh misses](000-feasibility.md#fresh-challenge-review-reconciliation-revision-55) and [competing references](000-feasibility.md#competing-reference-development-results-revision-59) separately. Do not pool incompatible catalogs, treat unresolved cases as negatives or present full-catalog scoring as retrieval performance. Keep the existing deterministic workflow for M2. Only propose a hybrid experiment if complementary errors suggest a specific benefit worth testing on fresh development products.

**Acceptance and stop.** Verify counts independently from the keyed attempts. Test a wrong first choice, controlled absence, abstention, malformed output, mismatched input and zero acceptances. Run the [offline tests](../../README.md#run-locally), repeat the report with identical inputs and inspect the diff. Publish aggregates and limitations only. Record one recommendation for M2. If historical inputs fail verification, keep the affected comparison unavailable and proceed with the synthetic review workflow. Do not substitute invented outputs or start a new source search.

## M1.1 — Compare local model sizes

**Outcome.** The [measured comparison](../m11-model-comparison.md) supports testing 27B on fresh development products if model-assisted review is revisited. Keep the M1 decision for M2. The application and ordinary tests stay GPU-independent.

**Question.** Can [Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B) recover correct first choices lost by the strict 4B prompt without increasing wrong acceptances? Also check whether the original prompt makes fewer wrong suggestions on absent products while retaining present hits.

**Fixed comparison.** Use M1's verified 17 offers in both catalog conditions, with the [original](../data/f3-development-request.json) and [strict](../data/f3-exact-evidence-prompt.txt) instructions. Keep input fields, candidate letters and order, JSON validation against the available letters, temperature 0, seed 43, thinking off and the 80-token output cap identical. Change only the model alias in each request. Preserve the 4B configuration file. Use the same frozen request order for both models.

| Model | Development requests | Purpose |
| --- | ---: | --- |
| [Qwen3.5-27B Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-27B-GGUF/blob/f802eca24e5b5523ff31cb00a3758a0bbd8806e4/Qwen3.5-27B-Q4_K_M.gguf) | 17 × 2 conditions × 2 prompts = 68 | One attempt per case and prompt |
| Qwen3.5-4B Q4_K_M | Up to 68 additional requests | Optional replay on the same GPU for direct performance comparison |

**Run limits and checks.** Before execution, confirm the local resource budget, model terms and exact artifacts. Pin hashes of weights, runtime, templates, settings and inputs. Verify that every rendered request fits the 2,048-token context with its output reserve. Check JSON output and memory with one synthetic warm-up per loaded model, outside the 136-request development ceiling. Run one model at a time, sequentially, with loopback only and verified outbound isolation. Keep private data local. No retries, paid calls, remote fallback, prompt tuning, other models or F1-S access.

**Report and stop.** Seal predictions before grading. Use the M1 evaluator and deterministic control. For each prompt and condition, report paired gains and losses against the saved 4B outputs, simulated errors, coverage, reviews, invalid outputs and failures. Report p50/p95 latency, throughput and peak observed VRAM with sampling interval, device, driver, runtime and GPU offload settings. Separate startup and warm-up. Compare speed only across matched runs on the 3090. Keep any replay differences separate from the historical results.

Record whether the larger model merits testing on fresh development products. These 17 exposed offers cannot establish a release threshold. If inputs, resources or isolation cannot be verified, record the limitation and skip the affected run. Move to M2 regardless of outcome, with no automatic acceptance or further model search.

### M1.1 local inventory (revision 6)

The owner requested a staged start. This step covered read-only checks. Both text GGUFs are already installed. No download, model execution, firewall change or resource commitment occurred. Both publishers list Apache-2.0. Keep weights outside the repository. Use the installed 27B revision linked above. The [current file on main](https://huggingface.co/unsloth/Qwen3.5-27B-GGUF/blob/main/Qwen3.5-27B-Q4_K_M.gguf) had a different digest at inspection.

| Verified local file | Bytes | SHA-256 |
| --- | ---: | --- |
| Unsloth 27B Q4_K_M | 16,740,812,160 | `728960e4dda52d4f2af5bee09b2cbe86addfa93220fe9324bfac9dc727605c17` |
| [ggml-org 4B Q4_K_M](https://huggingface.co/ggml-org/Qwen3.5-4B-GGUF/blob/main/Qwen3.5-4B-Q4_K_M.gguf) | 3,032,091,584 | `217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14` |

- **Resources.** RTX 3090, driver 610.88, 24,576 MiB VRAM with 23,535 MiB free at inspection. Available RAM was 23.1 GiB and free workspace disk about 92 GiB. Model file size alone cannot establish GPU fit. Recheck availability before loading.
- **Runtime.** The installed llama.cpp b12774 CUDA 12.4 server and tokenizer executables and the 4B weights matched R45. The current runtime directory fingerprint is `c37bb36494b04c44a71dbd9151cabd251509df040daf08ee1c7d50f462b32193`. Hash the UTF-8 concatenation of 35 lines sorted by case-sensitive filename, each containing lowercase file SHA-256, two spaces, basename and LF. Include all top-level DLLs plus `llama-server.exe` and `llama-tokenize.exe`. R45 did not independently pin all DLLs.
- **Templates.** Both [GGUF](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md) chat templates contain the same 7,756 bytes, SHA-256 `a4aee8afcf2e0711942cf848899be66016f8d14a889ff9ede07bca099c28f715`. All nine shared tokenizer metadata values match. Only 4B explicitly sets `tokenizer.ggml.add_eos_token` false, `tokenizer.ggml.clean_spaces` false and `tokenizer.ggml.normalizer.nfc` true. Verify actual rendering and token counts on each selected model.
- **Inputs.** The M1 replay reproduced the [published digest](../m1-decision-simulation.md#reproduction). All 68 historical bodies matched the original settings and the expected instruction. R45 pins the original configuration. The strict instruction after stripping surrounding whitespace has UTF-8 SHA-256 `99c3710724c6b2ca87f5e3f43cdd2252ae904c5c7f490f4532f3e9f513e6ed5e`. Historical 4B input counts ranged from 784 to 986.

### M1.1 request freeze (revision 7)

The [offline preparation tool](../../model_comparison_freeze.py) verified the installed weights and runtime against revision 6. It reads only the R45, R48 and R51 request freezes. The operator keeps the manifest separate from the numbered request bodies at dispatch. Neither target keys nor prior answers enter a request. The private manifest SHA-256 is `46bddae7fac5dd92fea416be66b0ad0cf3f2b738d9586ef12b711ccaf56f99b8`.

To reproduce the freeze, use Python 3.12 from the repository root with explicit private input paths and a new private output directory. The command runs the local tokenizer only. Keep the output outside public artifacts.

```powershell
py -3.12 -m model_comparison_freeze --r45 "path/to/frozen-requests" --r48 "path/to/reviewed-absence" --r51 "path/to/strict-freeze" --runtime "path/to/b12774-cuda12.4" --model-4b "path/to/Qwen3.5-4B-Q4_K_M.gguf" --model-27b "path/to/Qwen3.5-27B-Q4_K_M.gguf" --output "path/to/new-private-freeze"
```

- **Order.** Keep R51 case order. For each offer, run both prompts on the first catalog condition and then both on the second. Alternate the leading prompt by offer, starting with original. In each condition original leads nine times and strict eight. Follow the same 68 positions for each selected model. Preparing both inventories leaves the 4B run optional.
- **Token check.** Reconstructed the two-message prompts with the archived R45 wrapper and thinking off. All original renders matched their frozen digests. The 4B tokenizer reproduced all 68 historical counts. The 27B tokenizer produced identical token ID digests on 68/68 paired renders. Inputs took 784–986 tokens, at most 1,066 including the 80-token reserve. This leaves at least 982 of 2,048 tokens. Live server rendering remains to be checked.
- **Settings.** Use the manifest server arguments with the corresponding local weight path and alias. One slot, full GPU offload requested, automatic fitting and built-in warm-up disabled, 120-second request timeout, 200 ms VRAM sampling target. Allow one separate synthetic warm-up per selected model. Full offload and sampling cadence remain unmeasured.
- **Isolation.** Read-only Windows checks found the firewall service running, all profiles enabled, local rules permitted and port 18846 free. All profiles defaulted to allowing outbound traffic. No active outbound block for the server or dedicated client was found. Isolation is unverified. No rules were changed. Before serving private requests, verify temporary outbound blocks for both processes, the client probe and ownership of the loopback-only listener. Remove temporary rules on exit. Stop if checks fail.
- **Validation.** Independently checked all 136 file digests, frozen inputs, alias-only byte changes, pair order, condition counts, render digests and context bounds. Five [synthetic tests](../../tests/test_model_comparison_freeze.py) and all 90 offline tests passed. No server, generation, warm-up, new predictions or quality evaluation in this step.

### M1.1 launcher and monitoring (revision 8)

The [Windows launcher](../../run_model_comparison.ps1) runs one selected model at a time. From the repository root, use Windows PowerShell with Python 3.12 and the private inputs from revision 7. Replace the paths with the actual locations. The default `Check` mode verifies the manifest, the selected 68 bodies, weights, runtime and GPU sampler. It makes no firewall changes and starts no server.

```powershell
powershell.exe -NoProfile -File .\run_model_comparison.ps1 -Mode Check -Tag 27b -Freeze "path/to/private-freeze" -Runtime "path/to/b12774-cuda12.4" -Model "path/to/Qwen3.5-27B-Q4_K_M.gguf"
```

For 4B use `-Tag 4b` and the matching file. After explicit authorization only, replace `Check` with the selected live mode and append `-AllowTemporaryFirewall -Output "path/to/new-private-directory"`. Use a non-administrator session. Keep all logs, telemetry, run seals and responses private.

| Mode | Work per invocation |
| --- | --- |
| Warmup | One synthetic JSON completion, with no development messages sent. Stop and unload. |
| Measure | One synthetic warm-up on load. Verify the [live template](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) against all frozen renders. Send the 68 frozen bodies sequentially, without retries. Stop and unload. |

Each separate live invocation loads the selected model again. Count a standalone warm-up and the warm-up in a later measured session separately in the authorized budget. The [client](../../model_comparison_run.py) uses a fresh loopback credential and no proxy, validates model identity and usage, and stores ungraded outputs. It exclusively creates a per-model start marker in the original freeze directory before measurement and records each attempt before dispatch. Preserve these markers. A failed or interrupted run has no valid completion seal. Do not retry it by recreating the freeze. Verify the printed SHA-256 against `seal.json` and all linked hashes before grading.

**Isolation.** Only the [temporary firewall helper](../../comparison_firewall.ps1) requests elevation. It checks port availability, creates two [outbound blocks](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule) outside loopback for the server and dedicated Python executable, then checks the active profiles, paths and address filters. The client checks the listener PID, IPv4/IPv6 probes and rules before warm-up, before private rendering and before and after the batch. IPv6 route absence alone cannot establish blocking. Checks are point-in-time. On exit the helper removes its two named rules. If cleanup is unconfirmed, stop and inspect the printed rule ID before continuing. Reject results from sessions with failed isolation or cleanup.

**Telemetry.** The [sampler](../../comparison_gpu.py) uses [nvidia-smi](https://docs.nvidia.com/deploy/nvidia-smi/index.html) with a 200 ms target. It records device and driver, memory and utilization, and separates startup, synthetic warm-up and measured batch timings. Peak sampled memory is device-wide and includes unrelated activity. The seal includes sample counts and maximum gaps. A short phase can have no samples. Lost or stale telemetry stops dispatch. Record actual offload from the private server log when available. The frozen settings request full GPU offload.

**Validation.** Both real `Check` invocations passed with 68 inputs each and six GPU samples each. Windows PowerShell required read access outside the sandbox for its execution policy. The 12 [synthetic client and telemetry tests](../../tests/test_model_comparison_run.py) and all 102 Python tests passed. Four [PowerShell tests](../../tests/test_comparison_firewall.ps1) exercised simulated rule setup, partial failure, altered scope and occupied port without changing system rules. Run them separately with `& .\tests\test_comparison_firewall.ps1` from non-elevated PowerShell. No elevation for firewall changes, live server, inference, measured VRAM peak or graded results in this step.

### M1.1 live synthetic checks (revision 9)

**Outcome.** Both local models loaded on the RTX 3090 and returned valid candidate JSON. The owner authorized one standalone synthetic completion per model and temporary outbound blocks for each session. Ran [Warmup](#m11-launcher-and-monitoring-revision-8) once for 4B, verified cleanup, then once for 27B. No retries, downloads, paid calls or development completions. The measured budget was unused at this point.

| Model | Startup to ready | Synthetic request | Input / output tokens | Baseline MiB | Session peak MiB | Minimum free MiB | Samples during request / session |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4B | 1.890 s | 0.141 s | 146 / 7 | 1,068 | 4,398 | 19,925 | 0 / 26 |
| 27B | 6.844 s | 0.735 s | 146 / 6 | 1,063 | 17,047 | 7,276 | 4 / 58 |

These are single observations on driver 610.88 with one 2,048-token slot. Startup excludes file verification and firewall setup. Memory covers the whole device, including other activity. The target interval was 200 ms and the largest observed gap was 219 ms in each session. The 4B request fell between samples, so its request-only peak is unknown. The 27B request peak was 17,047 MiB. Both sessions requested full GPU offload. Logs did not confirm the layer count. These checks establish fit for the synthetic case only. They do not measure steady-state speed or matching quality.

**Isolation and cleanup.** Each session passed the active rule, application path and listener ownership checks on `127.0.0.1:18846`. The client reported IPv4 access denied (10013) and IPv6 network unreachable (10051). The IPv6 result alone cannot confirm blocking. Independent Windows checks before and after each invocation found zero CatalogMatch rules and zero listeners on port 18846. The checks apply only to those sessions.

**Evidence.** Verified each printed seal digest and its referenced GPU trace and freeze hashes. Each private server log contained one timed completion. Reconstructed the same synthetic payload for both aliases and found no measurement start markers. The runner validated JSON structure and available letters without grading identity. The private `seal.json` SHA-256 values were `754ea14f2c57e7b181a40599a88da8308a827e0cc8b4fd4aabb7025feca8783e` (4B) and `b8dcf9f27778fd6e1db8bd01bc9b6aec89ade43d9fdf7d9f9220484d7095d95e` (27B).

### M1.1 measured comparison (revision 10)

**Execution.** The owner authorized both measured runs with temporary firewall blocks. Rechecked the M1 history, paired freeze, runtime, weights, resources and absence of prior start markers. Ran 4B then 27B on the same RTX 3090. Each session included one synthetic warm-up and 68 sequential development attempts. All live renders and token counts matched the freeze. Both sessions completed without retries, invalid outputs or failures. Preserve the start markers. The full 136-request allowance is spent.

**Isolation and integrity.** Each session passed four checks of active blocks, probes and loopback listener ownership. IPv4 returned 10013 and IPv6 returned 10051. Independent checks found no remaining CatalogMatch rules or port 18846 listeners after either run. Verified the printed seals and linked response and GPU hashes before grading. The [offline report command](../../model_comparison_report.py) pins both seals. Keep responses, logs and GPU traces private.

**Results.** With the original instruction, 27B retained 17/17 present hits and reduced false acceptances after removal from 14 to one. With the strict instruction it gained six present hits and lost two relative to the matched 4B replay. Both strict runs abstained on all removals. The [report](../m11-model-comparison.md) separates historical drift, paired changes, GPU observations and timing limits. These exposed cases cannot justify automatic acceptance.

**Validation.** Repeated the offline report with identical aggregates and independently recalculated counts, paired changes and timings from the sealed attempts. All 105 Python tests passed, including three [synthetic report tests](../../tests/test_model_comparison_report.py). All four PowerShell firewall tests passed.

## M2 — Complete the local batch workflow

**Scope.** One local operator reviews a small monitor batch against a supplied, nonempty catalog. Keep the [demo](../../operator_demo.py), Python 3.12 standard library, existing [identity policy](../EVALUATION.md#monitor-identity-policy-v1) and manual decisions. No model calls, automatic acceptance, supplier pilot, API or deployment work. The owner approved the revision 11 CSV, decision and export formats on 2026-12-24.

### M2 batch contracts (revision 11)

**Input.** Use two CSV files with one shared record layout. The first header names the role so a swapped file fails validation. These fictional examples show the exact headers and column order.

[Synthetic offers](../../examples/synthetic-monitors/offers.csv)

```csv
offer_id,title,manufacturer,model,part_number,condition,response_time,description
0001,"Luma LX24, 5 ms",Luma,LX24,,New,,Black
0002,Luma LX24,Luma,LX24,,Open box,,Black
0003,Luma LX27,Luma,LX27,,New,,Black
```

[Synthetic catalog](../../examples/synthetic-monitors/catalog.csv)

```csv
catalog_id,title,manufacturer,model,part_number,condition,response_time,description
screen-21,Luma LX24,Luma,LX24,,New,5 ms,Black
screen-22,Luma LX24-P,Luma,LX24-P,,New,1 ms,Black
```

- Accept UTF-8 with optional BOM, comma separators, double-quoted cells with doubled quotes, LF or CRLF and quoted line breaks. Require the exact header and at least one data row in each file. Reject malformed CSV, wrong widths, blank records and NUL characters. Report file role, logical record number and cause without printing raw data. Validate both files before producing output.
- Treat IDs as case-sensitive text unique within each file. Preserve leading zeros. Reject empty IDs, surrounding whitespace and control characters. Keep distinct IDs even when product descriptions coincide. Require at least one nonblank product field per row so the operator can cite evidence. Missing titles, identifiers and condition are allowed. Never fill gaps from the other side.
- Preserve every decoded cell and row order. Keep the original files unchanged for replay. Use `description` for additional variant evidence such as bundle, quantity, coverage and regional qualifiers. For the existing form map `title` to `<page title>`, `model` to `model name`, `part_number` to `manufacturer part number` and `response_time` to `response time`. Keep other product field names. Exclude IDs from matching and evidence.

**Commands.** Use explicit paths. The [CSV walkthrough](../../README.md#review-a-csv-batch-offline) covers preparation, decision import, partial export, restart and completion.

```powershell
py -3.12 -m monitor_batch prepare offers.csv catalog.csv review.html
py -3.12 -m operator_decision_import decision.json review.html decisions.sqlite
py -3.12 -m monitor_batch export offers.csv catalog.csv decisions.sqlite results.json
```

**Packet and review.** Bind the packet version to the contract and both inputs, using `monitor-batch-v1-` plus SHA-256 of the ASCII string `<offers_sha256>:<catalog_sha256>` with lowercase hex digests of the original bytes. Renaming files preserves the packet. Any byte change, including row order or line endings, starts a separate review. Use the original offer ID as `query` and catalog aliases `R1`, `R2`, … in file order with the full `catalog_ids` mapping. Show stable IDs to the operator. Render untrusted values as text and keep them out of generated file paths.

Use [project](../../deterministic_baseline.py) and [suggest_for_review](../../title_review_shortlist.py) unchanged. Show up to three unranked suggestions followed by the remaining catalog. Zero or more than three qualifying rows produce an empty shortlist. Every offer requires review. In the example, both `0001` and `0002` suggest `screen-21` despite the second offer's condition conflict. The empty shortlist for `0003` cannot establish absence.

**Decisions and restart.** Reuse the [form](../../operator-review.template.html), `catalogmatch-decision-v1` and [SQLite importer](../../operator_decision_import.py). One download and import per reviewed offer. Require a rationale and evidence fields on both sides for each selected match or for the inspected reference when unresolved. Retain [multiple selections](000-feasibility.md#multiple-operator-selections-revision-61). Browser saves are local drafts until imported. An identical import for the same packet and offer is a no-op. Reject conflicting replacements. After restart the operator can regenerate the form from unchanged inputs and use a partial export to locate outstanding offers. Keep all generated artifacts private.

**Export.** Rebuild the packet from both CSVs. Read only the matching packet from an existing register. Fail on no matching decisions, an unknown query, a key/payload mismatch or any decision that fails revalidation against the rebuilt packet. Other packets can coexist. Write a new deterministic UTF-8 JSON object with `format` set to `catalogmatch-results-v1`, `packet` and `results`. Emit exactly one row per offer in input order. Each row has `offer_id`, `status`, `catalog_ids` and `reason`. Keep evidence and comparison snapshots in the register. Use a JSON array to retain multiple IDs without inventing a separator.

| Status | Meaning | Catalog IDs | Reason |
| --- | --- | --- | --- |
| `pending` | No imported decision | Empty array | JSON null |
| `match` | Operator selected one or more references | Original IDs in catalog order | Saved rationale |
| `unresolved` | Operator explicitly left the offer open | Empty array | Saved rationale |

Neither open state means confirmed absence. Do not overwrite HTML or result files. Failed validation must leave no partial output or replacement decision.

### M2 implementation sequence

1. **CSV and packet preparation, done.** Read and validate both inputs, build a versioned packet and test with synthetic data. Keep UI and export work separate.
2. **Operator review, done.** Generate the offline HTML with `prepare`, review the full catalog and verify individual JSON decisions through SQLite import. Preserve the existing demo.
3. **Batch export and acceptance, done.** Implement `export` and document verified commands. From a fresh checkout exercise a partial review, restart, completion and export against original synthetic files. Confirm all three states, mapped IDs, changed inputs, invalid stored payloads and output collision handling. Run the [offline tests](../../README.md#run-locally) and inspect the diff.

**Planning evidence.** At base `29a02bf` the demo uses a constant packet name and model names as catalog IDs. Real batches need input-specific keys and supplied IDs to prevent stale decisions and collisions. The register already keys decisions by packet and query. The form requires an inspected reference even for unresolved decisions, which is why this proposal requires a nonempty catalog. No supplier schema has been validated.

**Revision 11 checks.** Changed only this plan and [STATE](../STATE.md). Parsed the example CSV blocks and confirmed the expected suggestions with the existing projection and shortlist. Using a synthetic packet in a temporary SQLite register, the current importer accepted both actions, ignored identical retries and rejected changed rationales. The demo test and seven shortlist tests passed. Checked relative links, anchors and the diff.

### M2 CSV and packet preparation (revision 12)

**Implementation.** [build_packet(offers_path, catalog_path)](../../monitor_batch.py) reads each snapshot once, validates it and hashes the same bytes. It returns an in-memory packet with the same case structure as the demo. No output files are written. CSV errors count logical records from the header at 1. Python 3.12 accepts quotes inside unquoted fields even in strict mode, so the reader checks for these explicitly. It retains the standard CSV field size limit of 131,072 characters.

**Validation.** Both synthetic files match the approved examples. The first two offers suggest `R1` and the third has no suggestions. All three retain both references. Eight [batch tests](../../tests/test_monitor_batch.py) passed, including validation of a synthetic unresolved decision against the packet, invalid rows, changed bytes, distinct text IDs and a catalog of 31 records. The full offline suite passed all 113 tests. A separate round trip with 1,000 generated rows preserved all decoded cells across quoting modes, Unicode, embedded newlines and LF/CRLF inputs. Changing only line endings changed the packet version.

### M2 operator review (revision 13)

**Implementation.** Starting at `865fcc6`, connected [prepare](../../monitor_batch.py) and the [demo](../../operator_demo.py) to the [shared renderer](../../operator_review.py). Validation and rendering precede exclusive file creation. The [form](../../operator-review.template.html) uses explicit offer order, displays stable catalog IDs next to aliases, disables empty evidence cells and labels the full catalog when there are no suggestions. Batch download names use one-based positions. The saved JSON keeps original IDs. The form embeds the catalog and comparisons per offer, so use small local batches.

**Correction.** In an initial synthetic browser check JavaScript inferred a response time from `Ż5 ms` while the [importer](../../operator_decision_import.py) rejected that snapshot because of different Unicode word boundaries. The renderer now prepares comparisons in Python. Import independently recomputes them from the raw packet fields with the same function. The decision format and shortlist are unchanged.

**Validation.** All 116 Python tests passed, including three new [CLI and import tests](../../tests/test_monitor_batch.py). Playwright CLI blocked local file URLs, so a separate offline Playwright check used Chrome 159 directly on the generated files. Verified the example batch, demo and synthetic edge cases including numeric order, HTML-like IDs and values, full-catalog fallback, missing evidence, multiple matches, unresolved, reload and downloads. After the correction four original decisions across three packets matched the SQLite rows. Two retries returned `Already imported`. One conflicting replacement failed and left the original intact. No supplier data or quality evaluation was involved.

### M2 batch export and acceptance (revision 14)

**Outcome.** The [batch command](../../monitor_batch.py) now rebuilds the packet from both CSVs and reads only that packet from an existing SQLite register in read-only mode. It checks row keys and revalidates the stored decisions before creating a new UTF-8 file. The export keeps original IDs and rationales. Field evidence and comparison snapshots stay in SQLite. The [walkthrough](../../README.md#export-and-resume) uses separate filenames for partial and completed results.

**Acceptance.** Used a clean copy of tracked working files at base `d5b2c47` plus the new tests, without Git metadata, prior local data or a pre-existing register. In an offline Chrome 159 session, recorded synthetic decisions for `0002` then `0001`. Reimporting `0002` returned `Already imported`. The partial export listed `0001` matched to `screen-21`, `0002` unresolved and `0003` pending. Regenerated the form from the same inputs and verified byte equality. In a new browser session, used the pending ID to inspect a reference outside the empty shortlist and left `0003` unresolved. Verified all three final rows independently against the two CSVs, downloaded decisions and SQLite. Two final exports were byte-identical.

**Validation and limits.** All 120 offline Python tests passed, including four [export tests](../../tests/test_monitor_export.py) covering input changes, unrelated packets, invalid stored data, catalog order for multiple matches, absent registers and output collisions. Browser interaction was automated on fictional data. Restart uses the exported pending list and manual selection. No supplier quality, operator speed or automation claim follows from this check.

## M3 — Decide whether to enable automatic matching (blocked for release)

The supplier pilot still lacks a [paired offer batch and catalog](000-feasibility.md#supplier-pilot-file-search-revision-66). The release decision also needs agreed error and review costs (O05), permitted data and independent human reference verification. M1 and M2 can proceed without these.

With those inputs, agree the split and acceptance criteria before dependent work. Calibrate only on development products. Freeze a separate product-disjoint test with supported matches, verified absences, ambiguous offers and confusing variants. Keep F1-S sealed. Apply [D18](../EVALUATION.md#review-by-evaluation-purpose) and report [metrics](../EVALUATION.md#metrics) including retrieval recall, end-to-end errors, coverage, review load, runtime and cost with uncertainty. Measure operator time separately under uninterrupted conditions. Enable automation only if the agreed criteria are met. Otherwise retain review-only operation.

## Handoff

**M1 step 1 (revision 3).** The [offline loader](../../development_replay.py) takes explicit directory paths for R45 frozen requests, R46 results, R47 absence freeze, R48 reviewed absence, R49 results, R51 freeze and results, and R53 title predictions. It returns private targets by original request filename and attempts by condition and filename. Keep these mappings local. Two loads returned identical results. All 17 distinct queries retained their offer and ordered catalog after removing only the keyed target (15 to 14 letters). The strict requests changed only the system instruction. All 68 saved completions matched their grades and had unique response IDs. All 34 rule predictions matched the expected keys and catalog order.

Checked the published SHA-256 seals and independently reconciled all 255 archived judgments (17 same, 238 different) to the removals. The original present run had a local checksum index covering the grades and 17 responses. Its digest is first pinned here as `R46_INDEX`. There is no earlier published seal for that index. The target key agrees with R47 and R48, and R51 records the prior top-one outcomes. This corroborates the results but cannot independently authenticate the original response bytes at run time.

Four [synthetic checks](../../tests/test_development_replay.py) and all 73 offline tests passed at revision 3.

**M1 evaluator and synthetic example (revision 4).** The [evaluator](../../decision_simulation.py) accepts the two mappings from `load_frozen`. It requires paired attempts and an ordered removal of just the target. Missing attempts stop evaluation. An explicit `content=None` records a failed prompt attempt. An empty candidate array is an abstention. Any invalid entry invalidates the entire list. Each of these three recorded outcomes sends the offer to review. A valid nonempty list contributes only its first choice to simulated acceptance. The review-all control makes no predictions.

The [synthetic command](../../README.md#run-locally) uses invented outputs for three paired offers. The two conditions have separate denominators. Each prompt's `vs_rule` counts newly correct, lost correct and newly wrong first choices on the same queries. An abstention on a known absence counts as review, never as a correct acceptance. There is no live coverage estimate or release threshold.

All nine [simulator tests](../../tests/test_decision_simulation.py) and the full 82-test offline suite passed. Two CLI runs produced byte-identical JSON. Checked correct, wrong and review counts against expected outcomes for all eight rows. These checks cover software behavior only.

**M1 completion (revision 5).** Reverified all 17 paired offers and reproduced the published ranking and abstention counts before simulation. Two runs of the [historical command](../m1-decision-simulation.md#reproduction) produced identical JSON. A separate calculation joined R48 removal keys directly to saved completions and rule predictions. It confirmed the eight decision rows, paired changes and four timing summaries. Reviewed the separate fresh and competing-reference findings without pooling unresolved labels. The historical GPU and total local cost remain unknown.

All seven replay tests and the full 85-test offline suite passed. Checked all five report tables against the CLI output, verified its LF-normalized SHA-256, reviewed the diff and checked local links and anchors. The R46 provenance limitation recorded above still applies.

**Next action.** Keep the completed M2 workflow review-only. Before [M3](#m3--decide-whether-to-enable-automatic-matching-blocked-for-release), identify the paired supplier files and confirm permitted use, review costs and evaluation criteria with the owner. No further inference is scheduled. Keep F1-S sealed.

Revision 1 verified the [audit index](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132). Revision 2 added M1.1 after the owner confirmed the RTX 3090 upgrade. The local driver reported 24 GiB of VRAM. Checked the protocol against the saved configuration, reviewed the documentation diff and verified relative links, anchors and whitespace.
