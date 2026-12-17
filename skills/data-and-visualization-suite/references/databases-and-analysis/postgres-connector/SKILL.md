---
name: postgres-connector
description: Inspects PostgreSQL schemas, reads EXPLAIN (ANALYZE, BUFFERS) plans, picks index types, writes lock-safe migrations, and sizes connection pools. Use when the user says "this query is slow", "explain this plan", "what index should I add", "write a migration for Postgres", "add a column without downtime", "too many connections", or "set up PgBouncer".
---

# PostgreSQL Connector

## Contents
- Overview
- When to Use
- Workflow
- Schema and Health Inspection
- Reading EXPLAIN (ANALYZE, BUFFERS)
- Choosing an Index
- Safe Migrations
- Connection Pooling
- Checklist
- Common Pitfalls

## Overview

Work against a real PostgreSQL (examples target 16) with evidence: inspect the catalog, measure with `EXPLAIN (ANALYZE, BUFFERS)`, change one thing, measure again. Every DDL on a production table is treated as a lock event that can stall all traffic, so migrations always carry a `lock_timeout`.

## When to Use

- Diagnosing a slow query or a sudden regression
- Deciding whether and which index to add
- Writing or reviewing a migration against a table with live traffic
- Connection exhaustion, idle-in-transaction sessions, lock waits

**When NOT to use:** translating a business question into a read-only query (see `agent-sql-pro`); non-PostgreSQL engines.

## Workflow

1. **Connect safely.** For investigation, use a read-only session with a timeout:
   ```bash
   PGOPTIONS='-c default_transaction_read_only=on -c statement_timeout=30s' psql "$DATABASE_URL"
   ```
   Useful `psql` meta-commands: `\d+ orders`, `\di+`, `\dt+`, `\dx`, `\x auto`, `\timing on`.
2. **Find the expensive queries** (needs the `pg_stat_statements` extension):
   ```sql
   SELECT calls, round(total_exec_time) AS total_ms, round(mean_exec_time, 1) AS mean_ms, rows, left(query, 120)
   FROM pg_stat_statements ORDER BY total_exec_time DESC LIMIT 15;
   ```
3. **Get the plan** with `EXPLAIN (ANALYZE, BUFFERS)` on realistic parameters.
4. **Form one hypothesis** (stale stats, missing index, spill to disk, bad join order) and test it.
5. **Ship the fix** as a migration that follows the Safe Migrations rules below.
6. **Re-measure** with the same plan command and compare timings and buffer counts.

## Schema and Health Inspection

```sql
-- Largest tables, with estimated row counts and vacuum info
SELECT relname, n_live_tup, n_dead_tup, last_autovacuum, last_autoanalyze,
       pg_size_pretty(pg_total_relation_size(relid)) AS total_size
FROM pg_stat_user_tables ORDER BY pg_total_relation_size(relid) DESC LIMIT 20;

-- Indexes: definition, size, how often used (idx_scan = 0 since stats reset => drop candidate)
SELECT s.relname AS table, s.indexrelname AS index, s.idx_scan,
       pg_size_pretty(pg_relation_size(s.indexrelid)) AS size, pg_get_indexdef(s.indexrelid) AS def
FROM pg_stat_user_indexes s ORDER BY pg_relation_size(s.indexrelid) DESC;

-- Invalid indexes (left behind by a failed CREATE INDEX CONCURRENTLY)
SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;

-- Who is blocking whom
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, wait_event_type, now() - xact_start AS xact_age, left(query, 80)
FROM pg_stat_activity WHERE cardinality(pg_blocking_pids(pid)) > 0;

-- Long or idle-in-transaction sessions
SELECT pid, state, now() - xact_start AS xact_age, left(query, 80)
FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start LIMIT 10;
```

## Reading EXPLAIN (ANALYZE, BUFFERS)

`ANALYZE` executes the statement. For `INSERT/UPDATE/DELETE`, wrap it: `BEGIN; EXPLAIN (ANALYZE, BUFFERS) ...; ROLLBACK;`. For a parameterized query you cannot run, PostgreSQL 16 offers `EXPLAIN (GENERIC_PLAN) SELECT ... WHERE id = $1;`.

Read the plan bottom-up (innermost nodes run first) and look for:

| Signal in the plan | Meaning | Typical fix |
|---|---|---|
| `rows=` estimate off by 10x+ from `actual ... rows=` | Bad statistics; drives wrong join choice | `ANALYZE table;` raise column statistics target; `CREATE STATISTICS` for correlated columns |
| `Seq Scan` with large `Rows Removed by Filter` | Selective filter without a usable index | Add index matching the predicate |
| `loops=N` on an inner node | Node ran N times; multiply its time by N | Usually a Nested Loop over many outer rows; fix estimates or add index |
| `Sort Method: external merge  Disk: ...kB` | Sort spilled to disk | Index providing the order, or raise `work_mem` for that session |
| `Hash ... Batches: 4` (more than 1) | Hash join spilled | Raise `work_mem`; reduce rows before the join |
| `Index Only Scan ... Heap Fetches:` high | Visibility map stale | `VACUUM` the table; check autovacuum |
| `Buffers: shared read=` large vs `hit=` | Data coming from disk, not cache | Expected on first run; compare warm runs |

Compare the total `Execution Time`, not the cost numbers; costs are planner estimates in arbitrary units.

## Choosing an Index

| Type | Use for | Example |
|---|---|---|
| B-tree (default) | `=`, `<`, `>`, `BETWEEN`, `ORDER BY`, prefix `LIKE 'abc%'` (with `text_pattern_ops` or C collation) | `CREATE INDEX ON orders (customer_id, created_at DESC);` |
| GIN | `jsonb` containment (`@>`), arrays, full-text `tsvector`, trigram `LIKE '%x%'` | `CREATE INDEX ON events USING gin (payload jsonb_path_ops);` |
| GiST | Ranges, geometry/PostGIS, exclusion constraints, nearest-neighbour | `CREATE INDEX ON bookings USING gist (during);` |
| BRIN | Huge append-only tables where the column correlates with physical order (time series) | `CREATE INDEX ON logs USING brin (created_at);` |
| Hash | Equality only; rarely better than B-tree | |

Shape the index to the query:
- **Multicolumn B-tree:** equality columns first, then the range/sort column. `(a, b)` serves `WHERE a = ?` and `WHERE a = ? AND b > ?`, not `WHERE b = ?` alone.
- **Partial:** `CREATE INDEX ON orders (created_at) WHERE status = 'pending';` when queries always filter the same small subset.
- **Expression:** `CREATE INDEX ON users (lower(email));` matches `WHERE lower(email) = ...` only.
- **Covering:** `CREATE INDEX ON orders (customer_id) INCLUDE (total_amount);` enables index-only scans.
- Trigram search needs `CREATE EXTENSION pg_trgm;` then `USING gin (name gin_trgm_ops)`.

Every index slows writes and uses disk. Check `idx_scan` before adding a near-duplicate.

## Safe Migrations

Start every migration session with timeouts so a blocked `ALTER` fails fast instead of queueing all traffic behind it:

```sql
SET lock_timeout = '5s';
SET statement_timeout = '0';  -- or a generous bound for long index builds
```

| Change | Safe approach |
|---|---|
| Add index | `CREATE INDEX CONCURRENTLY idx ON t (col);` outside a transaction block. On failure: `DROP INDEX CONCURRENTLY idx;` and retry |
| Add column | `ALTER TABLE t ADD COLUMN c int;` or with a constant default (no rewrite since PG 11). Volatile defaults (`clock_timestamp()`, `gen_random_uuid()`) rewrite the table: add nullable, backfill, then set default |
| Add NOT NULL | `ADD CONSTRAINT c_nn CHECK (c IS NOT NULL) NOT VALID;` then `VALIDATE CONSTRAINT c_nn;` then `ALTER COLUMN c SET NOT NULL;` (uses the valid check, no full scan) then drop the check |
| Add foreign key | `ADD CONSTRAINT fk FOREIGN KEY (x) REFERENCES p(id) NOT VALID;` then `VALIDATE CONSTRAINT fk;` in a separate statement |
| Change column type | Most changes rewrite the table under `ACCESS EXCLUSIVE`. Prefer: new column, dual-write, backfill, switch reads, drop old |
| Rename column/table | Breaks running app code. Expand/contract: add new, deploy code using both, remove old |
| Rebuild bloated index | `REINDEX INDEX CONCURRENTLY idx;` (PG 12+) |

Backfill in batches so each transaction is short and replication can keep up:

```sql
UPDATE orders SET region = 'eu'
WHERE id IN (SELECT id FROM orders WHERE region IS NULL LIMIT 5000);
-- repeat until 0 rows updated; commit between batches
```

If a statement fails with `canceling statement due to lock timeout`, retry with backoff; do not raise the timeout to minutes.

## Connection Pooling

- Each connection is a backend process with its own memory. Hundreds of mostly idle connections waste RAM and hurt throughput; a small busy pool beats a large idle one.
- Budget: `sum(app pool sizes across all instances) + admin/replication reserve <= max_connections`. Start with a small pool per instance and grow only when measurements show waits.
- Kill forgotten transactions that hold locks and block vacuum: `ALTER DATABASE app SET idle_in_transaction_session_timeout = '60s';`
- **PgBouncer `pool_mode = transaction`** multiplexes many clients onto few server connections, but session state does not survive between transactions: session-level `SET`, session advisory locks, `LISTEN`, temp tables, and (before PgBouncer 1.21, or without `max_prepared_statements`) prepared statements. Use `SET LOCAL` inside transactions instead.
- Run migrations through a direct (non-pooled) connection.

## Checklist

- [ ] Plan captured before and after the change with `EXPLAIN (ANALYZE, BUFFERS)`
- [ ] Estimates vs actual rows checked; tables recently analyzed
- [ ] New index matches the query's predicate and sort order; no near-duplicate exists
- [ ] Migration sets `lock_timeout`; indexes built `CONCURRENTLY`; constraints added `NOT VALID` then validated
- [ ] No table rewrite on a large table during traffic (type changes, volatile defaults)
- [ ] Invalid indexes checked after concurrent builds
- [ ] Pool sizes summed across instances stay under `max_connections`

## Common Pitfalls

- **Running `EXPLAIN ANALYZE` on a `DELETE`** outside a rolled-back transaction: it really deletes.
- **`CREATE INDEX CONCURRENTLY` inside a migration tool's implicit transaction**: errors out. Disable the per-migration transaction for that step.
- **No `lock_timeout`**: an `ALTER TABLE` waiting behind a long query blocks every new query on that table.
- **Testing on a tiny dev database**: the planner picks seq scans on small tables; plans only mean something at production-like row counts.
- **Indexing low-cardinality columns** (booleans, status with 3 values) alone; use a partial index instead.
- **Raising `work_mem` globally**: it applies per sort/hash node per connection and can exhaust memory. Set it per session or role.
