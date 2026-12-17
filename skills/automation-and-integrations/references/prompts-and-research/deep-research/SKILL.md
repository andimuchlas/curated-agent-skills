---
name: deep-research
description: Runs a structured multi-source research investigation, decomposing the question, ranking sources by quality, triangulating claims, checking recency, logging citations as it goes, resolving conflicts, and delivering a report with explicit confidence levels. Use when asked to "research X in depth", "compare options/vendors/libraries", "find the evidence for", "do a literature or market review", "what is the current state of", or any question that needs several independent sources rather than one lookup.
---

# Deep Research

## Contents
- Overview
- When to Use / NOT
- Workflow
- Source Quality Tiers
- Citation Log
- Handling Conflicts
- Stop Criteria
- Report Structure
- Checklist
- Pitfalls

## Overview
Good research is a loop: decompose, search, read primary material, record evidence with its source, cross-check, and stop when new sources stop changing the answer. The deliverable states what is known, how confident you are, and why.

## When to Use / NOT
Use for comparisons, due diligence, state-of-the-art questions, technical decisions that depend on external facts, and claims that need verification.

Do NOT use when:
- One authoritative source answers it (official docs page, spec, changelog): just cite it.
- The answer is in the local codebase or data; inspect that instead of the web.
- The user wants an opinion or brainstorm, not evidence.

## Workflow
1. **Frame the question.** Restate it in one sentence, plus scope: time window, geography, audience, and what decision it informs. Note any terms that need definitions.
2. **Decompose** into 3-8 sub-questions that together answer it. Each should be independently searchable and answerable ("What does vendor A charge per seat in 2026?" not "Is A good?").
3. **Plan queries** per sub-question: 2-3 phrasings, official-source queries (`site:` the vendor/standards body), and a disconfirming query ("X problems", "X criticism", "X vs Y benchmark").
4. **Survey broadly, then read deeply.** Skim results to map the landscape, then open and read the strongest sources in full. Snippets are not evidence.
5. **Log every claim as you read** (see Citation Log). Never rely on memory of where something came from.
6. **Triangulate.** A key claim needs either one Tier 1 source or two independent Tier 2 sources. Independent means not citing each other or the same press release.
7. **Check recency.** Record publication and "last updated" dates. For fast-moving topics (pricing, APIs, model capabilities, laws), prefer sources from the last 12 months and check the official changelog for later changes.
8. **Resolve conflicts** explicitly (see below).
9. **Check stop criteria**; if unmet, go back to step 3 for the weakest sub-question only.
10. **Write the report** with confidence per finding and open questions.

## Source Quality Tiers

| Tier | Examples | Use for |
| --- | --- | --- |
| 1 Primary | Official docs, specs/RFCs, source code, peer-reviewed papers, regulatory filings, datasets, first-party announcements, changelogs | Facts, numbers, definitions |
| 2 Expert secondary | Reputable journalism, maintainer blog posts, conference talks, review articles, well-documented independent benchmarks | Context, interpretation, verification of primary claims |
| 3 Community | Stack Overflow, forums, GitHub issues, Reddit, personal blogs | Real-world pain points, edge cases, leads to primary sources |
| 4 Low | SEO listicles, undated content farms, AI-generated summaries, vendor marketing comparing itself to competitors | Leads only; never cite as sole support |

Adjust down when: undated, no author, conflict of interest (vendor benchmarking itself), cites nothing, or is a copy of another source. Adjust up when: methodology is shown and reproducible.

## Citation Log
Keep a running log (scratch file or table) from the first source:

```markdown
| # | Claim (exact, with numbers) | Source (title, org/author) | URL | Published / updated | Tier | Notes |
|---|---|---|---|---|---|---|
| 1 | Plan X costs $20/user/month billed annually | Pricing page, VendorA | https://... | accessed 2026-12-17 | 1 | Monthly billing higher |
| 2 | p95 latency 120 ms on benchmark Y | Benchmark repo README | https://... | 2026-09 | 2 | Single region only |
```
- Quote or paraphrase precisely; keep units, dates, and conditions attached to numbers.
- Record the access date for pages that change (pricing, docs).
- One row per claim, so conflicts are easy to see side by side.

## Handling Conflicts
When sources disagree:
1. Check whether they actually measure the same thing (definitions, versions, dates, populations, test conditions).
2. Prefer the higher tier and the more recent source if the topic changed over time.
3. Prefer the source with visible methodology over an unexplained number.
4. Look for a third independent source to break the tie.
5. If still unresolved, report the range and both sources, and say why they may differ. Do not silently pick one.

## Stop Criteria
Stop when any of these holds:
- Every sub-question has a finding meeting the triangulation bar.
- The last 3-5 sources added nothing new (saturation).
- Remaining gaps cannot be closed with available sources (paywall, unpublished data); record them as open questions.
- The time/effort budget agreed with the user is spent; report what is known and what is not.

Do not stop just because one confident-sounding source agrees with your initial guess.

## Report Structure
```markdown
# <Question>

## Answer
2-5 sentences: the direct answer and overall confidence.

## Key Findings
1. <Finding> — Confidence: High. [1][3]
2. <Finding> — Confidence: Medium (single Tier 2 source; vendor-reported). [2]

## Comparison (if relevant)
Table of options vs criteria, each cell cited.

## Conflicts and Caveats
Where sources disagree and why; assumptions; scope limits.

## Open Questions
What could not be verified and what would resolve it.

## Sources
[1] Title — Org/Author, date. URL
```
Confidence levels:
- **High**: Tier 1 source or 2+ independent Tier 2 sources agree; recent; no credible contradiction.
- **Medium**: one good secondary source, or minor unresolved conflicts, or somewhat dated.
- **Low**: Tier 3/4 only, inferred, or sources conflict materially.

## Checklist
- [ ] Question restated with scope and decision context.
- [ ] Sub-questions cover the whole question.
- [ ] At least one disconfirming search per key claim.
- [ ] Every claim in the report maps to a logged source; no uncited numbers.
- [ ] Dates checked; stale sources flagged.
- [ ] Conflicts reported, not hidden.
- [ ] Confidence stated per finding; open questions listed.

## Pitfalls
- Citing a source you did not open, or attributing a claim to the wrong source.
- Circular sourcing: five articles repeating one press release count as one source.
- Confirmation bias: only searching phrasings that assume the answer.
- Stale facts presented as current (old pricing, deprecated APIs, superseded studies).
- Overstating certainty; precise-sounding numbers from weak sources.
- Burying the answer under process; lead with the conclusion.
