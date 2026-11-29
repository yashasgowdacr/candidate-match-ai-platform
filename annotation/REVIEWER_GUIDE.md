# Reviewer Guide (Proposal)

## Audit and versioning

Corrections, reassignments, access exceptions, and adjudications append an event with event ID, timestamp, actor role, prior row/version, reason, and new version. Original independent reviews are never overwritten. Freeze the sampling frame, rubric version, assignment method, seed, exclusions, replacements, and checksums before review.

## Before reviewing

Confirm your reviewer ID, qualification, training/rubric version, and conflict-of-interest status. If you have a conflict, mark `conflict_of_interest` and stop; do not label the pair. Work independently and do not search for or infer facts not present in the supplied evidence.

## Review sequence

1. Read the job requirements and separate essential from preferred criteria according to the approved policy.
2. Read the candidate evidence and identify direct matches, gaps, and unknowns.
3. Choose `high`, `medium`, `low`, `uncertain`, or `not_annotatable` using the approved rubric.
4. Record concise evidence references, material gaps, missing information, confidence, and rationale.
5. Save one row per review. Do not view another reviewer’s row.

`high` means the evidence supports suitability for the role as written; it is not a claim that the candidate would be hired. `medium` means plausible but materially unresolved. `low` requires a stated essential mismatch or an approved evidence rule. Use `uncertain` when the evidence cannot support a defensible class. Use `not_annotatable` only for data/workflow defects.

## Quality rules

Do not use existing `fit`, LLM scores, model predictions, or ranking fields as evidence. Do not infer protected characteristics or personal circumstances. Quote only the minimum text needed and redact PII. If a requirement is unclear, identify it as a policy question. Never revise a completed independent review; submit a correction as a new version.

## Adjudication

Only an assigned adjudicator may complete adjudication fields. Read both independent reviews and the source evidence, explain the resolution, and record the final decision. Preserve both original reviews. A final decision is incomplete without an adjudicator ID, decision, rationale, timestamp, and adjudication status.

