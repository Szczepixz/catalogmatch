# Decision register

Updated: 2026-12-28. `Accepted` describes project direction. Installing dependencies and spending money require separate authorization. Update a row when evidence changes it and preserve the history. Add a short dated note for consequential revisions.

| ID | Status | Decision | Reason / reopening condition |
| --- | --- | --- | --- |
| D01 | Accepted | Build CatalogMatch around exact-variant matching to an existing catalog | Explicit correctness criteria; revisit if ground truth is infeasible or product requirements change |
| D02 | Accepted | Start with a 20-30 hour feasibility stage | Avoid building infrastructure around unsuitable data |
| D03 | Accepted | One category and one input contract first | Monitor feasibility selected under D16; no universal import or cross-category claims |
| D04 | Accepted | Compare a strong lexical/rule baseline and a current LLM baseline | New models can invalidate unnecessary custom complexity |
| D05 | Accepted | Retrieval quality and decision quality are separate | Same candidate pool for scorer comparisons; also evaluate end to end |
| D06 | Accepted | Human review is a first-class outcome | No forced match on insufficient evidence |
| D07 | Accepted | Product-disjoint custom evaluation and separate threshold selection | Avoid leakage; preserve original protocols when reporting public benchmarks |
| D08 | Accepted | CPU-first, local experiment before modular application | No GPU purchase or distributed infrastructure assumed |
| D09 | Accepted | Short planning -> implementation -> evidence-based review cycles | Different chats use repository files as the handoff; no hidden chat context |
| D10 | Accepted | Current LLM experiment mandatory; deployment conditional | Model integration must have measured value; a negative result is publishable |
| D11 | Accepted | Use optional FastAPI and Pydantic v2 for the local HTTP boundary | Keep D20 SQLite and domain rules in the standard-library core. Reconsider PostgreSQL for multiple hosts, access isolation or measured write contention. No server or deployment approved. |
| D12 | Deferred | Queues, Redis, MLflow, pgvector/ANN, fine-tuning, images | Add individually when evidence or acceptance criteria justify them |
| D13 | Accepted | Version shared technical context; keep optional personal work in ignored `.local/` | Public instructions, plans and commands must remain usable in a fresh clone without local notes |
| D14 | Accepted | Describe AI assistance honestly and evaluate accepted artifacts | No claim of unaided authorship or human verification based only on model review |
| D15 | Accepted | Exclude confirmed editorial/family records without a sellable item; retain incomplete offers and uncertain eligibility | Separate input eligibility from pair identity; preserve evidence and report exclusions under the [evaluation contract](EVALUATION.md#offer-eligibility). Revisit with concrete input evidence, before final testing |
| D16 | Accepted | Use ALASKA Monitor as the primary feasibility data source; close source discovery | Bounded 30-pair pilot passed the discovery gate. Source labels remain noisy; validate a project subset, quarantine conflicts and preserve WDC history. Reopen only for a concrete downstream blocker, not another generic source search |
| D17 | Accepted | Apply monitor identity policy v1.1 for catalog-variant linkage | Complete model/part evidence can support a positive without every attribute repeated. Manufacturer protection descriptions alone do not define a bundle; explicit additional coverage must be reconciled. Preserve suffixes and explicit variant, bundle and condition uncertainty. See [evaluation contract](EVALUATION.md#monitor-identity-policy-v1) |
| D18 | Accepted | Use [review by evaluation purpose](EVALUATION.md#review-by-evaluation-purpose) | Development can proceed with reusable evidence and targeted AI-assisted checks. Final quality validation requires independent human reference review. |
| D19 | Accepted | Continue with monitors against a supplied catalog of sellable variants. Use manufacturer sheets for corroboration and EPA records for certification metadata only. | The [Acer audit](plans/000-feasibility.md#acer-part-audit-and-f4-decision-revision-132) found every part but left seven cases unresolved. Reopen source selection only for a concrete blocker to evaluating a supplied catalog. |
| D20 | Accepted | Use a separate SQLite store for local monitor batches with both original CSV byte sequences, a processing version and the existing decision schema | [M2.4B](plans/003-fastapi-review-api.md#m24b--recover-a-batch-from-sqlite) must recover without client files or a running process. Keep CLI registers independent. Revisit if the single-owner assumptions change. |
| D21 | Accepted | Keep CPython 3.12, setuptools and offline venv/pip. Use an optional `api` extra, separate `api-test` group and one uv lock for API development | [O03 resolution](plans/003-fastapi-review-api.md#dependencies-and-packaging) isolates the HTTP stack from offline use. Preserve CPython 3.12.4 for historical replay. |

## Open decisions

| ID | Question | Resolution stage |
| --- | --- | --- |
| O02 | How are source conflicts, identity aliases and independent reference annotations resolved for the diagnostic subset and frozen test? | Stage 001 M3 under D17 and D18. Preserve original judgments. |
| O04 | Which LLM/provider/model revision and what authorized spend limit? | Before paid experiments; use current docs and user-provided authorization |
| O05 | What acceptable error/coverage trade-off and review workload? | After initial errors are understood; freeze before final test |
| O06 | Can an actual catalog operator review assumptions/examples? | Optional during feasibility; absence must remain explicit |
| O07 | Which deployment target and operating budget? | Application stage, not a feasibility prerequisite |

## Revision notes
- 2026-12-28 · Owner approved Stage 003 revision 4 for C1 only. D11 covers the HTTP boundary. D21 closes O03 for the local application, including isolated tools, a managed interpreter where needed, the private 0.2.0 wheel and installation checks. Later endpoints and CI changes remain separate.
- 2026-12-28 · The owner accepted the M2.4A design and D20 for the local workflow. Authorization covers M2.4B only. O03 and the broader D11 stack remain open.
- 2026-12-19: D19 closes exploratory source work. D16 remains the basis for reusing ALASKA development evidence. [Stage 001](plans/001-monitor-workflow.md) separates offline policy simulation from operator decisions. Identity rules, splits and release criteria are unchanged.
- 2026-12-13: Owner approved D18. The Lenovo development comparison can proceed without a reviewer export. Historical evidence retains its original provenance. O02 remains open for detailed conflict resolution and final annotation design. No change to D15, D17, F1-S, operator decisions or paid-call authorization.
- 2026-11-12: Owner approved D17 v1.1's manufacturer-coverage rule, including missing-term handling and review of conflicting stated terms. A bundle field alone does not establish additional coverage; explicit extensions remain identity-bearing even without a separate SKU. Applied to D035/D065 in plan revision 17 while preserving original reviews and revision 16 history. Approval establishes policy, not human verification of the records or identical warranty entitlements. D15 and final-test requirements are unchanged.
- 2026-11-01: D16/D17 close O01 for bounded local student-project feasibility. Owner authorized ALASKA inspection and source closure without publisher contact; unresolved underlying-content rights are recorded rather than treated as a new license. This does not authorize raw redistribution, paid services or additional provider processing. The pilot and selection limitations are in the audit; F1 remains unfinished.
- 2026-10-30: Owner authorized adoption of the recommended eligibility rule (D15, policy v1). PW line 5's left record is excluded from future eligible offers; its historical pair judgment and source label remain unchanged. Category-specific identity rules remain open. This is policy approval, not human annotation or broader data-use authorization.
- 2026-10-27: Separated public technical documentation from optional local prompts and personal context. Product scope and evaluation requirements are unchanged.
- 2026-10-27: Starter records the reassessed direction. No model, category, license conclusion, measured result, or installed stack has been established.
