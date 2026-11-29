"""Experimental inference service for the frozen scikit-learn pipeline.

This service deliberately delegates all preprocessing to the serialized pipeline;
do not reimplement TF-IDF preprocessing in Java.
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import joblib

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(os.environ.get("MODEL_PATH", ROOT / "models/final/primary_tfidf_logreg_frozen_baseline.joblib"))
MAX_TEXT_LENGTH = int(os.environ.get("MAX_TEXT_LENGTH", "100000"))
CORS_ORIGIN = os.environ.get("CORS_ORIGIN", "https://candidate-match-ai-platform.vercel.app")
PIPELINE = None


def load_pipeline():
    global PIPELINE
    if PIPELINE is None:
        if not MODEL_PATH.is_file():
            raise RuntimeError(f"model artifact not found: {MODEL_PATH}")
        PIPELINE = joblib.load(MODEL_PATH)
        if not hasattr(PIPELINE, "predict_proba") or not hasattr(PIPELINE, "predict"):
            raise RuntimeError("model artifact is not a compatible sklearn pipeline")
    return PIPELINE


def validate(payload):
    if not isinstance(payload, dict):
        raise ValueError("request body must be a JSON object")
    candidate = payload.get("candidateText")
    job = payload.get("jobText")
    if not isinstance(candidate, str) or not candidate.strip():
        raise ValueError("candidateText must be a non-empty string")
    if not isinstance(job, str) or not job.strip():
        raise ValueError("jobText must be a non-empty string")
    if len(candidate) > MAX_TEXT_LENGTH or len(job) > MAX_TEXT_LENGTH:
        raise ValueError(f"text exceeds maximum length of {MAX_TEXT_LENGTH}")
    return candidate, job


def predict(payload):
    candidate, job = validate(payload)
    text = f"{candidate} [JOB] {job}"
    model = load_pipeline()
    label = str(model.predict([text])[0])
    probabilities = model.predict_proba([text])[0]
    classes = [str(c) for c in model.named_steps["clf"].classes_]
    return {
        "label": label,
        "probabilities": {c: float(p) for c, p in zip(classes, probabilities)},
        "experimental": True,
        "validatedForHiring": False,
        "humanReviewRequired": True,
        "modelArtifact": MODEL_PATH.name,
    }


def read_request_body(handler):
    transfer_encoding = handler.headers.get("Transfer-Encoding", "").lower()
    if "chunked" in transfer_encoding:
        chunks = []
        while True:
            size_line = handler.rfile.readline().split(b";", 1)[0].strip()
            if not size_line:
                raise ValueError("invalid chunked request body")
            size = int(size_line, 16)
            if size == 0:
                handler.rfile.readline()
                break
            chunks.append(handler.rfile.read(size))
            if handler.rfile.read(2) != b"\r\n":
                raise ValueError("invalid chunked request body")
        return b"".join(chunks)
    length = int(handler.headers.get("Content-Length", "0"))
    if length > 2 * MAX_TEXT_LENGTH + 10000:
        raise ValueError("request body is too large")
    return handler.rfile.read(length)


class Handler(BaseHTTPRequestHandler):
    def _json(self, status, body):
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", CORS_ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", CORS_ORIGIN)
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Vary", "Origin")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            self._json(200, {"status": "ok", "service": "experimental-candidate-job-inference"})
        elif self.path == "/ready":
            try:
                load_pipeline()
                self._json(200, {"status": "ready", "model": MODEL_PATH.name})
            except Exception as exc:
                self._json(503, {"status": "not_ready", "error": str(exc)})
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/v1/predictions":
            self._json(404, {"error": "not found"})
            return
        try:
            payload = json.loads(read_request_body(self))
            self._json(200, predict(payload))
        except (ValueError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})
        except Exception as exc:
            self._json(503, {"error": "inference unavailable", "detail": str(exc)})

    def log_message(self, *_):
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8091"))
    ThreadingHTTPServer((os.environ.get("HOST", "127.0.0.1"), port), Handler).serve_forever()
