"""Validate annotation rows without assigning or changing any label."""
from __future__ import annotations
import argparse, csv, json, sys
from collections import defaultdict
from pathlib import Path

REQUIRED = [
    "annotation_id", "pair_id", "candidate_id", "job_id", "candidate_group_id", "job_group_id",
    "source_record_id", "source_uri", "source_sha256", "annotation_batch_id", "rubric_version",
    "reviewer_id", "reviewer_role", "reviewer_qualification", "reviewer_training_version",
    "conflict_of_interest", "review_status", "suitability_label", "confidence", "evidence_refs",
    "matched_strengths", "material_gaps", "missing_information", "rationale", "reviewed_at_utc",
    "adjudication_status", "adjudicator_id", "adjudicated_label", "adjudication_rationale", "adjudicated_at_utc",
]
LABELS = {"high", "medium", "low", "uncertain", "not_annotatable"}
EMPTY_OK = {"adjudicator_id", "adjudicated_label", "adjudication_rationale", "adjudicated_at_utc"}

def validate(path: Path) -> list[str]:
    errors = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return ["file has no data rows"]
    missing_cols = [c for c in REQUIRED if c not in rows[0]]
    if missing_cols:
        return [f"missing columns: {', '.join(missing_cols)}"]
    ids = defaultdict(list)
    for i, row in enumerate(rows, 2):
        for col in REQUIRED:
            if not row.get(col, "").strip() and col not in EMPTY_OK:
                errors.append(f"row {i}: missing required field {col}")
        ids[row["annotation_id"]].append(i)
        if row["suitability_label"] not in LABELS:
            errors.append(f"row {i}: invalid suitability_label {row['suitability_label']!r}")
        if row["conflict_of_interest"] not in {"yes", "no"}:
            errors.append(f"row {i}: conflict_of_interest must be yes/no")
        if row["review_status"] not in {"complete", "adjudicated", "in_progress", "excluded"}:
            errors.append(f"row {i}: invalid review_status")
        if row["adjudication_status"] not in {"pending", "required", "complete", "not_required"}:
            errors.append(f"row {i}: invalid adjudication_status")
        if row["conflict_of_interest"] == "yes" and row["suitability_label"] != "not_annotatable":
            errors.append(f"row {i}: conflicted row must be not_annotatable or excluded")
        if row["adjudication_status"] == "complete":
            for col in ("adjudicator_id", "adjudicated_label", "adjudication_rationale", "adjudicated_at_utc"):
                if not row[col].strip(): errors.append(f"row {i}: adjudication complete but {col} is empty")
            if row["adjudicated_label"] not in LABELS:
                errors.append(f"row {i}: invalid adjudicated_label")
    for aid, lines in ids.items():
        if aid and len(lines) > 1:
            errors.append(f"duplicate annotation_id {aid!r} at rows {lines}")

    by_pair = defaultdict(list)
    adjudications = defaultdict(list)
    pair_identity = {}
    for row in rows:
        identity = (row["candidate_id"], row["job_id"], row["candidate_group_id"], row["job_group_id"], row["source_record_id"])
        prior = pair_identity.setdefault(row["pair_id"], identity)
        if prior != identity:
            errors.append(f"pair {row['pair_id']!r}: candidate/job/group/source identity changes within pair")
        if row["reviewer_role"] == "adjudicator":
            adjudications[row["pair_id"]].append(row)
        elif row["review_status"] in {"complete", "adjudicated"}:
            by_pair[row["pair_id"]].append(row)
    for pair, reviews in by_pair.items():
        reviewers = [r["reviewer_id"] for r in reviews]
        if len(set(reviewers)) != len(reviewers):
            errors.append(f"pair {pair!r}: independent reviews reuse a reviewer")
        if len(reviews) > 2:
            errors.append(f"pair {pair!r}: more than two independent reviews; document the exception")
        labels = {r["suitability_label"] for r in reviews}
        needs_adj = len(labels) > 1 or bool(labels & {"uncertain", "not_annotatable"})
        if len(reviews) >= 2 and needs_adj and not any(r["adjudication_status"] == "complete" for r in reviews) and not any(r["adjudication_status"] == "complete" for r in adjudications[pair]):
            errors.append(f"pair {pair!r}: disagreement/exception lacks complete adjudication")
        if len(reviews) >= 2 and not needs_adj and any(r["adjudication_status"] not in {"pending", "not_required"} for r in reviews):
            errors.append(f"pair {pair!r}: unexpected adjudication status for agreeing reviews")
    return errors

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    args = ap.parse_args()
    errors = validate(args.csv)
    result = {"file": str(args.csv), "synthetic_input": "synthetic" in str(args.csv).lower(), "valid": not errors, "error_count": len(errors), "errors": errors}
    print(json.dumps(result, indent=2))
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
