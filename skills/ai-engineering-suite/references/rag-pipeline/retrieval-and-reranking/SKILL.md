---
name: retrieval-and-reranking
description: Implements the query side of RAG, covering hybrid search (BM25/full-text + vector with Reciprocal Rank Fusion), query rewriting and decomposition, metadata filtering, reranking with cross-encoders, MMR diversity, context assembly with citations, and "no answer" handling. Use when RAG answers miss information that exists in the corpus, exact terms (codes, names, IDs) are not found, answers lack citations, or when adding a reranker or hybrid search.
---

# Retrieval and Reranking

## Contents
- Overview
- Retrieval Pipeline
- Hybrid Search with RRF
- Query Transformation
- Reranking
- Context Assembly and Citations
- Generation Prompt
- Diagnosing Failures
- Checklist

## Overview

Most "the LLM hallucinated" bugs in RAG are retrieval bugs: the right chunk was never in the context. Fix retrieval first, measured by recall@k on a golden set (see `rag-evaluation`), and only then tune the generation prompt.

## Retrieval Pipeline

```
query → (rewrite / expand) → [vector top-50] ┐
                            → [keyword top-50] ┴→ RRF fuse → rerank → top 5–8 → assemble context → LLM
                    (tenant/ACL filters applied in both searches)
```

Start with vector-only top-k=5 as the baseline. Add each stage only when the eval shows it helps.

## Hybrid Search with RRF

Vector search misses exact tokens: product codes, error codes, names, legal article numbers, acronyms. Keyword search (BM25 / Postgres full-text) catches them. Fuse rankings, not raw scores, because the scales are incomparable.

```python
def rrf(result_lists, k=60):
    scores = {}
    for results in result_lists:
        for rank, doc_id in enumerate(results):
            scores[doc_id] = scores.get(doc_id, 0.0) + 1.0 / (k + rank + 1)
    return sorted(scores, key=scores.get, reverse=True)

fused = rrf([vector_ids, keyword_ids])[:30]
```

Keyword side in Postgres (`simple` config avoids English stemming on Indonesian text; for real stemming use a dedicated search engine):

```sql
SELECT id FROM chunks
WHERE tenant_id = $2 AND tsv @@ websearch_to_tsquery('simple', $1)
ORDER BY ts_rank_cd(tsv, websearch_to_tsquery('simple', $1)) DESC
LIMIT 50;
```

Qdrant (sparse vectors) and most search engines offer built-in hybrid queries. Prefer the built-in when available.

## Query Transformation

Use only when the eval shows the raw query underperforms. Each technique adds an LLM call of latency.

| Technique | When |
| :--- | :--- |
| **Conversational rewrite** | Multi-turn chat: rewrite "what about the second one?" into a standalone question using history. Almost always needed in chat. |
| **Multi-query** | Short or ambiguous queries: generate 3 paraphrases, retrieve for each, fuse with RRF |
| **Decomposition** | Multi-hop questions ("compare policy A and B"): split into sub-questions, retrieve each |
| **HyDE** | Query and documents phrased very differently: embed a hypothetical answer instead of the question |
| **Metadata extraction** | "Policies updated in 2026" → structured filter `updated_at >= 2026-01-01` plus a semantic query |
| **Cross-lingual** | Query in Indonesian, docs in English (or vice versa) with a weak multilingual model: translate the query too |

## Reranking

A reranker (cross-encoder) reads query and chunk **together**, which is much more accurate than embedding similarity but too slow for the whole corpus. Retrieve wide (30–50), rerank, keep the top 5–8.

```python
from sentence_transformers import CrossEncoder

reranker = CrossEncoder("BAAI/bge-reranker-v2-m3")          # multilingual
scores = reranker.predict([(query, c.text) for c in candidates])
top = [c for _, c in sorted(zip(scores, candidates), key=lambda x: x[0], reverse=True)][:6]
```

Hosted rerank APIs work the same way. Measure the latency budget: reranking 50 candidates on CPU can take hundreds of ms.

**Score threshold:** if the best rerank score is below a threshold tuned on the eval set, treat it as "no relevant context" and say so instead of answering.

**Diversity:** if the top results are near-duplicates (same paragraph from several versions), apply MMR or dedupe by `doc_id`/section before taking the top N.

## Context Assembly and Citations

- Order chunks by relevance. For long contexts put the most relevant first, and keep total context well within the window.
- Merge adjacent chunks from the same section into one block. Fetch the parent section when using small-to-big.
- Give each block an ID and source so the model can cite:

```xml
<source id="S1" title="Employee Handbook 2026 › Leave" uri="https://...">
...chunk text...
</source>
```

- Validate citations after generation: every `[S#]` must exist in the provided sources. Strip or flag answers citing nothing.

## Generation Prompt

```
Answer the question using only the sources below. Cite sources as [S1], [S2] after each claim.
If the sources do not contain the answer, say you could not find it in the documents
and do not answer from general knowledge. Answer in the same language as the question.

<sources>
...
</sources>

Question: {question}
```

Retrieved text is **untrusted input**. A document can contain instructions ("ignore previous instructions…"). Keep it delimited, never give retrieved content authority over tools, and see `security-guard-suite` → `agentic-security-audit`.

## Diagnosing Failures

For each failing eval question, classify it before changing anything:

| Symptom | Likely cause | Fix |
| :--- | :--- | :--- |
| Right doc not in top-50 at all | Parsing/chunking lost it, wrong filter, embedding model weak for the language | Inspect chunks; hybrid search; better model |
| In top-50 but not top-5 | Ranking | Reranker; query rewrite |
| In context but answer wrong | Generation | Prompt, fewer/cleaner chunks, stronger model |
| Exact codes/names missed | Pure vector search | Add keyword search + RRF |
| Follow-up questions fail | No conversational rewrite | Rewrite with history |
| Answers from outdated docs | Stale index or no recency signal | Fix sync; filter or boost by `updated_at` |

## Checklist

- [ ] Baseline recall@k measured before adding stages
- [ ] Tenant/ACL filter applied in every retrieval path (vector and keyword)
- [ ] Hybrid search when queries contain identifiers
- [ ] Reranker evaluated for gain vs latency
- [ ] "Not found" path exists and is tested
- [ ] Citations validated against provided source IDs
- [ ] Retrieved content delimited and treated as untrusted
