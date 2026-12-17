---
name: literature-review
description: Researches what the published literature actually says about a theory or claim, covering question framing (PICO/PEO), database choice and Boolean search strings, snowballing, screening with inclusion/exclusion criteria and a PRISMA-style count log, a source quality hierarchy, critical reading of methods and effect sizes, an evidence/synthesis matrix, contradictory findings, and stating consensus, contested points, and gaps. Use when asked to validate a theory with journals, find evidence for or against a claim, write a literature review or related-work section, or check whether research supports an idea.
---

# Literature Review

## Contents
- Overview
- When to Use
- Search With Tools, Not Memory
- Workflow
- 1. Frame the Question
- 2. Search Strategy
- 3. Screening and the Count Log
- 4. Source Quality Hierarchy
- 5. Read for the Claim
- 6. Evidence Matrix
- 7. Synthesize
- Worked Example
- Checklist
- Pitfalls

## Overview

A literature review answers a question: what does the evidence show about this claim, how strong is it, and where does it run out? It is not a list of summaries. The output is a synthesis organised by finding, with every statement traceable to studies you retrieved and read. Verifying each reference (DOI, metadata, retraction, journal quartile) is covered in [source-validation](../../foundations/source-validation/SKILL.md); writing style in [plain-style](../../foundations/plain-style/SKILL.md).

## When to Use

- "Is this theory supported by journals?" or "find papers that validate X."
- Writing the literature review chapter of a thesis (skripsi, tesis, disertasi) or the related-work section of a paper.
- Checking whether a claim in a report or proposal has evidence behind it.

## Search With Tools, Not Memory

An agent must find literature with real search tools: web search, WebFetch, or the APIs below. Never list papers from memory: recalled titles, authors, years, and DOIs are often wrong or nonexistent. If no search tool is available, say so and give the user the search strings to run instead of a reference list.

| Source | Access | Notes |
| :--- | :--- | :--- |
| Scopus, Web of Science | Institutional subscription (many Indonesian universities have one) | Curated indexes; best for systematic searches; export results to RIS/BibTeX |
| OpenAlex | Free API, `https://api.openalex.org/works?search=...` | Broad, open; a small shared daily budget without a key; ask the user before registering one |
| Semantic Scholar | Free API, `https://api.semanticscholar.org/graph/v1/paper/search?query=...` | Citation graph; rate-limited (HTTP 429) without a key, so back off and retry |
| Google Scholar | Web only, no official API | Widest recall including theses; weak filtering; use for coverage checks and snowballing |
| arXiv | Free API, `https://export.arxiv.org/api/query?search_query=...` | Preprints are **not peer reviewed**; check whether a published version exists |
| PubMed | Free web and API | Biomedical and health topics |
| Garuda, SINTA | Web | Indonesian national journals; SINTA gives national accreditation level (S1–S6) |

Useful OpenAlex calls (no user data in the request):

```bash
# Search with year and type filters
curl -s 'https://api.openalex.org/works?search="spaced repetition" retention&filter=publication_year:2015-2025,type:article&per_page=25&select=id,doi,title,publication_year,cited_by_count'
# Forward snowballing: works that cite W123...
curl -s 'https://api.openalex.org/works?filter=cites:W123&per_page=50&select=id,doi,title,publication_year'
# Backward snowballing: what W123 cites
curl -s 'https://api.openalex.org/works/W123?select=id,title,referenced_works'
```

## Workflow

```
1. Frame      → one answerable question or a precise claim; define terms
2. Protocol   → databases, search strings, date range, languages, inclusion/exclusion criteria (write them down first)
3. Search     → run strings in ≥ 2 databases; export results; log counts and search date
4. Screen     → deduplicate; title/abstract screen; full-text screen with reasons for exclusion
5. Snowball   → backward and forward from the included core papers; screen the new hits the same way
6. Appraise   → quality level and risk of bias per study
7. Extract    → evidence matrix row per study
8. Synthesize → by finding: consensus, contested, gap; with strength of evidence
```

## 1. Frame the Question

A vague topic ("social media and students") gives an unreadable pile of results. Turn it into a question with defined parts:

| Framework | Parts | Fits |
| :--- | :--- | :--- |
| PICO | Population, Intervention, Comparison, Outcome | Interventions, treatments, programs |
| PEO | Population, Exposure, Outcome | Associations, observational questions |
| Precise claim | "X causes/predicts Y in population Z under condition W" | Validating a stated theory |

Also fix: outcome measures that count, study designs accepted, date range and why, languages (English plus Bahasa Indonesia if the context is Indonesian).

## 2. Search Strategy

1. List synonyms per concept, including spelling variants and Indonesian terms when searching Indonesian databases ("spaced repetition" OR "pengulangan berjarak").
2. Combine synonyms with OR inside a concept, concepts with AND. Use quotes for phrases and `*` for truncation where the database supports it. Field tags differ: Scopus `TITLE-ABS-KEY(...)`, Web of Science `TS=(...)`.
3. Test the string: does it retrieve 3–5 known relevant papers? If not, add terms. If results run to tens of thousands, add a concept or restrict fields.
4. Run in at least two databases; record database, exact string, filters, date run, and hit count.
5. Snowball from the included core papers: backward (their reference lists) and forward (papers citing them). Stop when a round adds no new included studies.
6. Search for the newest work separately (last 2–3 years), because Q1 reviewers check that you cite it.

## 3. Screening and the Count Log

Write inclusion and exclusion criteria before screening and apply them the same way to every record.

```
Inclusion:  empirical study; population = university students; outcome = delayed retention test (≥ 1 day);
            comparison with massed or no-spacing condition; peer-reviewed; 2005–2025; English or Indonesian
Exclusion:  no comparison group; retention measured only immediately; full text unavailable; duplicate dataset
```

Count log (PRISMA-style; report it, and draw the PRISMA 2020 flow diagram for a formal systematic review):

| Stage | Count |
| :--- | ---: |
| Records identified: Scopus / WoS / other | n / n / n |
| Duplicates removed | n |
| Records screened (title/abstract) | n |
| Records excluded at title/abstract | n |
| Full texts assessed | n |
| Full texts excluded, by reason (no comparison: n; immediate test only: n; ...) | n |
| Added by snowballing | n |
| Studies included | n |

## 4. Source Quality Hierarchy

Default order of evidential weight, strongest first:

1. Systematic reviews and meta-analyses (check their own quality, e.g. with AMSTAR 2)
2. Randomized controlled trials and other strong experimental designs; large pre-registered studies
3. Observational studies (cohort, case-control, cross-sectional), strongest when large and well-controlled
4. Theory and conceptual papers (define constructs and mechanisms; are not evidence that an effect exists)
5. Preprints (unreviewed; cite as preprints and check for a published version)
6. Grey literature: theses, reports, working papers, conference abstracts

Design is a starting point, not a verdict. A small, unblinded RCT can be weaker than a large, careful cohort study. Assess risk of bias with an established tool where one fits the design (Cochrane RoB 2 for randomized trials, ROBINS-I for non-randomized intervention studies). Journal quartile and SINTA level describe the venue, not the study; checking them is part of [source-validation](../../foundations/source-validation/SKILL.md).

## 5. Read for the Claim

Read the methods and results, not just the abstract. For each study record:

- **Design and sample:** who, how many, how selected; was there a control group; randomization; attrition.
- **Measures:** how the outcome was measured, and whether that matches your question's outcome.
- **Effect size with uncertainty:** Cohen's d, odds ratio, r, or raw difference, with CI. A small p-value with a tiny effect does not support a practical claim.
- **Analysis:** pre-registered or exploratory; many outcomes tested without correction; covariates chosen after the fact.
- **Replication:** has it been replicated, failed to replicate, or been corrected or retracted?
- **Fit:** does the study support **your** claim, or something adjacent (different population, short-term outcome, correlational data used for a causal claim)?

## 6. Evidence Matrix

One row per included study. Keep it in a spreadsheet or CSV alongside the BibTeX file; it becomes the appendix table and the basis for every synthesis sentence.

| Key | Design, n | Population, setting | Exposure/intervention vs comparison | Outcome measure | Effect (95% CI) | Supports claim? | Quality/RoB | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

"Supports claim?" takes one of: yes, partly (state the condition), no, unclear.

## 7. Synthesize

Organise by finding, not by paper. For each finding state one of three positions and give the basis:

| Position | Basis | Example phrasing (EN / ID) |
| :--- | :--- | :--- |
| Consensus | Several independent, adequate studies or a good meta-analysis agree | "Spacing improves delayed recall in adults [refs]." / "Pengulangan berjarak meningkatkan retensi jangka panjang pada orang dewasa [refs]." |
| Contested | Adequate studies disagree | "Evidence on X is mixed: three trials found..., two found no effect [refs]; the difference tracks retention interval." |
| Gap | Few or no adequate studies | "No study we found tested X in vocational students; all samples were university undergraduates." |

When findings contradict each other:

1. Check whether the studies measure the same thing (population, dose, outcome, follow-up time).
2. Compare quality: weight larger, better-controlled, pre-registered studies more.
3. Look for moderators that explain the split, and say so only if the data show it.
4. Consider publication bias: small positive studies with no null counterparts are a warning sign.
5. Do not count votes ("7 positive vs 3 negative"); report effect sizes and quality.
6. If it cannot be resolved, report the disagreement plainly. That is a valid result.

## Worked Example

All entries below are **illustrative placeholders**, not real studies. Replace them with records you retrieved.

Question (PICO): in university students (P), does spaced study (I) compared with massed study (C) improve retention measured at least one day later (O)?

```
Scopus:
TITLE-ABS-KEY( ("spaced repetition" OR "spacing effect" OR "distributed practice" OR "spaced practice")
  AND ("massed practice" OR "massed study" OR cramming)
  AND (retention OR "long-term memory" OR "delayed test" OR recall)
  AND (student* OR undergraduate* OR "higher education") )
  AND PUBYEAR > 2004
```

| Key | Design, n | Population | I vs C | Outcome | Effect (95% CI) | Supports? | RoB | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [Illustrative A] | RCT, n = 120 | Undergraduates, one university | 3 spaced sessions vs 1 massed | Recall at 7 days | d = [value] ([lo], [hi]) | yes | low | Pre-registered |
| [Illustrative B] | Cohort, n = 900 | First-year students | Self-reported spacing vs cramming | Final exam score | r = [value] ([lo], [hi]) | partly | moderate | Correlational; self-report |
| [Illustrative C] | Meta-analysis, k = [n] | Mixed ages | Spaced vs massed | Delayed recall | g = [value] ([lo], [hi]) | yes | AMSTAR 2: [rating] | Few studies with > 30-day delay: gap |

## Checklist

- [ ] Question framed (PICO/PEO or precise claim); criteria written before screening
- [ ] Every reference found through a search tool and retrieved, none from memory
- [ ] ≥ 2 databases searched; strings, filters, dates, and counts logged
- [ ] Backward and forward snowballing done; recent work (last 2–3 years) covered
- [ ] Count log complete; exclusions have reasons
- [ ] Each included study read beyond the abstract; effect sizes and CIs extracted
- [ ] Each reference verified per source-validation (DOI, metadata, retraction, venue)
- [ ] Synthesis organised by finding with consensus / contested / gap stated
- [ ] Preprints and grey literature labeled as such

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Reference list written from memory | Search, retrieve, verify; or say no search tool is available |
| Searching only for supporting evidence | Search for null and contrary results with the same string; report them |
| One database, one string | Two or more databases, tested strings, snowballing |
| Summaries paper by paper ("Smith found... Lee found...") | Synthesize by finding, with the evidence matrix behind it |
| Citing a review for a claim it only mentions in passing | Cite the primary study the review relies on, after reading it |
| Treating a correlational study as causal evidence | Match the claim's strength to the design |
| Quartile or SINTA rank used as proof a study is correct | Appraise the study itself; venue is a screening signal only |
| Preprint cited as established | Label it a preprint; check for a published version or retraction |
