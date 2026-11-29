# Auxiliary dataset preparation report

Generated: 2026-11-27T18:38:01.031145+00:00

## Decision

The auxiliary dataset is materialized and ready for text representation learning only. It is not merged into the primary `high`/`medium`/`low` target, and its labels are not ground truth for the primary model.

## Verified inventory

- Total rows: **93,733** (80,017 train-source, 13,716 source-test)
- Required columns: `resume, jd, label, source, resume_domain, jd_domain`
- Label counts: `{'No Fit': 68774, 'Potential Fit': 17489, 'Good Fit': 7470}`
- Missingness in required columns: `{'resume': 0, 'jd': 0, 'label': 0, 'source': 0, 'resume_domain': 0, 'jd_domain': 0}`
- Exact duplicate pair rows in train source: **0**
- Train-source unique normalized-resume groups: **642**
- Maximum rows per resume group: **168**
- Resume groups overlapping source train and source test: **476**; source test remains excluded.

## Leakage control and outputs

Normalized whitespace/case text is hashed into `resume_group`; identical normalized resumes cannot cross the deterministic 80/10/10 train/validation/development split. Pair hashes and source-file provenance are retained. Outputs are JSONL under `dataset/processed/auxiliary_merged_resume_job_fit/`; raw Parquet files were read only and SHA-256 recorded.

Split rows: `{'train': 65923, 'validation': 7669, 'development': 6425}`. Split resume groups: `{'train': 529, 'validation': 62, 'development': 51}`. Cross-split group overlap: `{'train_vs_validation': 0, 'development_vs_train': 0, 'development_vs_validation': 0}`.

## Dataset responsibilities

- `resume_posting_pairs`: primary supervised training and untouched held-out evaluation.
- `merged_resume_job_fit`: auxiliary text representation learning only; source labels are provenance metadata, not primary targets.
- `candidate_matching`: retrieval/features only; synthetic/generated matches are not supervised ground truth.
- `role_radar`: analysis/benchmarking only; not supervised ground truth.

## Reproduction

Run `python scripts/prepare_auxiliary.py` from the project root after installing dependencies from `scripts/requirements-auxiliary.txt`.
