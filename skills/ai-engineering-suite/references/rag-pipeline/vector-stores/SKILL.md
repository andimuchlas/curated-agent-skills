---
name: vector-stores
description: Designs and operates vector indexes with pgvector (Postgres), Qdrant, and Cloudflare Vectorize, covering schema, distance metric, HNSW parameters, metadata/payload filters, multi-tenancy, upsert/delete, and index rebuilds. Use when choosing a vector database, creating a vector index or collection, writing vector similarity queries, setting up Vectorize with Workers AI, adding tenant or ACL filtering, or when vector search is slow or returns too few filtered results.
---

# Vector Stores

## Contents
- Overview
- Choosing a Store
- pgvector
- Qdrant
- Cloudflare Vectorize
- Multi-Tenancy and Access Control
- Operations
- Checklist
- Common Pitfalls

## Overview

A vector store is an approximate nearest-neighbour (ANN) index plus metadata filtering. The choice matters less than people think. What matters is the right metric, filters that apply **inside** the search, and a rebuild path. Default to the database you already run.

## Choosing a Store

| Situation | Choose |
| :--- | :--- |
| Already on Postgres, up to a few million vectors, want SQL joins and transactions | **pgvector** |
| Many millions of vectors, heavy filtered search, dedicated service is OK | **Qdrant** (or similar dedicated engine) |
| App runs on Cloudflare Workers, want serverless with no ops | **Cloudflare Vectorize** + Workers AI embeddings |
| Prototype or tests | In-memory / SQLite / pgvector in Docker |
| Under ~50k chunks | Brute force (exact search) is fine and has perfect recall |

## pgvector

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE chunks (
  id          text PRIMARY KEY,                 -- doc_id#chunk_index
  doc_id      text NOT NULL,
  tenant_id   text NOT NULL,
  content     text NOT NULL,
  metadata    jsonb NOT NULL DEFAULT '{}',
  embedding   vector(1024) NOT NULL,
  tsv         tsvector GENERATED ALWAYS AS (to_tsvector('simple', content)) STORED
);

CREATE INDEX ON chunks USING hnsw (embedding vector_cosine_ops) WITH (m = 16, ef_construction = 64);
CREATE INDEX ON chunks (tenant_id);
CREATE INDEX ON chunks (doc_id);
CREATE INDEX ON chunks USING gin (tsv);           -- for hybrid search
```

Query (`<=>` is cosine distance, `<->` L2, `<#>` negative inner product; the operator must match the index opclass or the index is not used):

```sql
SET hnsw.ef_search = 100;                          -- higher = better recall, slower
SELECT id, content, 1 - (embedding <=> $1) AS similarity
FROM chunks
WHERE tenant_id = $2
ORDER BY embedding <=> $1
LIMIT 20;
```

- HNSW on `vector` supports up to 2,000 dimensions; use `halfvec` for larger embeddings (and half the storage).
- With selective `WHERE` filters, HNSW may return fewer than `LIMIT` rows. On pgvector 0.8+, `SET hnsw.iterative_scan = strict_order;`. Otherwise use a partial index per large tenant or raise `ef_search`.
- Build indexes after bulk load, with enough `maintenance_work_mem`. Use `CREATE INDEX CONCURRENTLY` on a live table.
- Check plans with `EXPLAIN ANALYZE` and confirm an `Index Scan using ..._hnsw` appears.

## Qdrant

```python
from qdrant_client import QdrantClient
from qdrant_client.models import (Distance, VectorParams, PointStruct,
                                  Filter, FieldCondition, MatchValue, PayloadSchemaType)

client = QdrantClient(url="http://localhost:6333")
client.create_collection("docs_v2", vectors_config=VectorParams(size=1024, distance=Distance.COSINE))
client.create_payload_index("docs_v2", field_name="tenant_id", field_schema=PayloadSchemaType.KEYWORD)

client.upsert("docs_v2", points=[
    PointStruct(id=uuid_from(chunk.id), vector=vec, payload={"doc_id": chunk.doc_id, "tenant_id": "acme", "text": chunk.text})
])

hits = client.query_points(
    "docs_v2", query=query_vec, limit=20,
    query_filter=Filter(must=[FieldCondition(key="tenant_id", match=MatchValue(value="acme"))]),
).points
```

- Point IDs must be unsigned integers or UUIDs. Derive a deterministic UUID (`uuid.uuid5(NAMESPACE, chunk.id)`) and keep the readable ID in the payload.
- Create payload indexes for every field you filter on **before** relying on filtered search at scale.
- Use collection **aliases** for zero-downtime rebuilds: build `docs_v3`, then switch alias `docs` from v2 to v3.
- Delete by filter on `doc_id` when a source document changes or disappears.

## Cloudflare Vectorize

```bash
npx wrangler vectorize create docs-index --dimensions=768 --metric=cosine
npx wrangler vectorize create-metadata-index docs-index --property-name=tenant --type=string
```

```toml
# wrangler.toml
[[vectorize]]
binding = "VECTORIZE"
index_name = "docs-index"

[ai]
binding = "AI"
```

```ts
export default {
  async fetch(req: Request, env: Env) {
    const { question, tenant } = await req.json<{ question: string; tenant: string }>();
    const emb = await env.AI.run("@cf/baai/bge-base-en-v1.5", { text: [question] });
    const res = await env.VECTORIZE.query(emb.data[0], {
      topK: 10,
      filter: { tenant },
      returnMetadata: "all",
    });
    return Response.json(res.matches.map(m => ({ id: m.id, score: m.score, text: m.metadata?.text })));
  },
};
// Ingest: await env.VECTORIZE.upsert([{ id, values, metadata: { tenant, doc_id, text } }]);
```

- Dimensions and metric are fixed at creation and must match the embedding model. For Indonesian content pick a multilingual model from the Workers AI catalog (e.g. `bge-m3`) and create the index with its dimension.
- **Create metadata indexes before inserting vectors.** Vectors inserted earlier are not filterable on that property until re-upserted.
- Writes are asynchronous: an upsert is not immediately queryable. Do not write-then-read in tests without waiting.
- `topK`, vector ID length, and metadata size have platform limits (lower `topK` when returning full metadata or values). Check the current Vectorize limits page before designing around them.
- Large text is better stored in D1/R2/KV keyed by chunk ID, with only a short snippet in metadata.

## Multi-Tenancy and Access Control

- Put `tenant_id` (and ACL groups if needed) on every vector and **always** filter at query time on the server, derived from the authenticated user, never from request input.
- Small number of large tenants: separate collection/index/partial index per tenant. Many small tenants: shared index plus an indexed tenant field.
- Write a test that queries as tenant A and asserts zero results from tenant B.

## Operations

| Task | Approach |
| :--- | :--- |
| Document updated | Delete by `doc_id`, upsert new chunks (deterministic IDs) |
| Embedding model or chunking changed | New index → re-embed → eval → switch alias/config |
| Backups | pgvector: normal Postgres backups. Qdrant: snapshots. Vectorize: re-buildable from stored cleaned text |
| Recall check | Compare ANN results with exact brute-force on ~100 queries; target ≥ 0.95 overlap@10 |
| Latency | Measure p95 with filters on, at production size, not on a toy index |

## Checklist

- [ ] Distance metric matches the embedding model (cosine for normalized embeddings)
- [ ] Query operator/metric matches the index (pgvector opclass)
- [ ] Every filter field is indexed
- [ ] Tenant/ACL filter enforced server-side and covered by a test
- [ ] Deterministic IDs; delete-by-doc path works
- [ ] Rebuild via new index + alias switch is documented
- [ ] ANN recall vs exact search measured once

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Filtering after retrieving top-k (post-filter) → empty results | Filter inside the query (pgvector iterative scan, Qdrant `query_filter`, Vectorize `filter`) |
| Index created with L2 but queried with cosine | Recreate with the right opclass/metric |
| Vectorize metadata index created after ingest | Create it first, or re-upsert affected vectors |
| Storing full documents in vector metadata | Store text in a DB/object store and keep IDs in the index |
| Adding a dedicated vector DB "because RAG" | Use pgvector if you already run Postgres; switch only on measured limits |
