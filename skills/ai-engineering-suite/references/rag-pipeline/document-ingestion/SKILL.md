---
name: document-ingestion
description: Builds the ingestion stage of a RAG system, from raw sources (PDF, HTML, DOCX, Markdown, scanned images, Notion/Drive/DB exports) to clean, deduplicated, metadata-rich documents ready for chunking, with idempotent incremental sync and deletion handling. Use when asked to ingest documents, build a knowledge base, parse PDFs for RAG, sync a folder or website into a vector index, or when retrieval quality is bad because of garbled text.
---

# Document Ingestion

## Contents
- Overview
- When to Use
- Pipeline Shape
- Parsing by Source Type
- Cleaning and Normalization
- Metadata Schema
- Idempotent Incremental Sync
- Verification Checklist
- Common Pitfalls

## Overview

Ingestion quality caps RAG quality. If a table is flattened into word soup, or a header/footer repeats in every chunk, no embedding model or reranker can fix it. Treat ingestion as a data pipeline: deterministic, re-runnable, observable, and inspected by eye.

## When to Use

- Building a new knowledge base or document Q&A system
- Adding a new source type (scanned PDFs, a CMS, a database) to an existing index
- Retrieval returns irrelevant or garbled chunks
- The index is stale, has duplicates, or still returns deleted documents

**When NOT to use:** the data is already structured rows that should be queried with SQL, or the corpus is small enough (roughly under 100–200k tokens) to put directly in the prompt.

## Pipeline Shape

```
source → fetch → parse → clean → enrich metadata → hash → (changed?) → chunk → embed → upsert
                                                       ↘ (deleted?) → delete chunks by doc_id
```

Keep each stage a pure function where possible and persist the parsed/cleaned text (e.g. as `.md` or JSONL) so you can re-chunk and re-embed without re-parsing.

## Parsing by Source Type

| Source | Recommended approach | Watch for |
| :--- | :--- | :--- |
| Born-digital PDF | Layout-aware parser (e.g. `pymupdf`/`pymupdf4llm` to Markdown, `unstructured`, `docling`) | Multi-column order, headers/footers, hyphenation at line breaks |
| Scanned PDF / images | OCR (Tesseract with correct language pack, e.g. `ind+eng`; or a cloud OCR / vision model) | Check OCR confidence; low-quality scans need human review |
| Tables | Extract to Markdown or HTML tables, or one row per record with column names repeated | Flattened tables lose meaning: "Q3 12.4" is useless without headers |
| HTML / websites | Extract main content (`trafilatura`, `readability`), drop nav/footer/cookie banners | Boilerplate repeated on every page pollutes retrieval |
| DOCX / PPTX | `python-docx` / `python-pptx` or `unstructured`; keep heading levels | Speaker notes and slide titles carry most of the meaning |
| Markdown / code docs | Parse as-is, keep heading hierarchy | Code blocks must not be split mid-block |
| DB / API records | Render each record to a short templated text + structured metadata | Often better served by SQL than by embeddings |

Convert everything to one intermediate format (Markdown with headings is a good default) so chunking is uniform.

```python
# Born-digital PDF → Markdown, one file per document
import pymupdf4llm, pathlib
md = pymupdf4llm.to_markdown("handbook.pdf")
pathlib.Path("parsed/handbook.md").write_text(md, encoding="utf-8")
```

## Cleaning and Normalization

1. Normalize Unicode (`unicodedata.normalize("NFKC", text)`), fix encoding errors, collapse repeated whitespace.
2. Remove repeated headers/footers/page numbers: detect lines that appear on most pages and drop them.
3. Re-join hyphenated line breaks (`infor-\nmasi` → `informasi`) and soft line wraps inside paragraphs.
4. Keep structure: headings, lists, tables, code fences. Structure is what good chunking uses.
5. Drop empty or near-empty documents (e.g. under 50 characters) and log them, since they usually mean a parse failure.
6. Redact or exclude secrets and PII that must not be retrievable **before** embedding. Embeddings can leak content, and deleting it later is harder.

## Metadata Schema

Every chunk inherits document metadata. Decide the schema up front because filters and citations depend on it.

```json
{
  "doc_id": "drive:1AbC...",        // stable ID from the source, never a random UUID per run
  "source": "google-drive",
  "uri": "https://.../handbook.pdf",
  "title": "Employee Handbook 2026",
  "section_path": ["Leave", "Annual Leave"],
  "lang": "id",
  "tenant_id": "acme",              // required for multi-tenant isolation
  "acl": ["group:hr", "group:all"], // who may retrieve it
  "updated_at": "2026-11-02T10:00:00Z",
  "content_hash": "sha256:...",
  "parser_version": "pymupdf4llm+clean-v3"
}
```

Access control belongs in metadata **and** in the retrieval filter. Never rely on the LLM to hide content the user should not see.

## Idempotent Incremental Sync

Re-running ingestion must not duplicate or lose data.

```python
import hashlib

def sync(source_docs, store, state):
    seen = set()
    for doc in source_docs:
        seen.add(doc.id)
        h = hashlib.sha256(doc.text.encode()).hexdigest()
        if state.get(doc.id) == h:
            continue                                  # unchanged: skip parse/embed cost
        chunks = chunk(doc)
        store.delete(filter={"doc_id": doc.id})       # remove old chunks first
        store.upsert([c.with_id(f"{doc.id}#{i}") for i, c in enumerate(chunks)])
        state[doc.id] = h
    for gone in set(state) - seen:                    # deletions at the source
        store.delete(filter={"doc_id": gone})
        del state[gone]
```

- Use deterministic chunk IDs (`doc_id#chunk_index`) so upserts overwrite rather than duplicate.
- Exact dedup by content hash; near-duplicate dedup (MinHash/SimHash) for scraped web content.
- Store `parser_version`/`chunker_version`/`embedding_model` so a config change triggers a controlled full rebuild.
- Large rebuilds: write to a new index/collection, validate with the eval set, then switch an alias (blue/green).

## Verification Checklist

- [ ] Opened 10 random parsed documents and read them: text order, tables, and headings are correct
- [ ] No header/footer/boilerplate line appears in more than ~5% of chunks
- [ ] Every chunk has `doc_id`, `uri`, `tenant_id`/ACL, `updated_at`
- [ ] Running ingestion twice produces the same chunk count (idempotent)
- [ ] Deleting a source document removes its chunks
- [ ] Parse failures and empty documents are logged and counted, not silently skipped
- [ ] Retrieval eval (see `rag-evaluation`) ran before and after the change

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Random UUID per chunk on every run → duplicates | Deterministic IDs from `doc_id` + position |
| OCR with the English model on Indonesian text | Set the language pack (`-l ind+eng`) and spot-check |
| Embedding raw HTML or PDF artifacts | Extract main content and normalize to Markdown first |
| Re-embedding the whole corpus on every run | Content-hash skip, embed only changed documents |
| Permissions enforced only in the prompt | Filter by ACL/tenant at query time in the vector store |
