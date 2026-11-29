# Final model selection

The frozen final candidate is the baseline Logistic Regression pipeline. The optimized candidate improved validation macro-F1 from 0.6708 to 0.6746, but its single permitted development confirmation was 0.6730 versus 0.6760 for baseline. This fails the documented generalization confirmation criterion, so the baseline is retained. No further model changes are permitted after this selection.

Artifact: `models/final/primary_tfidf_logreg_frozen_baseline.joblib`
Config record: `models/final/frozen_model_config.json`
