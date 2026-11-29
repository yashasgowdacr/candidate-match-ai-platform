"""Resolve the held-out source discrepancy using metadata only.

This script deliberately does not parse CSV data rows, labels, predictions, or
model artifacts. It checks file identity, byte counts, header schema, and the
number of physical data lines so that the held-out records are not loaded for
evaluation or exposed.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset/raw/resume_posting_pairs/heldout_scraped/2026-10/pair_dataset_resume_first_jev-1.13_q1_cap10_minp0.6_rw50_pw30_unbalanced.csv"
PROCESSED = ROOT / "dataset/processed/evaluation_holdout/resume_posting_pairs_heldout.csv"
README = ROOT / "dataset/raw/resume_posting_pairs/README.md"
OUT = ROOT / "reports/heldout_discrepancy_resolution"
MANIFEST = ROOT / "dataset/processed/evaluation_holdout/manifest.json"

EXPECTED_COLUMNS = [
    "pair_id", "job_id", "resume_id", "job_domain", "resume_domain", "pair_type",
    "pool", "fit", "jev_p_high", "jev_p_medium", "jev_p_low", "jev_p_fit",
    "jev_margin", "jev_share", "model", "questions_version", "band", "rank",
    "cosine", "skill_coverage", "skills_required", "years_required", "years_resume",
    "years_gap", "degree_required", "degree_resume", "degree_met", "job_title",
    "job_qualifications", "resume_education", "resume_qualifications",
    "job_description", "resume_text_clean",
]


def metadata(path: Path) -> dict:
    h = hashlib.sha256()
    lines = 0
    header = None
    with path.open("rb") as fh:
        for raw_line in fh:
            h.update(raw_line)
            lines += 1
            if header is None:
                header = raw_line.decode("utf-8-sig").rstrip("\r\n").split(",")
    stat = path.stat()
    return {
        "path": str(path.relative_to(ROOT)),
        "bytes": stat.st_size,
        "sha256": h.hexdigest(),
        "physical_lines": lines,
        "data_rows_by_line_count": max(lines - 1, 0),
        "header_columns": header or [],
        "header_matches_expected": header == EXPECTED_COLUMNS,
    }


def main() -> int:
    raw = metadata(RAW)
    processed = metadata(PROCESSED)
    result = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "BLOCKED",
        "evaluation_performed": False,
        "rows_loaded_for_evaluation": 0,
        "expected_authoritative_rows": 747,
        "expected_label_column": "label",
        "observed_source_label_column": "fit",
        "readme": str(README.relative_to(ROOT)),
        "raw_source": raw,
        "processed_artifact": processed,
        "byte_identical_raw_processed": raw["sha256"] == processed["sha256"],
        "blocking_findings": [
            "The README names the raw held-out path as the 747-row authoritative test source, but the on-disk file has 4,065 data rows.",
            "The processed evaluation file has the same 4,065-row metadata and is byte-identical to the raw file.",
            "The observed schema contains fit, not label; the README defines fit as the high/medium/low label, but this does not reconcile the row-count conflict.",
            "No separate locally present 747-row source, manifest, or checksum was identified by the project preparation evidence.",
        ],
        "required_missing_evidence": [
            "The original 747-row held-out CSV (or an authoritative upstream version identifier) with its SHA-256 checksum.",
            "A provenance record tying that exact 747-row artifact to the README's heldout_scraped_2026-10 config and confirming the fit-to-label mapping.",
        ],
        "preservation": {
            "raw_modified": False,
            "existing_processed_modified": False,
            "corrected_artifact_created": False,
        },
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "resolution_manifest.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    MANIFEST.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
