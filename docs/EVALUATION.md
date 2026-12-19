# Evaluation contract

This is a design constraint, not a claim that evaluation has been implemented. Refine task-specific details in the feasibility plan and record durable changes here.

## Define the target before evaluating
- Write an identity policy for the chosen category: which attributes change the exact sellable variant, which are harmless formatting differences, and which missing fields make a case unresolved.
- Reference pair labels: `same_variant`, `different_variant`, `insufficient_evidence`. Do not force ambiguous labels or drop difficult cases without reporting them.
- System actions: `auto_match` or `review_required` initially. A proposed `no_match` is distinct from insufficient evidence and requires an explicit catalog-absence protocol before automation.
- Similarity scores, schema-valid JSON, and model-written explanations are not evidence of correctness by themselves.

## Offer eligibility

Eligibility is assessed separately from pair identity, using input evidence rather than source labels, model scores or matching outcomes. Exclude a record only when the evidence establishes editorial/review content or a family/platform overview without a specific sellable item or defined bundle. Preserve the raw record and record its locator, exclusion reason, evidence, policy version and assessment origin.

Missing price, description, model code or variant attributes alone is not an exclusion reason. Retain incomplete offers and uncertain eligibility cases; when evidence cannot establish pair identity, use `insufficient_evidence` and route unresolved requests to `review_required`. An eligibility exclusion is neither `different_variant` nor proof of catalog absence, and introduces no `no_match` action.

For custom evaluation, report total input records, eligible records, exclusions by reason and unresolved eligibility counts. Keep uncertain cases in the eligible denominator until resolved; report automatic matches over both eligible requests and all input requests. Excluded records do not enter eligible-request matching metrics, but remain in the audit. Do not silently filter ambiguous offers or reinterpret original benchmark results. Freeze the eligibility policy before final testing; version later changes and do not use them to improve an already observed test result.

## Monitor identity policy v1

Current revision: **v1.1**, approved by the owner on 2026-11-12. This adds the manufacturer-coverage rule below to the original v1 adopted on 2026-11-01; the section anchor is retained for existing references. Historical assessments retain their original policy context.

Adopted 2026-11-01 for the selected feasibility category. The target is an exact monitor catalog variant, not an individual physical unit or a broad model family. Preserve brand, complete manufacturer model/part identifiers including suffixes, size, resolution, refresh rate, panel/touch configuration, color and explicit bundle, quantity and condition qualifiers.

- A matching manufacturer and complete model/part identifier on both sides, with consistent identity-bearing evidence, can support `same_variant`. Formatting-only case/spacing/punctuation differences are harmless; suffix removal and unexplained identifier equivalence are not. Compatibility references do not identify the sold item.
- Do not require every specification to be repeated after the complete model is established. Missing price or an incidental specification is not a contradiction. Condition absent on both sides is recorded as unknown, not assumed new. Ordinary cable inventories do not alone define a separate bundle; explicitly additional accessories, pack quantity, regional configuration or condition must be reconciled.
- An explicit variant/condition/bundle qualifier on one side with unresolved compatibility on the other requires `insufficient_evidence`. A complete part identifier shared by both records can provide configuration evidence, but cannot override explicit contradictory specifications. Preserve ambiguity over unknown retailer/manufacturer codes.
- Distinct complete models or decisive variant attributes support `different_variant`. A shared model with contradictory material specifications, truncated codes or unclear suffix equivalence requires review. Distinguish nominal/viewable size, static/dynamic contrast and with/without-stand measurements. Price alone never decides.
- D15 eligibility remains separate. Source clusters are supervision, never inference evidence. These are reference annotation rules, not automatic-match thresholds. Historical WDC judgments are not retroactively relabeled.

### Manufacturer coverage (v1.1)

Manufacturer warranty and protection descriptions do not alone define a separate monitor variant, including when listed under a bundle field. A missing coverage term on one side does not block a match when the complete monitor identity is established and neither offer explicitly identifies additional or modified coverage. Explicit extensions, separately offered service plans or coverage upgrades are bundle qualifiers and must be reconciled. A separate service SKU is supporting evidence, not a requirement. Conflicting stated coverage terms require review unless the records establish that the difference concerns only non-identity-bearing commercial terms. Preserve stated and missing coverage details; do not infer entitlement equivalence from a variant match.

An explicit additional package on one side with unresolved compatibility on the other requires `insufficient_evidence`. Explicitly incompatible additional packages support `different_variant` for the sold bundle even when the monitor itself matches. Do not infer an extension from a field name alone, or fill in a missing term from the other offer.

The original v1 was fixed before the ALASKA pilot; v1.1 was approved after diagnostic review, before final split/test construction. The interpretation of ordinary cable lists distinguishes a specification inventory from an offered extra bundle. [Pilot evidence and limitations](data-audit.md#alaska-monitor-final-inspection-2026-11-01) constrain its use. Pilot AI labels are not an independent final test set. The coverage amendment is a policy decision, not measured evidence of improved matching quality.

## Review by evaluation purpose

Owner-approved on 2026-12-13 under [D18](DECISIONS.md). Choose the level before inspecting results. These rules cover experimental reference evidence. Operator review, D15 eligibility, D17 identity, split protections and release criteria remain separate.

| Purpose | Evidence and review | What the result supports |
| --- | --- | --- |
| Development diagnostics | Reuse versioned development evidence across iterations. Check deterministic behavior and whether the methods can differ before commissioning labels. AI may investigate concrete failures directly. | Regression checks, workload and failure mechanisms on the observed inputs |
| Comparative development | Fix the question, cohort, methods, controls, denominators and evidence procedure. Use source-backed AI-assisted judgments. Independent human spot checks are optional. | Paired exploratory evidence within the stated coverage and selection limits |
| Final quality validation | Keep the product-disjoint test sealed during development. Require independent human verification of the reference judgments used for final quality claims, blinded to system outputs and prior AI suggestions. Freeze evidence and evaluation rules before scoring. | Only claims supported by the approved test design, coverage and uncertainty |

For development, check changed lists, earlier confirmed equivalents, confusing variants and a control sample of possible misses when relevant. If the changed rule never applies or both outputs are identical, an incremental comparison can stop without exhaustive annotation. Do not equate this with measured correctness. To assess misses, seek evidence independently of returned candidates. Record selection, prior exposure and the unassessed population. Candidate-only judgments cannot estimate catalog-wide recall or prove absence.

Retain stable source keys, policy version, date, origin, source locators, material evidence, conflicts and rationale per reviewed case. Separate original human responses, AI-assisted judgments and later corrections. An unreviewed pair has no label. Use `insufficient_evidence` for examined but unresolved cases. Preserve defensible uncertainty without requesting routine adjudication. Keep judgments out of inference. A matching model cannot be its own sole judge.

For a prospective comparison, freeze the reference before replay. If predictions inform case selection or the assessor has seen outputs, seal predictions before joining evidence and report the analysis as exploratory. Reused development labels and retrospective findings stay outside the final test. An optional audit covers only the cases actually checked.

## Dataset requirements
Record source URL/version, acquisition date, license/terms, permitted local use and redistribution, transformation rules, hashes, category coverage, and label origin. Distinguish benchmark labels, human review, model-assisted suggestions, and generated fixtures.

Public historical data is a useful baseline but may contain label noise or model pretraining contamination. Do not claim to exclude contamination. Do not redistribute data until terms permit it. Store reproducible acquisition instructions when raw redistribution is not permitted.

Approximately 100-150 manually inspected diagnostic examples are an early feasibility target, not enough to certify high precision. Include confusing variants, missing attributes, duplicates, inconsistent formatting, and absent catalog products. Report ambiguous examples and disagreement. A second reviewer is useful; delayed self-review is not equivalent to independent annotation.

## Splits and catalog construction
- Preserve original benchmark splits and task definitions when reporting results under that benchmark's name.
- For a custom end-to-end protocol, separate train, development/calibration, and frozen test products by identity. Record the grouping method.
- A product unseen during training can still have a reference record in the searchable test catalog. State this explicitly; it differs from an absent product.
- Create absent-product cases by removing complete product identities from the reference catalog. Missing annotation is not proof of absence.
- Keep label/cluster IDs out of model features. Use reliable real identifiers as an explicit baseline only when they would be available at inference; avoid circular evaluation when those identifiers generated labels.
- Fit preprocessing and learned components using the permitted training data. Choose prompts, thresholds and hyperparameters on development data, not the test set.
- Do not claim unseen-supplier generalization without a supplier-aware split and sufficient metadata.
- Separate a curated challenge set from a representative sample. Its class balance and error rate must not be presented as expected live traffic performance.

### Development reference selection

Owner-approved on 2026-11-13 for the bounded F1-I development catalog: `capacity-information-hash-v2`. Among eligible original records with established identity and no unresolved material contradiction, maximize nonduplicate cross-host query capacity first, then the number of explicit usable information categories, then the lowest SHA-256 of UTF-8 `f1-catalog-v1|reference|locator`, then locator. Do not synthesize a reference by merging offers.

The ten equally weighted categories are identifier, size, resolution, panel/display technology (including 3D), touch, color, refresh/scan range, condition, bundle/inventory, and coverage. Count each category once, whether found in a title, prose or structured fields; repeated fields do not earn points. Exclude missing values, placeholders and unresolved contradictory evidence. Retain field locators and annotation origin. This is a bounded reviewed completeness measure, not an automatic semantic parser, identity-confidence score or measured quality gain. Missing manufacturer coverage terms remain missing under D17 v1.1; inventory evidence does not itself imply an additional bundle.

The owner confirmed the displayed development memberships and reported no noticed aliases between sections, after exposure to AI proposals. Preserve that scoped assessment separately from the AI findings. It does not certify the individual reference choices, supply unrecorded field rationales or satisfy independent final-test review. The earlier manifest and selection rule remain preserved for audit; no final split or test policy is approved by this change.

## Baselines and experiments
1. Exact identifiers where legitimate, followed by normalization, lexical/fuzzy retrieval and attribute rules.
2. A current LLM over a bounded candidate set, with constrained output and an abstention option.
3. Embedding retrieval and/or a small learned pair scorer if initial failures justify it.
4. Selective LLM usage or LLM attribute extraction, if it addresses observed errors.

For scorer comparisons, use identical candidate sets. Measure retrieval separately and also report end-to-end performance. A benchmark giving the scorer the correct candidate by construction must be labeled as such.

Treat extraction and matching as different components: correct JSON does not establish correct attributes, and correct attributes do not guarantee a correct match. Source evidence should point to actual input text, not an invented rationale.

Only keep an added component if it improves a meaningful trade-off. No requirement to beat every approach on every metric or to fine-tune a model.

## Metrics
| Layer | Measurements |
| --- | --- |
| Retrieval | Recall@k on cases with a catalog match; candidate count and latency |
| Matching | Top-1/end-to-end correctness; pair precision/recall and relevant slices |
| Automation | Wrong automatic matches / all automatic matches; automatic coverage / all eligible requests; review rate |
| Absent products | False automatic match rate on known absent cases; separate from missing evidence |
| Confidence | Reliability/calibration analysis on held-out data if probabilities are exposed; relevance is not identity probability |
| Runtime | End-to-end p50/p95, throughput at stated load, timeouts/failures, queue time when applicable |
| Cost | Total observed cost including failed calls/retries; cost per processed and per correctly resolved offer; review time only if measured |

Always give denominators and sample sizes. Report metrics as undefined when no eligible decisions exist rather than inventing a perfect score. Use product-aware uncertainty estimates when records are correlated. A tiny zero-error sample does not establish 99% precision.

The main comparison is coverage at a specified observed error level, together with cost and runtime. Early diagnostic thresholds are provisional; freeze the release policy before final testing.

## Reproducibility
Each experiment records dataset/split hashes, catalog version, code version (commit if available), dependency/runtime versions, model/provider revision, prompts and schema, configuration/seed, candidate method/k, thresholds, raw predictions where permitted, aggregate/slice metrics, actual cost and limitations. Date provider aliases and acknowledge residual nondeterminism.

Follow the [documentation policy](DOCUMENTATION.md) for reports and artifacts. Version application inference prompts, schemas and evaluation settings; these are required product context, not private coding-chat prompts. Keep raw restricted data and account information out of public reports. Publish permitted aggregates, error analyses and acquisition/reproduction instructions. Local data access requirements must be explicit, without making the public protocol depend on private notes.

Do not use the candidate model as the sole judge of its own answers. Prefer checked labels and deterministic graders for identity tasks. Human corrections should enter a versioned future training/development release, not silently alter a frozen test.

## Software checks versus quality checks
Ordinary tests run offline with clearly labeled fixtures and mocked provider responses. Meaningful cases include variant conflicts, missing data, invalid candidate IDs, parse failures, duplicate records and bounded retries. Later add job recovery, concurrent review and artifact-version mismatch tests when those behaviors exist.

Live model evaluation is an explicit, budgeted command. CI may gate deterministic regressions and a small stable evaluation once its variability is understood. Never hide failed evaluations by lowering thresholds after seeing the test results.
