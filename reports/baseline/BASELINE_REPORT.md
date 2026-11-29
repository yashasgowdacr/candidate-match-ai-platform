# Primary-only baseline report

Model: **TF-IDF (1-2 gram, train-fitted) + multinomial LogisticRegression**

- Training rows: 13,152
- Classes: `high, low, medium`
- Auxiliary labels and data: not used.
- Held-out 747-row set: not read or evaluated.
- Vectorizer and classifier were fitted on the primary training split only.

## Metrics

| Split | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---:|---:|---:|---:|
| validation | 0.6734 | 0.6702 | 0.6719 | 0.6708 |
| development | 0.6758 | 0.6746 | 0.6794 | 0.6760 |

## Reproduction

Run `python scripts/train_baseline.py` from the project root. The model artifact is written under `models/baseline/`; metrics are written under `reports/baseline/metrics.json`.