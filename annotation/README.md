# Human annotation workflow

This folder contains the retained annotation protocol and provenance manifest for the academic project. It is intentionally separate from `dataset/raw`, `dataset/processed`, `models`, and historical reports. No authoritative labels have been collected here, and the protocol is not an approval record.

Start with [ANNOTATION_PROTOCOL.md](ANNOTATION_PROTOCOL.md). The manifest records the current proposal status, source policy, validation entry point, and unresolved limitations.

Validate a file with:

```text
python scripts/validate_annotations.py annotation/synthetic/annotations_synthetic.csv
```

The included fixture is synthetic and exists only to exercise a disagreement plus completed adjudication. The validator checks required fields, allowed values, missingness, duplicate annotation IDs, reviewer independence, and adjudication completeness. It does not infer, assign, normalize, or overwrite labels.
