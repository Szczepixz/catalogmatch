# Stage 000: data and baseline feasibility

- Revision: 132
- Status: done (bounded feasibility decision, incomplete quality validation)
- Created: 2026-10-27
- Updated: 2026-12-19
- Outcome: [Acer audit and F4 decision](#acer-part-audit-and-f4-decision-revision-132). Continue with monitor review and offline evaluation under [Stage 001](001-monitor-workflow.md).
- The original scope, environment and experiment handoffs below are historical. The final decision supersedes their proposed follow-ups.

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
| F1 | superseded | Development inputs prepared. Final annotation and split validation remain open in Stage 001. | D16/D17 |
| F2-P | done | Bounded development experiment design in revision 22; planning only | Completed bounded F1-I iteration and fresh input validation |
| F2-D1 | done | [Bounded development ranking diagnostic](#f2-d1-development-ranking-results-revision-23-2026-11-18) implemented, tested and run twice | Revision 22 scope accepted and inputs revalidated |
| F2 | superseded | Development rule and ranking results available. Full evaluation remains open. | F1 |
| F3 | superseded | Local LLM development comparisons available. Full evaluation remains open. | F2 |
| F4 | done | Continue with a review workflow and comparative evaluation under D19. | Incomplete-stage limitation documented in revision 132 |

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

Built a [standalone operator interface template](../../catalogmatch/templates/operator-review.template.html) and populated a private offline copy with two R59 cases: one with confirmed equivalents and one with conflicting regional identifiers. Each exposes both suggestions and its remaining catalog reference. The operator can inspect original fields, cite evidence from both sides and record either a reference or an unresolved disposition with a rationale. The browser stores one explicit decision per query and packet version. The next explicit save replaces that decision.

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

## TV compatibility phrase experiment (revision 84)

Hypothesis recorded before implementation: discounting only TV mentions within “for TV” or “for Smart TV” when applying revision 81's trailing inclusion rule will suppress the known soundbar and preserve the recovered TV bundles. An independent TV mention before the first accessory can still qualify. Original keeps remain unconditional. Proceed to fresh listings only if the soundbar keep becomes suppress and every other exact revision 79, 80 and 82 decision is unchanged, including all 11 suppressed accessory controls and all seven recovered or retained bundles.

Known-case gate passed. Across the 11 revision 79 controls, four revision 80 TVs and eight revision 82 offers, the sole change was the soundbar. Two synthetic checks also retained an independent TV term before or after a compatibility phrase preceding the accessory.

Fresh protocol frozen before search: [guarded variant](../../tv_compatibility_guard.py) SHA-256 `31598621d40ff3006c8cef0272b9471149bb6fb420bb68a72d1549b5cce3dfdc`. Seek up to four distinct English public offers per group: TVs whose title places inclusion after the supplied remote or stand, and other devices with their own remote and literal “for TV” or “for Smart TV” compatibility wording. Prefer trailing wording that can distinguish the variants and include a qualifying TV with both roles if found. Exclude prior examples, duplicates and paraphrased listings. Use the actual heading and seller description (including indexed evidence); retain unclear sold-item, inclusion or compatibility evidence separately. Privately record URL, date, exact title, AI assessment and rationale, seal the list by raw-byte SHA-256, then pass only the identical titles to both frozen functions. Report both keep counts and paired transitions per assessed group, including empty groups. No changes after scoring.

| Sample and assessment | Cases | Rev. 81 keeps | Rev. 84 keeps | Keep to suppress | Suppress to keep |
| --- | ---: | ---: | ---: | ---: | ---: |
| Known, rev. 79 accessory strings | 11 | 0 | 0 | 0 | 0 |
| Known, rev. 80 TVs | 4 | 4 | 4 | 0 | 0 |
| Known, rev. 82 TVs | 4 | 3 | 3 | 0 | 0 |
| Known, rev. 82 other devices | 4 | 3 | 2 | 1 | 0 |
| Known, unclear | 0 | 0 | 0 | 0 | 0 |
| Fresh, TVs | 4 | 4 | 4 | 0 | 0 |
| Fresh, other devices | 3 | 3 | 2 | 1 | 0 |
| Fresh, unclear | 0 | 0 | 0 | 0 | 0 |

The known cable-first TV remained suppressed and both previously admitted DVD players still passed. On 2026-12-08 the fresh list was sealed before scoring (SHA-256 `4ddd380e3e28b3188e4dd808d3c4653e59f917da33c213a4d886038a7d8428ac`). Python 3.12.4 replayed the original titles in order. One additional non-TV offer was suppressed and all four TVs passed. The two remaining false keeps already passed the original filter through earlier inclusion wording. A keep only admits the offer for further assessment.

The fresh listings comprised four classified ads and three retail or marketplace offers. One offer was documented through its indexed marketplace product page and linked offer ID. Judgments reflect AI interpretation of listing evidence without independent review. No fresh TV title combined a sold-TV mention with the specified compatibility phrase. That behavior was exercised only synthetically. This small, purposive sample cannot estimate traffic prevalence, general retention or net benefit. End of experiment; adoption remains undecided.

## Dual-role TV listing search (revision 85)

Protocol recorded before search on 2026-12-08. Screen indexed results from twelve English queries spanning general search, classifieds and retail marketplaces. Seek fresh, distinct offers whose original heading identifies a television for sale, uses “for TV” or “for Smart TV” separately to express compatibility, and places “included” after the supplied remote or stand (including coordinated accessories). Allow either ordering of the TV mentions. Verify the sold item and bundle from the listing description. Exclude prior offers, duplicates and paraphrases. Retain genuinely ambiguous eligible-looking headings separately. Seal private records and AI assessments before comparing revisions 81 and 84 on identical titles. Report both keep counts, both transitions and losses among baseline keeps. An empty sample leaves retention undefined.

The twelve queries returned 70 indexed page results across 65 distinct URLs, including category pages and manuals. These counts describe search coverage, not distinct offers. Screening found TV bundles with inclusion wording only in the description, and other devices whose headings used TV for compatibility. No observed listing heading met all three conditions or warranted an ambiguous assessment. The empty case list was sealed (SHA-256 `37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570`). Confirmed cases 0, ambiguous cases 0, keeps 0 for each variant, transitions 0 in either direction. No prediction calls were needed. Loss among revision 81 keeps is undefined (zero baseline keeps). Indexed search has incomplete coverage. Real-offer retention in this slice remains unmeasured.

## Fresh monitor shortlist protocol (revision 86)

Freeze date 2026-12-08, before fresh data intake. This development experiment evaluates candidate retrieval for manual review under the [evaluation contract](../EVALUATION.md). Use Python 3.12.4 and commit `92f96871732c165696116d42a3b45ca28e4aaba7`. Verify SHA-256 after replacing CRLF with LF.

| Source | Frozen SHA-256 |
| --- | --- |
| [Projection and normalization](../../deterministic_baseline.py) | `4a7506eccbcf58e26713eb2d2e13f4b05eb5d5e33c85ca1c73d2ee8b6ba79c2f` |
| [Title codes and conflict check](../../title_identifier_baseline.py) | `7700264af4b3c2745d6809728869140be659679219d660d5b08a86a0ed866409` |
| [Manual shortlist](../../title_review_shortlist.py) | `fddde53d6f560c12e35f2c3b627f970b3e3b83a08e6813f7f86e405c74bb2691` |

**Inference.** Apply `project` to each original query and reference. Feed `suggest_for_review` the projected query and the entire ordered mapping of opaque labels to projected references. A candidate needs the same nonempty title-code set and no conflict between comparable manufacturer, model or part-number fields. Return all one to three survivors in catalog order. Zero or four or more yield an empty list. No fallback search contributes to the retrieval score.

**Intake and catalog.** For the first batch, record source, use permissions, query window or batch boundary, reference inventory boundary and source-field mapping before inspecting titles. Use a bounded catalog snapshot from a permitted source independent of the query listings. Retain the full eligible reference inventory within that boundary, including close variants and distinct equivalent listings. Preserve source order (sort by stable source locator if unordered). Take all distinct eligible queries within the declared batch. Deduplicate repeated listings by locator and identical payload, log exclusions, and keep uncertain eligibility visible. Screen for prior development examples and known variant overlap before inference. Record total, excluded, eligible and unresolved eligibility counts. Keep raw records, provenance, ordered projections and crosswalk private. Seal the ordered input manifest with SHA-256. Catalog construction and query selection must be independent of shortlist outputs.

**Reference judgments.** An independent reviewer examines every eligible query against every reference using original source evidence and D17 v1.1. Hide shortlist outputs, source cluster labels and prior judgments. Record same variant, different variant or insufficient evidence, supporting fields, rationale, reviewer origin and date. Preserve original judgments and flag missing or disputed evidence. Seal the reconciled key before scoring. A full catalog is present if any confirmed equivalent exists, verified absent if every reference is confirmed different, and otherwise unresolved. For a secondary controlled-absence check, remove every equivalent from a present catalog only when all remaining references are confirmed different. Preserve their order and report empty reduced catalogs separately. Keep natural and constructed absence denominators separate.

**Scoring.** Run the frozen method once per sealed query/catalog condition. Save predictions before joining the key. For full present catalogs report lists containing any confirmed equivalent divided by all present queries. Also count lists containing a confirmed different suggestion, including mixed lists. For verified absence report nonempty lists divided by all verified-absent queries. For unresolved catalogs report their count over all eligible queries, plus empty and nonempty lists. Across all groups report ambiguous or disputed suggestions, list sizes, failures and denominators. A failed run counts as a missed retrieval on a present query and is reported separately from an empty response elsewhere. A zero denominator is undefined. These measures concern candidate visibility, without automatic acceptance or a production quality threshold.

**Validation and handoff.** All three normalized working files matched the pinned Git blobs. Offline synthetic checks through the projection and shortlist verified catalog order for one to three survivors, empty output for zero or four, and exclusion of a distinct suffix. No fresh offers, independent key or measured retrieval results exist for this protocol yet. Next obtain a permitted bounded query batch and catalog snapshot and record their intake boundaries before opening the records.

## Public monitor offer source (revision 87)

Selected the historical [BestBuyAPIs open dataset](https://github.com/BestBuyAPIs/open-data-set/tree/007fab14a0d429fb9d550085888015343c61da3d) as the query source for a public-data development evaluation. The publisher distributes the static repository under CC0-1.0, permitting local processing and sharing of its released data with the reviewer. Preserve attribution and provenance and use the text fields only. The repository has a separate distribution path from the live API. The May 2016 snapshot contains retailer product listings from one seller.

Downloaded the pinned products.json privately and verified its SHA-256 as `fdc21e728a625cc00e8604ac1b8d2ac5bd522a68d8a2fea521533bdcdc8f1a2e`. Screened category metadata and aggregate field presence without displaying listing titles or predicting matches. Of 51,646 rows, 283 carry the Monitors category (abcat0509000). Requiring that category plus at least one of All Monitors, LED, LCD, 4K, Curved or IPS Monitors (pcmcat143700050048, pcmcat200900050014, pcmcat200900050015, pcmcat374100050017, pcmcat374100050018, pcmcat331600050016) yields 280 distinct SKUs in 280 rows. All have populated name, manufacturer, model, description, UPC, price and URL fields. Category membership and field presence are intake evidence only. Preserve SKU as a private locator and UPC as reviewer evidence outside the frozen inference projection.

Select an independently sourced catalog with coverage of the historical period before freezing a bounded batch under revision 86. Neither exact variant overlap nor the validity of individual titles and identifiers was tested. The research produced no pair judgments or quality metrics. The operational supplier pilot still awaits a supplier.

## Historical display reference catalog (revision 88)

Selected the EPA's [archived ENERGY STAR Displays V6 workbook](https://www.energystar.gov/sites/default/files/asset/document/Displays_V6_Archived.xlsx), the last V6 list before July 1, 2016, as the independent reference source. EPA publishes certification records through a separate process from Best Buy's retail inventory. The [archive index](https://www.energystar.gov/products/monitors/partners) identifies the edition. For local assessment use the factual model and date fields, retain EPA attribution and the source locator, and keep the original workbook private. The [EPA standard data policy](https://edg.epa.gov/EPA_Data_License.html) covers EPA-produced data subject to exceptions.

Intake boundaries fixed before comparing identities. Queries comprise all revision 87 category-selected rows in the pinned Best Buy snapshot, in file order. References comprise all nonblank data rows of the sole worksheet in workbook SHA-256 `c56b563f5e910a23ced2a8f60444a2c3c0d0086daa45cb6adcdd388a8d00fb19` with both market availability and qualification dates on or before May 9, 2016 (inclusive). Preserve worksheet order. Use the original retail name, manufacturer and model on the query side. Use Model Name verbatim as the reference title and Model Number as the structured model. Leave reference manufacturer and part number missing. Keep worksheet row and ENERGY STAR Model Identifier as provenance only. Preserve distinct certification rows for later eligibility, duplicate and family-level review under revision 86. This is a retrospective, date-bounded certification inventory; the exact file visible on May 9 is unknown.

Validation counted 2,121 nonblank source records, each with all five named fields populated. The date boundary retained 2,111 and excluded ten. Verified both source hashes and 280 distinct query SKUs. The private ordered source-locator inventory has SHA-256 `a41d58c567a076e1660336f8ad30b911da676ee51cf4959316cc3df9e3189738`. This is the intake inventory before eligibility and overlap checks. Certification can cover families or displays outside the monitor scope. With no structured brand, UPC, size, bundle or condition fields in this edition, individual exact-variant judgments can remain unresolved. No pair comparisons were made. Next design a manageable first blinded review batch within these source boundaries before inspecting individual offers. Exhaustive review of the entire intake would require 591,080 pair judgments before exclusions.

## Single-offer blinded feasibility packet (revision 89)

Selection rule fixed before inspecting the selected title. From the 280 distinct revision 88 SKUs, choose the minimum SHA-256 digest of UTF-8 `catalogmatch-r89|<SKU>` using the decimal SKU without padding, breaking a tie by numeric SKU. Keep the first draw even if difficult or ineligible. Include every one of the 2,111 reference rows in inventory order under neutral labels. No matching method, title screen or quality-based replacement enters selection. This single case tests review feasibility. Record reviewed and outstanding pairs, evidence, independent reviewer origin, date, active minutes and interruptions. Preserve incomplete returns. A confirmed equivalent establishes presence; absence requires all rows to be independently resolved as different. Hold unclear eligibility and disputed evidence for reconciliation before any quality scoring.

The private offline reviewer file contains the selected original offer fields, the full ordered catalog, search, three pair judgments with field evidence, eligibility, timing and partial JSON export/import. Reviewer file SHA-256 `6b4a160f9b7aba481211782a9b5e65c6008baa4e852db6364ff98e0711a3c3f9`. The separate organizer mapping binds the source inventory, SKU and worksheet rows. Checked both source files and the ordered inventory against the recorded hashes, reproduced the date boundary, and checked row order and unique query count. In headless Edge a synthetic partial response exercised search, counts, export, reload, restore and outstanding filtering. The delivered form opens blank. Independent assessment, eligibility and prior-exposure checks before scoring remain pending. No shortlist predictions or quality results were generated.

## Time-limited reviewer search (revision 90)

The revised packet caps active work, including documentation, at 15 minutes. Search the model number and a distinctive fragment, inspect plausible results and record actual time, searches, evidence and stopping reason. Stop at the first confirmed exact variant, exhaustion of useful searches or the time limit. Unchecked rows remain blank. An unsuccessful partial search stays unresolved. This measures bounded lookup feasibility only. A complete key for quality scoring is still pending. The revision 89 packet is preserved. Verified that the revised file retains the original embedded data and scripts byte for byte. Reviewer file SHA-256 `0f8e22a53c0b533f29f4d31904af38bbe5712742e7a2d4b4bcb993b3ca8a2eb2`.

## Returned monitor review (revision 91)

On 2026-12-09 the reviewer marked the offer eligible, declared independent assessment, and reported five active minutes with no interruptions. The original export was preserved privately (SHA-256 `707b28f9a7fd1b635cd2ac006b663bb6efaf32553522254ab8cc8db6096dcf4d`). Verified the revision 90 HTML digest, the embedded payload digest against the export and all six answered labels against the 2,111 distinct reference labels. Revisions 89 and 90 share the same data key, so the export alone cannot distinguish their instructions. Search strings and an explicit stopping reason were not recorded.

Six documented pairs comprise one reviewer-labeled same variant and five different variants. The remaining 2,105 have no judgment. AI reconciliation of the displayed fields found an exact agreement between the retail structured model and both model fields of the proposed equivalent. The five other references carry distinct model numbers. The retail evidence supports eligibility. The reference has no manufacturer field and its model name repeats the code. Hold the positive pair pending manufacturer corroboration under D17 v1.1. Preserve the reviewer's original judgment. The reviewer located an exact model-code candidate within the stated time cap on this one offer. Catalog presence remains unresolved for grading. No shortlist predictions, accuracy estimate or general review-time estimate were produced.

## Monitor evidence reconciliation (revision 92)

The certified model number maps to a Philips display in the manufacturer's manual. A second retailer lists the same unsuffixed model and the same UPC as the query, corroborating the brand. Its description specifies a VA panel. The original Best Buy title and description specify IPS. Philips also specifies VA for a suffixed regional version. The EPA row has neither a region suffix nor a panel field. Under D17 v1.1 the panel conflict leaves the proposed exact variant unresolved. Preserve the reviewer's same-variant judgment and the five different-model judgments. The bounded search remains complete as a feasibility observation. Prioritize a dated US manufacturer sheet or packaging evidence linking UPC, region and panel before treating the disputed pair as a confirmed target. No predictions or quality score were produced. See the [Philips manual](https://www.documents.philips.com/assets/20230529/468cd675f9204d8b8bfdb01100f3c6ce.pdf), [Philips regional specifications](https://www.documents.philips.com/assets/20230529/82a806db62204892adc0b01100567466.pdf) and [US retailer specifications](https://www.officedepot.com/a/products/966479/Philips-Brilliance-BDM4065UC-40-LED-LCD/).

## Frozen shortlist replay (revision 93)

Ran the unmodified revision 86 method under Python 3.12.4 on the revision 90 packet, using the revision 88 field mapping and all 2,111 reference labels in order. Verified the three normalized code digests, the packet digest and the projected retail manufacturer and model. The title extractor returned zero codes, triggering the empty-list branch even though the structured model was populated. Saved the private prediction (SHA-256 `fd8f0dad9e83274590faa3d40b623b782bcd0208a82301540eea655f4470b3d2`) before comparing it with the digest-verified reviewer export. Suggestions: zero for one query. Reviewer-nominated disputed reference surfaced: zero of one. This is a retrospective visibility check on a known case. The exact-variant judgment and catalog presence remain unresolved due to the panel conflict and incomplete review. No confirmed-target recall or absence grade is available.

## Title-code and structured-model diagnostic (revision 94)

**Protocol recorded before calculation.** Across the ordered revision 88 intake, how often does the frozen extractor find no retail title code, and how often does the separate retail model identify exactly one EPA row in that group? Replay revision 86 with revision 93 field mapping and reference order. Tabulate returned lengths 0 through 3. Partition empty lists by the first applicable cause: no extracted title code, zero survivors under the frozen conditions, or more than three survivors. Only for the first group, compare the two projected structured model fields with the frozen identifier normalization and exact equality of available complete values. Preserve punctuation and suffixes. Use no fragments, approximate matching or added manufacturer. Count an unusable offer value separately, then bin usable offers by 0, 1, 2–3 or more than 3 equal certification rows, without deduplication. Reconcile all partitions for the 280 offers and again after excluding the revision 93 offer. Check the known offer against the reviewer nomination without changing its disputed judgment.

| Offer counts | Full intake | Excluding revision 93 |
| --- | ---: | ---: |
| Offers | 280 | 279 |
| Shortlist lengths 0 / 1 / 2 / 3 | 280 / 0 / 0 / 0 | 279 / 0 / 0 / 0 |
| Empty because no title code / zero survivors with a code / over cap | 256 / 24 / 0 | 255 / 24 / 0 |
| No title code, retail model unusable | 0 | 0 |
| No title code, equal EPA rows 0 / 1 / 2–3 / over 3 | 244 / 10 / 2 / 0 | 244 / 9 / 2 / 0 |

**Observed checks.** Under Python 3.12.4, verified the three LF-normalized code hashes, both raw source hashes and the ordered inventory hash. Selected retail records reproduced all 280 distinct SKUs in inventory order. Used the digest-verified revision 90 packet for EPA Model Name and Model Number, checked all 2,111 sequential labels and compared the organizer's row order with the inventory. Passed original retail name, manufacturer and model through the frozen projection. For every offer the returned labels agreed with a separate count and ordered enumeration of survivors using the frozen predicates and cap. The three partitions summed to 280, 280 and 256 respectively, and to 279, 279 and 255 after exclusion. Saved offer-level lists, empty-list reasons and structured-field hits privately.

The revision 89 draw reproduced the known offer. Its replay agreed with the digest-verified revision 93 prediction. The sole equal EPA row was the row nominated in the digest-verified reviewer export. The IPS/VA conflict still warrants insufficient evidence. Across this historical intake, 10 of 256 offers without an extracted code yielded a single certification row (3.9%). The nine other single-row cases justify a separate, bounded experiment with independent variant review. Multiple rows can represent one family or variant. Eligibility and identity have yet to be assessed across the inventory. These counts measure candidate availability only and support no estimate of recall, accuracy or catalog absence.

## Single-row candidate review protocol (revision 95)

**Question and cohort.** How many of the nine remaining single-row candidates can an independent reviewer substantiate as the exact sellable monitor variant? Take every revision 94 offer with no extracted title code and exactly one equal structured-model row, in intake order, excluding the revision 93 offer before review. No replacements. Checked the private result order against the inventory and verified nine distinct offer locators. The ordered pair manifest digest is `b00eec50fdcebc0b9d39930b1157c3eb0249a458702b0a49871254193c16eb5c` (SHA-256 of UTF-8 compact JSON arrays of numeric SKU and worksheet row, with no trailing newline).

**Reviewer task.** Prepare one private packet with neutral pair labels, original retail and EPA fields, provenance and blank responses. Keep retrieval rationale, prior judgments and aggregate results out of the packet. Presenting selected pairs reveals the pairing. This tests pair identity only. Record reviewer origin, date, prior exposure and active time. First assess offer eligibility under D15. Then apply the [monitor identity policy](../EVALUATION.md#monitor-identity-policy-v1) to the sold configuration. For each judgment record supporting fields, unresolved qualifiers or conflicts, and any corroborating source with locator and applicable model or region. In particular, corroborate the missing EPA manufacturer using variant-specific evidence such as a manufacturer specification or manual. Repetition of the same code in EPA fields supplies no independent corroboration. Leave submitted judgments intact during reconciliation.

**Reporting.** Account for all nine as confirmed same, confirmed different, insufficient evidence, excluded with reason or outstanding. Report unresolved eligibility separately and retain it in the eligible denominator under the evaluation contract. Distinguish an unanswered pair from a reviewed pair with insufficient evidence. Report counts over all nine and identify how many decisions have independent supporting evidence. Record any disputes, preserving both original and reconciled decisions. The selection conditions exclude ambiguous and zero-row lookups, so this experiment cannot estimate intake-wide accuracy, recall or catalog absence. The known IPS/VA case remains outside the cohort. Next prepare and check the private packet against the frozen manifest before independent review.

## Private pair review packet (revision 96)

Prepared an editable offline Markdown packet with nine neutral pair labels, original retail fields, EPA model and date fields, source locators, eligibility and identity guidance, and blank responses. Verified both source hashes, the ordered inventory hash, the revision 90 EPA packet digest, the ordered nine-pair digest from revision 95 and the count of blank response blocks. Private packet SHA-256: `3c72b124517328753cd2727f8ea3cdc3d58ba66c43d6d69bfaffc3c4506a73d2`. All nine judgments remain outstanding. Preserve the blank original and the returned copy separately before reconciliation.

## Offline pair review form (revision 97)

Converted the digest-verified revision 96 packet to a private standalone HTML form with Polish controls. Preserved nine ordered pairs, all 13 source fields per pair including multiline descriptions, and the evaluation guidance. The form shows one pair at a time, saves drafts in browser storage when available and exports partial or complete responses as JSON. Verified blank initial selection, navigation, draft recovery after reload, excluded-offer handling and JSON download with synthetic input in headless Edge. Form SHA-256: `078405dbcf0f39c1f59cc60a2603aa026d80dfe7db51843463285c5ab48c63de`. Independent judgments remain outstanding.

## Returned single-row pair review (revision 98)

Preserved the returned JSON byte for byte (SHA-256 `9ca9e97abaeefdf50620687f4e91823f3a7762d79d1d00c70a01a5e605665066`). Checked the revision 97 HTML digest, the export packet key against the revision 96 content and form, the ordered SKU and worksheet row digest against revision 95, and all nine response labels in order. The reviewer reported no prior exposure and eight active minutes on 2026-12-09. All nine offers were marked eligible with title evidence, including two explicitly describing multiple monitors. Zero were excluded or of unresolved eligibility.

| Pair outcome | Submitted | After evidence review |
| --- | ---: | ---: |
| Same variant | 9 | 0 |
| Different variant | 0 | 0 |
| Insufficient evidence | 0 | 9 |
| Outstanding | 0 | 0 |

All nine rationales cited agreement of the model number or name. The submitted material documents independent corroboration for 0/9. Under the revision 95 protocol, agreement was the selection criterion and EPA manufacturer identity remains uncorroborated. The two multi-monitor offers also require evidence linking the EPA model to the sold configuration and quantity. AI reconciliation retained all submitted judgments in the original and classified all nine as insufficient evidence on the supplied record. No external evidence search was performed. The eight minutes describe this review session only. These selected candidates support no intake-wide accuracy or recall estimate. The previously disputed IPS/VA case was outside this cohort.

## Dual-monitor evidence reconciliation (revision 99)

Rechecked the revision 96 packet digest and inspected the two pairs with explicit multi-monitor wording. Both retail and EPA model fields carry the complete unsuffixed identifier in each pair. The manufacturer documents below link those identifiers to DoubleSight and establish the configuration sold under each code.

| Pair | Frozen evidence and manufacturer corroboration | Reconciled judgment |
| --- | --- | --- |
| 04 | The retail offer describes two 21.5-inch screens. The EPA model name is generic. The sheet for DS-2200WA identifies a single package containing two 21.5-inch displays and their common stand. The model-specific sheet agrees with the retail resolution, brightness and contrast. | same_variant |
| 07 | The offer describes dual 19-inch displays and EPA also identifies a dual monitor. The DS-1900WA column specifies two 19-inch widescreen displays, 1440 by 900 resolution and an adjustable dual stand. The separate DS-1900SA column describes a different aspect ratio. | same_variant |

Sources: [DoubleSight DS-2200WA product sheet, mirrored by ManualsLib](https://www.manualslib.com/manual/229250/Doublesight-Ds-2200wa.html) and [DoubleSight product comparison, page 2, hosted by Newegg](https://images10.newegg.com/User-Manual/User_Manual_24-185-050.pdf#page=2). For pair 04 the comparison sheet gives a different contrast figure from the model-specific sheet. Both agree on the exact code, quantity, dimensions and resolution. For pair 07, the retail viewing-angle figure of 80 degrees is compatible with a one-sided reading of the manufacturer's 160-degree span, although the convention is unspecified. These differences supply no positive evidence of a separate sellable configuration.

AI evidence reconciliation under D17 v1.1 now supports 2 same variants, 0 different variants and 7 with insufficient evidence among the nine selected offers. The other seven were outside this follow-up. The original reviewer judgments remain 9 same variants. This targeted check supplies no intake-wide accuracy estimate. The separate IPS/VA case remains unresolved.

## Remaining single-row evidence review (revision 100)

Verified the revision 96 packet digest and examined the seven cases outside revision 99. Compared each complete retail and EPA model, both EPA name and number, and the retail configuration with external model-specific documentation under D17 v1.1. UPC corroboration is identified where available. The judgments below are AI evidence reconciliation of selected historical pairs.

| Pair | Finding | Judgment |
| --- | --- | --- |
| 01 | Samsung identifies S27D590C as its curved 27-inch Full HD monitor. Both records give that complete model and the retail form factor and resolution agree. [Samsung product announcement](https://news.samsung.com/global/samsung-27-inch-s27d590c-curved-monitor-redefines-the-viewing-experience) | same_variant |
| 02 | DoubleSight's DS-309W manual supports the 30-inch 2560 by 1600 model. The retail title and description specify LED, while another exact-model specification lists CCFL and 7 ms versus the retail 6 ms. EPA supplies no backlight or revision discriminator. [Manufacturer manual, mirrored](https://www.somanuals.com/html/25/DoubleSight-Displays-DoubleSight-Wide-Screen-LCD-DS-279W-User-Manual.html), [AscendTech specifications](https://www.ascendtech.com/products/doublesight-30-ds-309w-2560x1600-w-spk/m30doublesight3) | insufficient_evidence |
| 03 | The Samsung manual uses S29E790C itself and gives 2560 by 1080. The Samsung Electronics America catalog entry corroborates the 29-inch curved configuration. Both records use the same complete designation. [Samsung manual](https://files.bbystatic.com/cylqhXUQ0rLrx91g%2BeLb7g%3D%3D/8bf3bebb-a356-46bc-990e-f1179775f3b4#page=81), [US catalog entry](https://catalog.digitalresources.com/avcat/ctl2156/index.cfm?manufacturer=samsung-electronics-america&product=s29e790c) | same_variant |
| 05 | HP's 27sv sheet reproduces the retail UPC and specifies the 27-inch Full HD IPS display with LED backlighting. EPA names HP and the same model. [HP data sheet, page 2](https://files.bbystatic.com/IzhhWWcwgneq/Oo6zQxVOA%3D%3D/E78BDFFF-6FA2-4434-9F07-ADFC0B2558B5.pdf#page=2) | same_variant |
| 06 | The retail model and EPA number are 24MP58VQ. EPA's model name adds -P. LG uses the shorter designation in its monitor manual and the full 24MP58VQ-P designation on its US 23.8-inch display page. A separate specification associates the retail UPC with that exact suffixed model. This resolves the suffix for this offer only. [LG manual](https://gscs-b2c.lge.com/open/downloadFile?fileId=RqZEgWJbsYUeXa6rhDHs7g#page=1), [LG US product](https://www.lg.com/us/monitors/lg-24MP58VQ-P-led-monitor), [UPC cross-check](https://decideo.io/monitors/lg-24mp58vq-p) | same_variant |
| 08 | Samsung US explicitly lists S34E790C as its 34-inch curved 21:9 display with 3440 by 1440 resolution and glossy black/metallic finish, consistent with the offered model. [Samsung US specifications](https://www.samsung.com/us/business/support/owners/product/se790-series-s34e790c/) | same_variant |
| 09 | HP identifies the Spectre 32 Studio Display, gives the identical retail UPC and specifies a 32-inch 3840 by 2160 panel with the advertised brightness and response time. EPA names the same HP model. [HP data sheet, page 2](https://static.bhphoto.com/lit_files/122642.pdf#page=2) | same_variant |

Six of these seven pairs have supporting variant evidence. Together with revision 99 the nine-pair cohort has eight same variants, zero different variants and one with insufficient evidence. The reviewer's original nine same-variant labels remain preserved. Including the earlier IPS/VA case yields eight supported and two unresolved among the ten single-row candidates. These counts apply only to the selected candidates and do not estimate retrieval recall or intake-wide accuracy.

## DS-309W backlight evidence search (revision 101)

Rechecked the revision 96 packet digest and the pair 02 model, UPC and LED wording. Searched the exact UPC alone and with CCFL, and the complete model with brochure, UPC, packaging and revision terms. No dated manufacturer record or identifiable package label tying this UPC to a backlight was located. A manufacturer brochure surfaced because it lists DS-309W as a related monitor, but its barcode and specifications belong to DS-245V2. [DoubleSight brochure](https://images10.newegg.com/Manufacturer-Brochure/Manufacturer_Brochure_24-185-061.pdf#page=1)

There is independent historical support for a CCFL version. The publication that tested DS-309W in 2013 subsequently identified its backlight as CCFL and described the model as still available in 2016. This strengthens the evidence for the tested configuration. It supplies neither the retail UPC of the tested unit nor a hardware revision crosswalk. The frozen retail listing explicitly says LED and the EPA row cannot distinguish the two technologies. The search did not establish a second hardware revision or a retail listing error. [Contemporary comparison](https://www.tomshardware.com/reviews/nec-pa302w-30-inch-desktop-monitor%2C4602.html)

Retain insufficient_evidence for pair 02. Reopen if dated manufacturer or packaging evidence links the offer to a specific configuration and resolves the discrepancy. The nine-pair cohort remains eight supported and one unresolved. Including the separate IPS/VA case gives eight supported and two unresolved among ten single-row candidates.

## Two-row model lookups (revision 102)

Checked both source hashes, the ordered revision 88 inventory and the revision 90 packet. Recomputed exact structured-model hits for every offer without an extracted title code using the existing identifier functions and all 2,111 rows. The ordered hits reproduced revision 94. Two eligible-looking retail monitor offers had two hits each. None had three. Inspected all four original worksheet rows, including their distinct certification identifiers and dates. Saved the ordered crosswalk and judgments privately. The following is AI evidence reconciliation under D17 v1.1.

| Retail model | EPA Model Name in original order | Pair judgment | Evidence |
| --- | --- | --- | --- |
| 29UM58 | 29UM58 | same_variant | LG's US sheet names the unsuffixed 29-inch ultrawide IPS display and gives the retail UPC. [US sheet](https://www.lg.com/us/support/products/documents/29UM58-Spec-Sheet.pdf) |
| 29UM58 | 29UM58-P | same_variant | LG's March 2016 sheet assigns the same UPC to the 29-inch -P configuration. Both names support the offered variant despite distinct certification records. [LG Canada sheet](https://www.lg.com/content/dam/channel/wcms/ca_en/support/products/documents/lg-computer-products-UM58-P.pdf) |
| 27UD68 | 27UD68-B | different_variant | The offer UPC maps to the complete -W designation. The competing EPA name has a different complete suffix. No suffix was removed or inferred from the shared Model Number. [LG UPC mapping](https://www.lg.com/ca_en/monitors/ultrawide/27ud68-w/) |
| 27UD68 | 27UD68-W | insufficient_evidence | The UPC identifies -W, but the frozen retail description mentions DVI-D with DisplayPort. LG explicitly excludes DVI-D and its manual lists HDMI and DisplayPort. The retail brightness of 350 also differs from the Canadian sheet's 300, though another LG sheet with the same UPC gives 350. The port discrepancy remains unexplained. [LG Canada sheet](https://www.lg.com/content/dam/channel/wcms/ca_en/support/products/documents/lg-computer-products-UD68-W.pdf), [LG manual, p. 26](https://www.lg.com/us/support/products/documents/27ud68.pdf#page=26), [LG sheet with 350 brightness](https://images.webfronts.com/cache/rdaajncukkof.pdf) |

One of two lists contains a supported equivalent, and both rows of that list support the same retail variant. The other list contains one different and one unresolved candidate. Neither list mixes a supported equivalent with a different or unresolved row. Pair totals are two same, one different and one unresolved across four rows. The revision 86 title shortlist was empty for both offers. These lists came from the diagnostic structured-field lookup. Exact-variant judgments concern the four returned rows only. Full catalog presence remains ungraded for the second offer.

## Retrospective shortlist comparison (revision 103)

**Protocol recorded before replay.** For each of the 280 ordered revision 88 offers use all 2,111 ordered EPA rows. Baseline is the unchanged revision 86 projection and shortlist. The diagnostic method keeps its list whenever the extractor finds any title code, including an empty result. Only without a title code, use revision 94 exact equality of available complete structured model identifiers after frozen normalization. Preserve punctuation, suffixes and distinct certification rows. Return all one to three hits in catalog order, otherwise an empty list.

Count lists of lengths 0–3, nonempty offers and total presented rows for each method over all 280 offers and the 256 without a title code. Save lists before joining prior judgments by retail SKU and EPA worksheet row. Keep reviewer submissions separate from the latest documented reconciliation, flag missing links, and assign no new labels. Count each returned pair once and each nonempty offer once by its set of distinct outcomes. Count additional offers containing any supported equivalent relative to baseline and repeat excluding the revision 93 Philips offer. Empty lists leave presence ungraded.

| Cohort | Method | Lists of length 0 / 1 / 2 / 3 | Nonempty offers | Presented rows |
| --- | --- | ---: | ---: | ---: |
| All 280 | Title | 280 / 0 / 0 / 0 | 0 | 0 |
| All 280 | Title plus structured model | 268 / 10 / 2 / 0 | 12 | 14 |
| 256 without title code | Title | 256 / 0 / 0 / 0 | 0 | 0 |
| 256 without title code | Title plus structured model | 244 / 10 / 2 / 0 | 12 | 14 |

**Replay checks.** Python 3.12.4 verified both raw source hashes, the ordered inventory, the revision 90 packet and all three frozen code hashes. Offer order and all 2,111 distinct worksheet rows agreed with the inventory. All baseline lists agreed with independently enumerated frozen survivors. All ordered diagnostic hits agreed with revision 94. Its two offers in the 2–3 bin each had exactly two rows, consistent with revision 102. The other 24 offers had a title code and zero survivors. This accounts for the difference between 244 and 268 empty diagnostic lists. List counts sum to their cohort sizes and row totals equal the length-weighted counts.

**Judgment join.** Saved both predictions privately before joining. Verified the original single-offer export, the nine-pair packet, ordered pair manifest and returned export against their recorded hashes. Mapped the reviewer labels to the original SKU and worksheet row and checked revision 102 row labels against the same crosswalk. All 14 distinct predicted keys had one prior evidence judgment. The reviewer submitted same variant for all ten single-row pairs. The four two-row pairs have no original reviewer submission because revision 102 was AI evidence reconciliation only. The five other rows reviewed for Philips were outside both returned lists.

| Prior evidence reconciliation | Pairs (same / different / insufficient) | Nonempty lists (same only / insufficient only / different and insufficient) | Additional offers with a supported equivalent |
| --- | ---: | ---: | ---: |
| Title, either cohort | 0 / 0 / 0 | 0 / 0 / 0 | 0 |
| Diagnostic, all 280 | 10 / 1 / 3 | 9 / 2 / 1 | 9 |
| Diagnostic, excluding Philips (279) | 10 / 1 / 2 | 9 / 1 / 1 | 9 |

The nine revision 95 pairs contribute eight supported and one unresolved. Philips contributes one unresolved due to the IPS/VA conflict. Revision 102 contributes two supported rows for one offer and a different plus unresolved row for another. All other list combinations have count zero. Excluding Philips leaves 268 / 9 / 2 / 0 diagnostic lists by length, 11 nonempty offers and 13 rows. All 279 baseline lists remain empty.

**Decision.** Nine additional offers with documented equivalents justify a separate test. Freeze a fresh cohort independently of either method's output and obtain independent, blinded reference judgments before comparing predictions, including offers where both methods return nothing. These historical labels cover selected candidates only. An empty list leaves catalog presence unknown. Neither catalog-wide recall nor intake-wide accuracy can be estimated. No new identity assessments were made.

## Fresh offer source check (revision 104)

Checked whether the historical Best Buy repository provides a second dated product batch for the prospective development comparison. The default-branch file histories contain one commit each for [products.json](https://api.github.com/repos/BestBuyAPIs/open-data-set/commits?path=products.json) and [products.json.gz](https://api.github.com/repos/BestBuyAPIs/open-data-set/commits?path=products.json.gz). The compressed file was added earlier on the same day. Downloaded it at commit 3676bfec3ff2bd07708c8257eebf789841c66e9f and decompressed it locally. Its 51,646 records are byte-identical to the revision 87 input, SHA-256 `fdc21e728a625cc00e8604ac1b8d2ac5bd522a68d8a2fea521533bdcdc8f1a2e`. Under the same monitor intake boundary this yields zero additional offers. This check covers the two historical product files on that branch only.

Keep the revision 103 comparison frozen. Seek a different permitted offer source, recording the snapshot date, category boundary and mapping of original title and structured model before matching. Choose a contemporaneous independent catalog and check overlap with earlier development offers and variants. Preserve missing model fields and seal the cohort before blinded assessment, including offers where both methods return empty lists. No new cohort or reference judgments were obtained in this source check.

## Fresh monitor intake protocol (revision 105)

**Sources and period.** Dell Marketing LP offered priced configurations through Texas DIR contract BP2019-15, with orders accepted through December 31, 2019. Use the monitor tables on printed pages 10-11. The reference is EPA's last ENERGY STAR Displays V7 certification workbook before the January 28, 2020 change. EPA maintains this inventory separately from the contract. Vendors contribute certification information, so agreement across sources alone cannot establish identity. The archive can reconstruct a date-bounded subset, with no guarantee of complete December coverage. [DIR contract](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20DELL_rev.pdf) and [EPA archive index](https://www.energystar.gov/products/monitors/partners).

**Use and verification (2026-12-11).** Texas permits copying public agency information with accurate context and requests contact before posting copies of agency tables. Use factual fields locally, attribute DIR and Dell, give the reviewer source links and row locators, and publish aggregates only. No separate redistribution grant for the vendor attachments was established. EPA's default public-domain policy covers EPA-produced data in the US subject to exceptions. Retain attribution and use the certification fields locally. [Texas policy, page 5](https://dir.texas.gov/sites/default/files/2024-08/State%20Website%20Linking%20and%20Privacy%20Policy.2024.pdf#page=5) and [EPA data policy](https://edg.epa.gov/EPA_Data_License.html).

Retrieved both originals privately. SHA-256 of the DIR PDF is `3b574dfb8fdca7a42fcabb235b735af511ce5064ee693cc2f405b9b06d3ff67f`; the [EPA workbook](https://www.energystar.gov/sites/default/files/asset/document/Displays_V7_Archived.xlsx) is `3398b64721943d145528cb719fd8ca1d4780ba0e7700e05ba89c18f0a005b58f`. Checked the offer headings, price and quote fields, ordering deadline, workbook edition and seven column headers. Source discovery exposed offer examples. No cross-source pair assessment, selection by overlap with EPA, or method execution took place.

**Frozen intake for the development pilot.**

1. Take every standalone priced configuration in Touch Screen Monitors and Standard Monitors in printed order. Exclude add-ons, services and appendix repetitions. Key by contract and attached quote number. Collapse identical repeated quotes at first occurrence; log conflicting versions for resolution before sealing. Keep uncertain eligibility and missing fields. Use the Brief Description cell verbatim as the title proxy, Dell as manufacturer and the entire Model # cell as the structured model. Preserve punctuation, suffixes and descriptive words even where the field mixes name and code. Do not isolate a code or supplement the title from the model cell. Quote number is provenance only. Preserve warranty and configuration evidence for review. This single-supplier procurement table has no retail title column and limits transfer to retail listings.
2. Before consulting EPA identities, screen the offer inventory against prior development offers including Best Buy and ALASKA by source locator, full model, known aliases and sold configuration. Log confirmed repeated variants separately, quarantine uncertain overlaps and retain counts and reasons. Keep all remaining distinct offers without replacements, even with unusable identifiers. If none remain, report an empty fresh cohort.
3. Preserve every distinct V7 worksheet row listing the United States in Markets with both Date Available On Market and Date Qualified on or before December 31, 2019. Log missing or unparsable dates/markets separately. Preserve worksheet order, Model Name as title and Model Number verbatim as structured model. Keep the revision 88 reference projection (brand and part number missing at inference); retain Brand Name and certification identifier for blinded review and provenance.
4. Save ordered locators, projections, exclusions and SHA-256 privately before inference. Give an independent reviewer the full bounded catalog and neutral offer labels, with neither predictions nor earlier judgments. Record eligibility, evidence and unanswered rows separately. Seal the reference judgments before comparing the unchanged revision 86 and 103 methods on identical inputs. Include all retained offers even if both lists are empty. Apply revision 86 presence, verified absence and unresolved denominators. Report paired changes in supported offers and review workload, with separate pair and list totals. Partial review leaves absence unverified. This is a feasibility pilot outside F1-S.

The next step is inventory construction, overlap screening and a blinded review packet. Fresh cohort size and retrieval outcomes remain unmeasured.

## Blinded monitor review packet (revision 106)

Rechecked both revision 105 source digests and read the Dell monitor tables in printed order. Nine priced occurrences represent eight distinct quotes. The touch configuration repeats on the second page with the same quote and fields. One other quote identifies the same Dell model and standalone curved 34-inch configuration as a prior Best Buy offer. The ordinary exchange warranty supplies no evidence of a separate upgrade. Excluded that repeat, with zero unresolved overlaps flagged and seven retained offers. No replacements. Preserved whole structured cells, including descriptive words and the printed incomplete-looking designation.

Screened before constructing the reference inventory. Checked model designations and quote locators against the digest-verified 280-offer Best Buy inventory and 16,662 ALASKA Monitor source records, including punctuation-insensitive identifier checks. Checked the local WDC example material for the model strings. This screen can miss undocumented aliases or offers identified only by generic descriptions. The seven offers are fresh under the recorded checks.

The EPA V7 sheet contains 1,801 data rows. All had market and usable dates. Applying market first excluded 26 outside the US, then the two-date cutoff excluded 119 of the remaining rows. Retained all 1,656 qualifying rows in worksheet order. Private records retain worksheet and quote locators, the seven EPA fields, projections and exclusion reasons. SHA-256 seals for the ordered offer inventory, reference inventory and projections are respectively `cfcc566150c79a3bcdbf30cdb6133f0cecd0d3020c00e14790265d30fdc19bbb`, `9f2f33963e1c0c4b00b6b27c2f17a4fcd7506308125c50fae4d2149d197be5f3` and `81e3d3f678ac79d8f14c33d87376333c5cad016d36febcf393f82815278e174f`.

The private reviewer ZIP contains neutral offer and reference tables, original source links, eligibility and pair response tables, instructions and a session log. Verified ZIP integrity, exact file membership, agreement of exported offer and reference fields with the sealed inventories, and one blank judgment per ordered pair (7 x 1,656 = 11,592). Partial returns preserve outstanding rows. A private workbook text-decoding error on the first build yielded zero eligible rows and stopped packet creation. Corrected shared-string decoding and rebuilt from the pinned input. No predictions or judgments were generated. Next obtain independent review and seal the actual return; record incomplete coverage explicitly.

## Offline monitor review form (revision 107)

Packaged the digest-verified revision 106 offer and catalog inventories in a private standalone Polish HTML form. The reviewer can search all 1,656 ordered rows for each of the seven offers, record eligibility, evidence and session details, save progress locally and return a partial JSON export. Unanswered pairs remain ungraded. The response file identifies the packet and preserves offer/reference IDs. No candidate ordering or recommendations were added.

Form SHA-256: `c8a43f4f0270ad24283ffd06c5550bbb3a46025b8b46977d2ef18e0e7f8e21d8`. In a clean offline Edge context, checked blank initialization, inventory sizes, lookup of the last reference, a synthetic judgment and rationale, retention after reload, download, restore after clearing storage and isolation between offers. The first sandboxed Edge launch failed; the offline browser check passed outside the sandbox. The synthetic answers stayed in the disposable test context. Independent review is pending.

## Partial monitor review return (revision 108)

Preserved the original export byte for byte in private storage (SHA-256 `f143faac57f98c9760c5409199b890c21cdedf3dd770b317cb93805fff9a5ea0`). Verified the revision 107 form digest, its packet key against the export, and its embedded inventories against both revision 106 hashes. Checked for duplicate JSON keys, validated every answered pair against the offer and reference identifiers, and found a nonblank rationale for each eligibility and pair decision.

The reviewer reported 23 active minutes on December 11, 2026 and no prior exposure. All seven offers were marked eligible. Of 11,592 possible pairs, 17 have submitted judgments: nine same variant, eight different variant and zero insufficient evidence. The other 11,575 are unanswered. Six offers have at least one reviewer-nominated equivalent; three of those offers each have two nominated certification rows. The seventh has two submitted different judgments and 1,654 unanswered rows. Its catalog presence remains unresolved.

The original judgments are preserved separately from any future reconciliation. Across all nine positive nominations the EPA Model Number has a trailing character beyond the Model Name. In one offer the printed designation also lacks the initial letter present in both nominated EPA names. Check the original manufacturer quotes and model-specific evidence before treating these nominations as confirmed targets. No catalog absence, retrieval score or independent adjudication is established by this intake.

## Dell quote reconciliation (revision 109)

Verified the revision 108 return, both revision 106 inventory hashes and the pinned DIR PDF. Joined exactly nine submitted positive pairs to nine distinct worksheet rows, six offer locators and their six numbered Dell quotes. Checked the summary and itemized quote pages, monitor SKU, quantity one and included three-year exchange service. The itemizations show no separately ordered coverage extension. The private pair ledger records original and reconciled labels separately with worksheet row, certification ID, quote page, SKU, source and reason. This is AI-assisted evidence reconciliation under D17 v1.1.

| Offer | Dell marketing / regulatory designation | Quote detail (PDF page) | EPA rows | Reconciliation |
| --- | --- | ---: | ---: | --- |
| Q01 | P2418HT / P2418HTt | 172 | 1 | Same touch monitor. [Dell compliance sheet](https://i.dell.com/sites/doccontent/shared-content/solutions/en/Documents/disp_p2418htt.pdf) |
| Q02 | P2219HC / P2219HCb | 169 | 1 | Same 22-inch class USB-C model. [Dell USB-C guide](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-p2719hc-monitor_user%27s-guide_en-us.pdf) |
| Q03 | P2419HC / P2419HCb | 175 | 1 | Same 24-inch class USB-C model. [Dell USB-C guide](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-p2719hc-monitor_user%27s-guide_en-us.pdf) |
| Q04 | P2719HC / P2719HCt | 166 | 2 | Both certifications identify the quoted 27-inch USB-C model. [Dell USB-C guide](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-p2719hc-monitor_user%27s-guide_en-us.pdf) |
| Q05 | U3219Q / U3219Qb | 188 | 2 | Both regulatory identifiers agree. The DIR summary explicitly describes a curved monitor. The quote specifies a 32-inch 4K USB-C monitor but does not substantiate curvature, and the guide depicts a flat display. Retain insufficient evidence for the sold configuration pending a correction or clarification tied to this quote. [Dell U3219Q guide](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-u3219q-monitor_user%27s-guide_en-us.pdf) |
| Q07 | U4919DW / U4919DWb | 185 | 2 | DIR omits the initial U. The linked Dell quote explicitly supplies it and identifies the curved 49-inch monitor. Both EPA rows agree. [Dell regulatory record](https://www.dell.com/support/product-details/en-us/product/dell-u4919dw-monitor/resources/regulatory) |

The [contract and attached Dell quotes](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20DELL_rev.pdf) supply offer-side evidence. Each suffix mapping applies only to its documented model. Of nine reviewer positives, seven pairs across five offers have supported equivalent variants, two pairs for one offer remain unresolved and zero are established different. Q06 had no positive nomination. Its catalog presence remains unknown. The eight submitted negative judgments and 11,575 unanswered pairs were outside this check. No retrieval or intake-wide quality metric was computed.
## Paired Dell shortlist comparison (revision 110)

**Protocol recorded before computation.** Replay revisions 86 and 103 on the same seven ordered revision 106 offers against all 1,656 ordered EPA rows each. Verify the pinned sources, LF-normalized code, inventories and projections by SHA-256. Project Brief Description as title and the complete printed Model # as model. Keep quote details and regulatory identifiers exclusively on the judgment side. Project EPA Model Name and Model Number with manufacturer and part number missing.

Run the unchanged title shortlist. The diagnostic copies that list whenever the extractor finds any title code, even when the list is empty. Only without a code, compare available complete structured models by frozen normalized equality, preserving punctuation and suffixes. Return all one to three hits in EPA order, otherwise none. Preserve distinct certification rows. Seal both ordered lists privately before joining the revision 108 return and revision 109 evidence by contract/quote and worksheet row.

For each method, count lists of lengths 0/1/2/3 over all seven offers, nonempty lists and total presented rows. Partition returned pairs into documented same variant, reviewer-only different, unresolved after reconciliation, and unanswered. For the five offers with documented presence, count one hit if any of their seven supported pairs appears. Report diagnostic minus title differences in hit offers and all-cohort workload. Report both unresolved offers separately. Partial review cannot establish absence or inventory-wide recall.

| Method | Lists of length 0 / 1 / 2 / 3 | Nonempty / 7 | Rows presented | Returned pairs by category¹ | Offers hit / 5 documented present |
| --- | ---: | ---: | ---: | ---: | ---: |
| Title | 7 / 0 / 0 / 0 | 0 / 7 | 0 | 0 / 0 / 0 / 0 | 0 / 5 |
| Title plus structured model | 7 / 0 / 0 / 0 | 0 / 7 | 0 | 0 / 0 / 0 / 0 | 0 / 5 |

¹ Documented same / reviewer-only different / unresolved after reconciliation / unanswered, counting presented rows only.

**Replay checks.** Python 3.12.4 verified both original source digests, all three revision 86 code digests and all three revision 106 inventory/projection digests. Reconstructing the input fields from the two inventories reproduced every sealed projection in order. All seven contract/quote keys and 1,656 worksheet rows were distinct. The extractor found no code in any Brief Description. All seven whole Model # cells yielded available identifiers, each with zero exact normalized matches against EPA Model Number. The upper limit of three suppressed no rows. Both ordered prediction files had SHA-256 `989e5a2af201cb84eef22d18976ab8ed3ccfa29f23fba138f2143013abd40812` when saved and when read back before scoring. The pair totals equal the length-weighted list counts. No execution failures.

**Evidence and limits.** Verified the original return digest and mapped the 17 answered pairs to stable source keys. All nine positive nominations matched the reconciliation ledger by offer, quote, reference, worksheet row, certification ID and submitted label. Seven pairs support five offers. U3219Q accounts for both unresolved nominations because the summary specifies curvature and the quote and guide do not substantiate it. For U3419W the reviewer nominated no equivalent, marked two rows different and left 1,654 unanswered. Both offers have unresolved presence and empty lists under both methods. No offer has verified absence. Across the cohort, eight reviewer negatives have no revision 109 verification and 11,575 pairs have no reviewer answer.

Diagnostic minus title was zero offers hit and zero additional rows presented. The five documented-present offers measure visibility of known equivalents in this development pilot. Partial judgments leave inventory-wide recall unknown. No rule or identity judgment changed. This completes the paired replay. Further presence claims would require additional evidence for the unresolved offers.

## U3219Q quote clarification search (revision 111)

Searched public primary sources by the attached quote number and by contract, model and amendment terms. The [DIR summary](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20DELL_rev.pdf#page=12) describes a curved monitor. The [attached quote](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20DELL_rev.pdf#page=188) specifies the U3219Q but leaves curvature unspecified. The [Dell guide](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-u3219q-monitor_user%27s-guide_en-us.pdf#page=13) describes the model. The search found no correction tied to the quoted configuration. Public search coverage is incomplete. Both nominations retain insufficient evidence. Reopen this case if a quote-specific clarification becomes available.

## U3419W documented presence check (revision 112)

**Protocol recorded before lookup.** Identify the Q06 configuration from its numbered Dell quote and obtain the complete marketing and regulatory model designations from model-specific Dell documentation. Verify revision 105 source and revision 106 inventory hashes. Compare each designation with both Model Name and Model Number on every retained worksheet row in order, without a brand prefilter. Use whole-cell equality after trimming outer whitespace and case folding. Preserve internal punctuation, spacing and suffixes. Inspect every hit for brand, documented model equivalence and consistency with the sold configuration under D17 v1.1. Retain distinct certification rows. Keep original reviewer judgments separate. Zero hits leave presence unresolved because this lookup cannot rule out other aliases. Use these identifiers exclusively for evidence review and keep the frozen projections and revision 110 lists intact.

The [Dell quote, PDF pages 176 and 178](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20DELL_rev.pdf#page=178) identifies one U3419W curved 34-inch USB-C monitor with three-year exchange service. The [Dell guide, cover](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-u3419w-monitor_users-guide_en-us.pdf#page=1) identifies U3419Wb as its regulatory model. Verified SHA-256 for the DIR PDF, EPA workbook and both ordered inventories, linked Q06 to the quote, and checked all 1,656 worksheet keys for uniqueness and order.

Both designations yielded zero exact whole-cell hits in Model Name and zero in Model Number across all 1,656 rows. The private evidence lookup produced no pair to adjudicate. Presence remains unresolved, with two prior reviewer-only negatives and 1,654 unanswered pairs. The revision 110 result remains 0/5 for each method. Further investigation would require evidence linking the quoted monitor to a specific retained certification row or a separate catalog-absence review.

## EPA model name in Dell model cell (revision 113)

**Protocol recorded before computation.** Use the seven ordered revision 106 offers and all 1,656 retained EPA worksheet rows. Split the original Dell Model # on whitespace only. Trim and case-fold the entire EPA Model Name. Require a full match to the revision 86 TOKEN pattern and the revision 86 code-shape criteria (an ASCII letter before a digit, at least two digits, excluding resolution tokens). Compare the entire name to each complete case-folded Dell token. Preserve punctuation and suffixes; do not repair truncated identifiers. Use no other inference fields, quote data, aliases or labels. Return all one to three matching rows in EPA order, counting distinct certifications separately. Return an empty list for zero or more than three hits.

Seal private lists before joining prior judgments by contract/quote and worksheet row. Count an offer once if its list contains any documented equivalent among the five revision 110 confirmed-present offers. Compare with 0/5 for each frozen method. Count every presented row across all seven offers, including U3219Q and U3419W, whose presence stays unresolved. Report pair outcomes separately. This diagnostic uses a rule motivated by the observed cohort.

**Result.** The diagnostic surfaced documented equivalents for 4/5 confirmed-present offers, up from 0/5 for each revision 110 method. Workload rose from zero to seven rows across seven offers. List lengths 0/1/2/3 occurred 2/3/2/0 times. Five nonempty lists contained five documented equivalent rows for four offers and two previously unresolved U3219Q rows. No presented row was reviewer-only different or unanswered. Both unresolved offers retain their presence status. U3419W returned zero rows. The remaining confirmed-present offer lacked the initial letter of its documented model in the printed cell. No list exceeded the cap.

**Checks.** Verified both revision 106 inventory hashes, worksheet order and uniqueness, and both revision 110 prediction hashes. Saved the ordered diagnostic predictions privately (SHA-256 `9ff8abde15ff2cfaccaf6c8c80079c2a3d95298d9f8de4352ef973d219723d4d`) and verified the digest on readback. Joined the digest-verified reviewer return and the nine revision 109 reconciliations by source keys. Five equivalent rows yield four offer hits because one offer has two equivalent certifications. Seven presented rows equal the length-weighted total. This retrospective result measures visibility on the five documented-present offers. Generalization would require a fresh cohort.

## Best Buy model name replay (revision 114)

**Protocol recorded before computation.** Apply revision 113 unchanged to the original Best Buy model field for all 280 revision 88 offers against 2,111 ordered EPA Model Names. Seal lists before joining by SKU and worksheet row. Count retention of at least one previously supported pair per revision 103 hit offer, new nonempty offers relative to its 12 diagnostic lists, lost lists and total presented rows. Keep pairs outside the earlier evidence ledger ungraded.

**Results.** Retained 4/9 previously supported offers. Six of the 12 prior lists remained nonempty, six became empty and 79 previously empty lists gained candidates (net +73). List lengths 0/1/2/3 occurred 195/81/4/0 times. No overflow occurred. The 85 nonempty lists present 89 rows versus 14 previously (net +75). Six pairs overlap the revision 103 ledger, four supported and two unresolved. The 83 other pairs require evidence review before counting further hits. Retention on known hits cannot estimate catalog-wide recall.

**Checks.** Verified revision 86 code, revision 88 manifest, both source hashes and revision 90 packet. Checked SKU order and 2,111 distinct ordered worksheet rows. Verified the private predictions on readback (SHA-256 `66b106fba5664e09cc9d086028d5c568e12f54b0c7bd302f77e9e3a7de57d4c5`) and checked the revision 103 ledger against its predictions. The 89 distinct pairs agree with the length-weighted count. Next review the 83 new pairs before comparing overall yield.

## Independent Best Buy pair review form (revision 115)

Prepared a private offline Polish HTML form for 83 distinct pairs across 79 SKUs. Subtracted the revision 103 evidence keys from the 89 revision 114 pairs and checked exact agreement with the ungraded keys in the joined replay. Verified the inventory, retail source, reference packet and prediction hashes. Order by ascending SHA-256 of UTF-8 `catalogmatch-r115|<SKU>|<worksheet row>` using decimal integers. The form shows Best Buy and EPA V6 fields without earlier labels or algorithm hints. Embedded payload SHA-256 is `3c50323505493c3de010ab8fe176f50cf82374c3a5be2cdb0816b1b4c869f7cb`. HTML SHA-256 is `e4097665620e14b13f6b2a411b37402257028a6e540fc4c691c436cb0706356b`.

Completion requires a judgment and rationale. Partial JSON preserves drafts, blank answers, source keys, packet identity and cumulative milliseconds. Timing starts manually and pauses on hiding the page or exporting. Visible idle time counts. After a sandbox launch failure, Playwright passed in an isolated offline Edge profile outside the sandbox. Checked blank start, 83 entries, timing, answer isolation, reload, partial download, restore after clearing storage, navigation and narrow viewport width. Synthetic test answers stayed in the disposable profile. Next obtain an independent return and verify packet identity, keys and completeness before analysis.

## Best Buy reviewer return (revision 116)

Received December 12, 2026. Preserved the original export byte for byte in private storage (SHA-256 `b1410a5d4fd6eae81b141105daf2f8004c3baf1e8675f5e2ef18843af006c891`). Verified the revision 115 HTML and payload digests, packet key, absence of duplicate JSON keys and exact ordered agreement of all 83 distinct SKU/worksheet-row keys. The key set equals the digest-verified revision 114 predictions minus the revision 103 diagnostic pairs.

The reviewer reported no prior contact and submitted same variant for all 83 pairs across 79 offers. Every answer has a nonblank rationale. The timer recorded 25 min 6 s rounded, including any visible idle time. The reviewer attributed differing identifiers to marketing names versus manufacturer identifiers in a separate comment relayed by the user.

After trimming outer whitespace and case folding, Best Buy Model equals EPA Model Name in all 83 pairs and EPA Model Number in only one. Agreement on Model Name reflects selection by the retrieval rule. The short rationales identify models without documenting individual identifier mappings. Preserve all submissions as reviewer judgments. Next verify the differing designations against model-specific evidence under D17 v1.1 before counting additional supported hits.

## Manufacturer identifier evidence (revision 117)

On December 12, 2026, checked the revision 116 export digest and packet identity and joined every answer in order by SKU and worksheet row. All 83 original same-variant judgments remain in the separate return. Excluded the single equal Samsung identifier. Grouped the remaining 82 pairs by manufacturer (case-insensitive) and code difference, retaining repeated certification rows for 78 distinct mappings.

| Manufacturer | EPA number relative to retail model | Explicit link | Family or series only | Link unresolved |
| --- | --- | ---: | ---: | ---: |
| ViewSonic | Separate VS identifier | 31 | 0 | 0 |
| ASUS | Shorter code | 0 | 17 | 1 |
| Dell | Added letter | 13 | 0 | 0 |
| AOC | Separate LM identifier | 7 | 0 | 4 |
| BenQ | Different base code | 2 | 0 | 2 |
| BenQ | Changed suffix | 1 | 0 | 2 |
| Philips | Shorter code | 0 | 2 | 0 |
| Total | | 54 | 19 | 9 |

AI-assisted review of indexed manufacturer documents, including third-party copies of user guides. The private evidence ledger records the source URL and status per mapping separately from submissions. An explicit link requires the document to associate the named product with the model number. Examples include the [Dell regulatory archive](https://www.dell.com/en-us/legal/lp/product-info-datasheets-archived), [ViewSonic disassembly index](https://www.viewsonic.com/media/downloadable/eol_disassembly_11_02_21.pdf#page=2) and [AOC certification](https://www.aoc.com/api/asset/pi15146?ext=pdf&name=Public_AOC_Product+Data+and+Pictures_60ID_g2460Fq_Certificates_EPA_atm#page=1). A number can cover multiple commercial products, as the [BenQ environmental sheet](https://www.benq.com/content/dam/b2c/ja/support/PDF/pc3r/GL2450HT_RL2455HM.pdf#page=1) illustrates. Series guides or shared drivers provide weaker evidence, for example [ASUS](https://www.asus.com/supportonly/mx239h/helpdesk_manual/) and [Philips](https://www.documents.philips.com/assets/20230602/1b55ae53af854ba1b273b01501251f26.pdf#page=13).

Verified 82 unique source keys and 78 mapping records. Search coverage is incomplete. These counts describe identifier evidence only. Exact sellable configuration and automatic matching quality remain ungraded. Next prioritize the 28 rows without an explicit mapping for model-specific label or compliance evidence.

## Follow-up on unresolved identifiers (revision 118)

Recheck the 28 revision 117 rows without an explicit link, starting with ASUS. Count a specific mapping only when a manufacturer label, declaration or technical record explicitly assigns the EPA number to the named model. A shared manual, product family, driver or wildcard identifies at most a series. A specification for the retail model alone leaves the link unresolved. Keep repeated worksheet rows and preserve reviewer submissions separately.

| Manufacturer | Rows | Specific model | Series only | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| ASUS | 18 | 2 | 15 | 1 |
| AOC | 4 | 0 | 0 | 4 |
| BenQ | 4 | 0 | 0 | 4 |
| Philips | 2 | 0 | 2 | 0 |
| Total | 28 | 2 | 17 | 9 |

Direct inspection of two ASUS labels reproduced by third parties showed Model No. MX299 with Version No. MX299Q and Model No. VE278 with Version No. VE278H. These links apply to the pictured versions. They do not establish uniqueness of the shorter number. [GECID label photograph](https://ru.gecid.com/data/disply/201403081000-5285/img/03_asus_mx299q.jpg) and [Redbird manual, page 10](https://files.redbirdflight.net/hubfs/Redbird_JAY_and_JAY_VELOCITY_Manual.pdf#page=10).

The [ASUS test report](https://dlcdnets.asus.com/pub/ASUS/LCD%20Monitors/MG279Q/CE%20MG279Q_201704%20update.pdf#page=11) distinguishes test model MG279Q from a serial pattern beginning MG279. The [Philips guide](https://www.documents.philips.com/assets/20230601/c4a5c2dd9c6c464fadd3b01400c75868.pdf#page=8) groups multiple versions. Searches for the four AOC LM codes, four BenQ identifiers and ASUS VK278 found no decisive manufacturer mapping. Manufacturer archives and indexed label images have incomplete coverage.

Checked the original return SHA-256, membership of 28 distinct SKU/row keys and coverage of 27 mappings (MX239H repeats). Stored this AI-assisted evidence review separately. Across the 82 discrepancies, 56 now have specific links, 17 have series evidence and nine remain unresolved. The 83 reviewer submissions retain their original labels. Further identification requires direct evidence for the 26 remaining rows. No new sellable-variant judgments were assigned.

## Best Buy shortlist union (revision 119)

**Protocol recorded before computation, 2026-12-12.** Replay all 280 Best Buy SKUs in [revision 88](#historical-display-reference-catalog-revision-88) order against all 2,111 retained EPA V6 rows. Keep the intake unchanged, without a new eligibility screen. Check frozen source, inventory and code hashes, original SKU order, worksheet row identity and field mapping. Use only the original inference fields. Check historical predictions separately. Save and SHA-256 seal all four ordered outputs privately before joining any judgments.

- **A** follows [revision 103](#retrospective-shortlist-comparison-revision-103). Keep the revision 86 title shortlist whenever the offer has any extracted title code, even if the list is empty. Only with no code, compare available complete structured model identifiers using revision 94 equality against EPA Model Number.
- **B** follows [revision 113](#epa-model-name-in-dell-model-cell-revision-113) as applied in [revision 114](#best-buy-model-name-replay-revision-114). Trim and case-fold the entire EPA Model Name, require a full revision 86 TOKEN and its code shape (ASCII letter before a digit, at least two digits, excluding resolutions). Require equality to a whole case-folded whitespace token of the original retail model. Preserve punctuation and suffixes.
- **C** takes the per-SKU union of the returned A and B lists. Deduplicate only by worksheet row, retaining separate certifications in original EPA order. Record this uncapped union, then apply the same rule as A and B. Return all one to three rows, otherwise none. No ranking, exceptions or evidence-based selection.

**Counting rules.** For each method count list lengths 0/1/2/3 over 280, nonempty lists and their share of 280, total presented pairs and pairs per nonempty list (undefined if none). Count each SKU once per measure if any returned row has an original reviewer positive or, separately, a previously documented same variant under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1). Report nonempty offers without a decisive variant outcome separately from empty lists. Compare shared and exclusive SKU/row keys, newly covered offers, workload deltas, retention and recovery of A's documented hit SKUs, and losses of rows, offers and hits from capping the union.

**Evidence rules.** Join by SKU and worksheet row after checking recorded digests and key alignment. For each returned pair count original same/different/insufficient/missing submissions separately for the earlier reviews and revision 116. Independently count prior reconciled same/different/insufficient or unassessed variants. Count outstanding identity cases as explicit insufficient evidence plus unassessed, keeping both visible. Within revision 116 retain equal identifiers and the revision 117 mapping status with revision 118 follow-up where available (explicit, series only, unresolved). Neither reviewer agreement nor a designation link adds a documented variant hit. Assign no new labels. Compare the cost of recovered known hits in rows only. Selected historical judgments cannot establish recall, precision, absence or independent generalization.

### Results and interpretation

| Method | Lists 0 / 1 / 2 / 3 | Nonempty / 280 | Rows | Rows per nonempty list | Offers with reviewer positive | Offers with documented equivalent | Nonempty offers with unresolved identity |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 268 / 10 / 2 / 0 | 12 (4.29%) | 14 | 1.167 | 10 | 9 | 3 |
| B | 195 / 81 / 4 / 0 | 85 (30.36%) | 89 | 1.047 | 84 | 4 | 81 |
| C | 189 / 85 / 6 / 0 | 91 (32.50%) | 97 | 1.066 | 89 | 9 | 82 |

Offer columns count distinct SKUs out of 280. Reviewer and documented hits can overlap. Every nonempty list without a documented equivalent had at least one outstanding pair. For A and C one such list also contained a documented different variant. Empty lists leave presence unknown.

| Returned pairs | Earlier reviewer same | Revision 116 same | No reviewer submission | Prior D17 same / different / insufficient / unassessed | Outstanding identity |
| --- | ---: | ---: | ---: | ---: | ---: |
| A (14) | 10 | 0 | 4 | 10 / 1 / 3 / 0 | 3 |
| B (89) | 5 | 83 | 1 | 4 / 0 / 2 / 83 | 85 |
| C (97) | 10 | 83 | 4 | 10 / 1 / 3 / 83 | 86 |

No returned pair had an original reviewer negative or insufficient submission. The five other revision 91 judgments fell outside the union. Four revision 102 rows had AI-assisted reconciliation only. The [revision 116 submissions](#best-buy-reviewer-return-revision-116) cover 83 B-only pairs on 79 offers. One identifier was equal. Of 82 discrepancies, [revision 117](#manufacturer-identifier-evidence-revision-117) recorded 54 explicit links, 19 series links and nine unresolved. [Revision 118](#follow-up-on-unresolved-identifiers-revision-118) moved two series links to explicit, leaving **56 explicit, 17 series only and nine unresolved**. All 83 remain unassessed for full variant identity, including the equal code. No new searches or judgments were made.

**Incremental work.** Six offers and six pairs were shared. A alone contributed six additional offers and eight pairs, B alone 79 offers and 83 pairs. The uncapped union had 91 nonempty lists and 97 rows, with at most two per SKU. The cap lost zero rows, offers or documented hits. All historical controls agreed.

- Compared with B, C adds eight rows for review and six newly nonempty offers. B retained 4/9 known A hits. C retained 9/9, recovering all five misses. Five extra rows recovered those offers, one was a second supported certification for an already found offer, and the remaining two were different and insufficient for one more offer.
- Compared with A, C adds 83 rows and 79 newly nonempty offers. None has a prior documented variant decision. The historical evidence cannot establish how many additional true matches this yields.

**Verification.** Replayed with Python 3.12.4 and the three LF-normalized revision 86 code hashes at `92f9687`. Verified both raw SHA-256 values, the revision 88 ordered inventory and both revision 89–90 forms. Rebuilt the category selection and worksheet date filter from source. All ordered SKUs, worksheet keys, labels, model fields and dates agreed. Reproduced the revision 93, 94, 103 and 114 lists, including B before its own cap. Verified the recorded revision 93 and 114 prediction digests. Sealed the four private lists and their SHA-256 manifest before joining and verified them on readback.

| Ordered prediction file | SHA-256 |
| --- | --- |
| A | `cb04cf3a974f8589d07ce58e356701152c85e460dd0305ffd64e5014ab8a868b` |
| B | `41e335b729c7c45377de0dd7043ab6ce145ff6b37b055adcaf755940539fda82` |
| Union before cap and C, each | `9b08efda6053e299fef517290eded77bb3c5efbad0beef40bb635b8796fafd0a` |

Each file is a compact UTF-8 JSON array of objects with numeric `sku` then `rows` (an array of worksheet row numbers), followed by one LF. Verified recorded SHA-256 values for the revision 91, 98 and 116 returns, the ordered revision 95 keys, revision 96–97 packets and revision 115 form and payload. Checked packet identities, exact pair keys, prior reconciliations, both historical joins and the 82/28 mapping ledgers against their sources. No earlier independent digest was found for the revision 94 and 103 lists, revision 102 rows, historical joins or revision 117–118 ledgers. Recorded their current digests privately and checked contents against replay, crosswalks and published outcomes. These new hashes cannot attest to earlier file integrity. Verified length totals, weighted row counts, pair partitions, distinct offer counts and union differences. Synthetic checks covered order, duplicate removal and the four-row overflow rule.

An independent SQL aggregation of the saved lists and joined pairs reproduced both tables, the union and the five recovered offers. Checked the scoped diff and local links in both updated documents. All new links resolve to tracked files. The earlier TV guard link resolves locally to a pre-existing untracked file. The private artifacts are ignored and untracked. No paid calls or matching model runs.

**Recommendation.** Freeze C for a prospective comparison with A and B on a fresh, identity-disjoint cohort selected independently of retrieval. Obtain blinded reference judgments independent of the lists, including empty-list cases. The eight extra reviews over B recovered five known offers here, but the historical evidence favored candidates selected for review, particularly A for documented identity. Reviewer positives do not establish precision. The workload is measured in rows, with no estimate of time saved or new matching quality.

## Prospective monitor shortlist comparison (revision 120)

**Freeze before new intake, 2026-12-12.** This is an offline development experiment outside F1-S. Use Python 3.12.4, the three [revision 86](#fresh-monitor-shortlist-protocol-revision-86) code digests and [compare_shortlists](../../monitor_shortlists.py) with LF-normalized SHA-256 `cac6a76c208ce8bfd47c6d0257ab9357d9e613381e9715d9c8733f4c6c0a72ea`. Apply [revision 119](#best-buy-shortlist-union-revision-119) A, B and C without changes. Supply original title, manufacturer and model, and the same ordered worksheet row to (Model Name, Model Number) mapping to all methods. Keep missing values, suffixes and separate certifications. Seal A, B, the uncapped union and C per offer before joining any evidence. No tuning on this cohort.

**Intake.** Seek a different supplier in the same Texas DIR procurement period as [revision 105](#fresh-monitor-intake-protocol-revision-105), first HP then Lenovo, taking the first available permitted table of priced standalone monitors with a model column. Use the complete table, in print order, without checking EPA overlap. Retain the same US EPA V7 catalog through December 31, 2019 for a contemporaneous offer period. The catalog is reused. Independence concerns new offer identities and judgment collection. If this source is unavailable or the period differs, document an alternative boundary before matching. Pin source, use terms, date, fields, row identifiers and duplicates. Exclude add-ons and repeated identical configurations, retain missing fields and uncertain eligibility. Screen prior Best Buy, Dell, ALASKA and other known development identities before inference. Exclude confirmed repeats and quarantine plausible unresolved overlaps without replacement. Seal ordered inventories, projections and exclusions privately.

**Blinding and analysis.** Give an independent reviewer every retained offer and the full ordered catalog without candidate lists, retrieval hints or previous judgments. Record eligibility, evidence, exposure, timing and stopping reason. Keep blank pairs distinct from insufficient evidence. Verify and seal the original return and separate [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1) reconciliation before replay. Count distinct offers with any documented equivalent surfaced over all documented-present offers. Report paired gains and losses for C against each component, including overflow, and rows per nonempty offer. Across all eligible and uncertain offers, include all-empty cases, length counts, total rows, failures, reviewer and reconciled pair outcomes and unanswered rows. Separately report lists containing a documented different row, nonempty lists over verified absences (all rows confirmed different) and empty/nonempty lists for unresolved presence. Zero denominators are undefined. Partial review cannot establish absence or validate automatic matching.

**Source and mapping.** Retrieved the [Texas DIR HP schedule](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20HP_Final.pdf#page=9) on December 12, 2026. Orders ran through December 31, 2019. The header has a different initiative number from the cover and ordering instructions, so use contract DIR-TSO-4159, printed page and monitor position on that page as the key. Include both touch and standard tables on pages 9–10. Use Brief Description as title, joining wrapped lines with spaces, HP as manufacturer and the complete printed Model # as model. Keep the promotional wording, truncated text and quote pointer. No model extraction from descriptions. Size and pricing are reviewer evidence only. Keep the factual extracts private with dates, attribution and original links under the [Texas copying terms](https://dir.texas.gov/sites/default/files/2024-08/State%20Website%20Linking%20and%20Privacy%20Policy.2024.pdf#page=5) and [EPA policy](https://edg.epa.gov/EPA_Data_License.html). No public redistribution of the files.

**Intake results.** Checked both rendered pages against the extracted fields. Eleven priced rows had distinct model cells. Screened both those cells and the model designations from descriptions against the 280 Best Buy offers, the seven retained Dell offers, 16,662 original ALASKA monitor records and two WDC samples, allowing spacing and punctuation differences. Inspected apparent overlaps. Quarantined two possible HP repeats in ALASKA, one with an additional regional suffix and one with a different part number for the same marketing model. No confirmed repeats or replacements. Nine offers remain before independent eligibility review. Undocumented aliases could evade this screen. The reused [revision 106 catalog](#blinded-monitor-review-packet-revision-106) contains 1,656 ordered US certification rows. All 14,904 possible pairs start unanswered. This is a small single-vendor procurement pilot with a previously seen reference inventory.

| Private artifact | SHA-256 |
| --- | --- |
| Texas DIR HP source PDF | `cc3c72ae70f67ead959e9410f0ce7b41819ba26a302bcdc37a2a0d90e6d9f9f4` |
| Ordered intake | `a3f50ee55df7ba8e13dee68487d408b5952a1db499e48928a6e7eff326552a09` |
| Quarantined offers | `60f4d017a5de0d39643176be49ad6fd288daf1d10c8f8b822627aa5c68ad804c` |
| Retained offers | `cdd492e8d437bb3a9f380349c0deca4a056cd0fa4cbe7e4c89eb1520520afce0` |
| Ordered projections | `377a02a7993ca2c41ea38410dc9bd93247d28e2354b39a3433364801d37765ef` |
| Reviewer HTML | `59471bd244e074f936adadee5360176aeb62cbeeb61592185c4a21fb5a2e15c1` |

**Checks and handoff.** All 46 offline tests passed, including [seven new synthetic cases](../../tests/test_monitor_shortlists.py). The frozen code reproduced all four revision 119 outputs for 280 SKUs and every revision 110 A and revision 113 B list for seven Dell offers. Verified the EPA workbook and catalog hashes, ordered keys, date and market bounds, and embedded offer and catalog fields. The first sandboxed Edge launch failed. Playwright passed in a disposable offline Edge profile outside the sandbox, covering blank initialization, narrow layout, last-row search, synthetic input, persistence, partial export, restore and isolation across offers.

The private Polish form exposes the complete catalog in source order. The expected return packet key is `catalogmatch-hp-93727371cce03b0a9196fc0faed8c6e617a63308ad9bc75225a5d750b4ccc174`. Obtain the original JSON from a reviewer without prior exposure to the comparison. Verify packet identity, duplicate keys, eligibility and evidence, preserve unanswered pairs and seal the return. No independent return, HP predictions or comparative results exist yet.

## HP reviewer return (revision 121)

Received December 13, 2026. Preserved the original JSON byte for byte in private storage (SHA-256 `dfff1171189756636facbd3c1467a220c3f8f6b2a8a77ebbb04b989c3f5869de`). Verified both source hashes, the [revision 120](#prospective-monitor-shortlist-comparison-revision-120) form, ordered inventories and projections. Recomputed the packet key from the embedded data and matched it to the export. Checked for duplicate JSON keys, validated the session fields and every response, and mapped each submitted pair to a unique contract/page/position and EPA worksheet row. All eligibility and pair decisions have nonblank rationales. The private reviewer ledger has SHA-256 `3c6b57e83ddfcb5660f06356d8a05ca5e27bb79bf7587de040cbe933425dbbac`.

The reviewer reported 25 active minutes, no prior exposure and completion of all nine offers. All nine were marked eligible, with zero exclusions and zero uncertain eligibility decisions. The review was partial at pair level.

| Original reviewer outcome | Pairs |
| --- | ---: |
| Same variant | 16 |
| Different variant | 10 |
| Insufficient evidence | 0 |
| Unanswered | 14,878 |
| Total | 14,904 |

Seven offers had at least one reviewer nomination, six of them multiple. Each of the other two had one negative and 1,655 unanswered rows. Neither establishes catalog absence. No offer-level retrieval score follows from these counts.

**Evidence still needed.** All 16 positive pairs have different printed HP and EPA Model Number fields. These fields can use different identifier systems. Two nominations for one offer add a suffix to the marketing model, while a third row uses the unsuffixed designation. The stated lack of observed differences does not document equivalence. One of those suffixed rows also lists another model. Preserve all submissions and check complete part numbers, suffixes and configurations against model-specific evidence under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1). Seal the separate reconciliation before replay. No new variant labels or HP predictions were produced.

## HP variant evidence reconciliation (revision 122)

**Scope fixed before evidence lookup, 2026-12-13.** Check all and only the 26 [revision 121](#hp-reviewer-return-revision-121) submissions under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1). Verify the frozen packet, return and pair ledger. Preserve the reviewer labels separately. Use the original contract and EPA fields, HP model-specific records and traceable copies of manufacturer documents to check the full part, complete commercial designation and sold configuration. Retain all certification rows. Check suffixes, multi-model rows and explicit extras individually. Leave unexplained equivalence or material conflicts unresolved. Record evidence, provenance, judgment and rationale per source key. Seal the separate reference ledger before any method replay.

Count outcomes and changes by pair, then count each eligible offer once. Presence requires a supported equivalent, absence requires every retained row to be confirmed different, otherwise presence is unresolved. Preserve unanswered rows separately. No additional candidate selection or scoring.

**Evidence.** AI-assisted reconciliation of the original [Texas DIR monitor tables](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20HP_Final.pdf#page=9) and the frozen EPA V7 fields. HP's 2019 Z1 Entry Tower G5 data sheet includes monitor tables with separate product numbers. Inspected pages 8 and 11–14 of the [copy hosted by Grand & Toy](https://assets.grandandtoy.com/assets/Manufacturer-Brochure/10/60/1060444365.pdf#page=8) (SHA-256 `26a15fad2bf8a5cc2be320abb5158202be480204157a3b0970838a42a3073f61`). All nine complete offer parts map to their printed monitor models. Only the explicit part-to-model entries support this mapping. Compatibility with a computer alone carries no weight. An older HP price-list URL returned a site-moved notice and was excluded.

| Offered model | Same / different rows | Finding and HP table page |
| --- | ---: | --- |
| E230t | 2 / 0 | Page 11 and [HP QuickSpecs, p. 12](https://h20195.www2.hp.com/v2/GetPDF.aspx/c05941107.pdf#page=12) identify the touch part. Both EPA rows give E230t. The DIR quote pointer yielded no matching monitor line in the searchable appendix. No extra item was specified. |
| P204 | 2 / 2 | Page 14 lists P204 and P204v separately, both 19.5 inches in the 20-inch class. |
| E202 | 4 / 0 | Page 12 identifies the 20-inch EliteDisplay. All four numbers are E202. The two shorter names describe LED backlighting consistent with [HP specifications](https://support.hp.com/us-en/product/product-specs/hp-elitedisplay-e202-20-inch-monitor/7840076). |
| N223 | 1 / 2 | Page 8 and [HP's product list](https://www.hp.com/ca-en/shop/products/carepacks/hp-5y-next-business-day-response-advanced-exchange-small-displayhardware-support-u0j11e) distinguish N223 (3ML60AA) from N223v (1RM23AA). One row identifies N223. Both others name N223v, one also names [22y](https://support.hp.com/us-en/product/product-specs/hp/model/16900549). Neither names N223. |
| P223 | 0 / 1 | Page 13 corroborates the complete P223 code despite the clipped description. P222c is a separate conferencing model. |
| P224 | 2 / 0 | Page 8 identifies the 21.5-inch model. Both EPA model fields identify P224. [HP disassembly document, mirrored](https://www.manualslib.com/manual/1576578/Hp-Elitedisplay-P224.html) also lists HSD-0024-Q. One provenance ID includes P224y. No alias was inferred from it. |
| VH22 | 1 / 0 | Page 8 gives the 22-inch class. [HP Americas QuickSpecs, mirrored, p. 3](https://www.serversdirect.co.uk/PDFs/X0N05AA_4_Original.pdf?v=8#page=3) give 21.5 inches for the same part, consistent with EPA. |
| E243 | 2 / 6 | Pages 12–13 distinguish the 23.8-inch E243 from three E243i rows, two E243m rows and one E243p row. |
| S340c | 0 / 1 | Page 11 distinguishes the curved 34-inch model from the 27-inch S270n. |

The base warranty on DIR page 3 and the generic soundbar possibility on page 9 do not identify an ordered upgrade or bundle. Condition remains unknown. Evidence supports the named monitor variants without establishing unique regional SKUs for each certification or confirming warranty entitlements.

**Frozen reference.** Of 16 submitted positives, 14 remain same and the two N223v pairs are different. The distinction rests on separate complete commercial designations documented by HP, without a claim about hardware differences. All ten submitted negatives remain different. Across 26 judged pairs the totals are **14 same, 12 different and zero insufficient**. The other 14,878 pairs are unanswered. Seven of nine eligible offers have documented presence, including N223. P223 and S340c each have one different row and 1,655 unanswered rows. Both remain unresolved. Verified absences total zero.

Revalidated the original export, form, both raw inputs, ordered inventories, projections and reviewer ledger hashes. Cross-checked all 26 unique source keys, all nine offered part mappings and each comparison against its worksheet fields. A separate SQL count over all 14,904 keys reproduced the outcome transitions and offer totals. Preserved the original labels and sealed the private D17 v1.1 ledger (SHA-256 `beef6acd0a2bb3a32a0d0439d789e9102fd2b89f05b5ba3c8b56ed21ad37e088`). This is a partial development reference. No HP predictions have been made. Next follow the [frozen comparison protocol](#prospective-monitor-shortlist-comparison-revision-120), keeping unjudged predictions separate.

## Frozen HP shortlist comparison (revision 123)

**Protocol recorded before computation, 2026-12-13.** Replay the [revision 120 freeze](#prospective-monitor-shortlist-comparison-revision-120) outside F1-S. Check source, intake, inventory, projection, review, reference and normalized code SHA-256 values first. Use all nine eligible offers in print order and all 1,656 ordered EPA V7 rows for each. No reselection, tuning, new labels or additional inference fields. Run the unchanged [A, B and C rules](#best-buy-shortlist-union-revision-119) once per projected offer. Keep distinct certifications. Save and hash A, B, their ordered row union before its limit, and C before joining any evidence. Four or more survivors suppress the entire list at each limit.

Join by contract, page, position and worksheet row. Keep the [original submissions](#hp-reviewer-return-revision-121) separate from the primary [D17 v1.1 ledger](#hp-variant-evidence-reconciliation-revision-122). Verify the 14,904 possible keys, seven documented-present offers, two unresolved and zero verified absent. Count a hit once per offer with any returned documented equivalent. Report hits and misses over seven, lists with any documented different row over nine (including mixed lists), unresolved empty and nonempty lists individually and nonempty lists over verified absences. A failure is a miss on a present offer and separate from an empty response. Zero denominators are undefined.

For each method report lengths 0/1/2/3, nonempty share and failures over nine, total presented rows, rows per nonempty offer and returned same, different, insufficient and unanswered counts for each ledger. Compare both directions of A/B hit retention, shared and exclusive pairs, C gains and losses in hits, nonempty offers and rows against each component, cap effects and joint empties among present offers. Inspect misses and incorrect suggestions only after scoring. Compare separately with Best Buy and Dell. Judge incremental visibility against added review rows. Partial judgments leave unassessed pairs open and cannot establish general recall, precision, absence from an empty list or review time.

**Inputs and reference.** Of 11 priced entries, two remained quarantined for potential overlap. All nine retained offers were eligible, with zero reviewer exclusions or uncertain eligibility decisions. The independent reviewer reported no prior exposure. The original 16 same, 10 different and zero insufficient submissions became 14 same, 12 different and zero insufficient under the sealed AI-assisted reconciliation. Two positive submissions changed to different. Both ledgers leave 14,878 of 14,904 pairs unanswered. No identities were reassessed.

| Method | Lists 0 / 1 / 2 / 3 | Nonempty / 9 | Hits / 7 present | Misses / 7 | Lists with different / 9 | Failures / 9 | Review rows | Rows per nonempty list |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A | 9 / 0 / 0 / 0 | 0/9 (0%) | 0/7 (0%) | 7/7 | 0/9 | 0/9 | 0 | Undefined |
| B | 9 / 0 / 0 / 0 | 0/9 (0%) | 0/7 (0%) | 7/7 | 0/9 | 0/9 | 0 | Undefined |
| C | 9 / 0 / 0 / 0 | 0/9 (0%) | 0/7 (0%) | 7/7 | 0/9 | 0/9 | 0 | Undefined |

For each method, returned same / different / insufficient / unanswered pairs were **0 / 0 / 0 / 0** under each ledger. P223 and S340c each received an empty list from every method. Each has one documented different row and 1,655 unanswered rows. Presence remains unresolved for both (2/9). Nonempty share over verified absences is undefined (0/0).

**Paired comparison.** All three lists were empty together on 7/7 documented-present offers. A and B shared zero hits, nonempty offers and pairs. Each contributed zero exclusive offers and pairs. Neither had hits for the other to retain (both rates undefined, 0/0). Against each component C gained and lost zero hits, zero nonempty offers and zero rows. The pre-limit union was empty on all nine. No limit suppressed any row, offer or hit. With neither incremental work nor benefit, this cohort gives no basis for accepting additional review cost or estimating time savings.

**Post-score diagnosis.** Traced each predicate on the ordered catalog and checked the survivors against the sealed lists.

- A extracted one commercial code from each of nine descriptions. Its no-code fallback never ran. P223 and S340c shared no extracted code with any EPA title. The partial ledger leaves their true retrieval outcome unknown.
- For the seven documented-present offers, all 14 equivalent rows shared the offer code. Thirteen had exactly the same title-code set, covering all seven offers. A rejected all 13 because it compared an HP product number with an EPA model field containing the commercial designation, sometimes with descriptive text. The remaining equivalent row included an additional regulatory code in its title and failed set equality before the conflict check. The mismatch between identifier types was the main barrier. It did not establish a variant difference.
- B saw one product number per HP model cell. None of the 14 supported EPA Model Names was a standalone code. No eligible whole name anywhere in the catalog matched an offer model token. B therefore supplied no alternative path.
- Ten of the 12 documented different rows carried distinct commercial suffixes. None passed title-code equality. Stripping suffixes would risk merging documented variants. No incorrect suggestion was observed because no suggestion was made. Four title-set agreements for one present offer were all vetoed before the limit. A future change to that veto could expose an overflow.

**Checks.** Used Python 3.12.4, standard library only, at `92f9687` with the untracked revision 120 module. Verified 13 private input digests including both original sources, ordered inventories, projections, form, return and both ledgers. All four LF-normalized code digests matched, including the three revision 86 Git blobs. Rebuilt the V7 selection from 1,801 data rows (26 outside the US, 119 after cutoff). All retained fields, row order, projected inputs, packet key and 26 distinct reviewed source keys agreed.

An isolated prediction process read only frozen projections and code. Each of the four files had SHA-256 `626a7159f3edb93ea8be20b064f3c0c575decb06fdb2e26547297638c5b9ca39` before joining and on readback. Each is a compact UTF-8 JSON array in offer order, objects with `offer` (Q01 through Q09) then `rows` (worksheet row numbers), followed by one LF. A separate SQLite aggregation over the complete key grid reproduced the label transitions, presence, list and pair counts, joint misses and undefined denominators. All seven offline synthetic shortlist tests passed. Checked the scoped diff against the pre-run working copies and all 107 local links in the plan and state. Three earlier targets remain untracked (the comparison module, its test and the TV guard). Private outputs are ignored and untracked. No matching model, paid service or F1-S data was used.

**Interpretation.** The [Best Buy replay](#best-buy-shortlist-union-revision-119) used retail model fields and 2,111 V6 rows. C added eight review rows over B and recovered five previously documented hits, reaching nine. The historical review favored selected candidates and 83 B-only reviewer positives still lacked full adjudication. In the [Dell diagnostic](#epa-model-name-in-dell-model-cell-revision-113), whole commercial codes occurred within descriptive model cells. B surfaced 4/5 documented offers for seven rows versus [A's 0/5](#paired-dell-shortlist-comparison-revision-110). The rule was motivated by that cohort, with partial review and evidence checks on positive nominations. HP used new offers and blinded submissions sealed with separate evidence decisions before replay. The model cell played a different role. Neither complementarity nor the Best Buy recovery transferred here. Keep results separate. Nine offers, partial review, reused V7 records and AI-assisted evidence checks limit conclusions about other suppliers and production quality.

**One proposed experiment.** On a fresh, identity-screened procurement batch with independently documented field meanings, compare A with a version differing only in the model conflict check. Where the source field is a product number and the catalog field a commercial model, treat the two as incomparable for candidate retrieval only. Freeze that mapping before seeing outcomes. Keep raw values for D17 review, exact title-code sets, suffixes, comparable-field vetoes, row order and the three-row limit. Use blinded review independent of predictions, including empty lists. Measure paired documented hits gained and lost, different and unanswered suggestions, review rows and overflow. This isolates the failure seen across all seven present offers before investing further in unions or scoring.

## Model conflict experiment intake (revision 124)

**Prospective design, 2026-12-13.** Test the [HP failure hypothesis](#frozen-hp-shortlist-comparison-revision-123) outside F1-S. Compare the frozen A with one diagnostic variant. Only in the title branch, skip the model disagreement veto when independent source documentation establishes that the offer uses a product number and the reference uses a commercial model. Freeze field roles separately on each side before retrieval. Use no pair judgments, cross-source matches, aliases, inferred suffix equivalences or predictions to assign roles. Treat unknown or mixed roles conservatively, retaining A's veto. Keep original values available to review. Preserve all other checks, the no-code fallback, exact title-code sets, suffixes, distinct certification rows and source order. Return all one to three survivors, otherwise none. Save both pre-limit and final lists.

**Sampling before search.** First seek the Lenovo schedule in the same 2019 Texas DIR procurement as [revision 105](#fresh-monitor-intake-protocol-revision-105). Use the entire standalone monitor table in print order and the same 1,656 US V7 rows. Require an original description and a separate identifier field whose role can be investigated independently. Exclude add-ons, duplicated entries and confirmed prior offer identities, quarantine plausible repeats without replacements and retain uncertain eligibility. Screen previous sources including the HP intake. Keep catalog overlap out of selection. Record any alternative boundary before constructing a new sample. Do not select on expected gains.

**Evaluation.** Seal inputs, role evidence and code first. Obtain independent blinded eligibility and pair review against the full catalog, including empty-list cases. Preserve submissions separately and seal D17 v1.1 reconciliation before replay. Hash ordered outputs before joining. Count offers with any supported equivalent over documented-present offers, paired gains and losses, lists with any different row, list lengths, failures, presented rows, rows per nonempty offer and overflows before and after the change. Count returned same, different, insufficient and unanswered pairs separately for each ledger. Report unresolved offers separately and nonempty share over verified absences only. Apply [revision 86](#fresh-monitor-shortlist-protocol-revision-86) failure and denominator rules. Distinguish absence of comparable test cases from a negative result.

**Source and unit.** Retrieved the [Texas DIR Lenovo schedule](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20Lenovo_rev.pdf#page=11) and its [attached quote](https://dir.texas.gov/sites/default/files/DIR%20Hardware%20Bulk%20Purchase%20FY19-FY20%20-%20Lenovo_rev.pdf#page=15) on December 13, 2026. Preserve the [2019 program](https://dir.texas.gov/news/bulk-hardware-purchaselease-program) cutoff of December 31 for the reused [V7 catalog](#blinded-monitor-review-packet-revision-106). The monitor quote lines show an earlier November 21 end date. The snapshot can include later certifications and does not establish availability during the quote. Follow the [local use and attribution boundaries](#fresh-monitor-intake-protocol-revision-105). Keep source extracts, manufacturer material, review data and scripts private.

Take all seven priced Standard Monitors in printed page 10 order (PDF page 11). The summary's quote column holds part numbers. Each joins uniquely with both prices to a single unit on PDF page 15 of quotation Q-00264945. Use contract DIR-TSO-3808, quote and part as source key. Project the original quote Description with wrapped lines joined by spaces, Lenovo and Part Number. Retain the shorter summary labels and commercial terms for review only. The optional soundbar statement is not an order line. No duplicated parts or replacements.

Screened full parts, their four-character prefixes and short model designations with optional separators against 280 Best Buy offers, seven retained Dell offers, all 11 prior HP entries, 16,662 ALASKA Monitor records and two WDC samples. A single apparent overlap was a different brand with an escaped inch mark. No confirmed or plausible repeats remained. Unknown aliases can escape detection. All seven proceed to independent eligibility review, with **11,592 unanswered pairs**.

**Field roles and limits.** The vendor quote explicitly labels all seven product numbers. EPA Model Number has no single verified meaning across the sheet. For this supplier, check all 121 Lenovo rows independently of the offers. Search the complete unmodified number with case-insensitive boundaries excluding word characters and hyphens on both sides in the monitor sections of [Lenovo PSREF 544](https://psref.lenovo.com/syspool/Sys/i_pdf/psref544.pdf#page=257) and [PSREF 563](https://psref.lenovo.com/syspool/Sys/i_pdf/psref563.pdf#page=281), supplemented by a [standalone Lenovo specification](https://psref.lenovo.com/syspool/Sys/PDF/Lenovo_Monitors/Lenovo_Q24i_10/Lenovo_Q24i_10_Spec.PDF). Confirm full commercial designations visually in product headings. The support sitemap could not be downloaded (HTTP 403) and contributes no role evidence.

Only two rows had that documentation, one from [PSREF 563, page 345](https://psref.lenovo.com/syspool/Sys/i_pdf/psref563.pdf#page=345) and one from the standalone sheet. Treat the other 119 Lenovo rows and all 1,535 remaining rows as unknown. These sources include later product documentation and provide role evidence only. No product equivalences follow. This limited coverage may leave no opportunity for the methods to differ. Report how many title agreements actually exercise the changed check before interpreting any difference. Keep the sample and roles fixed even if the comparison is inconclusive.

**Reproduction.** Python 3.12.4, pypdf 6.9.2 for local extraction, standard library for retrieval. Use the [revision 86 dependencies](#fresh-monitor-shortlist-protocol-revision-86) at `92f9687` and [revision 120 baseline](#prospective-monitor-shortlist-comparison-revision-120). Pass each original projection, the ordered worksheet row to (Model Name, Model Number) mapping, the offer role flag and the set of documented commercial worksheet rows to [compare_model_conflict](../../monitor_model_conflict.py). Verify its A lists against the frozen baseline. The role flag and row set do not enter the reviewer form.

| Artifact | SHA-256 |
| --- | --- |
| Diagnostic module, CRLF normalized to LF | `1b68beac9831b315dfbc7fdb8bc1ae417111902cffb4d2377a69ae258336807b` |
| DIR Lenovo PDF | `cbe2dda141cf73e63781708cff523f235c3136a45a44731129a875af3a930abb` |
| PSREF 544 | `94a72651578499653365f562f8eb4c243e3388637f5495223d986e8d8826114d` |
| PSREF 563 | `5a4954df4ff73287a522b5e06553a146749754f1a1010304ee26a6771579dbc7` |
| Standalone specification | `615b12ef273486e5b18fa543e4c2bbf60cdefa0aedb1e147bd3b1910d358dd54` |
| Ordered offers | `37c001ae31c3d17a65c9bd9d10b936b7911976002188c9dfd6ee9cea11a1dfc2` |
| Ordered projections | `0466e7221de3d2544423d91be3c65ce896d77932eb22605fcfb36875121268b0` |
| Independent field roles | `abba08a933e1094c486ea5a7634b7da197f571fb7b4fee66641f55845dea4448` |
| Blinded HTML | `726f914fba236522aae50dac70bde148b1488c963e2a3a0cae4f0807283e5ef6` |

**Validation and handoff.** Compared rendered tables with extracted text despite font substitution warnings. Checked V7 workbook and ordered catalog digests, date and market bounds, source keys and projections. Checked the scoped diff, 117 local links, private ignore status and all 11,592 unique pair keys. The new module and tests remain untracked. All 51 offline tests passed, including [five diagnostic controls](../../tests/test_monitor_model_conflict.py). With no role exceptions both arms reproduced all 280 Best Buy and seven Dell A lists. Playwright in an offline Edge profile checked all seven offer displays, the full catalog, narrow layout, blank initialization, search, persistence, synthetic export, restore and isolation across offers.

The private Polish form is ready for an independent reviewer without access to the method comparison. Expected packet key `catalogmatch-lenovo-11a22726f2f79717e1c65b32be1386aafda8a405b797004523d62bf8f825e770`. Obtain the original JSON, verify packet and response keys, eligibility, exposure, timing, stopping reason and evidence. Keep unanswered rows distinct from insufficient evidence. No Lenovo predictions, judgments or quality results yet.

## Development review policy and Lenovo comparison (revision 125)

**Amendment before replay, 2026-12-13.** The owner approved [D18](../DECISIONS.md) and [review by evaluation purpose](../EVALUATION.md#review-by-evaluation-purpose). Supersede the independent return and pre-replay reconciliation requirement for the [Lenovo intake](#model-conflict-experiment-intake-revision-124) only in this historical protocol. Preserve its packet, original design, input order, code, field roles and limits. This is exploratory development outside F1-S. No human return is expected. No retrospective claim of blinding.

**Question and stopping rule.** Can the documented field roles change candidate visibility on these seven offers? Check eligibility from the source records. Count exact nonempty title-set agreements, model vetoes and vetoes eligible for the exception across seven by 1,656 pairs. Compare both ordered survivor lists and final lists for every offer, verify A against the original implementation and seal predictions before any identity assessment. Report list lengths, nonempty offers, rows, rows per nonempty offer, overflows, failures and paired changes. Zero denominators are undefined. If neither list changes, no pair judgments are needed to measure the difference. If a list changes, investigate affected rows under D17 v1.1.

**Miss control.** Separately inspect the two original EPA model fields for each complete commercial designation from the quote, retaining the generation suffix. Use whole tokens and keep distinct rows. Check any such controls against source evidence even if both methods are empty. Record AI origin, supporting fields, unknowns and evidence coverage separately. No inferred aliases, new role assignments or claims of catalog-wide recall. Leave absence unresolved without complete negative evidence.

**Observed behavior.** All seven records are eligible under the AI-assisted D15 check. Each is a priced, single-unit monitor with a full part and designation. No exclusions or uncertain eligibility. All seven had a title code. Seven of the 11,592 pairs had identical nonempty title-code sets, covering five offers. The model veto rejected every agreement. Neither of the two predeclared commercial-model rows was among them. The exception applied **zero times**. The two remaining offers had no whole-code agreement and their catalog presence is unresolved.

| Method | Lists 0 / 1 / 2 / 3 | Nonempty | Review rows | Overflows | Failures | Offers hit / AI-supported present |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Frozen A | 7 / 0 / 0 / 0 | 0/7 | 0 | 0 | 0 | 0/4 |
| Role-aware A | 7 / 0 / 0 / 0 | 0/7 | 0 | 0 | 0 | 0/4 |

All survivor lists were already empty before the cap. No hits, offers or rows gained or lost. Both methods returned zero rows in every judgment class and zero lists containing a different variant. Rows per nonempty offer are undefined. Both methods missed all four supported offers. The three unresolved offers had empty lists under both methods. No verified absences, so the corresponding nonempty rate is undefined.

**Targeted AI evidence after replay.** Whole commercial designations in the original EPA names or numbers selected seven control pairs. These coincided with the seven title agreements. The assessor had seen the outputs. The [Texas quote](#model-conflict-experiment-intake-revision-124) and V7 records were checked against manufacturer material under D17 v1.1. Preserve all certifications and distinguish the monitor configuration from regional SKU or warranty equivalence.

- [Lenovo's US price list, page 14](https://static.lenovo.com/b2b/CustomLinks/Mississippi/State%20of%20Mississippi%20EPL%20Price%20List%20-%20May%202020.pdf#page=14) links three offered parts to their complete designations and EPA numbers without an unresolved configuration conflict. For a fourth, the hardware link is explicit but the software package is unverified. [PSREF 544, page 314](https://psref.lenovo.com/syspool/Sys/i_pdf/psref544.pdf#page=314) groups multiple parts. Keep the bundle unresolved.
- Two US-market certifications of one conferencing monitor share the full designation and model number. [PSREF 544, page 306](https://psref.lenovo.com/syspool/Sys/i_pdf/psref544.pdf#page=306) gives a shared configuration for the US part and a regional part. A [Lenovo letter hosted by Citilink, pages 1–3](https://items-certificates.s1.citilink.ru/CSR066998_TS_035178563_2491310838.pdf#page=3) links the latter to the EPA model and commercial name. Both support the named variant.
- For one already supported offer, a [Lenovo environmental sheet](https://static.lenovo.com/ww/docs/regulatory/eco-declaration/2021/pcf-thinkvision-t24i-10.pdf#page=1) confirms the same commercial name for another model number. The US part is explicitly associated with a different sourcing version. Keep this second certification unresolved.

The development ledger records **five same, zero different, two insufficient and 11,585 unassessed**. No human submission. The two insufficient pairs do not imply two unresolved offers. This targeted check cannot estimate catalog-wide recall, certify accuracy or establish the effect of an exception that never applied. Later documentation helped interpret identifiers and was excluded from retrieval. No change to prior evidence or field roles.

**Reproduction and checks.** Python 3.12.4. Rechecked the entire revision 124 manifest, frozen code and data hashes. A reproduced the original implementation on all seven offers. Each compact UTF-8 prediction array in print order (`offer`, `before_limit`, `rows`, final LF) had SHA-256 `4d9ed97ca8a9d021f1d465a64d157b54aea4a1988f343c61345c00b90bcb4f73` before judgment and on readback. The private development ledger has SHA-256 `8d8a9851a8648ca4bce79776253da90c8f164b8a47d4c8115d66a4d973414c3b`. Stored document digests and page locators privately. Inspected rendered tables despite PDF parsing and font warnings. A separate SQLite recount reproduced all 11,592 keys, the control and label totals and empty outputs. All 12 offline monitor tests passed. Checked scoped changes, local links and private ignore status. No paid calls, matching model or F1-S access.

**Decision.** Close the Lenovo reviewer request. The exception depended on the meaning of the EPA number, while useful commercial designations occurred in the name. Next compare A with a review-only list based on exact, suffix-preserving title-code sets. Show structured disagreements as warnings for the operator. Keep ordering and the three-row suppression rule. Replay existing HP, Lenovo, Dell and Best Buy cohorts separately, measuring recoveries, losses, different suggestions, outstanding evidence and overflow. Reuse development judgments and investigate only material gaps. No automatic acceptance or new reviewer round.

## Structured conflicts as review warnings (revision 126)

**Protocol frozen before computation, 2026-12-15.** This retrospective paired development experiment under [D18](../EVALUATION.md#review-by-evaluation-purpose) asks whether a structured disagreement suppresses valuable exact-code candidates. Its removal may also add incorrect suggestions or suppress whole lists through overflow. No automatic decision, new intake, eligibility change, final test, paid inference or tuning.

**Inputs and controls.** Use the original orders, dates, projections and keys for [Best Buy](#best-buy-shortlist-union-revision-119) (280 × 2,111 V6), [Dell](#paired-dell-shortlist-comparison-revision-110) (7 × 1,656 V7), [HP](#frozen-hp-shortlist-comparison-revision-123) (9 × 1,656 V7) and [Lenovo](#development-review-policy-and-lenovo-comparison-revision-125) (7 × 1,656 V7). Verify available SHA-256 values and crosswalks. Replay [A](#prospective-monitor-shortlist-comparison-revision-120) unchanged and check every ordered output against history. Only use projected offer title, manufacturer and model and EPA Model Name and Model Number. No EPA brand, roles, aliases, evidence or known presence in retrieval.

- Use the [revision 86](#fresh-monitor-shortlist-protocol-revision-86) projection, normalization and title extractor. With any offer code require identical nonempty sets of complete extracted tokens, retaining punctuation, digits, suffixes, generations and additional codes. No partial matches, corrections or fallback after a title miss. A vetoes disagreements. D keeps the rows and exposes each disagreement by field with original and compared values. Only two available unequal identifiers in the same namespace count (manufacturer, model, part number).
- Without an offer code both require exact equality of available complete normalized models. In both branches preserve distinct certifications in worksheet order. Return all one to three survivors, otherwise none. No sorting by relevance or grouping. Seal both ordered lists before and after the cap, overflow flags, warnings, implementation and configuration privately with SHA-256 before joining evidence.

**Scoring per source and method.** Use the prior documented D17 v1.1 decisions from revisions 119, 109, 122 and 125 by offer locator and worksheet row. Keep reviewer-only responses and identifier links separate. Presence requires any documented same row anywhere, absence requires every row documented different, otherwise presence is unresolved. Report offers with a returned same row and misses over documented-present offers. Failures count as misses there and separately from length zero. Over all retained offers count lengths 0/1/2/3, nonempty share, lists with any different row, lists with warnings, unresolved presence and failures. Count each offer once per measure. Zero denominators are undefined. No pooled quality rate.

Count presented rows, rows per nonempty list, same, different, insufficient and unassessed pairs separately, and rows per warning field. Measure overflow offers (>3), discarded rows and distinct pre-limit hits suppressed, including potential D recoveries relative to final A. Compare final offer and pair sets in both directions. Count gained, retained and lost hits, new nonempty offers, extra rows and their different, insufficient and unassessed counts. Divide added rows by newly hit offers where positive. Count repeated supported rows beyond one per hit separately as a workload diagnostic. Rows measure review volume only.

**Evidence and decision rule.** After sealing, inspect changed pairs, warnings, losses and consequential overflows against existing evidence, including known misses outside lists. For material gaps use targeted AI-assisted checks of original records and manufacturer sources under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1). Record source keys, fields, links, rationale, provenance, date and policy separately. Report prior and extended results if labels are added. Preserve examined ambiguity as insufficient and untouched pairs as unassessed. Neither counts as an error. Reused, selectively assessed data and exposure to results preclude population recall, precision or final validation claims.

Consider D as a development retrieval baseline if it recovers documented offers, retains all A hits, adds no confirmed different suggestions and costs at most three added rows per recovery in each source with extra work. This exploratory workload bound corresponds to one full review list per gain. Keep D experimental if material unassessed risk, losses or excess work complicate gains. Reject it if it adds work without recovering hits anywhere. Inspect suppressed gains and identifier roles before recommending one next comparison.

### Replay and evidence

Python 3.12.4, standard library, Git base `92f9687` with the unchanged revision 120 and 124 modules. Pass each projected offer and ordered row-to-projection mapping to [review_with_warnings](../../monitor_review_warnings.py). Compare against `compare_shortlists` A and obtain its pre-limit list from revision 124 A with exceptions disabled. No changes to the earlier files or operator demo. The [synthetic controls](../../tests/test_monitor_review_warnings.py) include simultaneous warnings, missing and ambiguous values, suffixes, generations, extra codes, no fallback after a title miss, repeated rows and a cap-induced loss.

The private inference process used only code, configuration and sealed projections. Each compact UTF-8 prediction array (one final LF) records offer, sorted extracted codes, A and D (before_limit, rows, overflow), warnings by worksheet row and frozen B/union/C controls. Hashes were verified before the evidence join.

| Artifact | SHA-256 |
| --- | --- |
| Frozen protocol text | `c61414ef3911ff4748a34131ce673e28a97566f752584a165c0ea2efa4fdb781` |
| D module, LF | `3b33a08707d1c4d8655671fa3aee67842949deb87a1f6714f86365f9f9bb1357` |
| Best Buy predictions | `8d7f6544f300f67711828bd59e97a1fe71495179387b1528295aed5eb0d89bf3` |
| Dell predictions | `abc3019e91ae50175cea70913db5daf6ff5777085f41b1ab006656ecebd78961` |
| HP predictions | `905c7d56904893e10f7bbafe8175a3aa69e677253bdbbc923b2dfdbea41f19c1` |
| Lenovo predictions | `43ae53f29b3ba34dd738f8f3057df514aab9a496be27042e653ca5bca53de482` |
| Prediction manifest including inputs and configuration | `d07df9ff9e935ac4c3888a1cdd0dd9ac4d2ca5c95de9b7ceb2ec485b60b9c4db` |
| Additional AI-assisted judgments | `987166aa6ac8692c30d414f32ca719f150defe2388f943b407e78b814b4da04c` |

**Historical controls.** All 303 ordered A outputs agreed. Best Buy C returned 97 rows on 91 offers and retained 9/9 documented hits. Dell B surfaced 4/5 in seven rows. HP A/B/C were empty on all nine offers despite 14 supported rows for seven. Lenovo had seven title agreements on five offers, five supported rows for four offers and two insufficient. All seven triggered a veto and none qualified for the role exception. Both historical arms missed all four.

**Prior evidence.** The 56 documented pair decisions comprise 14 Best Buy, nine Dell, 26 HP and seven Lenovo rows. Reviewer-only decisions such as the eight Dell negatives and 83 Best Buy nominations remain separate. No verified absences. Additional assessment was needed only for the 11 new Best Buy pairs, six with earlier reviewer nominations and explicit identifier links. All HP and Lenovo changes, including every suppressed row, already had variant decisions. Dell had no changes. The unchanged historical negative and ambiguous suggestions cannot explain an incremental gain.

**Additional evidence, 2026-12-15.** AI-assisted D17 v1.1 review after seeing the lists, with exact SKU, original listing, EPA V6 fields, certification, links, rationale and uncertainty retained privately for each pair. The ten supported cases have a complete commercial designation, manufacturer evidence connecting it to the EPA number and consistent configuration evidence. No explicit extra packages or condition claims. No cross-model aliases. Later documentation was confined to review.

- [BenQ's designation table](https://www.benq.com/content/dam/b2c/ja/support/PDF/pc3r/GL2450HT_RL2455HM.pdf#page=1) and the [EPA product list](https://downloads.energystar.gov/bi/qplist/displays_prod_list.pdf#page=49) connect RL2455HM to a shared number. Its full name, color, panel resolution, inputs and speakers support this entry. The [earlier specification](https://www.displaysquare.com/uploads/productPDFs/89_RL2455HM_DataSheet.pdf#page=1) and [later test criteria](https://www.computeralliance.com.au/24-benq-rl2455hm-led-gaming-monitor-with-speakers/) differ for power consumption. Power alone did not identify a different configuration. The [ViewSonic manual](https://www.bhphotovideo.com/lit_files/95889.pdf#page=7) and [specification](https://www.viewsonic.com/eu/products/sheet/VP2365-LED) support VP2365-LED including the suffix.
- Dell explicitly distinguishes commercial and regulatory models for [S2716DG](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-s2716dg-monitor_user%27s%20guide_en-us.pdf#page=1), [UP2516D and UP2716D](https://dl.dell.com/manuals/all-products/esuprt_electronics/esuprt_display_projector/esuprt_display/dell-up2716d-monitor_User%27s%20Guide_en-us.pdf#page=1) and [SE2716H](https://dl.dell.com/manuals/all-products/esuprt_electronics/esuprt_display_projector/esuprt_display/dell-se2716h-monitor_user%27s%20guide_ru-rs.pdf#page=9). Complete names distinguish models even under shared regulatory numbers. Size, resolution and response modes support the offers.
- The [U2415](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-u2415_User%27s-Guide_en-us.pdf#page=1) and [S2415H](https://dl.dell.com/manuals/all-products/esuprt_electronics/esuprt_display_projector/esuprt_display/dell-s2415h_User%27s%20Guide_es-mx.pdf#page=1) guides establish the suffixes and configurations. Indexed Dell support replies corroborate the [first](https://www.dell.com/community/en/conversations/monitors/u2415-monitors-in-dell-outlet/647f66a8f4ccf8a8de398125) and [second](https://www.dell.com/community/en/conversations/monitors/need-to-know-monitor-model-to-buy-power-cord/647f94daf4ccf8a8de740b25?commentId=647f94eaf4ccf8a8de755f62) part numbers. For [P2214H](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-p2214h_user%27s%20guide_en-us.pdf#page=1) and [UP2715K](https://dl.dell.com/manuals/all-products/esuprt_display_projector/esuprt_display/dell-up2715k-monitor_user%27s%20guide_en-us.pdf#page=1), the exact named panel, size, resolution, brightness and response match Dell's specifications and model mappings. Indexed UPC listings corroborate those names. The two retail codes themselves remain unexplained. No variant-specific difference was evident. Indexed corroboration was secondary and some direct pages did not reproduce the indexed text.
- [Lenovo's X24 support material](https://support.lenovo.com/be/en/solutions/x24a) covers several machine types. The URL and family evidence do not resolve the full US part and EPA suffix. Retain one insufficient judgment.

### Offer and pair results

Best Buy is shown twice with identical predictions. The other three sources have identical prior and extended results. Each hit denominator counts documented-present offers in that evidence version. Unresolved shows total offers followed by those with a list in parentheses. All eight method/source combinations had zero execution failures. The nonempty share over verified absences is undefined throughout.

| Source and evidence | Method | Lengths 0 / 1 / 2 / 3 | Nonempty / all | Hits / present | Misses | Lists with different | Lists with warnings | Unresolved (nonempty) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Best Buy prior | A | 268 / 10 / 2 / 0 | 12/280 (4.29%) | 9/9 (100%) | 0 | 1 | 0 | 271 (3) |
| Best Buy prior | D | 257 / 21 / 2 / 0 | 23/280 (8.21%) | 9/9 (100%) | 0 | 1 | 11 | 271 (14) |
| Best Buy extended | A | 268 / 10 / 2 / 0 | 12/280 (4.29%) | 9/19 (47.37%) | 10 | 1 | 0 | 261 (3) |
| Best Buy extended | D | 257 / 21 / 2 / 0 | 23/280 (8.21%) | 19/19 (100%) | 0 | 1 | 11 | 261 (4) |
| Dell | A | 7 / 0 / 0 / 0 | 0/7 (0%) | 0/5 (0%) | 5 | 0 | 0 | 2 (0) |
| Dell | D | 7 / 0 / 0 / 0 | 0/7 (0%) | 0/5 (0%) | 5 | 0 | 0 | 2 (0) |
| HP | A | 9 / 0 / 0 / 0 | 0/9 (0%) | 0/7 (0%) | 7 | 0 | 0 | 2 (0) |
| HP | D | 3 / 3 / 3 / 0 | 6/9 (66.67%) | 6/7 (85.71%) | 1 | 0 | 6 | 2 (0) |
| Lenovo | A | 7 / 0 / 0 / 0 | 0/7 (0%) | 0/4 (0%) | 4 | 0 | 0 | 3 (0) |
| Lenovo | D | 2 / 3 / 2 / 0 | 5/7 (71.43%) | 4/4 (100%) | 0 | 0 | 5 | 3 (1) |

Pair columns use same / different / insufficient / unassessed. Warning columns use manufacturer / model / part number. Missing EPA manufacturer and part fields preclude those comparisons.

| Source and evidence | Method | Presented | Mean per nonempty | Pair outcomes | Warning rows by field | Overflow offers / discarded rows / hits lost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Best Buy both | A | 14 | 1.167 | 10 / 1 / 3 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Best Buy prior | D | 25 | 1.087 | 10 / 1 / 3 / 11 | 0 / 11 / 0 | 0 / 0 / 0 |
| Best Buy extended | D | 25 | 1.087 | 20 / 1 / 4 / 0 | 0 / 11 / 0 | 0 / 0 / 0 |
| Dell | A and D each | 0 | Undefined | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| HP | A | 0 | Undefined | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| HP | D | 9 | 1.500 | 9 / 0 / 0 / 0 | 0 / 9 / 0 | 1 / 4 / 1 |
| Lenovo | A | 0 | Undefined | 0 / 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Lenovo | D | 7 | 1.400 | 5 / 0 / 2 / 0 | 0 / 7 / 0 | 0 / 0 / 0 |

| D relative to A | Hits gained / lost / retained | Added lists | Added rows | Added pair outcomes | Rows per recovery | Potential recoveries suppressed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Best Buy prior | 0 / 0 / 9 | 11 | 11 | 0 / 0 / 0 / 11 | Undefined | 0 |
| Best Buy extended | 10 / 0 / 9 | 11 | 11 | 10 / 0 / 1 / 0 | 1.10 | 0 |
| Dell | 0 / 0 / 0 | 0 | 0 | 0 / 0 / 0 / 0 | Undefined | 0 |
| HP | 6 / 0 / 0 | 6 | 9 | 9 / 0 / 0 / 0 | 1.50 | 1 |
| Lenovo | 4 / 0 / 0 | 5 | 7 | 5 / 0 / 2 / 0 | 1.75 | 0 |

No A row or list was lost. Each added insufficient pair was on a distinct offer. One Lenovo list has both a supported and an insufficient row. The same historical Best Buy different suggestion remained in both lists through the structured fallback.

### Failure analysis and decision

- **Best Buy.** Only 24/280 offers had title codes. Eleven produced one agreement each. Of 11 conflicts, eight have evidence for distinct identifier systems, two have verified commercial-to-regulatory mappings with opaque retail codes and one remains ambiguous. The ten new positives were selected by D, so the expanded denominator favors D. Even excluding the two opaque-code positives from the evidence would leave eight new supported offers. The other 256 queries used the same fallback. The prior [different variant](#two-row-model-lookups-revision-102) shows why a shared model field cannot safely collapse certifications.
- **HP.** All 13 disagreements before limiting were product numbers versus commercial model fields. All were supported. One further positive carried an extra title code. No documented negative passed. Four E202 certifications had one model number and two full names. Suppression lost the only remaining documented offer, from 7/7 before limiting to 6/7. Three other hits each cost a second supported row.
- **Lenovo.** Six of seven disagreements have evidence connecting the part to the catalog identifier, including the unresolved software bundle. The other row could reflect a distinct sourcing version. The two insufficient outcomes warrant review. One repeated supported certification increased workload. A shared title cannot resolve either sourcing or package differences.
- **Dell.** No title contained an extracted code. The descriptive model cells failed whole-field equality. Four documented offers were reachable through B's whole-token path. The fifth would require resolving a truncated designation. The cap explains none of these five misses.

The exact sets were selective enough for review here. None of the added disagreements was confirmed different. Three additional rows remain ambiguous and could conceal errors. The evidence covers only 25/591,080 Best Buy pairs after extension, 9/11,592 Dell, 26/14,904 HP and 7/11,592 Lenovo under the documented decision rule. Reused certifications, different catalog editions and selected judgments limit transfer. No measured review time or independent final quality estimate.

**Checks.** Verified frozen code and Git blobs where available, source and projection seals, review and prediction manifests. Rebuilt both catalogs from the original workbooks and reproduced intake keys, projected fields and order. The older documentation digests matched their archived versions. An initial audit misclassified other documentation as plan snapshots. A second check treated two undefined historical Dell outcomes as false. Corrected the audit paths and nullable comparison without changing pins or decisions. No original digest was found for the Dell reconciliation or its two historical joins. Checked those against the sealed return, quote keys, certification identifiers, historical targets and published counts and recorded current hashes. Rechecked predictions on readback. A separate SQLite recount from source ledgers verified both evidence versions, key constraints, list, pair, warning, cap and paired totals. All 17 monitor tests and all 56 offline tests passed. Inspected the scoped diff including both new files. Verified 134 local links in the plan and state, whitespace, private ignore coverage and absence of tracked private files. No paid calls, matching model or F1-S access.

**Recommendation.** Use D as the development baseline for manual candidate retrieval. It meets the frozen workload and retention criteria after targeted review. Preserve A for historical comparisons. Keep all warnings visible and require separate variant review. The cap matters for HP alone. The broader gap is field placement in Dell, where a deterministic retrieval path already exists. There is no measured reason here to introduce learned ranking or broader lexical retrieval first.

**One next experiment.** Compare D with D applying the three-item limit to groups of identical normalized full EPA Model Name and Model Number, requiring both fields available. Keep first occurrence order, separate all other rows, expose every original certification and warning inside each group and never infer identity from grouping. Measure recovered hits, mixed outcomes within groups, visible groups and underlying rows on the same cohorts. The four E202 rows make this test possible with existing evidence. It isolates the observed loss cheaply before widening retrieval.

## Grouping before the review limit (revision 127)

**Protocol frozen before computation, 2026-12-15.** This retrospective [D18 comparative development](../EVALUATION.md#review-by-evaluation-purpose) replay tests a known HP E202 overflow. Reuse [revision 126](#structured-conflicts-as-review-warnings-revision-126) unchanged for D, D15 eligibility, projections, dates, source keys and order. Report Best Buy (280 × 2,111 V6), Dell (7 × 1,656 V7), HP (9 × 1,656 V7) and Lenovo (7 × 1,656 V7) separately. Verify SHA-256, reproduce D row for row before and after the limit including warnings, and check its published controls. No new sample, ranking, broader retrieval, automatic decisions, paid calls, matching model or final test.

**Intervention.** G partitions D's pre-limit rows per offer by the ordered pair of full EPA Model Name and Model Number. Apply the existing identifier function independently to both (NFC, casefold, whitespace collapse, intact punctuation and suffixes). Require two available values. Give each other row its own item. Keep first occurrence order and worksheet order within each group. Return all items for one through three, otherwise none. Preserve every certification, locator, original identifier and warning per member. No representative, shared judgment or variant inference. Seal private ordered predictions of both methods before and after limiting, including membership, overflows, warnings, configuration, implementation and input hashes before joining any evidence.

**Evidence.** Use revision 126 extended D17 v1.1 decisions as primary and prior decisions as a sensitivity check, joined only by source, offer key and worksheet row. Presence requires a documented same anywhere in the catalog, absence requires every row documented different, otherwise unresolved. Inspect all changed lists, repeated groups, cap losses, known misses and the historical different control. Check for contradictory variant attributes even where keys agree. Keep insufficient separate from unassessed. Add separate source-backed AI judgments only for material uncovered changes, preserving both original analyses and recording provenance per D18. Prior exposure and selective judgments preclude generalization.

**Measures per source.** Count hits (at least one returned same) and misses over documented-present offers, paired gained, lost and retained hits, and hits suppressed by the cap. Over all retained offers count list lengths 0–3, nonempty lists, overflows, warned lists, lists containing different, unresolved presence and failures (separate from empty, misses if present). Count items and underlying offer-row pairs before and after limiting, discarded rows, added and removed lists and rows, warning rows by field and same / different / insufficient / unassessed rows. For G tabulate group sizes, membership outcomes, mixed assessed labels and any insufficient or unassessed members. Distinguish mixed lists from mixed groups. Divide added rows by newly hit offers. Zero denominators are undefined. Counts measure volume only. Independently recount key aggregates.

**Usefulness.** Consider grouping useful for manual retrieval if it recovers a documented hit somewhere, retains every D hit, row and warning in each source, adds no confirmed different pair and leaves no mixed, unresolved or materially conflicting multi-row group or uncovered new pair. Flag any violation for investigation. Keep D as the default if the revision 126 workload bound of three added certification rows per recovered offer is exceeded in any source with added work, even if G passes the three-item display limit. Fewer items alone cannot establish time savings.

### Replay and checksums

Python 3.12.4, standard library, Git base `92f9687`. With authorized access to the original material, reproduce the four projections and D as in revision 126. Pass the complete result of [review_with_warnings](../../monitor_review_warnings.py) and the same projected catalog to [group_for_review](../../monitor_review_groups.py). Attach the original EPA worksheet fields by row for display only. Each private compact UTF-8 array (one final LF) records offer, key, codes and D/G. Each arm stores before and after arrays of items and an overflow flag. D items are singletons. Each member stores row, projection, warnings, catalog locator and EPA fields. A separate process verified the manifest before joining judgments. No change to frozen methods or the operator demo.

| Artifact | SHA-256 |
| --- | --- |
| Frozen protocol | `5d475c44653dbee1eaf922850daa981809006eb9d026c3af38989a40fa4506f1` |
| Grouping module, LF | `1a0b87845b73ed722397a610109ab8fbb22992b706aaaf52a12e4a3fcf85a200` |
| Best Buy predictions | `975a4630796c5137d33781a83d3e2cca81efe34e63c942f4289922ca3f9d24ec` |
| Dell predictions | `b05056f12cc2fede75a51b453cda3686b02a78d89563a9ee52a76b3d7d95fd3a` |
| HP predictions | `84e4abe84cfe781935dafe657401eaa3eb5c95c7b55766508245142c6150f57a` |
| Lenovo predictions | `03fa52e049eec24bd767340eeb9ad7b1c62883b436075df63b28bc17b0709ace` |
| Prediction manifest including inputs, configuration and code | `ea8d33c2fa24736521918550e3885d4a3026c166bcbc3b41c05454490ed7464d` |
| Prior metrics | `7d23094704d19c494ff7278a5072136c6332e2195e6d0ee0753ce349d9892cd9` |
| Extended metrics | `84f1b916b1b792c70c26c8224d602a765dc9c5903e1838fb70c5c2da2c87a4d4` |

### Paired results

All 303 original offers retained. Extended evidence below. Arrows run from D to G. Counts of gains, losses and retentions compare final hit sets. Unresolved counts show those with a list in parentheses. No execution failures or verified absences. Rates over verified absences are undefined.

| Source | Nonempty / all | Hits / present | Misses | Gained / lost / retained | Unresolved | Overflows | Discarded rows | Hits suppressed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Best Buy | 23/280 → 23/280 | 19/19 → 19/19 | 0 → 0 | 0 / 0 / 19 | 261 (4) | 0 → 0 | 0 → 0 | 0 → 0 |
| Dell | 0/7 → 0/7 | 0/5 → 0/5 | 5 → 5 | 0 / 0 / 0 | 2 (0) | 0 → 0 | 0 → 0 | 0 → 0 |
| HP | 6/9 → 7/9 | 6/7 → 7/7 | 1 → 0 | 1 / 0 / 6 | 2 (0) | 1 → 0 | 4 → 0 | 1 → 0 |
| Lenovo | 5/7 → 5/7 | 4/4 → 4/4 | 0 → 0 | 0 / 0 / 4 | 3 (1) | 0 → 0 | 0 → 0 | 0 → 0 |

Lengths count items. Pair outcomes count displayed rows in same / different / insufficient / unassessed order. All warnings concern the model field. Manufacturer and part number warning counts are zero throughout. Only the Best Buy lists include a confirmed different suggestion, one list in each arm.

| Source | Arm | Lengths 0 / 1 / 2 / 3 | Pre-limit items / rows | Visible items / rows | Pair outcomes | Warned lists / rows |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Best Buy | Both | 257 / 21 / 2 / 0 | 25 / 25 | 25 / 25 | 20 / 1 / 4 / 0 | 11 / 11 |
| Dell | Both | 7 / 0 / 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 |
| HP | D | 3 / 3 / 3 / 0 | 13 / 13 | 9 / 9 | 9 / 0 / 0 / 0 | 6 / 9 |
| HP | G | 2 / 6 / 1 / 0 | 8 / 13 | 8 / 13 | 13 / 0 / 0 / 0 | 7 / 13 |
| Lenovo | D | 2 / 3 / 2 / 0 | 7 / 7 | 7 / 7 | 5 / 0 / 2 / 0 | 5 / 7 |
| Lenovo | G | 2 / 4 / 1 / 0 | 6 / 7 | 6 / 7 | 5 / 0 / 2 / 0 | 5 / 7 |

The prior ledger changes only Best Buy. Each arm hit 9/9 with zero misses, nine retained and zero gained or lost. Of 271 unresolved offers, 14 had lists. The 25 pairs split 10 / 1 / 3 / 11. The extended ledger adds ten positives and one insufficient assessment selected in revision 126. Both versions already cover every changed pair and repeated group. No additional judgments needed. Extended coverage remains 25/591,080 Best Buy, 9/11,592 Dell, 26/14,904 HP and 7/11,592 Lenovo pairs. Reused AI-assisted evidence and the known overflow make this exploratory.

### Group inspection and decision

- **HP.** Three singleton groups and five pairs. The four interleaved E202 certifications retain two distinct full names under one number. The first and third rows form one item, the second and fourth another. Separate existing judgments support all four against the offered 20-inch display, including the LED backlighting description. Every model warning remains visible. This one new list adds four same rows per recovered offer. E230t, P204 and E243 each retain two supported rows in one item. E243 differs in internal spacing. A further documented P224 row with an extra code stays outside both candidate sets.
- **Lenovo.** Five singletons and one supported pair for T24v-10. One T24i-10 list contains same and insufficient judgments in separate groups because the numbers differ. The software bundle remains insufficient in its own singleton. No added rows.
- **Best Buy.** All 25 groups are singletons. The historical color distinction survives because the full names differ despite a shared number. Its list contains different and insufficient judgments. The other two-row list has two supported rows with distinct names. No added rows.
- **Dell.** No groups. All five documented misses precede limiting. Grouping cannot address descriptive model cells.

All six two-row groups contain two same judgments. None has mixed, insufficient or unassessed outcomes. Each preserves distinct certification identifiers and dates. Market lists differ in five groups, all including the US. No material conflict surfaced in the available evidence. The two grouping fields cannot rule out sourcing, configuration, region or package differences. Keep every member individually reviewable. The six insufficient rows under extended evidence are all singletons. No lost lists, rows or warnings. Added rows per recovery are undefined outside HP.

**Decision.** G is useful for surfacing the known overflow in manual review. Keep D as the default development baseline. Four added rows for one recovery exceed the three-row bound, and the group cap imposes no fixed limit on member count. HP presents one fewer item overall while adding four certification checks. No review time, population recall or deployment quality measured.

**Validation.** Checked revision 126 seals including archived documentation, historical inputs, frozen code, catalog fields, keys and ordered D predictions with warnings on all 303 offers. Reproduced all D metrics in both versions. Independently reconstructed membership from frozen D, checked the original decision ledgers and recounted offer, pair, warning, cap, group and paired totals with SQLite. The [four synthetic tests](../../tests/test_monitor_review_groups.py) and all 60 offline tests passed. Checked the scoped diff, whitespace, local links and private file exclusions. No paid calls, matching models or F1-S access.

**One next experiment.** Compare D with a fallback only when the offer title has no extracted code and D has zero pre-limit rows. Reuse [B's whole-token lookup](#epa-model-name-in-dell-model-cell-revision-113) in the offer model cell, preserving D's row cap and exposing conflicts. On the same four cohorts measure additional hits, different and unresolved suggestions, warnings and added rows per recovery. Dell's five misses and B's earlier four recoveries motivate this test.

## Whole-token fallback after an empty model lookup (revision 128)

**Protocol frozen before computation, 2026-12-15.** Retrospective [D18 comparative development](../EVALUATION.md#review-by-evaluation-purpose), motivated by known Dell outcomes and prior exposure to B. Use the same retained offers, dates, eligibility, projections, key order and catalog editions as [revision 127](#grouping-before-the-review-limit-revision-127). Report Best Buy 280 × 2,111 V6, Dell 7 × 1,656 V7, HP 9 × 1,656 V7 and Lenovo 7 × 1,656 V7 separately. Verify source, code and prediction hashes and reproduce [D](#structured-conflicts-as-review-warnings-revision-126) with all warnings and ordered pre-limit and final rows.

**Intervention F.** Start with D. Only if the offer has no extracted title code AND D has zero rows before limiting, try [B](#best-buy-shortlist-union-revision-119). Compare the entire trimmed case-folded EPA Model Name, subject to B's code shape and resolution exclusion, to a whole case-folded whitespace token of the original offer model. Preserve punctuation and suffixes. Use D's per-field disagreement warnings on every candidate from B, including overflows. Keep all certifications in worksheet order for one to three rows, otherwise return none. No fallback on a coded title miss or D overflow. No grouping, ranking, broader input, automatic decisions, paid calls, matching models or final test. Verify against historical B on the triggered branch. Seal both prediction sets including branch, row keys, warnings, overflows, configuration, implementation and inputs with SHA-256 before evidence joins.

**Evidence.** Start with revision 126 extended decisions. Check changed pairs, warnings, overflows, prior positives, known misses and confusing variants. For unassessed additions use separate source-backed AI review under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1), including original offers, certification fields and existing model-specific research. Preserve review origin, date, sources, keys, material evidence, conflicts and rationale. Reviewer nominations and identifier links alone do not decide identity. Require consistent complete identifiers and configuration evidence, preserve uncertainty over unsupported mappings, packages, conditions and suffixes. Report both evidence versions on the same outputs. No propagation across rows. The comparison cannot estimate population recall or precision.

**Counts per source and arm.** Presence requires any documented same anywhere, absence requires every row documented different, otherwise unresolved. Count hits with a returned same and misses over documented-present offers. Count gained, lost, retained and cap-suppressed hits. Over all retained offers count branch triggers, lengths 0–3, nonempty lists, overflows, lists with warnings or different rows, unresolved presence and failures (separate from empty, misses if present). Count rows before and after the cap, discarded rows, row warnings by field, added and removed lists and rows, same / different / insufficient / unassessed rows separately, and offers exposed to each added outcome. Divide added rows by newly hit offers. Zero denominators are undefined. Independently recount key aggregates. No review time inference.

**Decision.** Apply the revision 126 development bound to F. Require a gain, retention of all D hits, rows and warnings, no added confirmed different or unassessed rows, and at most three added rows per recovery in each source with extra work. Inspect unresolved exposure separately before recommending use. Keep the fallback experimental if material ambiguity limits interpretation. Reject expansion if no hits are gained. Preserve D for control comparisons.

### Replay and evidence

Python 3.12.4, standard library, Git base `92f9687`. With authorized access, reproduce the revision 126 projections and call [review_with_model_fallback](../../monitor_model_fallback.py) on the same projected offer and ordered catalog as D. The offer model comes from one original cell. The implementation uses the existing B code predicate. In private compact UTF-8 arrays with one final LF, each offer stores its key, title codes, fallback flag, D and F (ordered rows before and after the cap, warnings and overflow), and original worksheet metadata attached by row for audit only. Sealed before joining evidence. No changes to frozen modules or the operator demo.

| Artifact | SHA-256 |
| --- | --- |
| Protocol, LF | `e75c548b903749b810acc474f8b292932bc76d314cbc3e8c9051bfa1b3bb76f4` |
| F module, LF | `ffec54ba0dcc2d5b0a8d0f0e99f712602effbdb7e80e4f4af005b601ee10c519` |
| Best Buy predictions | `f378a92e96b60cc6f8766ccbbbe0a07b109709d6570bc8f5ab3a0270d6c5da72` |
| Dell predictions | `ee12bb4648205fa6332b8f05695b523ff44485d6387e2cb23ff59baa1201086f` |
| HP predictions | `f1f5d428cd27e0d60dff65c73e76b6b13a826a84a72dec2fba2d96ca2dd04e6b` |
| Lenovo predictions | `c023ec4f342fe622d3dbb0d83943437b7f29e098246d08ff6c70cb09cd336deb` |
| Prediction manifest including inputs, configuration and code | `70978e715b127ecfe0fd84c7344985034962806976fadafa4e236d1b42a3582a` |
| Additional AI-assisted review | `e4815d7158e632efe1e1031661325a6f1572979caf196f41dfd827dc74efd058` |
| Base metrics | `40d2db66fc650ba3ba3718c0efa74bcfb222bfe7b4c9363082393d924ac034da` |
| Extended metrics | `ecbdf2af065bb581074418b5149a9ed9d369e93b0d1f9b7f40b5fa44a1346916` |

**Best Buy review, 2026-12-15.** All 76 additions already had [reviewer nominations](#best-buy-reviewer-return-revision-116), but no D17 decisions. AI reviewed the original SKU, title, description, complete model, EPA certification and [earlier mapping research](#follow-up-on-unresolved-identifiers-revision-118) after seeing predictions. Recorded each decision separately with original identifiers, evidence, locators, limitations and rationale. No explicit extra packages or condition conflicts found. All 76 have full retail model equality with EPA Model Name. That equality is a selection effect.

- Of 50 model-specific links, 49 also had sufficient variant evidence (29 ViewSonic, nine Dell, seven AOC, two BenQ and two ASUS rows). Retain complete suffixes even under a shared regulatory number. Prior mapping sources include mirrored manuals and third-party label photos. Supplemental checks used indexed source material for specific discrepancies. No independent final verification.
- The [VA2349s listing](https://www.bestbuy.com/site/viewsonic-widescreen-23-6-inches-lcd-monitor-1920-x-1080-10001-multi/4787082.p?skuId=4787082) gives 23.6 inches in the title but 23 in specifications for the same SKU and UPC, consistent with [ViewSonic](https://www.viewsonic.com/nz/products/sheet/VA2349s). The [VA2055Sm specification](https://www.viewsonic.com/us/va2055sm-20-1080p-led-monitor-with-vga-dvi-and-enhanced-viewing-comfort.html) supports the same pixel dimensions in reverse order. For [VX2252mh](https://www.viewsonic.com/media/wysiwyg/pdfs/US_MSRP_040124.pdf#page=1) and [E1659FWU](https://images-na.ssl-images-amazon.com/images/G/01/electronics/detail-page/AOC.E1659Fwu.DataSheetrev.pdf#page=3), matching UPC and configuration support identity despite inconsistent viewing angles. No distinct panel option established.
- The [VG2860mhl-4K panel](https://www.viewsonic.com/global/products/sheet/VG2860mhl-4K) is 3840 × 2160. The offer states a 4096 × 2160 maximum. Higher input support remains unverified. Keep insufficient. Another 17 rows have only family evidence and nine lack a specific mapping. All 26 retain insufficient judgments despite exact commercial names. Sixteen of the 27 insufficient rows are ASUS.

### Paired results

All 303 original offers retained. Base uses the revision 126 extended ledger. Only Best Buy changes after review. Triggers count offers entering the fallback, including empty results. Arrows run from D to F. Unresolved counts show those with nonempty lists in parentheses. No failures or verified absences. Rates over verified absences are undefined.

| Source | Triggers / all | Nonempty D → F | Hits / present D → F | Misses D → F | Gained / lost / retained | Unresolved (D → F nonempty) | Added rows per gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Best Buy base | 244/280 | 23 → 95 | 19/19 → 19/19 | 0 → 0 | 0 / 0 / 19 | 261 (4 → 76) | Undefined |
| Best Buy extended | 244/280 | 23 → 95 | 19/65 → 65/65 | 46 → 0 | 46 / 0 / 19 | 215 (4 → 30) | 76/46 = 1.65 |
| Dell | 7/7 | 0 → 5 | 0/5 → 4/5 | 5 → 1 | 4 / 0 / 0 | 2 (0 → 1) | 7/4 = 1.75 |
| HP | 0/9 | 6 → 6 | 6/7 → 6/7 | 1 → 1 | 0 / 0 / 6 | 2 (0 → 0) | Undefined |
| Lenovo | 0/7 | 5 → 5 | 4/4 → 4/4 | 0 → 0 | 0 / 0 / 4 | 3 (1 → 1) | Undefined |

Final pair outcomes use same / different / insufficient / unassessed. All warnings concern the model field. Manufacturer and part number warning counts are zero. Only Best Buy has a list containing a confirmed different row, the same historical list in both arms. No D list, row or warning lost.

| Source | Arm | Lengths 0 / 1 / 2 / 3 | Rows before / after | Pair outcomes | Warned lists / rows | Overflows / rows dropped / hits suppressed |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Best Buy both versions | D | 257 / 21 / 2 / 0 | 25 / 25 | 20 / 1 / 4 / 0 | 11 / 11 | 0 / 0 / 0 |
| Best Buy base | F | 185 / 89 / 6 / 0 | 101 / 101 | 20 / 1 / 4 / 76 | 83 / 87 | 0 / 0 / 0 |
| Best Buy extended | F | 185 / 89 / 6 / 0 | 101 / 101 | 69 / 1 / 31 / 0 | 83 / 87 | 0 / 0 / 0 |
| Dell | D | 7 / 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 |
| Dell | F | 2 / 3 / 2 / 0 | 7 / 7 | 5 / 0 / 2 / 0 | 5 / 7 | 0 / 0 / 0 |
| HP | Both | 3 / 3 / 3 / 0 | 13 / 9 | 9 / 0 / 0 / 0 | 6 / 9 | 1 / 4 / 1 |
| Lenovo | Both | 2 / 3 / 2 / 0 | 7 / 7 | 5 / 0 / 2 / 0 | 5 / 7 | 0 / 0 / 0 |

**Failure analysis.** Best Buy adds 72 lists with 76 warned rows. All were unassessed in the base ledger. After review, 49 supported rows cover 46 offers and 27 insufficient rows cover 26 others. Dell adds five lists with seven warned rows. Five supported rows recover four offers. Both insufficient rows concern U3219Q. The truncated model still misses one documented offer and U3419W remains unresolved, consistent with [revision 113](#epa-model-name-in-dell-model-cell-revision-113). HP E202 still overflows. Neither HP nor Lenovo tests the new retrieval path.

**Decision.** F passes the numerical review-volume and retention bounds. Keep it as an experimental manual retrieval option with D as control. Dell reproduces a known gain. Best Buy adds 26 unresolved lists out of 72 and the 46 newly supported offers were selected by F itself. The 65/65 result cannot establish catalog-wide recall. D17 evidence covers only 101/591,080 Best Buy, 9/11,592 Dell, 26/14,904 HP and 7/11,592 Lenovo pairs. No timing, automated acceptance or generalization claim.

**Checks.** Verified revision 126 and 127 seals against archived documentation, frozen code, input order, offer and certification keys. All 303 ordered D predictions matched and all 251 triggered B results agreed with history. The initial scoring check caught a stale loop variable in aggregate warning counts. Corrected the counters without changing predictions or judgments, then reproduced all base D metrics. Independently reconstructed fallback candidates and recounted both ledgers with SQLite. All [five synthetic checks](../../tests/test_monitor_model_fallback.py) and all 65 offline tests passed. Checked scoped changes, whitespace, local links and private exclusions. No paid calls, matching models or F1-S access.

**One next experiment.** Freeze D and F and compare them on a fresh development cohort from a different source with usable model cells and no extracted title codes. Select by input characteristics before retrieval. Establish presence independently of both outputs, seal the evidence first and report supported gains, unresolved additions and rows per recovery. This tests whether the improvement survives selection independent of F.

## Prospective fallback comparison on fresh offers (revision 129)

**Protocol before sourcing, 2026-12-15.** [D18 comparative development](../EVALUATION.md#review-by-evaluation-purpose). Does [F](#whole-token-fallback-after-an-empty-model-lookup-revision-128) recover independently supported offers beyond [D](#structured-conflicts-as-review-warnings-revision-126) outside the four earlier sources? Freeze both implementations, projections, warnings, worksheet order and 1–3 row limit unchanged. No F1-S, automatic matches, matching models or paid calls.

**Sampling.** Seek the first usable dated public US price schedule from another supplier, starting with ViewSonic (a price sheet was previously cited as corroboration), then other manufacturer lists, procurement schedules or public retail archives. Check origin, terms and dates. Require actual priced standalone monitors, distinct description and usable original model or product-number fields and an independently maintained ENERGY STAR Displays edition covering that period. Prefer a complete archived edition, otherwise document the dated snapshot before selection. Use all US worksheet rows with both qualification and availability by the price date. Preserve duplicates, original keys and fields. No selection by EPA overlap, expected triggers or retrieval. Document rejected sources and fix the chosen table and cutoff before processing.

In source order scan until 12 distinct eligible in-scope offers or end of the monitor table, at most 150 entries. Apply [D15](../EVALUATION.md#offer-eligibility) separately. Keep uncertain eligibility. Report accessories, repeats, missing inputs and nonempty frozen title-code sets as scope or sampling filters. Never strip codes from descriptions. Screen the selected block against earlier development offers by complete designations and plausible aliases. Quarantine known and plausible repeats without replacement. Seal inventory, exclusions, ordered cohort and catalog with SHA-256 before reference work. Stop on unusable data, never resample after seeing outcomes.

**Reference first.** For every retained offer investigate complete models, alternate and regulatory numbers, related variants and possible misses across the catalog using original records, broad formatting-insensitive searches, brand and configuration checks and targeted manufacturer material independently of D and F. Record keyed, dated source-backed AI decisions under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1), including conflicts and rationale. Same anywhere establishes presence, all rows different establishes absence, otherwise unresolved. Keep examined insufficient and untouched pairs separate. Seal the reference before inference. Seal both ordered predictions, activation, pre-limit rows, final rows, overflow, warnings, inputs, code and configuration before joining. Separate any later review.

**Measures and decision.** Count hits and misses per documented-present offer, gains, losses, retention and cap-suppressed hits. Over all retained offers report activation, nonempty lists, lengths 0–3, warning and different lists, unresolved exposure, overflows and failures (distinct from empty and misses if present). Count rows before and after limiting, discards, warning fields, same / different / insufficient / unassessed rows and incremental lists and rows in both directions. Divide extra rows by gains, zero denominators undefined. Independently recount. Require a gain, retention of all D hits, rows and warnings, no added different or unassessed rows and at most three extra rows per gain. Keep F experimental with material unresolved risk. Without gains do not expand use, distinguishing lack of opportunity from observed misses. No population or final quality claims.

**Boundary before extraction.** Skip the [manufacturer sheet](https://www.viewsonic.com/media/wysiwyg/pdfs/US_MSRP_040124.pdf) under [ViewSonic section 4.1](https://www.viewsonic.com/us/terms-of-use). Use the standalone ViewSonic monitor block between software and mounts in the [Coast to Coast Computer Products federal schedule](https://www.gsaadvantage.gov/ref_text/GS35F0508U/0YING5.3U90AT_GS-35F-0508U_GS35F0508U.PDF#page=50), dated May 24, 2023. Discovery exposed four lines and an unrelated EPA example for another model. Project Product Description as title, Manufacturer Name as manufacturer and Mfr Part No as the original model cell. [GSA](https://vsc.gsa.gov/drupal/node/87) allows public browsing and comparison. Use only a bounded private comparison, no assumption of contractor redistribution rights. Direct PDF retrieval failed DNS even on retry and the visual preview failed. Preserve the indexed table text and check a second read. PDF bytes and visual layout remain unverified.

Use the [EPA V8 dataset](https://data.energystar.gov/Active-Specifications/ENERGY-STAR-Certified-Displays/qbg3-d468) ([edition dates](https://www.energystar.gov/products/monitors/partners), [license](https://edg.epa.gov/EPA_Data_License.html), default US public domain for EPA-produced data). Use the [CSV](https://data.energystar.gov/api/views/qbg3-d468/rows.csv?accessType=DOWNLOAD) acquired December 15, 2026, metadata updated December 14 UTC, in record order, US market, Date Available On Market and Date Certified through May 24, 2023 inclusive. This later snapshot may omit retired products or reflect subsequent edits. Project Model Name as title and Model Number as model only.

**Source verification amendment before any catalog comparison or reference search.** Three of the four priced rows have full designations in ALASKA. The remaining one has an earlier sibling with a different suffix and country of origin per the [manufacturer sheet](https://cdn.cnetcontent.com/75/04/75046f67-add5-41f2-9a84-8c12a23cbfff.pdf#page=2). Retain that singleton separately, without replacements. Because original fields cannot be visually verified and there is only one fresh record, seek one additional independent schedule with a directly verifiable original, under the same US rules and limits. Try public procurement price files, prioritizing recent models to reduce historical overlap. Keep the two blocks and decisions separate regardless of results. Screen the second against the first too. Stop with the singleton if no verifiable alternative is available. No retrieval or reference evidence informs this amendment.

**Second boundary before extraction.** The LA County comparison was inaccessible directly and another reseller exhibit carried a confidentiality notice. Use [Clear Winds Technologies' procurement listing](https://www.clearwinds.net/contracts/) for [Acer, October 2025, page 9](https://www.clearwinds.net/wp-content/uploads/2025/11/Acer-MSRP.pdf#page=9). The publisher links the downloadable schedule under 2026 ACCS JPA pricing. Its contract page reserves rights. No public reuse license established, use only for local factual comparison and publish no rows. The sheet has priced products, no transaction evidence. Use the printed month end October 31, 2025 (exact effective day unspecified), same V8 snapshot and date rules. Start at the first monitor after the tablets (UM. parts). Use Product Description verbatim as title, Acer from the listing and the entire SKU as model because it carries commercial designations. Preserve Part Number and UPC for evidence only. No switching fields based on results.

### Intake and prospective reference

Both blocks are US price offers, with different dates and model conventions. All 4 GSA and the first 12 Acer entries (data rows 10–21 on page 9) were eligible under D15. No uncertain eligibility, accessories, duplicates, missing fields, title-code exclusions or replacements within these blocks. The GSA header and rows agreed across two reads of the same index. For Acer, checked the rendered table, UPC check digits and agreement on SKU, part, description and UPC between pypdf 6.9.2 and pdfplumber 0.11.9. The first overlap script called its helper before definition. Fixed the order and completed both screens before building the catalogs.

- Screened designation stems with optional separators, plus Acer parts and UPCs, against the 280 Best Buy offers, Dell 7, HP 11, Lenovo 7, two WDC samples and 16,662 original ALASKA monitor records. Also checked Acer against GSA. GSA had 57 stem occurrences across prior records, including four Best Buy siblings. Quarantined the three full ALASKA repeats. Acer had 13 ALASKA occurrences in one family with incomplete or alternative identifiers. Quarantined that offer. Unknown aliases can escape detection. Retained 1 GSA and 11 Acer. Five Acer offers share one family and four share another.
- Of 3,021 distinct EPA IDs, excluded 137 non-US records, then 2,106 after the GSA cutoff or 715 after the Acer cutoff. No missing market or date. Retained 778 and 2,169 respectively including all display types. Ordered keys are contract and part or PDF page and part, paired with CSV record ordinal (header 1) and EPA ID. Preserve both raw sources where available, indexed GSA cells, all EPA fields and exclusions privately. The live export can change.

**Source-backed AI assessment, December 15, 2026.** Before running either method, searched all retained records for designation stems, parts, regulatory numbers and UPCs as available and inspected similar models, alternate listings and sizes. Reviewed selected pairs individually against the original inputs, EPA metadata and indexed supporting documents. Later evidence was confined to review. EPA describes partner UPCs as incomplete identification aids. Require an explicit variant link and consistent configuration, with no transfer of decisions between certifications. No explicit extra packages or modified coverage on the sampled offers. Condition unknown. No independent human review.

- GSA had no documented presence. Neither the commercial stem nor the shared regulatory number in the [ViewSonic manual](https://static.bhphotovideo.com/lit_files/95879.pdf#page=1) was located. Three nearby models had distinct names and regulatory numbers. Of 778 pairs, 0 same, 3 different, 0 insufficient and 775 unassessed.
- Acer had 2 same, 8 different, 51 insufficient and 23,798 unassessed out of 23,859 pairs. The [AOPEN model sold by Acer](https://store.acer.com/en-us/31-5-aopen-32s1upro-rollable-smart-monitor-32s1upro-kmiru) was checked under both names. The listing brand remains unchanged at inference. The two positives use full offer part and UPC evidence. For [B227Q E3](https://www.shi.ca/product/46605911/Acer-Vero-B227Q-E3bmiprx), nominal and viewable size reconcile, with the [part linked to the UPC](https://www.zoro.com/acer-b-epeat-22in-ag-ips-monitor-umwb7aa301/i/G212431460/). For [B247Y G](https://www.acer.com/us-en/monitors/business/vero-b7/pdp/UM.QB7AA.G01), the exact UPC accompanies an alternate B designation under a V heading and consistent size, resolution, panel and luminance. A second certification with that UPC and one for [B247W E5](https://www.acer.com/ca-en/monitors/business/vero-b7/pdp/UM.FB7AA.501) have unresolved luminance discrepancies. Other partial or wildcard designations lack specific variant links.
- One [B247Y certification](https://www.energystar.gov/productfinder/product/certified-displays/details/2405587/export/pdf/download) lists specific bmiprx and E designations. Its sole listed [UPC maps to the E part](https://www.zoro.com/acer-acer-b247y-ebmiprx-24in-1920x1080-display-umqb7aae01/i/G014883221/) corroborated by [Acer](https://www.acer.com/ca-en/monitors/business/vero-b7/pdp/UM.QB7AA.E01). Judged different for the five distinct full parts covering [C3](https://www.acer.com/ca-en/monitors/business/vero-b7/pdp/UM.QB7AA.302), [D6](https://www.acer.com/us-en/monitors/business/vero-b7/pdp/UM.QB7AA.601), [two](https://www.acer.com/us-en/monitors/business/vero-b7/pdp/UM.QB7AA.G02) [G configurations](https://www.acer.com/us-en/monitors/business/vero-b7/pdp/UM.QB7AA.G01) and [TAA](https://www.acer.com/us-en/monitors/business/vero-b7/pdp/UM.QB7AA.A02). This depends on the named configurations and part evidence. A missing UPC alone cannot exclude family membership.

### Seals and results

Python 3.12.4 at Git base `92f9687`. Verified the revision 128 prediction manifest and LF code hashes including D and F. Call [review_with_warnings](../../monitor_review_warnings.py) and [review_with_model_fallback](../../monitor_model_fallback.py) on identical projections. No label fields, UPCs or additional model data enter retrieval. Deterministic, no seed. Private compact UTF-8 JSON with final LF. Input and reference manifests verified before replay, predictions sealed before joining by offer and certification. No post-prediction labels.

| Artifact | SHA-256 |
| --- | --- |
| Initial protocol (LF, after correcting dash encoding) | `e7e2cd4895a83ac89241cdb0a015fae9a400fd768e2b464fb8d6f056763cfdb2` |
| GSA indexed table excerpt, not PDF | `71937d61d40f8ac5f8899cc4b1caba9bc87f225b77ca2bd178558e7bf3687102` |
| Acer PDF | `593d84f78923651dda8f227bec5eca7dcc9a93b2e7a09300e8d6a6731e25cd94` |
| EPA CSV | `51aed98b71355bdabe170fbd6de5229914a84e728def0cc2bcb847f09aba8082` |
| Ordered offers | `4a3cbaab44e0a73dcca01f338e998244dbf595baa44bc326a7dd63c37bc7fd11` |
| Ordered catalogs | `87f8e3c5c794debd036c6d704302a53a879ddb9c3573842b7d3570306bc3aa78` |
| Intake including boundaries, projections and exclusions | `34b07853e3546eeb2a154fd68b6b802bdfbb83b82dfa221e54396dee405b60e1` |
| Prospective judgments | `bc7dd32ab3541cc5a53d7dc82c3ad1d0261637f0c3ff93ad4ff0053c3e5fdbe2` |
| Reference manifest | `1bb59eef37426c0d3aff402419f3885cde24a76e4eed8848d5015ad8e3a1a52f` |
| D predictions | `3567db9593c5d4b9269391112a8d3461b762af7874cd46def0f727b6cf63941a` |
| F predictions | `60591de340b0d9834fbb221c9f2acf670cd3c8608a5290fc133c4c5416e9dd38` |
| Predictions, configuration and implementation manifest | `6e2e87eb884eb28117fe109f8be0c4806bcb0dd11a66e7db175d62384e5a4782` |
| Metrics | `0f5184315516e030521c63707f967807d41852cf4434716776e71f9dd9a3db3f` |

| Source and method | Hits / present | Misses | Unresolved (nonempty) | Nonempty / all | Lengths 0 / 1 / 2 / 3 | Rows before / after | Same / different / insufficient / unassessed |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |
| GSA D and F each | Undefined (0 present) | 0 | 1 (0) | 0/1 | 1 / 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 / 0 |
| Acer D | 0/2 | 2 | 9 (0) | 0/11 | 11 / 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 / 0 |
| Acer F | 0/2 | 2 | 9 (4) | 5/11 | 6 / 5 / 0 / 0 | 5 / 5 | 0 / 5 / 0 / 0 |

F activated on 1/1 GSA and 11/11 Acer. In each block zero verified absences, gains, losses, retained hits, removed lists or rows, overflows, discarded rows, suppressed hits or failures. Rows per gain and absence rates undefined. No automatic matches. GSA added nothing. Acer added five lists with one row each, all five different and all with a model warning. No other warnings. All D retention checks are vacuous. One supported offer received a wrong row and the other received none.

**Decision.** Reject expanding F. A whole token can be only a family name within a multi-token SKU. All five suggestions point to the same certification. These correlated errors depend on one designation interpretation. Even setting that certification aside leaves zero supported gains. D remains the control. Neither method retrieved the two supported rows, whose commercial names carried extra characters or a different leading designation. The singleton gives no positive opportunity. These are small, selected, partially assessed blocks with a later catalog snapshot. No population precision, recall or timing inference.

**Checks.** Rebuilt both date subsets, checked unique keys, full reference joins, seals and prediction order. Independently reconstructed model and token results and warning values from source fields and recounted pair, list and paired totals with SQLite. All five fallback tests and all 65 offline tests passed. Checked scoped changes, whitespace, local links and private exclusions. No paid calls, matching models or F1-S access.

**One next experiment.** Compare D with a review-only lookup using exact complete UPC membership after an empty D result on another fresh priced cohort with UPCs. Establish the reference from manufacturer part, full designation and configuration evidence with UPCs masked on both sides. Measure gains, conflicting multi-model certifications and review volume separately. The present UPC-assisted judgments cannot independently validate that lookup.

## Prospective UPC fallback with masked evidence (revision 130)

**Protocol before intake, 2026-12-15.** [D18 comparative development](../EVALUATION.md#review-by-evaluation-purpose). Freeze [D](#structured-conflicts-as-review-warnings-revision-126) and test U for manual review only. Use fresh offers from page 10 of the [October 2025 Acer schedule](https://www.clearwinds.net/wp-content/uploads/2025/11/Acer-MSRP.pdf#page=10), beyond the page 9 intake. Reuse [revision 129](#prospective-fallback-comparison-on-fresh-offers-revision-129) source permissions, private handling, field projections, cutoff and ordered US EPA V8 snapshot. This is a same-supplier development comparison. No F1-S, automatic matches, paid calls or matching models.

**Sampling.** In print order take the first priced standalone UM. monitor per distinct first SKU token with a single usable UPC, stopping at 15 such tokens or end of page. Keep original cells and keys. No title-code constraint. Apply D15 separately. Screen historical sources as in revision 129 including both prior inventories, quarantine actual and plausible overlap without replacement. No selection by EPA membership or method output. Record all filters. Seal inputs, masked views, configuration and implementation with SHA-256.

**U.** Preserve D unchanged including warnings, title branch and overflows. Only on zero pre-limit rows, including a coded miss, try the offer UPC against the EPA UPC field. Require exact string membership after trimming each semicolon-separated entry. Accept 12 ASCII digits with valid GTIN-12 check digit, excluding the all-zero placeholder. No padding, conversion, partial matches or reuse of descriptions as codes. Return each matching certification once in source order. Keep identifier warnings. Show one to three rows, suppress longer lists. No ranking or automatic selection.

**Masked evidence first.** Hide UPC fields on both sides, redact barcode strings in auxiliary material and use only masked views during assessment. Before inference, investigate each SKU, part, designation stems, alternate model fields, related configurations and potential misses across the eligible catalog. Use manufacturer evidence where needed. Record source-backed AI judgments under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1) by offer and EPA key. A family link alone cannot establish suffix equivalence. Same anywhere establishes presence, all different establishes absence, otherwise unresolved. Keep examined ambiguity and unassessed pairs separate. Seal the reference before running either arm. Seal both prediction sets including activation, order, warnings and cap before joining. Report any subsequent checks separately. No changes to the prospective labels.

**Measures and decision.** Per arm count hits and misses per documented-present offer. Over all retained offers count activation, length 0–3, nonempty lists, warnings, different and unresolved exposure, failures (separate from empty, misses if present), overflows and suppressed hits. Count pre-limit, discarded and shown rows by outcome, gains, losses, retention, incremental rows, changed lists and extra rows per gain. Separate multiple certifications per offer, multiple distinct UPCs per certification and explicit multiple model designations on returned rows. Inspect conflicts separately from warnings. Zero denominators undefined. Independently recount. Require a supported gain, retention of all D hits, rows and warnings, no added different or unassessed rows and at most three extra rows per gain. Keep U experimental with material uncertainty. No expansion without gains and no final quality claim.

### Intake and evidence

Used the [Clear Winds procurement schedule](https://www.clearwinds.net/contracts/) and [EPA V8 export](https://data.energystar.gov/Active-Specifications/ENERGY-STAR-Certified-Displays/qbg3-d468) preserved on December 15, 2026. See revision 129 for original file hashes, licensing limits and date reconstruction. No new redistribution rights assumed. Of 17 priced eligible products examined in order, one was outside the UM. block and one repeated a first token. No D15 exclusions, uncertain eligibility or unusable offer UPCs. Checked 15 distinct stems, parts and UPCs against the prior Best Buy, DIR, ALASKA and WDC material and both revision 129 inventories. Quarantined V176LB (prior exact identifiers) and V196L (possible sibling overlap). No replacements. Retained 13 offers. Undocumented aliases could remain. The same later snapshot and its survivorship limitations apply. Of 2,169 eligible US records, 1,036 had nonempty UPC fields and 982 had at least one usable code under U.

Checked original order and fields using pypdf 6.9.2, pdfplumber 0.11.9 and a render cropped before the UPC column. One SKU extends past its cell. Kept the embedded NEW text with the SKU and the complete UM. part per the text stream and [Acer line card](https://www.connection.com/media/nphjtgru/acer_commercial_lcd_top_sellers_lineup_card.pdf?la=en#page=1). The card corroborates part and stem only, with suffix spelling differences. Preserved original text privately. Used Product Description, Acer and the entire SKU versus EPA Model Name and Model Number as in revision 129. No earlier labels imported. Earlier development exposed the source and parts of the catalog. Intake code handled barcodes for validation and repeat screening without displaying their values. Removed both UPC fields and raw combined lines from the assessment view, redacted long digit sequences in ancillary fields and supplemental search results. The same AI conducted the masked assessment and replay in sequence. No independent human review.

**Before inference.** Searched designation stems and parts across the masked catalog, including alternate names, wildcards, Acer models and similarly sized displays. Checked indexed manufacturer and reseller sources for plausible mappings, preserving locators, configuration evidence and conflicts per reviewed pair. Of 28,197 pairs, 0 same, 13 different, 11 insufficient and 28,173 unassessed. Presence unresolved for all 13, with no established absences. The [PD163Q dual display](https://store.acer.com/en-us/15-6-acer-pd3-monitor-pd163q-smiuux) differs from the similarly sized PM series. [V206Q](https://www.acer.com/ca-en/monitors/business/v6/pdp/UM.IV6AA.A16) shares a family stem with two entries without an established ABI mapping. No additional decisions after replay.

### Paired results and decision

Python 3.12.4, Git base `92f9687`. Verified the earlier manifest against archived documentation and frozen modules. Call [D](../../monitor_review_warnings.py) and [U](../../monitor_upc_fallback.py) on identical ordered projections, giving U the two separate raw UPC inputs. Use page and part for offers, CSV record ordinal including header and EPA ID for references. Private compact UTF-8 JSON with final LF. Sealed reference first, then both prediction arrays before joining. No automatic actions or operator changes.

| Artifact | SHA-256 |
| --- | --- |
| Protocol, LF | `2208d660e1c45e47b785a5087ca0a6ebec786c701081e7db5e21da0e4328915f` |
| U module, LF | `dd18d47c96946841c8efb5f5edc6a553a5bf17c9714f1dc144f04ffb479ae38b` |
| Ordered offers | `d6070c5e1b7434ad1bf1a462b67cea22507e9e18b815a1c31d75ab2ab70a596b` |
| Ordered EPA rows | `ce19feb117c6fcb7d6192e2973f3ef8ac9cce8626da6eecd0d9653f538aea10f` |
| Masked assessment view | `44816065c63e1972aef28dc66e7fb06c20db449d45996e08929c211a796db72d` |
| Intake, configuration and code manifest | `e9af31ad884f56a8dd87ff7d7fd1d859240681862e1de5332c16338f63c21b3c` |
| Prospective judgments | `47782c3c9e13e902e89809c3ce8bd743d4fbb04fa35e69a7e9151c882101700d` |
| Reference manifest | `2ebdeb0fe22adeadae8857864b7e103992f8e182b39d7529bb7e4fb8dfcaf899` |
| D predictions | `9a426c62a2ea4a0e47d74dc5aa8837645da4be7fe99a095bf0b52b007d324593` |
| U predictions | `5efd037d5773bc5989137e27f8a82ff7b825e84bec02d37c28bd587efc042b59` |
| Prediction manifest | `a0bc2c2aaccee4dafc6171b31d389ff1c4885b0053bd7eded4f35436db0457fd` |
| Metrics | `0493b4802864e9bf97e7e9edc383c4d501bae5350839ae3ebb5a1face69f5523` |

| Method | Nonempty / all | Lengths 0 / 1 / 2 / 3 | Pre-limit / shown | Same / different / insufficient / unassessed | Warned / all |
| --- | ---: | --- | ---: | --- | ---: |
| D | 0/13 | 13 / 0 / 0 / 0 | 0 / 0 | 0 / 0 / 0 / 0 | 0/13 |
| U | 4/13 | 9 / 4 / 0 / 0 | 4 / 4 | 0 / 0 / 4 / 0 | 4/13 |

U activated on 13/13, including two HDR400 title-code misses. Four additional lists and rows, all with model warnings and unresolved presence. No removals, multiple certifications per offer, overflows, discards, suppressed hits, failures or confirmed different suggestions. Zero documented hits, misses, gains, losses and retained hits. With no supported positives, hit and miss rates are undefined. Rows per gain and absence rates are undefined too.

**Changed pairs under the sealed judgments.** One certification lists three codes and two model families. The [EB321HQU C3](https://www.acer.com/us-en/monitors/essential/eb1/pdp/UM.JE1AA.301) stem appears under CB322QU. The offer, manufacturer and EPA give three luminance values and the C3 mapping is unresolved. The other three certifications each list one code. [PM161Q B](https://www.acer.com/us-en/monitors/essential/pm1/pdp/UM.ZP1AA.B01) and [UT242Y](https://www.acer.com/ca-en/monitors/touch/ut2/pdp/UM.QW2AA.001) lack specific suffix evidence and have unresolved luminance differences. [UT272](https://www.acer.com/ca-en/monitors/touch/ut2/pdp/UM.HW2AA.001) has consistent size, resolution and brightness but [Staples](https://www.staples.com/acer-ut272-27-full-hd-ips-75hz-portable-touchscreen-monitor-built-in-speaker-height-adjustable-black-um-hw2aa-001/product_IM1VJ3997) identifies IPS touch for that part while EPA lists TN. No conflict was resolved by the lookup key itself.

**Decision.** Keep D as control and U experimental. U adds four reviews without a demonstrated gain. Zero established opportunities leave retrieval effectiveness unknown. Neither correct nor incorrect variant identity follows from these UPC agreements. No population estimates.

**Validation.** Rebuilt the dated catalog from CSV, verified keys, order, digests and masks, independently checked D's empty branches and reconstructed UPC membership in SQLite. Recounted judgments, changes, shared codes and warnings. All [four synthetic controls](../../tests/test_monitor_upc_fallback.py) and 69 offline tests passed. Checked scoped diffs, local links, whitespace and ignored private files. No paid calls, matching models or F1-S access.

**One next experiment.** Test reference feasibility before another retrieval comparison. For the four unresolved additions, seek manufacturer or certification-body documents linking each full sellable part directly to a certification and reconciling the panel or luminance discrepancy without using barcodes. Count resolved versus still ambiguous cases. Keep this output-selected investigation retrospective and separate from the prospective ledger.

## Acer certification evidence follow-up (revision 131)

**Protocol, 2026-12-19.** Retrospective AI development review under [D17 v1.1 and D18](../EVALUATION.md#monitor-identity-policy-v1), exposed to earlier decisions and selection. Verify the revision 130 manifest and join only the four unresolved U additions over D by prediction keys to masked offers, EPA records and sealed judgments. Exclude barcodes from queries and evidence, redact search returns before inspection. Seek Acer and certification records for full parts, suffixes, alternative configurations and test conditions. Require explicit linkage and reconciled material attributes for `same_variant`, decisive incompatibility for `different_variant`, otherwise `insufficient_evidence`. Report each label and resolved versus open counts over four. Leave all other pairs, methods, actions and prospective results untouched.

**Evidence.** Compared the masked [schedule](https://www.clearwinds.net/wp-content/uploads/2025/11/Acer-MSRP.pdf#page=10) fields with Acer technical sheets and ENERGY STAR records. Searched by part, model, suffix and certification ID, including public UL, TÜV, Intertek and IECEE listings. No matching test report or manufacturer crosswalk surfaced. The [ENERGY STAR display test method](https://www.energystar.gov/sites/default/files/Displays%20Version%208.0%20Program%20Requirements%20Rev.%20Nov-2021.pdf#page=27) records both the measured maximum with controls turned up and the manufacturer's reported maximum. The public maximum field does not distinguish them. Acer's brightness fields do not establish typical versus peak values. All luminances below are in cd/m².

| Page 10 part and model | Frozen EPA record | Retrospective AI judgment and basis |
| --- | --- | --- |
| [UM.JE1AA.301](https://www.acer.com/us-en/monitors/essential/eb1/pdp/UM.JE1AA.301) EB321HQU C3BMIIPX | Row 78, [3557036](https://www.energystar.gov/productfinder/product/certified-displays/details/3557036/export/pdf/download) | `insufficient_evidence`. CB322QU lists EB321HQU as an alternate without C3. Schedule 350, Acer 250, EPA 300. A [UK C part](https://www.acer.com/gb-en/monitors/essential/eb1/pdp/UM.JE1EE.C01) lists 300. That value cannot identify C3 or explain the schedule discrepancy. |
| [UM.ZP1AA.B01](https://www.acer.com/us-en/monitors/essential/pm1/pdp/UM.ZP1AA.B01) PM161Q BBMIUUX | Row 119, [3531194](https://www.energystar.gov/productfinder/product/certified-displays/details/3531194/export/pdf/download) | `insufficient_evidence`. Acer B and schedule give 250. EPA gives 310.6 for PM161Q. Another [PM161Q record](https://www.energystar.gov/productfinder/product/certified-displays/details/3555275/export/pdf) gives 250 with the same size, resolution and IPS technology. Neither number establishes which record covers B. |
| [UM.QW2AA.001](https://www.acer.com/us-en/monitors/touch/ut2/pdp/UM.QW2AA.001) UT242Y BMIPZX | Row 126, [2406930](https://www.energystar.gov/productfinder/product/certified-displays/details/2406930/export/pdf/download) | `insufficient_evidence`. IPS and screen dimensions agree. Acer and schedule give 220 versus EPA 400 for UT242Y_b. No evidence ties the gap to touch glass or a test mode. The [G configuration](https://www.acer.com/my-en/monitors/touch/ut2/pdp/UM.QW2SM.G01) lists 360. A [secondary listing](https://device.report/energystar/4529193) names BMIPZX under a separate ID outside the frozen catalog. Its EPA page could not be verified and it cannot establish this link. |
| [UM.HW2AA.001](https://www.acer.com/ca-en/monitors/touch/ut2/pdp/UM.HW2AA.001) UT272 BMIPZX | Row 128, [3387723](https://www.energystar.gov/productfinder/product/certified-displays/details/3387723) | `insufficient_evidence`. Size, resolution and 360 agree. [Staples](https://www.staples.com/acer-ut272-27-full-hd-ips-75hz-portable-touchscreen-monitor-built-in-speaker-height-adjustable-black-um-hw2aa-001/product_IM1VJ3997) says IPS touch. Acer Canada does not settle panel type. [Acer Malaysia](https://store.acer.com/en-my/acer-monitor-touch-screen-monitors-ut272) confirms IPS for a different regional part. EPA lists TN and no features. The latter does not explicitly exclude touch. No verified separate TN configuration or correction resolves the shared-model conflict. |

**Result.** Resolved 0/4 (0 same, 0 different), still ambiguous 4/4. The certification catalog supplies review leads but cannot independently establish exact sellable identity here. No absence, recall or general quality inference. Keep D as control and U experimental. No new automatic actions or changes to revision 130 metrics.

**Checks.** Verified the supplied revision 130 manifest digest and all entries against the pre-edit state, including judgments, predictions and metrics. Checked 13 unique ordered offer keys, four additions, row ordinals, EPA IDs and masked evidence equality. Reviewed scoped changes, links and private-file exclusion. No F1-S, paid calls or human validation.

**One next step.** Audit whether Acer's regional product sheets can form a part-level reference catalog for the 13 frozen offers. Count unique full-part records with consistent variant evidence, conflicts and gaps before another retrieval experiment. Keep EPA certification as a separate attribute.

## Acer part audit and F4 decision (revision 132)

**Scope.** On 2026-12-19 the owner requested one final source audit and a direction decision. This retrospective [AI-assisted development review](../EVALUATION.md#review-by-evaluation-purpose) used all 13 [revision 130](#prospective-upc-fallback-with-masked-evidence-revision-130) offers in order, with prior findings visible. Compare the [October 2025 schedule, page 10](https://www.clearwinds.net/wp-content/uploads/2025/11/Acer-MSRP.pdf#page=10) against Acer's US technical pages, US store specifications or Canadian pages by the **full part printed on the page**. Check designation, material specifications and explicit qualifiers under [D17 v1.1](../EVALUATION.md#monitor-identity-policy-v1). Keep UPCs and EPA out of the decision. Multiple pages for one part count once.

**Result.** 13 distinct parts located, 11 US technical pages, one US store record and one Canadian primary page. Six consistent records support the offered variant on available evidence. Five conflicts (three offer versus sheet, two within Acer sources) and two evidence gaps remain `insufficient_evidence`. No missing pages and no decisive `different_variant` findings. A missing incidental specification is acceptable. An unverified suffix or explicit qualifier stays open. The table gives schedule values first where applicable.

| Full part and primary source | Finding | Evidence or limitation |
| --- | --- | --- |
| [UM.MD1AA.A01](https://www.acer.com/us-en/monitors/business/dm1/pdp/UM.MD1AA.A01) | consistent | Full designation, size, native contrast and brightness agree. |
| [UM.JE1AA.A01](https://www.acer.com/us-en/monitors/essential/eb1/pdp/UM.JE1AA.A01) | conflict | The offer fits the US sheet. [Acer Canada](https://www.acer.com/ca-en/monitors/essential/eb1/pdp/UM.JE1AA.A01) showed both 60 and 75 Hz for standard refresh across retrieved versions. The offer cannot resolve this. |
| [UM.JE1AA.301](https://www.acer.com/us-en/monitors/essential/eb1/pdp/UM.JE1AA.301) | conflict | Brightness differs, 350 versus 250 cd/m². |
| [UM.HE0AA.H01](https://www.acer.com/us-en/monitors/gaming/nitro-ed0/pdp/UM.HE0AA.H01) | consistent | Full designation, 27-inch size and brightness agree. The sheet omits the offered 100 Hz mode. |
| [UM.HE3AA.H01](https://www.acer.com/us-en/monitors/gaming/nitro-ed3/pdp/UM.HE3AA.H01) | gap | The sheet gives ED273U H and the exact part. It does not confirm the rest of the HBMIIPX suffix. Size, contrast and brightness agree. |
| [UM.JE0AA.301](https://www.acer.com/us-en/monitors/gaming/nitro-ed0/pdp/UM.JE0AA.301) | conflict | Brightness differs, 250 versus 300 cd/m². |
| [UM.SE1AA.S03](https://www.acer.com/us-en/monitors/entertainment/ei1/pdp/UM.SE1AA.S03) | gap | Full designation agrees. The schedule adds NEW. Its meaning and condition coverage are unclear. |
| [UM.SE1AA.S02](https://www.acer.com/us-en/monitors/entertainment/ei1/pdp/UM.SE1AA.S02) | conflict | The heading names EI491CUR, while the model and package name EI491CR S. The latter also appears on S03, which has a different resolution. |
| [UM.ZP3AA.005](https://store.acer.com/en-us/15-6-acer-pd3-monitor-pd163q-smiuux) | consistent | Full designation, diagonal, technical viewing angles and brightness agree. Use the store specifications over generic IPS copy. Contrast types are unclear. |
| [UM.ZP1AA.B01](https://www.acer.com/us-en/monitors/essential/pm1/pdp/UM.ZP1AA.B01) | conflict | Gray-to-gray response differs, 5 versus 4 ms. |
| [UM.QW2AA.001](https://www.acer.com/us-en/monitors/touch/ut2/pdp/UM.QW2AA.001) | consistent | Full designation, diagonal, native contrast and brightness agree. |
| [UM.HW2AA.001](https://www.acer.com/ca-en/monitors/touch/ut2/pdp/UM.HW2AA.001) | consistent | Canadian sheet confirms the full designation, size, resolution, color, response and brightness. Panel technology remains unspecified. |
| [UM.IV6AA.A16](https://www.acer.com/us-en/monitors/business/v6/pdp/UM.IV6AA.A16) | consistent | Full designation, size and brightness agree. [Canadian details](https://www.acer.com/ca-en/monitors/business/v6/pdp/UM.IV6AA.A16) also support the offered resolution and refresh in the indexed version. |

**Limits.** Linked pages are mutable. The indexed Canadian EB321HQ table showed 75 Hz while the opened version showed 60 Hz. No common effective date with the schedule is established. This is a conservative source audit, with no claim of global part uniqueness or independent human verification. Looking up known parts selects the references with the same key a matcher could use. It supplies neither an independent test nor evidence about missing products. The four unresolved EPA links in [revision 131](#acer-certification-evidence-follow-up-revision-131) remain unresolved. The [US](https://www.acer.com/us-en/legal) and [Canadian](https://www.acer.com/ca-en/legal) notices limit use absent a separate agreement. Keep source material private. No commercial or redistribution permission assumed.

**Checks.** Verified all revision 131 manifest entries before edits and both revision 130 offer and masked-view digests. Cross-checked the 13 ordered masked records, unique keys, on-page part numbers, primary URLs and counts. SHA-256 of table keys and findings is `d49f46c7bc965629992a652dda2fa21bf3032e4d62506e81c35003039f9ed770` (UTF-8, one `page10/<part>|<primary URL>|<finding>` per line with final LF). This fingerprints the audit index only. No new matcher run, paid calls or F1-S access.

**F4 decision.** Continue with monitors and simplify. Use the supplied catalog of sellable variants as the application reference. Use Acer sheets as supporting evidence and EPA for certification metadata only. Stop the TV, EPA and individual discrepancy investigations. Retain the [rule and model comparison](#deterministic-title-identifier-baseline-revision-53) as development evidence alongside the [fresh misses](#fresh-challenge-review-reconciliation-revision-55) and [competing variants](#competing-reference-development-results-revision-59). F1–F3 remain incomplete for final quality claims. No approved automatic decision policy, representative supplier sample or verified time saving exists. [Stage 001](001-monitor-workflow.md) replaces further source discovery.
