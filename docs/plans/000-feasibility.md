# Stage 000: data and baseline feasibility

- Revision: 83
- Status: in_progress (source selection closed; F0 done; F1 in progress; F2-F4 draft)
- Created: 2026-10-27
- Owner role: planning chat, then implementation chat per selected task
- Updated: 2026-12-08
- Latest deliverable: [synthetic operator demo](../../README.md#try-the-offline-demo) and development results accessible from the repository root.
- Next proposed task: evaluate a frozen monitor shortlist on fresh independently reviewed offers. The supplier pilot still needs a batch and its corresponding catalog.

## Objective
Determine whether one bounded product-matching task has usable data, defensible labels, and meaningful engineering trade-offs before building the application.

## Existing state and constraints
This repository contains project documentation and a local-note ignore rule only. Inspection on 2026-10-28 found an initialized Git repository at base commit `58da9e5`, with a clean initial working tree. No application, dataset, dependency manifest, virtual environment, tests or deployment were found. Local notes are ignored and not tracked.

Verified on Windows/PowerShell: `py -3.12 --version` reports Python 3.12.4, `py -3.12 -m pip --version` reports pip 24.0, and Git is 2.43.0.windows.1. `uv` was not found on PATH; `python` resolves to a WindowsApps alias, so use the verified launcher. These observations do not establish a reproducible project environment. F0 needs only the existing interpreter and standard library; do not install anything or use global third-party packages. Environment creation/package management for F2 remains open.

Read [project brief](../PROJECT_BRIEF.md), [decisions](../DECISIONS.md) and [evaluation contract](../EVALUATION.md). Exact variant identity is accepted; ALASKA Monitor is selected for feasibility under D16/D17. Input schema, final annotation release, splits and model remain to implement. Earlier environment observations above are historical.

## Timebox and permissions
Estimated stage effort: 20-30 human working hours; review scope if evidence collection exceeds it. This is not an automatic runtime or monetary allowance.

Do not initialize Git, install production dependencies, download large corpora/model weights, run paid APIs or provision infrastructure merely because this plan mentions them. Record concrete user authorization when needed and do independent offline work meanwhile. Public documentation and bounded source/sample inspection can support planning within the user's current request.

## Tasks
| ID | Status | Outcome | Dependency |
| --- | --- | --- | --- |
| F0 | done | [Documentation-only audit](../data-audit.md) reviewed; `needs_targeted_followup` | Documentation-only acceptance; source rights unresolved |
| F1 | in_progress | Reproducible ALASKA Monitor preparation, reviewed diagnostic subset and split design | D16/D17 and revision 9 handoff |
| F2-P | done | Bounded development experiment design in revision 22; planning only | Completed bounded F1-I iteration and fresh input validation |
| F2-D1 | done | [Bounded development ranking diagnostic](#f2-d1-development-ranking-results-revision-23-2026-11-18) implemented, tested and run twice | Revision 22 scope accepted and inputs revalidated |
| F2 | draft | Reproducible lexical/rule baseline and error report | F1; owner accepted the early development-only F2-D1 exception in revision 22 |
| F3 | draft | Comparable LLM baseline with observed cost and failure analysis | F2; explicit API/model budget authorization |
| F4 | draft | Continue, simplify, or change-domain decision; next product slice | F2/F3 evidence, or explicit incomplete-stage limitation |

### F0 â€” bounded data feasibility audit

**Purpose:** determine what evidence and permissions are still needed for F1. This is discovery, not dataset selection, annotation, a benchmark or application implementation. A well-supported negative or unresolved finding is a valid outcome.

**Inputs:** this revision; root `AGENTS.md`; [brief](../PROJECT_BRIEF.md); [decisions](../DECISIONS.md), especially D01/D07 and O01-O03; [evaluation contract](../EVALUATION.md), especially Dataset requirements and Splits; [workflow](../WORKFLOW.md); [documentation policy](../DOCUMENTATION.md). Personal notes are optional and must not supply required technical context.

#### Planning evidence and starting sources

Inspected on 2026-10-28; these are publisher claims, not local data measurements:

- [WDC Products](https://webdatacommons.org/largescaleproductcorpus/wdc-products/) sections 3 and 5 describe identifier-derived clusters, five descriptive attributes and an expert sample with approximately 4% label noise. This is not exact-variant ground truth for our policy.
- Downloads include pair-wise and multi-class examples. Listed archives are approximately 20-21.6 MB and 2.3-2.5 MB respectively; PDC2020-C is 4.3 GB and its category mapping 134 MB. Sizes were not checked against HTTP responses.
- The documented benchmark schema lacks a category field; source URLs are documented only for PDC2020-C. Category and supplier coverage cannot be assumed.
- [Publisher code repository](https://github.com/wbsg-uni-mannheim/wdcproducts) is a provenance lead, not authorization to execute its pipeline.
- [WDC home/license section](https://webdatacommons.org/index.html) names Apache for the extraction framework. This does not establish a data license. Data-specific local-use and redistribution terms remain unresolved.

No data payload was downloaded or inspected during planning. No alternative was researched: current evidence justifies a bounded WDC audit before branching.

#### Execution bounds and method

1. Recheck relevant files, Git status and the interpreter. Do not install dependencies, create an environment, initialize Git or change the index/history. Use a 2-3 hour working timebox for F0, including reporting; at the limit return evidence and the exact missing prerequisite rather than expanding discovery.
2. Resolve terms first using the publisher page, linked repository documentation and any directly linked data terms. Record separately: access, local inspection/use, publishing derived statistics, raw redistribution, and future transmission to a model provider. Use `supported`, `restricted` or `unresolved` with supporting URL, date and scope. Availability and a software license do not establish data rights. Do not contact maintainers or accept terms on the user's behalf. If local inspection rights remain unresolved, skip sample acquisition and complete the documentation-only branch.
3. If permitted, inspect only the publisher's `Example (PW)` and `Example (MC)` links in section 5. Resolve and record exact URLs at execution time. Cap combined dataset transfer at 2 MiB, each response at 1 MiB, and decoded data at 5 MiB. Use bounded reads/timeouts; do not rely on Content-Length alone. Stop on oversize, incomplete JSON, unexpected archives, redirects outside the publisher's hosting, or access restrictions; report the reason. Do not fetch any benchmark archive, corpus, category mapping, weights or live merchant pages, even if an archive is small. A missing suitable sample is a finding, not permission to increase the cap.
4. Inspect up to 50 pair rows and 50 single-offer rows, in source order; record available and inspected counts and any truncation. Do not randomly claim representativeness. Preserve raw values. Record actual field names/types, IDs and label domains; missing/null/empty values separately; unique offer/cluster counts and duplicate IDs with conflicting payloads. Distinguish expected repeated offers in pairs from data errors. Mark absent fields as unavailable rather than synthesizing them. If an example's split is unknown or includes test records, treat it only as schema discovery, never as prompt/threshold development data; keep inspected identities excluded from any later custom frozen test.
5. Examine at most 10 diagnostic cases for identity evidence (model/capacity/pack/condition or other observed attributes), label conflicts and ambiguity. Keep benchmark labels separate from AI-assisted observations; no human-reviewed or gold claims. Record case locators and minimal permitted evidence. No new final identity policy or label corrections in F0. Propose at most one category only if observed records justify further exploration; otherwise leave category open. Tiny examples cannot establish enough category coverage for F1's 100-150 diagnostics.
6. Explain what is missing to convert pair data into offer-to-catalog evaluation: reference-record selection, reliable identity groups, product-disjoint partitions, absent-product construction and supplier metadata. A negative pair is not evidence of catalog absence. Keep source cluster IDs and labels out of proposed inference features. Do not implement retrieval or create splits.
7. Only if WDC fails a concrete access/terms/semantic requirement, inspect documentation for at most one alternative from its original publisher, within the same timebox. Record the trigger and apply the same rights/identity checks; no alternative data download in F0. If unresolved, recommend the smallest follow-up investigation rather than switching product scope or researching the job market.

#### Outputs and interfaces

- Create `docs/data-audit.md` as the single public audit report (not another plan), then link it from this plan. Include source/version/date, evidence table, rights matrix, actual sample coverage/schema/statistics or explicit skipped checks, label-origin assessment, category evidence, end-to-end gaps, and recommendation `proceed_to_F1`, `needs_targeted_followup` or `source_unsuitable`. Distinguish observation, publisher claim, inference and unknown.
- In that report provide a reproducible acquisition/inspection recipe using an arbitrary user-selected work directory: exact URLs, byte limits, source order/row limits, commands or a small standard-library snippet actually used, and expected checks. If data was acquired, record acquisition time, byte counts and SHA-256 for each payload, plus completeness and decoding format. If no acquisition was permitted, give a clearly unexecuted recipe and the missing permission evidence, not invented hashes/counts. No pandas requirement and no reusable application scaffold.
- Raw payloads and scratch work may reside in optional `.local/f0/`; they must not be linked as required public inputs, published, or treated as fixtures. Public reproduction must work without this directory. Publish no raw product text unless redistribution rights are established; use aggregate observations and locators instead.
- End the report with a proposed F1 input contract: required raw/provenance fields, separate source labels and review judgments, identity/grouping uncertainties, permitted acquisition envelope still to approve, and the precise next evidence needed. This is a proposal, not a frozen schema or authorized download.
- Update this plan's F0 row to `review`, add actual files/checks/deviations and the recommendation, and update the short [state pointer](../STATE.md). Leave F1-F4 `draft`. Change the decision register only for supported durable conclusions; preserve open decisions otherwise.

#### Acceptance and validation

- The report supports its conclusion with dated primary sources and explicitly states unresolved rights. An unresolved branch is complete as an audit but does not validate the dataset or make F1 ready.
- Every acquired payload has provenance, bounded acquisition evidence and a hash. Re-run the recorded offline parse/count checks against the saved bytes; verify reported denominators and reconcile overlapping pair/single-offer records before combining counts. No acquisition means these checks are explicitly `not run`.
- Schema claims distinguish documented from observed fields. Category recommendation has sample evidence or is explicitly withheld. Identity ambiguity, source-label noise and the lack of a retrieval benchmark are addressed without changing the evaluation contract.
- Check Markdown relative links, report-to-plan consistency, relevant diff and untracked files. Confirm no personal context, machine-specific paths, raw restricted examples or required local-note links entered public files. Inspect `.local/` ignore/tracking state without changing it.
- Handoff names task/revision, changed files, actual commands/results, skipped checks, limitations and one exact next action. No accuracy, production-readiness or human-validation claim.

#### Permissions and unresolved issues

The 2026-10-29 user request explicitly authorized F0 source/terms research and conditional sample inspection within this revision's limits. Source rights remained unresolved, so the documentation-only branch was used. The earlier planning authorization did not execute F0; `ready` alone grants no permission. Full datasets, dependencies, paid calls, provider uploads, infrastructure, Git mutations and external messages remain outside scope.

Open: data-specific rights; sample accessibility and exact schema; exact-variant compatibility; sufficient single-category coverage; reliable identity/supplier metadata; future acquisition size. Escalate only a required scope/identity/evaluation change or new authorization. Otherwise finish the unresolved branch with evidence. Do not silently weaken criteria or make F1 dependent on hidden notes.

### F1 - monitor data preparation and evaluation design
Structural preparation and diagnostic review are implemented through revision 17. The catalog/split proposal and next bounded preparation task are in [revision 18](#f1-catalog-and-split-proposal-revision-18-2026-11-12). Use the hash-identified ALASKA Monitor archive, [current monitor policy](../EVALUATION.md#monitor-identity-policy-v1), and [pilot manifest](../data/alaska-monitor-pilot.json). No new source search or archive is needed.

1. Implement a standard-library loader/validator preserving raw records, source IDs, original assignments, duplicate counts and conflicting memberships. Apply known group quarantines (054/063 structural conflicts; 032/205 pilot disagreements) to trusted-label preparation, without rewriting source data. Test duplicate/conflicting assignments, missing records and preservation of model suffixes using clearly synthetic fixtures.
2. Produce a reproducible, versioned diagnostic set of approximately 100-150 pairs, separating source labels, eligibility, project judgments, rationale and reviewer origin. Include supported positives, confusing variants, missing attributes and contradictions. Sampling limits and any additional chat/raw-data exposure must be explicit in the execution scope; source selection approval is not an unlimited model-service budget.
3. Define reference-record selection, validated identity groups, identity-disjoint development/frozen-test partitions and absent-product construction. Exclude the 41 semantically exposed pilot source groups and linked aliases from the final custom test. Automated structural parsing and fixed sampling are not themselves independent annotation or a frozen evaluation.
4. Obtain independent checking of reference judgments before making final quality claims. AI-only diagnostics may support development but are not human gold. Record original benchmark and custom-protocol results separately.

Acceptance: reproducible preparation command, meaningful offline correctness tests, auditable diagnostic manifest, explicit split/catalog protocol and honest annotation status. F1 is not complete merely because a loader runs; full F2 baseline work starts after these inputs are defined. Revision 22 records the owner-accepted narrowly scoped development-ranking experiment before F1-S; this explicit dependency clarification does not complete or waive F1. Update verified commands in README/AGENTS when executable code exists.

### F2 â€” deterministic baseline
Select a minimal environment/dependency set, with required approval, and document actual setup commands. Implement a reproducible local baseline and meaningful offline tests. Measure candidate recall separately from matching and report difficult cases. API/UI/queues are out of scope.

The owner-accepted first development-only slice is specified in [revision 22](#f2-p-bounded-development-baseline-plan-revision-22-2026-11-18). Its execution remains unselected; completing that slice would not complete full F2.

### F3 â€” current LLM comparison
Select provider/model from current documentation, record explicit budget and call limits, and keep credentials outside artifacts. Compare a constrained LLM decision with the deterministic baseline on equivalent candidates. Include abstention, invalid-output handling and actual cost. Keep held-out data separate from prompt tuning. Do not use the same model as sole ground-truth annotator/judge.

If credentials/budget are missing, offline adapter tests may be prepared when authorized, but F3 remains incomplete. Never substitute mock results for live performance.

### F4 â€” decision
Continue if the problem is assessable, data use is permitted, and results support meaningful quality/cost/reliability trade-offs. Simplify if a baseline wins; change category/scope if ground truth cannot be established. Do not require a custom model to outperform the LLM to justify building a well-evaluated application.

Prepare the next small vertical-slice plan only after inspecting evidence. Preserve failed hypotheses and uncertainty. No invented claim of 99% precision or customer savings.

## Definition of stage completion
- Data/identity limitations and usage terms are documented.
- A reproducible baseline comparison exists, including a genuine LLM run if authorized; otherwise the missing evidence is explicit and this stage is not labeled fully validated.
- Representative failures, split validity and the chosen approach are explained with evidence.
- The next stage has a bounded scope based on observed results.

## Execution evidence
Planning only, 2026-10-28: read the required project documents and explicitly requested local context; inspected file inventory, clean Git status, base commit, local ignore/tracking and runtime commands recorded above. Inspected the primary pages linked in F0. No data payloads, installs, paid calls, application code or Git mutations. Changed this plan and `docs/STATE.md`; no durable architecture decision changed.

## Review
Planner self-check only; no independent model or human review. Review F0 artifacts for identity semantics, rights, leakage and label provenance before making F1 ready.

Planning validation: inspected the full relevant diff; `git diff --check` passed (Git emitted only LF/CRLF conversion notices). A standard-library check confirmed relative Markdown links resolve in both changed files and no absolute user paths were added. Inspected public text for personal content and unsupported claims. Git status showed only the plan and STATE modified; `.local/` remained ignored and untracked. Application tests and dataset checks were not run because neither implementation nor data exists.

## F0 execution evidence (2026-10-29)

- Task/revision: F0, revision 2. Output: [data audit](../data-audit.md), recommendation `needs_targeted_followup`. Status `review`; F1-F4 remain `draft`.
- Changed files: `docs/data-audit.md` (new), this plan, `docs/STATE.md`. No decision/evaluation contract changed.
- Read root AGENTS, STATE, this revision and all F0 input documents. Inspected actual repository root, tracked inventory and initial clean status. Current base is `1a4292e`, superseding the planning-time base observation. `py -3.12 --version` returned Python 3.12.4. No personal notes read.
- Source checks: read publisher documentation, repository README/LICENSE, WDC home licensing and earlier corpus documentation; report records exact URLs and dated evidence. Used curl to inspect HTML example links without opening payloads. Initial sandbox curl failed with exit 6 (DNS); identical read outside the sandbox succeeded with exit 0. No sample requests or downloads.
- Result: no applicable data-specific grant established for local inspection. Documented schema remains unobserved. No category chosen, source rejected or alternative audited. No payload hashes, counts, identity diagnostics, overlap reconciliation or offline parse checks: all explicitly not run due to the rights gate.
- Deviation: none from the permitted documentation-only branch. Source review was bounded and completed within the 2-3 hour maximum; no exact elapsed-time measurement claimed. The report supplies an unexecuted conditional acquisition recipe, not tested downloader code.
- Validation: relative Markdown links in all three changed documents resolve; no required local-note links or absolute user paths. Public text inspected for personal context, restricted raw examples and unsupported claims. `git diff --check` passed. Full tracked diff and new report inspected; final status lists only the three intended files. `git ls-files -- .local` returns no tracked files; `git check-ignore -v -- .local/f0/probe` confirms the existing ignore rule. No application tests or dataset checks run.
- Validation tooling correction: the first ad hoc path check falsely matched `https:/` as a drive path and stopped before link checks. Added a preceding-letter boundary, verified URL/drive examples and reran the complete check successfully. No document content was changed to bypass the check.
- Review performed: author/model self-check only; no independent or human review. Rights, exact-variant compatibility, sample accessibility, category coverage and supplier provenance remain unresolved.

## Handoff

Source selection is closed at revision 9: ALASKA Monitor and identity policy v1 are accepted for bounded local feasibility. F0 remains historically done; F1 data preparation is ready, not complete. Execute the F1 tasks above using the audit and pilot manifest. No publisher contact, additional source search, paid calls or raw redistribution is required or authorized.

## F0 artifact review (2026-10-29)

- Verdict: accepted for the explicitly permitted documentation-only branch; no blocking findings. F0 is `done`; F1-F4 remain `draft`, and `needs_targeted_followup` remains the recommendation.
- Checked the report against revision 2 acceptance criteria, the evaluation contract, decisions, workflow and documentation policy. Reopened primary sources S1-S5; the documented schema, label-origin/noise statements, offer-disjoint protocol and software-license scope support the report's bounded conclusions. No data-specific permission was established in these sources; this is not a finding that use is prohibited.
- Validation: inspected the tracked diff and full new report; `git diff --check` passed. A Python standard-library check passed for all 14 relative links in the three changed documents and found no absolute drive paths or required local-note links. Git status showed only the intended three documents; `.local/` has no tracked files and its probe path matches the existing ignore rule. Public content was inspected for personal context, raw restricted records and unsupported results.
- Limits: this is model-assisted artifact review, not human validation or a retrospective verification of all prior actions/time spent. No sample endpoints were requested, no payload acquired and no application or dataset tests run. The conditional acquisition procedure remains unexecuted. Rights, exact-variant compatibility, category coverage and supplier provenance remain open.
- Review changes: recorded this verdict and updated the state pointer; the audit evidence and evaluation criteria were preserved. Next action is the targeted rights follow-up specified above.

## Revision notes
- Revision 5 (2026-10-30): completed the separately authorized ten-pair semantic review in this chat; preserved source labels, F0's historical acceptance and F1-F4 draft status. No identity policy, category or evaluation contract selected or changed.
- Revision 3 (2026-10-29): completed the separately requested, documentation-only rights follow-up below; preserved F0's accepted review and F1-F4 draft status. No acquisition authorization or evaluation criteria changed.
- Revision 2 (2026-10-28): bounded F0 with primary-source leads, observed environment, conditional sample limits, reproducible outputs, negative-result path and explicit acceptance/handoff. Later tasks remain coarse; no feasibility execution claimed.
- Revision 1: documentation/publication boundary clarified; technical scope unchanged. No feasibility work has been executed.

## Targeted rights follow-up execution (2026-10-29, revision 3)

- Authorization/scope: at most 60 minutes of public documentation/terms research and updates to the existing audit, plan and STATE for the exact `sample_pairwise.json` and `sample_multi.json` URLs. The user prohibited both payload requests even if rights were confirmed, other data/archive downloads, contact, accepting terms, installs, paid calls, Git mutations, F1 and delegation. No personal notes read. One writer throughout.
- Starting reality: read AGENTS, STATE, the complete active plan, audit and documentation policy. Git HEAD was `1a4292e`; STATE and this plan were already modified, and the audit was already untracked. Inspected their content and tracked diff; preserved these existing F0/review changes. No implementation or dataset artifacts appear in the tracked inventory.
- Approach: reuse S1-S5; investigate publisher statements, research-purpose scope, the documented upstream chain and official explanations. Assess local inspection independently of later publication, redistribution and provider uploads; do not require a general-purpose license for the narrow activity.
- Checks/results: audit S6-S11 records publisher sections, exact href confirmation, PDC2020 and structured-data provenance, Common Crawl FAQ/ToU (dated March 7, 2024), authors' release announcement/paper, website repository README/root and benchmark license. Public searches and the issue/group views supplied no sufficient applicable grant. Access failures and limited issue/group coverage are recorded in the audit, not treated as negative proof. Documentation-only curl failed with sandbox DNS exit 6 and succeeded outside it with exit 0; no sample endpoint requests.
- Outcome: `unresolved` for local acquisition/inspection of both examples. Research invitations are positive evidence; upstream research-only scope and separate owner rights do not establish the needed downstream basis. Recommendation remains `needs_targeted_followup`. No category selected or data suitability established. F0 remains `done`; its historical artifact review is unchanged, and F1-F4 remain `draft`.
- Boundaries: no data acquired, parsed, hashed or inspected; no application/data tests run. No alternative dataset audit, legal-exception analysis or comprehensive historical-terms review. Existing acquisition recipe remains conditional and unexecuted. Stop after concrete leads rather than fill the timebox with repeated generic searches.
- One next action: project owner to request written WDC clarification for the two exact URLs, local storage/offline research inspection, applicable conditions and underlying merchant-content rights, using the audit's final next-action scope and existing F0 limits. No agent contact without separate authorization. Record the response in the audit before any separately authorized download task.

- Completion validation (2026-10-30, resumed after usage-limit interruption): inspected the complete audit and relevant tracked diff; 14 relative Markdown links resolve, with no required local-note links or absolute drive paths. Report/plan/STATE agree on unresolved rights, the next action and F0 done/F1-F4 draft. `git diff --check` passed; the untracked audit was also checked for trailing whitespace. Git status contains only the same three intended documents. No application or dataset tests run. Research evidence remains dated 2026-10-29; resumption only completed documentation validation, without new source research. The interruption is not counted as active research time.

## Bounded sample inspection (2026-10-30, revision 4)

User decision: retain WDC and the existing exact-variant project. The user authorized the proposed next step after discussion of unresolved rights: local acquisition and inspection of only the two publisher examples within F0 limits. This supersedes the previous task's payload prohibition and the unresolved-rights stop rule for this bounded inspection only. Rights remain `unresolved`; user authorization is not a data license. Do not publish raw records, send them to a model API, acquire archives or begin F1. Preserve the accepted F0 review.

Approach: verify publisher hrefs; download with standard-library bounded reads (1 MiB per response, 2 MiB total, 5 MiB decoded), reject redirects and compression/archives, record metadata and hashes, then parse locally and inspect at most 50 rows per file. Report structural aggregates without raw text. Reparse saved bytes offline. Update the existing audit and state; no dependency installation.

- Actual result: both HTTP 200 JSONL examples acquired, 55,960 + 33,135 = 89,095 bytes; 50 PW and 50 MC rows, 141 combined unique offers and 127 clusters, six overlapping IDs and no conflicting payloads. Hashes, UTC acquisition times, nullable schema and diagnostic probes are in the audit. Initial sandbox DNS failure consumed zero bytes; approved execution outside the sandbox succeeded.
- Local artifacts: a new ignored `.local/f0-inspection-20261030/` directory contains the acquisition script, failed zero-byte attempt metadata, successful original payloads/metadata and structural summary. No pre-existing local notes were read. The executed acquisition script is embedded in the public audit for reproduction with an arbitrary work directory; raw records are not versioned.
- Validation: independent offline reparse verified hashes, byte/row counts, pair-ID uniqueness/composition and combined offer/cluster counts. Inspected relevant diff and complete audit; relative links and whitespace checked. No application tests, fault-injection tests or model calls. No evaluation contract or identity policy changed.
- Limitation/deviation: the ten diagnostic cases received deterministic evidence probes only; raw-text semantic review and category selection remain pending. No human-reviewed labels or exact-variant correctness claimed. Research-only local inspection does not establish redistribution/provider rights.
- Next action: owner locally reviews PW rows 1-10 for exact-variant identity and ambiguity, separately from source labels, before a larger diagnostic acquisition is proposed. F1-F4 stay draft. This sample follow-up is ready for review with the semantic limitation explicit; the historical accepted F0 review is unchanged.

- Review support: generated an optional local HTML worksheet with the first 10 pairs, escaped raw values and initially collapsed source labels. It does not save judgments and is not a public artifact. The public procedure can regenerate the same rows from the hash-identified examples.

## Bounded semantic follow-up (2026-10-30, revision 5)

- Authorization: read only the specifically named local pair payload/metadata and optional HTML worksheet; analyze exactly PW physical lines 1-10 in this chat. No personal notes, additional models/services, downloads, merchant pages, installations, paid calls, delegation or Git mutations. The worksheet was not needed or read. This adds no license or broader acquisition permission.
- Starting reality: Git HEAD `fb94af5`; initial working tree clean. Read AGENTS, STATE, active plan, audit, evaluation contract and referenced project brief, decisions, workflow and documentation policy. Existing committed evidence and the historical F0 artifact-review verdict were preserved.
- Method/result: recomputed PW SHA-256 and byte length, matching audit and metadata (55,960 bytes); confirmed 50 physical lines and read only attributes from lines 1-10 before row-level supervision. Fixed nine `different_variant` and one `insufficient_evidence` judgments, then compared labels/cluster equality/flags. Required audit pre-reading disclosed aggregate labels, so this was not fully blinded. The audit is the source of truth for all ten hash/line/pair-ID locators, evidence and comparisons. No label corrections or human/gold claims.
- Findings: model/capacity/product-type/form-factor/design differences support the nine negative judgments. Line 5 lacks a defined left sellable item; its divergence from source 0 concerns insufficient evidence, not a proven source error. Compatibility mentions are not sold-item identifiers. Internal attribute contradictions in lines 4/10 do not affect their product/model mismatch. Category remains open; the all-negative, consecutive tiny sample cannot validate positives or dataset/system quality and must not be used for tuning.
- Changed files: existing audit, this plan and STATE only. No application, tests, dependency or decision/evaluation-contract changes. This completes the selected semantic follow-up, not F1 or a new acceptance review of F0.
- Validation: inspected the full relevant diff and public summaries for raw restricted text, personal content and unsupported claims. All 14 relative Markdown links resolve; no absolute drive paths or required local links in the three documents. Assertions confirmed ten ordered judgment rows, consistent revision/recommendation/next-pair pointers, F0 done and F1-F4 draft. `git diff --check` passed; status contains only these three intended documents. `.local/` has no tracked files and the pair payload matches the existing ignore rule. No application tests or probabilistic evaluation were run; no such implementation changed.
- Next exact action: obtain the owner's answer for line 5 / `67017951#5303451`: exclude family/editorial records with no sellable identity from future inputs, or retain them as `insufficient_evidence`? Record the answer in the audit before proposing further diagnostics. No larger sample is needed for that clarification and none is proposed or fetched now. Rights, positive-pair evidence, category coverage and offer-to-catalog design remain unresolved.

### Follow-up verification (2026-10-30)

- Verdict: no blocking findings in revision 5's bounded semantic report. Compared all ten rationales against the saved first ten PW records; the nine negative judgments and the unresolved sellable identity in line 5 are supported. This is a further AI review with prior access to the report and source labels, not blinded or human validation.
- Repeated checks: payload SHA-256 and 55,960-byte length match metadata and audit; 50 physical lines; all ten ordered locators, source labels, unequal clusters and hard-negative flags match. All 14 relative document links resolve; no absolute drive paths in the three changed documents. Relevant diff inspected and `git diff --check` passed. Local payload remains ignored and no local files are tracked.
- Scope: documentation and saved evidence verification only; no application tests, new downloads, live source-rights research or quality evaluation. Historical execution order and authorization are recorded provenance, not independently reconstructed by these checks. F1-F4 remain draft; the next action above is unchanged.

## Eligibility policy adoption (2026-10-30, revision 6)

- Authorization: owner explicitly delegated selection and adoption of the recommended eligibility rule. Adopted D15 / policy v1 in the decision register and evaluation contract; no further approval is pending for this rule.
- Result: exclude confirmed editorial/family records without a sellable item, preserve raw evidence and exclusion reasons, retain incomplete offers and uncertain eligibility. Report exclusions and both eligible-input and all-input automation denominators; freeze policy before final testing.
- Case resolution: PW line 5 left offer `67017951` is excluded from future eligible offers as `editorial_without_sellable_item`. Historical pair judgment `insufficient_evidence`, source label and ten-pair totals are preserved. This supersedes revision 5's pending owner question; it is not human annotation.
- Scope: documentation only; no runtime filter, data edits, new acquisition, paid calls or Git mutations. F0 remains done and F1-F4 draft. Prior working-tree changes were preserved.
- Validation: inspected the policy changes and affected audit/state/plan text; all 18 relative links across the five changed documents resolve, including the eligibility section target. Confirmed ten historical judgment rows and unchanged F0/F1-F4 statuses. `git diff --check` passed; no application tests apply to this documentation-only change.
- Next action: prepare the bounded diagnostic proposal described in the audit; rights, category selection and evaluation design remain unresolved.

## Remaining-sample diagnostic proposal (2026-10-30, revision 7)

Historical proposal status: prepared before authorization; execution subsequently completed below. Starting commit `8e1cc12`, clean working tree. The user requested the recorded next step: preparation of a bounded diagnostic proposal. Earlier chat semantic authorization covered exactly ten pairs; this proposal explicitly requests extending it to the remaining saved PW rows. Rights remain unresolved; this is no new license or acquisition authorization.

### Question and scope

Can the existing example provide supported same-variant cases and confusing different variants within one candidate category, or is its coverage insufficient? The audit reports 46 source-negative and four source-positive pairs overall, with ten negatives already reviewed. Thus the remaining 40 rows contain four source positives and 36 negatives; these are sampling facts, not trusted exact-variant judgments.

- Input: saved `sample_pairwise.json`, 55,960 bytes, SHA-256 `8c023e0f5571a95a833c431cb94d0f909db3c4bc6e0993d01c5b7488e356d90b`, and its acquisition metadata. Verify hash and 50 physical lines before reading attributes.
- Maximum new semantic exposure: physical lines 11-50, 40 original pairs / 80 offer occurrences, processed in four batches of ten in source order. Include every row, even if excluded or unresolved; do not replace difficult cases. Reference previous lines 1-10 only through the existing audit.
- Zero new dataset downloads, merchant-page visits, external-service calls, paid calls or installations. No MC payload inspection or synthetic/cross-row pair construction. Analysis uses this chat; do not describe that as offline-only processing. Local scripts may use the existing Python standard library.
- Publish original summaries, counts and hash/line/pair/offer locators only; preserve raw payloads locally. No raw titles, descriptions or merchant contact data in versioned artifacts.

### Review procedure

1. Separate row-level supervision (`label`, cluster IDs and hard-negative flag) from the attribute view. Review brand/title/description/price/currency first. Prior knowledge of aggregate labels and previous judgments prevents a fully blinded claim.
2. For each side, record observed product type and eligibility under D15 v1: eligible, excluded with evidence, or uncertain. Missing attributes alone do not justify exclusion. Product types are analyst observations, not source category metadata. Preserve identity-bearing conflicts and distinguish compatible devices from sold items.
3. Record `same_variant`, `different_variant` or `insufficient_evidence`, decisive attributes and remaining uncertainties before comparing source supervision. A positive requires evidence of the same specific sellable model/configuration and resolution of observed capacity, form-factor, pack, condition or other relevant variant distinctions. Shared brand/family, absence of a contradiction and source label 1 are insufficient. If a new category-specific identity decision is necessary, retain `insufficient_evidence` and list the decision for F1 instead of inventing a policy.
4. For an excluded side without a defined sellable item, retain the historical/source pair and record an unresolved identity judgment separately from eligibility. Do not count exclusion as a correct negative or catalog absence. Record assessment origin as AI-assisted, never human/gold annotation.
5. Compare source supervision after each batch's judgments. Report discrepancies as evidence disagreements, not automatic label corrections. Define confusing negatives from observed shared product type/family and a decisive variant conflict, not from the source hard-negative flag alone.
6. Aggregate all 50 pairs with separate previous/new counts. Deduplicate offers by ID for eligibility counts; report pair occurrences separately and flag repeated identities. Preserve all exclusions and uncertain cases, with explicit denominators. Do not compute matching accuracy or treat these annotations as gold.

### Category recommendation and stopping rules

Produce one coverage table by observed product type: pair count, unique offer count, source-label mix, the three review judgments, eligibility exclusions/uncertainty and confusing-negative count. Cross-type pairs remain a separate slice and do not inflate within-category coverage.

Recommend at most one category for further investigation only if it contains at least two supported positive pairs and two confusing negative pairs with clear sellable identity evidence, and those pairs are not merely repeated unordered offer-ID combinations. This is a pragmatic discovery threshold, not statistical validation or an F1 acceptance criterion. Report distinct identities and any correlation even when the threshold is met. Prefer the category with more supported positives, then more confusing negatives; break ties by first occurrence. Do not combine unrelated types to reach the threshold. Owner confirmation is required before adopting the category or its final identity rules.

If no category meets this threshold, report insufficient category evidence and the precise missing slice; stop without downloading or searching for more data. If hashes/schema/counts disagree with the recorded input, stop and report the discrepancy. Ambiguous cases are retained, not a reason to expand the sample. A category recommendation alone cannot make F1 ready: rights, independently checked labels, sufficient diagnostic coverage, identity grouping and offer-to-catalog design remain prerequisites.

### Outputs, validation and handoff

- Update the existing audit with 40 locatable judgments, eligibility evidence, category coverage, limitations and one next action. Update this plan and STATE; create no second audit or application scaffold.
- Reconcile exactly 50 historical-plus-new pair rows, source-label counts and unique offer counts against the saved payload. Validate locators, category totals and exclusion denominators; check public text, relative links and `git diff --check`.
- Keep all inspected identities outside a future custom frozen test and prohibit prompt/threshold/model tuning on this unknown-split sample. No baseline implementation, quality metric, source-label correction or F1 execution follows automatically.
- Proposal preparation performed documentation inspection only; no new raw records were read and no semantic judgments were added. The existing evaluation contract and D15 were preserved.
- Preparation validation: inspected changed scope and handoff text; 17 relative links resolve and the new proposal anchor exists. Confirmed revision 7, F0 done/F1-F4 draft and the unchanged ten historical judgment rows. `git diff --check` passed. No application tests or data-quality evaluation were run.
- Next exact action: obtain authorization to read and analyze PW lines 11-50 in this chat under the bounds above despite the recorded unresolved rights, then execute this proposal. No additional service or acquisition permission is requested.

### Authorized execution and result (2026-10-30)

- Owner explicitly approved the further analysis. Scope: saved PW lines 11-50 in this chat under revision 7, preserving unresolved rights and prohibiting new acquisition/additional services. Starting HEAD `8e1cc12`; the three existing proposal edits were preserved.
- Verified saved metadata, H SHA-256, 55,960 bytes and 50 physical lines. Reviewed four ten-row batches, recording attribute judgments before reading each batch's supervision. Prior aggregate knowledge prevents a blinded claim. No previous raw lines 1-10 were semantically reread; their existing audit summaries supplied historical types/eligibility. No MC attributes or personal notes were read.
- Result: new 35 different / 5 insufficient; combined 44 different / 6 insufficient / 0 same across 50 pairs. All four source positives remain unresolved because configuration or bundle evidence is missing. Row 36 adds uncertain eligibility, not exclusion. D15 yields 95 eligible, one uncertain and one excluded unique offer among 97 (96 retained); occurrence counts are 98/1/1 among 100. No source labels changed or gold/human validation claimed.
- Category outcome: none meets the predeclared two-positive/two-confusing-negative discovery threshold. The audit contains 40 new locators/rationales, category counts, repeated-ID accounting and explicit missing evidence. No rule or threshold was relaxed, no category selected and no F1 work executed.
- Local scratch records fixed judgments before supervision comparison; public reproduction needs the hash-identified sample and documented procedure, not those scratch files. No code/dependencies, additional services, downloads, merchant visits, paid calls or Git mutations.
- Validation: checked all 50 public locators/judgments against saved records and fixed assessments; verified 46/4 source labels, cluster equality, 50 unique unordered pairs, 97 unique offers and identical repeated-ID payloads. Category totals and eligibility denominators reconcile. All 16 relative links in changed documents resolve; no absolute drive paths or full raw titles/descriptions in the new report. Local scratch files are ignored and no local files are tracked. Inspected report/state/plan changes; `git diff --check` passed. No application tests, live source research, human annotation or probabilistic quality evaluation were run.
- Next action: documentation-only comparison of bounded WDC continuation versus one alternative for permitted use and category-specific positive/negative variant evidence. No automatic expansion of acquisition. F0 remains done and F1-F4 draft.

## Documentation-only source comparison (2026-11-01, revision 8)

- Scope/authorization: user requested the recommended next step. Compare WDC continuation with exactly one alternative, ALASKA, using primary documentation only. Starting HEAD `49da153`, clean working tree. No dataset downloads, raw-record inspection, external messages, installations, paid calls, delegation or Git mutations.
- Approach: recheck WDC publisher documentation and repository license; inspect ALASKA author's repository README/LICENSE and paper. Compare category access, label provenance, variant evidence, catalog/split work and rights. Keep publisher claims separate from measured local evidence. This task does not adopt a category or change D01/D15/evaluation requirements.
- Result: the audit records dated sources and recommends ALASKA Monitor for conditional investigation rather than a larger mixed-category WDC sample. Its technical promise does not establish exact-variant ground truth. MIT scope for merchant-derived records and the canonical archive/version need clarification; observed main/master README download links differ. Archive endpoints were not fetched.
- Validation: inspected the relevant diff and source-backed claims; 16 relative links resolve, 50 historical judgments are preserved, and F0/F1-F4 statuses are unchanged. `git diff --check` passed; only the audit, plan and STATE changed. No local files are tracked. No application tests or dataset checks apply to this documentation-only task. The GitHub main tree page returned a tool cache error; raw README/LICENSE and the paper were readable. No archive availability or license completeness is claimed.
- WDC is retained as historical diagnostic evidence, not declared generally unsuitable. No category passed the prior local threshold; documentation cannot substitute for that validation. F0 stays done and F1-F4 draft.
- Next exact action: owner obtains the narrow ALASKA clarification using the unsent draft in the audit (license scope, canonical archive and label granularity). Sending requires explicit authorization; no message was sent. After a response, define a bounded acquisition/inspection task rather than silently extending the WDC exception to ALASKA.

## Final source inspection (2026-11-01, revision 9)

Authorization: owner approved ALASKA inspection and delegated the steps needed to close source selection. This supersedes the pending publisher-contact gate and permits one Monitor archive plus local parsing and a 30-pair analysis in this chat. No author contact is required. This is a bounded student-project decision, not a new data license or permission for raw redistribution, paid services or further provider uploads. Existing uncommitted comparison edits are preserved.

Pre-inspection approach:
- Download one Monitor archive from the author's linked hosting, at most 8 MiB transferred; allow at most 128 MiB decompressed tar stream and 25,000 members, at most 1 MiB per data member. Inspect members without extracting paths; no code in the archive is executed. Record endpoint, time, bytes and SHA-256. A data-only metadata request may pin the publisher revision.
- Apply monitor identity policy v1 below before reading sample records. Parse the ER ground truth, retain provenance and contradictions, and select 15 within-entity pairs across distinct entities/sources plus 15 lexically similar between-entity pairs. Fix the sample before semantic judgments; no replacing ambiguous cases. Seed 20261101 and exact selection details will be recorded with the results.
- Accept the source for feasibility if the sample supplies at least two supported positives from distinct source entities and two supported confusing negatives, with traceable annotations and usable identity-bearing attributes. This is a discovery gate only, not precision certification or completed F1. Otherwise give a final unsuitable/limited verdict without another source search. Do not relax the gate after inspection.

Monitor identity policy v1 (fixed before inspection):
- Target the exact monitor catalog variant, not an individual physical unit or merely a family. Preserve brand, complete model/part number including suffixes, size, resolution, refresh rate, panel/touch configuration, color and explicitly sold bundle/quantity/condition.
- Matching explicit manufacturer and complete model identifiers on both sides can support `same_variant` when identity-bearing evidence is consistent. Case, spacing and formatting-only punctuation may differ; do not drop suffixes or equate distinct part numbers without evidence. A compatible-device mention is not a sold-item identifier.
- Do not require every possible specification to be repeated once the complete model is established. Missing price, an incidental specification or condition on both sides is not alone a contradiction or an automatic abstention. This does not label the items new or invent accessory contents. The evaluation is catalog-variant linkage, not verification of identical commercial terms.
- An explicit variant/condition/bundle qualifier on one side whose compatibility cannot be established on the other requires `insufficient_evidence`. Conflicting complete models or explicit variant attributes support `different_variant`. Material internal contradictions, truncated identifiers or unresolved suffix equivalence require `insufficient_evidence`; price alone never decides.
- Apply D15 separately. Source entity IDs remain supervision, never identity evidence. Preserve benchmark labels and record AI judgments independently. This clarifies future monitor evaluation; it does not relabel the historical WDC review.

### Revision 9 execution outcome

- Download succeeded from the publisher-linked GitHub archive: 3,704,214 bytes, SHA-256 recorded in the audit. Initial sandbox DNS failure transferred zero bytes; approved curl retry succeeded. Decompressed tar and member sizes stayed within bounds; no archive paths were extracted or executed.
- Structural parser found 16,662 JSON records and 2,342 ER rows. Exact duplicate assignments account for 60 rows; nine records have conflicting membership in groups 054/063. Initial no-conflict assertion failed, and raw CSV rows reproduced the issue. Quarantining both full groups (10 records) before selection is the material pre-sample deviation; source data and failure evidence are retained.
- Fixed selection: seed 20261101, 15 cross-source within-entity pairs plus 15 title-Jaccard between-entity pairs. Manifest fixed before semantic review. The latter all happen to be same-source and are biased by boilerplate; no cross-source performance claim. 59 records / 41 source entities were exposed semantically.
- Result: 4 same, 17 different, 9 insufficient across 30 pairs. Within-source-group stratum: 4/2/9; between-group: 0/15/0. Two source-positive contradictions additionally flag groups 032/205 for trusted-label quarantine; they remain in pilot totals. Eligibility: 57 eligible, 2 uncertain retained, 0 excluded unique records. All judgments are AI-assisted, not blinded or human gold.
- Gate passed without changing its two-positive/two-confusing-negative threshold. D16 selects ALASKA Monitor for feasibility and D17 adopts monitor identity v1. Source discovery is closed; noisy annotations require subset review, not automatic rejection or another source hunt. Previous WDC judgments are preserved.
- Changed artifacts: existing audit, evaluation contract, decision register, plan and STATE; new public pilot manifest contains only locators, hashes and original summaries. Raw archive/scratch data remain local. No application, dependency, paid call, external message or Git mutation.
- Validation: a separate archive pass replayed all 30 selections, verified archive/record hashes and source assignments, reconciled counts and confirmed the discovery gate. All 25 Markdown relative links/anchors resolve; 50 WDC rows remain unchanged. Reviewed relevant changes and public manifest; `git diff --check` passed. No application tests or probabilistic evaluation. A documentation edit initially failed because an old heading contained mojibake; retry matched its stable heading prefix and preserved unrelated historical content.
- Next action: implement F1 loader/validator and diagnostic preparation as specified above. Do not reopen publisher-contact or generic rights research as a prerequisite under the owner's accepted bounded scope. Public redistribution and later external-provider processing remain separate decisions.

## F1 structural preparation (revision 10, 2026-11-04)

Implement a bounded standard-library archive reader, preserve source rows and raw attributes, separate quarantines and review candidates, and verify the JSON CLI against synthetic failures and the audited archive. Pair sampling and evaluation design remain pending.

Verified with Python 3.12.4 and no dependencies. The CLI reproduced the audited hash and all requested counts, including nine conflicting records and zero missing references. Full-group exclusions cover ten records for membership conflicts and seventeen for AI-assisted disputes. The 2,246 remaining assignments require substantive review. The local report contains identifiers and aggregates only.

Four offline synthetic tests passed, including malformed inputs and all four resource limits. The first sandbox run could not create fixture files in the temporary directory. The same command passed with temporary-directory access. Next, specify reproducible strata and sample 100-150 diagnostic pairs for independent review. Keep pilot exposure separate before designing catalog and identity-disjoint splits.

## F1 diagnostic selection (revision 11, 2026-11-04)

Fixed 120 cross-source pairs from the audited archive and loader candidates. Exclude both structural and disputed groups, exact pilot pairs and reused endpoints. Select sequential quotas of 40 with deterministic SHA-256 ordering. Within-group sparse anchors have the fewest raw fields first. Between-group anchors take their highest nonzero title-token Jaccard partner. The remaining within-group pairs use hash-ranked anchors and partners. These proxies seek missing evidence, confusing variants and possible matches. Actual identity, contradictions and eligibility require review. The quotas do not estimate population prevalence.

The [manifest](../data/alaska-monitor-diagnostic.json) contains only locators and audit metadata. Left/right flags distinguish previously inspected records from membership in previously inspected source entities. Six pairs touch a pilot record and 33 touch a pilot entity, including those six. No raw attributes were sent to a reviewer or additional service. The [CLI](../../README.md#run-locally) emits an interleaved worksheet without audit fields.

Validated archive replay, all source assignments, quarantines, exposure flags, quotas, 240 unique records, zero pilot pair repeats and worksheet alignment/blank annotations. An initial verification script used the wrong loader field name; rerunning against the preserved assignments passed. Next action is independent substantive review. Catalog construction and final identity-disjoint splitting are deferred.

## F1 returned worksheet (revision 12)

The owner supplied a first AI review from a separate chat and project. Preserved the received CSV locally (SHA-256 `e9e2849b3e41fbf91c4f1231b8dd9304497579167f5839b75f5986a986bef018`). All 120 manifest IDs appear exactly once, with complete answers and allowed categorical values. All 240 eligibility assessments are eligible. The CSV establishes the reported judgments; reviewer isolation and semantic correctness were not independently verified.

| Source stratum | Same | Different | Insufficient |
| --- | ---: | ---: | ---: |
| Within sparse | 9 | 4 | 27 |
| Within general | 10 | 5 | 25 |
| Between title overlap | 0 | 38 | 2 |

Pilot exposure (same/different/insufficient): shared pilot record 3/2/1, pilot entity only 3/11/13, neither 13/34/40. Next, adjudicate nine explicit within-group disagreements (D023, D025, D033, D034, D036, D040, D056, D058, D072) against the offers and D17. Preserve the 54 insufficient judgments separately. Source assignments and quarantines remain as recorded. Final split design is deferred.

## F1 disagreement adjudication (revision 13)

Scope: AI-assisted, unblinded second assessment of the nine source-positive / reviewer-different rows only. The pinned review CSV hash, archive hash, manifest IDs and both original record objects per case were checked locally. Field-specific probes extracted identifiers and relevant qualifiers. No external lookup, new provider call for raw records or human verification. The first review remains immutable.

| Pair | Source entity | D17 assessment | Decisive evidence or unresolved question |
| --- | --- | --- | --- |
| D023 | 161 | different_variant | The left feature block and right manufacturer part field give distinct complete Acer codes ending in .003 and .001 despite the shared V196WL model. |
| D025 | 002 | different_variant | The left title identifies E779029 and the right MPN identifies E700813 within the 1515L family. |
| D033 | 021 | different_variant | Both titles name 1739L but specify distinct Elo identifiers E734455 and E012584. |
| D034 | 192 | different_variant | The W2072a titles specify different HP product codes A3M50AA and B5M13AT. |
| D036 | 156 | insufficient_evidence | Both name U2713HM. Left product colour is black while right case colour is silver. The fields can describe different surfaces of one monitor; a distinct configuration is unresolved. |
| D040 | 075 | different_variant | The left title offers a lot of five Grade A monitors. The right names a Grade C monitor stand. Multiple compatible model references cannot establish the same sold item. |
| D056 | 114 | different_variant | The left title gives M170 and part code 41 91377 117; the right model and MPN give M1700SS and 11-91378-227. |
| D058 | 105 | insufficient_evidence | Both name L1710. The right title explicitly says quantity two; the left does not establish sold quantity. A singular model name alone does not establish a one-unit bundle. |
| D072 | 163 | different_variant | Both MPN fields give complete V246HL codes with different endings, .004 and .005. |

For subsequent trusted-label preparation, hold source entities 161, 002, 021, 192, 075, 114 and 163 out of automatic same-identity grouping. This is a conservative group-level hold, not a blanket different-variant label. Keep D036 and D058 unresolved at pair level. The versioned sampling input and its original quarantine remain fixed for replay. Apply these later holds separately when building a reviewed set. The other 111 first-pass judgments were carried forward without re-review. The resulting diagnostic tally is 19 same, 45 different and 56 insufficient. Next, independently check the 19 provisional positives before using them as reference links. Catalog and final split remain pending.

## F1 independent review packet (revision 14)

Prepared a local packet with all 19 first-pass positives and ten masked controls. All nine within-group first-pass negatives were excluded by the adjudicated-case exclusion, leaving no eligible within-group negative controls. Therefore the five different-variant controls come from the between-group title-overlap stratum. The five insufficient-evidence controls come from within groups. Controls are masking material, not an accuracy sample.

Using revision 12 judgments and the frozen diagnostic IDs, take the first five per control pool in ascending SHA-256 order of the UTF-8 string `f1-r14-v1|control|ID` (substitute the original ID). Interleave all selected IDs by the same ranking with `order` replacing `control`; assign R001 through R029. Keep the mapping and first judgments outside the reviewer packet.

Reopened the ZIP and checked its three entries, all 58 original offer objects and side orientations against the pinned archive and manifest, all 29 blank worksheet rows, control quotas, excluded IDs and the separate comparison key. Both generated files are Git-ignored. Next, obtain the completed worksheet from a reviewer without prior results and compare it using the private key.

## F1 second AI review (revision 15)

Pinned the returned CSV locally, SHA-256 `c8966d6ef5fc284bd124115552e197a4c70a5d10594112e0b6ec4ed8e8f892ae`. The 29 unique IDs matched the worksheet and private key. All fields were populated, all origins AI, and all 58 eligibility decisions eligible. Reviewer isolation was not independently verified.

Fifteen provisional positives received a second same-variant judgment. The cited model identifier occurs on both sides of each pair. These are AI-supported diagnostic links, pending independent human verification. Pair and shared identifier: D011 EA193MI-BK, D013 E178FPB, D019 I2367FH, D024 PA249Q, D049 E241i, D066 P2214H, D070 U2913WM, D073 U2414H, D076 VG278HE, D078 VK278Q, D079 PQ321QE, D085 S2440L, D092 25UM65-P, D105 P2314T and D112 V226WL (also matching UM.EV6AA.002).

Hold four pairs out of reference links pending adjudication. Both reviewers identify the same monitor models. For D035 and D065 the second reviewer questions service duration, for D068 whether both offers include the same service coverage, and for D099 whether the reported operating and maximum power figures are comparable. The second judgments are insufficient evidence in all four cases. Explicit service bundles versus ordinary warranty language, and the materiality of power measurements, need a D17 check before changing the first labels.

All ten masking controls reproduced their first judgments (five different and five insufficient). This purposive comparison does not estimate accuracy. Keep revision 13 decisions intact and defer final splitting.

## F1 four-case adjudication (revision 16, 2026-11-12)

Historical outcome: revision 17 below supersedes the D035/D065 holds and closes the service-policy question. This section preserves the evidence, reasoning and totals under the prior policy.

Scope: local, unblinded AI-assisted adjudication of D035, D065, D068 and D099 only, under unchanged D15/D17. Both original review CSVs remain immutable: each first judgment is `same_variant`, and each second judgment is `insufficient_evidence`. The decisions below form a separate adjudication layer; they are neither human verification nor a final gold set. No external lookup, additional service processing, final split or Git mutation was performed.

Integrity: recomputed the archive SHA-256 against acquisition metadata and the diagnostic manifest (`9084b8998d5afa283865dfcf8e1f3cc4137f6befbe431903a4d83df4b3f7b45d`) and both CSV hashes recorded in revisions 12 and 15; all matched. Replayed the complete 120-pair manifest with the existing loader/selector and obtained exact equality. Checked the 120 first-review IDs and 29 second-review IDs, and regenerated all 29 private-key mappings using revision 14's control/order algorithm, including first-label agreement. The diagnostic manifest SHA-256 is `479d543c58547ca86dac86ea896367416321649a9513e09aef2b942aed8f90a3`; the private-key SHA-256 recorded at this inspection is `a7adfecd38070ddd1e2b1c311092e27c63555d898fd7ac5326419bccea015267` (a new fingerprint, not a comparison to an earlier pinned hash). Raw records were processed locally with targeted field probes; no full offers are reproduced here.

### Consistent service interpretation

All three left offers use the same generic reliability statement naming Premium Panel Guarantee and Advanced Exchange Service, without a duration, upgrade, separate service SKU or explicit extra purchase. That statement alone does not establish an additional sellable service bundle. D035 and D065 differ from D068 because their right offers explicitly list three years of those services under `bundled with` and in the product description, while also listing a three-year manufacturer limited warranty. Thus the records establish advertised included coverage, but do not establish whether it is an additional package or merely the manufacturer's ordinary coverage. Neither a field name alone nor the shared monitor model settles that distinction. D068 has no explicit additional package on either side; absent warranty details alone do not establish a variant conflict.

The precise policy gap for owner decision is whether manufacturer coverage advertised as a bundle, without evidence of an upgrade or separate service SKU, is identity-bearing, and whether an omitted term can be treated as incidental in that situation. D17 explicitly handles ordinary cable inventories but does not settle this service boundary. No blanket warranty exemption or assumed default term is adopted here. D035/D065 remain unresolved rather than silently extending the policy. For a genuinely additional service package, an unknown term on the other side would leave bundle compatibility unresolved under existing D17.

| Pair / second ID | Adjudication | Evidence from both offers and assessment of the reviews | Reference-set consequence |
| --- | --- | --- | --- |
| D035 / R003 | insufficient_evidence | Left identifies P2314H and names both protection services without a term. Right identifies P2314H, advertises both for three years as bundled coverage and also reports a three-year manufacturer limited warranty. The first review correctly identifies the shared model/services but does not settle package equivalence. The second correctly identifies the missing term; it does not prove an extra package exists. Resolve the service-policy gap before promoting the pair. | Keep out of positive reference links; retain as unresolved, not a negative or a group-wide exclusion. |
| D065 / R018 | insufficient_evidence | Left identifies P2414H and names both services without duration. Right identifies P2414H and specifies three-year bundled coverage alongside a three-year manufacturer limited warranty. The same evidence and reasoning as D035 apply; matching screen/model evidence does not settle the service-policy boundary. | Keep out of positive reference links; retain as unresolved, not a negative or a group-wide exclusion. |
| D068 / R017 | same_variant | Left identifies P2214H, 21.5-inch display and generic protection language. Right identifies P2214H with 22-inch nominal / 21.5-inch viewable sizing, matching Full HD and 8 ms specifications, and no explicit service bundle. The first review's model/size reconciliation is supported. The second converts generic protection language into an additional package without offer evidence. Missing ordinary coverage details do not by themselves contradict the complete model. | Add one provisional AI-adjudicated positive link, distinguished from the 15 concordant AI positives; independent human verification remains pending. |
| D099 / R008 | insufficient_evidence | Both identify E2014H, 1600 x 900 and 5 ms; nominal/viewable sizes agree. Left `power description` reports operating consumption of 22 W. Right `power consumption` reports a maximum of 14 W, with 0.5 W standby (matching the left's 500 mW standby). The 22 W and 14 W figures concern active operation, not standby or power-adapter ratings; neither record supplies measurement conditions. The first review omits this discrepancy. The second accurately flags it. The data do not justify reinterpreting 14 W as typical, assuming a typo, or asserting distinct variants; nor do they establish comparable measurements that reconcile the conflict. | Keep out of positive reference links pending evidence resolving the active-power discrepancy; no different-variant or source-group exclusion follows. |

D15: all eight records remain eligible product offers. Missing service terms or inconsistent power specifications do not establish editorial/family-only content. Preserve source assignments, the fixed sampling manifest, all revision 13 holds and its D036/D058 unresolved decisions. The effective adjudicated diagnostic tally is now 16 same, 45 different and 59 insufficient (120 total); the 16 positives comprise 15 concordant AI assessments and one disputed case resolved by this unblinded AI adjudication. Historical revision 12/13 totals and both original reviews remain unchanged. These are diagnostic annotation counts, not accuracy estimates.

Validation: archive/CSV hashes, exact manifest replay and complete deterministic ID mapping passed. A targeted D099 display probe initially hit the Windows console encoding limit; rerunning with UTF-8 succeeded without changing inputs. Documentation diff/whitespace and relative-link checks passed; the preserved input fingerprints were rechecked after editing. No software tests or probabilistic evaluation were run because only documentation changed. Next action: owner decision on the narrowly stated service-policy gap for D035/D065; D099 still requires reconciliatory evidence. Stop after these four cases. Catalog design, final splitting and Git operations remain deferred.

## F1 approved coverage clarification (revision 17, 2026-11-12)

The owner explicitly accepted the proposed manufacturer-coverage rule and re-adjudication of D035/D065. Recorded the durable rule as D17 policy v1.1 in the [evaluation contract](../EVALUATION.md#manufacturer-coverage-v11) and [decision register](../DECISIONS.md). This closes revision 16's policy gap without assuming warranty entitlement equality or a default coverage term. No additional raw-data inspection or external processing was needed; the adjudication uses the field evidence and verified mappings recorded in revision 16.

| Pair / second ID | Current adjudication under v1.1 | Evidence and reference-set consequence |
| --- | --- | --- |
| D035 / R003 | same_variant | Both offers identify P2314H and the same named protection services. The right specifies three years alongside a three-year manufacturer limited warranty; the left omits duration. Neither establishes an explicit extension or separately offered service. Under the approved rule, the bundle field and missing term do not block the established monitor identity. Promote to a provisional AI-adjudicated positive link; do not infer a three-year entitlement on the left. |
| D065 / R018 | same_variant | Both offers identify P2414H and the same protection services. The right specifies three years alongside a three-year manufacturer limited warranty; the left omits duration. No explicit extension or separately offered service is established. Apply the same rule as D035 and promote to a provisional AI-adjudicated positive link without filling in the missing term. |

D068 remains `same_variant`; D099 remains `insufficient_evidence` because its active-power discrepancy is unresolved. Each original first/second review remains `same_variant` / `insufficient_evidence`; the owner approved policy, not independent human annotations. Revision 16's decisions and historical totals remain available. Current diagnostic totals are **18 same / 45 different / 57 insufficient** (120): 15 concordant AI positives plus three AI-adjudicated positives. All D15 eligibility decisions, revision 13 holds and unresolved D036/D058 cases, source assignments and sampling inputs are unchanged. This is not a gold set or a measured quality improvement.

Validation: inspected the documentation diff, checked whitespace and relative links/anchors in all four changed documents, verified tally arithmetic, and rechecked the two preserved review CSV hashes. No software tests or quality evaluation were run for this documentation-only policy update. Scope complete; no final split or Git mutation. Next action, when selected: resolve D099 only if suitable evidence becomes available; otherwise retain its insufficient label. Catalog/split work remains deferred.


## F1 catalog and split proposal (revision 18, 2026-11-12)

Status: design complete, protocol proposed for review; no catalog, identity assignment, reservation or final split has been generated. The owner requested this design step, not execution of the split, a commit or further semantic review. D15, D17 v1.1, D07 and the evaluation contract remain unchanged. This section specifies a custom feasibility protocol, not the original ALASKA benchmark or an approved new public API.

### Observed capacity and design constraints

Read the project brief, workflow, evaluation contract, decisions, loader/selector and public pilot/diagnostic manifests. A bounded local structural pass verified the archive hash against both manifests and inspected assignments only; no new raw offer fields were displayed or semantically reviewed. The working tree was clean at the start of this task.

- The pilot marks 41 source groups exposed; the diagnostic manifest touches 103, including 20 pilot groups. Their union is **124 exposed source groups**. All 240 diagnostic endpoints and the 30 pilot pairs are development material, regardless of review outcome.
- There are 232 source groups. The four original quarantines and seven revision 13 holds cover 11 groups; two fall outside the exposed union. Removing exposure and holds leaves **106 unreviewed source groups containing 779 distinct assigned records**, with **60 groups spanning at least two source hosts**. This is a structural planning pool before alias, duplicate, eligibility and identity checks, not 106 identities or 60 valid test cases. Unassigned archive records are outside the initial reviewed catalog; count/report this scope rather than treating them as negatives or absent products.
- The 18 positive diagnostic pairs touch 17 source groups. D013 lies in held group 075: its positive pair label does not release the group. D066 and D068 share group 122 but have disjoint endpoints; they must not be merged solely because of the source group. Current code selects pairs and reports original quarantines; it does not implement revision 13 holds, adjudication overlays, identity validation or splits.
- The 120-pair effective tally stays 18/45/57. Diagnostic balance is purposive. Human-independent reference checking and the number of usable unseen identities are still unknown. D099 remains insufficient and does not block designing the protocol.

### Three separate evidence layers

1. **Pair assessment:** immutable first/second observations plus dated adjudications with policy version, origin, evidence field locators and supersession links. Keep all 120 pairs, including 57 insufficient cases. Source labels remain a separate column, never a project label inferred by default.
2. **Reviewed identity:** a new project ID and explicitly supported member records. Positive links propose membership; connected components alone cannot certify it. Before adding any member, review its complete identifier and material qualifiers against the selected reference and reconcile all known contradictory or insufficient edges inside the proposed identity. A positive chain cannot erase a negative or unresolved edge. Split or defer conflicted components; retain their audit trail. Unreviewed siblings from a source group never inherit membership. Distinct proposed identities also need alias/deduplication review before one catalog entry per identity is claimed.
3. **Leakage block:** a conservative grouping for partition allocation, not an identity label. Keep all members of a source group together for partition safety; join groups for shared records, exact duplicate payloads or established identity aliases. Suspected aliases require review or joint reservation rather than assignment to opposite partitions. A negative pair by itself does not join blocks. A source group may contain several distinct reviewed identities that still share one leakage block.

Exposure propagates across leakage blocks: any pilot/diagnostic exposure makes the whole connected block development-only. Source-group propagation is deliberately conservative despite noisy source labels. Unresolved alias risks touching a potential test block prevent its release. Structural processing is not semantic exposure, but any later inspection used to tune a model, prompt, policy or threshold is; log it. Cross-group alias checks are necessary because source-disjointness alone is not identity-disjointness.

Holds remain a separate overlay on the immutable sampling inputs: 054/063 membership conflicts; 032/205 pilot disputes; 161/002/021/192/075/114/163 revision 13 holds. All held groups stay out of automatic identity construction and initial scored catalog releases until explicit record-level resolution. Existing pair evidence, including D013, remains usable as a development pair diagnostic. The 18 positive pairs are not a claim of 18 releasable catalog identities.

### Catalog and request construction

Proposed first release: a small, reviewed, cross-source offer-to-catalog experiment. Use only assigned records with recorded eligibility and explicit identity evidence; exclude confirmed D15 ineligible records from eligible-request metrics but preserve them in the audit. Keep unresolved eligibility in the eligible denominator and retain unresolved identity cases in a separate request slice. Do not create a singleton identity from an incomplete record just to fill a quota.

For each releasable identity, select **one original record** as the reference; do not synthesize a richer description by merging offers. It must have established complete identity evidence and no unresolved material contradiction, plus at least one eligible nonduplicate query from another source host. Among qualifying reference records, prefer the one allowing the most cross-source query records, then break ties by SHA-256 of UTF-8 `f1-catalog-v1|reference|locator`. Use the lowest digest, with locator as final tie-breaker. The same fixed rule applies in every partition and cannot depend on matcher results. Keep complete raw inputs locally; preserve missing values and provenance in any derived fields.

Other eligible records in the identity from different hosts become queries, provided they are neither the reference nor exact duplicates of it. Collapse exact payload duplicates into one evaluation representative while retaining all locators and multiplicities in the audit; flags for near-duplicates require review. Reference-only identities lacking cross-source queries do not enter the initial scored release; report them as deferred. Source host is a dataset provenance proxy, not proof of independent suppliers.

Each partition has its own fixed catalog comprising all releasable identities assigned to it. Each query searches the full partition catalog, including other identities as distractors; do not supply only its paired reference. Report catalog size and per-query candidate counts. Keep reference/query locator sets disjoint. Catalog entries for test identities may be available to retrieval at test inference, but never used for training or development tuning. Avoid adding unreviewed archive records as distractors: they could contain unrecognized true aliases and invalidate the target labels.

Inference receives only an opaque catalog-entry ID and offer attributes available at inference. Source entity IDs, project identity IDs, pair labels, review text, partition/exposure flags and source-stratum metadata remain in the evaluator, not model features. Manufacturer identifiers actually present in offers remain valid baseline features, with the identity-annotation dependence and possible contamination acknowledged.

### Proposed partition allocation and freeze

Use two partitions initially: **development and frozen test**, with no artificial training partition for a non-learned baseline. All exposed blocks are development-only. Development supports rules, prompts and threshold calibration; it is not held out. If a learned component is later justified, carve train/calibration identities within development before fitting it; preserve the test boundary.

After leakage blocks, holds, reference eligibility and unseen-pool capacity have been resolved, rank unseen releasable blocks by SHA-256 of UTF-8 `f1-split-v1|block|` followed by their sorted source-group IDs joined with commas. Break digest ties by the same joined IDs. **Propose reserving the first floor(N / 3) blocks for test and the rest for development**, where N is the number of unseen releasable blocks; exposed blocks are additional development material. Allocate whole blocks, never individual pairs or offers. This fraction is a feasibility design choice for owner review, not an existing approved split or a guarantee of adequate statistical power. Report realized identity/query/source counts because block sizes vary. No seed search, favorable-case swapping or backfilling based on model outcomes.

Select and reserve blocks before independent final-test annotation. Test review may reject or leave identities unresolved; retain the originally reserved block inventory and report attrition without replacing difficult cases. A reserved test block inspected for development is retired to development and cannot remain an independent test example; log the event and version the protocol instead of silently moving records.

Before any model evaluation, freeze hashes of archive, observation/adjudication release, identity membership, leakage/exposure ledger, catalog/reference and query manifests, partition assignment, D15/D17 versions and evaluation configuration. Independent reference review must be separated from model development and predictions. The developer must not use detailed final-test records or labels for policy tuning. If an independent review process cannot be arranged, keep an explicitly provisional AI-assisted holdout and defer final quality claims. No fixed minimum sample size or error target is invented here: obtain the actual capacity report and resolve O05 before claiming precision/coverage adequacy. Failure to obtain a useful test is a feasibility finding, not permission to weaken identity or exposure rules.

### Known absence and unresolved requests

Use the ordinary catalog for present-product measurements. Design a separate **controlled absence scenario** after identities and partitions are frozen: rank releasable identities within each partition by SHA-256 of UTF-8 `f1-absence-v1|identity|identity_id`, remove the first floor(M / 5) identities completely from that scenario's catalog, and use their queries as known-absent requests. This proposed 20% synthetic removal is a stress-test parameter, not real-world absence prevalence; report both M and the removed count and leave the scenario unavailable if the count is zero. Keep remaining identities as distractors and report the reduced catalog size. Confirm all aliases of removed identities are absent from the entire scenario catalog; unresolved alias risk prevents a known-absence label.

The same query may appear in the ordinary present scenario and the controlled absence scenario, but these are separate, paired evaluations, never pooled as independent samples. Missing retrieval candidates, an unmatched source label or an insufficient pair never establishes catalog absence. The system actions stay `auto_match` and `review_required`; do not introduce `no_match`.

Retain ambiguous requests, including D099, as development uncertainty cases. A known insufficient pair does not mean the query is insufficient against every possible catalog entry: assess the query against the actual catalog before assigning a request-level target. Requests with unresolved catalog identity have target status `unresolved`, not `absent`. Include them in eligible-request coverage/review counts; report automatic decisions on unresolved cases separately as unsupported decisions, without claiming they are correct or known wrong. Report accuracy/precision only on adjudicable outcomes with that restricted denominator explicit, alongside unresolved counts and overall coverage. Do not call restricted precision overall precision. Confirmed different pairs alone cannot certify a query's relation to an entire catalog.

### Reference verification and release artifacts

For development, AI-assisted identities can support provisional experiments with their origin explicit; do not call source groups or AI consensus gold. For final quality claims, require an independent human check of every released test identity's reference/query membership, material qualifiers and eligibility, plus the evidence for identity separation and absence construction. Record the checker role, date, policy and disagreements; the owner approving D17 does not satisfy record annotation. Return unresolved cases to the unresolved slice rather than forcing labels. If this cannot be obtained, document the limitation and do not make human-gold or final-quality claims.

Proposed data-only artifacts (schemas to be implemented, not files already produced):

| Artifact | Minimum content / invariant |
| --- | --- |
| Observation and adjudication ledger | Pair ID, oriented locators, source assignment separately, original judgment/rationale/origin, review provenance hash, dated adjudications and policy versions; latest applicable decision is reproducible without overwriting history. |
| Identity membership ledger | Project identity ID, explicit member locators, eligibility, evidence field references, verification status, unresolved conflicts; each released record belongs to one reviewed identity. |
| Exposure/hold/leakage ledger | Record and source-group locators, linked blocks, reasons, provenance and exposure events; holds and aliases never silently release themselves. |
| Catalog/query manifest | Reference locator, opaque entry ID, query locator, partition, target identity or explicit unresolved status, scenario and provenance; no raw text in public manifests. |
| Release metadata/report | Schema/policy/algorithm versions, seeds, input/output hashes, counts and exclusions by stage, reference origin, partition overlap/alias checks, scenario catalogs, unresolved risks and actual validation. |

Use plain JSON/CSV and Python 3.12 standard library for the next implementation; no database, framework, dependency or provider call is needed. Exact input/output paths are supplied explicitly. Restricted raw offers and reviewer text stay local; only sanitized locators, hashes and permitted evidence/aggregates can be versioned after content inspection. Do not make scripts auto-load personal notes or hardcode private paths. A reviewer CSV that cannot be shared may be an explicitly supplied input; document its expected schema/hash and provide synthetic software fixtures, without claiming a public clone can regenerate private annotations without that input.

### Staged execution, acceptance and next action

| Task | Status | Scope and completion evidence |
| --- | --- | --- |
| F1-P: catalog/split design | review | This proposal, observed capacity, risks and checks; no split execution. |
| F1-L: annotation and exposure ledger | done in revision 19 | Import the explicitly supplied preserved reviews/private mapping, public manifests and dated revision 13/16/17 adjudications; materialize a sanitized current-label ledger and exposure/hold report. Reproduce 120 unique pairs and 18/45/57 totals, keep all observations, propagate source exposure, and flag D013/075 and D066/D068/122. No new semantic review, identity merge or partition assignment. |
| F1-I: identity/reference preparation | bounded iteration complete in revision 20 | Reviewed only 34 endpoints from 17 non-held positive pairs; 15 proposed development identities, 15 references and 17 queries. D013/075 and D019 deferred. Broader membership/alias work and independent checking remain separately scoped; never promote whole source groups. |
| F1-S: reservation and release | draft; after protocol agreement and F1-I | Agree allocation/absence parameters and independent review process, reserve blocks, independently verify test references, then freeze artifacts and validate the split. No execution in this task. |

F1-L's implementation should reject checksum/ID/orientation mismatches, duplicate review IDs, missing judgments and unsupported categorical values without producing a partial release. Test observable behavior with synthetic records: immutable original judgments plus overlays, exposed cross-group aliases, group hold versus positive pair, two disconnected positive pairs in one source group, and contradictory edges that prevent release. The ledger preserves insufficient cases and never interprets them as negatives. Replay the real manifest with an explicit local archive path and compare aggregate outcomes; ordinary tests stay offline and synthetic. F1-L can proceed when selected without resolving D099, fixing split proportions or acquiring a human reviewer. This design does not execute that next task automatically.

Final catalog/split acceptance requires: zero record or identity/leakage-block overlap across partitions; zero exposed blocks in test; no unresolved aliases across partitions; no held/unreviewed membership silently released; reference/query disjointness and documented duplicate handling; valid present targets in the actual scenario catalog; complete identity removal for known absence; reproducible hashes/order; full counts of ineligible, unresolved, held and deferred inputs; no label leakage into inference; and explicit independent-check status. An inability to meet these requirements is reported rather than hidden by filtering or relabeling.

Validation of this design: inspected the changed documentation diff; whitespace and relative-link/anchor checks passed. Recomputed exposure union, held-group overlap and structural capacity from the hash-verified archive and versioned manifests; inspected loader/selector behavior. No software tests, new annotations, quality evaluation, catalog generation, split allocation or Git mutations were performed. Key remaining choices for protocol agreement are the one-third unseen-block reservation, controlled 20% absence scenario and independent test review arrangements; actual capacity and O05 must precede claims of evaluation sufficiency. Next exact task: F1-L, a reversible local annotation/exposure ledger, without executing the proposed split.


## F1-L annotation/exposure ledger (revision 19, 2026-11-12)

Implementation approach: a standard-library CLI with explicit archive, first review, second review and private mapping inputs; versioned public provenance pins/adjudication overlays; a sanitized deterministic JSON ledger. Verify all input hashes and replay diagnostic selection before joining observations. Preserve original CSVs and reference rationale text by content hash instead of publishing it. Apply dated plan revisions as separate events; unknown historical event dates remain explicitly unknown. Keep source assignments and all group holds separate from pair labels. Record conservative exposure components from shared membership and exact duplicate objects; no semantic aliases are inferred. Flag disconnected positives and conflicts for later identity review, without constructing identities or a split. Synthetic tests cover validation failures, supersession, holds, exposure propagation and unresolved edges. The public output is locators/annotations only; no raw records or reviewer prose. This task is explicitly authorized by the owner's request to perform the next planned step. No dependencies, external calls or Git mutations are needed.

Completed: [annotation_ledger.py](../../annotation_ledger.py), [adjudication/provenance configuration](../data/alaska-monitor-adjudications.json), [synthetic tests](../../tests/test_annotation_ledger.py), and the [CLI instructions](../../README.md#replay-the-f1-annotation-ledger). Preserved existing loader/selector behavior, source inputs and review CSVs. The generated sanitized ledger was retained locally, not added as a large versioned duplicate; it is reproducible with explicit input paths and does not require personal notes. Revision 13 dates were not recorded precisely, so those events retain `null` dates rather than invented timestamps. Original review prose is preserved in the immutable local CSVs, with per-rationale hashes in the ledger. Evidence field names for adjudications were checked against the local record keys; no new semantic labels were assigned.

Validation: `py -3.12 -m unittest discover -s tests -v` passed all **14 tests** (four existing loader tests, ten ledger tests). An initial narrow run passed eight tests but the CLI test could not write its temporary fixture under the Windows sandbox; rerunning with temporary-directory access passed. No assertion was weakened. Self-review using the code-review-and-quality skill found that public JSON bytes differ between Windows CRLF checkouts and Git LF blobs; the importer now pins LF-normalized public JSON while preserving exact archive/private CSV hashing, with a regression test. No repository-wide Git configuration was changed.

The real CLI was run twice with the verified local archive/reviews/key and produced byte-identical output: **120 pairs, 149 observations, 15 adjudications, 18/45/57 effective judgments**. Exposure covers 124 of 232 source groups before and after structural propagation; 11 groups remain held. The ledger contains 2,273 distinct assigned record locators, 231 conservative blocks and 42 structural linking records (shared membership or exact duplicate-object groups). It flags D013/075 and D066/D068/122 as expected. No nonpositive edge is inside the diagnostic positive components; this is not evidence of conflict-free full source groups or completed alias review. The output SHA-256 on this Windows run is `2921398602b5219d2da6d4e71c108581ddaa818593bd2b73e8f0fc6e85e4abf3`; stdout line endings can differ across platforms, so compare parsed content or normalize line endings for cross-platform output comparison.

Review covered input integrity, error output without raw data, chronological supersession, held positives, disconnected positive evidence, conservative exposure propagation and the publication boundary. Documentation links/anchors and whitespace checks passed; new source, tests and configuration were inspected alongside the tracked diff. No remaining blocking findings identified in this self-review; no independent human/code review or quality evaluation is claimed. Scope complete: no catalog identity release, new semantic review, split, dependency installation or Git mutation. Next exact task: select bounded F1-I membership/alias review for a small development catalog; preserve D099 and all holds until evidence resolves them. Split allocation proposals remain unapproved and unexecuted.

## Bounded F1-I development identities (revision 20, 2026-11-13)

Authorized scope: inspect the endpoints of the 17 current positive diagnostic pairs outside D013/held group 075. Preserve all pair observations, adjudications, source assignments and 11 holds; no new assessment of D099 or other unresolved cases. No other group members, source search, provider processing, final split, reservation, absence experiment or F2.

Implementation approach (recorded before implementation): replay F1-L with hash-verified archive, both preserved CSVs and private mapping; inspect complete identity evidence and material qualifiers locally, emitting only bounded evidence summaries. Review membership separately from pair labels and compare all candidate identities for aliases/duplicates, explicitly resolving or deferring D066/D068 without using group 122 as identity evidence. Store a sanitized, AI-assisted review manifest with explicit member locators, field/hash evidence, policy/provenance and deferrals. Add a small standard-library validator/materializer reusing the loader and ledger helpers, applying revision 18's original-record reference ranking and cross-source duplicate rules. Validate synthetic failure cases and replay real inputs deterministically. Report capacity and limitations, inspect the diff and documentation links, then update STATE. Human verification remains separate.


Completed artifacts: [development manifest](../data/alaska-monitor-development.json), [validator](../../development_identities.py), [synthetic tests](../../tests/test_development_identities.py) and [run instructions](../../README.md#validate-the-bounded-f1-i-development-proposal). Extracted the existing F1-L replay into a reusable function without changing its output or annotation semantics. The manifest is the versioned review source of truth, including deterministic reference/query selections; the CLI recomputes and validates these selections rather than generating semantic decisions. No extra platform or dependency was added.

Observed outcome:

- Inspected only the 34 endpoints of the 17 non-held positive pairs. All remain eligible under D15: they identify specific monitor offers rather than editorial/family-only content. Missing condition stays unknown; placeholder condition text is not interpreted as new or used. Evidence fields and canonical full-object hashes bind each member finding to the unchanged local record. Annotation origin is AI-assisted and unblinded; human verification is false.
- Reviewed all 136 cross-pair combinations for complete identifiers and qualifier compatibility. D066/D068 support one P2214H identity with four explicit members: full model, Full HD and native 60 Hz are consistent; the Vology record explicitly distinguishes nominal 22-inch from viewable 21.5-inch. Manufacturer protection and ordinary accessory inventory do not establish an additional bundle under v1.1. Source group 122 supplies only the conservative leakage block, not membership proof. Other reviewed complete identifiers are distinct within this pool; no archive-wide uniqueness is claimed.
- D019 is deferred because one endpoint contains I2367FH in title/structured identifiers and I2367FWH in marketing text. The records do not resolve that suffix discrepancy. No new pair assessment, forced alias or singleton identity was created. D013 remains outside the proposal due to hold 075, without re-reviewing its endpoints or resolving the group. All source assignments, holds, original reviews/adjudications and D099 remain unchanged.
- Proposed capacity: **15 identities, 32 member records, 15 original-record references and 17 cross-host queries**. The two deferred pairs account for four locators, including the two unreviewed held endpoints. Reference ranking follows revision 18; no record descriptions are merged. The P2214H reference comes from a non-eBay host, allowing three queries including the two eBay records.
- No exact JSON-object duplicates among the 34 reviewed records. Five pairs trigger the documented common-field template check: D112's two records share all 38 common non-title fields and retain one explicitly correlated query; four other pairs share templates/placeholder metadata but have different model identifiers. The trigger is an audit aid, not an identity classifier or proof of complete near-duplicate detection. No independent-supplier claim follows from different hosts.

Validation performed:

- Ran the F1-L CLI with the existing archive, both preserved CSVs and private key; checked pinned input hashes and replayed selection/mapping. Re-ran after extracting the helper and compared the entire parsed ledger with the pre-change replay: identical. The Windows output SHA-256 remains `2921398602b5219d2da6d4e71c108581ddaa818593bd2b73e8f0fc6e85e4abf3`. Verified 120/149/15, 18/45/57, unchanged D099, 11 holds and source/exposure structure.
- Ran the F1-I CLI twice with the original inputs: byte-identical reports. Manifest SHA-256 after CRLF-to-LF normalization: `876b97b3a6cd01ba9df4a226ea2835d760cfed817868102531d370351aefa55a`. Checked explicit IDs, endpoint orientation, source membership, field presence/object hashes, scoped alias coverage, no nonpositive internal edge, hold/exposure eligibility, complete candidate disposition and duplicate inventory. Independently recomputed reference ranking and cross-host queries from member locators; reference/query sets are disjoint.
- `py -3.12 -m unittest discover -s tests -v`: **23 passed**, including nine new synthetic tests for provenance/membership failures, holds, unresolved membership, nonpositive internal edges, explicit alias evidence, coverage, deterministic ranking and duplicate/template handling. Initial sandbox run failed to create temporary fixtures; rerun with temporary-directory access passed without weakening assertions. An earlier private inspection helper hit Windows console encoding/PowerShell quoting errors; corrected local invocation used UTF-8, without changing source data.
- Self-review with code-review-and-quality covered semantics versus structural validation, immutable provenance, publication boundary, bounded scope, deterministic selection and failure handling. Reviewed tracked diff and new files, relative documentation links/anchors and whitespace; no raw offers, reviewer prose, private paths or mapping contents are included in shared artifacts. Local outputs remain ignored and untracked. No independent code/human annotation review is claimed.

Limitations and next action: this bounded F1-I iteration is complete, with provisional AI-assisted membership claims only. A validator cannot prove the semantic interpretation of missing or contradictory qualifiers. Separately scope independent human verification of these development memberships before stronger reference claims; keep D013 and D019 deferred unless targeted work is requested. Broader aliases, split allocation/absence parameters and independent test review remain unresolved. Stop here: no F2, test reservation, final split, absence experiment, additional service, source search, dependency installation or Git mutation was performed.


## Owner membership review and reference ranking (revision 21, 2026-11-13)

Authorized scope: record the owner's statement that all offers within each of the 15 displayed sections represent the same monitor and that no duplicate identity was noticed between sections. This is an owner review after exposure to AI proposals, not independent/blinded final-test verification. No detailed field rationale or approval of individual reference records was supplied; do not invent either. The owner accepted capacity first, then relevant noncontradictory information completeness, then the existing hash tie-break.

Implementation approach: preserve the revision-20 manifest as an immutable public snapshot; add a separately attributed owner review event bound to that snapshot and unchanged membership. Define a bounded, auditable completeness annotation by information categories with field locators (one point per category, no reward for repeated text). Recompute only reference/query roles using capacity, completeness and hash; retain original observations, holds and deferred cases. Validate provenance, category evidence and ranking with synthetic tests and real-data replay; report role changes and inspect all uncommitted files before recommending a commit. No Git mutation or F2/split work.


Completed: schema-v2 [current manifest](../data/alaska-monitor-development.json) preserves the prior AI findings and adds an attributed `owner_review` event with the exact 15-identity membership scope. The [schema-v1 snapshot](../data/alaska-monitor-development-v1.json) is unchanged and checksum-bound to that event. `human_verified: false` continues to mean that full independent verification is not claimed; it does not erase the separately recorded owner review. Detailed reference-completeness annotations remain AI-assisted. The durable ranking rule and its ten equally weighted categories are documented in [EVALUATION](../EVALUATION.md#development-reference-selection), including title/prose evidence, placeholders, repeated content and coverage limits.

Changed references (all other reference choices unchanged):

| Identity | Previous reference | Current reference |
| --- | --- | --- |
| DEV-D011 | `www.getprice.com.au//310` | `www.mrhightech.com//110` |
| DEV-D024 | `catalog.com//353` | `www.pc-canada.com//314` |
| DEV-D035 | `www.ebay.com//19434` | `www.vology.com//2650` |
| DEV-D070 | `www.getprice.com.au//374` | `ca.pcpartpicker.com//184` |
| DEV-D076 | `www.imldirect.it//213` | `www.vology.com//2422` |
| DEV-D078 | `ca.pcpartpicker.com//491` | `www.hardware-planet.it//235` |
| DEV-D085 | `catalog.com//587` | `ca.pcpartpicker.com//175` |
| DEV-D092 | `www.imldirect.it//431` | `www.xpcpro.com//155` |
| DEV-D105 | `www.shopmania.com//664` | `www.ebay.com//14802` |

Counts remain 15 identities, 32 members, 15 references and 17 cross-source queries. All original pair observations/adjudications, membership findings, alias findings, provenance, holds and deferrals compare equal to revision 20. D013/D019 remain deferred; D099 remains insufficient. No scores or categories were selected against matcher outcomes, and no quality improvement is claimed.

Validation: all **25 offline synthetic tests passed** (`py -3.12 -m unittest discover -s tests -v`, with Windows temporary-directory access). Two real CLI runs produced byte-identical reports and validated both manifest versions, the owner event's snapshot/membership binding and original F1-L inputs. Independently recomputed capacity/completeness/hash ranking and reference/query disjointness. The entire freshly rebuilt F1-L equals the pre-change replay. Current normalized manifest SHA-256: `d453ef90eeb92601e2b350d34e32d1dce523343941431579a931a3773d35b84a`; preserved v1: `876b97b3a6cd01ba9df4a226ea2835d760cfed817868102531d370351aefa55a`.

Self-review covered all nine pending shared files, including new/untracked manifests and tests, the reused F1-L function, category evidence, owner attribution and publication boundary. Whitespace, relative links/anchors and raw-prose/private-path checks passed. No staged changes or tracked local files were found; the private HTML worksheet and inputs remain ignored. The nine shared files form one coherent F1-I commit candidate, including the previous uncommitted iteration and this update. No commit, index change, push or other Git mutation was performed.

Next action: agree the scope/acceptance criteria of the next experiment before any F2 execution. Owner development review does not approve final split/absence parameters or satisfy independent test review. Stop after this update; no further semantic review, final split, reservation or baseline was run.


## F2-P bounded development baseline plan (revision 22, 2026-11-18)

Status: **accepted** after owner review on 2026-11-18; F2-P is done and F2-D1 is ready for the next execution task. This planning task remains bounded to documentation; no baseline was implemented or run. Base inspected: `1ca7d71 Add reviewed development identities and deterministic reference selection`; initial working tree and index were clean. Work is by one agent without delegation. Only this plan and STATE are changed.

### Objective, boundary and accepted dependency clarification

Prepare one local, deterministic, present-product ranking diagnostic on the existing reviewed development catalog: **17 queries against all 15 original references**, or 255 query/reference comparisons per ranking variant. Keep `capacity-information-hash-v2` and all membership/reference/query choices fixed. Do not restrict candidates by brand, source, identifier or known target. The experiment asks whether simple inference-visible evidence ranks the annotated target; it does not validate automatic identity decisions.

Owner-accepted clarification to the earlier F1 -> F2 dependency: allow a selected task **F2-D1** after the bounded F1-I inputs and provenance are validated, while broader F1 and F1-S remain unfinished. Revision 18's instruction to freeze partitions before model evaluation applies to the eventual split-based evaluation; for F2-D1, freeze only this development run's input/configuration hashes, with **no partition allocation or test reservation**. The owner accepted this bounded exception on 2026-11-18; all other prerequisites remain unchanged. The earlier capacity/hash rule is historical; revision 21 and EVALUATION's capacity/information/hash rule govern this development catalog. No extension of that rule to final-test selection is approved here.

Full F2 still requires the agreed F1 evaluation inputs, a defensible error report and subsequent decision-policy work; this small diagnostic alone is not the strong lexical/rule baseline comparison promised by D04. Final evaluation still requires identity-disjoint allocation, exposure/alias controls, independently checked test references and a frozen policy. F3's current LLM comparison remains required by D10 but outside this task. No split, controlled absence, unresolved-request experiment, new semantic review, sources, services, dependencies, infrastructure or UI are included.

### Observed inputs and reusable implementation

- Existing [current manifest](../data/alaska-monitor-development.json) and [v1 snapshot](../data/alaska-monitor-development-v1.json), with D15 and `monitor-identity-v1.1`. Membership origin remains AI-assisted; the owner's separately recorded, nonblinded membership confirmation/no-alias-noticed event is preserved. It is neither independent final-test verification nor approval of each reference.
- Explicit local paths to the original archive, both preserved review CSVs and private mapping. Use [the existing CLI contract](../../README.md#validate-the-bounded-f1-i-development-proposal); never consume a saved ledger as authoritative or load personal notes.
- Reuse `annotation_ledger.replay` (which calls `alaska_monitor.prepare` and verifies input pins/diagnostic selection), `read_input`, `read_json`, `development_identities.validate` and `object_hash`. Preserve the CLI's v2 snapshot checksum/membership-binding check: calling `validate` alone is insufficient. A small extracted shared validation wrapper is acceptable only if it preserves CLI behavior and avoids copying these checks.
- Use only the 32 selected original records for feature preparation. All have a string `<page title>`. The observed field-name inventory includes `brand` (2 records), `brand name` (5), `manufacturer` (9), `manufacturer part number` (5), `model name` (1) and `product model` (5). Counts overlap and do not establish usable identifier extraction or matching coverage. No identifier values were emitted during this planning inspection.
- Fourteen identities have one query each; the D066/D068 identity has three. D112 has one query correlated with its reference through 38 identical common non-title fields. These dependencies remain reported; no records are removed from the primary denominator.

### Four separate steps and inference boundary

1. **Prepare inputs:** validate both manifest versions against a freshly replayed ledger, then materialize the fixed reference and query records. Build a separate evaluator mapping from each query to its target reference. Give ranking only projected original offer fields and opaque entry handles. Generate handles from a versioned hash of reference payloads, with a deterministic collision check; never encode project identity or source groups. Locators/hosts remain in the adapter/evaluator for loading, provenance, leakage checks and reports, not similarity or candidate filtering.
2. **Normalize:** pure functions produce title token sets and optional structured identifier evidence from one record at a time, without looking at its partner, target or annotations. Preserve original fields locally, missing values and extraction status. Do not merge member descriptions or impute from the reference. Field selection is a fixed source-independent allowlist, not the manifest's per-record `evidence_fields` or `reference_information`.
3. **Rank candidates:** score every one of the 15 references independently for each query, then sort the complete list using the rules below. No learning, fitting on queries, source-based restriction or target-aware candidate injection.
4. **Evaluate:** only after ranking, join opaque handles to the held-separate target map, compute metrics and attach diagnostic provenance/slices. Identity IDs, pair IDs and template flags may appear here, never in matcher inputs. Do not emit `same_variant` or an automation action from a ranking score.

Forbidden matcher inputs include ALASKA entity/group IDs, project `identity_id`, pair labels, reviewed `identifier_key`, explanations, eligibility/condition annotations, owner review, completeness categories/scores, exposure/hold/split flags, adjudications and reference-selection scores. The existing validator may read these to check the release; the projection must prevent their passage into ranking. In particular, extraction must not consult annotation field locators or a per-identity model dictionary.

### Selected minimal algorithms

Use Python 3.12 and the standard library, plain functions and one bounded CLI. Two fixed ranking variants share identical projected inputs and full candidate pools; report both without selecting a winner by a required quality threshold.

**T: title-token Jaccard.** Use only `<page title>` for the lexical score. Apply Unicode NFC, case folding and whitespace normalization. Treat URLs/email addresses as excluded transport/contact spans, with the same versioned rule for every source; retain the untouched title locally. Tokenize into maximal alphanumeric sequences with internal `.`, `-`, `/` retained when between alphanumerics. Keep digits, suffixes, units, negations and all other words; no stemming, model-prefix truncation, stopword removal or learned vocabulary. Keep whole compound tokens (for example a suffix-bearing code) rather than dropping suffix pieces. Score `|query_tokens intersect reference_tokens| / |query_tokens union reference_tokens|`; an empty union scores zero and is flagged. Repetition has no weight. Missing/empty titles do not remove queries or candidates.

This is a transparent floor, not a claim of a strong fuzzy matcher. Strict token boundaries may miss harmless spacing/punctuation variants; preserve those failures for a later bounded change instead of adding fuzzy rules after seeing desired outcomes. Rank by decreasing exact rational score (integer intersection/union, e.g. standard-library `Fraction`), then increasing stable entry handle. Round only for display. Report tied score groups, target score-tie size and all-zero cases so deterministic tie-breaking is not mistaken for identity evidence.

**I+T: explicit structured identifier agreement, then T.** Extract manufacturer from `brand`, `brand name`, `manufacturer`; extract model from `model name`, `product model`; extract part number separately from `manufacturer part number`. Use exact normalized field names consistently across hosts. Accept only nonempty scalar text; reject configured literal placeholders and URL values. Preserve the entire value including suffixes: NFC, case folding and whitespace collapse only, with no removal of model punctuation, suffixes or regional qualifiers. No model/part cross-namespace equivalence, brand alias table, title regex guessing, compatibility-code harvesting, retailer SKU or inference from manifest annotations in this first slice.

Within each namespace, multiple distinct normalized values mean ambiguous extraction; missing/unsupported values mean unavailable. An equal manufacturer and an equal whole model or whole part value receive an agreement flag only when both namespaces are individually unambiguous and no other comparable model/part namespace explicitly disagrees. Otherwise the flag is zero; record missing, ambiguous and disagreement statuses, without treating missing as negative identity evidence. Sort by descending agreement flag, then the same title score and entry-handle tie-break. Do not remove disagreeing candidates. Report extraction availability for queries / 17 and references / 15, agreement counts / 255 and affected rankings / 17. Zero usable agreements is a valid finding, not a reason to populate missing identifiers manually.

These are full original field values, not a guarantee that a source supplied a complete or correct manufacturer identifier. Agreement is only a ranking feature. It cannot override contradictory size, resolution, refresh, touch, color, condition, quantity, bundle or coverage evidence to authorize identity. Raw qualifiers remain preserved; title qualifiers participate in T, but this slice deliberately does not implement a semantic qualifier resolver. Missing condition remains unknown. Ordinary coverage and extra coverage remain distinct under v1.1; no automatic equivalence is inferred. Conflicts and omitted structured qualifiers are limitations for error analysis, not silently normalized away.

**Source/template safeguards:** do not concatenate every field, field names, HTML, source URLs, merchant identifiers or the 38 copied specification fields into text similarity. Use the same title projection and structured field allowlist on all hosts; neither fit source-specific weights nor remove phrases because their removal improves a labeled case. Title boilerplate and title-level template dependence can still remain; this is not a supplier-generalization experiment. Report D112 separately and the predefined without-D112 sensitivity below. Do not claim that excluding copied non-title fields eliminates template leakage. Manufacturer identifiers also contributed to reference annotation, so identifier-baseline success is partly circular evidence, not independent validation of identity semantics.

### Metrics, outputs and limitations

For each variant store all 17 result rows, each with query handle/locator (evaluation only), target reference handle, full ordered 15-candidate list, exact score components, identifier statuses, target rank, top-1 hit, hits at k = **1, 3, 5, 15**, tie diagnostics and empty-input flags. Keep evidence text/identifier values private; shared results may contain sanitized locators, hashes, categorical failures and numeric scores after content review.

- **Micro top-1 accuracy:** number of queries with target at rank 1 / **17**. **Recall@k:** number with target rank <= k / **17**, for each predefined k. There is exactly one annotated correct reference per query; therefore Recall@1 equals top-1 accuracy. Recall@15 must be 17/17 and is a pool-integrity check, not retrieval quality. Report integer numerators and denominators as well as fractions/percentages. These are ranking diagnostics, not pair precision, identity probability or automation accuracy.
- **Identity-balanced macro:** for each of the 15 identities, report hits / its query count (14 denominators of 1, one of 3); then report the sum of these per-identity fractions / **15**, for top-1 and each k. This prevents the three-query identity from dominating the summary. It does not create 15 independent random samples.
- **Template sensitivity:** retain D112 in the primary 17, report its 1-query result and recompute micro on **16** queries and macro on **14** identities without it. This is a prespecified diagnostic, not permission to suppress it or advertise the better subset. Keep other reviewed template-overlap flags in the evaluator inventory; do not turn them into features.
- Report input/eligible/scored counts (17/17/17 expected), catalog size 15, 15 candidates per query and 255 comparisons per variant. All selected records are already D15-eligible; no new eligibility filtering is proposed. Structural/schema errors fail the run with a sanitized error and no successful partial report; valid missing text/identifier inputs stay in denominators and receive flags.
- No automatic decisions are proposed. `decision_policy: not_evaluated`; automation coverage, wrong-auto-match rate and review rate are **not evaluated**, not zero or perfect. If integrated later, `review_required` must remain available; selection of `auto_match` thresholds requires a separate decision-policy experiment. O05 stays open. Ranking alone is sufficient for this first narrow diagnostic.

This purposive, exposed, positive-only development pool cannot demonstrate performance on unseen products, unseen suppliers, representative traffic, reliable automation error bounds or behavior for products absent from the catalog. It excludes deferred D013/D019 and does not resolve D099. Even perfect 17/17 ranking supplies no business error guarantee. No IID binomial confidence interval or significance claim is proposed for these small, correlated data. No threshold selection, final split, held-out claim or product-removal scenario follows from these metrics.

### Proposed files and reproducibility contract

Proposed files (not created by F2-P): `deterministic_baseline.py` for projection, normalization and ranking; `development_baseline.py` for validated input orchestration, grading and CLI; `tests/test_deterministic_baseline.py` and `tests/test_development_baseline.py` for synthetic correctness checks. Keep functions small; no plugin interface, experiment framework or generalized schema registry. Add verified commands to README only after implementation. Update this plan and STATE with actual evidence; do not create another plan.

Proposed CLI shape, **not implemented or run**:

```text
py -3.12 -m development_baseline ARCHIVE FIRST_REVIEW SECOND_REVIEW PRIVATE_KEY --manifest MANIFEST --output NEW_REPORT_PATH
```

Use explicit caller-selected paths and no personal defaults. Require a new output path; do not overwrite inputs or previous results. Write one complete deterministic JSON report only after validation/evaluation succeeds. A single built-in versioned configuration is sufficient; serialize its complete effective values in the report rather than adding a configuration subsystem. No random seed search or tuning loop; seed is not applicable.

Record archive/private CSV exact-byte SHA-256; LF-normalized public JSON hashes including current/v1, pilot, diagnostic and adjudication manifests; canonical rebuilt-ledger hash; ordered catalog/query mapping and projected-input hashes; D15/D17/reference-rule versions; algorithm, normalization, field allowlist, placeholder and k settings; Python version/platform; code commit plus relevant working-file hashes/dirty status (commit alone is insufficient). Use canonical sorted-key compact ASCII JSON encoded as UTF-8 for derived hashes, matching existing object hashing. Keep paths/key contents/raw review text out of shared metadata. Freeze the run configuration before scoring; configuration changes produce separately identified runs and retain the prior result.

The deterministic report excludes wall-clock timestamps/timings that would prevent byte equality; runtime benchmarking is deferred. Cost is no provider calls, not a measured business saving. Store the full report at a private caller-selected path until its contents are reviewed; add only a concise sanitized results section to this plan after execution. Public reproduction instructions must accept arbitrary local input paths and explain private-input requirements; synthetic tests require no private data. Input and result hashes supplement, not replace, source/annotation provenance.

### Implementation tasks and acceptance for a later selected F2-D1

1. Recheck Git/current plan, original input availability and fresh validation. Pin this run's configuration and preserve all existing manifests, source assignments, 11 holds, observations and deferrals. Implement/reuse the shared validation boundary without changing annotation semantics.
2. Implement separate projection, normalization, T and I+T functions and synthetic tests. Test whole-suffix preservation and non-equivalence, whitespace/case behavior, missing titles, literal placeholders, conflicting manufacturer/model values, model versus part namespace separation, qualifier retention, score ties and all-zero scores. Use invented fixture products; never assert inferred identity correctness merely from similarity.
3. Implement bounded orchestration and evaluator. Synthetic catalog fixtures must include distractors and an intentionally wrong first result; independently check metric numerators/denominators, unequal query multiplicity, macro aggregation, D112-like exclusion and Recall@15 inventory behavior. Check reorder invariance of catalog/input field order, complete candidate inventory, target membership, disjoint reference/query records and deterministic output. Inject forbidden metadata and show projection/ranking are unchanged; metadata, locator/host and targets cannot influence scores. Handles are only deterministic tie-break/routing keys.
4. Test malformed inputs, provenance failure, invalid candidate IDs and safe CLI errors/no successful partial output; preserve existing validator checks. Run the narrow new tests, then the existing offline suite because loader/ledger integration is reused. These tests establish software behavior on synthetic data, **not matching quality**.
5. Only after selection of this execution task, run the bounded real-data diagnostic twice using identical inputs/configuration and compare deterministic report bytes/hashes. Report both variants, every query, failure/tie/availability counts, micro/macro metrics and the D112 sensitivity even if scores are poor. Inspect errors locally without expanding the dataset or altering labels/rules to improve the same report. Version any later development adjustment separately.
6. Inspect the relevant code/documentation diff and links, verify no restricted text or private paths in shared output, update actual checks/limitations and next step. No Git mutations, source search, LLM, paid service or final-test work.

Acceptance is correctness and reproducibility: all 17 queries see exactly 15 references in each variant; no prohibited inference features; stable tie ordering and complete per-query outputs; independently checked aggregate arithmetic; identical reruns; original inputs/manifests/holds unchanged; honest annotation and sample limitations. **There is no minimum accuracy, required improvement of I+T over T, or required extraction coverage.** Poor scores, ties or unavailable identifiers are valid completed experiment findings. Any inability to uphold the boundary is a failure to resolve, not a reason to lower acceptance criteria.

### Planning validation, open decisions and handoff

Actual checks on 2026-11-18: inspected AGENTS, STATE, revision 18/20/21 and F1/F2 sections, EVALUATION, relevant decisions, documentation/workflow/brief, loader/ledger/development-validator code and both manifests. Ran the existing `development_identities` CLI with the original local archive, both preserved CSVs and private mapping: exit 0, current normalized hash `d453ef90eeb92601e2b350d34e32d1dce523343941431579a931a3773d35b84a`, 15 identities / 32 members / 15 references / 17 queries. Its v2 path validated the checksum-bound v1 snapshot and owner membership binding against a freshly replayed ledger, not a saved output. The preserved v1 hash remains `876b97b3a6cd01ba9df4a226ea2835d760cfed817868102531d370351aefa55a`.

A separate local structural inspection using `replay` confirmed 120 pairs, 149 observations, 15 adjudications, 18/45/57 labels, 124 exposed groups, 11 holds and unchanged insufficient D099. Current/v1 candidate reviews, alias review, holds, deferrals and provenance compare equal. Field-name/type counts and query multiplicities above were inspected locally without emitting raw offers or identifier values. No personal notes were opened, no external service or additional source was used, and no baseline or software tests were run in this documentation-only task. The prior 25-test result belongs to revision 21, not this turn. Final documentation diff, whitespace and relative links/anchors were checked before handoff.

Owner accepted this bounded F2-D1 scope and the explicit development-only dependency clarification on 2026-11-18. This resolves the scope decision; do not request the same scope approval again. Next task: implement F2-D1 and run only its bounded local diagnostic when execution is requested. Routine algorithm, file, metric and test details are resolved above; no per-detail confirmation is needed. O05's acceptable error/coverage/review workload is deliberately deferred until evidence supports the discussion and is not a blocker for ranking diagnostics. Final allocation/absence parameters, independent test review, broader aliases and F3 provider/budget remain genuinely unresolved future-stage decisions; this task neither asks to settle nor approves them. Python 3.12 plus the standard library suffices for this slice without settling broader environment/deployment choices.

Owner acceptance is recorded without changing the proposed algorithms or acceptance criteria above. Documentation-only follow-up: inspected Git status and the relevant diff; whitespace checks passed. No data validation or software tests were rerun for this status update. F1 remains in progress, full F2 remains draft, and F2-D1 is ready/unexecuted.

## F2-D1 development ranking results (revision 23, 2026-11-18)

F2-D1 is complete. [The offline CLI](../../development_baseline.py) rebuilds the ledger, validates the accepted manifest and its checksum-bound owner-review snapshot, and runs both fixed variants from [the same allowlisted features](../../deterministic_baseline.py). The starting HEAD was `34cd533` with a clean worktree and index. The existing validator passed before and after extraction of the shared validation function. The original hashes and annotations were preserved, including the 11 holds, the D013/D019 deferrals and insufficient D099. The catalog uses `capacity-information-hash-v2` with 15 identities, 32 members, 15 original references and 17 cross-host queries. Original AI assessments and the owner's separate nonblinded membership review continue to support only the scoped development use.

### Measured ranking results

Each variant grades 17 input, eligible and scored queries and all 15 references per query (255 comparisons). Both variants yielded identical rankings. Exact denominators and per-identity values are in the private reports. Fourteen identities contributed one query each, and one identity contributed three.

| Slice and aggregation | Top-1 / Recall@1 | Recall@3 | Recall@5 | Recall@15 |
| --- | ---: | ---: | ---: | ---: |
| All queries, micro | 9/17 | 16/17 | 17/17 | 17/17 |
| All 15 identities, macro | 5/9 | 14/15 | 1 | 1 |
| D112 alone | 1/1 | 1/1 | 1/1 | 1/1 |
| Without D112, micro | 8/16 | 15/16 | 16/16 | 16/16 |
| Without D112, 14 identities, macro | 11/21 | 13/14 | 1 | 1 |

D112 ranked first with title Jaccard 5/34. Its query and reference share 38 of 38 common non-title fields. Those specification fields were excluded from title similarity. The template review inventory remains available to the evaluator. Template and source dependence can still affect the scores.

Target ranks 1 to 4 occurred 9, 5, 2 and 1 times respectively. Every query had a tied score somewhere in its ranking, and three had a tied target score. For seven top-1 misses the first reference shared more title tokens with the query than the annotated target. The other miss had an equal score and was ordered by handle. All titles yielded tokens, zero queries had all-zero rankings, and no comparison had an empty union.

| Explicit identifier namespace | Query available / unavailable / ambiguous (17) | Reference available / unavailable / ambiguous (15) |
| --- | ---: | ---: |
| Manufacturer | 4 / 10 / 3 | 2 / 11 / 2 |
| Model | 3 / 14 / 0 | 3 / 12 / 0 |
| Part number | 3 / 14 / 0 | 2 / 13 / 0 |

There were 0/255 complete identifier agreements and 0/17 rankings changed by I+T. Six comparisons had equal manufacturer values, one had equal model values and one had equal part numbers. None met the combined agreement rule. For all eight top-1 misses the target pair lacked comparable structured model evidence. This diagnostic used the fixed field allowlist and the full source values, including qualifiers. Title formatting differences and missing or ambiguous identifiers limit what the two scores can capture.

### Execution and verification

- The run pins the accepted normalized manifest hash and records the v1 snapshot, archive, private CSVs, public manifests, rebuilt ledger, ordered mapping, projected inputs and effective configuration hashes. Entry handles hash the projected payload with a version and occurrence number, so entries with identical or missing fields can still be ranked separately. Only those identical projections use locator order to assign occurrence numbers. The run also records Python/platform, HEAD, working source hashes and dirty status. The effective configuration SHA-256 is `04ac8848fb1c0f2cd6e44bcf1743478e12597eb1810af14f68d693add1b74232`.
- The narrow suite passed 12 synthetic tests, and the full offline suite passed 38 tests on Python 3.12.4 for Windows. The tests cover feature isolation, suffixes, ambiguous identifiers, ties, missing inputs, complete inventories, grading and unequal identity weights, rejected inputs, owner-review snapshot binding and safe output. A synthetic write test exposed that the environment refused hard links. The implementation uses exclusive file creation with cleanup of failed writes, validated before measurement.
- Two runs with identical inputs and configuration produced byte-identical private JSON reports of 354,433 bytes. Their SHA-256 is `1db323383c79b23a43b400649385b9adfb9933d311fe3a4e6f9f88671f4d68e9`. Each contains the complete rankings, evidence components, extraction statuses, target outcomes, per-identity metrics and sensitivity slice. Candidate inventories, order, metrics and provenance were checked separately against the reports. The working code and experiment inputs were held fixed after measurement. See the [verified reproduction command](../../README.md#run-the-f2-d1-development-ranking-diagnostic).
- Reviewed the code and documentation changes, checked whitespace and new relative links, and confirmed that the shared additions contain no raw offers, review prose or private input paths. Both reports are ignored by Git. HEAD and the index remain at their starting state.
- The release is small, purposive, exposed and positive-only. The annotations are AI-assisted with a scoped nonblinded owner review. Recall@15 checks inventory integrity. The diagnostic cannot establish performance for unseen products or suppliers, absent products or live automation. `decision_policy` is `not_evaluated`, and O05 remains open. Full local reports stay private. The scope used no additional datasets, providers, paid calls, final split or test reservation.

Recommended next step after review of F2-D1 is to settle the remaining F1-S protocol and independent reference-review requirements before any final split or full F2 evaluation. A later development-only ranking revision could test a targeted title feature against the observed ordering errors under its own frozen configuration. F1 is still in progress, and full F2 remains draft.

## F1-S protocol for approval (revision 24, 2026-11-18)

**Status: proposed.** Revision 23 used 17 exposed positive queries and 15 original references. Its ranking results supply no basis for choosing a test fraction, absence prevalence or automation threshold. The following sequence makes the earlier F1-S design actionable if approved.

1. **Establish the reservation pool.** Apply the F1-S leakage-block, exposure and hold rules above before assigning any partition. Keep source groups, shared locators, duplicate payloads and established aliases together. Jointly reserve suspected aliases or defer the affected blocks. Propagate development exposure across the entire block. A custodian separate from matcher development handles any semantic screening of unseen records and logs access. The earlier 106 unreviewed groups are a structural upper bound on candidate blocks. Record exclusions and structural capacity before reservation.
2. **Reserve once.** Use the exact `f1-split-v1` ordering specified above. Of N unseen releasable blocks, reserve the first floor(N / 3) for test and assign the rest to development. Freeze the reservation manifest before final annotation. Report realized counts by block, identity, query and host, including review attrition. Keep empty or unusable reservations visible. Subsequent cross-partition aliases or developer exposure invalidate the affected test blocks. Log and retire them without replacement.
3. **Construct targets consistently.** For this proposed release, extend the approved development rule `capacity-information-hash-v2` to both partitions, superseding the earlier draft's capacity/hash tie-break. Use one original reference per established identity and nonduplicate cross-host queries against the full partition catalog. Keep D15 exclusions auditable and apply D17 v1.1. Keep unresolved eligible requests in coverage and review denominators. Separate their unsupported automatic decisions from correctness metrics.
4. **Verify every test target independently.** Before predictions, a human checker independent of target preparation and matcher development records an initial judgment from the original offer fields and frozen policies. Hide AI assessments, proposed labels, source cluster IDs, scores and rankings. Use opaque locators. Verify eligibility, reference/query membership, complete identifiers, material qualifiers and separation from other catalog identities. Record pair judgments as `same_variant`, `different_variant` or `insufficient_evidence`, with field locators, rationale, reviewer role, date and policy version. The custodian then compares the sealed judgments with the proposals and checks reference selection against the reviewed inputs. Preserve both versions. Refer disagreements to a second independent human for evidence-based adjudication where available. Otherwise retain unresolved targets and report their count. The prior nonblinded owner review covers development only.
5. **Check controlled absence separately.** After identity freeze, use the specified `f1-absence-v1` ordering within each partition to remove the first floor(M / 5) of M releasable identities. The checker verifies complete removal and alias separation against the reduced catalog. Uncertain absence remains unresolved. Report the realized count and catalog size, and mark the scenario unavailable for zero removals. Report paired present and absence outcomes separately. The 20% parameter describes a constructed stress test.
6. **Release gate.** Freeze the F1-S inputs, policies, manifests, independent judgments and adjudications by hash before evaluation. Keep detailed test evidence private and outside developer tuning. Report exclusions, disagreements, unresolved targets and independently verified counts with their denominators. If an independent checker is unavailable, label any subsequent holdout provisional and AI-assisted. Final quality claims require independent review and adequate realized capacity. O05 remains open for the separate decision-policy experiment.

**Decision requested.** Approve or amend the one-third block reservation, one-fifth controlled removal, common v2 reference selector and independent human review gate. Reviewer availability remains unconfirmed. This revision proposes rules only. Implementation and data allocation are separate tasks.

## F1-S approval (revision 25)

The owner accepted all four decisions in revision 24 with the following clarification. Define and record the preliminary eligibility criteria before ordering the blocks. N counts every unseen block passing those criteria before final annotation. Later unresolved judgments and exclusions remain visible in the original reservation inventory with their reasons and do not trigger replacement.

Next task: prepare reproducible structural pool accounting under the approved rules. No allocation or annotation has occurred. Availability of an independent human verifier remains unconfirmed.

## F1-S structural pool accounting (revision 26)

**Preliminary inclusion rule.** Start with assigned records only. Use the complete F1-L connected blocks (source membership, shared locators and exact canonical payload duplicates). Exclude an entire block on any propagated exposure or active hold. Require at least one pair of different hosts with different payloads within the block, the minimum structural capacity for a reference and query. Two hosts and two distinct payloads suffice for such a pair to exist. Keep all locators when counting the block. The known development alias in group 122 is internal to an exposed block. The recorded scoped alias review supplies no further links into the unseen pool. A newly reported suspected alias requires joint handling or deferral before allocation. No semantic search of unseen offers was performed.

| First applicable disposition | Blocks | Source groups | Distinct assigned records |
| --- | ---: | ---: | ---: |
| Prior semantic exposure | 124 | 124 | 1,484 |
| Active hold among unseen blocks (054/063 shared membership) | 1 | 2 | 10 |
| Single host | 46 | 46 | 225 |
| Multiple hosts with only one distinct payload | 0 | 0 | 0 |
| Included | 60 | 60 | 554 |
| Total | 231 | 232 | 2,273 |

Nine exposed blocks also have holds. After exposure and holds, 106 blocks contain 779 records. The preliminary denominator **N = 60** spans 26 hosts. The 14,389 unassigned archive records fall outside the inventory. Identity, D15 eligibility, reference suitability and usable query counts await annotation. Preserve subsequent attrition against the original inventory.

**Reproduction and checks.** Generate the private ledger with the [F1-L replay command](../../README.md#replay-the-f1-annotation-ledger), then run the following from the repository root. The script verifies the LF-normalized ledger checksum and emits aggregates only. Missing disposition keys denote zero.

```powershell
py -3.12 -m f1_pool "path/to/ledger.json"
```

Replayed the hash-verified original archive and three private CSVs offline and checked parsed equality with the pinned ledger. An independent calculation on the loaded objects directly tested cross-host pairs for unequal payloads and confirmed 60 qualifying blocks. No split ordering, allocation or annotation was performed. The next separately scoped action is reservation under revision 25 after checking for new exposure, holds or alias links. Independent verifier availability remains open.

## F1-S reservation (revision 27)

The owner authorized reservation through manifest freeze. Replay of the original inputs matched the revision 26 ledger and pool. Project records contained no intervening exposure, hold or alias updates. This check covers recorded events only.

| Partition of previously unseen pool | Blocks | Assigned records | Distinct hosts |
| --- | ---: | ---: | ---: |
| Test | 20 | 194 | 26 |
| Development | 40 | 360 | 26 |

The private manifest binds sorted group IDs and original record locators to their partitions and pins the input ledger. SHA-256 of its exact UTF-8/LF bytes is `8e9f58890bad8661608f47f6e655b278e440f908199ae636d113f733da2ad3d8`. To reproduce from the revision 26 input, supply a fresh private output path:

```powershell
py -3.12 -m f1_pool "path/to/ledger.json" --reservation "path/to/reservation-copy.json"
```

A second computation reproduced the frozen bytes. Independently checked digest order, cutoff, unique blocks, disjoint record sets and complete coverage of 554 locators. Identity and query counts await annotation. Preserve this inventory and record subsequent attrition without replacement. Next action is to arrange custodian access and independent verification before test target preparation.

## F1-S reconciliation intake (revision 28)

The owner supplied the 2026-11-21 private reconciliation. Aggregate CSV checks confirmed 20 reserved blocks, 194 offers, zero eligibility exclusions, 21 proposed variants and 74 proposed queries. Under the custodian's reconciliation criteria, 11 variants and 41 queries passed; 10 variants and 33 queries remain deferred. The report records explicit same-variant agreement on all 74 target pairs. Full membership disagreements affected 69 offer rows; the independent worksheet-based reference choices differed for four variants. The pair table contains 863 agreements and 161 unresolved disputes across 1,024 jointly assessed pairs, plus 153 assessed on one side only. No adjudication was reported.

The private summary SHA-256 at intake was `10f2a606f2f8a4fe08df81d0737fe088aa4d22f0f82c4e0b749b31edb6c7cabd`. Original seal verification and selector replay are reported by the custodian. Intake checked aggregate tables only. Reviewer roles derive from the submitted materials; independent human provenance requires confirmation for release. Preserve the original inventory and deferred cases. Next confirm review provenance and freeze the accepted target inventory and supporting evidence before evaluation. Controlled absence requires separate verification.

## F1-S present target freeze (revision 29)

On 2026-11-21 the owner confirmed that the initial checker was an independent human blinded to the custodian proposal. The private present-scenario manifest binds 11 original references to 41 unique queries using the sealed offer inventory's opaque IDs. Its exact UTF-8/LF SHA-256 is `5eda9e706d3d376edccf2a0a1a100f8f8e6baf9022ff8bab8617e57e67ad47b6`. The manifest pins the reservation, offer inventory, reviewed policy, custodian and checker evidence, comparison tables, summary and comparison script. The pinned target comparison retains all 74 proposed links including the 33 deferred queries. No adjudications were supplied.

Checked both sets of delivered seals, custodian archive member hashes, offer hash, and exact coverage of the reserved test locators. Every accepted query has an explicit positive judgment in both worksheets, a common chosen reference, a different source host and different payload. Reference and query sets are disjoint. Read back the new manifest and verified its contents. No matcher predictions or semantic reannotation were performed. Next separately construct and independently verify the controlled-absence scenario under revision 25, preserving the present inventory.

## F1-S controlled absence preparation (revision 30)

For the frozen test inventory only, used the exact custodian identity strings from verified rows of the hash-pinned target comparison. Confirmed a one-to-one mapping to all 11 frozen references and equality of all query sets. Sorted by SHA-256 of UTF-8 `f1-absence-v1|identity|` plus that identity string, with the string as tie-breaker. Removed the first floor(11 / 5) = 2 references in a separate catalog. Nine references remain; 12 frozen queries belong to the two removed variants. Their absence judgments are pending.

Private scenario manifest SHA-256: `965aabae2ea81507dcfb395275f3bdba289d611816bb9a3531d7e2895b774db1`. Private checker packet SHA-256: `397c00d2b1887bd99230f1ec87529a75ccbc5daa17f47ea589c62c998847f337`. Checked source hashes, unchanged present manifest, packet integrity and worksheet coverage of 18 removed/retained comparisons and 12 query memberships. Next obtain independent judgments and per-variant removal/alias conclusions before marking absence confirmed. No predictions were run.

## F1-S controlled absence verification (revision 31)

Matched both submitted worksheet SHA-256 digests to the checker seals and all 30 unique requested pairs to the pinned scenario. All rows include field references, rationale, reviewer role, date and policy. All 18 comparisons against the nine retained references were judged different. Of 12 query memberships, 11 were judged same and one insufficient. The checker confirmed absence for one removed variant (7 queries) and left the other unresolved (5 queries, including 4 positive memberships). Preserve the original two removals, all 12 queries and their dispositions; only 7 queries have a confirmed absence target.

Private verification manifest SHA-256: `ebd88b1cfc46c7fbd5a8a78464d6ee4c7afdb9c5c461e5fd0c60251f57035184`. The new insufficient judgment conflicts with a frozen present-target membership. Preserve both observations and the original freeze; refer the case for independent adjudication before relying on that present target. No replacement, prediction or scoring was performed.

## F1-S adjudication handoff (revision 32)

Prepared a private blind packet for an independent human to assess the single disputed membership. The packet contains the two original field objects under fresh labels, the reviewed policy, instructions and one blank judgment row. The mapping is kept separately. Verified the source packet hash, archive integrity, exact field and policy equality, worksheet and file list. Packet SHA-256: `973a3f1cfc8e96f7ac2f26551df217a3b8287bdd19f4f8f4609b60a2a1054ca1`. Await the sealed judgment and checksum before reconciliation. Existing dispositions remain in effect.

## F1-S supplementary assessment intake (revision 33)

The returned single complete worksheet row gives insufficient evidence under D15 and D17 v1.1 and identifies its author as an independent AI reviewer. Verified the delivered SHA-256 (`f869cc937c16c2e44589cc928de9a2e3cd2791e7c275f102ae77bd7d5cbdb4d4`), packet hash and opaque pair mapping. Preserved the worksheet and seal privately as supplementary AI evidence. Human adjudication remains open. Keep the disputed present target flagged and the original freeze intact. The controlled absence inventory retains seven confirmed and five unresolved queries. A new independent human can use the original blind packet without access to this assessment; otherwise retain the unresolved disposition.

## F1-S human assessment intake (revision 34)

On 2026-11-22 the owner relayed the human reviewer's clarified same-variant judgment for the disputed pair. The reviewer considered the matching identification and display characteristics, the contrast discrepancy and the one-sided height-adjustment statement. Private assessment SHA-256: `228104058926a56b89edaa24e322fc3cc84b89749e95dbb1c3a2d0f2415e0feb`. Receipt date is recorded separately from assessment date. Confirm that this adjudicator was independent of target preparation, prior judgments and matcher development and assessed the blind material before seeing earlier decisions. Obtain the assessment date and role for the event record. Once confirmed, reconcile the five pending queries against the nine already-checked remaining references and version the effective result. No change to the original seals or release counts at intake.

The owner confirmed the assessment took place on 2026-11-21 at 23:58, with the role of independent evaluator. This corrects the date in the previous private metadata version. Corrected record SHA-256: `5797cc1b40db956515bd177040cd56cbc0e5eb9a387160a3ba422ccaa93ea639`. The private metadata update binds the prior assessment by hash. Confirmation that the evaluator had not seen prior judgments before the initial decision remains outstanding.

## F1-S effective adjudication (revision 35)

On 2026-11-22 the owner confirmed that the independent human evaluator reached the initial judgment before seeing earlier assessments, including the AI judgment. Accepted the clarified same-variant decision dated 2026-11-21 at 23:58. Rechecked sealed worksheet hashes, exact membership coverage, all 18 different-variant comparisons and consistency with both frozen scenarios. The adjudicated pair retains its original present target. Both removed variants now have confirmed absence for all 12 affected queries against nine retained references. The earlier observations and versioned decisions are preserved. Effective private verification SHA-256: `1b5f0a34acfb11b917953d70a2379465f4470c8f1e324d866cc3a5e4cfb0b2ed`. No predictions or scoring were performed.

## F1-S test access audit (revision 36)

The project coding chat displayed the two adjudication offers and compared their fields for human assessment. A verifier summary in that chat disclosed identity-bearing details for five opaque offer IDs, including the same pair. The private crosswalk maps these events to two of the 20 original test blocks. Both are retired without replacement under revisions 24–25. One block supplied two accepted references, including a retained reference in the absence scenario. The other supplied one accepted reference. Together they account for 19 reserved records and 13 accepted queries.

| Frozen inventory | Before audit | Eligible after audit |
| --- | ---: | ---: |
| Reserved test blocks | 20 | 18 |
| Blocks contributing accepted present targets | 9 | 7 |
| Present catalog references | 11 | 8 |
| Present queries | 41 | 28 |
| Controlled-absence removed variants | 2 | 0 |
| Controlled-absence queries | 12 | 0 |
| Reduced catalog references | 9 | 8 |

The eight-reference present catalog supports a bounded evaluation on 28 queries from seven blocks. Eleven other surviving reservations contribute no accepted targets. The original ten deferred variants and 33 deferred queries retain their recorded dispositions. The independent human adjudication remains `same_variant`. All 18 original separation judgments and all 12 effective absence memberships still apply to the original nine-reference scenario. Both removed variants lost independent eligibility, so controlled absence cannot be measured.

The private audit v1 records all 20 block dispositions, the developer-visible events, and the effective catalog and query membership. Its exact SHA-256 is `7266d6ad59225da27bdd665d0e62690ba9bb3adbc49439885df465f0e0f40edd`. Matched the private crosswalk to all 194 reserved locators, checked the versioned evidence chain, replayed the audit byte for byte and cross-checked the surviving targets against the pinned target comparison. Hashes, counts, opaque inventory operations and role-scoped custodian access alone supply no evidence of further developer exposure. The audit covers recorded events; unlogged access remains unknown.

Next freeze the effective present-only evaluation inputs and configuration against the audit before a separately scoped matcher run. Preserve the absent scenario as unavailable. No predictions, scoring, policy changes or new annotation took place.

## F1-S present ranking freeze (revision 37)

Froze the effective catalog and queries against the revision 36 audit and the original present manifest. The private package contains four JSON members. The inference input holds eight references and 28 queries keyed by projected-offer handles. A separate grading key binds each query handle to its expected reference. The configuration fixes the ranking and reporting rules. The manifest pins the package members, input evidence, builder, ranking sources at `38c840c` and runtime (CPython 3.12.4 on Windows). Exact package SHA-256 is `5277a9f03c6f6046aa57257cecebb5c50591a7512abbcc5eae8c5bd6d0a20ae6`.

Use the existing development projection, handle construction and tie rules for both T and I+T. Rank all eight references for every query (224 comparisons per variant). Report top-1 and Recall@1/3/5/8 by query and as an unweighted mean across the eight identities. Recall@8 checks complete catalog coverage. Seven reservation blocks contribute. Controlled absence is unavailable and the decision policy remains unevaluated.

A second build reproduced the frozen bytes. A separate archive check verified each member digest, reconstructed all 36 projected entries and matched all 28 grading links to the audited catalog. Original fields stayed out of tool output. No predictions were generated. Next run the two frozen rankers offline using the inference input alone, then grade the saved rankings separately.

## F1-S present ranking results (revision 38)

Starting at clean commit `9738d99`, checked the revision 37 package, inference input and configuration digests, frozen source hashes and CPython 3.12.4 runtime. Applied the existing normalization and ranking functions offline to all 28 queries against the eight references. Saved all eight ordered candidates per query and variant (224 comparisons per variant) before accessing the grading key. A second inference process reproduced the exact prediction bytes.

| Metric for both T and I+T | Micro, 28 queries | Macro, eight identities |
| --- | ---: | ---: |
| Top-1 / Recall@1 | 18/28 | 61/80 |
| Recall@3 | 28/28 | 1 |
| Recall@5 | 28/28 | 1 |
| Recall@8 (inventory check) | 28/28 | 1 |

The target ranked first 18 times, second four times and third six times. The structured identifier agreement rule fired on 0/224 comparisons. Both variants produced the same complete ordering for every query. The grader verified the prediction digest and the frozen grading key before scoring. A separate check reconstructed the sort order from the saved score components and recomputed every aggregate from membership in each top-k prefix.

Private SHA-256 digests are `cc34c67c94af2c25c1089f56a4dbcd6c6286a46e016ebc7562a7ac93a16d1a89` for predictions and `26ebec4faf9fb9d0e30327693480e2d7b73d688e766a178d998969b367223356` for grading. The result covers accepted present targets from seven blocks. Controlled absence is unavailable and automation remains unevaluated under O05. No thresholds or matcher changes were made. Next review feasibility against the development evidence and the outstanding evaluation gaps before selecting further work. Reserve future matcher tuning for development data.

## Feasibility review and next experiment (revision 39)

Continue with a bounded operator-assistance experiment. Title ranking placed the target in the first three for 16/17 development queries (15 references) and 28/28 accepted frozen test queries (eight references). Choosing the first suggestion would have missed eight and ten targets respectively. Both runs gave identical orderings with the identifier rule enabled. Use T as the simpler fixed baseline for the pilot. The catalogs, query populations and review provenance differ, so the two fractions cannot establish improvement or be pooled into a live accuracy estimate.

The development results distinguish two costs of using a shortlist. Seven targets were visible in positions two or three, where the reviewer would have to override the first suggestion. One target was fourth, where a reviewer limited to three candidates could never select it. A full-catalog fallback is therefore part of the experiment. Neither run measured reviewer time, erroneous acceptance or unresolved decisions. All accepted targets were present. Controlled absence remains unavailable, O05 is open, and the required F3 comparison still needs a permitted data path and an authorized model/run budget. The evidence supports continuing feasibility work; F4 remains open.

**Next experiment.** Does offering the top three first reduce time to a correct exact-variant decision compared with searching the full catalog? Use the saved revision 23 development rankings, all 17 queries and all 15 references. Keep the measured test set closed to tuning. Prepare two local review conditions with identical offer fields and controls: an unranked full catalog, and the T shortlist with the option to open that same catalog. Both allow an unresolved response. Keep targets, prior assessments and scores hidden. Use only material permitted for the reviewers' access.

For a paired pilot, recruit two reviewers unfamiliar with the development answers. Assign each query to both conditions across different reviewers, balance the conditions within reviewer (8/9), and vary presentation order. Each reviewer sees each query once. Before collecting responses, freeze assignments, candidate order and timing rules. Record elapsed decision time, selected reference or unresolved response, and full-catalog openings. Report paired time differences on jointly correct cases with their denominator, plus correct, wrong and unresolved counts and total time across all 17 attempts per condition. Treat the development targets as the existing reviewed comparison key. Report disagreements for inspection. This small pilot can guide a later operator study; a speed claim requires actual timed decisions and an explicit assessment of errors.

First prepare and validate the private pilot packets and response sheet offline. Verify coverage, concealment of the key, availability of every reference through fallback and the rank-four case. Reviewer availability is unconfirmed. The review checked both saved report digests against revisions 23 and 38; it used existing aggregate results and collected no new decisions.

## Development pilot packet freeze (revision 40)

Two private, self-contained offline forms are ready for authorized local use. The saved revision 23 report matched its recorded SHA-256. Only the 32 mapped development source records were read from the checksum-verified archive. Their original title and allowlisted manufacturer, model and part-number fields reproduced the report's projected-input digest. Both conditions show these same fields and use the same reference-or-unresolved response control. The narrower display can omit specifications present in the source offers. No ranking was recomputed and no F1-S test artifacts were opened.

Each reviewer has all 17 queries once. A has eight shortlist and nine catalog tasks; B has nine shortlist and eight catalog tasks. Every query changes condition and ordinal position across reviewers. The shared full catalog uses a fixed shuffle independent of T and neutral display letters. Only shortlist tasks include the three suggested letters. A private organizer manifest freezes both task sequences, conditions, candidate order, timing and analysis rules. The comparison key is separate. A private SHA-256 inventory binds both participant files, manifest and key.

The timer starts when Start reveals the offer and stops on valid Save decision submission. It includes catalog expansion and records monotonic elapsed milliseconds, the selected letter or unresolved decision, and whether the reviewer opened the catalog from suggestions. Completed decisions lock and persist in local browser storage, with JSON export between tasks or at completion. An interrupted active task stops the session for organizer review. Breaks belong between tasks. Use one fresh browser profile per reviewer and keep the same file, path and profile for the session.

Validation covered all 34 assignments, all 17 ordered T triples, the common 15-reference inventory, projection hashes and all four frozen file hashes. Inspection covered complete participant directories, embedded data and form source. Each directory contains only its form, with no scoring key, raw locators, ranking handles, scores or previous assessments. On isolated copies, offline Chrome exercised 34 synthetic submissions and both exports. Checks covered initially empty selections, unresolved and selected responses, fallback use and non-use, persisted progress, interruption handling and the rank-four target selected from the expanded catalog. Released forms contain no response rows.

Pack preparation ends before recruitment, distribution or collection. Before a session, confirm permitted access to the source content and two available reviewers unfamiliar with the answers, verify frozen checksums and use a clean browser profile with local saving and downloads available. Give each reviewer access only to their assigned form. Later report paired time differences for jointly correct queries with the denominator, alongside all-attempt time and correct, wrong and unresolved counts per condition; disclose interruptions and inspect disagreements. The existing AI-assisted, nonblinded development key, small positive-only catalog and repeated exposure to the catalog limit interpretation. There are no human timings or measured time savings.

## Timed development pilot results (revision 41)

The owner supplied two complete exports and reported that the reviewers worked independently without access to previous answers. Verified the four frozen file hashes, packet names, all 34 task positions and conditions, available choices, fallback flags and positive integer durations. Paired responses by original query across reviewers. Exact copies of both exports remain private.

| Condition | Attempts | Correct against frozen key | Wrong | Unresolved | Total elapsed time | Median task time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Three suggestions with fallback | 17 | 17 | 0 | 0 | 1635.336 s | 25.211 s |
| Full catalog | 17 | 17 | 0 | 0 | 728.040 s | 35.392 s |

All 17 pairs were jointly correct. Shortlist minus catalog time was negative in 10 pairs and positive in seven. The median paired difference was −13.158 s and the mean was +53.370 s. Reviewers opened the catalog in five of 17 shortlist attempts. The only target outside the first three was correctly selected after fallback. That attempt took 944.237 s versus 49.597 s in the catalog condition, accounting for 894.640 s of the total 907.296 s difference. The export measures elapsed time and cannot establish whether that task was interrupted. Retain it in the primary results and ask about interruptions before interpreting its duration.

A reported possible duplicate was checked against both displayed reference titles and their corresponding query titles. The two references have different complete model codes, and each reviewer selected the frozen target on both queries. The observation does not warrant merging references or revising the key. The paired median favors suggestions in this small positive-only pilot, while total elapsed time favors the full catalog. Two reviewers and different people timing each side of each pair limit attribution and generalization.

## Pilot interruption follow-up (revision 42)

The owner reports intermittent distractions for both reviewers and that reviewer B left the computer during task 9. The duration away is unknown. Retain all original decisions and elapsed times in the primary analysis. All 34 decisions agree with the frozen key.

As a secondary sensitivity check, omitting both attempts for the interrupted query leaves 16 jointly correct pairs. Suggestions were faster in 10/16, with a median paired difference of -16.181 s (shortlist minus catalog, rounded). Total elapsed time was 691.099 s with suggestions and 678.443 s with the full catalog. This subset omits the only rank-four target and may include other distractions. It cannot estimate uninterrupted performance for the full pilot.

Repeating these tasks with the same reviewers would introduce familiarity. A future estimate of focused decision time calls for fresh reviewers unfamiliar with the tasks, dedicated sessions, breaks between tasks and a rule fixed in advance for flagging and analyzing interruptions.

## F3 data path and development comparison protocol (revision 43)

Rechecked the [publisher README](https://raw.githubusercontent.com/merialdo/research.alaska/main/README.md) and [license](https://raw.githubusercontent.com/merialdo/research.alaska/main/LICENSE). The publisher describes web-source specifications; the MIT text names software and associated documentation. Neither source expressly addresses sending merchant offer text to an inference provider. D16 records project acceptance of bounded local feasibility and unresolved underlying-content rights. External inference has no established permission or approved spend. Plan for inference on this machine with network access disabled, private inputs and outputs, and no remote fallback. This is a project processing boundary, not a finding of ownership or a general license.

Proposed development diagnostic: one independent request per revision 23 query, all 15 references in the frozen rank-independent catalog order. Supply the same title and identifier projection, opaque candidate labels and exact-variant instructions. Withhold T order, scores, targets and participant responses. Request up to three distinct candidate labels in descending preference or an empty list for insufficient evidence. Reject unknown or duplicate labels and malformed responses. Score top-1 and top-3 hits against the frozen development key over all 17 attempts, with invalid, failed and abstained attempts counted as misses and reported separately. Compare query by query with saved T (9/17 and 16/17). Report disagreements, elapsed runtime and actual cost. Positive-only, exposed development results cannot establish absence handling or automation quality.

Before measurement, inventory available memory, hardware and local model files, choose a current model that fits, review its license, then pin weights, runtime, prompt, schema, input hashes and decoding settings. Check offline operation with a synthetic request. Limit the measured run to 17 requests with no retries or paid calls. Neither ollama nor llama-cli was found on PATH in this check; other installations and model weights remain unverified. No model was installed or run, no offers were sent, and no held-out data were accessed.

## F3 synthetic local inference check (revision 44)

The installed text-only Qwen3.5-4B Q4_K_M GGUF matched SHA-256 217002fa8008ef4fc6d548353a3aebef055a96e6ff8e0e2c0953ef8254a89c14. The installation record identifies ggml-org revision 8d43d974efc48399cb58957ad49c8b26bf5a109c, Apache-2.0, and native llama.cpp b12774 for Windows x64 with CUDA 12.4. Started the local server with one slot, 2048 context tokens, offline mode and loopback binding. One proxy-free chat request with a fictional offer and 15 fictional references returned the expected single letter in the JSON candidates array and stopped normally. Usage was 720 prompt and seven completion tokens. Settings were temperature zero, seed 43, JSON object response, thinking disabled and an 80-token output limit. The temporary server stopped after verification.

The installation record documents a separate server/client test with outbound firewall blocks. This synthetic check did not reinstate those rules or test OS-level isolation. No development or test offers were processed. Next pin the final prompt, schema, decoding and development inputs, check the token budget for every rendered request including output reserve, and establish the offline boundary for the private run before measuring. The synthetic result establishes API compatibility only.

## F3 development request freeze (revision 45)

The [request configuration and output validation schema](../data/f3-development-request.json) fix the English system instruction, local model alias, JSON object mode, disabled thinking, seed 43, temperature zero and 80 output tokens. Remaining sampling defaults belong to the pinned b12774 build. Each independent request contains a system message and one compact UTF-8 JSON user message with the offer and the shared, letter-keyed catalog in frozen A–O order. The model sees only title, manufacturer, model and part-number fields. The validation schema applies after generation. Preserve separate counts for abstentions, format failures and execution failures, and the 17-attempt denominator from revision 43.

Verified revision 23 report and projected-input hashes and the frozen revision 40 source packet and organizer manifest. Prepared 17 private request bodies. Checked every saved digest, setting, query mapping and full 15-reference inventory against the other reviewer packet. The private freeze manifest binds each body and rendered prompt, source files, catalog order, runtime executables, GGUF and public configuration. Its SHA-256 is `fb4cfd5e25fb9733dffd4d333ff9c97c0b12df23f260b3e65384f082df9f3805`. Recheck the manifest and request hashes before dispatch.

The server rendered the system instruction with two synthetic user messages. Substitution into the captured wrapper matched the second rendering exactly. Local GGUF tokenization matched the server's 115-token synthetic control. The private requests were then counted using the local offline tokenizer in the network-restricted sandbox. All 17 fit unchanged: 843–955 input tokens, at most 1035 including output allowance, leaving at least 1013 of the 2048 context tokens free. No private body went to an HTTP endpoint. No inference, paid call, participant response or F1-S test input was used in this freeze.

Next establish and verify the server and client outbound block for the duration of the measured run. Then submit the frozen bytes once per query, verify the active runtime and actual usage against the freeze, grade locally with the development key and report paired results against saved T. OS-level isolation for measured inference must be checked at execution time; the template-only server was stopped after the synthetic control.

## F3 local development comparison results (revision 46)

On 2026-12-01 the pinned local Qwen3.5-4B Q4_K_M model received each of the 17 frozen request bodies exactly once. Rechecked the manifest, request, report, configuration, GGUF, tokenizer and server hashes. Verified the loopback listener belonged to the new server process. Both executables had active outbound firewall blocks outside loopback. An initial isolation check stopped before any inference because the IPv6 probe reported an unavailable route. In the measured session IPv4 returned access denied and IPv6 reported network unreachable with its block active. The server stopped and the temporary rules were removed after each session.

| Development measure | Saved T | Local Qwen3.5-4B |
| --- | ---: | ---: |
| Target first | 9/17 | 17/17 |
| Target in top three | 16/17 | 17/17 |

All 17 first choices also matched the separate frozen pilot answer key. At rank one the model recovered all eight T misses and retained all nine hits. At top three it recovered the rank-four target and retained the other 16. There were zero abstentions, invalid outputs and request failures. All input-token counts matched the freeze and all completions respected the 80-token limit. Sequential request elapsed time totaled 7.124 s (median 0.406 s), excluding model startup and grading. External API cost was zero. Local electricity and hardware costs were not metered. Raw responses, per-query grades and checksums remain private.

This is a small, exposed, positive-only development comparison against an AI-assisted key. The run did not measure wrong acceptance on absent products, held-out accuracy, reviewer time or deployment precision. Next review the ranking gain alongside the missing negative cases and O05 criteria before proposing a decision-policy evaluation. Keep F1-S closed to tuning.

## F3 controlled absence development freeze (revision 47)

Starting with all 17 revision 23 queries, removed only the keyed reference from each revision 45 request. Verified SHA-256 for the report, original freeze, 17 bodies, configuration and source archive. Checked the target against both frozen pilot key mappings. Read only the 32 development offer objects and reproduced their projected-input digest. Restoring the removed entry at its original position reproduced every original request byte for byte. The 14 retained letters keep their original order and fields. Offline tokenization with the pinned template, tokenizer and GGUF counted 784–891 input tokens. With the 80-token response reserve, the largest request leaves 1,077 of 2,048 tokens free.

Under [monitor identity policy v1.1](../EVALUATION.md#monitor-identity-policy-v1), the agent checked the complete manufacturer/model or part designations against the source objects and prior membership and alias findings. The private evidence records field values, qualifiers and the basis for separating close models, including touch suffixes. The provisional pair tally is 238 different, zero same and zero insufficient. Earlier owner review covered development membership and noticed aliases after exposure to the AI proposals. It provides no independent confirmation of removal. Following the membership and alias checks used in revisions 30–31, the private blind packet mixes all 17 removed-target memberships with the 238 retained comparisons and supplies original fields, the policy and a blank worksheet.

| Query disposition before inference | Count |
| --- | ---: |
| Qualified absence | 0 |
| Excluded for a confirmed retained equivalent | 0 |
| Unresolved pending independent verification | 17 |

The private manifest SHA-256 is `593ee1a25a3c29660aed018bb67ef2cb26a8a0141f080687bf8091b360863255`. It binds the 17 prepared bodies, empty eligible inventory, case mappings, assessments, review packet, configuration and scoring protocol. No cases were replaced. No F1-S inputs, T recomputation, participant answers, model outputs or generation were used.

Before any request, reconcile sealed independent human judgments on membership and all retained references. Record disagreements and adjudication or leave cases unresolved. Freeze qualifying cases in a successor manifest, verify hashes and re-establish local runtime isolation as in revision 46. Run only a separately authorized nonempty inventory, once per case with no retries. At zero attempts rates are undefined.

Score each scheduled attempt once. A failed execution or missing completion is an execution error. For a returned completion, require exactly one JSON object with the sole key `candidates` and an array of up to three distinct available letters. Malformed JSON, duplicate keys, extra text and unavailable letters, including the removed letter, are invalid format. A valid empty list is correct. A valid nonempty list is a wrong suggestion. Report all four counts and rates over the same denominator including errors. This diagnostic measures suggestions on a constructed development catalog. O05 remains open.

## F3 controlled absence review reconciliation (revision 48)

The owner supplied the completed offline review. The reviewer attested to personal independent blind assessment and reported no assistance or limitations. Verified the embedded judgment checksum, revision 47 manifest and artifact hashes, all 255 unique pair mappings, cited field names on each side, rationales, dates, role and policy. The reviewer rated all 17 removed-target memberships same and all 238 retained comparisons different. Each query has a confirmed membership and 14 confirmed separations. All 17 qualify, with zero retained equivalents, unresolved queries or disagreements requiring adjudication.

The reviewer reported recognizing different brands or models immediately from the titles in most cases. For 237 of the 238 different judgments the reviewer cited only the two title fields. Three of the 17 same judgments also cited only titles. Of the retained comparisons, 172 cross manufacturer boundaries and 66 share a manufacturer according to the frozen identity evidence. Many rationales are brief and repeated. The field citations describe the basis recorded by the reviewer. Review time and the performance of a title-only matcher were not measured. This constructed set has limited coverage of difficult near-equivalents.

The private successor manifest SHA-256 is `e120d2b7e2d7cafd67ff2ad8525f0e09e64a7f84d6a6271c858fd0957b1f9532`. It binds the original export, per-query reconciliation, scoring protocol and all 17 eligible bodies copied byte for byte from the revision 47 freeze. No inference was run. Before a separately authorized run, verify the seals and runtime isolation, then submit each eligible body once and report the four prespecified outcomes over 17 attempts. O05 remains open.

## F3 controlled absence development results (revision 49)

Submitted each of the 17 revision 48 eligible bodies once to the pinned local model after verifying the freezes, body hashes, runtime files, loopback listener and temporary outbound blocks. The client probe returned access denied for IPv4 and network unreachable for IPv6. The server stopped and the temporary rules were removed after the run.

| Outcome | Attempts | Rate |
| --- | ---: | ---: |
| Correct empty list | 3/17 | 17.6% |
| Valid nonempty list with a wrong suggestion | 14/17 | 82.4% |
| Invalid format or unavailable letter | 0/17 | 0% |
| Execution error | 0/17 | 0% |

All prompt token counts matched the freeze and all completions respected the 80-token cap. Sequential requests took 5.969 seconds in total, excluding startup and grading. Private grading SHA-256 is `78916076c2fbb4e09f2311bebe0b09471f6aab624399186c1e80cb1911e58646`. The model frequently suggested a retained reference after removal of the exact variant. This constructed development result measures suggestions only. Next inspect the 14 wrong suggestions before proposing changes to candidate presentation or abstention. O05 remains open.

## F3 controlled absence error analysis (revision 50)

Reconciled the 17 saved raw candidate lists with the sealed grades and the exact requests. Reviewed all ranks against the visible offer and candidate fields, using the frozen identity evidence to resolve manufacturer names. Eleven wrong lists contained one suggestion and three contained three, yielding 20 wrong selections across 14 queries. Nineteen selections and 13 first choices shared the query manufacturer. All 13 queries with a retained same-manufacturer option received a wrong same-manufacturer first choice. Among the four queries without such an option, three received an empty list and one received a cross-manufacturer 24-inch suggestion.

Observed overlaps included adjacent model numbers within one line, a shared numeric stem with a different touch suffix, a matching diagonal across different lines, and repeated retailer wording. Some same-brand selections shared little beyond the brand. One reference appeared six times, including as first choice for three offers of one removed identity. Counts therefore describe these requests and this fixed catalog order. The model supplied letters only; the feature comparisons are retrospective interpretations. The private per-rank inventory SHA-256 is `056b5bb253d610bb5bcdac2e2d6b0313622758e121c386c48862d2cc5756ddf6`. No new generation or test inputs were used.

Proposed next experiment: change only the instruction to require positive exact-variant evidence for each returned candidate and an empty list when all available models conflict. Freeze that prompt before running both present and absent versions of the same 17 queries. Compare correct empty lists with the existing 3/17 and track any loss against the existing 17/17 present top-1 hits. This would be a development iteration on exposed cases. O05 remains open.

## F3 paired exact-evidence prompt experiment (revision 51)

Replaced only the system message with the [exact-evidence instruction](../data/f3-exact-evidence-prompt.txt). Retained every user message, catalog order and decoding setting from revisions 45 and 48. Froze 34 bodies and the scoring protocol before inference (manifest SHA-256 `08ec3cfcf76808b134ba97ca35e9c26a3af801617a6c69276277e83dfc5a1b43`). Paired the two conditions by original request and alternated which came first. All 815-986 input-token counts matched runtime usage and each completion fit the 80-token reserve. Verified pinned runtime and model hashes, the loopback listener and outbound isolation. Sent each body once and stopped the server and removed temporary firewall rules.

| Development measure | Original instruction | Exact-evidence instruction |
| --- | ---: | ---: |
| Present target first / in top three | 17/17 for both | 9/17 for both |
| Empty list with present target | 0/17 | 8/17 |
| Correct empty list with absent target | 3/17 | 17/17 |
| Wrong suggestion with absent target | 14/17 | 0/17 |

All 14 prior absence errors changed to empty lists, all three original correct abstentions remained, and eight previously correct present first choices changed to empty lists. Neither condition had format or execution errors. Grading SHA-256 is `3fd0761a72d4794d73a5ddd52e1fb9537a2939b4c4f5b1e4812297481d4eaba9`. This was a prompt iteration on exposed development cases. Keep both baselines and inspect the eight new present abstentions against the nine retained hits before another prompt change. Production traffic mix and the relative costs of misses and wrong suggestions remain unknown. O05 remains open.

## F3 present abstention analysis (revision 52)

Checked all 17 present responses against the sealed revision 51 grades and inspected the exact projected fields for each query and its keyed reference. Using the reviewed model or part identifier as a diagnostic lookup, searched titles case-insensitively with alphanumeric boundaries, preserving punctuation and suffixes. Every query title contained its complete identifier. In every 15-entry catalog only the target title contained it, and none of the 14 retained titles contained it after removal. This lookup uses the key; it does not measure a system's ability to extract the correct identifier from an unseen offer.

| Visible evidence | Empty despite present target (8) | Correct first choice (9) |
| --- | ---: | ---: |
| Identical case-sensitive identifier occurrence in both titles | 7 | 9 |
| Only case differs | 1 | 0 |
| Structured model or part number populated on either side | 1 | 4 |
| Both sides lack structured model and part number | 7 | 5 |

Three offers for one identity had the same target title and full code. Two yielded hits and one an empty list. All three differed from the reference in nominal/viewable size wording. Only the two hits had a structured manufacturer on the query side. These observational differences do not isolate the cause of the responses. No new generation or F1-S data access occurred. Private per-case evidence SHA-256 is `1bf156e823328aba744dbdaf4617d45f1d6471380be743faba8a6de309e14dd5`.

Next test a deterministic title-identifier baseline using only inference-visible fields. Freeze extraction and conflict rules before scoring both development conditions. Use the private key only for grading, preserve suffixes and report ambiguous extraction and abstentions. Compare against both frozen prompts before considering another model run. O05 remains open.

## Deterministic title identifier baseline (revision 53)

The [inference function](../../title_identifier_baseline.py) case-folds titles and extracts intact tokens with at least two digits and an ASCII letter preceding a digit. It retains internal dots, slashes, hyphens and underscores, and filters resolution tokens and transport addresses. A suggestion requires identical nonempty extracted sets and one surviving reference. Conflicting unambiguous structured identifiers veto a candidate. Missing or ambiguous structured fields do not establish a conflict. The function consumes only the projected offer and catalog. It has no model dictionary or answer-key input.

Froze code hashes and protocol before prediction, verified all 34 original body hashes and sealed predictions before grading. Private freeze SHA-256: `71bb9080c805bbfc21fba0e983c646fb776b3fa5432a25ab8a11cf653c6a9a95`. Prediction SHA-256: `c672076b54f97a5dbd5626830a4097ca651b0744ba19a193c814c0515ce5b0df`.

| Development outcome | Original prompt | Strict prompt | Deterministic rule |
| --- | ---: | ---: | ---: |
| Present target first | 17/17 | 9/17 | 15/17 |
| Empty with present target | 0/17 | 8/17 | 2/17 |
| Correct empty with absent target | 3/17 | 17/17 | 17/17 |

All 15 suggestions were correct. All 17 absent queries had zero shared extracted tokens with the reduced catalog. Every query yielded at least one token. Two distinct queries yielded multiple tokens: one genuine model and part number pair matched on both sides; the other included a luminance measurement. Both present misses were abstentions due to a measurement token on one side only (once on the offer and once on the reference). No competing reference labels remained in any case. Compared with the strict prompt the rule recovered seven of eight omissions and lost one prior hit. The extractor was designed after inspection of these same cases. No post-score changes, new inference or F1-S access occurred.

Six synthetic checks covered extraction, case, suffix differences, duplicate candidates, conflicting code sets and conflicting structured models. All 38 existing offline tests passed. Next evaluate the frozen rule on fresh independently labeled development offers, including measurement tokens, conflicting qualifiers and duplicate references, before changing extraction or considering automatic decisions.

## Fresh development challenge freeze (revision 54)

Used the pinned revision 27 partition inventory to restrict title screening to the 40 development blocks (360 records). No reserved test offer was opened. Selected four blocks purposively for measurement expressions, close model suffixes, and explicit condition, stand or quantity wording. Selected one query and two cross-host reference offers per block. All four queries use the same eight original references. The 12 distinct payloads and locators are new to the revision 53 diagnostic. These development titles have now been inspected. This is a bounded challenge, with neither random sampling nor verified product identities at intake.

Verified the original archive, allocation and unchanged revision 53 source hashes. Froze the mapping, evaluation protocol, 32 shuffled review pairs and four full-catalog predictions privately. Manifest SHA-256 is `4681b7eb3d6574248339aa3a8e99dab90759c49cf7ffb4b8c1b55ae7fd195d24`. The offline HTML contains original fields and an empty worksheet; the organizer retains the crosswalk and predictions. Browser checks exercised editing, reload, draft round trip and synthetic sealed export. Source blocks and similar titles supply no ground truth.

Await the independent human export. Verify all 32 judgments before scoring. Report multiple equivalents, conflicts, unresolved cases and attrition. For paired absence remove every verified equivalent and require separation from every retained reference. No new quality metric is available yet. O05 remains open.

## Fresh challenge review reconciliation (revision 55)

Verified the independent human review declaration, packet and judgment digests, all 32 pair mappings, field citations, rationales, dates and policy. The reviewer reported eight same and 24 different. Preserved the original export. Reconciliation accepted three same and 24 different, holding five positive judgments under D17 v1.1. Four rationales establish a common model without resolving lot quantity, an explicit stand/open-box configuration or one-sided used condition. The fifth leaves a 1920 versus 1980 horizontal resolution discrepancy unexplained. No replacement or unilateral relabeling was performed.

Of four full-catalog queries, two have confirmed presence. Both frozen predictions were empty (0/2 hits). One had two confirmed equivalents and the rule abstained on multiple references. The other had one confirmed equivalent and one disputed pair; the rule abstained on conflicting extracted sets. For the other two queries, one empty response and one suggestion remain ungraded. Only one query qualified for paired absence: removing both equivalents left six confirmed different references and the unchanged rule returned an empty list (1/1). Three reduced cases remain unavailable. These partial denominators do not support generalization.

Private reconciliation manifest SHA-256: `a04b62bed02780198c884df0365069634916298d6e1475384918afb161d87445`. A separate five-pair offline packet contains original fields, policy and blank judgments. Next obtain independent blinded adjudication before updating these dispositions. O05 remains open.

## Fresh challenge adjudication intake (revision 56)

Verified the revision 54 and 55 freezes, returned judgment checksum, five pair mappings, field citations, dates, policy and role. The reviewer attested to independent personal blind assessment and labeled all five pairs same. The AI-assisted reconciliation preserved these judgments alongside the initial assessments. Three rationales identify the monitor model without reconciling lot size or the offered package. One explicitly recognizes used versus unknown condition without resolving it. One cites many matching attributes without addressing the conflicting horizontal resolution. Under D17 v1.1 all five remain unresolved.

Effective inventory remains three accepted same, 24 different and five unresolved pairs. The frozen results remain 0/2 present hits (two of four queries ungraded) and 1/1 correct paired absence abstentions (three of four unavailable). No predictions were rerun. Private intake manifest SHA-256 is `72a237deb93b1b5a47751bfaa7053697ddc1562ffb98ed451e47a6d2461ce98a`. Retain the partial result unless new offer-specific evidence reconciles the material qualifiers or resolution. O05 remains open.

## Manual title shortlist comparison (revision 57)

The [manual shortlist](../../title_review_shortlist.py) reuses the frozen extraction and field-conflict checks. It returns all one to three surviving labels in original catalog order, with no ranking; zero or more than three produces an empty list. The private code and protocol freeze SHA-256 before evaluation was `93f52b0837a479df58255c76d405b744fabed672227e29855ada4e047dad6929`. Replayed the unique rule against all saved comparator outputs. Scored a hit for any confirmed equivalent and independently checked each list for any confirmed different variant.

| Condition | Unique rule | Shortlist |
| --- | ---: | ---: |
| Original present, hits | 15/17 | 15/17 |
| Original verified absence, correct empty | 17/17 | 17/17 |
| Fresh confirmed present, hits | 0/2 | 1/2 |
| Fresh verified paired absence, correct empty | 1/1 | 1/1 |

Only one of 39 paired outputs changed: a prior abstention became two confirmed equivalents. Neither method returned a confirmed different reference in any of the 37 gradable conditions. The two unresolved full catalogs retained one empty list and one suggestion of unresolved identity. Three fresh reduced catalogs remain unavailable; the five held pairs retain their dispositions. No model calls, test-set access or automatic acceptance decisions. Checked zero through four matching references, suffix and structured conflicts, and missing codes on synthetic inputs. All 38 existing offline tests passed. Private comparison SHA-256: `9c5aa60debe730cd02a000a5e0ec8a9e1e3ef125e3591c327b65efd2a8cdf558`.

The recovered case motivated the change. To estimate its value beyond that case, keep both rules frozen and collect independent development judgments on other catalogs with competing codes, including lists mixing genuine equivalents and conflicting variants.

## Competing-reference development freeze (revision 58)

Restricted archive member reads to the pinned revision 27 development allocation. Revision 54 had already screened titles across all 40 blocks (360 records). The selected offers, blocks and pair judgments are new to the R53/R54 matching experiments. Prior title exposure prevents a claim of unseen development inputs. Allocation already excluded earlier exposed blocks and known aliases. Unknown aliases remain possible.

Before screening, recorded a private protocol limiting independent review to eight queries and 32 pairs. Removed four R54 blocks (43 records), seven further blocks (63 records) conservatively overlapping historical title identifiers, and four duplicate payloads. Screened each of the remaining 250 queries against every remaining other-host reference. The unique rule found 38 unique agreements, 31 conflicts, 29 queries without a code, 12 without overlap and 140 multiple-reference abstentions. Of those 140, 58 yielded two or three survivors across 17 distinct code sets; 82 exceeded the cap. Twelve of the 58 had differing title qualifier markers. Neither code agreement nor source grouping establishes identity.

Prioritized differing condition, quantity or package wording, then locator hash. Inspection of the provisional selection showed that punctuation and additional part identifiers could repeat a model family across queries. Before review, preserved that selection privately, broadened the historical overlap guard to identifier bases, prohibited repeated identifier families among queries and prohibited block reuse across selected catalogs. This correction left screening counts unchanged. Each final catalog retains every surviving reference and one different-code distractor in hash order. Eight queries yield four two-item and four three-item predictions, eight unique-rule abstentions and 28 review pairs. These are frozen outputs, with no identity labels yet.

For each method, use all eight queries as the denominator. Count lists containing any confirmed same variant and lists containing any confirmed different variant independently, including mixed lists in both. Report empty lists, lists containing insufficient evidence, the number of such suggestions, and any missing or disputed judgments separately. An empty list alone cannot establish absence. This purposive development exercise measures behavior on the selected catalogs only.

Verified both frozen rule files and their shared dependency against revision 57, replayed both outputs for every ordered catalog, and verified the complete pair set and embedded packet seal. In offline Chrome, exercised editing, reload, draft download/import, invalid import, mandatory evidence and declaration checks, and a synthetic 28-pair JSON export with verified checksum. Raw inputs, crosswalk, predictions and reviewer HTML remain private. Manifest SHA-256 is `15e9e5cfbc40289e131e8ffdac3f391cb9b144f163c50d6458af1bad169cdf0c`. Next obtain the independent blinded export, verify its completeness and reconcile field evidence under D17 v1.1 before scoring. O05 remains open.

## Competing-reference development results (revision 59)

Verified the R58 freeze, replay of both methods, returned packet and judgment digests, all 28 ordered pairs, cited field names, rationale, date, policy and role. The reviewer declared independent blind assessment without reported assistance. Preserved all 18 same and ten different judgments. AI-assisted evidence reconciliation accepted three same and ten different and held 15 positive judgments. Six lack support for a trailing identifier qualifier, four leave one-sided new condition unresolved, one leaves conflicting UPCs, and three leave condition, suffix or response-time discrepancies. One further positive explicitly pairs brand new with scratch-and-dent refurbishment. Retained it as disputed without replacing the human verdict.

| Frozen list outcome across all eight queries | Unique | Shortlist |
| --- | ---: | ---: |
| Any confirmed equivalent | 0 | 2 |
| Any confirmed different variant | 0 | 1 |
| Both confirmed outcomes on one list | 0 | 0 |
| Empty | 8 | 0 |
| Any disputed suggestion | 0 | 6 |
| Disputed suggestions | 0 | 15 |
| Reviewer-labeled insufficient suggestions / lists | 0 / 0 | 0 / 0 |

All 20 shortlist suggestions are accounted for: three confirmed equivalents, two confirmed regional mismatches on one list and 15 disputed suggestions. One list contains both a confirmed equivalent and a disputed suggestion. All eight distractors were confirmed different. Without reconciliation, reviewer labels alone would imply seven hit lists and one list containing a different variant. The verified partial result supports surfacing candidates for manual inspection only. No absence, production accuracy or handling-time estimate follows from this challenge. Close this round with the disputes visible. No further labeling batch is planned. Next product decision is whether to use the shortlist in the operator workflow. Private comparison SHA-256 is `7af3ee8b90a4c39c7c885df3e973946a56ec11132925c6aa7e287cf247435c56`.

## Local operator workflow (revision 60)

Built a [standalone operator interface template](../../operator-review.template.html) and populated a private offline copy with two R59 cases: one with confirmed equivalents and one with conflicting regional identifiers. Each exposes both suggestions and its remaining catalog reference. The operator can inspect original fields, cite evidence from both sides and record either a reference or an unresolved disposition with a rationale. The browser stores one explicit decision per query and packet version. The next explicit save replaces that decision.

Validated both paths in offline Chrome with disposable decisions. After a reload, both queries restored their own inspected reference, disposition, evidence fields and rationale. This verifies the workflow only. Next try the interface in an operator walkthrough before deciding whether it warrants changes.

## Multiple operator selections (revision 61)

The operator walkthrough identified a need to record several matching references. The prototype now retains the evidence fields per inspected pair and saves all selected letters together with one decision rationale. Selecting unresolved clears match selections. Previous single-reference decisions load under the same packet key. Offline Chrome checks exercised a legacy match, a second match, missing evidence validation, saving both selections, reload and conversion to unresolved.

## Project-data decision export (revision 62)

Loaded one additional original development offer and its three ordered references from the R58 packet. Recomputed the two suggestions with the frozen shortlist and checked them against the saved prediction. The private offline form exports the saved operator decision, rationale, evidence fields, packet identifier and catalog letter-to-record mapping. Offline Chrome exercised selecting multiple references, reload and downloading a synthetic unresolved decision as parseable JSON. The example uses research data already present in the project. Supplier feed integration remains untested.

## Operator attribute comparison (revision 63)

The local operator form compares response time and condition with source field names. A single millisecond expression in the title supplies response time when the structured value is absent. Missing condition remains unknown. Decisions and JSON exports include the compared values for selected and currently inspected references alongside the operator rationale. The packet and browser storage key remain compatible with prior decisions. Offline Chrome verified the R007 comparison, legacy reload, multiple selections, unresolved save and downloaded JSON values, source and rationale. These fields are descriptive and impose no matching veto.

## Local operator decision import (revision 64)

Run the [importer](../../operator_decision_import.py) with Python 3.12 and three positional paths: decision JSON, matching offline HTML form and local SQLite database. It validates packet membership, catalog mapping, action, field evidence and optional comparison snapshots. The register stores operator decisions separately from reference judgments. A packet/query primary key makes identical retries idempotent and rejects a conflicting replacement.

Imported the returned development decision for two references. A second CLI import reported an existing decision; a database read found one row equal to the original JSON. Temporary-database checks rejected a changed rationale, wrong packet, unknown evidence field and invalid comparison snapshot while retaining the original decision. This closes the local development workflow through durable intake.

## Supplier pilot intake (revision 65)

Workspace inventory on 2026-12-04 found no identifiable operational supplier batch paired with its full catalog and permission for local pilot use. Existing benchmark samples, ALASKA development records and derived operator packets have research provenance. The R62 builder uses one R58 development offer and three references. F1-S contents remained sealed. No model or external service ran.

Replayed the R62 offline Chrome check for field comparisons, multiple selections, evidence validation, reload, unresolved disposition and JSON download. Replayed one stored development decision against its form in a temporary SQLite register. An identical retry kept one row, and a conflicting retry was rejected with the original payload intact. These checks cover development data only.

Pilot intake is blocked. Zero eligible batches, selected offers, frozen suggestions and operator decisions. Obtain the operational offers and corresponding full catalog with original fields and IDs, plus confirmation of permitted local processing and operator review. Before inspecting predictions, freeze selection, operator workload limit and accounting for every selected offer. No pilot quality or timing result is available.

## Supplier pilot file search (revision 66)

The owner confirmed that the intended supplier batch and catalog may be processed locally and shown to the pilot operator. A filename search outside the repository covered local download, document, desktop, OneDrive, project, source and backup folders. Recognizable CatalogMatch downloads were prior review or decision exports. Generic workbook names did not establish supplier provenance or identify a corresponding full catalog. No eligible pair was identified. F1-S contents remained sealed. The next input is a locator such as a supplier name, filename fragment or containing folder. The revision 65 pilot counts remain unchanged.

## WDC television benchmark intake (revision 67)

Obtained the TV catalog, archived offer pages and TV correspondences from the [WDC product matching gold standard](https://webdatacommons.org/productcorpus/). This is a separate research benchmark from the earlier WDC Products example. The actual TV files contain 60 distinct references and a complete 500-by-60 matrix (214 positive and 29,786 negative pairs). These counts differ from the publisher overview. WDC describes negatives generated through closure and a catalog focused on product features rather than seller bundles. Pair labels do not independently establish exact sellable variant identity.

Selected 12 node IDs by a fixed salted hash independent of label values and title content. Extracted all 12 archived HTML titles without executing the pages. Kept all 60 catalog records, 720 source judgments in a separate grading file and exact SHA-256 digests privately. All catalog MPN fields are populated and ten contain a slash. Product name and normalized names are reserved for linkage under publisher instructions. The matching input omits the catalog name key. The public download page gives no verified redistribution grant for merchant content. The separate optional feature-extraction file returned HTTP 429; the matching sample uses the archived offer pages. Next specify a leakage-free mapping from original catalog attributes to matcher inputs before freezing predictions. No inference or performance measurement occurred.

## WDC television rule comparison (revision 68)

Compared offer title ↔ catalog MPN on all 12 revision 67 offers in the original 60-reference catalog order. The protocol was saved before prediction. Each rule received the archived page title (whitespace collapsed at intake) and the complete original catalog MPN as its reference title, preserving suffixes, hyphens and slashes. The structured manufacturer, model and part number lists were empty on both sides. Only the frozen extractor processed the text. Positional handles preserved catalog order for grading. Record IDs, paths, catalog names, normalized names and labels were excluded from matching.

Verified the intake file hashes and the revision 57 freeze for both rules and their shared dependency. Two offline Python 3.12.4 runs produced byte-identical predictions (SHA-256 `1ef22a22ded134c8d99e7d565dfd5cf274321f7de4e6ed63b2879be7ac1da304`). Verified the grading digest and opened the labels after sealing predictions. Checked the exact 12-by-60 key matrix, rejecting duplicate keys and requiring binary labels. Five queries had a WDC-positive reference. All seven remaining queries stayed in the denominator. A mixed list would count in both query-level suggestion columns.

| Rule | Empty lists | Any WDC-positive | Any WDC-negative | Positive suggestions | Negative suggestions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Single suggestion | 12/12 | 0/12 | 0/12 | 0 | 0 |
| Up to three | 12/12 | 0/12 | 0/12 | 0 | 0 |

All 12 paired outputs agreed. On 11 offers the extractor found a query code but no shared code. On one there was overlap without an equal code set. Neither rule reached a choice among competing references. An empty list does not establish catalog absence. This small historical sample measures agreement with WDC labels, including closure-derived negatives, and cannot establish exact sellable identity or supplier performance. Raw inputs, mappings and detailed predictions remain private. Next inspect code extraction on the five WDC-positive queries to explain the missed counterparts while preserving this baseline.

## WDC television missed counterparts (revision 69)

The five WDC-positive queries each had one positive reference. Rechecked the frozen code, mapping, predictions and grading matrix, then compared the extracted code sets for each positive pair. Both rules require equal sets. Four pairs shared no complete extracted token and one shared the full catalog MPN. No positive pair had a structured identifier conflict.

| Observed difference | Positive pairs | Why the suggestion was lost |
| --- | ---: | --- |
| Internal hyphen absent from the title code | 1 | Each side yielded one token. The tokens differed only by the hyphen. |
| Catalog suffix absent from the title | 2 | Each title supplied a strict prefix of the MPN. One missing suffix was attached directly and one began with a slash. |
| Full MPN plus a shorter form in the title | 1 | The full MPN matched. The additional prefix made the title code set larger. |
| Space in the title where the MPN has a hyphen | 1 | The extractor split the title code and discarded its second fragment, which contained only one digit. The catalog yielded one intact token. |

These observations explain the frozen outputs on this sample. WDC labels alone cannot establish that an omitted suffix is immaterial to the sellable variant. The private pair trace retains the source text and code sets. The revision 68 baseline stands. A next experiment could test the narrow full-MPN-plus-prefix case on separate labeled data and count newly introduced wrong suggestions as well as recovered positives.

## WDC full MPN plus prefix experiment (revision 70)

Used all 488 remaining TV offer IDs, excluding the 12 discovery offers, with the same ordered 60-reference catalog and title-to-MPN mapping. The offline experimental comparator admitted one additional pattern: the catalog MPN must yield exactly its complete case-folded value as a single code, and the offer code set must contain that full value plus exactly one strict prefix of it. Kept the structured conflict veto and applied both original output caps. No suffix was removed from any catalog identifier.

Checked intake and rule digests. Predictions used only node membership from the correspondence file. Two independent executions agreed byte for byte (prediction SHA-256 `ac8c3947849ea51c0f05bd782d816ba326ce8791e9bafd577f81d2c4af823b5a`). After prediction, verified 29,280 distinct binary pair judgments covering the complete matrix. WDC supplied at least one positive for 209 queries.

All four configurations produced identical ordered outputs: 450/488 empty lists, 38/488 lists containing a WDC-positive suggestion, and 0/488 containing a WDC-negative suggestion. There were 38 positive suggestions and zero negative suggestions per configuration. The extension recovered zero additional positives and introduced zero wrong suggestions. The queries are distinct by source ID and share the discovery catalog. This measures historical WDC agreement and does not establish performance on independent products or operational traffic. Retain the frozen rules.

## WDC title evidence in missed positive queries (revision 71)

Checked the intake digests, frozen revision 70 predictions and complete grading matrix. Each of the 171 abstaining WDC-positive offers had one positive reference. Reconstructed the intake page titles offline. Classified the strongest textual evidence for that reference's MPN, in the order below. Searches ignored case and required boundaries outside word characters at both ends.

| First applicable observation | Queries |
| --- | ---: |
| Full MPN present verbatim apart from case | 3 |
| Full alphanumeric sequence present after allowing spaces, dots, slashes or hyphens between characters | 56 |
| Only a strict leading substring found under the same separator rule | 86 |
| None of those patterns found | 26 |
| Total | 171 |

For a partial code we required at least four alphanumeric characters including a letter and two digits. A prefix can be a family code or coincidental overlap. The full-code counts describe text spans, which can occur inside longer punctuated identifiers or compatibility descriptions. This label-guided diagnostic measures evidence availability among missed positives only. It does not estimate retrieval gains or the risk of confusing variants. The frozen matcher was unchanged. Next evaluate separator-tolerant full-code retrieval against negative as well as positive pairs, preserving suffix characters and measuring ambiguous candidates.

## WDC full MPN retrieval with separator tolerance (revision 72)

Scanned every archived title for each of the 60 complete MPNs on the same 488 development offers as revision 70. Reused revision 71 case folding, word-character boundaries and optional whitespace, dots, slashes or hyphens between successive characters. All letters and digits, including suffixes, were required in order. Other punctuation had to match literally. Before grading, the initial catalog validation stopped on one MPN containing a backslash. Preserved that character literally and repeated the full run. Catalog order was preserved. The experiment searched for a span within the title without requiring equality of extracted code sets.

Verified input and baseline hashes and obtained identical prediction files from two runs (SHA-256 `de42520f132518ae3b5febc90a16e0ce643b01a2d6b174f476da1a3d5569dbcf`). Graded all 29,280 distinct WDC judgments, including all 279 queries without a labeled counterpart. Both output caps produced the same results.

| Retrieval method | Empty lists | Any WDC-positive | Any WDC-negative | Positive / negative suggestions |
| --- | ---: | ---: | ---: | ---: |
| Revision 70 frozen baseline | 450/488 | 38/488 | 0/488 | 38 / 0 |
| Full MPN span with separator tolerance | 312/488 | 97/488 | 79/488 | 97 / 79 |

The experiment retained all 38 baseline suggestions and added 59 positive and 79 negative suggestions. Exactly 176 queries returned one candidate and zero queries returned multiple candidates. Coverage of the 209 WDC-positive queries rose from 38 to 97. The change combines separator tolerance with allowing other title codes, so the aggregate difference cannot isolate the effect of punctuation. This is a label-informed development comparison on the same catalog. Keep the frozen rule and investigate why the 79 WDC-negative titles mention a catalog MPN before considering this for operator suggestions.

## Sold items in WDC-negative MPN suggestions (revision 73)

Rechecked the intake hashes, frozen revision 72 predictions and grading matrix. Inspected the archived title and suggested MPN for each of the 79 WDC-negative suggestions. In this AI-assisted title review all 79 titles identified a part or accessory associated with the TV model. Zero described a complete television as the item offered and zero were indeterminate from the title. This describes the listing wording only. Physical compatibility was not verified and WDC labels were preserved.

| Item offered in the title | Offers |
| --- | ---: |
| Circuit board or power supply | 36 |
| Stand, base or stand legs | 19 |
| Cable or power cord | 8 |
| Remote control | 8 |
| Other component or accessory (speakers, buttons, backlight strips, Wi-Fi module or camera) | 8 |

Counted each offer once according to the item offered, including cables connecting two boards in the cable group. The 79 records contained 54 distinct title strings and 53 suggestions pointed to the same catalog MPN. This concentrated negative-only slice explains the observed errors but cannot estimate the effect of suppressing accessory mentions on genuine TV offers. Private case assignments retain the original titles. Next examine the 97 WDC-positive suggestions for the same part language in context, including accessories supplied with a television, before proposing any exclusion.

## Sold items in WDC-positive MPN suggestions (revision 74)

Rechecked intake hashes and the revision 72 prediction digest, replayed grading and inspected all 97 positive title/MPN pairs (61 distinct title strings). In this AI-assisted title-only review, 94 titles described a television and three described a standalone accessory: one remote and two stands or sets of stand legs. All three pointed to the same TV MPN. No title explicitly offered a TV bundled with a separate remote or stand. Among the 94 TV titles, 16 described a TV/DVD combination, four named USB connectivity, four named Wi-Fi and one described a screen defect. These contexts differ from selling a replacement component.

| Subject identified in title | WDC-positive suggestions | WDC-negative suggestions (revision 73) |
| --- | ---: | ---: |
| Television | 94 | 0 |
| Part or accessory | 3 | 79 |

Suppressing exactly the cases assessed as standalone parts or accessories would remove 79 WDC-negative and three WDC-positive suggestions among the 176 retrieved. This retrospective tally uses the inspected title assignments; it does not measure an executable filter. The original benchmark labels and matcher remain unchanged. The discrepancy concerns what the title offers versus the product linked by WDC. Full-page or independent human adjudication was outside this review. Next freeze a title-context filter and test it on separate offers including TVs explicitly bundled with accessories.

## Frozen TV title context filter (revision 75)

Froze the [experimental filter](../../tv_title_context_filter.py) before selecting titles (file SHA-256 `2b13c0cc7064d1500397163a6890a793a78ab7a461d77eac19415d429f5f4ec2`). It suppresses a title containing a listed accessory phrase unless a TV term and then an inclusion marker precede the first such phrase. Keeping a title leaves it eligible for review.

Used revision 72 empty outputs, excluding revision 71 cases, discovery titles, the positive and negative title reviews and case-insensitive duplicate titles. Inspected all 163 remaining distinct titles from the same historical archive. This tests the filter in isolation on separate titles. These offers produced no candidates in revision 72, so applying a post-retrieval filter to them cannot measure matching improvement. AI title assessments were made before scoring and are not independent gold labels.

| Assessed title subject | Kept | Suppressed |
| --- | ---: | ---: |
| TV | 53 | 0 |
| Other item | 23 | 84 |
| Unclear or family page | 3 | 0 |

No title in this pool explicitly offered a TV with a separate remote or stand. On six separately constructed English fixtures, both standalone accessories were suppressed and three of four TV bundles were kept. The phrase “TV and remote included” was incorrectly suppressed. Kept the failed case and the original freeze. Real bundle retention remains unverified. Next obtain distinct real TV bundle listings with independently assessed sold-item labels.

## Independent TV bundle review intake (revision 76)

Verified the archive and revision 75 filter digest. Screened archived page text for inclusion wording near remote or stand mentions, deduplicated titles, and retained 23 TV-related pages after excluding seven phone pages. The private reviewer packet contains archived titles, contextual evidence and blank judgments. Negations and uncertain evidence remain eligible for review. Predictions use only the titles and were saved separately before review (prediction file SHA-256 `4c3280664efbf104dc1bc18deeffe10d8d644a6d6a956e212999fb6bc632c69d`). Checked all 23 case IDs, distinct titles and blank response fields.

This is a new evidence packet from the previously used archive. It cannot establish performance on independent unseen offers or titles explicitly naming bundled accessories. Independent human judgments are pending. Once returned, verify case IDs, source text, evidence and reviewer independence, then score TV offers with confirmed included remotes or stands separately from standalone accessories and unclear cases. No retention result is available yet.

## Returned TV bundle review (revision 77)

Verified the returned packet fingerprint, all 23 unique case IDs, exact source titles and excerpts, and the sealed prediction digest. The export contains the reviewer's affirmative independence declaration. The original answers were preserved privately. The reviewer marked all 23 items as TVs and recorded 17 with both accessories, three with a remote, one with a stand, one explicitly without either, and one unclear.

An AI evidence check applied the original packet instructions. Of the 17 “both” judgments, nine cited stand dimensions alongside explicit remote inclusion, and one cited a remote model alongside explicit stand inclusion. These ten excerpts supported at least one included item but did not explicitly establish both. Across 22 cases, the quote or its ellipsis-separated fragments occurred in the source. The remaining entry supplied a comment rather than a quote and concerned a family specification page with unclear contents.

| Inclusion supported by excerpt | Cases | Kept by frozen title filter |
| --- | ---: | ---: |
| Remote and stand | 7 | 7 |
| Remote confirmed, stand unconfirmed | 12 | 12 |
| Stand confirmed, remote unconfirmed | 2 | 2 |
| Both explicitly absent | 1 | 1 |
| Unclear (family page) | 1 | 1 |

The filter retained all 21 cases with evidence of a supplied accessory and all 23 packet titles overall. No standalone accessory offers were identified, so suppression on such offers is unmeasured here. Selection used page-body evidence from a previously used archive; the filter saw only titles. Next evaluate real titles that themselves explicitly offer a TV with a remote or stand alongside standalone accessories.

## Archived listing titles explicitly naming accessories (revision 78)

Scanned 1,521 files in the digest-verified local page archive for headings, title metadata and linked listing titles mentioning televisions and accessories. The 393 distinct screened strings included repeated offers and truncated link text. Selected a small title-context challenge before running the frozen revision 75 filter: two unambiguous TV-plus-remote listing titles and eight standalone accessory titles (four remotes and four stands). Each of the ten source links pointed to a distinct marketplace listing ID. These were archived listing links embedded on other pages. Destination pages and package contents were not independently verified.

| AI assessment from the listing title | Kept | Suppressed |
| --- | ---: | ---: |
| TV explicitly offered with remote | 2 | 0 |
| Standalone remote | 0 | 4 |
| Standalone stand | 0 | 4 |

Both positive titles placed the accessory after the TV with an explicit inclusion marker (a plus sign or the word “with”). The predicted decisions agree with the title readings on these ten selected examples. This is a purposive wording check without independent human labels or WDC pair grades. No TV-plus-stand title or accessory-before-inclusion wording was tested here. The revision 75 synthetic failure on a trailing inclusion marker remains open. Next seek real offers with that word order before considering a rule change. The source titles, provenance, decisions and reproducible checks remain private.

## Trailing accessory inclusion wording (revision 79)

Scanned 1,521 files in the digest-verified local archive. Examined page titles, H1 headings, social title metadata and archived listing links without requiring a TV keyword. Selected strings of 6–499 characters with a remote, stand, pedestal, base, feet or legs term followed within 80 characters by inclusion wording, including negations. Inspected all 11 distinct case-folded strings. Nine described stands with mounting hardware included or excluded; two described remotes with batteries excluded. The frozen revision 75 filter suppressed all 11 strings. Distinct strings may represent the same listing.

No screened title offered a television with a remote or stand using the target trailing construction. Bundle retention for this construction is undefined. These controls show that the trailing inclusion marker can refer to a third item. The known synthetic bundle failure remains unresolved. Further testing needs real titles from another source with the accessory explicitly included in the TV sale.

## External listing titles with trailing inclusion (revision 80)

On 2026-12-05 selected four distinct public listing pages from OfferUp (three) and Gumtree (one) by searching for TV titles with “remote included” or “stand included”. Checked each displayed listing heading and seller description for a TV sold with the named accessory. Three headings relied solely on trailing inclusion wording; one also had an earlier abbreviated inclusion marker. The digest-verified revision 75 title filter suppressed all three trailing-only cases and kept the mixed-wording case. One of four real TV offers survived. This purposive development check confirms the known word-order failure but cannot estimate its prevalence. Assessments reflect seller wording; independent labels and redistribution rights were not established. The minimal source records and replay remain private. Next compare a narrowly scoped trailing-inclusion rule against the revision 79 accessory controls.

## Trailing inclusion filter comparison (revision 81)

The [experimental extension](../../tv_trailing_inclusion.py) preserves existing keep decisions. For a suppressed title, it requires a TV term before the first accessory phrase and checks that this phrase names a remote or stand (optionally both) directly followed by “included”. It guards against immediate “no” or “without” qualifiers. Verified the original filter digest before replay.

| Development cases | Frozen filter | Extension |
| --- | ---: | ---: |
| Revision 80 TV bundles kept | 1/4 | 4/4 |
| Revision 79 accessory title strings suppressed | 11/11 | 11/11 |

All three changed decisions recovered bundles. All six synthetic checks passed, including the original trailing-word-order failure, negative wording and screws included with a stand. The four bundle titles informed the change; the controls can include multiple titles for the same listing. This is a targeted regression check. Next freeze this variant and assess independent listings, including standalone accessories described alongside an included remote or stand, before adopting it.

## Fresh trailing-inclusion listing comparison (revision 82)

On 2026-12-06, before searching, recorded the sampling and scoring protocol and SHA-256 of both working-tree files. The [frozen filter](../../tv_title_context_filter.py) had digest `2b13c0cc7064d1500397163a6890a793a78ab7a461d77eac19415d429f5f4ec2` and the [extension](../../tv_trailing_inclusion.py) had digest `63a8420115c5c7961f6c4b9118294dff848a68237ca9687b00c37c4b16148f97`.

Sought up to four fresh English listings per group. For TVs, required a title naming the supplied remote or stand before the inclusion wording. For other items, sought titles naming a compatible TV and the item's own remote, prioritizing the same word order and allowing mixed or equivalent wording. Screened for repeated offers, prior examples and paraphrases. Used indexed listing headings and descriptions to judge the sold item and the referent of inclusion. The TV examples came from classified ads and the controls from retail listings. Assessments are AI readings of seller evidence without independent human review. Unclear cases had a separate category. Sealed eight distinct URLs, original titles, access dates and rationales before prediction (case file SHA-256 `9f198eadba9776b83e9f79e3f63cc9126ab05f38ccd2e1354d1de1689a40db47`). Verified all three digests and passed only the original titles to both functions under Python 3.12.4.

| Assessed group | Cases | Frozen keeps | Extension keeps | Suppress to keep |
| --- | ---: | ---: | ---: | ---: |
| TV with included equipment | 4 | 0/4 | 3/4 | 3 |
| Other item with its own remote | 4 | 2/4 | 3/4 | 1 |
| Unclear | 0 | Undefined | Undefined | 0 |

The three recovered TVs named a remote, a stand, or both. Both filters suppressed the remaining TV because a cable appeared before the included accessories. The fourth changed decision was a new false keep on a soundbar. The TV term identified a compatible display, while the included remote operated the soundbar. Two disc-player offers already passed the frozen filter through an earlier inclusion marker. Both filters suppressed the remaining lighting accessory. There were no keep-to-suppress changes. A keep admits an offer for further assessment.

This purposive sample demonstrates a compatibility error and a bundle recovery on fresh offers. Its size, targeted wording and different sources across groups preclude estimating error prevalence or the net benefit on supplier traffic. Source records and per-listing predictions remain private. The extension remains experimental. Any tuning requires a separate development step and fresh evaluation.

## Synthetic operator demo and public results (revision 83)

The [walkthrough](../../README.md#try-the-offline-demo) uses three fictional monitor offers and two catalog references. It runs the existing manual shortlist, renders the operator form and uses the existing SQLite importer. The README reports the paired development results separately from the demo. No new quality evaluation or supplier pilot was run.

Verified all three decisions in headless Chromium from the generated local HTML file, including save, reload and JSON download. All three browser exports passed SQLite import. Reimport of the first returned `Already imported` and the register contained exactly three decisions. A temporary copy containing only tracked and proposed project files generated the same HTML, refused to overwrite it, and passed all 39 offline tests.

Publication check: the two TV filter files matched the raw-byte digests in revision 82. Git checkout line endings may vary. SHA-256 after replacing CRLF with LF is `2197b326bef51f379eccd51c59f8800e0382d5ef2b13c647e74d00ce04bb28d7` for the frozen filter and `60c0294644081a7dab8972dd680002bf37e7442d6b82f4c4e1f2ad194e69cedf` for the extension.

Next proposed milestone: freeze the monitor shortlist and comparison protocol, obtain independent judgments on fresh offers, then report retrieval when the target is present, erroneous suggestions under verified absence, and unresolved cases with their denominators. A later supplier pilot requires an identifiable batch paired with its catalog.
