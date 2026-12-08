# Current state

Updated: 2026-12-08

The current deliverable is an offline monitor-review prototype. The [README](../README.md#try-the-offline-demo) includes a synthetic walkthrough from supplier offer to SQLite decision. F0 is complete, F1 is in progress, and full F2–F4 remain open. The [active feasibility plan](plans/000-feasibility.md) holds the experiment history.

| Area | Latest evidence |
| --- | --- |
| Matching quality | The [paired prompt comparison](plans/000-feasibility.md#f3-paired-exact-evidence-prompt-experiment-revision-51) and [title rule](plans/000-feasibility.md#deterministic-title-identifier-baseline-revision-53) quantify missed and incorrect suggestions on 17 development offers. The [fresh challenge](plans/000-feasibility.md#fresh-challenge-review-reconciliation-revision-55) and [competing references](plans/000-feasibility.md#competing-reference-development-results-revision-59) expose unresolved identities. Automatic decision policy remains unevaluated (O05). |
| Operator workflow | The [timed pilot](plans/000-feasibility.md#pilot-interruption-follow-up-revision-42) left focused decision time unverified. The [decision importer](plans/000-feasibility.md#local-operator-decision-import-revision-64) supports repeat imports. A [supplier pilot](plans/000-feasibility.md#supplier-pilot-file-search-revision-66) has local-use permission and still needs the actual batch and matching catalog. |
| Separate TV benchmark | The [latest filter experiment](plans/000-feasibility.md#fresh-trailing-inclusion-listing-comparison-revision-82) recovered three of four TV bundles and admitted an additional non-TV offer. The extension remains experimental. |

Next proposed evaluation: freeze one monitor shortlisting method before scoring fresh offers with independently reviewed reference judgments. Report target retrieval, wrong suggestions when a verified counterpart is absent, and unresolved cases separately. Source-content redistribution rights remain unresolved. Only synthetic offers are distributed with the demo.
