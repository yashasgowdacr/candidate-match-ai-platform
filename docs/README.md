# CandidateMatch AI: build and methodology guide

This document is the evidence-based technical guide for the CandidateMatch AI academic project. It describes the implementation and experiment records that are present in this repository as of 2026-11-29. It does not claim that the model is a validated hiring instrument or that deployment is complete.

## 1. Goal and scope

CandidateMatch AI is an experimental candidate–job suitability prediction system. Given candidate evidence and a job description, it returns one of three historical labels—`high`, `medium`, or `low`—with class probabilities. The current application is decision support only. The labels are not observed hiring outcomes, the system has not been validated for hiring, and every result requires qualified human review.

The repository contains:

- a React/TypeScript/Vite review interface;
- a Spring Boot adapter exposing the application-facing API;
- a Python HTTP service that loads the serialized scikit-learn pipeline;
- training, comparison, optimization, inspection, and verification scripts;
- dataset provenance and methodology reports.

The repository does not contain a completed production deployment. Authentication, authorization, rate limiting, audit controls, privacy/legal review, fairness evaluation, and real-world validation remain deployment requirements, not completed implementation claims.

## 2. Datasets and their roles

The project audit identified exactly four dataset families. The checkout contains reports and references to raw/processed paths, but the raw dataset directory and original dataset-card URLs are not present in this checkout. Therefore publisher names and source URLs are recorded as **unavailable in the repository** rather than guessed.

| Dataset | Publisher/source URL in this repository | Evidence-backed size | Role | Limitations |
|---|---|---:|---|---|
| `resume_posting_pairs` | Unavailable in checkout. Local evidence identifies Jev (`typesafe/jev-1.13`, q1) as the label-generating model, not a publisher URL. | Main: 16,440 rows, 33 columns; held-out: 747 logical rows, 33 columns. Main labels are balanced: 5,480 each. Held-out labels: 154 high, 293 medium, 300 low. | Primary historical supervised experiment; main rows were split for training/validation/development, and the 747-row file was kept untouched. | Labels are LLM judgments, not recruiter outcomes or human ground truth. The dataset is retained as a historical/secondary experiment and is not promoted as verified ground truth. |
| `role_radar` | Unavailable in checkout. | 2,500 scraped jobs; 640 profiles (438 synthetic and 202 public-resume extracted); 22,465 phase-3 labeled pairs; 108 `gold_labels` records. | Retrieval/features, analysis, and exploratory benchmarking. | Phase labels are Gemini/deterministic; the 108 “gold” records have no demonstrated annotator identity, agreement, or observed hiring outcome. Profiles/jobs are reused across generated pairs. |
| `merged_resume_job_fit` | Unavailable in checkout. | 80,017 source-train rows + 13,716 source-test rows; 93,733 total inventoried rows. | Auxiliary text representation/pretraining preparation only; source labels are provenance metadata. | Mixed public, generated cross-pair, and Qwen2.5-32B labels. 476 normalized-resume groups overlap source train/test, so the publisher test split is not candidate-independent. Its labels are never mapped to the primary target. |
| `candidate_matching` | Unavailable in checkout. | 10,000 synthetic resumes, 2,500 synthetic jobs, and 2,500 match records (75,000 implied pairs in the source-card description). | Retrieval, feature exploration, and benchmark material. | Content is synthetic/generated and matching is deterministic from at least 60% must-have-skill overlap; it is not suitability ground truth. |

The detailed decision record is [`DATASET_DECISION_REPORT.md`](../reports/dataset_decision/DATASET_DECISION_REPORT.md). Its conclusion is to keep the four datasets in these limited roles and not promote any of them to verified ground-truth supervised data.

## 3. Acquisition and preparation

The repository records local raw paths under `dataset/raw/` and prepared JSONL paths under `dataset/processed/`, but those data directories are not included in this checkout. The documented preparation flow is therefore reproducible only when the externally obtained data are restored to the expected paths.

The preparation evidence establishes the following:

1. `resume_posting_pairs` was parsed as quote-aware CSV. The held-out file has 4,066 physical lines but 747 logical records because text contains embedded newlines. Raw and processed held-out bytes were identical, with SHA-256 `bdadd840b2ba2fef10157fed9e17c2c35eff79d9112372663b69d0d05075a64f`.
2. Primary records contain normalized resume/job text fields, labels, identifiers, and split metadata. The model input is the normalized resume text followed by the literal separator `[JOB]` and normalized job text.
3. The auxiliary Parquet corpus was read without changing raw files. Prepared records retain source-file provenance, source split, pair hashes, and a normalized-resume group hash. Its source-test rows remain excluded from auxiliary train/validation/development preparation.
4. The inspection process records exact within-file duplicate checks and missingness where the file format could be read. It does not infer cross-dataset identity from filenames.

The scripts that document these operations are `scripts/inspect_datasets.py`, `scripts/prepare_auxiliary.py`, `scripts/prepare_synthetic_pilot.py`, and `scripts/validate_annotations.py`.

## 4. Preprocessing and feature construction

The primary model receives one string per pair:

```text
resume_text_norm + " [JOB] " + job_text_norm
```

The frozen pipeline is:

```text
TfidfVectorizer(
    lowercase=False,
    ngram_range=(1, 2),
    min_df=2,
    max_features=50000,
    sublinear_tf=True,
)
→ LogisticRegression(max_iter=300, C=2.0, class_weight=None, random_state=42)
```

The vectorizer is fitted only on primary training rows. Validation and development rows use `transform`, never `fit_transform`. The serialized scikit-learn `Pipeline` preserves the learned vocabulary, IDF, normalization behavior, class ordering, and classifier together; Java must not reimplement this preprocessing.

No additional stemming, stop-word removal, embedding model, or hand-built skill feature is evidenced in the baseline script. The auxiliary datasets were not used as supervised targets for the primary classifier.

## 5. Splits, leakage controls, and duplicates

The primary dataset has 13,152 training rows, 1,644 validation rows, and 1,644 development rows. The 747-row held-out file was not read, inspected, tuned on, or evaluated by the comparison, baseline, optimization, or final-selection workflow.

The verification report records:

- 16,440 primary rows and balanced labels;
- zero exact duplicate primary records;
- zero cross-split normalized-resume-group overlap in the primary prepared data;
- numeric-field finiteness and required-field checks;
- auxiliary prepared split sizes of 65,923 train, 7,669 validation, and 6,425 development rows;
- zero cross-split auxiliary normalized-resume-group overlap;
- source train/source-test overlap of 476 normalized-resume groups in the auxiliary publisher data, which is why source-test is excluded rather than treated as independent evaluation.

These controls reduce record and normalized-resume leakage inside the documented experiment. They do not make generated or LLM labels valid ground truth, and pair-level separation alone cannot prove candidate/job component independence when source objects are reused.

## 6. Model selection and why TF-IDF + Logistic Regression

The comparison script fit a shared train-only TF-IDF representation and compared four model families. Validation macro-F1 was the ranking metric; development was a post-selection confirmation check.

| Model family | Selected configuration | Validation macro-F1 | Development macro-F1 | Validation accuracy |
|---|---|---:|---:|---:|
| Logistic Regression | default; `C=2.0`, `max_iter=300` | 0.6708 | 0.6760 | 0.6734 |
| Decision Tree | `max_depth=20`, `min_samples_leaf=2` | 0.4926 | 0.4945 | 0.4957 |
| Random Forest | 50 trees, `min_samples_leaf=2` | 0.6070 | 0.5788 | 0.6125 |
| XGBoost | depth 4 configuration | 0.5459 | 0.5638 | 0.5614 |

Logistic Regression was selected because it was the strongest measured comparison model on validation macro-F1 and development macro-F1, while operating naturally on sparse high-dimensional TF-IDF features. The tree-based alternatives were materially weaker on the same representation; they do not receive a claim of being intrinsically unsuitable in all settings, only that these recorded configurations underperformed here.

The separate optimization search ran 14 experiments, three of which failed. Its best validation configuration was word 1–2 grams, `min_df=3`, `sublinear_tf=true`, `C=2.0`, L2 penalty, and `lbfgs`, with validation macro-F1 0.6746. However, its single development confirmation was 0.6730 versus 0.6760 for the baseline. Under the pre-recorded selection rule, the small validation gain did not establish improved generalization, so the simpler baseline was frozen.

## 7. Frozen artifact and inference loading

The locked configuration is [`frozen_model_config.json`](../models/final/frozen_model_config.json), pointing to:

```text
models/final/primary_tfidf_logreg_frozen_baseline.joblib
```

The current checkout contains the configuration record but does **not** contain that external `.joblib` artifact. This is why readiness and inference cannot succeed from a clean checkout until the artifact is restored at that path or `MODEL_PATH` is set to a valid copy. The Python service fails closed with `/ready` returning HTTP 503 and prediction requests returning an “inference unavailable” response when the artifact is absent.

At startup or first request, `integration/python-inference/app.py` loads the artifact with `joblib.load`, verifies that it has `predict` and `predict_proba`, and then calls the frozen pipeline on the combined candidate/job string. It returns the classifier label, probabilities keyed by the serialized classifier classes, `experimental: true`, `validatedForHiring: false`, `humanReviewRequired: true`, and the artifact filename.

## 8. End-to-end workflow

```text
React UI (:5173)
  POST /v1/predictions {candidateText, jobText}
        ↓
Spring Boot adapter (:8090)
  validates non-blank fields and forwards request
        ↓
Python inference (:8091)
  loads frozen joblib pipeline and predicts
        ↓
Spring Boot response → React result/error state
```

The frontend base URL is controlled by `VITE_API_BASE_URL`. The adapter uses `ML_INFERENCE_BASE_URL`, defaulting to `http://127.0.0.1:8091`. The Python service uses `MODEL_PATH`, `PORT`, `HOST`, and `MAX_TEXT_LENGTH`.

### API contract

Request:

```json
{
  "candidateText": "Java Spring Boot REST testing",
  "jobText": "Java backend engineer"
}
```

Successful response shape:

```json
{
  "label": "medium",
  "probabilities": {"high": 0.2, "low": 0.3, "medium": 0.5},
  "experimental": true,
  "validatedForHiring": false,
  "humanReviewRequired": true,
  "modelArtifact": "primary_tfidf_logreg_frozen_baseline.joblib"
}
```

The numeric values above are illustrative shape only; the repository does not provide a verified prediction for that example. Empty or invalid text is rejected with HTTP 400. Missing model/readiness or upstream failures surface as HTTP 503. Health endpoints are `GET /health` on Python and `GET /v1/predictions/health` on Spring; Python readiness is `GET /ready`.

## 9. Local prerequisites and commands

Prerequisites evidenced by the repository are Python with the packages in `scripts/requirements-modeling.txt` and `scripts/requirements-auxiliary.txt`, Node/npm for the frontend, and Java 17 plus Maven for the Spring module. The exact package versions are defined by those requirement files and `frontend/package-lock.json`; use them rather than inventing versions.

From the repository root:

```powershell
# Python modeling environment
python -m pip install -r scripts/requirements-modeling.txt

# Optional auxiliary preparation dependencies
python -m pip install -r scripts/requirements-auxiliary.txt

# Reproduce documented model reports when the prepared data and dependencies exist
python scripts/inspect_datasets.py
python scripts/prepare_auxiliary.py
python scripts/train_baseline.py
python scripts/train_model_comparison.py
python scripts/optimize_logreg_tfidf.py
python scripts/error_analysis_and_selection.py
python scripts/verify_pretraining.py

# Start Python inference (requires the external frozen artifact)
$env:MODEL_PATH = "$PWD\models\final\primary_tfidf_logreg_frozen_baseline.joblib"
python integration/python-inference/app.py
```

In another terminal:

```powershell
# Start the Spring adapter on its configured port
cd integration\spring-boot-adapter
mvn.cmd spring-boot:run
```

In another terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Frontend verification commands are `npm run typecheck`, `npm test`, and `npm run build`. Python inference tests are run from `integration/python-inference` with `python -m unittest`; the synthetic prediction-contract test requires a compatible model artifact. Spring tests and packaging are run from `integration/spring-boot-adapter` with `mvn.cmd test` and `mvn.cmd package`.

The repository also provides the documented E2E launcher:

```powershell
powershell -ExecutionPolicy Bypass -File integration/e2e.ps1
```

It reserves free loopback ports unless `-PythonPort` and `-JavaPort` are provided, polls readiness, and writes logs under `integration/e2e-logs/` or a supplied `-LogDirectory`.

## 10. Ports and health checks

| Component | Default | Check |
|---|---:|---|
| Vite frontend | 5173 (Vite default; not hard-coded by this repository) | Open the dev-server URL printed by Vite |
| Spring Boot adapter | 8090 in the application integration contract | `GET http://127.0.0.1:8090/v1/predictions/health` |
| Python inference | 8091 | `GET http://127.0.0.1:8091/health` and `GET http://127.0.0.1:8091/ready` |

`/health` checks process liveness. `/ready` additionally loads and validates the model artifact. A healthy process with a missing artifact is therefore live but not ready.

## 11. Repository structure

```text
annotation/                         retained annotation proposal and fixture
frontend/                           React + TypeScript + Vite UI
integration/python-inference/       Python frozen-model HTTP service and tests
integration/spring-boot-adapter/    Spring Boot forwarding adapter and tests
integration/e2e.ps1                 local orchestration and readiness check
models/                              baseline, comparison, optimization, final config
reports/                             dataset, modeling, optimization, and selection evidence
scripts/                             preparation, training, inspection, and verification scripts
README.md                            project overview and limitations
docs/README.md                       this detailed methodology/build guide
```

Raw and prepared dataset paths referenced by the reports are not included in this checkout. Treat report counts as evidence records, not as proof that the corresponding files are currently available.

## 12. Troubleshooting

### `/ready` returns 503 or prediction returns “inference unavailable”

Confirm that `models/final/primary_tfidf_logreg_frozen_baseline.joblib` exists, or set `MODEL_PATH` to the externally supplied artifact. The repository currently has `models/final/frozen_model_config.json` but not the `.joblib` file. Do not substitute the optimized artifact without treating that as a different model and updating the experiment record.

### Spring returns 503 while Python is healthy

Check `ML_INFERENCE_BASE_URL`, confirm that Python is listening on the same host/port, and call Python directly at `/health`, `/ready`, and `/v1/predictions`. The adapter has bounded connection/read timeouts and propagates upstream failure as an application error.

### Training scripts cannot find data

The expected prepared path is `dataset/processed/primary_resume_posting_pairs.jsonl`; auxiliary preparation expects the raw dataset paths described in its report. Restore the externally obtained data using the documented provenance and do not fabricate rows or labels. The four source URLs are unavailable in this repository, so consult the original acquisition record before downloading.

### Tests disagree with the historical report

Check the exact dependency environment, prepared-data presence, and artifact availability. The reports are historical experiment records. In particular, a clean checkout cannot reproduce inference-contract tests that deliberately call the model until the external frozen artifact is restored.

### E2E launcher fails at Java-to-Python prediction

Run the Python service directly first, verify `/ready`, then test its POST endpoint. Inspect the E2E log directory reported by the launcher. The integration README records three prior runs where readiness passed but the Java-to-Python prediction request returned HTTP 503; this is retained as an integration limitation, not reported as a successful E2E result.

## 13. Completed implementation versus planned deployment

Completed in the repository: the React UI, Spring adapter, Python inference service, API validation and error paths, model-training/evaluation scripts, frozen-model configuration, reports, and local orchestration files. Historical reports record passing frontend checks, Spring tests/package checks, and two Python unit checks in the prior verification context.

Not completed or not currently reproducible from this checkout: restoration of the external frozen `.joblib` artifact, a clean data acquisition record with source URLs, authoritative human labels, independent real-world suitability validation, a fully successful fresh E2E prediction run, and production deployment.

Planned deployment is explicitly outside the completed implementation. The root README mentions possible Vercel, Render, and Neon deployment directions, but no deployment is claimed here. Any deployment must add operational security, privacy, fairness, legal, monitoring, and human-review controls and must not silently convert the experimental probability into an automated hiring decision.

## Evidence index

- [`reports/dataset_decision/DATASET_DECISION_REPORT.md`](../reports/dataset_decision/DATASET_DECISION_REPORT.md) — four-dataset audit, counts, provenance limitations, and role decisions.
- [`reports/pretraining_verification/VERIFICATION_REPORT.md`](../reports/pretraining_verification/VERIFICATION_REPORT.md) — split, duplicate, group-overlap, and field checks.
- [`reports/comparison/COMPARISON_REPORT.md`](../reports/comparison/COMPARISON_REPORT.md) — model-family comparison.
- [`reports/optimization/OPTIMIZATION_REPORT.md`](../reports/optimization/OPTIMIZATION_REPORT.md) — 14-configuration search and best configuration.
- [`reports/error_analysis/FINAL_MODEL_SELECTION_REPORT.md`](../reports/error_analysis/FINAL_MODEL_SELECTION_REPORT.md) — frozen-baseline decision.
- [`integration/README.md`](../integration/README.md) — local service and E2E integration notes.
- [`models/final/frozen_model_config.json`](../models/final/frozen_model_config.json) — locked artifact/config pointer.
