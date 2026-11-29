# Experimental Java/Spring Boot integration

The repository has no existing backend/frontend application and the frozen model is a Python scikit-learn `Pipeline` serialized as `.joblib`. A Java reimplementation would risk changing tokenization, vocabulary, IDF, normalization, or class ordering. The safe integration boundary is therefore a small Python inference service, called by a Spring Boot adapter in the consuming application.

The Python service uses the frozen artifact only. It constructs the exact training input as:

`resume_text_norm + " [JOB] " + job_text_norm`

The response is explicitly experimental, unvalidated, and requires human review. It must not be used as an automated hiring decision.

## Run locally

From the project root, with the existing modeling environment active:

```powershell
$env:MODEL_PATH = "$PWD\models\final\primary_tfidf_logreg_frozen_baseline.joblib"
python integration/python-inference/app.py
```

Check `http://127.0.0.1:8091/health` and `http://127.0.0.1:8091/ready`, then call:

```powershell
Invoke-RestMethod http://127.0.0.1:8091/v1/predictions -Method Post -ContentType 'application/json' -Body (@{candidateText='Java Spring Boot REST testing'; jobText='Java backend engineer'} | ConvertTo-Json)
```

The Spring adapter module is a dependency/configuration starting point for the absent application. Set its inference base URL through environment or deployment configuration; do not commit secrets or environment-specific URLs.

## Reproducible local E2E check

From the project root, run:

```powershell
powershell -ExecutionPolicy Bypass -File integration/e2e.ps1
```

The launcher reserves two free loopback ports by default (or accepts `-PythonPort` and `-JavaPort`), polls each readiness endpoint for 45 seconds, writes stdout/stderr to `integration/e2e-logs/`, and reports the log paths on failure. It records both processes it starts and terminates only those owned process trees during cleanup. Use `-ReadinessTimeoutSeconds 90` or `-LogDirectory C:\temp\candidate-job-e2e` when needed.

Expected success is one `E2E PASS` line containing the selected ports and log path. The Maven test suite also covers Python service unavailable, bounded upstream timeout, and malformed upstream response; run it with `mvn.cmd test` from `integration/spring-boot-adapter`.

Verification on 2026-11-29: Python unit tests passed (2), Maven tests passed (4), and Maven package passed. Three fresh E2E runs still failed at the Java-to-Python prediction request with HTTP 503; readiness passed first, direct Python HTTP prediction succeeded, and the Python E2E logs contained no prediction request. Logs are retained under `integration/e2e-logs/verification-success-1/`, `verification-success-2/`, and `verification-success-3/`. This remains an integration blocker and is not claimed as complete.

The repository contains no React/TypeScript application or existing API wiring, so frontend display integration is a separate remaining task. Do not infer a UI contract from this adapter.

## Boundaries

- No retraining, tuning, evaluation, or access to the 747-row LLM-labeled set is performed.
- No raw datasets or historical reports are modified.
- The model is not validated for hiring, fairness, legal compliance, or production use.
- The service should remain behind authentication, authorization, rate limits, and audit controls when embedded in a real application.
