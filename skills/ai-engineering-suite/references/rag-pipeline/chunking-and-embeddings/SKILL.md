---
name: chunking-and-embeddings
description: Chooses and implements chunking strategy (structure-aware, recursive, semantic, parent-child, contextual headers) and embedding models (dimensions, multilingual support incl. Bahasa Indonesia, batching, normalization, versioning, re-embedding). Use when deciding chunk size or overlap, picking an embedding model, vectorizing documents, retrieval returns fragments without context, or when switching embedding models.
---

# Chunking and Embeddings

## Contents
- Overview
- When to Use
- Chunking Strategies
- Choosing Chunk Size
- Contextual Headers
- Choosing an Embedding Model
- Embedding Implementation
- Changing Models Safely
- Checklist
- Common Pitfalls

## Overview

A chunk is the unit of retrieval **and** the unit of context the LLM sees. It must be small enough to be topically focused (so its embedding is precise) and large enough to be understandable on its own. There is no universally correct size. Pick a structure-aware default, then tune against a retrieval eval.

## When to Use

- Designing a new RAG index
- Retrieved chunks are fragments ("see table below", a lone list item) or too broad (whole chapters)
- Choosing or replacing an embedding model
- Content is not English (Bahasa Indonesia, mixed-language, code)

## Chunking Strategies

| Strategy | How | Good for |
| :--- | :--- | :--- |
| **Structure-aware** (default) | Split on headings → paragraphs → sentences; never split tables or code blocks | Docs, handbooks, Markdown, HTML |
| **Recursive character/token** | Split on `\n\n`, `\n`, `. `, ` ` until under the size limit | Unstructured plain text |
| **Record-per-chunk** | One FAQ entry / product / ticket per chunk | FAQs, catalogs, structured exports |
| **Parent-child (small-to-big)** | Embed small chunks (~100–200 tokens), return their parent section (~800–1500 tokens) to the LLM | Precise matching + enough context |
| **Semantic** | Split where embedding similarity between adjacent sentences drops | Long unstructured transcripts; measure, often not better than structure-aware |
| **Late/contextual** | Prepend document-level context to each chunk before embedding (see below) | Chunks that are ambiguous out of context |

Structure-aware splitting in Python:

```python
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

headers = [("#", "h1"), ("##", "h2"), ("###", "h3")]
sections = MarkdownHeaderTextSplitter(headers_to_split_on=headers, strip_headers=False).split_text(md)

splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(sections)   # heading metadata is carried on each chunk
```

You do not need a framework for this. A ~50-line splitter on Markdown headings plus a token counter is fine and easier to debug.

## Choosing Chunk Size

Starting points, measured in **tokens** (not characters):

| Content | Start at | Overlap |
| :--- | :--- | :--- |
| FAQ, short records | 1 record | 0 |
| Technical docs, policies | 300–600 | 10–15% |
| Narrative/legal text | 500–1000 | 10–20% |
| Parent-child | child 150, parent 1000 | 0 (children are disjoint) |

Then sweep 2–3 sizes against the retrieval eval (recall@k). Larger chunks raise recall but dilute precision and cost more context tokens per query.

## Contextual Headers

A chunk like "Cuti ini berlaku 12 hari per tahun." is unretrievable without knowing what "ini" is. Prepend a short header before embedding **and** keep it in the text given to the LLM:

```
Document: Employee Handbook 2026 > Leave > Annual Leave
Cuti ini berlaku 12 hari per tahun dan dapat diakumulasi maksimal 6 hari.
```

The cheap version is title plus heading path. The expensive version asks an LLM to write a 1–2 sentence situating context per chunk. That costs one LLM call per chunk at ingest time, so use prompt caching on the document, and measure whether it beats the cheap version.

## Choosing an Embedding Model

Decide on these criteria, then verify on **your** data. Public leaderboards (MTEB) are a shortlist, not an answer.

1. **Language coverage.** For Bahasa Indonesia or mixed id/en content, use a multilingual model (e.g. the `bge-m3` or `multilingual-e5` families, or a provider's multilingual embedding model). English-only models degrade badly on Indonesian.
2. **Hosting.** API (no ops, data leaves your infra, per-token cost) vs self-hosted (sentence-transformers, TEI, Ollama; you need a GPU for throughput) vs platform-bundled (Cloudflare Workers AI with Vectorize).
3. **Dimensions and cost.** More dimensions cost more storage and memory. Some models support truncation (Matryoshka); test reduced dimensions before paying for full size.
4. **Max input length.** Chunks longer than the model's limit are silently truncated.
5. **Query/document asymmetry.** Some models need prefixes or `input_type` (e.g. `query: ` / `passage: ` for e5; `search_query` vs `search_document` style parameters for some APIs). Using the wrong one quietly hurts recall.

## Embedding Implementation

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-m3")
vecs = model.encode(
    [c.text for c in chunks],
    batch_size=32,
    normalize_embeddings=True,   # unit vectors → cosine == dot product
    show_progress_bar=True,
)
```

- **Batch** requests (APIs often accept many inputs per call) and respect rate limits with exponential backoff.
- **Normalize** if you use cosine/dot product, and use the same metric the index was created with.
- **Cache** embeddings by `(model_id, sha256(text))` so re-runs are free.
- Embed queries with the **same model and version** as documents, applying any query-side prefix.
- Record `embedding_model` and `dimensions` in the index metadata.

## Changing Models Safely

Vectors from different models are not comparable, even with the same dimension. You cannot mix them in one index.

1. Create a new index/collection for the new model.
2. Re-embed the corpus from the stored cleaned text (this is why ingestion persists it).
3. Run the retrieval eval on both indexes.
4. Switch the read alias/config only if the new one wins. Keep the old one until rollback is unnecessary.

## Checklist

- [ ] Chunk size measured in tokens with the embedding model's tokenizer or a close proxy
- [ ] Tables and code blocks never split mid-structure
- [ ] Each chunk carries a title/heading-path header
- [ ] No chunk exceeds the embedding model's max input length
- [ ] Model chosen after testing on a sample of real queries in the real language(s)
- [ ] Query and document prefixes/`input_type` set correctly
- [ ] `embedding_model`, `dimensions`, `chunker_version` recorded

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Character-based 1000-char chunks splitting sentences and tables | Structure-aware token-based splitting |
| Huge overlap (50%) doubling index size for no gain | 10–15%, or parent-child instead |
| English-only embedding model on Indonesian content | Multilingual model, verified on real queries |
| Mixing two embedding models in one index | One index per model; migrate via re-embed + alias switch |
| Tuning chunk size by intuition | Sweep sizes against recall@k on a golden set |
