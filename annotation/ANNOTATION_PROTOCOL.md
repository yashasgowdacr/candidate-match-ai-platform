# Human-Validated Candidate–Job Annotation Protocol

## Expert-owned rubric contract

Before collection, the domain owner must version the target use, covered job families, effective date, and each requirement as `requirement_id`, text, `essential_or_preferred`, evidence rule, and approved recency/level rule. Reviewers may not infer essentiality from a resume. Record one evidence state per requirement: `supported`, `not_supported`, `unknown`, `contradictory`, or `not_applicable`; unknown is not absence. Missing or stale evidence names the requirement and reason. Unless the approved rubric says otherwise, high requires all essential requirements supported and no contradiction; medium permits resolvable gaps; low requires an approved essential mismatch/evidence rule; uncertain is unresolved unknown/contradictory evidence. Never convert unknown to low merely because a resume is silent.

Status: **proposal for domain-owner approval** (2026-11-29). This protocol prepares collection of human judgments; it does not make any existing label ground truth and does not authorize retraining.

## Scope and unit

The annotation unit is one candidate–job pair identified by a stable `pair_id`, `candidate_id`, and `job_id`. Annotators review the supplied candidate and job evidence only. Existing `fit`, LLM probabilities, model predictions, and historical labels are reference metadata at most and must not be shown during independent review.

## Proposed suitability rubric

These thresholds are operational proposals, not project policy. A domain owner must approve or revise them before collection.

- **high**: The candidate appears suitable for the role as written, with no unresolved gap in a stated essential requirement. Evidence should cover the role's core responsibilities and required skills/experience; optional/preferred items alone cannot make a pair low.
- **medium**: Plausible suitability, but one or more material gaps, ambiguities, or evidence limitations remain; the pair merits human follow-up rather than an immediate reject or clear advance.
- **low**: A clear mismatch on one or more essential requirements or responsibilities, or insufficient relevant evidence to support high/medium after applying the approved policy. Reviewers must state which requirement drives the decision.
- **not_annotatable**: The pair is unusable (missing/invalid text, duplicate entity, privacy issue, or policy ambiguity). This is a workflow disposition, not a suitability class.
- **uncertain**: Evidence is genuinely insufficient or contradictory and cannot be resolved from the supplied materials. It requires adjudication or a policy decision; it is not silently mapped to low.

Reviewers must separate evidence from inference, distinguish required from preferred criteria, and record missing information. Do not infer protected characteristics, willingness to relocate, work authorization, health, age, or other personal attributes unless the approved project policy explicitly makes them relevant and lawful.

## Evidence fields

Each review records: decision, confidence, up to five cited evidence snippets or requirement references, matched strengths, material gaps, missing information, and a short rationale. Snippets should be minimal and redact unnecessary names, contact details, addresses, IDs, and other PII.

## Review, disagreement, and adjudication

Every eligible pair receives two independent reviews by different reviewers who do not see each other's decision or rationale. Reviewers must not be the candidate, hiring decision-maker, or a person with a personal/financial interest in the candidate or role. Conflicts are disclosed in the row and conflicted rows are reassigned.

Agreement is computed only after both independent rows are complete. Any different suitability decision, any `uncertain`/`not_annotatable`, or any missing required evidence goes to an adjudicator. The adjudicator reviews the source evidence and both blinded rationales, records the final approved decision, rationale, decision date, and adjudicator ID, and does not edit the original reviews. No majority vote is assumed when only two reviewers disagree.

## Reviewer qualification and calibration

The project owner should approve reviewers with relevant recruiting, hiring-manager, or job-domain expertise. Before production, reviewers complete a small calibration set, discuss disagreements, and obtain sign-off on the rubric. Calibration examples are not included in the final evaluation set. Record reviewer role, qualification basis, training version, and approval status without collecting unnecessary personal data.

## Privacy and provenance

Use pseudonymous candidate/job IDs. Minimize copied text, redact direct identifiers, and store access-controlled source material separately from annotations. Record source URI/path, source checksum, collection date, schema version, rubric version, annotator IDs, and transformations. Never paste raw resumes into reports. Preserve raw datasets and existing model artifacts unchanged.

## Leakage-safe release plan

Freeze a manifest before model work. Split by candidate group and job group, not by pair row: no `candidate_group_id` or normalized candidate text may cross train/validation/test; likewise for job groups. Prefer a strict component-disjoint test set (candidate groups and job groups both unseen). Keep near-duplicate and same-source records in one group. Annotation sampling and adjudication must be completed before labels are exposed to model selection. The current LLM-labelled 747-row artifact remains excluded from authoritative validation.

