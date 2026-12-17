---
name: rag-evaluation
description: Builds evaluation for RAG and LLM features, covering golden datasets, retrieval metrics (recall@k, MRR, nDCG), answer metrics (faithfulness/groundedness, correctness, citation accuracy), LLM-as-judge with calibration, and regression gates in CI. Use when asked whether a RAG system is good, comparing chunking/embedding/reranker/prompt/model options, setting up evals, LLM-as-judge, Ragas/DeepEval/promptfoo, or preventing quality regressions.
---

# RAG Evaluation

## Contents
- Overview
- Build the Golden Set
- Retrieval Metrics
- Answer Metrics
- LLM-as-Judge Done Right
- Running Experiments
- Regression Gates
- Production Feedback Loop
- Pitfalls

## Overview

Without an eval set, every RAG change is a vibe check. A small, honest golden set (50–200 questions) beats a large synthetic one you never read. Evaluate retrieval and generation **separately**, so you know which half to fix.

## Build the Golden Set

Each item:

```json
{
  "id": "leave-007",
  "question": "Berapa hari cuti tahunan untuk karyawan baru?",
  "relevant_doc_ids": ["drive:handbook-2026#leave"],
  "reference_answer": "12 hari per tahun, berlaku setelah masa percobaan 3 bulan.",
  "tags": ["policy", "id", "single-hop"]
}
```

Sources, best first:
1. **Real user questions** from logs, support tickets, or interviews, labeled with the correct document(s).
2. **Expert-written** questions covering important and tricky areas.
3. **Synthetic** (LLM generates questions from chunks). Cheap, but biased toward wording that matches the chunk. Review and edit them, and never use them as the only source.

Cover: single-hop, multi-hop, exact identifiers, questions in each language your users use, follow-ups, and **unanswerable** questions (the right answer is "not found"). Freeze it, version it, and add every production failure you fix.

## Retrieval Metrics

Computed from ranked chunk/doc IDs vs `relevant_doc_ids`. No LLM needed: fast, cheap, deterministic.

```python
def recall_at_k(retrieved, relevant, k):
    return len(set(retrieved[:k]) & set(relevant)) / len(relevant)

def mrr(retrieved, relevant):
    for i, d in enumerate(retrieved, 1):
        if d in relevant:
            return 1 / i
    return 0.0
```

- **recall@k** (k = number of chunks you actually send to the LLM): the primary metric. If the answer is not retrieved, generation cannot succeed.
- **MRR / nDCG@k**: ranking quality, useful when tuning rerankers.
- Label at the **document or section** level, not exact chunk ID, so re-chunking does not invalidate labels.

## Answer Metrics

| Metric | Question it answers | How |
| :--- | :--- | :--- |
| **Faithfulness / groundedness** | Is every claim supported by the retrieved context? | LLM judge, claim-by-claim |
| **Correctness** | Does it match the reference answer? | LLM judge vs reference, or exact match for short facts |
| **Citation accuracy** | Do cited sources actually support the claim? | Programmatic ID check + LLM judge |
| **Abstention** | On unanswerable questions, did it decline? | Rule or judge |
| **Format/language** | Right language, length, structure | Programmatic checks |

Frameworks such as Ragas, DeepEval, and promptfoo implement these. They are fine to use, but read their judge prompts, pin versions, and still look at the outputs.

## LLM-as-Judge Done Right

```
You are grading an answer against a reference.
Question: {q}
Reference answer: {ref}
Candidate answer: {ans}

Is the candidate factually consistent with the reference and does it answer the question?
Think briefly, then output JSON: {"reasoning": "...", "verdict": "pass" | "fail"}
```

- Prefer **binary pass/fail** with explicit criteria over 1–10 scores, which are noisy and drift.
- **Calibrate:** hand-label 30–50 items, run the judge, and measure agreement. Below ~85% agreement, fix the rubric before trusting it.
- Use a strong model as judge, fix its version, and set temperature to 0 (or the lowest the API allows).
- Judges favor longer answers and their own model family. Control for length and do not judge a model only with itself.
- Re-check judge agreement whenever you change the judge model or rubric.

## Running Experiments

1. Change **one** variable (chunk size, embedding model, k, reranker, prompt, model).
2. Run the full golden set and record config + metrics + per-item results:
   ```
   run_id | chunker | emb_model | k | reranker | prompt_v | llm | recall@5 | faithfulness | correctness | p95_ms | $/1k q
   ```
3. Compare per item, not just averages: which questions flipped from pass to fail?
4. Small sets are noisy. A 2-point change on 50 questions is usually one question. Look at the flips.

## Regression Gates

Run in CI when prompts, retrieval config, or models change:

```yaml
- name: RAG eval
  run: python eval/run.py --set eval/golden_v3.jsonl --out eval/results.json
- name: Gate
  run: python eval/gate.py --min-recall-at-5 0.85 --min-faithfulness 0.90 --max-regressions 2
```

Cache LLM calls by input hash so unchanged items do not cost money on every run.

## Production Feedback Loop

- Log query, retrieved IDs + scores, prompt version, answer, latency, cost, and user feedback (thumbs, edits, escalations), with PII handled per policy.
- Weekly: sample failures and low-score queries, label them, add them to the golden set, fix, and re-run.
- Track the "not found" rate and zero-result retrievals. A spike usually means an ingestion problem.

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Only synthetic questions generated from the chunks themselves | Mix in real and expert questions; synthetic inflates recall |
| One aggregate "quality score" | Separate retrieval and answer metrics |
| Judge never validated against humans | Calibrate on hand labels |
| No unanswerable questions | Add them, since hallucination shows up there |
| Eval set tuned until it passes, then frozen forever | Keep adding real failures; hold out a test split |
