from __future__ import annotations

import json
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/processed/primary_resume_posting_pairs.jsonl"
MODEL_DIR = ROOT / "models/optimization"
REPORT_DIR = ROOT / "reports/optimization"
MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
SEED = 42


def text(row: dict) -> str:
    return f"{row.get('resume_text_norm', '')} [JOB] {row.get('job_text_norm', '')}"


def metrics(model, texts, labels, classes):
    pred = model.predict(texts)
    return {
        "rows": len(labels),
        "accuracy": float(accuracy_score(labels, pred)),
        "precision_macro": float(precision_score(labels, pred, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(labels, pred, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(labels, pred, average="macro", zero_division=0)),
        "classification_report": classification_report(labels, pred, labels=classes, output_dict=True, zero_division=0),
    }


def main():
    rows = pd.read_json(DATA, lines=True).to_dict(orient="records")
    sets = {s: [r for r in rows if r["split"] == s] for s in ("train", "validation", "development")}
    if {s: len(v) for s, v in sets.items()} != {"train": 13152, "validation": 1644, "development": 1644}:
        raise RuntimeError("Primary split counts do not match the documented policy; tuning stopped.")
    train_groups = {r["resume_group_id"] for r in sets["train"]}
    for split in ("validation", "development"):
        if train_groups & {r["resume_group_id"] for r in sets[split]}:
            raise RuntimeError(f"Resume-group overlap detected with {split}; tuning stopped.")

    texts = {s: [text(r) for r in rs] for s, rs in sets.items()}
    labels = {s: np.array([r["label"] for r in rs]) for s, rs in sets.items()}
    classes = sorted(set(labels["train"]))

    # Controlled, reproducible search. Validation is used for ranking only;
    # development is evaluated once, after selection.
    configs = []
    for C in (0.5, 2.0, 8.0):
        for ngram in ((1, 1), (1, 2)):
            configs.append({"name": f"word_{ngram[0]}_{ngram[1]}_C{C:g}", "analyzer": "word", "ngram_range": ngram, "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": C, "penalty": "l2", "solver": "lbfgs", "class_weight": None})
    configs += [
        {"name": "word_1_3_C2_l2", "analyzer": "word", "ngram_range": (1, 3), "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": 2.0, "penalty": "l2", "solver": "lbfgs", "class_weight": None},
        {"name": "word_1_2_min3_C2_l2", "analyzer": "word", "ngram_range": (1, 2), "min_df": 3, "max_df": 1.0, "sublinear_tf": True, "C": 2.0, "penalty": "l2", "solver": "lbfgs", "class_weight": None},
        {"name": "word_1_2_max95_C2_l2", "analyzer": "word", "ngram_range": (1, 2), "min_df": 2, "max_df": 0.95, "sublinear_tf": True, "C": 2.0, "penalty": "l2", "solver": "lbfgs", "class_weight": None},
        {"name": "word_1_2_C2_l1_liblinear", "analyzer": "word", "ngram_range": (1, 2), "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": 2.0, "penalty": "l1", "solver": "liblinear", "class_weight": None},
        {"name": "word_1_2_C2_l2_balanced", "analyzer": "word", "ngram_range": (1, 2), "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": 2.0, "penalty": "l2", "solver": "lbfgs", "class_weight": "balanced"},
        {"name": "word_1_2_C2_l2_no_sublinear", "analyzer": "word", "ngram_range": (1, 2), "min_df": 2, "max_df": 1.0, "sublinear_tf": False, "C": 2.0, "penalty": "l2", "solver": "lbfgs", "class_weight": None},
        {"name": "char_3_5_C2_l2", "analyzer": "char", "ngram_range": (3, 5), "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": 2.0, "penalty": "l2", "solver": "liblinear", "class_weight": None},
        {"name": "char_3_5_C8_l2", "analyzer": "char", "ngram_range": (3, 5), "min_df": 2, "max_df": 1.0, "sublinear_tf": True, "C": 8.0, "penalty": "l2", "solver": "liblinear", "class_weight": None},
    ]

    results, best = [], None
    for cfg in configs:
        started = time.perf_counter()
        record = {"config": cfg, "status": "failed"}
        try:
            pipe = Pipeline([
                ("tfidf", TfidfVectorizer(analyzer=cfg["analyzer"], ngram_range=tuple(cfg["ngram_range"]), min_df=cfg["min_df"], max_df=cfg["max_df"], sublinear_tf=cfg["sublinear_tf"], max_features=50000, lowercase=False)),
                ("clf", LogisticRegression(C=cfg["C"], penalty=cfg["penalty"], solver=cfg["solver"], class_weight=cfg["class_weight"], max_iter=500, random_state=SEED)),
            ])
            pipe.fit(texts["train"], labels["train"])
            val = metrics(pipe, texts["validation"], labels["validation"], classes)
            record.update({"status": "ok", "fit_seconds": round(time.perf_counter() - started, 3), "feature_count": int(pipe.named_steps["tfidf"].vocabulary_.__len__()), "validation": val})
            if best is None or val["f1_macro"] > best["validation"]["f1_macro"]:
                best = record
        except Exception as exc:
            record.update({"fit_seconds": round(time.perf_counter() - started, 3), "error": f"{type(exc).__name__}: {exc}"})
        results.append(record)

    if best is None:
        raise RuntimeError("All optimization configurations failed.")

    # Single post-selection confirmation on development.
    cfg = best["config"]
    final_pipe = Pipeline([
        ("tfidf", TfidfVectorizer(analyzer=cfg["analyzer"], ngram_range=tuple(cfg["ngram_range"]), min_df=cfg["min_df"], max_df=cfg["max_df"], sublinear_tf=cfg["sublinear_tf"], max_features=50000, lowercase=False)),
        ("clf", LogisticRegression(C=cfg["C"], penalty=cfg["penalty"], solver=cfg["solver"], class_weight=cfg["class_weight"], max_iter=500, random_state=SEED)),
    ])
    final_pipe.fit(texts["train"], labels["train"])
    development = metrics(final_pipe, texts["development"], labels["development"], classes)
    artifact = MODEL_DIR / "primary_tfidf_logreg_optimized.joblib"
    joblib.dump({"pipeline": final_pipe, "classes": classes, "seed": SEED, "selection": "validation macro-F1"}, artifact, compress=3)

    summary = {"protocol": {"primary_data": str(DATA.relative_to(ROOT)), "train_rows": len(sets["train"]), "validation_rows": len(sets["validation"]), "development_rows": len(sets["development"]), "heldout": "not referenced, read, inspected, or evaluated", "auxiliary": "not used", "random_seed": SEED, "selection_metric": "validation.f1_macro", "development_use": "single post-selection confirmation"}, "baseline_validation_f1": 0.6708, "best": best, "development_confirmation": development, "artifact": str(artifact.relative_to(ROOT)), "experiments": results, "experiment_count": len(results), "failed_count": sum(r["status"] == "failed" for r in results)}
    (REPORT_DIR / "optimization_results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = ["# Logistic Regression + TF-IDF optimization", "", "Selection used validation macro-F1 only; development was evaluated once after selection.", "", f"- Baseline validation macro-F1: **0.6708**", f"- Best validation macro-F1: **{best['validation']['f1_macro']:.4f}**", f"- Development confirmation macro-F1: **{development['f1_macro']:.4f}**", f"- Experiments: {len(results)} ({summary['failed_count']} failed)", f"- Optimized artifact: `{artifact.relative_to(ROOT)}`", "", "## Best configuration", "", "```json", json.dumps(best["config"], indent=2), "```", "", "## Policy", "", "- Primary train/validation/development rows only; split counts and train-vs-evaluation resume-group boundaries were checked before tuning.", "- Every TF-IDF vectorizer was fitted on training rows only.", "- The 747-row held-out set was not referenced, read, inspected, or evaluated.", "- Auxiliary data and labels were not used.", "- Failed configurations, runtimes, validation metrics, and per-class reports are in `optimization_results.json`.", "", "## Reproduction", "", "Run `python scripts/optimize_logreg_tfidf.py` from the project root."]
    (REPORT_DIR / "OPTIMIZATION_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    (REPORT_DIR / "optimized_model_config.json").write_text(json.dumps({"seed": SEED, "selection": "validation macro-F1", "best_config": best["config"], "baseline_validation_f1": 0.6708, "best_validation_f1": best["validation"]["f1_macro"], "development_confirmation_f1": development["f1_macro"]}, indent=2), encoding="utf-8")
    print(json.dumps({"best": best, "development_confirmation": development, "failed_count": summary["failed_count"], "artifact": str(artifact)}, indent=2))


if __name__ == "__main__":
    main()
