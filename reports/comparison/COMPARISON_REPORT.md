# Primary model comparison

Validation macro-F1 selects each model configuration; development is a post-selection check.

| Model | Config | Val macro-F1 | Dev macro-F1 | Val accuracy | Fit seconds | Train-Val F1 gap |
|---|---|---:|---:|---:|---:|---:|
| logistic_regression | default | 0.6708 | 0.6760 | 0.6734 | 8.134 | 0.2478 |
| decision_tree | depth_20 | 0.4926 | 0.4945 | 0.4957 | 47.879 | 0.4010 |
| random_forest | 50_trees_leaf2 | 0.6070 | 0.5788 | 0.6125 | 2.942 | 0.3923 |
| xgboost | depth_4 | 0.5459 | 0.5638 | 0.5614 | 70.306 | 0.0815 |

## Protocol

- Primary train/validation/development splits only; the 747-row held-out file was not read.
- TF-IDF was fitted on the primary training split only and reused for all models.
- Auxiliary labels/data were not used as supervised targets.
- Metrics JSON contains per-class precision/recall/F1, confusion matrices, balanced accuracy, MCC, log loss, and multiclass OVR ROC-AUC where available.
- Reproduce with `python scripts/train_model_comparison.py` from the project root.