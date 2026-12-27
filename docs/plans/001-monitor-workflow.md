# Stage 001: evaluated monitor review workflow

- Revision: 25, 2026-12-26
- Status: M1, M1.1, M2, M2.1A–D, M2.2A–C, the decision validation fixes and M2.2B.1 complete. M3 blocked for release.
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

**Decisions and restart.** Reuse the [form](../../catalogmatch/templates/operator-review.template.html), `catalogmatch-decision-v1` and [SQLite importer](../../operator_decision_import.py). One download and import per reviewed offer. Require a rationale and evidence fields on both sides for each selected match or for the inspected reference when unresolved. Retain [multiple selections](000-feasibility.md#multiple-operator-selections-revision-61). Browser saves are local drafts until imported. An identical import for the same packet and offer is a no-op. Reject conflicting replacements. After restart the operator can regenerate the form from unchanged inputs and use a partial export to locate outstanding offers. Keep all generated artifacts private.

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

**Implementation.** Starting at `865fcc6`, connected [prepare](../../monitor_batch.py) and the [demo](../../operator_demo.py) to the [shared renderer](../../operator_review.py). Validation and rendering precede exclusive file creation. The [form](../../catalogmatch/templates/operator-review.template.html) uses explicit offer order, displays stable catalog IDs next to aliases, disables empty evidence cells and labels the full catalog when there are no suggestions. Batch download names use one-based positions. The saved JSON keeps original IDs. The form embeds the catalog and comparisons per offer, so use small local batches.

**Correction.** In an initial synthetic browser check JavaScript inferred a response time from `Ż5 ms` while the [importer](../../operator_decision_import.py) rejected that snapshot because of different Unicode word boundaries. The renderer now prepares comparisons in Python. Import independently recomputes them from the raw packet fields with the same function. The decision format and shortlist are unchanged.

**Validation.** All 116 Python tests passed, including three new [CLI and import tests](../../tests/test_monitor_batch.py). Playwright CLI blocked local file URLs, so a separate offline Playwright check used Chrome 159 directly on the generated files. Verified the example batch, demo and synthetic edge cases including numeric order, HTML-like IDs and values, full-catalog fallback, missing evidence, multiple matches, unresolved, reload and downloads. After the correction four original decisions across three packets matched the SQLite rows. Two retries returned `Already imported`. One conflicting replacement failed and left the original intact. No supplier data or quality evaluation was involved.

### M2 batch export and acceptance (revision 14)

**Outcome.** The [batch command](../../monitor_batch.py) now rebuilds the packet from both CSVs and reads only that packet from an existing SQLite register in read-only mode. It checks row keys and revalidates the stored decisions before creating a new UTF-8 file. The export keeps original IDs and rationales. Field evidence and comparison snapshots stay in SQLite. The [walkthrough](../../README.md#export-and-resume) uses separate filenames for partial and completed results.

**Acceptance.** Used a clean copy of tracked working files at base `d5b2c47` plus the new tests, without Git metadata, prior local data or a pre-existing register. In an offline Chrome 159 session, recorded synthetic decisions for `0002` then `0001`. Reimporting `0002` returned `Already imported`. The partial export listed `0001` matched to `screen-21`, `0002` unresolved and `0003` pending. Regenerated the form from the same inputs and verified byte equality. In a new browser session, used the pending ID to inspect a reference outside the empty shortlist and left `0003` unresolved. Verified all three final rows independently against the two CSVs, downloaded decisions and SQLite. Two final exports were byte-identical.

**Validation and limits.** All 120 offline Python tests passed, including four [export tests](../../tests/test_monitor_export.py) covering input changes, unrelated packets, invalid stored data, catalog order for multiple matches, absent registers and output collisions. Browser interaction was automated on fictional data. Restart uses the exported pending list and manual selection. No supplier quality, operator speed or automation claim follows from this check.

## M2.1 synthetic pilot (revision 15)

**Decision to inform.** Can the unchanged [M2 workflow](#m2-batch-contracts-revision-11) carry one 100-offer batch through review and restart against 200 catalog rows? Where does the shortlist omit a supported variant or suggest a misleading alternative? Use the findings to prioritize a concrete workflow fix or proceed to sourcing a permitted supplier batch. Revision 15 defined the simulation. The owner selected A through D in separate steps.

This is a deliberately constructed [development diagnostic](../EVALUATION.md#review-by-evaluation-purpose). Keep operator approval for every offer. Use local Python 3.12 and fictional monitors only. No supplier data, model calls, tuning, new dependencies, contract changes or F1-S access. Keep generated files separate from the demo and private. Publish the recipe, checks, aggregates and limitations.

### Case design

Build 50 families with four distinct sellable variants each. Add a fifth identity in 20 families to the construction inventory only. Remove those 20 identities in full, retaining close siblings in the **one shared catalog of 200**. Include sibling groups differing by one character, regional suffix, condition, quantity or explicit extras. Include a group of four sharing a title code with distinguishing evidence outside the title to probe the shortlist cap. Avoid duplicate equivalent catalog rows.

Generate **100 offers total** in one CSV. Supplier A uses terse titles and structured model and part fields. B uses reordered retail titles, punctuation, mixed case and unit formats. C uses sparse columns and free text with abbreviations and typos. Cross every scenario with every style. Record supplier and scenario in the construction ledger only. Assign one primary scenario per offer and record overlapping transformations as secondary tags only.

| Primary scenario | A | B | C | Total | Evidence group |
| --- | ---: | ---: | ---: | ---: | --- |
| Clean, complete identifiers | 4 | 4 | 4 | 12 | Supported |
| Case, spacing, punctuation or unit changes | 4 | 4 | 4 | 12 | Supported |
| Typo in incidental prose, intact identity | 4 | 4 | 4 | 12 | Supported |
| Incomplete title or missing specs, full identifier elsewhere | 4 | 4 | 4 | 12 | Supported |
| Close sibling, explicit distinguishing suffix or package | 4 | 4 | 4 | 12 | Supported |
| Removed complete model or regional variant | 4 | 4 | 4 | 12 | Absent |
| Removed explicit condition or bundle variant | 3 | 3 | 2 | 8 | Absent |
| Truncated suffix or ambiguous identifier typo | 2 | 2 | 2 | 6 | Insufficient |
| Shared identifier with conflicting resolution or refresh rate | 2 | 2 | 2 | 6 | Insufficient |
| Missing condition where siblings differ | 2 | 1 | 1 | 4 | Insufficient |
| Unclear extra accessory, pack count or coverage upgrade | 1 | 1 | 2 | 4 | Insufficient |
| **Total** | **34** | **33** | **33** | **100** | **60 supported, 20 absent, 20 insufficient** |

Use 80 distinct retained source variants for the supported and insufficient groups and one offer per removed identity. Include a supported offer with a blank title and complete structured evidence. For the four siblings sharing a title code, include an offer with that code and the distinguishing qualifier in prose. Include missing qualifiers with genuinely competing variants. Keep all offers eligible under [D15](../EVALUATION.md#offer-eligibility).

### M2.1A generate reproducible inputs

**First implementation slice.** Build only an offline generator, its focused checks and reproduction instructions. Use the [CSV layout](#m2-batch-contracts-revision-11) and [reader constraints](../../monitor_batch.py) without invoking packet preparation, which already computes suggestions. Write a new output directory with two CSVs, a separate construction ledger and a manifest. Stop before evidence review or scoring.

- Version the recipe, fictional vocabulary, transformation order and seed (43). Use stable iteration, deterministic shuffles for both files and independent opaque text IDs. Keep target links, scenario codes and expected actions out of product fields, IDs and row order. Fix UTF-8 without BOM, comma, standard CSV quoting and LF. Include leading-zero IDs, Unicode, quoted commas, quotes and multiline text.
- Record per offer the supplier, family, source identity, retained or removed status, transformations and original values. Record inventory membership, ID mappings, recipe and runtime versions, row counts, order and SHA-256 digests in the ledger or manifest. Keep variable run metadata such as timestamps outside reproducible bytes.
- Independently parse two clean generations and require byte equality, exact headers, valid IDs, nonblank evidence, preserved cells, the full matrix and all inventory joins. Check for leakage, collisions and surviving aliases of removed variants. Exercise rejection of broken joins, duplicate IDs and count drift. Run the [offline suite](../../README.md#run-locally) and inspect the diff. No changes to the matcher or application.

### M2.1A generation results (revision 16)

**Implementation.** At base `b01583f`, preserved the pending revision 15 documentation. Added the standalone [generator](../../monitor_pilot.py), [construction tests](../../tests/test_monitor_pilot.py) and [reproduction instructions](../../README.md#generate-the-synthetic-monitor-pilot). Updated this plan and [STATE](../STATE.md). The M2 application and CSV contract are unchanged.

**Recipe.** `synthetic-monitors-v1` fixes the vocabulary, source allocation and transformation order with a local random generator seeded at 43. The 50 families vary by model letter (15), region (15), condition (10) or package (10). The inventory holds 220 distinct combinations of model, condition and package. Withheld identities comprise six models, six regions, four conditions and four packages. All 50 families retain four catalog rows each.

The ledger links each offer to its original inventory record. A null `catalog_id` marks a withheld source. The generator applies scenario edits before supplier formatting to avoid repeating hidden qualifiers in another field. The recorded steps and resulting fields allow cell checks in CSV order. It draws 300 distinct eight-digit text IDs independently of product values and shuffles both tables. During review, a conflict-only refresh rate was replaced with alternatives from the ordinary catalog vocabulary to avoid a shortcut. Template patterns and shared families still limit realism.

**Checks.** With CPython 3.12.4, two clean CLI runs in separate processes produced four byte-identical files, including a repeat with `PYTHONHASHSEED=7`. Independently parsed both runs with the standard CSV reader and the M2 table reader. Verified every cell and ID in order, 19 catalog and 11 offer IDs with leading zeros, four blank titles with structured identifiers, 100 distinct source links (80 retained and 20 withheld), all 33 supplier/scenario cells and the manifest digests. The 34/33/33 supplier totals match revision 15.

| Private artifact | SHA-256 |
| --- | --- |
| `catalog.csv` | `0196e1ee63e444602f774a74f7ce6833699227fe19b8b8de4b06c0fdd00cad45` |
| `offers.csv` | `2b4e12f28233b3a4dd62850f697d6f272fec76e03a5034443cb80fee42ba2058` |
| `construction.json` | `797907439ddf2704e53553bcd9aa9359bf0df114f8a5361a2907bd751f62a8d2` |
| `manifest.json` | `ab8bfbfc8c071abd80e42008953b33c3ba1bb949d4ccb96cdc2f4161c2f993f6` |

All five focused tests and all 125 offline Python tests passed. Negative checks covered broken source links, duplicate IDs and identities, membership and count drift, altered offer fields and existing destinations. Reviewed the diff and local links. These hashes identify the construction run only. The 60/20/20 evidence groups remain design targets. No pilot packet, predictions, pair labels, answer key or evidence freeze yet.

### M2.1B validate evidence and freeze

Derive a separate answer key from the **visible CSV fields** under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1), without the ledger, suggestions or matcher helpers. Check all 200 references per offer. Use auditable family exclusions only where visible identifiers establish incompatibility. Inspect all plausible siblings, conflicts and possible aliases. Record the evidence fields and values, rationale, policy, origin, date and any AI assistance. Preserve pair judgments separately from offer outcomes.

| Evidence group | Required finding across the catalog | Scripted M2 action |
| --- | --- | --- |
| Supported | Exactly one `same_variant`, all others `different_variant` | `match` with that original catalog ID |
| Absent | All 200 pairs demonstrably different, then confirm complete removal against the ledger | `unresolved` |
| Insufficient | No supported match and at least one `insufficient_evidence` pair | `unresolved` |

Reconcile by original IDs only after the evidence pass. A retained source cannot justify filling a missing qualifier. A removed source alone cannot establish visible absence. Reject incomplete assessments, ambiguous exclusions, group drift or inconsistent keys. Correct the recipe and repeat A and B before prediction. Freeze both input hashes, ledger, answer key, matrix, protocol and code version together. Verify exact membership and hashes before each run. After exposure, preserve failures and version any correction as a new development run.

### M2.1B evidence freeze (revision 17)

**Scope and provenance.** At base `b01583f` with the pending M2.1A files preserved, the owner requested B only. Codex assessed both SHA-256-verified CSVs in a fresh context under [D15, D17 v1.1 and D18](../EVALUATION.md). Before exposure to the generator, its tests, case design or ledger, the AI recorded each offer's distinguishing evidence and any matching or conflicting sibling ID. A local script checked the readings, expanded the judgments and saved separate outcomes. No matcher, predictions, independent human review or final-test data informed the assessment.

**Visible evidence.** All 100 offers were eligible, with zero exclusions and zero uncertain eligibility cases. Of 20,000 pairs, 19,878 were different, 60 agreed and 62 were unresolved. Different manufacturers or three-digit model stems ruled out 19,600 pairs. The visible title, code and available part fields showed no cross-family aliases. Of the 400 individually identified siblings, 278 differed by full model (171), stated condition (55) or package (52).

| Visible uncertainty | Offers | Insufficient pairs | Basis |
| --- | ---: | ---: | --- |
| Missing region | 6 | 24 | Four suffixes fit each bare stem |
| Conflicting refresh | 6 | 6 | Same full code with conflicting Hz, three other codes excluded |
| Missing condition | 4 | 16 | Four explicit conditions remain possible |
| Unspecified contents | 4 | 16 | No stated choice of quantity or extras |

**Reconciliation.** The sealed offer findings were 60 unique matches, 20 all-different and 20 insufficient. After sealing, joined by original text IDs and checked the ledger against both ordered tables. All 220 inventory identities were distinct. Each all-different offer described a different fully withheld identity with no retained equivalent. All 60 supported IDs matched their sources, including four blank-title offers. Each of the 20 other retained sources remained among the unresolved pairs. No missing value was restored. All 33 [design cells](#case-design) agreed without changes. Supported/absent/insufficient totals were 20/7/7 for A, 20/7/6 for B and 20/6/7 for C.

**Freeze.** The [protocol](../data/monitor-pilot-review-v1.txt) defines source locators, evidence fields, exclusions and reasons. The first three files below were hashed before reconciliation. Their original bytes and the initial assessment script remain private. The [replay](../../monitor_pilot_freeze.py) encodes only the observed distinctions for the pinned CSVs. It must reproduce those three files byte for byte before reading construction data. This reproduces the recorded assessment without providing a second independent review.

| Private artifact | SHA-256 |
| --- | --- |
| `pairs.csv` | `bbc3604ba5e19ea88cf8e50484a8b82658b26f7c0f48ffe297975968260a6ea7` |
| `outcomes.csv` | `03d010fd134b79d4fb82023760e398ac6b4c8ec6bc4ae7260818c91000bb6f9f` |
| `protocol.txt` | `9e9c27c38422f0ce99ca354e7703d500fa6a1d4d8426843b5ee401215808e856` |
| `judgments.csv` | `e2af4096a19c8ca2b2e4a2f105f2f59f1f7d245c6d0f30324f654ca7b1a741ad` |
| `answer_key.csv` | `5c653286d0b42efd7c849071e5b11c574578c85bf46bf80f517c97781be43aa6` |
| `matrix.csv` | `54cee9954d3425410c86c21b467ecd6ba938e31ecddb86e803e3056d2e8bfda7` |
| `freeze.json` | `3f1b6a10fedae4b004d2d677c52ace705606d22dc96caab214e8b3db909f4ebc` |

The original private checksum index covering the first three files and the initial script has SHA-256 `372ff491e1b405304a1e33cc0db3adcc030d64cadd526298ec94aa53b7c8d066`. The replay needs no private notes or script.

The manifest binds the four [revision 16 inputs](#m21a-generation-results-revision-16), six evidence files and LF-normalized source hashes for the generator, replay and evaluation contract. The input and evidence digests cover exact bytes. Keep the seven freeze files together. Use [the published verification command](../../README.md#verify-the-synthetic-pilot-key) before every run. Reject drift even if a local manifest was regenerated. Join `judgments.csv` by both original IDs and `answer_key.csv` by offer ID. Only the 60 scripted `match` rows have a catalog ID. The 40 `unresolved` rows preserve the two distinct reasons through `group`.

**Checks and limits.** With CPython 3.12.4 a clean CLI replay reproduced all 11 private files byte for byte. A separate check compared every expanded reason and label with the compact record and verified all offer and catalog ID combinations, hashes and matrix cells. All five [focused tests](../../tests/test_monitor_pilot_freeze.py) and all 130 offline tests passed. Negative checks included changed inputs, missing or extra files, changed labels, a rewritten key and manifest, and destination reuse. Reviewed the changes and local links. No recipe correction, pilot packet, suggestions, matching model calls or F1-S access. This establishes synthetic development expectations only. Steps C and D remain pending.

### M2.1C measure the frozen shortlist

Run [build_packet](../../monitor_batch.py) on the two CSVs alone. Save and hash the packet version and actual suggestions mapped to original IDs for all 100 offers before joining the key. Require exact offer and catalog membership and unique, valid IDs within each list. The [rule](../../title_review_shortlist.py) returns an unranked set of up to three. No usable title code, no qualifying row and more than three qualifiers all give empty lists. Distinguish those causes where verified. The full catalog remains accessible.

- Report input and eligible counts, exclusions and uncertain eligibility. Report shortlist sizes 0–3 and total suggested pairs per 100 offers. Count supported targets included / 60 and missed / 60, separating empty lists from nonempty misses. Report supported pairs / all suggested pairs with different and insufficient pairs counted separately.
- Report offers with any suggestion separately for controlled absences / 20 and insufficient evidence / 20. Inspect misses and misleading suggestions against the frozen evidence. Give counts and actual denominators overall, by supplier and by primary scenario. Mark zero denominators undefined. Do not rank the first displayed row or credit full-catalog access as a shortlist hit.
- By policy, 100/100 require review and 0/100 are automatically accepted. Error among automatic acceptances is undefined. No shortlist result establishes absence or authorizes acceptance.

### M2.1C shortlist results (revision 18)

**Outcome.** The [pilot report](../m21-synthetic-pilot.md) records all denominators, supplier and scenario results, error analysis and artifact hashes. The unchanged shortlist included 22/60 supported variants. The 38 misses all had empty lists. Four qualifying siblings accounted for 18 misses, missing title codes for 12 and part-number formatting conflicts for eight. No controlled absence had a suggestion (0/20). Six insufficient cases (6/20) each showed one reference despite a refresh conflict. Keep operator approval for every case.

**Execution.** At base `b01583f`, preserved the pending A and B files. Added the offline [evaluator](../../monitor_pilot_shortlist.py), [tests](../../tests/test_monitor_pilot_shortlist.py) and shared pilot report. Updated the [commands](../../README.md#measure-the-synthetic-shortlist), plan and [STATE](../STATE.md). Verified revision 17 before prediction and again before scoring. Sealed all lists with original IDs and packet version before joining evidence. No changes to application code, rules, key or evaluation criteria.

**Checks.** With CPython 3.12.4 both runs produced five byte-identical files. Separately reconciled all 100 lists, causes and 15 aggregate rows. Inspected every supported miss and each insufficient suggestion. All five focused tests and all 135 offline tests passed. Checked drift rejection, invalid aliases and lists, nonempty misses, undefined rates, local links and the diff. The key remains AI-assisted synthetic development evidence. No browser rehearsal, model calls or F1-S access. Extend the same report after D.

### M2.1D rehearse review, restart and export

Use the [offline walkthrough](../../README.md#review-a-csv-batch-offline) with a fresh register. The [renderer](../../operator_review.py) embeds the catalog and 20,000 pair comparisons across 100 cases. The [importer](../../operator_decision_import.py) reparses the entire HTML for each decision. Capacity at this size is unknown.

1. Prepare one full packet. Verify original order, alias mapping, agreement with C and access to all 200 references. Probe first, middle and last offers in the [form](../../catalogmatch/templates/operator-review.template.html). Also exercise the supported blank-title case outside suggestions and an unresolved inspection wherever they occur. Check raw fields, condition and response-time comparisons, draft save, download and import before scaling up. Follow step 2 for these imports and count them toward the batch.
2. Script the frozen actions through the browser with cited nonempty fields on both sides, an inspected reference and a rationale. Use one `catalogmatch-decision-v1` download and normal import per offer. Check an identical retry and a rejected conflicting replacement. After 50 distinct imports including both actions, require 50 pending rows in a partial export. Regenerate from identical CSVs, restart without browser drafts and resume from pending IDs.
3. Reconcile downloads, SQLite keys, evidence and comparison snapshots with both inputs. Require two byte-identical `catalogmatch-results-v1` exports to new paths, 100 ordered unique rows, 60 exact single-ID matches, 40 unresolved with empty arrays, zero pending and preserved rationales. Confirm changed bytes cannot reuse decisions. Never write directly to SQLite to complete the run.
4. Record machine and software versions, HTML size, preparation, load and export times, per-import p50/p95, completed steps, failures and retries. Separate browser automation from processing time. Stop on resource or browser failure, lost evidence, packet mismatch or inconsistent state. Preserve the failing step and actual counts. Smaller packets may isolate a bottleneck but cannot pass the single-batch check.

**Completion and limits.** Repeat the frozen shortlist and independently reconcile aggregates, inspect the diff and record one report with reproduction steps, failures and a recommended next action. Require A–D integrity and replay checks for completion. A failed gate leaves the pilot incomplete. Poor shortlist results are findings to report, with no minimum hit rate. Scripted agreement checks data transport only. Shared families and designed frequencies preclude estimates of supplier quality, production error, human effort or savings. M3 stays blocked regardless of outcome.

### M2.1D rehearsal results (revision 19)

**Outcome.** The [single pilot report](../m21-synthetic-pilot.md#operator-rehearsal) records two complete single-batch rehearsals, timings, hashes, limitations and the recommendation. Both checked all 100 downloads against a fresh register. Each restarted with 50 pending IDs and no browser drafts. Each final export preserved 60 exact single-ID matches and 40 unresolved rationales, in source order, with no pending rows. The changed CSV copy could not reuse the register. These are scripted transport checks. The measured shortlist result remains 22/60.

**Scope.** At base `b01583f`, preserved the pending A–C work. Added a [Python driver](../../monitor_pilot_rehearsal.py), [Node.js browser worker](../../monitor-pilot-browser.cjs) and [offline checks](../../tests/test_monitor_pilot_rehearsal.py). Updated the [walkthrough](../../README.md#rehearse-the-synthetic-batch-in-chromium), report, plan and [STATE](../STATE.md). Used existing local Playwright and Chromium. No application, dependency, contract, key or matching changes. No model calls, supplier data or F1-S access.

**Validation.** Rechecked the freeze and replayed all five shortlist files. Separately reconciled 15 aggregate rows. The first preparation attempt stopped on a driver field-name error before any form or import. Preserved that attempt, corrected the mapping and used new output directories. Both complete runs passed the six initial probes, retry and rejection controls, restart, read-only register audit and deterministic exports. The repeat kept Chromium diagnostics private. Three focused and all 138 offline tests passed. Checked local links, report values and the diff.

## M2.2 explain shortlists and compare variants (revision 20)

**Goal.** An operator should be able to tell why the batch form shows no suggestions, inspect the relevant differences without stepping through unrelated catalog rows and make an explicit decision using the original evidence. Implement one selected slice at a time.

**Evidence and scope.** The [pilot](../m21-synthetic-pilot.md#why-the-shortlist-was-empty) had 72 empty lists, including all 38 supported misses. The original form gave all 72 the same message. The largest group comprised 34 offers with four qualifying references. Only 18 had a supported target, distinguished by package or quantity in ten cases and condition in eight. Eight others were controlled absences and eight lacked sufficient evidence. Increasing the cap would expose alternatives for all 16 of those offers too. Keep the cap at three and let the operator explicitly open a separate comparison.

Preserve the [M2 contracts](#m2-batch-contracts-revision-11), [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1) and approval for every offer. Keep the CSVs, packet identity, title and identifier rules, unranked suggestion lists, full catalog, decision evidence, comparison snapshots, SQLite keys and export semantics unchanged. No new retrieval, identifier normalization, specification parser, ranking, model, infrastructure or dependency. Keep the non-batch demo working. Stop and discuss any required public contract, identity or evaluation change before proceeding.

### M2.2A explain each shortlist outcome

**Status: complete.** The batch form gives a concise explanation and a next step in English as of [M2.2B.1](#m22b1-english-operator-interface-revision-24). Use the first applicable row below. Counts are regression expectations from this pilot, never application constants.

| State | Condition in rule order | Operator guidance | Pilot |
| --- | --- | --- | ---: |
| `no_code` | No usable code in the offer title | Check the model, part number and description, then browse the full catalog | 12 |
| `no_title_match` | Offer codes exist, no catalog title has the same code set | Check the complete code and regional suffix. Catalog membership remains unknown | 18 |
| `identifier_conflict` | Equal title codes exist, all such rows fail comparable identifier checks | Show how many rows were excluded and which identifier fields disagreed. Check spelling and separators against raw values | 8 |
| `overflow` | More than three rows remain after identifier checks | Show the actual qualifying count and limit. Explain why the list is empty and direct the operator to compare condition and package | 34 |
| Suggestions available | One to three rows remain | Show the count and remind the operator to check specifications, condition and contents before deciding | 28 |

Use one Python pass over projected records for suggestions and their explanation in [the title rule](../../title_review_shortlist.py). Preserve the list-returning `suggest_for_review` API for existing callers. Reuse [title token and conflict checks](../../title_identifier_baseline.py), including their treatment of missing or ambiguous fields. Count equal title sets separately from surviving rows. For example, four title matches with one veto yield three suggestions. Keep [the pilot audit](../../monitor_pilot_shortlist.py) independent of the application. Never read its output, the key, ledger, family codes or labels to drive the UI.

Pass only the needed display data from [batch preparation](../../monitor_batch.py) to the [renderer](../../operator_review.py). Use counts, field names and surviving aliases in catalog order. Keep this optional context out of persisted decisions and the existing `comparisons` object. Use the existing generic message if context is absent. Never infer absence, a data error or a confirmed match. A formatting difference can trigger a veto even when two codes identify the same item.

**Acceptance.** Add offline fixtures with explicit expected reasons, counts and original suggestion order. Cover blank and code-free titles, multiple codes, unequal suffixes, missing identifiers, full and partial vetoes, punctuation differences, one through three survivors, four and more than four. Check the rendered messages on offer switches, the fallback and the legacy demo. Use [batch tests](../../tests/test_monitor_batch.py) and [demo tests](../../tests/test_operator_demo.py) first. Reproduce the [sealed shortlist](../../README.md#measure-the-synthetic-shortlist) before moving to B.

### M2.2A explanation results (revision 21)

**Implementation.** At base `b01583f`, preserved the pending pilot work. The [title rule](../../title_review_shortlist.py) computes the list and its context in one pass. The [identifier check](../../title_identifier_baseline.py) exposes every conflicting field and retains its Boolean API. Existing callers of `suggest_for_review` still receive a list. [Batch preparation](../../monitor_batch.py) adds optional `shortlist_context` to each case. It contains `empty_reason` (null when suggestions exist), `title_match_count` before vetoes, the union of `conflict_fields`, surviving aliases in `qualified` and the `limit`. The [form](../../catalogmatch/templates/operator-review.template.html) uses this context for display only. Earlier packets retain the generic fallback. Updated the [walkthrough](../../README.md#understand-an-empty-shortlist), this plan and [STATE](../STATE.md).

**Pilot check.** Verified the [freeze](../../README.md#verify-the-synthetic-pilot-key) and repeated the [shortlist measurement](../../README.md#measure-the-synthetic-shortlist). All five files matched the [sealed M2.1C run](../m21-synthetic-pilot.md#reproduction-and-integrity) byte for byte. The result remains 22/60 supported hits. The generated HTML grew from 9,872,024 to 9,886,656 bytes. After excluding the new context, the entire embedded packet equaled the M2.1D packet, including its version, all 100 lists and 20,000 pair comparisons.

**Browser check.** In offline Chromium 153.0.8010.12 with Playwright 1.62.1, captured visible messages and suggestion aliases for all 100 offers before comparing them by original ID with the audit. All counts and guidance agreed with the table above. Each selector retained 200 references. The eight identifier conflicts concerned part numbers. Four excluded one row and four excluded four rows. Verified all qualifying aliases in order, including 136 across the 34 overflows. Six conflicting singletons retained the normal reminder to check specifications.

**Controls and limits.** Added [offline fixtures](../../tests/test_monitor_batch.py) for title sets, suffixes, comparable and ambiguous identifiers, partial vetoes, ordering and the cap. A browser check covered 16 additional cases, including larger counts, multi-field conflicts and both fallback messages. Checked all three legacy demo offers, the message at 390 px, switching offers and restoring a saved draft. A downloaded unresolved decision contained the original snapshots and no display context. The normal importer accepted it. All 141 offline tests passed. Checked local links and the diff. The comparison view and full post-change restart rehearsal remain pending. No new quality or usability claim follows from these checks.

### Decision validation and offline CI (revision 22)

**Scope and fixes.** The owner requested two validation fixes, regression tests, GitHub Actions and a clearer [README](../../README.md). Reproduced both failures at `2ff92a8`. The [importer](../../operator_decision_import.py) checked field names but accepted blank values. It also accepted a JSON `NaN` that blocked [export](../../monitor_batch.py). Both paths now check each cited value and reject duplicate keys, non-finite constants and float overflow. Empty drafts for unselected references remain valid. No migration of existing registers or change to packet identity, matching or decision formats.

**Checks.** The [regression tests](../../tests/test_monitor_export.py) reproduced both failures before the fixes. All 144 Python tests passed on Windows with CPython 3.12.4, including a clean copy with LF line endings and no private files. Verified the demo, simulator, CSV walkthrough, invalid imports, retries and both exports. The [README](../../README.md#try-the-offline-demo) now uses separate demo and batch paths. Checked Markdown rendering, relative links and the diff.

**Browser replay.** Reproduced the [synthetic shortlist](../m21-synthetic-pilot.md#reproduction-and-integrity) and the [published export digests](../m21-synthetic-pilot.md#rehearsal-artifacts) with Playwright 1.62.1 and Chrome 159.0.8154.113. The script imported 100 decisions, restarted with 50 pending and produced identical final exports. All four shortlist report digests matched. The result remains 22/60 supported targets. No new model run or quality estimate.

**CI.** On pushes and pull requests, the [workflow](../../.github/workflows/ci.yml) runs offline tests and [Ruff](../../ruff.toml) on Linux with Python 3.12. Pinned [checkout](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) and [setup-python](https://github.com/actions/setup-python/commit/6d4fd22b20465ccc0f7354476588e8df7c9ca0e0). Ruff 0.17.0 reported 87 diagnostics with its defaults, including 36 import-order findings. The initial CI scope covers E4, E7, E9 and F across all Python files. Those checks and actionlint 1.7.12 passed locally. [Hosted CI](https://github.com/Szczepixz/catalogmatch/actions/runs/51960263402) passed for `509321d` before M2.2B.

### M2.2B compare variants without making a decision

**Status: complete.** Add a collapsible, read-only comparison next to the explanation. For overflow, show the offer and **all** surviving catalog rows in original order on demand. Keep these rows separate from suggestions. For one to three suggestions, allow the same view for those rows. For every state, keep the full selector and the currently inspected reference available. If inspection moves outside the group, show the inspected row separately without duplicating it or silently expanding the group. With no group, compare only the offer and the manually inspected reference.

- Identify each reference by alias and original text ID. Put condition and explicit quantity or accessories in easy view. The CSV has no dedicated package or refresh field. Show the original description and title alongside manufacturer, full model, part number, condition and response time. Keep line breaks, units, suffixes and source field names. Mark missing values explicitly. Do not assign a package, read a missing condition from the other side or equate differing text with incompatible identities.
- Make raw specifications easy to inspect even for a single suggestion. All [six conflicting singleton cases](../m21-synthetic-pilot.md#misleading-suggestions) need both stated refresh rates visible in context. Keep Hz distinct from response time in ms. A neutral reminder is sufficient. Do not claim automatic conflict detection.
- Build the view from the current case on demand. Avoid another copy of the catalog or 20,000 pair snapshots. Render untrusted values as text. Use keyboard-accessible controls, visible focus, labeled rows and a layout that keeps long values readable on narrow screens. Do not rely on color alone.
- Opening or closing the comparison must leave inspection, match selections, citations, rationale and unresolved state intact. An explicit inspect action uses the existing reference-change path, including draft capture. Only the decision controls select a match. Keep multi-select and clear any transient comparison state on offer change. Preserve saved drafts and allow an unresolved decision after inspection.

**Acceptance.** Exercise all four empty states and nonempty lists in a browser. Include four-row examples with a supported package, a supported condition, a removed identity and an ambiguous qualifier. In a mixed fixture, show only the qualifying rows in the group and keep every rejected row reachable through the catalog. Test larger groups, duplicate-looking rows with distinct IDs, blank titles, multiline and hostile text, navigation outside the group, keyboard use, narrow screens and draft restoration. Check that the view adds no evidence selections or download fields.

### M2.2B comparison results (revision 23)

**Implementation.** The [batch form](../../catalogmatch/templates/operator-review.template.html) builds the table only when expanded. It reads `shortlist_context.qualified` in order, falling back to suggestions for older packets. The offer stays visible while references scroll. An inspected reference outside the group gets a separate column. Inspection uses the same draft capture as the catalog selector. The [walkthrough](../../README.md#review-a-csv-batch-offline) illustrates the distinction between inspection and selection. No Python, packet, suggestion, snapshot or storage changes.

**Regression checks.** All 144 Python tests and Ruff 0.17.0 passed locally. The separate [Playwright check](../../tests/operator-variants.cjs) passed offline in Chromium 153.0.8010.12 and Chrome 159.0.8154.113 using Node.js 24.19.0 and Playwright 1.62.1. It covered the four empty states, one to five qualifying rows, vetoes, duplicate-looking records, hostile text, draft restoration and explicit decisions. The importer accepted both the multi-match and unresolved downloads. The sample and demo packets matched the originals at `509321d`. Repeating the sample `0002` inspection with and without the new view gave byte-identical decision JSON.

**Targeted pilot check.** Used only [synthetic input](../../monitor_pilot.py) positions 45, 49, 26, 8, 36, 41, 59, 63, 68, 92, 23, 25 and 13 with all 200 catalog rows. Checked selector order, aliases, IDs and all seven displayed fields against the CSVs. The six four-row groups covered package, condition, removed identity, uncertain package, quantity and missing condition. All six conflicting singletons kept both refresh rates in context. The blank title allowed manual comparison.

**Corrections and limits.** A long ID obscured the values at 390 px. Tab left a focused button partly clipped at 681 px. The form now unpins tall headers and reveals the focused column. Checked keyboard navigation at seven widths from 320 to 1360 px, a separate 200-reference group, both legacy messages, an older saved draft and all three demo cases. Repeated the browser test in a clean copy without private files. Checked local links and the diff. Human usability remains unmeasured. The full frozen replay belongs to C.

### M2.2B.1 English operator interface (revision 24)

**Complete.** The owner selected English for the product. The shared [form](../../catalogmatch/templates/operator-review.template.html) now uses English for both modes, including accessibility labels, counts, validation and local storage messages. The [README](../../README.md) shows the saved open-box demo and a four-package comparison from synthetic offer `08215558`. The [rehearsal driver](../../monitor_pilot_rehearsal.py) and [browser worker](../../monitor-pilot-browser.cjs) expect English labels. The [M2.1D source digests](../m21-synthetic-pilot.md#rehearsal-artifacts) identify the earlier drivers, verified at `509321d`.

**Checks.** All 145 offline Python tests, including the [selector checks](../../tests/test_monitor_pilot_rehearsal.py), and Ruff 0.17.0 passed. The [Playwright regression](../../tests/operator-variants.cjs) passed with a Polish browser locale in Chromium 153 and Chrome 159. A two-offer rehearsal checked suggested and manual references through SQLite import. Each embedded packet matched its pre-translation version for the demo, sample batch and 13-offer subset. Demo and batch downloads with a multiline Polish rationale matched the earlier JSON byte for byte. Checked legacy drafts, failure messages, the diff, local links and both screenshots in a local README preview. The full frozen replay remains pending.

### M2.2C verify the form and decide what to keep

**Scope.** Use [D18 development diagnostics](../EVALUATION.md#review-by-evaluation-purpose). Reproduce the [frozen key](../../README.md#verify-the-synthetic-pilot-key) and M2.1C baseline in private directories. In a separate read-only browser pass, record the displayed state, counts and ordered comparison IDs for each offer before joining the audit. Keep the [scripted decisions](../../monitor_pilot_rehearsal.py) separate from that pass and retain the [existing browser checks](../../monitor-pilot-browser.cjs). Record the following separately in the active plan.

1. **Explanation fidelity.** Verify every reason and count by original offer ID against the sealed audit, including all 72 empty and 28 nonempty lists. Require identical catalog membership, aliases, packet version and suggestion digest. The reference result remains 22/60 hits. Access to a comparison row earns no retrieval credit.
2. **Comparison coverage.** For all 34 overflow offers check exact membership and order of all 136 rows against the qualifying aliases mapped to original IDs. Check the 18 supported targets and the 8 absent and 8 insufficient controls separately. Confirm all six conflicting singletons show the original values. Record failures by cause and count, including any incorrect preselection or lost draft.
3. **Transport regression.** Run the [offline suite](../../README.md#run-locally) and [full browser rehearsal](../../README.md#rehearse-the-synthetic-batch-in-chromium) with a fresh register. Require a restart with 50 pending, the same retry and rejection controls, preserved evidence and the [M2.1D partial and final export hashes](../m21-synthetic-pilot.md#rehearsal-artifacts). Expect the revised HTML to have a new hash. Require identical regeneration within the new version and report size, load and import timings alongside the baseline. Preserve failures and stop on mismatches.

Accept the UI only after the functional and integrity checks pass. Record unresolved usability questions. Scripted checks cannot establish operator comprehension, speed or accuracy. A later human comparison would need its own tasks, participants and measures. No human study, supplier data, paid calls or F1-S access are in scope.

**Planning checks.** At base `b01583f`, preserved the pending M2.1 files. Inspected the rule, batch pipeline, form, tests and rehearsal. Verified the existing M2.1C manifest and referenced hashes, then recounted all 100 audit rows and checked them against the saved suggestions. Updated only this plan and [STATE](../STATE.md). Checked local links and the documentation diff. No application changes, new predictions, browser run or tests in revision 20.

### M2.2C execution (revision 25)

**Complete at base `4fdfa65`.** Keep the English explanations and on-demand comparison for further development. The [report](../m22-form-verification.md) records the measurements, hashes, controls and limits. Both private A–C replays reproduced all 16 files. Added a [DOM capture](../../monitor-pilot-form.cjs), [verifier](../../monitor_pilot_form.py), [offline tests](../../tests/test_monitor_pilot_form.py) and [commands](../../README.md#verify-the-english-form-in-chromium). No application, contract, key, retrieval or dependency changes.

- **Explanation fidelity passed.** Recorded all 100 offers before joining the audit. Verified 12 missing codes, 18 unequal title sets, eight part-number veto cases, 34 overflows and 28 singletons. All 200 options per offer, aliases, packet version and the reconstructed suggestion digest agreed. Still 22/60 hits. Independently reconciled all 15 metric rows.
- **Comparison coverage passed.** All seven fields and the order of 136/136 qualifying references agreed across 18 supported, eight absent and eight insufficient cases. Zero display mismatches, unintended selections or lost drafts. All six refresh conflicts were visible. A [historical prose error](../m21-synthetic-pilot.md#misleading-suggestions) gave 3/2/1 instead of 4/1/1. Confirmed the correction against both CSVs and frozen judgments, added a [regression test](../../tests/test_monitor_pilot_freeze.py) and repeated the checks.
- **Transport regression passed.** Two Chromium rehearsals preserved 100/100 downloads each, citations, snapshots and rationales. Both passed retry, rejection, restart and changed-input controls. The 30/20/50 and 60/40/0 exports matched M2.1D. Regeneration was byte-identical. The form grew 0.23%. Import p50 rose to 263.3 ms. An 80-import control traced the difference to the importer version across both forms. Keep strict validation.

**Validation.** The 145 starting tests and 150 final tests passed with CPython 3.12.4. Ruff 0.17.0 passed. The variant fixtures and full DOM checks passed in Chromium 153 and Chrome 159. A clean copy reproduced the observations and rejected output reuse. A deliberately altered observation produced all three expected diagnostics. Checked the diff, report timings, digests and relative links.

**Limits.** The operator still approves every offer. Whether people notice conflicts, find the comparison or review more accurately or quickly is unknown. No human study, supplier data, model calls or F1-S access.

## M3 — Decide whether to enable automatic matching (blocked for release)

The supplier pilot still lacks a [paired offer batch and catalog](000-feasibility.md#supplier-pilot-file-search-revision-66). The release decision also needs agreed error and review costs (O05), permitted data and independent human reference verification. The synthetic pilot cannot supply these prerequisites.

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

Revision 1 verified the [audit index](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132). Revision 2 added M1.1 after the owner confirmed the RTX 3090 upgrade. The local driver reported 24 GiB of VRAM. Checked the protocol against the saved configuration, reviewed the documentation diff and verified relative links, anchors and whitespace.

**Revision 15 planning checks.** At base `b01583f` the working tree was clean. Changed only this plan and [STATE](../STATE.md). Inspected M2 packet creation, shortlist, form, import and export. Reconciled all 11 scenario rows, supplier totals and evidence groups. Checked local links, anchors, whitespace and the documentation diff. No pilot implementation, data generation, tests or experiments.

**Next action.** Scope architecture and dependency management as a separate task before FastAPI integration. Preserve the [verified offline behavior](../m22-form-verification.md) as a regression reference. Keep F1-S sealed.
