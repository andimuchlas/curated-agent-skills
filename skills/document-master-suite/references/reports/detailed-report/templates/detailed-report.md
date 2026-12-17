---
title: "[Title that states the main conclusion or the question answered]"
subtitle: "[Report type], [organization or unit]"
author: "[Author names, unit]"
date: "[YYYY-MM-DD]"
lang: en-US            # id-ID for Bahasa Indonesia
# bibliography: references.bib
# csl: apa.csl
---

<!--
Build:  pandoc detailed-report.md -o detailed-report.docx --toc -N --reference-doc mono-reference.docx
        (add --citeproc if bibliography is set above; in Word, update the table of contents field)
Unnumbered front matter uses {-}. Number tables, figures, and equations by hand ("Table 3.1") or
with pandoc-crossref if installed. Delete every placeholder and every empty section.
Indonesian headings: Pengendalian Dokumen, Ringkasan Eksekutif, Pendahuluan, Latar Belakang,
Tujuan, Ruang Lingkup dan Batasan, Metodologi, Sumber Data, Asumsi, Keterbatasan, Temuan,
Pembahasan, Kesimpulan dan Rekomendasi, Lampiran, Daftar Pustaka.
-->

# Document control {-}

| Version | Date         | Author | Change                    | Reviewed by |
|:--------|:-------------|:-------|:--------------------------|:------------|
| 0.1     | [YYYY-MM-DD] | [name] | First draft               | [name]      |
| 1.0     | [YYYY-MM-DD] | [name] | Issued after review       | [name]      |

Status: [Draft / Final]. Distribution: [who receives it]. Classification: [Internal / Confidential].

# Executive summary {-}

[Half a page to one page, written last, following the executive-report rules: the answer first,
three to five findings each with a number and its source reference (F1-F5), the recommendations
(R1-Rn), and the decision required with a date.]

# Introduction

## Background

[What happened or what is being decided, with dates and numbers. Two or three paragraphs.]

## Objectives and questions

This report answers:

- **Q1.** [Question 1, answerable with evidence.]
- **Q2.** [Question 2.]
- **Q3.** [Question 3.]

## Scope and exclusions

In scope: [period, units, geography, products]. Out of scope: [what is excluded and why].

# Methodology

## Data sources

: Table 2.1. Data sources

| ID     | Source                     | Owner or publisher | Period covered       | Retrieved      |
|:-------|:---------------------------|:-------------------|:---------------------|:---------------|
| D1     | [Dataset or document]      | [owner]            | [YYYY-MM to YYYY-MM] | [YYYY-MM-DD]   |
| D2     | [Interviews, n = 12]       | [unit]             | [dates]              | [dates]        |

## Methods

[How each question was answered: calculation, statistical test, sample and sampling method,
software and version. Enough detail for a colleague to repeat it.]

## Assumptions

- **A1.** [Assumption, its value, and why it is reasonable, e.g. exchange rate IDR 16,000 per USD
  (Bank Indonesia JISDOR average, [period]).]

## Limitations

[What the data and method cannot show and how that affects the findings. Be specific.]

# Findings

## Q1: [Question 1 restated as a heading, or the answer as a heading]

**F1. [Finding as a full sentence with its number.]** [Evidence and explanation. Cite the source or
the appendix table: see Table A.1.]

: Table 3.1. [What the table shows, unit]

| [Category]  | [Measure (unit)] | [Measure (unit)] |
|:------------|-----------------:|-----------------:|
| [row]       |            [0.0] |            [0.0] |

Source: [D1, Appendix A, Table A.1].

**F2. [Finding.]** [Evidence.]

## Q2: [Question 2]

**F3. [Finding.]** [Evidence.] Figure 3.1 shows [what].

[Insert Figure 3.1 as `![Figure 3.1. What is shown and the main takeaway. Source: D2.](figures/fig-3-1.png){width=80%}`;
grayscale, caption below, per plain-style.]

## Q3: [Question 3]

**F4. [Finding.]** [Evidence.]

# Discussion

[What the findings mean together, alternative explanations considered, how they compare with other
evidence or benchmarks [cite], and how the limitations in Section 2.4 affect confidence.]

# Conclusions and recommendations

## Conclusions

[One short paragraph per question: the answer to Q1, Q2, Q3, each pointing to its findings.]

## Recommendations

: Table 5.1. Recommendations traced to findings

| ID     | Recommendation (verb first)   | Based on   | Owner      | Due date        | Expected effect     |
|:-------|:------------------------------|:-----------|:-----------|:----------------|:--------------------|
| R1     | [Action]                      | F1, F2     | [name]     | [YYYY-MM-DD]    | [measurable effect] |
| R2     | [Action]                      | F3         | [name]     | [YYYY-MM-DD]    | [measurable effect] |

# References {-}

::: {#refs}
:::

[If not using `--citeproc`, list each source in the chosen style, with DOI or URL and access date.]

# Appendix A. Data tables {-}

: Table A.1. [Full data behind F1, unit]

| [Column] | [Column (unit)] |
|:---------|----------------:|
| [row]    |           [0.0] |

# Appendix B. Calculations {-}

[Each derived number with its formula, inputs, and result, e.g.]

$$
\text{Payback (months)} = \frac{\text{one-time cost}}{\text{monthly saving}}
= \frac{6.5}{(41.2 - 33.8)/12} = 10.5
$$

# Appendix C. Source list and evidence table {-}

| Claim or number | Location in report | Source           | Page or table | Verified by and date |
|:----------------|:-------------------|:-----------------|:--------------|:---------------------|
| [claim]         | [F1, Table 3.1]    | [D1 or citation] | [p. or table] | [name, YYYY-MM-DD]   |
