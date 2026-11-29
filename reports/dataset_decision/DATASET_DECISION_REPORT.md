# Candidate–Job Suitability Dataset Decision

**Decision: do not promote any of the four datasets as verified ground-truth supervised data.** Retain the frozen baseline and prior results as historical experiments. No raw data or model artifacts were changed.

## Audit basis

The audit inspected the four raw dataset cards, local files, existing manifests/reports, CSV records, schemas, label fields, and available IDs. Quote-aware CSV parsing was used; physical line counts are not row counts when text contains embedded newlines.

| Dataset | Local evidence | Label provenance | Independent evaluation status | Role decision |
|---|---|---|---|---|
| `resume_posting_pairs` | Main: 16,440 rows, 33 columns, balanced `fit` = high/medium/low. Held-out: 747 logical rows, 33 columns, `fit` = 154/293/300; raw and processed SHA-256 `bdadd840b2ba2fef10157fed9e17c2c35eff79d9112372663b69d0d05075a64f` | Jev LLM judgments (`typesafe/jev-1.13`, q1); not recruiter outcomes | Held-out is source-distinct and was not used by the baseline, but is not human ground truth | Retire as verified primary; preserve as historical/secondary LLM-label experiment only |
| `role_radar` | 2,500 scraped jobs; 640 profiles (438 synthetic, 202 public-resume extracted); 22,465 labeled pairs; 108 `gold_labels` | Phase labels are Gemini/deterministic; 108 “gold” records contain rubric scores/reasoning but no annotator identity, agreement, or observed hiring outcome | No defensible independent ground-truth split demonstrated; candidate/job objects are reused across generated pairs | Use for retrieval/features and exploratory validation; do not train a suitability target |
| `merged_resume_job_fit` | 80,017 train + 13,716 test; fields `resume,jd,label,source,resume_domain,jd_domain` | Mixed public-source, generated cross-pairs, and Qwen2.5-32B labels; local audit found 476 normalized-resume groups overlapping source train/test | Source test is not independent at resume-group level; existing prepared split excludes source test but does not create human ground truth | Auxiliary representation/pretraining only; never primary target or final test |
| `candidate_matching` | 10,000 synthetic resumes, 2,500 synthetic jobs, 2,500 match records / 75,000 implied pairs | Qwen-generated content plus deterministic ≥60% must-have skill-overlap matching | No real-world labels; all data are synthetic and retrieval-oriented | Retrieval/features/benchmark only; not suitability classification ground truth |

## Held-out blocker resolution

The previous discrepancy was a counting error. The held-out CSV has 4,066 physical lines but 747 quote-aware logical records because descriptions contain embedded newlines. Its schema uses `fit`, which the dataset card defines as the high/medium/low label. Raw and processed files are byte-identical. This resolves the artifact-identity issue, but not label validity.

## Overlap and leakage conclusions

- The primary main split has 16,440 unique resume IDs and the existing report records zero cross-split resume-group overlap; it remains a valid historical experiment boundary, not a verified-label benchmark.
- The merged dataset has 476 normalized-resume groups crossing its publisher’s train/test boundary; its test split is not an independent candidate-level evaluation set.
- Role Radar and candidate_matching intentionally reuse profiles/jobs across many pairs or matches; pair uniqueness does not imply independent candidate/job entities.
- No cross-dataset text linkage was promoted to a fact without a common identity key. The available evidence is sufficient to reject the weak alternatives, not to manufacture independence.

## Safest path

Choose neither repair nor replacement for supervised suitability training. Keep `resume_posting_pairs` as a quarantined historical LLM-label corpus and keep the other three in their limited auxiliary roles. Do not train a new “final” model on unverified labels.

Minimal external data needed: a new candidate/job collection with explicit candidate and job IDs, a pre-registered suitability rubric, at least two independent human reviewers (with adjudication/agreement recorded), and a group-disjoint test set collected or frozen before model development. The final test must exclude every candidate/job pair and normalized candidate/job text used in training or tuning.

## Validation performed

- Main CSV: 16,440 logical rows; 33 columns; 5,480 per `fit` class; 16,440 unique resume IDs and pair IDs.
- Held-out CSV: 747 logical rows; 33 columns; `fit` counts high 154, medium 293, low 300; 747 unique resume IDs, job IDs 231, pair IDs 747.
- Held-out raw/processed SHA-256 equality: `True`; hash `bdadd840b2ba2fef10157fed9e17c2c35eff79d9112372663b69d0d05075a64f`.
- Role Radar counts: 2,500 jobs, 640 profiles, 22,465 phase-3 labels, 108 gold-label records.
- Merged counts: 80,017 train and 13,716 test; 476 normalized-resume groups overlap source train/test.
- Candidate Matching counts match its source card: 10,000 resumes, 2,500 jobs, 2,500 match records.

