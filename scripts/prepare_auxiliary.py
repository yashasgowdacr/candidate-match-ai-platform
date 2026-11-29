from __future__ import annotations

import csv, hashlib, json, re, shutil
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "dataset/raw/merged_resume_job_fit/data"
OUT = ROOT / "dataset/processed/auxiliary_merged_resume_job_fit"
REPORTS = ROOT / "reports/auxiliary_preparation"
OUT.mkdir(parents=True, exist_ok=True); REPORTS.mkdir(parents=True, exist_ok=True)

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""): h.update(b)
    return h.hexdigest()

def norm_text(x):
    return re.sub(r"\s+", " ", str(x or "").strip().lower())

def safe_name(x): return re.sub(r"[^a-z0-9]+", "_", str(x).lower()).strip("_") or "empty"

def read_shard(path):
    table = pq.read_table(path)
    df = table.to_pandas(types_mapper=None)
    df.insert(0, "source_file", path.name)
    return table, df

def jsonable(x):
    if isinstance(x, dict): return {str(k): jsonable(v) for k,v in x.items()}
    if isinstance(x, (list, tuple)): return [jsonable(v) for v in x]
    if hasattr(x, "item"): return x.item()
    return x

train_paths = sorted(RAW.glob("train-*.parquet")); test_paths = sorted(RAW.glob("test-*.parquet"))
all_paths = train_paths + test_paths
schemas, frames, shard_stats = {}, [], []
for path in all_paths:
    table, df = read_shard(path)
    schemas[path.name] = str(table.schema)
    frames.append(df)
    shard_stats.append({"file": str(path.relative_to(ROOT)), "rows": len(df), "sha256": sha256(path), "columns": list(df.columns)})

all_df = pd.concat(frames, ignore_index=True)
required = ["resume", "jd", "label", "source", "resume_domain", "jd_domain"]
missing_required = [c for c in required if c not in all_df.columns]
if missing_required: raise ValueError(f"Missing required columns: {missing_required}")
all_df["resume_norm"] = all_df["resume"].map(norm_text)
all_df["jd_norm"] = all_df["jd"].map(norm_text)
all_df["resume_group"] = all_df["resume_norm"].map(lambda x: hashlib.sha256(x.encode()).hexdigest())
all_df["pair_hash"] = (all_df["resume_norm"] + "\\x1f" + all_df["jd_norm"]).map(lambda x: hashlib.sha256(x.encode()).hexdigest())
all_df["row_source_split"] = all_df["source_file"].map(lambda x: "test" if x.startswith("test-") else "train")

train = all_df[all_df.row_source_split == "train"].copy()
test = all_df[all_df.row_source_split == "test"].copy()
train_groups = sorted(train.resume_group.unique())
def bucket(group):
    n = int(hashlib.sha256(("auxiliary-v1:" + group).encode()).hexdigest()[:8], 16) % 100
    return "train" if n < 80 else ("validation" if n < 90 else "development")
train["split"] = train.resume_group.map(bucket)
test["split"] = "source_test_excluded"

keep = ["resume", "jd", "label", "source", "resume_domain", "jd_domain", "source_file", "row_source_split", "resume_group", "pair_hash", "split"]
for split in ["train", "validation", "development"]:
    part = train[train.split == split][keep]
    part.to_json(OUT / f"{split}.jsonl", orient="records", lines=True, force_ascii=False)
test[keep].to_json(OUT / "source_test_excluded.jsonl", orient="records", lines=True, force_ascii=False)

group_counts = train.groupby("resume_group").size()
exact_pair_dupes = int(train.pair_hash.duplicated(keep=False).sum())
cross_train_test_groups = len(set(train.resume_group) & set(test.resume_group))
label_counts = {str(k): int(v) for k,v in all_df.label.fillna("<missing>").value_counts(dropna=False).items()}
missingness = {c: int(all_df[c].isna().sum() + (all_df[c].astype(str).str.strip() == "").sum()) for c in required}
split_counts = {s: int((train.split == s).sum()) for s in ["train", "validation", "development"]}
split_groups = {s: int(train.loc[train.split == s, "resume_group"].nunique()) for s in ["train", "validation", "development"]}
overlap = {}
for a in ["train", "validation", "development"]:
    for b in ["train", "validation", "development"]:
        if a < b: overlap[f"{a}_vs_{b}"] = len(set(train.loc[train.split==a,"resume_group"]) & set(train.loc[train.split==b,"resume_group"]))

manifest = {
  "generated_at_utc": datetime.now(timezone.utc).isoformat(),
  "dataset": "merged_resume_job_fit",
  "purpose": "auxiliary text representation learning only",
  "raw_files": shard_stats,
  "raw_unchanged": True,
  "rows": {"all": int(len(all_df)), "train_source": int(len(train)), "source_test_excluded": int(len(test))},
  "columns": list(all_df.columns), "required_columns": required,
  "label_provenance": "source-provided labels; not mapped to primary high/medium/low targets and not used as supervised target labels for primary evaluation",
  "label_counts": label_counts, "missingness": missingness,
  "duplicates": {"exact_pair_duplicate_rows_train_source": exact_pair_dupes, "unique_resume_groups_train_source": int(train.resume_group.nunique()), "max_rows_per_resume_group": int(group_counts.max()), "cross_train_source_test_resume_group_overlap": cross_train_test_groups},
  "split_policy": "deterministic 80/10/10 hash bucket on normalized resume text; all identical normalized resumes remain in one split",
  "split_counts": split_counts, "split_resume_groups": split_groups, "split_group_overlap": overlap,
  "excluded": ["source_test is retained separately and excluded from auxiliary representation-learning splits", "empty resume text is retained but its group is explicitly auditable", "no candidate_matching or role_radar records used as labels"],
  "outputs": [str(p.relative_to(ROOT)) for p in sorted(OUT.glob("*.jsonl"))],
}
(REPORTS / "auxiliary_manifest.json").write_text(json.dumps(jsonable(manifest), indent=2), encoding="utf-8")
(OUT / "manifest.json").write_text(json.dumps(jsonable(manifest), indent=2), encoding="utf-8")

report = f"""# Auxiliary dataset preparation report

Generated: {manifest['generated_at_utc']}

## Decision

The auxiliary dataset is materialized and ready for text representation learning only. It is not merged into the primary `high`/`medium`/`low` target, and its labels are not ground truth for the primary model.

## Verified inventory

- Total rows: **{len(all_df):,}** ({len(train):,} train-source, {len(test):,} source-test)
- Required columns: `{', '.join(required)}`
- Label counts: `{label_counts}`
- Missingness in required columns: `{missingness}`
- Exact duplicate pair rows in train source: **{exact_pair_dupes:,}**
- Train-source unique normalized-resume groups: **{train.resume_group.nunique():,}**
- Maximum rows per resume group: **{group_counts.max():,}**
- Resume groups overlapping source train and source test: **{cross_train_test_groups:,}**; source test remains excluded.

## Leakage control and outputs

Normalized whitespace/case text is hashed into `resume_group`; identical normalized resumes cannot cross the deterministic 80/10/10 train/validation/development split. Pair hashes and source-file provenance are retained. Outputs are JSONL under `dataset/processed/auxiliary_merged_resume_job_fit/`; raw Parquet files were read only and SHA-256 recorded.

Split rows: `{split_counts}`. Split resume groups: `{split_groups}`. Cross-split group overlap: `{overlap}`.

## Dataset responsibilities

- `resume_posting_pairs`: primary supervised training and untouched held-out evaluation.
- `merged_resume_job_fit`: auxiliary text representation learning only; source labels are provenance metadata, not primary targets.
- `candidate_matching`: retrieval/features only; synthetic/generated matches are not supervised ground truth.
- `role_radar`: analysis/benchmarking only; not supervised ground truth.

## Reproduction

Run `python scripts/prepare_auxiliary.py` from the project root after installing dependencies from `scripts/requirements-auxiliary.txt`.
"""
(REPORTS / "AUXILIARY_PREPARATION_REPORT.md").write_text(report, encoding="utf-8")
print(json.dumps({"rows": len(all_df), "train_source": len(train), "source_test": len(test), "split_counts": split_counts, "label_counts": label_counts, "cross_source_test_groups": cross_train_test_groups}, indent=2))
