# AI Technical Review Report: Annotation Rubric and Pilot Materials

## Revision log and provisional re-score (2026-11-29)

Implemented revisions traceable to the required-revisions section: versioned expert-owned target-use and requirement schema; explicit supported/not-supported/unknown/contradictory evidence states; a written unknown-versus-low rule; append-only audit/versioning requirements; frozen-frame/proxy/seed/replacement sampling records; confidence-interval and prevalence-sensitive metric reporting; and stronger access-control, retention, calibration, and leakage release gates.

**Provisional documentary quality: 8.8/10.** Re-score against the original criteria: operational clarity 1.8/2; workflow completeness 1.8/2; leakage and independence controls 2.0/2; privacy/provenance specification 1.4/1.5; sampling/metrics design 1.4/1.5; validity/fairness evidence 0.4/1. This reflects more operationally testable documentation, not empirical validity. It remains provisional pending genuine recruitment/domain-owner, privacy/security, and legal/fairness review plus empirical pilot evidence. Approval remains `proposal_pending_domain_owner_approval`; no labels, pilot batch, model evaluation, retraining, or source-data changes were authorized.

**Review type:** independent AI-assisted desk review of documents only  
**Review date:** 2026-11-29  
**Verdict:** `AI_REVIEW_CONDITIONALLY_ACCEPTABLE_FOR_EXPERT_REVIEW`  
**Approval status:** unchanged: `proposal_pending_domain_owner_approval`  
**Scope:** `ANNOTATION_PROTOCOL.md`, `REVIEWER_GUIDE.md`, `APPROVAL_REVIEW_CHECKLIST.md`, `PILOT_SAMPLING_PLAN.md`, `manifest.json`, and `reports/dataset_decision/DATASET_DECISION_REPORT.md` plus its manifest.

## Executive conclusion

The proposal is operationally mature enough to take to a real recruitment/job-domain owner and privacy/legal reviewer. It is not approved for annotation, and this review is not domain-owner approval. No real labels, pilot batches, model training, evaluation, or source-data changes were authorized by this review.

The documents provide strong controls for reviewer blinding, dual review, adjudication, provenance, PII minimization, and candidate/job group leakage. The proposed 60-pair pilot and go/no-go metrics are usable as starting proposals, but their adequacy and thresholds must be approved by an actual expert. The documents do not establish that `high`, `medium`, or `low` predict a valid hiring-relevant outcome, nor that any proposed criterion or threshold is legally or operationally appropriate.

## What this desk review can assess

### Strengths

- Status and authority boundaries are explicit; the protocol, checklist, plan, and manifest consistently preserve `proposal_pending_domain_owner_approval`.
- The rubric separates suitability from workflow dispositions (`uncertain`, `not_annotatable`) and requires evidence, gaps, missing information, confidence, and rationale.
- Independent review is concrete: two different reviewers, blinded rows, conflict disclosure, and preservation of original reviews.
- Adjudication is appropriately required for disagreement, uncertainty, unusable records, conflicts, and incomplete reviews; two reviewers are not treated as a majority vote.
- Sampling includes replacement logging, source-balance limits, deduplication, and a future group-disjoint split policy.
- Privacy controls are appropriately specific: pseudonymous IDs, redaction, separate source access, provenance, checksums, and no raw resumes in reports/prompts/exports.
- The dataset-decision report correctly quarantines the existing LLM-labelled and synthetic datasets and identifies candidate/job reuse and split-overlap risks. This is consistent with the annotation plan’s exclusion of the 747-row LLM-labelled artifact as ground truth.
- Proposed metrics distinguish exact agreement, five-label agreement, ordinal weighted agreement, missingness, conflicts, adjudication, and stratum-specific agreement. The plan also correctly says adjudicated labels are not independent reviewer agreement.

### Operational weaknesses and risks

1. **Rubric validity is unproven.** “Suitable for the role as written” is clear enough to operate, but the documents do not define how suitability relates to a defensible target such as qualified-to-screen, interview recommendation, or a measured job outcome.
2. **Essential-versus-preferred classification is deferred.** The reviewer guide asks reviewers to separate them, while the checklist says the owner must define them. Without a versioned policy or structured job-field representation, reviewers may apply inconsistent standards.
3. **The boundary between `low` and `uncertain` remains judgment-heavy.** “Insufficient relevant evidence” can overlap with “genuinely insufficient or contradictory evidence.” This needs worked examples and a missing-evidence policy.
4. **Pilot size and thresholds are proposals, not power or reliability evidence.** Sixty pairs can expose workflow defects, but it cannot by itself demonstrate production validity or stable subgroup performance. The 80% exact-agreement, 0.60 kappa, and 70% per-stratum thresholds need expert approval and uncertainty intervals.
5. **Proxy-stratified sampling may introduce spectrum effects.** “Strong/mixed/weak” pre-screen strata could inflate or distort agreement and class prevalence if the proxy is not independently defined and audited.
6. **Privacy controls need implementation evidence.** The documents specify redaction and access control, but do not identify the system owner, retention period, deletion process, access audit, or incident path.
7. **Fairness and legal risks are not resolved by prohibition alone.** The ban on inferring protected characteristics is useful, but the project still needs an expert assessment of job criteria, disparate impact, accommodations, jurisdiction, and whether suitability prediction is permissible for the intended use.
8. **Reviewer qualification is underspecified.** “Relevant recruiting, hiring-manager, or job-domain expertise” needs an approval rule, minimum qualification evidence, and a process for conflicts between recruiting and technical reviewers.
9. **The sampling plan says “approved source metadata or a blinded pre-screen” without specifying the pre-screen protocol.** That choice should be fixed before sampling and recorded in the manifest.

## What requires an actual recruitment/domain expert

The following cannot be approved from these files or by this AI review:

- Whether the high/medium/low definitions represent valid hiring or screening suitability for the target roles.
- Which requirements are genuinely essential, preferred, outdated, or unlawful to use.
- Whether missing evidence should lower suitability, remain unknown, or trigger a follow-up workflow.
- Whether the pilot size, strata, agreement thresholds, and intended use are adequate.
- Job-family-specific interpretation, accommodations, work authorization, location, and other policy-sensitive criteria.
- Legal, fairness, discrimination, privacy, security, retention, and employment-use implications in the applicable jurisdictions.
- The identity and authority of the domain owner, privacy/security owner, adjudicator, and approving project owner.

## Required revisions before expert sign-off

1. Add an expert-owned rubric version with a target-use statement, job-family scope, explicit essential/preferred schema, worked examples, and a written `low` versus `uncertain` rule.
2. Define a missing/stale/contradictory evidence policy and require reviewers to identify the affected requirement.
3. Pre-register the sampling-frame source, blinded pre-screen method (if used), class/stratum definitions, eligibility exclusions, and replacement procedure in the manifest.
4. Add pilot reporting requirements for count and confidence interval by label, stratum, job family, reviewer pair, missingness, conflict rate, adjudication rate, and disagreement type. Do not over-interpret kappa when prevalence is extreme.
5. Obtain documented recruitment/domain, privacy/security, and legal/fairness review; record named roles and decisions in the real approval record. Do not create those records through this AI review.
6. Specify access-control owner, retention/deletion period, audit logging, source-map handling, and incident escalation before any real candidate evidence is exposed.
7. Define reviewer qualification, calibration pass criteria, retraining/versioning, and how reviewer drift will be monitored.
8. Add a final pre-release check that no candidate/job group, normalized text, source entity, or reviewer-visible prediction crosses a future evaluation boundary.

## Transparent quality rating

**Documentary quality: 7.5/10 (conditionally strong, not empirically validated).**

Scoring rubric: operational clarity 1.5/2; workflow completeness 1.5/2; leakage and independence controls 2.0/2; privacy/provenance specification 1.25/1.5; sampling/metrics design 1.25/1.5; validity/fairness evidence 0/1. The zero is intentional: the documents do not contain empirical or expert evidence establishing target validity or legal/fairness acceptability. This score rates the documentation and controls, not model accuracy, label correctness, or hiring outcomes.

## Files and checks

Added `annotation/AI_TECHNICAL_REVIEW_REPORT.md`.

Updated `annotation/manifest.json` only with an `ai_technical_review` metadata object; the existing approval status and all protection flags remain unchanged. No raw dataset, frozen model, historical result, label file, or pilot batch was modified or created.

Checks performed after changes:

- Parsed the updated JSON successfully.
- Confirmed `status` remains `proposal_pending_domain_owner_approval`.
- Confirmed `authoritative_labels_collected` remains `false`.
- Confirmed `existing_llm_labels_are_ground_truth` remains `false`.
- Confirmed `model_retraining_performed` remains `false`.
- Confirmed dataset-decision report and manifest still state no verified ground-truth replacement and no training authorization.
