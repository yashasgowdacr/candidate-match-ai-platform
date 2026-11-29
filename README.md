# CandidateMatch AI

CandidateMatch AI is an experimental, local Candidate–Job Suitability Prediction System. It provides a review workspace around the existing Spring Boot adapter and frozen Python TF-IDF + Logistic Regression pipeline. It is decision support only: outputs are unvalidated for hiring, fairness, legal compliance, and production use, and always require qualified human review.

## Features

- Responsive enterprise-style dashboard and prediction workspace.
- Candidate evidence and job requirements input with basic length validation.
- Actual API-backed results with High / Medium / Low probability rendering.
- Explicit experimental, non-hiring, and human-review-required messaging.
- Robust loading, empty, malformed-response, HTTP, and network error states.
- No fabricated sample predictions and no prediction history storage.

## Architecture

```text
React + TypeScript + Vite
          │ POST /v1/predictions
          ▼
Spring Boot adapter :8090
          │ POST /v1/predictions
          ▼
Python inference service :8091 → frozen scikit-learn artifact
```

The frontend sends `{candidateText, jobText}` and consumes the adapter response fields `label`, `probabilities`, `experimental`, `validatedForHiring`, `humanReviewRequired`, and `modelArtifact`.

## Local setup

1. Start the Python service and Spring adapter using the instructions in [`integration/README.md`](integration/README.md).
2. Install and run the frontend:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to the Spring Boot base URL (default `http://127.0.0.1:8090`). Frontend checks are `npm run typecheck`, `npm test`, and `npm run build`.

## Repository layout

- `frontend/` — React/TypeScript interface.
- `integration/python-inference/` — frozen-model inference HTTP service.
- `integration/spring-boot-adapter/` — Spring Boot API adapter and regression tests.
- `models/`, `dataset/`, `reports/`, `annotation/` — model configuration, dataset provenance, experiment evidence, and the retained annotation protocol.

## Limitations and provenance

The frontend does not retrain, tune, evaluate, or alter the frozen model, datasets, labels, or historical reports. The existing model and labels have not established target validity, real-world accuracy, fairness, legal suitability, or hiring relevance. Dataset provenance and the unresolved annotation status remain documented in `annotation/` and `reports/`. Do not enter real candidate data. A production deployment would require authentication, authorization, rate limiting, audit controls, privacy review, legal/fairness review, domain-owner approval, and empirical validation.
