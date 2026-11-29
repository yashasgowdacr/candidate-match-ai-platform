# Human annotation workflow

This folder contains a proposed, human-reviewed data-collection workflow. It is intentionally separate from `dataset/raw`, `dataset/processed`, `models`, and historical reports. No authoritative labels have been collected here.

Start with [ANNOTATION_PROTOCOL.md](ANNOTATION_PROTOCOL.md), then use [REVIEWER_GUIDE.md](REVIEWER_GUIDE.md) and the CSV template. Obtain domain-owner approval for the rubric, reviewer qualifications, privacy handling, and split manifest before production collection. Keep independent reviews blinded and preserve original rows through adjudication.

Validate a file with:

```text
python scripts/validate_annotations.py annotation/synthetic/annotations_synthetic.csv
```

The included fixture is synthetic and exists only to exercise a disagreement plus completed adjudication. The validator checks required fields, allowed values, missingness, duplicate annotation IDs, reviewer independence, and adjudication completeness. It does not infer, assign, normalize, or overwrite labels.
