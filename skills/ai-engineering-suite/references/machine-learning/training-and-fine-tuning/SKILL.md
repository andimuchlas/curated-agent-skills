---
name: training-and-fine-tuning
description: Trains and tunes models correctly, covering scikit-learn Pipelines with ColumnTransformer, gradient boosting (LightGBM/XGBoost/CatBoost) for tabular data, hyperparameter search without test leakage, class imbalance, PyTorch training-loop sanity checks, and LLM fine-tuning with LoRA/QLoRA (data format, when not to fine-tune). Use when training a classifier or regressor, tuning hyperparameters, a neural net won't converge, or deciding whether and how to fine-tune an LLM.
---

# Training and Fine-Tuning

## Contents
- Overview
- Tabular Data: Pipelines and Gradient Boosting
- Hyperparameter Search
- Class Imbalance
- Deep Learning Sanity Checks
- LLM Fine-Tuning: Decide First
- LoRA / QLoRA Recipe
- Checklist

## Overview

Pick the model family by data type: **tabular → gradient-boosted trees**; images/audio/text → pretrained deep models, fine-tuned or used as feature extractors; language tasks with little data → prompt an LLM first. Read `ml-project-workflow` first for splits, leakage, and metrics.

## Tabular Data: Pipelines and Gradient Boosting

Every transform lives inside the pipeline so cross-validation fits it on training folds only.

```python
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.ensemble import HistGradientBoostingClassifier

pre = ColumnTransformer([
    ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=20), cat_cols),
])
model = Pipeline([("pre", pre), ("clf", HistGradientBoostingClassifier(random_state=42))])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_validate(model, X_train, y_train, cv=cv, scoring=["average_precision", "roc_auc"])
```

- Trees do not need scaling; keep the pipeline anyway for imputation and encoding consistency.
- LightGBM, XGBoost, and CatBoost are usually the strongest tabular learners. CatBoost handles categoricals natively. Use early stopping on a validation fold, never on the test set.
- Save the **whole pipeline** (`joblib.dump(model, ...)`), not just the estimator, so serving applies identical preprocessing.

## Hyperparameter Search

- Tune on CV/validation only. Use nested CV or a held-out test set for the final estimate.
- Random search or Bayesian optimization (e.g. Optuna) beats grid search for more than 2–3 parameters.
- Tune the few parameters that matter (trees: learning rate, number of trees via early stopping, depth/leaves, min child samples, subsampling, regularization).
- Stop when gains are within the CV standard deviation.

## Class Imbalance

1. Use the right metric (PR-AUC, recall at precision) and tune the **decision threshold** first. Often that is enough.
2. Class weights (`class_weight="balanced"`, `scale_pos_weight`).
3. Resampling (undersample majority / SMOTE) **inside** CV folds only, never before splitting.
4. If probabilities are used downstream, calibrate (`CalibratedClassifierCV`) and check reliability curves.

## Deep Learning Sanity Checks

Before long training runs:

1. **Overfit one batch**: loss should go to ~0 on a single small batch. If not, there is a bug (labels, loss, shapes, learning rate).
2. Check the initial loss matches expectation (e.g. `ln(num_classes)` for softmax cross-entropy).
3. Visualize a few inputs **after** the data pipeline/augmentation, with their labels.
4. Learning-rate range test; use warmup plus cosine/linear decay; AdamW is a sane default.
5. Watch train vs val loss curves: diverging means overfitting (more data/augmentation/regularization); both high means underfitting (bigger model, train longer, fix features).
6. Remember `model.eval()` and `torch.no_grad()` for evaluation; set seeds; log gradient norms if training is unstable; use mixed precision on supported GPUs.

Start from a **pretrained** model whenever one exists for the modality.

## LLM Fine-Tuning: Decide First

| Need | Better first option |
| :--- | :--- |
| Model lacks knowledge of your documents | **RAG**. Fine-tuning is poor at injecting facts and goes stale |
| Output format/style inconsistent | Better prompt + examples + structured output |
| Task works with a large model but is too slow/expensive | **Fine-tune a smaller model** on the large model's outputs (distillation). A good reason |
| Consistent domain style/tone, classification, or extraction at high volume | Fine-tuning can win; measure against prompting |
| Low-resource language performance | Fine-tuning or continued pretraining can help; first test multilingual models with prompting |

Fine-tune only with an eval set showing prompting/RAG is insufficient, and at least hundreds (ideally thousands) of high-quality examples.

## LoRA / QLoRA Recipe

Data: chat-formatted JSONL matching the model's chat template, deduplicated, reviewed, with a held-out eval split.

```json
{"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
```

Setup with Hugging Face `transformers` + `peft` (+ `trl` for SFT). These APIs evolve quickly, so check the installed versions' docs.

```python
from peft import LoraConfig
from transformers import BitsAndBytesConfig
import torch

bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_compute_dtype=torch.bfloat16)          # QLoRA: 4-bit base model
lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05,
                  target_modules="all-linear", task_type="CAUSAL_LM")
# Load the base model with quantization_config=bnb, then train with trl's SFTTrainer(peft_config=lora, ...)
```

Starting points: rank 8–32, learning rate ~1e-4 to 2e-4, 1–3 epochs (more epochs overfit small datasets), loss on assistant tokens only. Evaluate checkpoints on the held-out set **and** a general-capability spot check to catch catastrophic forgetting. Merge adapters or serve them with an engine that supports LoRA adapters (e.g. vLLM). Hosted fine-tuning APIs from model providers avoid the infrastructure entirely; compare cost.

## Checklist

- [ ] Model family matches data type; simple baseline beaten by more than CV noise
- [ ] All preprocessing inside a pipeline; whole pipeline saved
- [ ] Hyperparameters tuned on validation/CV only
- [ ] Imbalance handled via metric, threshold, and weights before resampling
- [ ] DL: one-batch overfit test passed before full training
- [ ] LLM fine-tuning justified against prompting/RAG with an eval set
- [ ] Fine-tuned model evaluated on held-out data and general capability
