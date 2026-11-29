# Held-out Dataset Discrepancy Resolution

Status: **RESOLVED — 747 logical records confirmed; label provenance remains non-ground-truth**

## Scope and safety

This investigation now parses the CSV with quote-aware CSV semantics for row counting and label counts. It does not generate predictions or load a model. The raw and existing processed CSVs were not modified.

## Findings

The dataset README identifies this path as the authoritative `heldout_scraped_2026-10` test source and declares 747 pairs:

`dataset/raw/resume_posting_pairs/heldout_scraped/2026-10/pair_dataset_resume_first_jev-1.13_q1_cap10_minp0.6_rw50_pw30_unbalanced.csv`

That exact file is present locally. It has 4,066 physical lines because text fields contain embedded newlines, but quote-aware parsing gives 747 logical data rows, 33 columns, and a `fit` column. The processed file:

`dataset/processed/evaluation_holdout/resume_posting_pairs_heldout.csv`

has the same bytes, header, logical row count, and SHA-256, so it is an exact byte-identical copy of the raw file. The earlier blocker counted physical lines as rows; that was incorrect for this quoted CSV.

The README documents `fit` as the high/medium/low label. The documented upstream URL and checked upstream revisions are byte-identical to the local artifact with SHA-256 `bdadd840b2ba2fef10157fed9e17c2c35eff79d9112372663b69d0d05075a64f`.

The repository directory is not a Git checkout, and no `.git` directory or alternate 747-row copy was found in the searched project/working folders. Upstream Hugging Face history is available and was checked: the file was introduced by commit `e3108d233e41347a9bd45aba1757a920729488d6` (2026-10-16), titled “Add the HELDOUT_scraped 2026-10 pair set (747 pairs)”. The file object at that commit is already the same 4,331,231-byte artifact (`a543bb1ed8870699da17b587ade1ebe66d3ef0a6`) with 4,065 data rows and `fit`. Later commits do not replace that file object. No upstream revision exposes a separate 747-row file, no 747-row checksum was found, and no separate 747-row download was identified.

## Decision

The row-count issue is resolved. Do not reconstruct, filter, or relabel. The held-out file may be used only as a historical/secondary evaluation of the same LLM-judged target, not as independently verified hiring ground truth. It must remain excluded from training.

The remaining evidence needed for a defensible final test is human-reviewed suitability judgments (or observed hiring outcomes) on candidates and jobs not used in training, with group-disjoint identifiers and a recorded annotation protocol.

## Reproduction

Run `python scripts/resolve_holdout_discrepancy.py` from the project root. It records metadata in `dataset/processed/evaluation_holdout/manifest.json` and `reports/heldout_discrepancy_resolution/resolution_manifest.json` without parsing held-out records.
