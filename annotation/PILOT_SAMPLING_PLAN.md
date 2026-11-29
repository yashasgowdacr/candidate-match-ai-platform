# Controlled Annotation Pilot Sampling Plan

## Reproducibility additions

Before sampling, freeze frame snapshot ID, eligible-frame URI/checksum, eligibility rule, deduplication version, proxy method, source-balance rule, random seed, and sampling software version. Log every rejected replacement and reason. Report metric numerators/denominators, label counts, strata/job-family counts, and 95% intervals with a documented method and seed; treat kappa as prevalence-sensitive and flag unstable subgroups.

Status: **proposal pending domain-owner approval** (2026-11-29). No real pilot batch is authorized or included by this plan.

## Proposed pilot design

- **Unit:** one eligible candidate–job pair, identified by stable `pair_id`, `candidate_id`, and `job_id`.
- **Size:** 60 distinct pairs, reviewed independently by two reviewers (120 independent review rows). Reserve 12 additional pairs only as replacements for records rejected before review; replacements must be drawn using the same rules and logged.
- **Stratification:** 20 pairs from each proposed suitability-proxy stratum: apparent strong match, mixed/partial match, and apparent weak match. These are sampling proxies based only on approved source metadata or a blinded pre-screen—not existing `fit`, LLM probabilities, model predictions, or historical labels. If no defensible proxy exists, sample uniformly and record that limitation.
- **Source balance:** cap any one source collection or repeated template family at 20% of the pilot, subject to the eligible frame. Do not use the existing 747-row LLM-labeled set as ground truth or as a source of strata.
- **Pair-ID grouping:** sample one row per logical pair; deduplicate normalized candidate/job text and source identifiers before selection. Keep all records sharing a candidate group, job group, near-duplicate text, or source entity in the same future split.

## Leakage-safe split reservation

Before any labels are exposed, freeze a manifest containing pair IDs, candidate/job group IDs, source IDs, checksums, and split assignment. Reserve the pilot as a separate annotation set. For later modeling, assign complete candidate groups and job groups—not individual rows—to train, tuning, and evaluation partitions. The authoritative test partition must contain neither candidate nor job groups, near-duplicate text, or source entities seen in training/tuning. Any collision excludes the record or triggers a documented re-sample.

## Reviewer independence

Each eligible pair is assigned to two qualified reviewers with different reviewer IDs. Reviewers see only the redacted candidate/job evidence and rubric version; they do not see one another's rows, existing labels, scores, predictions, or ranking fields. Conflicts of interest cause reassignment. Disagreements, `uncertain`, `not_annotatable`, and incomplete reviews go to a separate adjudicator, who preserves the originals.

## Privacy and provenance controls

Use pseudonymous candidate/job IDs and a separately access-controlled source map. Redact names, emails, phone numbers, addresses, URLs, IDs, and other unnecessary direct identifiers from reviewer views and evidence snippets. Store source URI/path, checksum, collection date, transformation/redaction version, rubric version, batch ID, and split manifest. Do not copy raw resumes into reports, prompts, or annotation exports.

## Proposed agreement metrics

Report pair-level exact agreement for `high`/`medium`/`low`, agreement including `uncertain` and `not_annotatable`, Cohen's kappa for the nominal five-label decision, and weighted kappa for the ordered suitability labels only after an owner-approved treatment of non-ordinal dispositions. Also report missingness, conflict rate, adjudication rate, and agreement by stratum. Do not treat adjudicated labels as independent reviewer agreement.

## Proposed go/no-go criteria

Proceed only if domain-owner approval is recorded; at least 95% of rows are complete; conflict-of-interest rate is 0% among retained rows; pair-level exact agreement is at least 80%; five-label Cohen's kappa is at least 0.60; no stratum has exact agreement below 70%; and every split/provenance/privacy check passes. Otherwise pause, review disagreements and rubric wording, document changes, and repeat a fresh calibration/pilot before scaling. These thresholds are proposals pending approval and are not results.

## Explicit exclusions

This plan does not create real labels, contact reviewers, collect personal data, retrain any model, or run authoritative model evaluation. Raw datasets, the frozen model, historical results, and the 747-row LLM-labeled artifact remain unchanged and are not ground truth.
