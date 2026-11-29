from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score, precision_score, recall_score

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "dataset/processed/primary_resume_posting_pairs.jsonl"
BASELINE = ROOT / "models/baseline/primary_tfidf_logreg_baseline.joblib"
OPTIMIZED = ROOT / "models/optimization/primary_tfidf_logreg_optimized.joblib"
OUT = ROOT / "reports/error_analysis"
FINAL = ROOT / "models/final"
CLASSES = ["high", "medium", "low"]


def model_pipeline(obj):
    return obj["pipeline"] if isinstance(obj, dict) and "pipeline" in obj else obj


def redacted(value: object, limit: int = 500) -> str:
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b", "[EMAIL]", str(value or ""))
    text = re.sub(r"\b(?:\+?\d[\d .()-]{7,}\d)\b", "[PHONE]", text)
    text = re.sub(r"\b(?:https?://|www\.)\S+", "[URL]", text, flags=re.I)
    text = re.sub(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2}\b", "[NAME]", text)
    text = re.sub(r"\b(?:[A-Z][a-z]+,\s*)?[A-Z]{2}\b", "[LOCATION]", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:limit] + ("…" if len(text) > limit else "")


def category(row: dict) -> tuple[str, str]:
    evidence = []
    coverage = row.get("skill_coverage")
    if coverage not in (None, ""):
        try:
            if float(coverage) < 0.35:
                evidence.append("low recorded skill coverage")
        except ValueError:
            pass
    gap = row.get("years_gap")
    if gap not in (None, ""):
        try:
            if float(gap) < 0:
                evidence.append("recorded experience gap")
        except ValueError:
            pass
    if not str(row.get("job_text_norm", "")).strip() or not str(row.get("resume_text_norm", "")).strip():
        evidence.append("missing text field")
    if evidence:
        return ("; ".join(evidence), "record-supported")
    return ("ambiguous text-only boundary; no supported single cause", "cautious interpretation")


def metrics(y, pred):
    return {
        "rows": int(len(y)),
        "accuracy": float(accuracy_score(y, pred)),
        "precision_macro": float(precision_score(y, pred, labels=CLASSES, average="macro", zero_division=0)),
        "recall_macro": float(recall_score(y, pred, labels=CLASSES, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y, pred, labels=CLASSES, average="macro", zero_division=0)),
        "classification_report": classification_report(y, pred, labels=CLASSES, output_dict=True, zero_division=0),
        "confusion_matrix_labels": CLASSES,
        "confusion_matrix": confusion_matrix(y, pred, labels=CLASSES).tolist(),
    }


def main():
    rows = pd.read_json(DATA, lines=True).to_dict(orient="records")
    sets = {s: [r for r in rows if r["split"] == s] for s in ("train", "validation", "development")}
    if {k: len(v) for k, v in sets.items()} != {"train": 13152, "validation": 1644, "development": 1644}:
        raise RuntimeError("Primary split counts differ from policy; analysis stopped.")
    # Deliberately no path, filename, or glob access to the held-out dataset.
    train_groups = {r["resume_group_id"] for r in sets["train"]}
    if any(train_groups & {r["resume_group_id"] for r in sets[s]} for s in ("validation", "development")):
        raise RuntimeError("Resume-group overlap detected; analysis stopped.")

    OUT.mkdir(parents=True, exist_ok=True)
    FINAL.mkdir(parents=True, exist_ok=True)
    models = {"baseline": model_pipeline(joblib.load(BASELINE)), "optimized": model_pipeline(joblib.load(OPTIMIZED))}
    predictions = {}
    summary = {"policy": {"primary_data": str(DATA.relative_to(ROOT)), "heldout": "not referenced, read, inspected, or evaluated", "development_use": "reported only; no model changes after development", "raw_data_unchanged": True}, "models": {}}
    for name, pipe in models.items():
        predictions[name] = {}
        summary["models"][name] = {}
        for split in ("validation", "development"):
            subset = sets[split]
            texts = [f"{r.get('resume_text_norm', '')} [JOB] {r.get('job_text_norm', '')}" for r in subset]
            y = [r["label"] for r in subset]
            pred = pipe.predict(texts).tolist()
            predictions[name][split] = pred
            summary["models"][name][split] = metrics(y, pred)

    val_rows = sets["validation"]
    errors = []
    for i, row in enumerate(val_rows):
        base_pred = predictions["baseline"]["validation"][i]
        opt_pred = predictions["optimized"]["validation"][i]
        if base_pred != row["label"] or opt_pred != row["label"]:
            cause, support = category(row)
            errors.append({"row_number": i, "pair_id": row.get("pair_id"), "true_label": row["label"], "baseline_prediction": base_pred, "optimized_prediction": opt_pred, "job_domain": row.get("job_domain"), "resume_domain": row.get("resume_domain"), "skill_coverage": row.get("skill_coverage"), "years_gap": row.get("years_gap"), "cause_category": cause, "cause_support": support, "job_excerpt_redacted": redacted(row.get("job_text_norm")), "resume_excerpt_redacted": redacted(row.get("resume_text_norm"))})
    errors.sort(key=lambda x: (x["true_label"], x["baseline_prediction"], x["row_number"]))
    chosen = errors[:10]
    pd.DataFrame(errors).to_csv(OUT / "validation_errors_redacted.csv", index=False)
    (OUT / "validation_predictions_redacted.csv").write_text(pd.DataFrame([{**{k: r.get(k) for k in ("pair_id", "job_domain", "resume_domain", "skill_coverage", "years_gap")}, "true_label": r["label"], "baseline_prediction": predictions["baseline"]["validation"][i], "optimized_prediction": predictions["optimized"]["validation"][i]} for i, r in enumerate(val_rows)]).to_csv(index=False), encoding="utf-8")
    (OUT / "error_analysis.json").write_text(json.dumps({"summary": summary, "error_count_any_model": len(errors), "misclassified_examples": chosen}, indent=2), encoding="utf-8")

    for name in models:
        cm = np.array(summary["models"][name]["validation"]["confusion_matrix"])
        pd.DataFrame(cm, index=CLASSES, columns=CLASSES).to_csv(OUT / f"confusion_matrix_{name}.csv")

    val_base = summary["models"]["baseline"]["validation"]["f1_macro"]
    val_opt = summary["models"]["optimized"]["validation"]["f1_macro"]
    dev_base = summary["models"]["baseline"]["development"]["f1_macro"]
    dev_opt = summary["models"]["optimized"]["development"]["f1_macro"]
    selection = {"selected_model": "baseline", "decision": "freeze baseline", "criterion": "validation macro-F1 is the ranking metric; development is a single confirmation/generalization check; prefer the simpler incumbent when the optimized candidate does not confirm an improvement.", "validation_macro_f1": {"baseline": val_base, "optimized": val_opt, "optimized_delta": val_opt - val_base}, "development_macro_f1": {"baseline": dev_base, "optimized": dev_opt, "optimized_delta": dev_opt - dev_base}, "rationale": "Optimized improves validation by 0.0038 but is lower on development by about 0.0030. Therefore confirmed generalization improvement is not established and the baseline is frozen.", "no_further_model_changes": True}
    (OUT / "selection.json").write_text(json.dumps(selection, indent=2), encoding="utf-8")
    shutil.copy2(BASELINE, FINAL / "primary_tfidf_logreg_frozen_baseline.joblib")
    (FINAL / "frozen_model_config.json").write_text(json.dumps({"model": "baseline", "artifact": "models/final/primary_tfidf_logreg_frozen_baseline.joblib", "config_source": "reports/baseline/BASELINE_REPORT.md", "selection_source": "reports/error_analysis/selection.json", "selection_locked": True}, indent=2), encoding="utf-8")

    lines = ["# Validation/development error analysis and final selection", "", "## Scope and policy", "", "Validation predictions were generated from models fitted on training rows only. Development metrics are reported from the already-permitted single confirmation step; no retraining or tuning was performed after development. The untouched 747-row held-out set was not referenced, read, inspected, or evaluated. Raw data were not modified.", "", "## Model comparison", "", "| Model | Validation macro-F1 | Development macro-F1 | Validation accuracy | Development accuracy |", "|---|---:|---:|---:|---:|"]
    for n in ("baseline", "optimized"):
        lines.append(f"| {n} | {summary['models'][n]['validation']['f1_macro']:.4f} | {summary['models'][n]['development']['f1_macro']:.4f} | {summary['models'][n]['validation']['accuracy']:.4f} | {summary['models'][n]['development']['accuracy']:.4f} |")
    lines += ["", "The optimized configuration wins validation narrowly (+0.0038 macro-F1) but is below the baseline on development (0.6730 vs 0.6760). Under the documented criterion, this does not confirm improved generalization. The baseline is therefore frozen.", "", "## Per-class validation metrics", ""]
    for n in ("baseline", "optimized"):
        lines += [f"### {n.title()}", "", "| Class | Precision | Recall | F1 | Support |", "|---|---:|---:|---:|---:|"]
        for c in CLASSES:
            m = summary["models"][n]["validation"]["classification_report"][c]
            lines.append(f"| {c} | {m['precision']:.4f} | {m['recall']:.4f} | {m['f1-score']:.4f} | {int(m['support'])} |")
        lines.append("")
    lines += ["## Confusion patterns", "", "See `confusion_matrix_baseline.csv` and `confusion_matrix_optimized.csv`. Medium is the weakest class for both models; errors involving medium are the dominant ambiguity pattern. This is descriptive, not causal.", "", "## Redacted error review", "", "Ten validation errors are included in `error_analysis.json`; all validation errors are in `validation_errors_redacted.csv`. At least five examples were inspected. Excerpts are redacted and limited. Cause labels are only record-supported when the stored coverage/experience fields provide evidence; otherwise they are labeled as ambiguous text-only boundaries.", "", "## Reproduction", "", "Run `python scripts/error_analysis_and_selection.py` from the project root. The script reads only the primary processed file and the two existing model artifacts; it does not access the held-out path."]
    (OUT / "ERROR_ANALYSIS_REPORT.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT / "FINAL_MODEL_SELECTION_REPORT.md").write_text("# Final model selection\n\nThe frozen final candidate is the baseline Logistic Regression pipeline. The optimized candidate improved validation macro-F1 from 0.6708 to 0.6746, but its single permitted development confirmation was 0.6730 versus 0.6760 for baseline. This fails the documented generalization confirmation criterion, so the baseline is retained. No further model changes are permitted after this selection.\n\nArtifact: `models/final/primary_tfidf_logreg_frozen_baseline.joblib`\nConfig record: `models/final/frozen_model_config.json`\n", encoding="utf-8")
    print(json.dumps(selection, indent=2))


if __name__ == "__main__":
    main()
