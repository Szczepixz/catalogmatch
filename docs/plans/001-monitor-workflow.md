# Stage 001: evaluated monitor review workflow

- Revision: 5, 2026-12-23
- Status: M1 complete, M1.1 planned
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

**Status and question.** Planned after M1. Can [Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B) recover correct first choices lost by the strict 4B prompt without increasing wrong acceptances? Also check whether the original prompt makes fewer wrong suggestions on absent products while retaining present hits. Use the existing RTX 3090 for this single development experiment. The application and ordinary tests stay GPU-independent.

**Fixed comparison.** Use M1's verified 17 offers in both catalog conditions, with the [original](../data/f3-development-request.json) and [strict](../data/f3-exact-evidence-prompt.txt) instructions. Keep input fields, candidate letters and order, JSON validation against the available letters, temperature 0, seed 43, thinking off and the 80-token output cap identical. Change only the model alias in each request. Preserve the 4B configuration file. Use the same frozen request order for both models.

| Model | Development requests | Purpose |
| --- | ---: | --- |
| [Qwen3.5-27B Q4_K_M](https://huggingface.co/unsloth/Qwen3.5-27B-GGUF/blob/main/Qwen3.5-27B-Q4_K_M.gguf) | 17 × 2 conditions × 2 prompts = 68 | One attempt per case and prompt |
| Qwen3.5-4B Q4_K_M | Up to 68 additional requests | Optional replay on the same GPU for direct performance comparison |

**Run limits and checks.** The owner approved adding M1.1 to the plan. This revision schedules no download or inference. Before execution, confirm the local resource budget, model terms and exact artifacts. Pin hashes of weights, runtime, templates, settings and inputs. Verify that every rendered request fits the 2,048-token context with its output reserve. Check JSON output and memory with one synthetic warm-up per loaded model, outside the 136-request development ceiling. Run one model at a time, sequentially, with loopback only and verified outbound isolation. Keep private data local. No retries, paid calls, remote fallback, prompt tuning, other models or F1-S access.

**Report and stop.** Seal predictions before grading. Use the M1 evaluator and deterministic control. For each prompt and condition, report paired gains and losses against the saved 4B outputs, simulated errors, coverage, reviews, invalid outputs and failures. Report p50/p95 latency, throughput and peak observed VRAM with sampling interval, device, driver, runtime and GPU offload settings. Separate startup and warm-up. Compare speed only across matched runs on the 3090. Keep any replay differences separate from the historical results.

Record whether the larger model merits testing on fresh development products. These 17 exposed offers cannot establish a release threshold. If inputs, resources or isolation cannot be verified, record the limitation and skip the affected run. Move to M2 regardless of outcome, with no automatic acceptance or further model search.

## M2 — Complete the local batch workflow (draft, after M1.1 or a documented skip)

Use one documented CSV schema for offers and catalog entries, stable IDs and preserved raw fields. Reuse [shortlisting](../../title_review_shortlist.py), [review](../../operator_demo.py) with full-catalog fallback and [decision import](../../operator_decision_import.py). Deliver batch import, suggestions, explicit unresolved decisions, persistence and export. Keep real actions review-only until M3. Retain the existing demo. Obtain owner approval for public contract changes before implementation.

Exit when a fresh checkout can run the entire flow offline on synthetic data, including a close variant, a missing item and conflicting evidence. Verify invalid rows, repeated import, conflicting decisions, restart and export against the original inputs. Document the command and limitations. Defer API and deployment choices until this flow works.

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

**Next action.** Stop at M1. M1.1 remains a separate decision subject to its resource, artifact and isolation checks. No new inference, model download, F1-S access or operator workflow change occurred.

Revision 1 verified the [audit index](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132). Revision 2 added M1.1 after the owner confirmed the RTX 3090 upgrade. The local driver reported 24 GiB of VRAM. Checked the protocol against the saved configuration, reviewed the documentation diff and verified relative links, anchors and whitespace. Model fit, throughput and quality remain unmeasured on this GPU.
