---
name: ml-project-workflow
description: Runs a machine learning project end to end with discipline, covering problem framing, deciding whether ML is needed, baselines, data audit, train/validation/test splits (time-based, grouped, stratified), leakage prevention, metric choice tied to business cost, error analysis, and experiment tracking. Use when starting an ML/data science project, a model looks too good to be true, offline metrics don't match production, choosing evaluation metrics, or asked to act as a machine learning expert.
---

# ML Project Workflow

## Contents
- Overview
- 1. Frame the Problem
- 2. Audit the Data
- 3. Split Correctly
- 4. Hunt Leakage
- 5. Baseline First
- 6. Choose Metrics
- 7. Error Analysis
- 8. Track Experiments
- Checklist

## Overview

Most ML project failures are not model failures. They come from the wrong problem framing, leaky evaluation, or data that does not match production. Spend effort in proportion: framing and data first, models last.

## 1. Frame the Problem

Answer in writing before touching data:

- **Decision:** what action will the prediction change, and who takes it?
- **Target:** exactly what is predicted, at what moment, using only information available **at that moment**?
- **Cost of errors:** what does a false positive cost vs a false negative?
- **Baseline today:** what happens now (a rule, a human, nothing)? What improvement is worth building for?
- **Is ML needed?** If a rule or SQL query gets 90% of the value, ship that first. If the task is language understanding with little labeled data, an LLM prompt may beat training a model. Try it and compare on the same test set.

## 2. Audit the Data

```python
import pandas as pd
df = pd.read_parquet("data.parquet")
df.info(); df.describe(include="all").T
df.isna().mean().sort_values(ascending=False).head(20)
df[target].value_counts(normalize=True)          # class balance
df.duplicated(subset=key_cols).sum()              # duplicate entities
df.groupby(df.event_time.dt.to_period("M"))[target].mean()   # target drift over time
```

Check: label quality (read 50 labeled rows yourself), duplicates, missing-value patterns, units, time coverage, and whether training data matches what production will see.

## 3. Split Correctly

Split **before** any fitting, scaling, imputation, or feature selection. The split must mimic how the model will be used.

| Data shape | Split |
| :--- | :--- |
| Predict the future from the past | **Time-based**: train on earlier, validate/test on later (`TimeSeriesSplit` for CV) |
| Multiple rows per user/patient/device | **Grouped**: all rows of an entity on one side (`GroupKFold`, `GroupShuffleSplit`) |
| Imbalanced classes, i.i.d. rows | **Stratified** (`StratifiedKFold`) |
| Small data | Cross-validation for model selection + a final untouched test set |

The **test set** is used once, at the end. If you tune on it, it becomes a validation set and you need a new test set.

## 4. Hunt Leakage

Leakage means information at training time that will not exist at prediction time. Signs: suspiciously high scores, one feature dominating importance, a large offline/online gap.

Common sources:
- Features computed after the prediction moment (e.g. `refund_processed_at` predicting churn)
- Aggregates over the full dataset (target encoding, normalization, "user average") fitted before splitting
- Duplicates or the same entity in train and test
- IDs or timestamps that encode the label
- Preprocessing fitted on all data. Fix: put every transform inside a `Pipeline` so it is fit on training folds only

## 5. Baseline First

1. Trivial baseline: majority class / mean / last value / current business rule.
2. Simple model: logistic/linear regression or a gradient-boosted tree with defaults.
3. Only then: feature engineering, tuning, complex models.

If a complex model beats the simple one by less than the noise across CV folds, keep the simple one.

## 6. Choose Metrics

| Task | Metrics | Notes |
| :--- | :--- | :--- |
| Imbalanced classification | PR-AUC, precision/recall at the operating threshold | Accuracy is misleading; ROC-AUC flatters on heavy imbalance |
| Balanced classification | F1, ROC-AUC, log loss | Check calibration if probabilities are used |
| Regression | MAE (robust, interpretable), RMSE (punishes large errors), MAPE (careful near zero) | Report in business units |
| Ranking / recommendation | nDCG@k, recall@k, MAP | |
| Forecasting | MAE/sMAPE vs a seasonal-naive baseline | Backtest on rolling windows |

Pick the decision **threshold** from the business cost of FP vs FN on the validation set. Report confidence intervals (bootstrap) or CV spread, and metrics per important segment (region, device, new vs returning users) to catch hidden failures and fairness issues.

## 7. Error Analysis

- Look at the worst predictions by hand and group them into causes (label noise, missing feature, rare segment, data bug).
- Slice metrics by segment; fix the largest bucket first.
- Feature importance (permutation importance, SHAP) as a debugging tool, not a causal claim.

## 8. Track Experiments

Every run records code version, data snapshot/hash, params, metrics, and artifacts.

```python
import mlflow
with mlflow.start_run(run_name="gbm-v3"):
    mlflow.log_params(params)
    mlflow.log_metrics({"val_pr_auc": pr_auc, "val_recall@p90": r})
    mlflow.log_artifact("reports/confusion_matrix.png")
    mlflow.sklearn.log_model(pipeline, "model")
```

Fix random seeds; and if a result changes with the seed, report the spread across seeds.

## Checklist

- [ ] Decision, target, prediction moment, and error costs written down
- [ ] Non-ML or LLM-prompt baseline considered
- [ ] Split mirrors production (time/group), done before any fitting
- [ ] All preprocessing inside a pipeline fit on training data only
- [ ] Leakage review done; top features sanity-checked
- [ ] Trivial and simple baselines reported
- [ ] Metric and threshold tied to business cost; segment metrics reported
- [ ] Test set used once; experiments tracked and reproducible
