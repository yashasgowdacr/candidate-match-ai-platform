# Validation/development error analysis and final selection

## Scope and policy

Validation predictions were generated from models fitted on training rows only. Development metrics are reported from the already-permitted single confirmation step; no retraining or tuning was performed after development. The untouched 747-row held-out set was not referenced, read, inspected, or evaluated. Raw data were not modified.

## Model comparison

| Model | Validation macro-F1 | Development macro-F1 | Validation accuracy | Development accuracy |
|---|---:|---:|---:|---:|
| baseline | 0.6708 | 0.6760 | 0.6734 | 0.6758 |
| optimized | 0.6746 | 0.6730 | 0.6770 | 0.6727 |

The optimized configuration wins validation narrowly (+0.0038 macro-F1) but is below the baseline on development (0.6730 vs 0.6760). Under the documented criterion, this does not confirm improved generalization. The baseline is therefore frozen.

## Per-class validation metrics

### Baseline

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| high | 0.7022 | 0.7177 | 0.7099 | 542 |
| medium | 0.5909 | 0.5589 | 0.5744 | 535 |
| low | 0.7175 | 0.7390 | 0.7281 | 567 |

### Optimized

| Class | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| high | 0.7052 | 0.7196 | 0.7123 | 542 |
| medium | 0.5965 | 0.5664 | 0.5810 | 535 |
| low | 0.7204 | 0.7407 | 0.7304 | 567 |

## Confusion patterns

See `confusion_matrix_baseline.csv` and `confusion_matrix_optimized.csv`. Medium is the weakest class for both models; errors involving medium are the dominant ambiguity pattern. This is descriptive, not causal.

## Redacted error review

Ten validation errors are included in `error_analysis.json`; all validation errors are in `validation_errors_redacted.csv`. At least five examples were inspected. Excerpts are redacted and limited. Cause labels are only record-supported when the stored coverage/experience fields provide evidence; otherwise they are labeled as ambiguous text-only boundaries.

## Reproduction

Run `python scripts/error_analysis_and_selection.py` from the project root. The script reads only the primary processed file and the two existing model artifacts; it does not access the held-out path.