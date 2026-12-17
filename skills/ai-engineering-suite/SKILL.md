---
name: ai-engineering-suite
description: AI and machine learning engineering suite covering RAG pipelines (document ingestion, chunking, embeddings, vector stores such as pgvector, Qdrant and Cloudflare Vectorize, hybrid retrieval, reranking, RAG evaluation), LLM applications (prompt engineering, structured output, tool use, agents, production cost/latency/caching/observability), and classical ML (problem framing, data splits and leakage, training, fine-tuning with LoRA, MLOps serving and drift monitoring). Use when building or debugging a RAG chatbot, semantic search, document Q&A, embedding/vectorize/ingest pipeline, LLM feature, AI agent, eval harness, or when training, evaluating, fine-tuning, or deploying a machine learning model.
---

# AI & ML Engineering Suite

Engineering playbook for systems whose behavior comes from data and models rather than only from code. The same discipline applies as for normal software, with one extra rule: **you cannot reason your way to quality, you have to measure it.**

Locate the topic below and read `references/<category>/<topic>/SKILL.md`. Read only what the task needs.

---

## Catalog & Quick Navigation

### 1. RAG Pipeline (`references/rag-pipeline/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **document-ingestion** | `rag-pipeline/document-ingestion` | Parsing PDF/HTML/Office/OCR, cleaning, metadata, dedup, idempotent incremental sync, deletions. |
| **chunking-and-embeddings** | `rag-pipeline/chunking-and-embeddings` | Chunk strategy and size, contextual headers, choosing an embedding model (incl. multilingual/Bahasa Indonesia), batching, re-embedding. |
| **vector-stores** | `rag-pipeline/vector-stores` | pgvector, Qdrant, Cloudflare Vectorize: schema, index params, metadata filters, multi-tenancy, when not to use a vector DB. |
| **retrieval-and-reranking** | `rag-pipeline/retrieval-and-reranking` | Hybrid search (BM25 + vector, RRF), query rewriting, reranking, context assembly, citations, "I don't know". |
| **rag-evaluation** | `rag-pipeline/rag-evaluation` | Golden datasets, recall@k / MRR, faithfulness, LLM-as-judge, regression gates in CI. |

### 2. LLM Applications (`references/llm-applications/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **prompt-engineering** | `llm-applications/prompt-engineering` | System prompts, examples, output format control, prompt iteration against an eval set. |
| **structured-output-and-tool-use** | `llm-applications/structured-output-and-tool-use` | JSON schema output, validation and repair, tool design, agent loops and stop conditions. |
| **llm-production** | `llm-applications/llm-production` | Cost, latency, prompt caching, streaming, retries/fallbacks, tracing, prompt versioning, guardrails. |

### 3. Machine Learning (`references/machine-learning/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **ml-project-workflow** | `machine-learning/ml-project-workflow` | Problem framing, baselines, train/val/test splits, leakage, metrics, error analysis, experiment tracking. |
| **training-and-fine-tuning** | `machine-learning/training-and-fine-tuning` | scikit-learn pipelines, gradient boosting, PyTorch sanity checks, LoRA/QLoRA LLM fine-tuning, when not to fine-tune. |
| **mlops-serving-and-monitoring** | `machine-learning/mlops-serving-and-monitoring` | Packaging, batch vs online serving, model registry, drift monitoring, retraining triggers. |

**Related skills:** n8n-based RAG/agents → `n8n-expert` (`ai-and-agents/n8n-agents/RAG.md`). Prompt injection and agent security → `security-guard-suite` (`agentic-security-audit`). Core principles → `engineering-principles`.

---

## Rules That Apply to Every Topic

1. **Eval first.** Before changing a prompt, chunk size, model, or feature, have a fixed evaluation set and a number. A change without a before/after measurement is a guess.
2. **Simplest thing that could work.** Try in order: exact lookup / SQL / keyword search → long-context prompt with the whole corpus → vector RAG → hybrid + rerank → fine-tuning. Stop at the first level that meets the target.
3. **Look at the data.** Read 20 raw inputs, 20 retrieved chunks, 20 failures before tuning anything. Most quality problems are visible by eye (bad parsing, wrong chunks, label noise).
4. **Version everything that changes behavior:** prompts, embedding model + chunking config, index, dataset snapshot, model weights. Log them with every result.
5. **Treat model output as untrusted input.** Validate structure, never execute or render it unsanitized, and bound what tools it can call.
6. **Own the failure modes.** Decide what happens when the provider times out, retrieval returns nothing, or the model refuses or hallucinates, and make that path observable.
