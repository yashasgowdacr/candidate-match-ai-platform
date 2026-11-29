from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, classification_report,
    confusion_matrix, f1_score, log_loss, matthews_corrcoef,
    precision_score, recall_score, roc_auc_score,
)
from sklearn.tree import DecisionTreeClassifier
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/processed/primary_resume_posting_pairs.jsonl"
MODEL_DIR = ROOT / "models/comparison"
REPORT_DIR = ROOT / "reports/comparison"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
SEED = 42


def text(row: dict) -> str:
    return f"{row.get('resume_text_norm', '')} [JOB] {row.get('job_text_norm', '')}"


def evaluate(model, X, y, classes: list[str]) -> dict:
    pred = model.predict(X)
    if np.issubdtype(np.asarray(pred).dtype, np.number) and np.asarray(y).dtype.kind in {"U", "S", "O"}:
        pred = np.asarray([classes[int(v)] for v in pred])
    proba = model.predict_proba(X) if hasattr(model, "predict_proba") else None
    result = {
        "rows": len(y),
        "accuracy": float(accuracy_score(y, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "precision_macro": float(precision_score(y, pred, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y, pred, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y, pred, average="macro", zero_division=0)),
        "mcc": float(matthews_corrcoef(y, pred)),
        "confusion_matrix": confusion_matrix(y, pred, labels=classes).tolist(),
        "classification_report": classification_report(
            y, pred, labels=classes, output_dict=True, zero_division=0
        ),
    }
    if proba is not None:
        result["log_loss"] = float(log_loss(y, proba, labels=classes))
        result["roc_auc_ovr_macro"] = float(
            roc_auc_score(y, proba, labels=classes, multi_class="ovr", average="macro")
        )
    return result


def main() -> None:
    rows = pd.read_json(DATA, lines=True).to_dict(orient="records")
    sets = {s: [r for r in rows if r["split"] == s] for s in ("train", "validation", "development")}
    classes = sorted({r["label"] for r in sets["train"]})
    label_to_int = {c: i for i, c in enumerate(classes)}

    vectorizer = TfidfVectorizer(
        lowercase=False, ngram_range=(1, 2), min_df=2,
        max_features=50000, sublinear_tf=True,
    )
    X = {s: vectorizer.fit_transform([text(r) for r in sets[s]]) if s == "train"
         else vectorizer.transform([text(r) for r in sets[s]]) for s in sets}
    y = {s: np.array([r["label"] for r in sets[s]]) for s in sets}
    y_int = {s: np.array([label_to_int[v] for v in y[s]]) for s in sets}
    joblib.dump(vectorizer, MODEL_DIR / "tfidf_train_fitted.joblib", compress=3)

    candidates = {
        "logistic_regression": [
            ("default", LogisticRegression(max_iter=300, C=2.0, random_state=SEED))
        ],
        "decision_tree": [
            ("depth_20", DecisionTreeClassifier(max_depth=20, min_samples_leaf=2, random_state=SEED)),
            ("depth_35", DecisionTreeClassifier(max_depth=35, min_samples_leaf=1, random_state=SEED)),
        ],
        "random_forest": [
            ("30_trees", RandomForestClassifier(n_estimators=30, max_features="sqrt", min_samples_leaf=1, n_jobs=-1, random_state=SEED)),
            ("50_trees_leaf2", RandomForestClassifier(n_estimators=50, max_features="sqrt", min_samples_leaf=2, n_jobs=-1, random_state=SEED)),
        ],
        "xgboost": [
            ("depth_4", XGBClassifier(n_estimators=30, max_depth=4, learning_rate=0.08, subsample=0.9, colsample_bytree=0.8, objective="multi:softprob", num_class=len(classes), eval_metric="mlogloss", tree_method="hist", n_jobs=-1, random_state=SEED)),
            ("depth_3", XGBClassifier(n_estimators=50, max_depth=3, learning_rate=0.05, subsample=0.9, colsample_bytree=0.8, objective="multi:softprob", num_class=len(classes), eval_metric="mlogloss", tree_method="hist", n_jobs=-1, random_state=SEED)),
        ],
    }

    all_results = {}
    for family, configs in candidates.items():
        best = None
        for config_name, model in configs:
            started = time.perf_counter()
            fit_y = y_int["train"] if family == "xgboost" else y["train"]
            model.fit(X["train"], fit_y)
            fit_seconds = time.perf_counter() - started
            train_eval = evaluate(model, X["train"], y["train"], classes)
            val_eval = evaluate(model, X["validation"], y["validation"], classes)
            dev_eval = evaluate(model, X["development"], y["development"], classes)
            record = {
                "family": family, "config": config_name, "fit_seconds": round(fit_seconds, 3),
                "train": train_eval, "validation": val_eval, "development": dev_eval,
                "overfit_gap_train_minus_validation_f1": train_eval["f1_macro"] - val_eval["f1_macro"],
            }
            if hasattr(model, "feature_importances_"):
                names = vectorizer.get_feature_names_out()
                order = np.argsort(model.feature_importances_)[::-1][:25]
                record["top_features"] = [
                    {"feature": str(names[i]), "importance": float(model.feature_importances_[i])}
                    for i in order if model.feature_importances_[i] > 0
                ]
            if best is None or val_eval["f1_macro"] > best["validation"]["f1_macro"]:
                best = record
                artifact = MODEL_DIR / f"{family}_{config_name}.joblib"
                joblib.dump({"vectorizer": vectorizer, "model": model, "classes": classes, "seed": SEED}, artifact, compress=3)
                best["artifact"] = str(artifact.relative_to(ROOT))
        all_results[family] = {"selected": best, "selection_metric": "validation.f1_macro"}

    summary = {
        "protocol": {
            "primary_data": str(DATA.relative_to(ROOT)),
            "target": "primary label only: high/medium/low",
            "train_rows": len(sets["train"]), "validation_rows": len(sets["validation"]), "development_rows": len(sets["development"]),
            "heldout": "not read, inspected, or evaluated",
            "auxiliary": "not used; source labels not mapped to primary targets",
            "preprocessing": "TF-IDF 1-2 gram, max_features=50000, min_df=2, fitted on train only",
            "random_seed": SEED,
        },
        "classes": classes, "feature_count": int(X["train"].shape[1]), "models": all_results,
    }
    (REPORT_DIR / "comparison_metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    lines = ["# Primary model comparison", "", "Validation macro-F1 selects each model configuration; development is a post-selection check.", "", "| Model | Config | Val macro-F1 | Dev macro-F1 | Val accuracy | Fit seconds | Train-Val F1 gap |", "|---|---|---:|---:|---:|---:|---:|"]
    for family, info in all_results.items():
        r = info["selected"]
        lines.append(f"| {family} | {r['config']} | {r['validation']['f1_macro']:.4f} | {r['development']['f1_macro']:.4f} | {r['validation']['accuracy']:.4f} | {r['fit_seconds']:.3f} | {r['overfit_gap_train_minus_validation_f1']:.4f} |")
    lines += ["", "## Protocol", "", "- Primary train/validation/development splits only; the 747-row held-out file was not read.", "- TF-IDF was fitted on the primary training split only and reused for all models.", "- Auxiliary labels/data were not used as supervised targets.", "- Metrics JSON contains per-class precision/recall/F1, confusion matrices, balanced accuracy, MCC, log loss, and multiclass OVR ROC-AUC where available.", "- Reproduce with `python scripts/train_model_comparison.py` from the project root."]
    (REPORT_DIR / "COMPARISON_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
