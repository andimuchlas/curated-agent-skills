---
name: detailed-report
description: Writes full analytical reports (10-60 pages) with document control, an answer-first executive summary, scope and exclusions, methodology with dated data sources and assumptions, findings organized by question, recommendations traced to numbered findings (R1 from F1), numbered tables and figures, appendices, and a fact/number/peer review pass, plus a Pandoc Markdown template. Use when asked to write a detailed report, analytical report, research report, technical report, audit or evaluation report, feasibility study, laporan lengkap, laporan analisis, laporan penelitian, or kajian.
---

# Detailed Report

## Contents
- Overview
- When to Use
- Structure
- Workflow
- Front Matter
- Introduction and Methodology
- Findings, Discussion, Conclusions
- Traceability: Findings to Recommendations
- Numbering and Cross-References
- Appendices and Number Traceability
- Review Process
- Checklist
- Pitfalls

## Overview

A detailed report is the record a reviewer, auditor, or successor uses to check the reasoning behind a decision. It must let a reader answer three questions for any statement: where does this number come from, how was it computed, and which recommendation depends on it. The executive summary gives the answer; the body gives the proof.

Writing style follows [plain-style](../../foundations/plain-style/SKILL.md); finding, verifying, and citing sources follow [source-validation](../../foundations/source-validation/SKILL.md). The executive summary follows [executive-report](../executive-report/SKILL.md).

## When to Use

- An analysis must be documented in full: evaluation, audit, feasibility study, market or policy analysis, technical investigation, consultancy deliverable.
- Readers include specialists who will check the method and numbers, not only decision-makers.
- Use an executive report alone when the reader only needs the decision and nobody will audit the analysis.

## Structure

| No. | Part | Indonesian | Purpose |
| :--- | :--- | :--- | :--- |
| — | Title page, document control | Halaman judul, pengendalian dokumen | Identity, version, status, reviewers |
| — | Executive summary | Ringkasan eksekutif | Answer, key findings, recommendations, decision required |
| — | Table of contents | Daftar isi | Generated (`--toc`) |
| 1 | Introduction | Pendahuluan | Background, objectives and questions, scope and exclusions |
| 2 | Methodology | Metodologi | Data sources with dates, methods, assumptions, limitations |
| 3 | Findings | Temuan | One subsection per question; findings F1, F2, … |
| 4 | Discussion | Pembahasan | Meaning, alternative explanations, comparison, confidence |
| 5 | Conclusions and recommendations | Kesimpulan dan rekomendasi | Answers to the questions; R1, R2, … mapped to findings |
| — | References | Daftar pustaka | Verified sources in one citation style |
| A, B, C | Appendices | Lampiran | Data tables, calculations, source and evidence table |

Template: [templates/detailed-report.md](templates/detailed-report.md). Build with `pandoc detailed-report.md -o report.docx --toc -N --reference-doc mono-reference.docx` (see [document-production](../../production/document-production/SKILL.md)).

## Workflow

1. **Write the questions first** (Q1–Q5). Each must be answerable with evidence. The questions drive the findings structure, the method, and the conclusions.
2. **Fix scope and exclusions** with the requester before analysis: period, units, geography, what is deliberately not covered.
3. **Register data sources** (D1, D2, …) with owner, period covered, and retrieval date as you collect them. Verify external sources per source-validation and log them in the evidence table (Appendix C).
4. **Analyze per question.** Record every calculation in the appendix as you go, not at the end.
5. **Draft findings** as numbered headline sentences (F1, F2, …) under each question.
6. **Draft discussion, then conclusions and recommendations**, each recommendation citing the findings it rests on.
7. **Write the executive summary last**, using the executive-report rules.
8. **Number** sections, tables, figures, and equations; insert cross-references.
9. **Review**: fact check, number check, peer review (see Review Process). Record reviewers in document control.
10. **Produce** DOCX/PDF, update the table of contents field, and inspect every page.

## Front Matter

- **Title page**: title stating the conclusion or the question answered, organization, authors, date, version, classification.
- **Document control** table: version, date, author, change, reviewer. Status "Draft" until reviews are done. Version 1.0 is the first issued version.
- **Executive summary**: half a page to two pages. It must stand alone: a reader who reads nothing else knows the answer, the 3–5 findings that support it (with F-numbers), the recommendations (with R-numbers), and the decision required.
- **Table of contents**: generated, not typed. Add lists of tables and figures only when there are more than about ten of each.

## Introduction and Methodology

**Introduction** (Pendahuluan): background in two or three paragraphs with dates and numbers; objectives stated as the numbered questions; scope and exclusions as plain statements ("In scope: retail branches in Java, January 2024–June 2026. Out of scope: corporate accounts, because they are priced centrally.").

**Methodology** (Metodologi) must allow a competent colleague to repeat the work:

| Element | What to state |
| :--- | :--- |
| Data sources | ID, name, owner, period covered, retrieval or extraction date, version |
| Sample | Population, sample size, selection method, response rate |
| Methods | Calculation or statistical method, tests with assumptions checked, software and version |
| Assumptions | A1, A2, … each with its value, basis, and source (e.g. exchange rate, discount rate, growth rate) |
| Limitations | What the data or method cannot show and which findings that affects |

## Findings, Discussion, Conclusions

**Findings are organized by question, not by data source.** A chapter per dataset ("Survey results", "Interview results", "Financial data") forces the reader to assemble the answer. Instead, under "Q2: Why did SME churn rise?", bring together the survey, interview, and financial evidence that answers Q2.

- Each finding: bold headline sentence with F-number and its number, then evidence, then the source or appendix reference.
- Report what was found, including results that contradict the expected answer.
- Distinguish observation ("churn rose from 8% to 14%") from inference ("most likely because of the price change in March").

**Discussion** (Pembahasan): what the findings mean together; alternative explanations considered and why they were rejected; comparison with benchmarks or published evidence (cited); how the limitations affect confidence in each finding.

**Conclusions** answer each question directly in the order of the questions. No new evidence appears in the conclusions.

## Traceability: Findings to Recommendations

Every recommendation cites the findings it rests on, and every finding cites its source. A recommendation with no supporting finding is opinion; delete it or add the analysis.

| ID | Recommendation | Based on | Owner | Due | Expected effect |
| :--- | :--- | :--- | :--- | :--- | :--- |
| R1 | Reinstate the SME price tier at IDR 450,000/month | F3, F4 | Head of Pricing | 2027-03-01 | Churn back to ≤ 9% by Q3 2027 |
| R2 | Add a 60-day renewal call for SME accounts | F5 | Sales Ops | 2027-02-15 | Renewal rate +5 pp |

Check the reverse direction too: a major finding with no recommendation and no stated reason ("no action needed because…") is a gap.

## Numbering and Cross-References

- Sections numbered (`-N`): 1, 1.1, 1.1.1. Front matter, references, and appendices unnumbered (`{-}`) with their own letters (Appendix A).
- Tables and figures numbered by chapter (Table 3.2, Figure 4.1) or consecutively (Table 7); pick one scheme. Appendix items use the letter: Table A.1.
- Equations numbered at the right margin when referenced: (2.1).
- Table captions above, figure captions below, per plain-style.
- Cross-reference by number in the text ("Table 3.2 shows…"), never by position ("the table below"). Use pandoc-crossref if available, or number by hand and re-check after every reorder.
- Findings F1–Fn and recommendations R1–Rn are numbered once and never renumbered after review starts; retire a number rather than reuse it.

## Appendices and Number Traceability

Every number in the body is traceable to one of: a cited source with page or table, an appendix data table, or an appendix calculation. A practical rule: if a reader asks "where is this from?", the answer is written next to the number or in the appendix it points to.

- **Appendix A, data tables**: the full tables behind summarized figures, with source and extraction date.
- **Appendix B, calculations**: each derived number with formula, inputs (with their sources), and result. Example: payback = 6.5 / ((41.2 - 33.8) / 12) = 10.5 months.
- **Appendix C, source list and evidence table**: claim, location in the report, source, page or table, who verified it and when. The format is in source-validation.
- Keep the analysis files (spreadsheet, notebook, query) under version control or attached, and name them in the methodology.

## Review Process

| Review | Who | What they check |
| :--- | :--- | :--- |
| Fact check | Someone other than the author | Each claim against its source: the source exists, says what the report says, and is current. Uses Appendix C. |
| Number check | Someone with the data | Recompute every derived number from Appendix B; check totals add up, percentages vs percentage points, units, rounding, same figure identical everywhere it appears |
| Peer review | Subject-matter expert | Method suits the question, assumptions reasonable, alternative explanations considered, recommendations follow from findings |
| Style and layout | Author | plain-style checklist; numbering and cross-references; output inspected page by page |

Record each review in document control with name and date. Fix issues in the source file, not in the exported DOCX.

## Checklist

- [ ] Questions stated; findings organized by question; conclusions answer each question
- [ ] Scope and exclusions explicit; data sources listed with owner, period, and retrieval date
- [ ] Assumptions numbered with values and basis; limitations specific
- [ ] Every finding numbered (F), with a number and a source or appendix reference
- [ ] Every recommendation numbered (R), mapped to findings, with owner, due date, expected effect
- [ ] Every number in the body traceable to a source, appendix table, or calculation
- [ ] Sections, tables, figures, equations numbered; all cross-references correct after final edits
- [ ] Executive summary stands alone and follows executive-report rules
- [ ] Fact check, number check, and peer review done and recorded in document control
- [ ] Sources verified per source-validation; plain-style checklist passed; output inspected

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Findings chapter per data source | Reorganize by question; combine evidence per question |
| Methodology too vague to repeat ("data was analyzed") | Name the data, period, method, software, and assumptions |
| Recommendations that appear from nowhere | Map each R to F-numbers; delete or support orphans |
| Same figure differs between summary and body | Number check: search for each key figure and confirm one value |
| "See the table below" after layout shifts | Cross-reference by number |
| Limitations section that lists generic caveats | State which finding each limitation affects and how much |
| Appendix dump of raw output nobody can read | Each appendix table has a caption, units, source, and is referenced from the body |
| Executive summary written first and never updated | Write it last; re-check it against the final findings |
