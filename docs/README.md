# CandidateMatch AI

### Experimental candidate–job matching workspace

CandidateMatch AI is a local academic prototype that compares candidate evidence with a job description and returns an experimental `high`, `medium`, or `low` suitability label.

> **Important:** This is decision support, not an automated hiring system. Labels are generated/LLM judgments—not observed hiring outcomes—and every result requires human review.

## ✨ How it works

```mermaid
flowchart LR
    A[React UI<br/>:5173] -->|POST /v1/predictions| B[Spring Boot<br/>:8090]
    B --> C[Python inference<br/>:8091]
    C --> D[(Frozen TF-IDF<br/>+ Logistic Regression)]
    D --> C --> B --> A
```

Input: `normalized_resume + " [JOB] " + normalized_job_description`

## 🚀 Quick start

The frozen `.joblib` model is an external artifact and is not included in this checkout.

```powershell
# Python inference
$env:MODEL_PATH = "$PWD\models\final\primary_tfidf_logreg_frozen_baseline.joblib"
python integration/python-inference/app.py

# Spring Boot adapter (another terminal)
cd integration\spring-boot-adapter
mvn.cmd spring-boot:run

# React UI (another terminal)
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Health checks: `http://127.0.0.1:8091/health`, `http://127.0.0.1:8091/ready`, and `http://127.0.0.1:8090/v1/predictions/health`.

## 📡 API

`POST /v1/predictions`

```json
{"candidateText":"Java Spring Boot REST testing","jobText":"Java backend engineer"}
```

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

The probabilities illustrate response shape only.

## 🧠 Model

| Stage | Configuration |
|---|---|
| Features | TF-IDF word 1–2 grams, `min_df=2`, `max_features=50,000`, sublinear TF |
| Classifier | Logistic Regression, `C=2.0`, `max_iter=300`, `random_state=42` |
| Classes | `high`, `low`, `medium` |
| Artifact | `models/final/primary_tfidf_logreg_frozen_baseline.joblib` |

Logistic Regression was selected on the same train-fitted TF-IDF representation:

| Model | Validation macro-F1 | Development macro-F1 |
|---|---:|---:|
| Logistic Regression | **0.6708** | **0.6760** |
| Random Forest | 0.6070 | 0.5788 |
| XGBoost | 0.5459 | 0.5638 |
| Decision Tree | 0.4926 | 0.4945 |

Optimization reached validation macro-F1 `0.6746`, but development was `0.6730`, below the baseline. The simpler baseline was frozen.

## 📚 Data at a glance

Original publisher URLs are not available in this checkout, so they are not guessed.

| Dataset | Evidence-backed size | Role |
|---|---:|---|
| `resume_posting_pairs` | 16,440 main + 747 held-out | Historical primary experiment |
| `role_radar` | 2,500 jobs, 640 profiles, 22,465 pairs | Retrieval/features and analysis |
| `merged_resume_job_fit` | 80,017 train + 13,716 test | Auxiliary representation preparation |
| `candidate_matching` | 10,000 resumes, 2,500 jobs, 2,500 matches | Retrieval/features and benchmarking |

None is verified hiring ground truth. The primary labels are LLM-generated; the other datasets include synthetic, deterministic, generated, or mixed-source labels.

<details>
<summary>Preparation and leakage controls</summary>

- Primary split: 13,152 train, 1,644 validation, 1,644 development.
- The 747-row held-out set was not used for tuning or selection.
- Verification recorded zero exact duplicate primary records and zero cross-split normalized-resume-group overlap.
- TF-IDF is fitted on training rows only; evaluation rows use `transform`.
- Auxiliary source-test rows remain excluded; its source data contain 476 overlapping normalized-resume groups.

</details>

## 🧪 Verify

```powershell
cd frontend; npm run typecheck; npm test; npm run build
cd ..\integration\python-inference; python -m unittest
cd ..\spring-boot-adapter; mvn.cmd test; mvn.cmd package
cd ..\..; powershell -ExecutionPolicy Bypass -File integration/e2e.ps1
```

## ⚙️ Environment

| Variable | Default |
|---|---|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8090` |
| `ML_INFERENCE_BASE_URL` | `http://127.0.0.1:8091` |
| `MODEL_PATH` | `models/final/primary_tfidf_logreg_frozen_baseline.joblib` |
| `HOST` / `PORT` | `127.0.0.1` / `8091` |
| `MAX_TEXT_LENGTH` | `100000` |

## 🗂️ Repository

```text
frontend/                         React + TypeScript UI
integration/python-inference/     Python inference service
integration/spring-boot-adapter/  Spring Boot adapter
integration/e2e.ps1               Local E2E launcher
models/                           Model configuration and artifacts
reports/                          Dataset and experiment evidence
scripts/                          Preparation and training scripts
annotation/                       Retained annotation proposal
```

<details>
<summary>Evidence reports</summary>

- [Dataset decision](../reports/dataset_decision/DATASET_DECISION_REPORT.md)
- [Verification](../reports/pretraining_verification/VERIFICATION_REPORT.md)
- [Model comparison](../reports/comparison/COMPARISON_REPORT.md)
- [Optimization](../reports/optimization/OPTIMIZATION_REPORT.md)
- [Final selection](../reports/error_analysis/FINAL_MODEL_SELECTION_REPORT.md)
- [Integration notes](../integration/README.md)

</details>

## ⚠️ Status and limitations

**Implemented:** local React UI, Spring Boot adapter, Python inference service, API contract, reports, training scripts, and frozen-model configuration.

**Blocked or planned:** external artifact restoration, authoritative human annotation, independent real-world validation, successful fresh E2E prediction with the artifact, and production deployment.

The checkout currently contains the model configuration but not the external `.joblib` file. Deployment, authentication, fairness evaluation, privacy/legal review, monitoring, and security controls are not complete.
