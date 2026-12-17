---
name: agent-sql-pro
description: Translates natural-language questions into safe, parameterized, read-only SQL for PostgreSQL, MySQL, SQLite, and Snowflake. Use when the user asks "write a SQL query for", "how many users did X last month", "turn this question into SQL", "query the database for", or needs a report pulled from a relational database without risking writes.
---

# Agent SQL Pro

## Contents
- Overview
- When to Use
- Workflow
- Enforce Read-Only at the Connection
- Parameterize Values, Whitelist Identifiers
- Dialect Cheat Sheet
- Correctness Patterns
- Worked Example
- Checklist
- Common Pitfalls

## Overview

Turn a business question into one SQL statement that is correct, read-only, parameterized, and bounded. The query is the deliverable; the assumptions behind it (grain, time window, timezone, what counts as "active") are part of the deliverable too. Never guess at schema: inspect it first.

## When to Use

- A user asks a data question that should be answered from a relational database
- Converting a metric definition ("weekly active users", "churned accounts") into SQL
- Reviewing an LLM- or human-written query for safety before running it

**When NOT to use:** schema changes, migrations, or data fixes (writes need a reviewed migration, see `postgres-connector`); analysis of a local CSV file (see `csv-data-summarizer`).

## Workflow

1. **Identify the dialect and connection.** Ask or detect: PostgreSQL, MySQL, SQLite, Snowflake. Syntax differs for dates, intervals, and case-insensitive matching.
2. **Inspect the schema** for the tables you think you need. Do not invent column names.
   ```sql
   -- PostgreSQL / MySQL / Snowflake
   SELECT table_name, column_name, data_type, is_nullable
   FROM information_schema.columns
   WHERE table_name IN ('orders', 'customers')
   ORDER BY table_name, ordinal_position;
   -- SQLite
   PRAGMA table_info(orders);
   ```
3. **Restate the question as a spec** before writing SQL: metric, grain (per day / per customer), filters, time window (half-open, with timezone), sort, row limit. State every assumption you had to make.
4. **Check join cardinality.** For each join, know whether it is 1:1, 1:N, or N:M. A 1:N join before `SUM()` double-counts; aggregate the many-side first.
5. **Write the query**: CTEs for readability, explicit column lists (no `SELECT *`), placeholders for every user-supplied value, explicit `LIMIT`.
6. **Validate cheaply**: run `EXPLAIN` first on large tables, then execute with a small `LIMIT`; sanity-check totals against a simple `COUNT(*)`.
7. **Return** the SQL, the parameter values, the assumptions, and a one-line interpretation of the result.

## Enforce Read-Only at the Connection

A keyword filter is defense in depth, not a guarantee: PostgreSQL allows `WITH d AS (DELETE ... RETURNING *) SELECT ...`, `SELECT ... INTO new_table`, and functions with side effects (`nextval()`, `pg_terminate_backend()`). The real guard is the session or role.

```sql
-- PostgreSQL: per session (or set on a dedicated role)
SET default_transaction_read_only = on;
SET statement_timeout = '30s';
-- or per transaction
BEGIN TRANSACTION READ ONLY;

-- MySQL 5.6.5+
START TRANSACTION READ ONLY;
SET SESSION MAX_EXECUTION_TIME = 30000;  -- ms, applies to SELECT
```

```python
# SQLite: open the file read-only
import sqlite3
conn = sqlite3.connect("file:app.db?mode=ro", uri=True)
```

- Best option everywhere: a dedicated role with only `SELECT` grants (Snowflake: a read-only role and a small warehouse with a statement timeout).
- Additional pre-execution check: exactly one statement, first keyword `SELECT` or `WITH`, no `INTO`, and no data-modifying keyword inside CTEs. Reject rather than "fix" a query that fails it.

## Parameterize Values, Whitelist Identifiers

Never interpolate user text into SQL strings. Placeholder style depends on the driver:

| Driver | Placeholder |
|---|---|
| psycopg 2/3, PyMySQL, mysql-connector | `%s` or `%(name)s` |
| asyncpg, node-postgres (`pg`) | `$1, $2` |
| sqlite3 (Python) | `?` or `:name` |
| snowflake-connector-python | `%s` / `%(name)s` (default pyformat) |

Identifiers (table, column, sort direction) cannot be bound as parameters. Validate them against the inspected schema or a fixed allowlist, then quote:

```python
from psycopg import sql

ALLOWED_SORT = {"revenue", "order_count"}
if sort_col not in ALLOWED_SORT:
    raise ValueError(f"unsupported sort column: {sort_col}")

query = sql.SQL("SELECT customer_id, {col} FROM customer_stats ORDER BY {col} DESC LIMIT %s").format(
    col=sql.Identifier(sort_col)
)
cur.execute(query, (limit,))
```

## Dialect Cheat Sheet

| Task | PostgreSQL | MySQL 8 | SQLite | Snowflake |
|---|---|---|---|---|
| Truncate to month | `date_trunc('month', ts)` | `DATE_FORMAT(ts, '%Y-%m-01')` | `strftime('%Y-%m', ts)` | `DATE_TRUNC('month', ts)` |
| 30 days ago | `now() - interval '30 days'` | `NOW() - INTERVAL 30 DAY` | `datetime('now', '-30 days')` | `DATEADD(day, -30, CURRENT_TIMESTAMP())` |
| Case-insensitive match | `ILIKE` | `LIKE` (ci collations) | `LIKE` (ASCII only) | `ILIKE` |
| String concat | `a \|\| b` | `CONCAT(a, b)` | `a \|\| b` | `a \|\| b` |
| Float division | `a::numeric / b` | `a / b` | `a * 1.0 / b` | `a / b` |

Window functions (`ROW_NUMBER() OVER (...)`) are available in all four (MySQL 8.0+, SQLite 3.25+).

## Correctness Patterns

```sql
-- Half-open, sargable date range (index on created_at stays usable)
WHERE created_at >= %(start)s AND created_at < %(end)s
-- not: WHERE date(created_at) = ...  or  YEAR(created_at) = 2026

-- Safe ratio
SUM(refunds)::numeric / NULLIF(SUM(orders), 0)

-- Anti-join that survives NULLs (NOT IN returns no rows if the subquery yields a NULL)
WHERE NOT EXISTS (SELECT 1 FROM refunds r WHERE r.order_id = o.id)

-- Top N per group
SELECT * FROM (
  SELECT o.*, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS rn
  FROM orders o
) t WHERE rn <= 3;
```

- `COUNT(*)` counts rows; `COUNT(col)` skips NULLs; `COUNT(DISTINCT col)` for unique entities.
- Integer division truncates in PostgreSQL and SQLite: `7 / 2 = 3`.
- Timestamps: decide whether "last month" means UTC or the business timezone, and say which.

## Worked Example

Question: "Top 10 customers by revenue in the last 30 days, with order counts."

Spec: revenue = sum of `orders.total_amount` where `status = 'paid'`; window = `[now - 30 days, now)` in UTC; grain = customer; limit 10.

```sql
WITH paid AS (
  SELECT customer_id, SUM(total_amount) AS revenue, COUNT(*) AS order_count
  FROM orders
  WHERE status = %(status)s
    AND created_at >= %(start)s AND created_at < %(end)s
  GROUP BY customer_id
)
SELECT c.id, c.name, p.revenue, p.order_count
FROM paid p
JOIN customers c ON c.id = p.customer_id
ORDER BY p.revenue DESC
LIMIT %(limit)s;
```

Aggregating in the CTE before joining avoids fan-out if `customers` ever joins to a 1:N table.

## Checklist

- [ ] Every column and table name was verified against the live schema
- [ ] Single `SELECT`/`WITH` statement, executed under a read-only transaction or role
- [ ] All user-supplied values are bound parameters; identifiers are allowlisted
- [ ] Explicit `LIMIT` and a statement timeout
- [ ] Date ranges are half-open and timezone is stated
- [ ] Join cardinality checked; no aggregate over a fanned-out join
- [ ] Assumptions listed alongside the SQL

## Common Pitfalls

- **Trusting a keyword filter alone.** Data-modifying CTEs and side-effect functions slip through; enforce read-only at the session/role.
- **Functions on indexed columns** in `WHERE` (`lower(email) = ...`, `date(ts) = ...`) force full scans unless a matching expression index exists.
- **`SELECT DISTINCT` to hide duplicate rows** caused by a bad join. Fix the join instead.
- **`LIMIT` without `ORDER BY`** returns an arbitrary subset that changes between runs.
- **`NOT IN` with a nullable subquery** silently returns zero rows.
- **Guessing enum values** (`status = 'complete'` vs `'completed'`). Check with `SELECT DISTINCT status FROM orders LIMIT 50`.
- **Literal `%` with pyformat drivers.** In psycopg/PyMySQL a literal `%` (in `LIKE 'a%'` or `DATE_FORMAT`) must be written `%%` when parameters are passed; better, bind the pattern itself as a parameter.
