# Stage 001: evaluated monitor review workflow

- Revision: 1, 2026-12-19
- Status: ready for M1
- Goal: process a batch against a supplied catalog, explain which offers require review and measure what would happen if suggestions were accepted.

## Direction

[Stage 000](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132) closed with incomplete quality evidence. Follow [D19](../DECISIONS.md) and the [evaluation contract](../EVALUATION.md). Keep the existing Python 3.12 offline demo, HTML review form and SQLite importer. No new framework, production dependency, hosted inference, infrastructure or model download is needed for M1. The owner authorized the audit, direction decision and planning. No new spend or external data processing is authorized.

Use one outcome and one evidence summary per milestone. Stop at each decision below. Reopen a data or algorithm question only if its answer could change the next decision.

## M1 — Compare decision outcomes offline (ready)

**Deliverable.** One reproducible offline report and a small tested evaluator. Use explicit input paths for private research files and synthetic examples for the public command. Keep labels separate from inference. Do not collect another batch or tune the methods.

1. Reuse the ALASKA Monitor development comparison. Pair the same 17 queries with the original 15 references and the 14 left after [reviewed removal](000-feasibility.md#f3-controlled-absence-review-reconciliation-revision-48). Verify the [request freeze](000-feasibility.md#f3-development-request-freeze-revision-45), target key, ordered candidates, [local Qwen outputs](000-feasibility.md#f3-paired-exact-evidence-prompt-experiment-revision-51) and [rule predictions](000-feasibility.md#deterministic-title-identifier-baseline-revision-53) by digest and request ID. Reject mismatched keys, duplicates or missing attempts. Report any unavailable evidence explicitly.
2. Compare the deterministic [title rule](../../title_identifier_baseline.py) with the original and strict prompts over identical candidate pools. Reproduce the [published ranking and abstention counts](../../README.md#what-happened-when-the-correct-product-was-missing) first. Then simulate accepting the first valid suggestion and sending empty, invalid or failed responses to review. Include a review-all control. This stress test writes no decisions and sets no release threshold.
3. Per condition report correct and wrong simulated acceptances, coverage, error among accepted, review volume, failures and false accepts on known absences. Give counts, denominators and undefined rates. Keep the two conditions paired and separate. The constructed mix cannot estimate live coverage. Report observed latency, throughput and cost where recorded, with hardware and timing boundaries. Separate model execution from cached replay. Mark missing measures unknown.
4. Count per-query gains, lost correct suggestions and extra wrong suggestions relative to the rule. Inspect the [fresh misses](000-feasibility.md#fresh-challenge-review-reconciliation-revision-55) and [competing references](000-feasibility.md#competing-reference-development-results-revision-59) separately. Do not pool incompatible catalogs, treat unresolved cases as negatives or present full-catalog scoring as retrieval performance. Keep the existing deterministic workflow for M2. Only propose a hybrid experiment if complementary errors suggest a specific benefit worth testing on fresh development products.

**Acceptance and stop.** Verify counts independently from the keyed attempts. Test a wrong first choice, controlled absence, abstention, malformed output, mismatched input and zero acceptances. Run the [offline tests](../../README.md#run-locally), repeat the report with identical inputs and inspect the diff. Publish aggregates and limitations only. Record one recommendation for M2. If historical inputs fail verification, keep the affected comparison unavailable and proceed with the synthetic review workflow. Do not substitute invented outputs or start a new source search.

## M2 — Complete the local batch workflow (draft, after M1)

Use one documented CSV schema for offers and catalog entries, stable IDs and preserved raw fields. Reuse [shortlisting](../../title_review_shortlist.py), [review](../../operator_demo.py) with full-catalog fallback and [decision import](../../operator_decision_import.py). Deliver batch import, suggestions, explicit unresolved decisions, persistence and export. Keep real actions review-only until M3. Retain the existing demo. Obtain owner approval for public contract changes before implementation.

Exit when a fresh checkout can run the entire flow offline on synthetic data, including a close variant, a missing item and conflicting evidence. Verify invalid rows, repeated import, conflicting decisions, restart and export against the original inputs. Document the command and limitations. Defer API and deployment choices until this flow works.

## M3 — Decide whether to enable automatic matching (blocked for release)

The supplier pilot still lacks a [paired offer batch and catalog](000-feasibility.md#supplier-pilot-file-search-revision-66). The release decision also needs agreed error and review costs (O05), permitted data and independent human reference verification. M1 and M2 can proceed without these.

With those inputs, agree the split and acceptance criteria before dependent work. Calibrate only on development products. Freeze a separate product-disjoint test with supported matches, verified absences, ambiguous offers and confusing variants. Keep F1-S sealed. Apply [D18](../EVALUATION.md#review-by-evaluation-purpose) and report [metrics](../EVALUATION.md#metrics) including retrieval recall, end-to-end errors, coverage, review load, runtime and cost with uncertainty. Measure operator time separately under uninterrupted conditions. Enable automation only if the agreed criteria are met. Otherwise retain review-only operation.

## Handoff

Start M1 with the paired input checks. At planning time the revision 51 request manifest and grading file and revision 53 freeze and prediction file matched their published hashes. Each output set contains 34 entries. Per-request reconciliation, policy simulation and implementation remain pending.

Planning checks covered the [audit index](000-feasibility.md#acer-part-audit-and-f4-decision-revision-132), local links and anchors, scoped diffs and whitespace. No application changes or new quality evaluation in this handoff.
