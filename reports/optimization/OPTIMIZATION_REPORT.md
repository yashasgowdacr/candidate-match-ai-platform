# Logistic Regression + TF-IDF optimization

Selection used validation macro-F1 only; development was evaluated once after selection.

- Baseline validation macro-F1: **0.6708**
- Best validation macro-F1: **0.6746**
- Development confirmation macro-F1: **0.6730**
- Experiments: 14 (3 failed)
- Optimized artifact: `models\optimization\primary_tfidf_logreg_optimized.joblib`

## Best configuration

```json
{
  "name": "word_1_2_min3_C2_l2",
  "analyzer": "word",
  "ngram_range": [
    1,
    2
  ],
  "min_df": 3,
  "max_df": 1.0,
  "sublinear_tf": true,
  "C": 2.0,
  "penalty": "l2",
  "solver": "lbfgs",
  "class_weight": null
}
```

## Policy

- Primary train/validation/development rows only; split counts and train-vs-evaluation resume-group boundaries were checked before tuning.
- Every TF-IDF vectorizer was fitted on training rows only.
- The 747-row held-out set was not referenced, read, inspected, or evaluated.
- Auxiliary data and labels were not used.
- Failed configurations, runtimes, validation metrics, and per-class reports are in `optimization_results.json`.

## Reproduction

Run `python scripts/optimize_logreg_tfidf.py` from the project root.