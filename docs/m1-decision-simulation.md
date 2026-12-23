# M1 offline decision simulation

**Keep the deterministic shortlist, full-catalog fallback and operator approval for M2.** On the 17 development offers, the original prompt recovered two correct suggestions the title rule missed. With the target removed, that prompt would have accepted 14 wrong products. The strict prompt avoided those errors but sent eight present offers to review. Neither experiment establishes a safe acceptance threshold.

## Scope and ranking check

Each of the same 17 ALASKA Monitor offers was scored twice against the entire supplied catalog. The first condition contained 15 references. The second removed only the keyed target and kept the other 14 letters in order. These are paired conditions across 15 distinct targets. They cannot estimate the prevalence of absent products, live coverage or retrieval recall.

The development key includes AI-assisted annotations. [Independent review of the removals](plans/000-feasibility.md#f3-controlled-absence-review-reconciliation-revision-48) supported 17 memberships and 238 retained separations. Most separations were easy to judge from titles. The [rule](plans/000-feasibility.md#deterministic-title-identifier-baseline-revision-53) and [strict instruction](plans/000-feasibility.md#f3-paired-exact-evidence-prompt-experiment-revision-51) were developed after exposure to these offers.

Recounting the keyed attempts reproduced the published results before simulation. Each column has 17 offers. The rule returns at most one candidate.

| Saved method | Present first | Present top three | Present empty | Absent empty |
| --- | ---: | ---: | ---: | ---: |
| Title identifier rule | 15 | 15 | 2 | 17 |
| Qwen3.5-4B original | 17 | 17 | 0 | 3 |
| Qwen3.5-4B strict | 9 | 9 | 8 | 17 |

The separate [Jaccard ranking](plans/000-feasibility.md#f3-local-development-comparison-results-revision-46) also reproduced 9/17 first and 16/17 in the top three from the saved ranks. It has no paired absence policy and is excluded from the simulation.

## Simulated decisions

Accept the first choice only if the entire response is valid. Send an empty list, invalid output or failed attempt to review. All three methods had zero invalid outputs and zero failures in each condition (0/17 each). Thus every method review here came from an empty list. The review-all control makes no prediction. No decisions were written.

### Target present

| Policy | Correct | Wrong | Accepted / offers | Wrong / accepted | Reviews / offers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rule | 15 | 0 | 15/17 (88.2%) | 0/15 (0%) | 2/17 (11.8%) |
| Original | 17 | 0 | 17/17 (100%) | 0/17 (0%) | 0/17 (0%) |
| Strict | 9 | 0 | 9/17 (52.9%) | 0/9 (0%) | 8/17 (47.1%) |
| Review all | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 (100%) |

### Target removed

Every acceptance is false, so coverage equals the false acceptance rate over known absences. A correct empty list still requires human review.

| Policy | Correct | Wrong | False accepts / offers | Wrong / accepted | Reviews / offers |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rule | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 (100%) |
| Original | 0 | 14 | 14/17 (82.4%) | 14/14 (100%) | 3/17 (17.6%) |
| Strict | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 (100%) |
| Review all | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 (100%) |

### Changes against the rule

Counts refer to transitions on the same offer. An extra wrong choice means a wrong acceptance where the rule had none.

| Condition | Prompt | Gained correct | Lost correct | Extra wrong |
| --- | --- | ---: | ---: | ---: |
| Present (17) | Original | 2 | 0 | 0 |
| Present (17) | Strict | 1 | 7 | 0 |
| Removed (17) | Original | 0 | 0 | 14 |
| Removed (17) | Strict | 0 | 0 | 0 |

The rule abstained twice because a measurement appeared among the extracted identifiers on one side. The strict prompt recovered one of those two cases. Both methods found the other eight strict hits. This single complementary hit on exposed products is too little evidence to add a model fallback. The original prompt would also face all 17 absences if used after a rule abstention. [Thirteen of its 14 wrong first choices](plans/000-feasibility.md#f3-controlled-absence-error-analysis-revision-50) shared the offer manufacturer.

## Separate challenges

These observations use earlier reconciliations with different catalogs. They contribute no cases to the tables above.

- **[Fresh products](plans/000-feasibility.md#fresh-challenge-review-reconciliation-revision-55).** The unique rule missed both confirmed present cases (0/2). One had two confirmed equivalents, the other conflicting extracted identifiers. The [manual shortlist](plans/000-feasibility.md#manual-title-shortlist-comparison-revision-57) surfaced both equivalents on the first case (1/2 hit lists). Two full catalogs remained ungraded. Only one removal was verified and both methods abstained (1/1). Three removals were unavailable. [Five disputed pairs](plans/000-feasibility.md#fresh-challenge-adjudication-intake-revision-56) remained unresolved.
- **[Competing references](plans/000-feasibility.md#competing-reference-development-results-revision-59).** The unique rule abstained on 8/8. The unranked shortlist included a confirmed equivalent on 2/8 lists, confirmed regional mismatches on 1/8 and disputed items on 6/8. One list contained both a confirmed equivalent and a disputed item. Of 20 suggestions, three were confirmed equivalent, two different and 15 disputed. These overlapping list counts cannot establish first-choice correctness or absence.

## Recorded execution time and cost

Each row uses 17 sequential local requests. Latencies are nearest-rank percentiles in seconds, so p95 is the maximum for 17 requests. Throughput divides 17 by the sum of the saved request durations. Startup, grading and this offline replay are excluded. The strict run interleaved conditions. Its two rates describe the corresponding requests, not independent load tests.

| Prompt | Condition | Total s | p50 s | p95 s | Requests/s |
| --- | --- | ---: | ---: | ---: | ---: |
| Original | Present | 7.124 | 0.406 | 0.531 | 2.386 |
| Original | Removed | 5.969 | 0.312 | 0.500 | 2.848 |
| Strict | Present | 4.829 | 0.297 | 0.329 | 3.520 |
| Strict | Removed | 4.217 | 0.265 | 0.297 | 4.031 |

The [historical runtime](plans/000-feasibility.md#f3-synthetic-local-inference-check-revision-44) used local Qwen3.5-4B Q4_K_M, llama.cpp b12774, Windows x64, CUDA 12.4 and a 2,048-token context. Prompt cache reuse occurred in 65/68 requests. Historical GPU model, offload, peak memory and queue times are unverified. These timings provide no RTX 3090 benchmark. Rule execution time, review time and replay throughput are unknown.

External API spend was zero for local inference and replay. Hardware and electricity costs were unmetered. Total cost and cost per processed or correctly resolved offer are unknown. No real operator decisions or time savings were measured.

## Reproduction

The [synthetic example](../README.md#run-locally) works with the repository alone. To reproduce the historical aggregates, supply the eight original private directories to the [replay command](../development_replay.py) explicitly. Replace each placeholder with its corresponding directory. Run from the repository root with Python 3.12.

```powershell
py -3.12 -m development_replay --r45 "path/to/frozen-requests" --r46 "path/to/present-results" --r47 "path/to/absence-freeze" --r48 "path/to/reviewed-absence" --r49 "path/to/absence-results" --r51-freeze "path/to/strict-freeze" --r51-results "path/to/strict-results" --r53 "path/to/title-rule"
```

The loader checks file digests, request inventories, target mappings, candidate order and response identities. It passes the verified keys and attempts to the [evaluator](../decision_simulation.py). Standard output contains aggregate JSON only. Missing or inconsistent inputs stop the command without a partial report. The SHA-256 of UTF-8 stdout with LF endings and a final newline is `0744dfec79f3ac4e91a0d6e7dc8b43709a5e9b6a782f995ac2f31de18f979d0e`.

The R46 checksum index for original present responses was first pinned in M1. No earlier public seal authenticates those bytes at execution time. Reviewed removals and the strict experiment corroborate the targets and prior first-choice outcomes. The JSON covers the paired decision and timing tables. The ranking-only baseline, separate challenges and runtime context use the linked Stage 000 records.
