# M1.1 local Qwen3.5 comparison

**Decision, 2026-12-24.** The 27B model merits a comparison on fresh development products if model-assisted review is revisited. With the original instruction it retained all 17 correct first choices and cut false acceptances from 14 to one after target removal. The remaining error involved a one-letter suffix. Keep the deterministic shortlist, full-catalog fallback and operator approval for M2. No automatic acceptance or further model search follows from this experiment.

## Paired decisions

The [frozen protocol](plans/001-monitor-workflow.md#m11--compare-local-model-sizes) used the same 17 ALASKA Monitor offers across 15 distinct targets as [M1](m1-decision-simulation.md). Each offer appeared with all 15 references and again with only its reviewed target removed. Each model saw both instructions in identical order. The [simulator](../decision_simulation.py) accepts only the first choice of a valid nonempty list. Empty, invalid and failed attempts go to review. No operator decisions were written.

### Target present

| Method | Correct | Wrong | Accepted / 17 | Wrong / accepted | Reviews / 17 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Title rule | 15 | 0 | 15/17 (88.2%) | 0/15 | 2/17 |
| 4B replay, original | 17 | 0 | 17/17 (100%) | 0/17 | 0/17 |
| 27B, original | 17 | 0 | 17/17 (100%) | 0/17 | 0/17 |
| 4B replay, strict | 10 | 0 | 10/17 (58.8%) | 0/10 | 7/17 |
| 27B, strict | 14 | 0 | 14/17 (82.4%) | 0/14 | 3/17 |
| Review all | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 |

### Target removed

All acceptances here are false, so coverage equals the false acceptance rate. Correct empty lists still require review.

| Method | Correct | Wrong | False accepts / 17 | Wrong / accepted | Reviews / 17 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Title rule | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 |
| 4B replay, original | 0 | 14 | 14/17 (82.4%) | 14/14 | 3/17 |
| 27B, original | 0 | 1 | 1/17 (5.9%) | 1/1 | 16/17 |
| 4B replay, strict | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 |
| 27B, strict | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 |
| Review all | 0 | 0 | 0/17 (0%) | Undefined (0/0) | 17/17 |

Each of the eight measured model rows had **0/17 invalid outputs and 0/17 failures**. All model reviews were abstentions. In the one false acceptance, the offer and selected reference each had a single six-character title identifier. Only the final letter differed. Neither side supplied a structured manufacturer. The rule and strict 27B both abstained on that reduced catalog. This observation does not establish why the model selected it.

## Changes on the same offers

Each pair of counts shows gains / losses across 17 offers. For present cases the desired outcome is the correct first choice. For removed cases it is a valid empty list. In the removed condition all changes between wrong and empty were in favor of 27B. No new wrong choices appeared in either condition.

| 27B compared with | Present original | Present strict | Removed original | Removed strict |
| --- | ---: | ---: | ---: | ---: |
| Saved historical 4B | 0 / 0 | 7 / 2 | 13 / 0 | 0 / 0 |
| Matched 4B replay | 0 / 0 | 6 / 2 | 13 / 0 | 0 / 0 |

**Strict prompt.** The larger model recovered seven of the eight historical omissions but lost two of nine previous hits. Against the rule it gained one present hit and lost two. Zero observed absence errors for both strict models cannot establish equal risk on new products.

**Original prompt.** Versus the rule, 27B gained two present hits and made one extra wrong acceptance after removal. A supplier's actual absence rate and the relative costs of errors and review remain unknown. Pooling these two constructed conditions would give misleading estimates of live coverage.

**Replay drift.** The 4B replay retained all historical original-prompt outcomes. Four present lists changed below rank one. Three removed lists changed, including one different wrong first choice. With the strict instruction one historical present abstention became a hit (9/17 to 10/17). All strict absence lists remained empty. The historical hardware is unverified and the request schedule changed. The evidence cannot isolate a cause.

## Matched performance

The RTX 3090 had 24,576 MiB VRAM and driver 610.88. Both local Q4_K_M models used llama.cpp b12774 CUDA 12.4, one slot, a 2,048-token context, full GPU offload requested (`--gpu-layers all --fit off`), and a separate warm-up. The logs do not establish the exact layer count. Each run reused cached prompt tokens in 47/68 requests. Only the two measured runs below are compared for speed.

| Model | Startup s | Warm-up s | Batch s | Requests/s | p50 s | p95 s | Peak batch MiB | Peak session MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4B | 1.859 | 0.156 | 19.968 | 3.405 | 0.283 | 0.421 | 4,316 | 4,316 |
| 27B | 6.953 | 0.672 | 78.750 | 0.863 | 1.158 | 1.464 | 16,813 | 16,865 |

The 27B batch took **3.94 times** as long. Batch throughput divides 68 by elapsed dispatch time, including local result writes. Startup, warm-up, rendering checks, isolation checks and grading are separate. Device-wide memory was sampled every 200 ms nominally, with 97 and 378 batch samples respectively and a maximum observed batch gap of 219 ms in each run. These figures include unrelated GPU activity and can miss brief peaks.

| Prompt and condition | 4B p50 / p95 s | 27B p50 / p95 s | 4B requests/s | 27B requests/s |
| --- | ---: | ---: | ---: | ---: |
| Original, present | 0.344 / 0.582 | 1.305 / 1.670 | 2.806 | 0.762 |
| Original, removed | 0.283 / 0.437 | 1.145 / 1.431 | 3.414 | 0.881 |
| Strict, present | 0.288 / 0.346 | 1.263 / 1.555 | 3.525 | 0.809 |
| Strict, removed | 0.231 / 0.271 | 0.967 / 1.187 | 4.250 | 1.064 |

Request latency spans the local HTTP call and response decoding. Percentiles use nearest ranks. For 17 requests p95 is the maximum. Each slice rate divides 17 by the sum of those request durations. These were interleaved requests in one sequential run per model. The two GGUFs also come from different quantization publishers. Timing and quality differences apply to these configurations. External API spend was zero. Electricity, total local cost and operator time were unmeasured.

## Reproduce the aggregates offline

The [report command](../model_comparison_report.py) requires the eight original [M1 directories](m1-decision-simulation.md#reproduction), the [paired freeze](plans/001-monitor-workflow.md#m11-request-freeze-revision-7) and both private measured result directories. Use Python 3.12 from the repository root. Replace the placeholders with local paths. This command runs no inference.

```powershell
py -3.12 -m model_comparison_report --freeze "path/to/paired-freeze" --run-4b "path/to/4b-results" --run-27b "path/to/27b-results" --r45 "path/to/frozen-requests" --r46 "path/to/present-results" --r47 "path/to/absence-freeze" --r48 "path/to/reviewed-absence" --r49 "path/to/absence-results" --r51-freeze "path/to/strict-freeze" --r51-results "path/to/strict-results" --r53 "path/to/title-rule"
```

The two result seals were recorded before grading. The command pins them, checks the frozen bodies, GPU traces, response hashes, IDs and token usage, then returns aggregate JSON. SHA-256 of UTF-8 stdout with LF endings and a final newline is `2a5093d1c9890ff783a5a2c3c88dcc2ce16acb6e6c1b149b11d1d3d2090782ee`. Keep raw files private.

These are exposed, correlated development offers with AI-assisted labels and independently reviewed controlled removals. The [M1 provenance limits](m1-decision-simulation.md#reproduction) still apply. The experiment scored full candidate pools. It cannot establish retrieval recall, production error rates or a release threshold.
