---
name: csv-data-summarizer
description: Profiles CSV and tabular files with pandas or DuckDB, detecting encoding, delimiter, column types, missing values, duplicates, distributions, and outliers, then writes a short data-quality report. Use when the user says "summarize this CSV", "profile this dataset", "what's in this file", "check data quality", "find missing values or outliers", or "do EDA on data.csv".
---

# CSV Data Summarizer

## Contents
- Overview
- When to Use
- Workflow
- Step 1: Sniff Before Loading
- Step 2: Profile with pandas
- Step 3: Profile Large Files with DuckDB
- Interpreting Results
- Report Format
- Checklist
- Common Pitfalls

## Overview

Load the file without letting the parser guess wrong, profile every column, and report what is in the data and what is wrong with it. Read everything as text first: the raw strings show disguised nulls, leading zeros, decimal commas, and mixed formats that typed loading would silently destroy. Report findings; do not silently drop or "fix" rows.

## When to Use

- First look at an unfamiliar CSV/TSV before analysis, charting, or a database import
- Data-quality checks: nulls, duplicates, type mismatches, outliers
- Summarizing a dataset for someone who will not open it

**When NOT to use:** the data already lives in a database (query it with `agent-sql-pro`); the deliverable is a cleaned or formatted spreadsheet file (use an xlsx workflow).

## Workflow

1. **Sniff** encoding, delimiter, header, and size (`ls -lh`, `wc -l`, `head -c 2000`).
2. **Choose the engine:** pandas for files that fit comfortably in memory (rule of thumb: under ~1 GB); DuckDB for larger files or when SQL is easier.
3. **Load as text**, then profile each column (null rate, distinct count, inferred kind, stats).
4. **Check structure:** row count vs `wc -l`, duplicate rows, candidate key columns, bad lines.
5. **Interpret:** flag issues and state likely causes.
6. **Write the report** in the format below, with exact numbers.

## Step 1: Sniff Before Loading

```bash
file -bi data.csv              # charset guess, e.g. text/plain; charset=utf-8
head -c 600 data.csv | cat -A  # shows delimiters, ^M (CRLF), BOM bytes (M-oM-;M-?)
wc -l data.csv                 # physical lines (quoted newlines make rows < lines)
```

- Delimiters to expect: `,` `;` (European exports, often with decimal commas) `\t` `|`.
- A UTF-8 BOM (Excel "CSV UTF-8") must be read with `encoding="utf-8-sig"` or the first column name gets a `﻿` prefix.
- Bytes that fail UTF-8 usually mean cp1252 (Windows Excel). latin-1 never raises, so it is a last resort that can produce mojibake.

## Step 2: Profile with pandas

Save as `profile_csv.py`, run `python profile_csv.py data.csv`. Tested with pandas 2.x.

```python
import csv, json, sys
import pandas as pd

NULL_TOKENS = {"", "na", "n/a", "null", "none", "nan", "-", "?"}

def sniff(path: str, nbytes: int = 256_000) -> tuple[str, str]:
    with open(path, "rb") as f:
        raw = f.read(nbytes)
    if b"\n" in raw:
        raw = raw[: raw.rfind(b"\n")]              # cut at a line end: no split multibyte char
    for enc in ("utf-8-sig", "cp1252", "latin-1"):  # latin-1 never fails: last resort
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    try:
        sep = csv.Sniffer().sniff(text, delimiters=",;\t|").delimiter
    except csv.Error:
        sep = ","
    return enc, sep

def profile(s: pd.Series) -> dict:
    v = s.str.strip()
    is_null = v.str.lower().isin(NULL_TOKENS)
    v = v[~is_null]
    out = {"column": s.name, "null_pct": round(100 * float(is_null.mean()), 2),
           "distinct": int(v.nunique())}
    num = pd.to_numeric(v, errors="coerce")
    if len(v) and num.notna().mean() >= 0.8:       # mostly numeric: report the stragglers
        q = num.quantile([0, 0.01, 0.25, 0.5, 0.75, 0.99, 1]).round(4).tolist()
        iqr = q[4] - q[2]
        lo, hi = q[2] - 1.5 * iqr, q[4] + 1.5 * iqr
        out.update(kind="numeric", unparseable=int(num.isna().sum()),
                   bad_examples=v[num.isna()].unique()[:5].tolist(),
                   leading_zeros=bool(v.str.match(r"^0\d").any()),  # IDs/zip codes: keep as text
                   min=q[0], p01=q[1], p25=q[2], median=q[3], p75=q[4], p99=q[5], max=q[6],
                   mean=round(float(num.mean()), 4), std=round(float(num.std()), 4),
                   outliers_iqr=int(((num < lo) | (num > hi)).sum()))
        return out
    dt = pd.to_datetime(v, errors="coerce", format="mixed")
    if len(v) and dt.notna().mean() >= 0.95:
        out.update(kind="datetime", min=str(dt.min()), max=str(dt.max()),
                   unparseable=int(dt.isna().sum()))
        return out
    lengths = v.str.len()
    out.update(kind="categorical" if out["distinct"] <= 50 else "text",
               top=v.value_counts().head(5).to_dict(),
               len_min=int(lengths.min()) if len(v) else 0,
               len_max=int(lengths.max()) if len(v) else 0)
    return out

if __name__ == "__main__":
    path = sys.argv[1]
    enc, sep = sniff(path)
    df = pd.read_csv(path, encoding=enc, sep=sep, dtype=str, keep_default_na=False,
                     on_bad_lines="warn")
    summary = {"file": path, "encoding": enc, "delimiter": sep,
               "rows": len(df), "columns": df.shape[1],
               "duplicate_rows": int(df.duplicated().sum()),
               "profiles": [profile(df[c]) for c in df.columns]}
    print(json.dumps(summary, indent=2, default=str))
```

Notes on the script:
- `dtype=str, keep_default_na=False` keeps raw strings so the profiler, not the parser, decides what is null and what is numeric.
- A column that is at least 80% numeric is reported as numeric with `bad_examples` (e.g. `10,5` reveals a decimal comma; `1,234` a thousands separator).
- After profiling, reload with explicit options for analysis: `pd.read_csv(path, sep=";", decimal=",", thousands=".", dtype={"zip": "string"}, parse_dates=["signup"])`.
- Plain pandas alternative for a quick look: `df.describe(include="all")`, `df.isna().mean()`, `df.nunique()`, `df[col].value_counts(dropna=False).head(10)`.

## Step 3: Profile Large Files with DuckDB

DuckDB streams the file and profiles all columns in one statement (Python package or CLI):

```sql
-- Detected dialect, header, and column types
FROM sniff_csv('data.csv');

-- One row per column: type, min, max, approx_unique, avg, std, q25, q50, q75, count, null_percentage
SUMMARIZE FROM read_csv('data.csv',
    nullstr = ['', 'NA', 'N/A', 'n/a', 'null'],
    sample_size = -1);          -- infer types from all rows, not a sample

-- Override a type, handle encodings and decimal commas
SELECT * FROM read_csv('data.csv', types = {'zip': 'VARCHAR'},
                       encoding = 'latin-1', delim = ';', decimal_separator = ',');

-- Duplicates and key checks
SELECT count(*) AS rows, count(DISTINCT order_id) AS distinct_ids FROM 'data.csv';
SELECT approx_quantile(amount, 0.99) AS p99, quantile_cont(amount, [0.25, 0.5, 0.75]) AS quartiles FROM 'data.csv';
```

From a shell: `duckdb -c "SUMMARIZE FROM 'data.csv'"`. A numeric-looking column typed `VARCHAR` in `SUMMARIZE` means at least one value did not parse: look for null tokens or separators.

## Interpreting Results

| Finding | Likely cause | Action in report |
|---|---|---|
| Numeric column with a few `bad_examples` | Null tokens, units (`12kg`), separators | List examples, suggest parse options |
| `leading_zeros: true` | IDs, zip codes, phone numbers | Treat as text, never as numbers |
| `p99` far below `max`, or many `outliers_iqr` | Real long tail, sentinel values (`-999`, `99999`), unit mix | Show the top values; ask before excluding |
| `null_pct` 100 | Empty or misaligned column | Check delimiter and header |
| Distinct count equals row count | Candidate key | Confirm with duplicate check |
| `duplicate_rows > 0` | Re-exported or appended files | Report count and an example |
| Dates with day <= 12 everywhere | Ambiguous `dd/mm` vs `mm/dd` | State which format was assumed |

Outlier rules: IQR fences (`< Q1 - 1.5*IQR` or `> Q3 + 1.5*IQR`) are robust for skewed data; z-score > 3 assumes rough normality. Count and show outliers; do not remove them in a summary.

## Report Format

```markdown
## Summary: data.csv
- 48,213 rows x 12 columns, UTF-8 (BOM), comma-delimited, 1 header row
- Grain: one row per order (order_id unique)
- Date range: 2024-01-01 to 2024-12-31

## Columns
| Column | Kind | Null % | Distinct | Notes |
|---|---|---|---|---|
| order_id | text (id) | 0 | 48,213 | unique key |
| amount | numeric | 0.4 | 9,812 | median 42.10, p99 610, max 99,999 (sentinel?) |

## Data Quality Issues
1. 212 duplicate rows (0.44%), e.g. order_id 10293
2. `amount` has 17 values with decimal commas ("10,5")

## Suggested Next Steps
- Reload with `decimal=","`; confirm whether 99,999 is a placeholder
```

## Checklist

- [ ] Encoding, delimiter, header, and row count verified (rows vs `wc -l` reconciled)
- [ ] Every column profiled: kind, null %, distinct, stats or top values
- [ ] Disguised nulls and sentinel values checked
- [ ] Duplicate rows and candidate keys checked
- [ ] Outliers counted with a stated rule, not removed
- [ ] Report gives exact numbers and states every parsing assumption

## Common Pitfalls

- **Default type inference destroys data:** `00501` becomes `501`, `1e5` becomes a float, `NA` (Namibia, a real value) becomes NaN.
- **Sampling-based inference:** a type guessed from the first rows breaks on row 900,000. Use `sample_size=-1` in DuckDB or load as text.
- **`low_memory` mixed-type warnings** in pandas mean a column has inconsistent values; investigate instead of suppressing.
- **Averaging IDs or codes:** numeric stats on identifiers are meaningless; label them as ids.
- **Ambiguous dates:** `format="mixed"` guesses per value; for real analysis pass an explicit `format=` or `dayfirst=True`.
- **Reporting percentages without denominators:** always give the count and the base.
