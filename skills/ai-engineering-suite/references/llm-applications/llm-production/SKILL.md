---
name: llm-production
description: Runs LLM features in production reliably and affordably, covering model selection and routing, prompt caching, response caching, streaming, timeouts/retries/backoff, rate limits, fallbacks, tracing and cost observability, prompt/model versioning, guardrails, and PII handling. Use when an LLM feature is slow or expensive, hits 429/529/overloaded errors, needs monitoring, is being launched to users, or when choosing between models for cost vs quality.
---

# LLM in Production

## Contents
- Overview
- Model Selection and Routing
- Cost Control
- Latency
- Reliability
- Observability
- Versioning and Rollout
- Guardrails and Data Handling
- Launch Checklist

## Overview

An LLM call is a slow, metered, occasionally failing, non-deterministic network dependency. Engineer it like one: budgets, timeouts, retries, fallbacks, caching, tracing, and an eval gate before every change.

## Model Selection and Routing

1. Start with the **most capable** model to prove the task is solvable and build the eval set.
2. Then try cheaper/faster models on the same eval. Keep the cheapest one that passes.
3. Route by difficulty if traffic is mixed: a small model for classification/extraction, a large one for reasoning. A cheap classifier or rules can pick the route.
4. Pin exact model versions; check the provider's current model list and deprecation dates rather than hard-coding from memory.

## Cost Control

`cost ≈ requests × (input_tokens × in_price + output_tokens × out_price)`. Usually input tokens dominate (long system prompts, RAG context, chat history).

| Lever | Effect |
| :--- | :--- |
| **Prompt caching** (provider-side prefix cache) | Large discount and lower latency on repeated prefixes. Order prompts stable → variable: tools, system, documents, then history, then the new message |
| **Response caching** | Exact-match cache keyed by `hash(model, prompt_version, input)` for deterministic tasks |
| **Trim context** | Fewer, better RAG chunks (rerank); summarize old chat turns; drop unused tool definitions |
| **Cap output** | Set `max_tokens`; ask for concise formats |
| **Batch APIs** | Offline jobs (backfills, evals, ingestion enrichment) at a discount with higher latency |
| **Smaller model for easy steps** | See routing |

Track **cost per successful task**, not just per call. Retries and agent loops multiply cost.

## Latency

- **Stream** responses to users; time-to-first-token matters more than total time.
- Run independent calls (retrieval + classification, parallel tool calls) concurrently.
- Prompt caching reduces time-to-first-token on long prompts.
- Reduce output length; output tokens are the slow part.
- Measure p50/p95 per step (retrieval, rerank, LLM) before optimizing.

## Reliability

```python
import random, time

RETRYABLE = {408, 429, 500, 502, 503, 504, 529}

def call_with_retry(fn, max_attempts=4, base=1.0, timeout=60):
    for attempt in range(max_attempts):
        try:
            return fn(timeout=timeout)
        except ApiError as e:
            if e.status not in RETRYABLE or attempt == max_attempts - 1:
                raise
            retry_after = e.headers.get("retry-after")
            delay = float(retry_after) if retry_after else base * 2 ** attempt + random.uniform(0, 1)
            time.sleep(delay)
```

- Official SDKs already retry common errors. Configure their `max_retries`/timeout instead of wrapping twice.
- Set explicit **timeouts**; streaming calls need an idle timeout too.
- **Fallbacks:** on sustained failure, switch to a secondary model/provider (and re-run your eval on it in advance) or degrade gracefully (cached answer, "try again", human handoff).
- Rate limits: client-side concurrency limit / token bucket per API key; queue background work.
- Handle refusals, truncated outputs (`max_tokens` stop reason), and empty responses explicitly.

## Observability

Log/trace per request (OpenTelemetry GenAI conventions or an LLM tracing tool such as Langfuse, LangSmith, or Phoenix):

```
trace_id, user/tenant (hashed), feature, model, prompt_version, input_tokens, output_tokens,
cached_tokens, latency_ms, ttft_ms, stop_reason, tool_calls, retrieval_ids, cost_usd, error, feedback
```

Dashboards: cost per day/feature/tenant, p95 latency, error rate by type, cache hit rate, stop-reason distribution, user feedback rate. Alert on cost anomalies and on error spikes.

## Versioning and Rollout

- Treat prompt, model, retrieval config, and tool definitions as **code**: versioned, reviewed, eval-gated in CI.
- Roll out behind a feature flag; A/B or shadow traffic for big changes; compare online metrics (feedback, task success, escalation rate).
- Keep the previous version deployable for instant rollback.

## Guardrails and Data Handling

- **Input:** length limits, rate limits per user, and optional moderation/classification for abuse.
- **Output:** schema validation, PII/secret scan before display or storage, sanitize before rendering (no raw HTML, no auto-loading external images from model output).
- **Prompt injection:** retrieved and tool content is untrusted; limit tool privileges (see `security-guard-suite`).
- **PII:** minimize what is sent; check provider data-retention/training settings; redact logs; honor deletion requests across logs, caches, and vector indexes.
- Write down the failure UX: what users see when the model is down, wrong, or refuses.

## Launch Checklist

- [ ] Eval set passes at target thresholds on the pinned model version
- [ ] Timeouts, retries with backoff, and a fallback path tested
- [ ] `max_tokens`, step budgets, and per-user rate limits set
- [ ] Prompt caching ordered correctly; cache hit rate visible
- [ ] Tracing with tokens, cost, latency, and prompt version per request
- [ ] Cost alert and budget cap configured
- [ ] Output validated and sanitized before display or action
- [ ] PII handling and retention reviewed
- [ ] Feature flag + rollback path ready
