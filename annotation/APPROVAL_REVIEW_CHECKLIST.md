# Domain-Owner Approval Review Checklist

## Additional release records

Record the access-control owner, retention/deletion period and verification, audit-log location, backup treatment, incident path, versioned requirement schema and target-use statement, sampling-frame snapshot, proxy method, random seed, deduplication version, replacement-log format, worked boundary examples, and calibration pass criteria. Calibration material is excluded from evaluation.

Status: **proposal pending approval** (2026-11-29). This checklist does not authorize annotation, label collection, retraining, or evaluation.

## Approval record required

- [ ] Named domain owner and role recorded.
- [ ] Approval decision recorded as approved, approved with changes, or rejected.
- [ ] Approval date and effective rubric version recorded.
- [ ] Any exceptions, prohibited inferences, and escalation rules recorded.
- [ ] Privacy/security owner confirms the proposed handling of source evidence.

## Rubric decisions

- [ ] The owner confirms the operational meaning of `high`, `medium`, and `low`.
- [ ] Required versus preferred requirements are defined.
- [ ] The treatment of missing, contradictory, or stale evidence is defined.
- [ ] `uncertain` and `not_annotatable` are retained as workflow dispositions, not silently mapped to `low`.
- [ ] Evidence and rationale requirements are acceptable and PII-minimizing.
- [ ] Prohibited inferences and conflict-of-interest handling are acceptable.

## Pilot release gate

- [ ] Reviewer qualification, independence, calibration, and adjudication roles are approved.
- [ ] Sampling frame and leakage-safe grouping rules are approved.
- [ ] Access controls, pseudonymous IDs, redaction, retention, and source-provenance handling are approved.
- [ ] Agreement metrics and go/no-go thresholds are approved before labels are collected.

Until every required decision above is recorded, the protocol remains a proposal. No real records may be labeled, and the existing 747-row LLM-labeled artifact remains historical/secondary evidence only.
