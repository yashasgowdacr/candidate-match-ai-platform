"""Create a deterministic, synthetic-only unlabeled annotation pilot."""
from __future__ import annotations

import csv
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "annotation" / "pilot_synthetic"
SEED = 20261129
RUBRIC = "proposal-v1.1-documentation-controls"
BATCH = "synthetic-pilot-20261129"
N_PAIRS = 60

FIELDS = [
    "annotation_id", "pair_id", "candidate_id", "job_id", "candidate_group_id",
    "job_group_id", "source_record_id", "source_uri", "source_sha256",
    "annotation_batch_id", "rubric_version", "reviewer_id", "reviewer_role",
    "reviewer_qualification", "reviewer_training_version", "conflict_of_interest",
    "review_status", "suitability_label", "confidence", "evidence_refs",
    "matched_strengths", "material_gaps", "missing_information", "rationale",
    "reviewed_at_utc", "adjudication_status", "adjudicator_id", "adjudicated_label",
    "adjudication_rationale", "adjudicated_at_utc",
]


def make_rows():
    rng = random.Random(SEED)
    pairs = list(range(N_PAIRS))
    rng.shuffle(pairs)
    rows = []
    for ordinal, source_index in enumerate(pairs, 1):
        pair = f"syn-pair-{ordinal:03d}"
        candidate = f"syn-candidate-{source_index:03d}"
        job = f"syn-job-{ordinal:03d}"
        source_id = f"synthetic-source-{source_index:03d}"
        source_uri = f"synthetic://pilot/{source_id}"
        digest = hashlib.sha256(source_uri.encode()).hexdigest()
        for reviewer in ("reviewer-a", "reviewer-b"):
            rows.append({
                "annotation_id": f"{pair}-{reviewer[-1]}", "pair_id": pair,
                "candidate_id": candidate, "job_id": job,
                "candidate_group_id": f"syn-candidate-group-{source_index:03d}",
                "job_group_id": f"syn-job-group-{ordinal:03d}",
                "source_record_id": source_id, "source_uri": source_uri,
                "source_sha256": digest, "annotation_batch_id": BATCH,
                "rubric_version": RUBRIC, "reviewer_id": reviewer,
                "reviewer_role": "domain_reviewer",
                "reviewer_qualification": "synthetic qualification",
                "reviewer_training_version": "synthetic-training-v1",
                "conflict_of_interest": "no", "review_status": "assigned",
                "suitability_label": "", "confidence": "", "evidence_refs": "",
                "matched_strengths": "", "material_gaps": "",
                "missing_information": "", "rationale": "",
                "reviewed_at_utc": "", "adjudication_status": "pending",
                "adjudicator_id": "", "adjudicated_label": "",
                "adjudication_rationale": "", "adjudicated_at_utc": "",
            })
    return rows


def main():
    rows = make_rows()
    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "annotations_unlabeled.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    manifest = {
        "mode": "synthetic_only_non_production",
        "pair_count": N_PAIRS, "assignment_row_count": len(rows),
        "seed": SEED, "sampling_frame": "synthetic://pilot/frame-v1",
        "sampling_frame_version": "synthetic-frame-v1",
        "sampling_plan_version": "PILOT_SAMPLING_PLAN.md",
        "rubric_version": RUBRIC, "annotation_batch_id": BATCH,
        "reviewer_assignments": ["reviewer-a", "reviewer-b"],
        "labels_prepopulated": False, "source_data_used": False,
        "model_or_historical_data_used": False,
        "provenance": "All records are generated synthetic identifiers and hashes.",
    }
    (OUT / "sampling_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"pairs": N_PAIRS, "rows": len(rows), "seed": SEED, "csv": str(csv_path)}))


if __name__ == "__main__":
    main()
