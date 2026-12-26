# Verifying the English operator form

**M2.2C · 2026-12-26 · application `4fdfa65`.** Keep the explanations, on-demand comparison and explicit approval for every offer. The form explained all 100 lists and showed all 136 qualifying references above the cap. The shortlist still contained **22 of 60 supported variants**. Two restart rehearsals reproduced the original exports. The main cost increase was in the importer.

## What the operator could inspect

The [read-only browser script](../monitor-pilot-form.cjs) received only the generated form. In an offline browser with a Polish locale it selected each offer, expanded the table with Enter, inspected the last catalog option and closed the table with Space. It used [Playwright page evaluation](https://playwright.dev/docs/evaluating) to record English messages, selector labels and values, comparison headers and cells, and decision state. It checked [visibility](https://developer.mozilla.org/en-US/docs/Web/API/Element/checkVisibility) before reading rendered text, including scrollable columns. It made no decisions and read no embedded packet data.

After capture, the [verifier](../monitor_pilot_form.py) joined the observations by original offer ID to the sealed [M2.1C audit](m21-synthetic-pilot.md#reproduction-and-integrity) and the two CSVs. It checked the embedded packet separately. The captures were byte-identical across two Chromium runs and a Chrome check.

| Displayed outcome | Verified offers | Observation |
| --- | ---: | --- |
| No usable title code | 12/12 | Four blank titles and eight titles without the code |
| No equal title code set | 18/18 | The message preserved uncertainty about catalog membership |
| Identifier conflict | 8/8 | Part number in all eight. Four excluded one reference each and four excluded four each |
| Above the limit of three | 34/34 | Four qualified per offer. No suggestion was displayed |
| Suggestions available | 28/28 | One suggestion each, with a reminder to check the specifications |

All 100 selectors retained 200 references with their aliases, original text IDs and expected order. Rebuilding the lists from the options marked **Suggestion** reproduced the sealed digest, 72 empty lists and 28 singletons. A separate recount confirmed all 15 overall, supplier and scenario summaries. All 38 supported misses remained misses.

**Comparison coverage.** For each offer both inspections preserved all seven fields, including multiline descriptions and missing values. Manual inspection showed a separate outside reference for 62 groups and a single reference for 38 offers without a group. No duplicate columns, preselected matches, unintended citations or stored decisions appeared.

| Above-limit group | Offers | Ordered references | Evidence in the source fields |
| --- | ---: | ---: | --- |
| Supported | 18 | 72/72 | All 18 targets present. Eight distinguished by condition, five by accessories, three by quantity and two by the monitor alone |
| Controlled absence | 8 | 32/32 | The catalog lacked the requested condition in four cases and the requested package in four |
| Insufficient evidence | 8 | 32/32 | Four offers omitted condition and four left the package unclear |

All six insufficient singletons showed both refresh rates in the original title or description. The response time row retained ms or **Not Provided**. Two offers specified response time only in prose. The [corrected breakdown](m21-synthetic-pilot.md#misleading-suggestions) is four 120/75 Hz pairs, one 144/165 Hz pair and one 75/120 Hz pair, offer first. The application does not detect these conflicts.

The separate [browser fixtures](../tests/operator-variants.cjs) exercised one to five qualifying rows, vetoes, lookalike records, long and hostile text, keyboard focus, 390 and 681 px widths, multi-selection, unresolved decisions and saved drafts. Both downloads passed the real importer. No decision or citation was lost when toggling the table.

## Restart and export

The [decision rehearsal](../monitor_pilot_rehearsal.py) used the AI-assisted key to supply actions. Each run checked 20,000 pair snapshots and processed 100 downloads through the CLI into a new SQLite register. The six [initial probes](m21-synthetic-pilot.md#operator-rehearsal) passed. An identical retry preserved the register and a conflicting replacement failed. The new browser started without drafts and resumed only the pending IDs.

| Export in each run | Matched | Unresolved | Pending | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| After 50 imports | 30 | 20 | 50 | `2bc776195cbbeb96032d44658cf904e9abf4a9d9501370b65263b5b85338d855` |
| Both final paths | 60 | 40 | 0 | `10a4f427a0e00c71442ff52249fcae5aba0718da2ef145fe9da868e8651c002e` |

Both runs reproduced the [M2.1D hashes](m21-synthetic-pilot.md#rehearsal-artifacts). All 100 downloads matched across runs. A read-only audit checked SQLite integrity, original IDs, cited nonempty fields, inspection labels, rationales and snapshots. Each run retained 72 empty reference drafts with no selections. Final rows followed input order, with exactly one correct ID per scripted match and empty arrays for both groups of 20 unresolved offers. Changing one CSV line ending prevented register reuse and produced no export.

## Timings

The [M2.1D measurements](m21-synthetic-pilot.md#observed-timings) and both new rehearsals used Windows 11 build 26300, Core i5-13600KF, 20 logical processors, 31.8 GiB RAM, CPython 3.12.4, SQLite 3.45.3, Node.js 24.19.0, Playwright 1.62.1 and Chromium Headless Shell 153.0.8010.12. Chrome 159.0.8154.113 was an additional display and fixture check.

| Measurement | M2.1D first | M2.1D repeat | M2.2C first | M2.2C repeat |
| --- | ---: | ---: | ---: | ---: |
| HTML bytes | 9,872,024 | 9,872,024 | 9,894,295 | 9,894,295 |
| Prepare / regenerate, ms | 295.7 / 298.3 | 291.4 / 286.1 | 292.1 / 281.3 | 279.2 / 281.6 |
| First / second load, ms | 132.5 / 127.3 | 126.3 / 125.1 | 118.1 / 117.2 | 117.0 / 117.9 |
| Browser actions and downloads, s | 60.35 | 59.40 | 58.94 | 58.15 |
| Import p50 / p95, ms | 217.3 / 223.9 | 211.8 / 216.5 | 263.3 / 269.7 | 263.3 / 269.7 |
| 100 first imports, s | 21.75 | 21.55 | 26.39 | 26.36 |
| Retry / rejected replacement, ms | 218.8 / 220.1 | 203.3 / 210.6 | 258.4 / 259.5 | 258.9 / 263.7 |
| Partial export, ms | 205.5 | 197.4 | 195.7 | 199.7 |
| Final exports, ms | 208.1 / 207.2 | 200.9 / 201.8 | 199.0 / 200.1 | 197.4 / 197.4 |
| Rejected changed input, ms | 203.9 | 197.8 | 199.3 | 195.2 |
| Separate comparison expansion p50 / p95, ms | — | — | 34.1 / 40.0 | 34.2 / 39.4 |

CLI times include process startup. Load ends at the first visible evidence control. Browser time includes inspection, draft restoration and saving downloads. It excludes browser startup, imports and audits. Expansion measures the separate read-only pass from Playwright's Enter action to the first visible data cell, including automation overhead. Each percentile uses the 50th or 95th sorted duration out of 100. Small differences across two runs may reflect ordinary variation.

**Why imports took longer.** The form grew by 22,271 bytes (0.23%). To isolate the cost, a separate local check crossed the importer and HTML from `b01583f` and `4fdfa65`. It reproduced both HTML hashes, used the same 20 valid downloads (positions 1, 6, …, 96) in each of four fresh registers and rotated execution order per offer. All 80 imports preserved the downloads.

| Importer | M2.1D HTML p50, ms | M2.2C HTML p50, ms |
| --- | ---: | ---: |
| `b01583f` | 211.1 | 207.8 |
| `4fdfa65` | 266.9 | 264.4 |

The newer importer took longer in all 20 pairs with either form. Switching HTML alone did not reproduce the slowdown. The importer reparses the full packet per decision and gained [stricter validation](plans/001-monitor-workflow.md#decision-validation-and-offline-ci-revision-22) between these versions. The control isolates the importer version, without attributing the difference to an individual validation check. Retain the checks.

## Reproduction and limits

Follow the [pilot commands](../README.md#generate-the-synthetic-monitor-pilot), then [capture the form](../README.md#verify-the-english-form-in-chromium) before [rehearsing decisions](../README.md#rehearse-the-synthetic-batch-in-chromium). Use new private directories for each repeat. All 16 input, evidence and shortlist files matched across the two generations. The packet version, suggestion digest and [freeze](plans/001-monitor-workflow.md#m21b-evidence-freeze-revision-17) stayed unchanged. Retain browser diagnostics privately. Chromium logged DNS configuration warnings while offline, with no page or download failures.

| Artifact | SHA-256 |
| --- | --- |
| All current forms | `06de62ef7fed4d167c961a9670122735f4d840102fbfed5ce783ef034b596c73` |
| `observations.jsonl`, timings excluded | `7b57aa315b157c357c5a5d34961c43a731428b326daf21af2022f026b1d50fc2` |
| [Form verifier](../monitor_pilot_form.py), LF | `32a1f09baa607d87d54a54d137b6a85e1c9965f60eca3ad8e5787fa883d1cd72` |
| [DOM capture](../monitor-pilot-form.cjs), LF | `9bb475ede5cfb0e26cb82c40b4227247470198f286a3c7ee31411bb595a3cf53` |
| [English rehearsal](../monitor_pilot_rehearsal.py), LF | `a4b45e6df18f460ed2c5e90333fbc923747cdb0d72503984e08310a844cfb7cd` |
| [English browser worker](../monitor-pilot-browser.cjs), LF | `21952f802e7be9866258292ccb51f808592e8f704f0015c995e07e370a91aa0a` |

This is a synthetic development regression with shared product families and AI-assisted judgments. Human comprehension, decision accuracy, review time and performance at other batch sizes remain open. In particular, do operators find the comparison, notice contradictory specifications and distinguish inspection from approval? The checks support continued development with a three-suggestion cap, full catalog access and human approval. [Release criteria for automatic matching](plans/001-monitor-workflow.md#m3--decide-whether-to-enable-automatic-matching-blocked-for-release) remain unmet.
