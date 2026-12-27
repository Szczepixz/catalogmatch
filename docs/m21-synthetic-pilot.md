# Synthetic monitor pilot

**M2.1 complete, 2026-12-25.** The offline workflow carried a single 100-offer batch through review, restart and export against 200 references. Both full rehearsals preserved the scripted decisions. The shortlist still missed most supported targets. Keep operator approval for every offer.

## Shortlist measurement

On 2026-12-25 the unchanged M2 shortlist included **22 of 60 supported variants (36.7%)**. All 38 misses had empty lists. Six offers with contradictory refresh rates each received a single suggestion. A lone suggestion still requires checking the specifications.

This is a [constructed development diagnostic](plans/001-monitor-workflow.md#case-design) with fictional suppliers and AI-assisted [reference judgments](plans/001-monitor-workflow.md#m21b-evidence-freeze-revision-17). It measures which references the shortlist displayed. The [operator rehearsal](#operator-rehearsal) separately checks whether the application can carry decisions supplied by the script.

### Results by supplier and scenario

All 100 input offers were eligible. There were zero exclusions and zero uncertain eligibility cases. Of 28 suggested pairs, 22 had support (78.6%), six had insufficient evidence (21.4%) and zero were known different variants. No list had two or three entries.

- **N** counts both input and eligible offers. **Empty** and **One** count list sizes. One also equals the number of suggested pairs in each row.
- **Hits** and **Misses** use supported offers as the denominator. Every miss was empty, with zero nonempty misses in every slice. Inclusion anywhere in the unranked list counts. Access through the full catalog earns no credit.
- **Same** and **Uncertain** use all suggested pairs as the denominator. The different-variant count is zero throughout.
- **Absent shown** and **Insufficient shown** count offers with any suggestion within each respective evidence group. A dash means undefined because the denominator is zero.

| Slice | N | Empty | One | Hits | Misses | Same | Uncertain | Absent shown | Insufficient shown |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Overall | 100 | 72 | 28 | 22/60 | 38/60 | 22/28 | 6/28 | 0/20 | 6/20 |
| Supplier A | 34 | 27 | 7 | 5/20 | 15/20 | 5/7 | 2/7 | 0/7 | 2/7 |
| Supplier B | 33 | 22 | 11 | 9/20 | 11/20 | 9/11 | 2/11 | 0/7 | 2/6 |
| Supplier C | 33 | 23 | 10 | 8/20 | 12/20 | 8/10 | 2/10 | 0/6 | 2/7 |
| Clean | 12 | 5 | 7 | 7/12 | 5/12 | 7/7 | 0/7 | — | — |
| Formatting | 12 | 11 | 1 | 1/12 | 11/12 | 1/1 | 0/1 | — | — |
| Incidental typo | 12 | 5 | 7 | 7/12 | 5/12 | 7/7 | 0/7 | — | — |
| Partial title | 12 | 12 | 0 | 0/12 | 12/12 | — | — | — | — |
| Close sibling | 12 | 5 | 7 | 7/12 | 5/12 | 7/7 | 0/7 | — | — |
| Removed model or region | 12 | 12 | 0 | — | — | — | — | 0/12 | — |
| Removed condition or package | 8 | 8 | 0 | — | — | — | — | 0/8 | — |
| Truncated suffix | 6 | 6 | 0 | — | — | — | — | — | 0/6 |
| Conflicting refresh | 6 | 0 | 6 | — | — | 0/6 | 6/6 | — | 6/6 |
| Missing condition | 4 | 4 | 0 | — | — | — | — | — | 0/4 |
| Unclear package | 4 | 4 | 0 | — | — | — | — | — | 0/4 |

Operator review is required for 100/100 offers. Automatic acceptance is 0/100. Error among automatic acceptances is undefined (0/0). These are policy counts. No operator decisions were collected in this measurement.

### Why the shortlist was empty

The [title rule](../title_review_shortlist.py) requires equal sets of model-like title codes, then rejects conflicting comparable identifiers. It suppresses the entire list when more than three references qualify.

| First reason the list was empty | Supported | Absent | Insufficient | Total |
| --- | ---: | ---: | ---: | ---: |
| No usable title code | 12 | 0 | 0 | 12 |
| No equal title code set | 0 | 12 | 6 | 18 |
| All title matches rejected by identifier checks | 8 | 0 | 0 | 8 |
| Four qualifying references | 18 | 8 | 8 | 34 |
| Total | 38 | 20 | 14 | 72 |

**Four qualifying references accounted for 18/38 misses.** Ten targets differed from their siblings by package or quantity and eight by condition. For example, a dock distinguished one offer from the monitor alone and two other accessory packages. The [projection](../deterministic_baseline.py) omits these qualifiers. Raising the cap would also expose siblings for eight absent and eight insufficient cases in this batch.

**Twelve misses lacked a title code.** Four titles were blank and eight omitted the model. The full model was available in structured fields for eight offers and in prose for four. Structured identifiers can veto a title match but cannot initiate retrieval.

**Eight misses involved part-number formatting.** Spaces in place of hyphens survived [identifier normalization](../title_identifier_baseline.py). Each case had the right model in the title. Four had a single matching title code in the catalog and four shared it with three other rows. Relaxing the identifier check alone would leave those latter four above the cap. No rule change was tested.

**An empty list cannot establish absence.** Twelve withheld models or regions had no matching title code. Six incomplete regional codes gave the same empty result, even though each had four plausible variants. Four missing conditions and four unclear packages also remained unresolved after the cap suppressed their lists.

### Misleading suggestions

All six insufficient suggestions shared the full model code with the offer. Four offers stated 120 Hz against 75 Hz, one stated 144 Hz against 165 Hz and one stated 75 Hz against 120 Hz. The rule does not compare refresh rates. These pairs retain `insufficient_evidence` under [D17 v1.1](EVALUATION.md#monitor-identity-policy-v1). Treating every singleton as correct would hide all six contradictions.

**Correction, 2026-12-26.** The original text at `2ff92a8` counted these pairs as 3, 2 and 1. [M2.2C](plans/001-monitor-workflow.md#m22c-execution-revision-25) traced all six by original ID to the frozen judgments, both CSVs and the displayed values. The corrected breakdown is 4, 1 and 1. The files, labels, total and hit rate are unchanged.

### Reproduction and integrity

Follow the [offline commands](../README.md#measure-the-synthetic-shortlist) with CPython 3.12.4. The application files were unchanged at base `b01583f`. The [evaluator](../monitor_pilot_shortlist.py) checks the revision 17 freeze and passes only the two CSV paths to [build_packet](../monitor_batch.py). It checks original order, evidence, aliases and unique valid suggestions. It writes the packet version, ordered catalog IDs and all 100 lists by original ID, then seals that file before joining any labels. The evaluator rechecks the seal and freeze, compares each set against the title rule and joins the frozen pair labels and offer outcomes. The ledger supplies supplier and primary scenario.

Two runs reproduced all five private files byte for byte. A separate standard-library check read literal model strings from these titles, compared the structured fields and reproduced each list and empty reason. It also recomputed the overall, three supplier and eleven scenario summaries from the sealed lists and frozen evidence. This cross-check uses the same reference judgments. No model calls, tuning or final-test access occurred.

| Record | Identifier or SHA-256 |
| --- | --- |
| Packet version | `monitor-batch-v1-e635b9721250b36176d2aaddd289d5336cd87d6fcedfeda838f8b92d7160a6b6` |
| Evaluator source, LF | `d5784b2236562d4f064a971fe33e6f379a6351b331b0a6cea790cb7551e9a443` |
| `suggestions.json` | `e9137a34c9ae7d407aff463ea475a8d6356afa6fa8af48745f4b01afb8e63b80` |
| `audit.json` | `6bade72bf2129face7f1abd76afe8e411b726777aabd68b98f6ff8649e2d5068` |
| `metrics.json` | `4484b13ba2efac40edf3e27b40a826c73db2058266439c1f2d410567a51cb321` |
| `run.json` | `f89caad88a2b47f12d7b6c54302adb2141df2f4ea19296ca471f8cb424896257` |

The fifth file, `suggestions.sha256`, records the pre-join digest. The packet version depends on the CSV bytes alone. Check the suggestion digest separately before comparing any later packet with this run.

## Operator rehearsal

The [driver](../monitor_pilot_rehearsal.py) verified the frozen inputs and key, repeated the shortlist and compared all five files with the sealed run. A separate count from the original IDs, suggestions and evidence confirmed the overall, three supplier and eleven scenario rows. The [browser worker](../monitor-pilot-browser.cjs) used offline Chromium and the unchanged [review form](../catalogmatch/templates/operator-review.template.html). Only the normal [CLI importer](../operator_decision_import.py) wrote to a fresh SQLite register.

| Export | Matched | Unresolved | Pending | Ordered offers |
| --- | ---: | ---: | ---: | ---: |
| Before restart | 30 | 20 | 50 | 100 |
| Final, first path | 60 | 40 | 0 | 100 |
| Final, second path | 60 | 40 | 0 | 100 |

**Before scaling up.** The first six imports covered positions 1, 50, 51, 100, 23 and 36 in that order. Position 23 had a blank title and no suggestions. Its supported reference was available in the full catalog. Position 36 had a single suggestion with a refresh conflict and stayed unresolved. The importer accepted an identical retry as already registered and rejected a copy with a changed rationale. Both checks left all six records intact.

**Evidence.** Each form contained the original offer order, all catalog aliases and values, the sealed suggestions and 20,000 condition and response-time comparisons. For every offer the browser checked all 200 options and their groups, the raw fields and the comparison cells for the inspected pair. It cited all nonempty fields on both sides, saved a rationale, switched away and back to verify restoration, then downloaded one decision. Supported offers used the frozen target. Insufficient cases used the first unresolved sibling in the frozen record. Controlled absences used the first listed sibling for inspection.

**Restart.** After 50 distinct imports the browser closed. The partial export listed exactly the 50 waiting IDs. Regeneration from identical CSVs produced identical HTML. A new browser process with empty local storage resumed from those IDs alone. The driver checked the register against the downloads after every import. An independent read-only audit checked SQLite integrity, both input tables, the inspected pair labels, selected fields, comparison values, rationales and exported IDs. Switching references left 72 additional empty draft entries per run. None introduced a selection or replaced cited evidence.

**Final output.** Each full rehearsal produced 100 distinct downloads and 100 stored decisions. All 60 matches carried exactly the expected original ID, including the 38 outside suggestions. The 20 controlled absences and 20 insufficient cases all exported empty arrays with preserved rationales. The two final files were byte-identical. Changing just the first line ending in a copy of the offer CSV prevented reuse of the register and produced no export. Neither full run lost evidence or required smaller packets.

### Observed timings

Windows 11 build 26300, Core i5-13600KF, 20 logical processors, 31.8 GiB available to the OS, CPython 3.12.4, SQLite 3.45.3, Node.js 24.19.0, Playwright 1.62.1 and Chromium Headless Shell 153.0.8010.12. Each HTML file was 9,872,024 bytes.

| Measurement | First complete run | Repeat |
| --- | ---: | ---: |
| Prepare / regenerate, ms | 295.7 / 298.3 | 291.4 / 286.1 |
| First / second form load, ms | 132.5 / 127.3 | 126.3 / 125.1 |
| Browser actions and downloads, 100 cases, s | 60.35 | 59.40 |
| Import p50 / p95, ms | 217.3 / 223.9 | 211.8 / 216.5 |
| 100 distinct imports, s | 21.75 | 21.55 |
| Retry / rejected replacement, ms | 218.8 / 220.1 | 203.3 / 210.6 |
| Partial export, ms | 205.5 | 197.4 |
| Final exports, ms | 208.1 / 207.2 | 200.9 / 201.8 |
| Rejected changed input, ms | 203.9 | 197.8 |

CLI measurements include process startup. Percentiles use the 50th and 95th sorted durations among the 100 first imports per run. Form load spans local navigation through visibility of the first evidence control. Browser action time includes scripted inspection, draft restoration and saving the download. Browser startup, separate audits and orchestration are outside those totals. These timings do not measure human effort.

### Rehearsal artifacts

Use the [reproduction commands](../README.md#rehearse-the-synthetic-batch-in-chromium). Both complete runs reproduced every download, HTML file, partial export and final export byte for byte. The private event logs record individual durations. Source hashes below use LF and identify the repeat driver. The M2 application remained unchanged at `b01583f`.

| File | SHA-256 |
| --- | --- |
| `monitor_pilot_rehearsal.py` | `c6e307d747f5666aa43a141f317a829ba4d4512a36cafd8d8af617031e15efe3` |
| `monitor-pilot-browser.cjs` | `12e222d780eccd4d9142343a2b88ede71b1bfb9a0146ad89e9b86f26beac80ce` |
| Both forms | `264aef38f2cf9902392cfcbed1c2f6438f6c484a5adf9dcf6a877a9a6e8985fa` |
| `partial.json` | `2bc776195cbbeb96032d44658cf904e9abf4a9d9501370b65263b5b85338d855` |
| Both final exports | `10a4f427a0e00c71442ff52249fcae5aba0718da2ef145fe9da868e8651c002e` |

**Failures and recovery.** An initial driver attempt stopped during job preparation with zero forms and zero imports. It used the CSV name `model` where the mapped form field was `model name`. The corrected run started in a fresh directory. Chromium logged DNS configuration warnings during offline use. The repeat isolated browser logs in the private run directory and simplified probe ordering. Both complete runs passed the same checks.

## Recommendation

Prioritize explaining empty shortlists in the review form. In 34 of 72 empty cases four references qualified, including 18 supported offers, eight controlled absences and eight insufficient cases. Show the operator when the cap suppressed candidates and make the relevant condition or package easy to compare. Evaluate that change separately with the frozen cases and retain access to the full catalog. Simply raising the cap would also expose confusing alternatives in 16 cases without a supported target.

The importer reparsed the full HTML for each decision, but the batch finished twice. There is no measured need here for new infrastructure. The designed frequencies and shared families do not establish supplier accuracy, human usability, throughput at other sizes or savings. [M3 remains blocked](plans/001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release).
