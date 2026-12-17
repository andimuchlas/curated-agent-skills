---
name: mlops-serving-and-monitoring
description: Takes trained models to production, covering packaging, batch vs online serving (FastAPI, BentoML, vLLM/TGI for LLMs, ONNX), model registry and versioning, training-serving skew, shadow/canary rollout, data and prediction drift monitoring (PSI, KS), delayed-label performance tracking, and retraining triggers. Use when deploying an ML model, building an inference API, serving an open-weight LLM, monitoring a model in production, detecting drift, or setting up retraining.
---

# MLOps: Serving and Monitoring

## Contents
- Overview
- Batch or Online?
- Packaging and Registry
- Online Serving
- Serving LLMs
- Training-Serving Skew
- Rollout
- Monitoring
- Retraining
- Checklist

## Overview

A model in production is a service whose correctness silently decays as the world changes. Deploy it with the same rigor as code (versioned, tested, canaried, rollback-able) and monitor inputs and outputs, not just uptime. Keep the stack as boring as possible.

## Batch or Online?

| Batch (scheduled job writes predictions to a table) | Online (request/response API) |
| :--- | :--- |
| Predictions needed hourly/daily (churn scores, recommendations refresh) | Prediction depends on request-time data (fraud at checkout, search ranking) |
| Simple: a cron/Airflow job + DB table | Needs latency budget, autoscaling, fallbacks |
| Easy to backfill and audit | Harder to debug; log every request |

Default to **batch** unless request-time features are essential.

## Packaging and Registry

- Artifact = the **whole pipeline** (preprocessing + model) + its exact dependency versions + input schema + metrics + training data reference.
- Register versions in a model registry (MLflow Model Registry, a cloud registry, or at minimum versioned object storage plus a metadata file). Promote via aliases/stages (`staging` → `production`), never by overwriting files.
- Containerize the serving code with pinned versions; build once, promote the same image.
- For portability or CPU speed, consider exporting to ONNX and serving with ONNX Runtime. Verify outputs match the original within tolerance.

## Online Serving

```python
from fastapi import FastAPI
from pydantic import BaseModel
import joblib, time, logging

app = FastAPI()
model = joblib.load("model.joblib")            # load once at startup, not per request
MODEL_VERSION = "churn-gbm:7"

class Features(BaseModel):
    tenure_months: int
    plan: str
    monthly_spend: float

@app.post("/predict")
def predict(f: Features):
    t = time.perf_counter()
    proba = float(model.predict_proba([f.model_dump()])[0, 1])   # adapt input shape to your pipeline
    logging.info({"model": MODEL_VERSION, "input": f.model_dump(), "proba": proba,
                  "ms": (time.perf_counter() - t) * 1000})
    return {"probability": proba, "model_version": MODEL_VERSION}

@app.get("/health")
def health():
    return {"ok": True, "model_version": MODEL_VERSION}
```

- Validate inputs with a schema; reject or flag out-of-range values.
- Return the model version with every prediction; log inputs and outputs (with PII policy) for monitoring and future training.
- Define a **fallback** (rule-based score, cached prediction) for when the model service fails.
- Tools like BentoML, Ray Serve, or KServe help with batching/scaling. Adopt them when a plain FastAPI container is no longer enough.

## Serving LLMs

- Hosted API first unless you have a cost, privacy, or latency reason to self-host.
- Self-hosting open-weight models: use an inference engine with continuous batching and paged KV cache (vLLM, TGI, SGLang) behind an OpenAI-compatible endpoint; Ollama/llama.cpp for local/dev.
- Size GPU memory for weights + KV cache at your max context × concurrency; quantize (AWQ/GPTQ/FP8) to fit.
- Load-test tokens/sec and p95 latency at realistic concurrency before launch.

## Training-Serving Skew

The most common silent production bug: features computed differently in training and serving.

- Share one feature-computation code path (or a feature store) between training and serving.
- Log serving-time features and periodically recompute them offline to compare.
- Keep the same handling of missing values, categories unseen in training, units, and time zones.

## Rollout

1. **Offline:** new model beats current on the same test set and segment metrics.
2. **Shadow:** new model scores live traffic, predictions logged but not used. Compare distributions and latency.
3. **Canary / A-B:** small % of traffic acts on the new model; compare business metrics.
4. **Full rollout** with one-command rollback to the previous registry version.

## Monitoring

| Signal | How | Alert when |
| :--- | :--- | :--- |
| Service health | Latency p95, error rate, throughput | Standard SLOs |
| Input data quality | Schema violations, null rate, out-of-range values | Spike vs baseline |
| Feature drift | PSI or KS test per feature vs training distribution | PSI > 0.2 on important features (0.1–0.2 = watch) |
| Prediction drift | Distribution of scores/classes over time | Significant shift |
| Performance | Metrics once labels arrive (often delayed) | Drops below agreed threshold |
| Business KPI | The decision's outcome (fraud losses, conversion) | Trend break |

```python
import numpy as np
def psi(expected, actual, bins=10):
    edges = np.unique(np.quantile(expected, np.linspace(0, 1, bins + 1)))
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(np.clip(actual, edges[0], edges[-1]), edges)[0] / len(actual)
    e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
    return float(np.sum((a - e) * np.log(a / e)))
```

Libraries like Evidently or NannyML produce these reports. Drift alone is not a reason to retrain; check whether performance actually dropped.

## Retraining

- Trigger on schedule (if data changes steadily), on performance drop (when labels are available), or on significant drift plus a performance proxy.
- Retraining is an automated pipeline: fetch data snapshot → train → evaluate against current production model on the same recent test window → register → human or automated promotion gate.
- Never auto-promote without the eval gate. Keep the last good version ready to roll back.

## Checklist

- [ ] Batch vs online chosen deliberately
- [ ] Whole pipeline + dependencies + schema versioned in a registry
- [ ] Input validation, model version in responses, prediction logging
- [ ] Fallback path when the model is unavailable
- [ ] Training-serving feature parity verified
- [ ] Shadow/canary rollout with rollback
- [ ] Data quality, drift, and delayed-label performance monitored with alerts
- [ ] Retraining pipeline gated by evaluation against production
