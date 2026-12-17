#!/usr/bin/env python3
"""Measure the context cost of this skill collection.

Token counts are estimates: characters / 4, the usual rule of thumb for English
text with BPE tokenizers. Exact counts differ per model by roughly +-15%.

What an agent pays and when:
  index   - every skill's name + description, loaded at the start of every session
  master  - a suite's SKILL.md body, loaded when that suite is triggered
  topic   - one references/<category>/<topic>/SKILL.md, loaded when the task needs it
  total   - every .md file, never loaded at once

"Flat" is the counterfactual: every topic installed as its own top-level skill, so
every topic description sits in the index. Comparing it with the real index shows
what the suite layout saves per session.

Usage: python scripts/token_report.py [--markdown]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills"


def tokens(text):
    return round(len(text) / 4)


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m:
        return "", text
    return m.group(1), text[m.end():]


def index_entry(fm):
    """name + description, as the agent's skill index shows them."""
    name = re.search(r"^name:\s*(.+)$", fm, re.M)
    # description may be inline or a folded/literal block (>-, |) on indented lines
    desc = re.search(r"^description:[ \t]*(.*(?:\n[ \t]+.*)*)", fm, re.M)
    text = re.sub(r"^[>|][-+]?", "", desc.group(1).strip()) if desc else ""
    return (name.group(1) if name else "") + " " + " ".join(text.split()).strip("\"'")


def main():
    rows, index_total, flat_total, topic_tokens, n_topics = [], 0, 0, [], 0
    for suite in sorted(p for p in ROOT.iterdir() if (p / "SKILL.md").is_file()):
        fm, body = frontmatter((suite / "SKILL.md").read_text(encoding="utf-8"))
        idx = tokens(index_entry(fm))
        topics = sorted(p for p in (suite / "references").rglob("SKILL.md")) if (suite / "references").is_dir() else []
        t_tokens = []
        for t in topics:
            tfm, tbody = frontmatter(t.read_text(encoding="utf-8"))
            flat_total += tokens(index_entry(tfm)) if tfm else idx
            t_tokens.append(tokens(tbody))
        if not topics:
            flat_total += idx
        md_total = sum(tokens(p.read_text(encoding="utf-8", errors="ignore")) for p in suite.rglob("*.md"))
        index_total += idx
        n_topics += len(topics)
        topic_tokens += t_tokens
        rows.append((suite.name, len(topics), idx, tokens(body),
                     round(sum(t_tokens) / len(t_tokens)) if t_tokens else 0, md_total))

    topic_tokens.sort()
    median = topic_tokens[len(topic_tokens) // 2] if topic_tokens else 0
    saving = 100 * (1 - index_total / flat_total) if flat_total else 0

    md = "--markdown" in sys.argv
    head = ("Suite", "Topics", "Index", "Master", "Avg topic", "All .md")
    if md:
        print("| " + " | ".join(head) + " |")
        print("| :--- | " + " | ".join(["---:"] * (len(head) - 1)) + " |")
        for r in rows:
            print(f"| {r[0]} | {r[1]} | {r[2]:,} | {r[3]:,} | {r[4]:,} | {r[5]:,} |")
    else:
        print(f"{head[0]:<30}{head[1]:>7}{head[2]:>8}{head[3]:>8}{head[4]:>11}{head[5]:>10}")
        for r in rows:
            print(f"{r[0]:<30}{r[1]:>7}{r[2]:>8,}{r[3]:>8,}{r[4]:>11,}{r[5]:>10,}")
    print()
    print(f"suites: {len(rows)}   topics: {n_topics}")
    print(f"index loaded every session: ~{index_total:,} tokens "
          f"(flat layout with one skill per topic: ~{flat_total:,}; {saving:.0f}% less)")
    print(f"typical task (index + one master + one median topic): "
          f"~{index_total + round(sum(r[3] for r in rows) / len(rows)) + median:,} tokens")
    print(f"whole collection, all .md: ~{sum(r[5] for r in rows):,} tokens (never loaded at once)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
