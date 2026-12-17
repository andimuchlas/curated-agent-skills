---
name: academic-manuscript
description: Writes journal articles and research papers to Q1 standard, covering common reviewer rejection reasons, IMRaD section by section (title, structured abstract, introduction with explicit contributions, related work, reproducible methods, results, discussion with limitations, conclusion), statistics reporting, reporting guidelines, verified BibTeX references, journal selection and predatory-journal checks, cover letter, response to reviewers, and a submission checklist, with a monochrome LaTeX template. Use when asked to write a Q1 paper, journal article, research paper, conference paper, or thesis chapter for publication, choose a journal, or respond to reviewers.
---

# Academic Manuscript

## Contents
- Overview
- When to Use
- Why Q1 Reviewers Reject
- Workflow
- Section by Section (IMRaD)
- Statistics Reporting
- Reporting Guidelines
- Figures, Tables, Equations, References
- Journal Selection
- Cover Letter
- Response to Reviewers
- Submission Checklist
- Pitfalls

## Overview

A Q1 paper makes one clear contribution, shows it with methods another group could repeat, and claims no more than the results support. Write it in the order a reviewer checks it: is the contribution new, are the methods sound, do the results support the claims? Every source goes through [source-validation](../../foundations/source-validation/SKILL.md), every equation through [formula-verification](../formula-verification/SKILL.md), and prose, tables, and figures follow [plain-style](../../foundations/plain-style/SKILL.md). The literature base comes from [literature-review](../literature-review/SKILL.md).

Template: `templates/article.tex` (article class, monochrome, numbered equations, booktabs table, natbib) and `templates/references.bib` (one placeholder entry to delete). If the journal provides a LaTeX class or Word template, use theirs and move the content over.

## When to Use

- Drafting or restructuring a journal article, conference paper, or publishable thesis chapter.
- Choosing a target journal or checking whether a journal is legitimate.
- Writing the cover letter or the response to reviewers.
- Indonesian context: articles for SINTA-accredited national journals follow the same structure. Write in formal Bahasa Indonesia (EYD), keep technical terms consistent, and check the author guidelines for the required English abstract.

## Why Q1 Reviewers Reject

| Reason | What the reviewer sees | Prevention |
| :--- | :--- | :--- |
| Unclear novelty | Cannot say in one sentence what is new | Explicit contribution list in the introduction; one-sentence test before writing |
| Weak positioning | Missing or outdated related work; key recent papers absent | Search the last 2–3 years; state how each close work differs |
| Weak methods | No control, small or unjustified sample, confounds, leakage, wrong test | Justify design and sample size; address confounds; match test to data |
| Unreproducible | Parameters, data, preprocessing, or code missing | Methods detailed enough to repeat; data and code availability statement |
| Overclaiming | Causal language from correlational data; generalising beyond the sample | Claims scaled to design; limitations section that names consequences |
| Statistics without substance | p-values only, no effect sizes or CIs, many tests uncorrected | Effect size + CI for every main result; correction or pre-registration |
| Out of scope | Topic outside the journal's aims | Read aims and scope and recent issues before choosing |
| Poor writing | Reviewer cannot follow the argument | plain-style rules; first sentence of each paragraph carries the point |

## Workflow

```
1. Contribution  → write the 1–3 contributions as checkable sentences; stop if you cannot
2. Journal       → shortlist 2–3 journals (Journal Selection); read author guidelines
3. Evidence      → literature review; verify every source; build the BibTeX file
4. Figures/tables→ make the main results figures and tables first; the paper explains them
5. Methods + Results → write these first, while details are fresh
6. Intro + Related Work + Discussion → frame around the verified results
7. Conclusion, Abstract, Title → last, from the finished paper
8. Check         → formulas verified, statistics complete, reporting checklist, plain-style review
9. Submit        → cover letter, checklist, declarations
```

## Section by Section (IMRaD)

**Title.** States the finding or the specific question, with the key variables and population or system. No "A Study of", "Novel", or puns. Under about 20 words.

**Abstract** (≤ 250 words unless the journal says otherwise; structured if required). One or two sentences each: context, gap, method (design, data, n), main result with numbers, implication. No citations, no undefined abbreviations, no claims absent from the paper.

**Introduction** (funnel): the problem and why it matters → what is known, cited → the specific gap → the question or hypothesis → explicit contributions ("This paper makes three contributions: (1) ..., (2) ..., (3) ...") → short outline. The gap must be real: show it with the literature, not with "to the best of our knowledge, no study has...".

**Related work** (separate section or part of the introduction, per field): grouped by approach or finding, not paper by paper. For each group, state what it established and how this paper differs. Cite the closest competing work directly and compare fairly.

**Methods**: enough detail to replicate. Data source and sampling; inclusion/exclusion; sample size justification (power analysis or precision target); materials, instruments, and their validity/reliability; procedure; model and equations with symbols defined; parameter values and how they were chosen; software and versions; statistical analysis plan; pre-registration; ethics approval (committee and number) and consent. Code and data availability.

**Results**: findings in the order of the research questions, with numbers, effect sizes, and uncertainty. No interpretation, no literature comparison. Report negative and null results for planned analyses. Label exploratory analyses as such.

**Discussion**: principal finding first, then comparison with prior work (agreement and disagreement, cited), possible explanations marked as interpretation, implications for theory and practice, and **limitations and threats to validity** (internal, external, construct, statistical conclusion), each with what it means for the conclusions. Future work only where specific.

**Conclusion**: answer the question and restate the contribution in a few sentences. No new results, citations, or claims.

**Declarations** (per journal): data and code availability, funding, competing interests, author contributions (CRediT roles where used), ethics, and generative-AI use disclosure where the journal requires it. AI tools are not listed as authors.

## Statistics Reporting

- For each main result: estimate, effect size, 95% CI, test statistic with degrees of freedom, exact p-value (p < .001 below that; never "p = 0.000"), and n per group. Example: "t(236) = −3.52, p < .001, d = −0.46, 95% CI [−0.72, −0.20]".
- State the model fully: outcome, predictors, covariates, random effects, link function, and how assumptions were checked.
- Correct for multiple comparisons or state that analyses were exploratory.
- Report how missing data and outliers were handled, decided before seeing results where possible.
- Machine learning papers: held-out test set never used for tuning, baselines tuned with equal effort, mean and spread over several seeds or folds, and a significance test or CI for differences.
- Reserve "significant" for statistical significance; distinguish it from practical importance.
- Recompute every number in the text from the source data or output before submission.

## Reporting Guidelines

Follow the guideline that matches the study design and submit its checklist when the journal asks. The EQUATOR Network collects them.

| Design | Guideline |
| :--- | :--- |
| Randomized controlled trial | CONSORT |
| Trial protocol | SPIRIT |
| Systematic review / meta-analysis | PRISMA |
| Observational study (cohort, case-control, cross-sectional) | STROBE |
| Diagnostic accuracy study | STARD |
| Prediction model development or validation | TRIPOD |
| Animal research | ARRIVE |
| Qualitative interviews and focus groups | COREQ |
| Case report | CARE |

## Figures, Tables, Equations, References

- Figures and tables per plain-style: grayscale, booktabs three-rule tables, captions above tables and below figures, vector PDF figures, every item referenced in the text.
- Equations numbered and verified; symbols defined at first use with units; full derivations in an appendix (see formula-verification).
- References in BibTeX. Get each entry from the DOI (`curl -LH "Accept: application/x-bibtex" https://doi.org/<doi>`) or a database export, then check every field against the article. Then run `python3 ../../foundations/source-validation/scripts/verify_refs.py references.bib` (path relative to this skill folder) to check DOI, metadata, and retraction status. Never add an entry you have not retrieved.
- Cite the primary source for a claim, recent work for the state of the art, and the journal's own recent relevant papers when they exist. Excessive self-citation is a red flag to editors.

## Journal Selection

1. **Scope:** read the aims and scope and the last year of issues. Does the journal publish this type of paper (method, application, review)?
2. **Quartile:** check the quartile in the **specific subject category** on SJR (SCImago, based on Scopus) and, if required, Journal Citation Reports (Web of Science, subscription). A journal can be Q1 in one category and Q2 in another; use the category that matches the paper and the year your institution counts.
3. **Indexing:** confirm current indexing in the Scopus source list or Web of Science Master Journal List, not only on the journal's website. Check that the journal is not on the Scopus discontinued titles list.
4. **Legitimacy:** check DOAJ for open-access journals and the Think.Check.Submit checklist. Warning signs: guaranteed acceptance or acceptance within days, fees disclosed only after acceptance, invitation emails praising your "esteemed work", editorial board members who do not list the role, an impact factor from an unknown metric provider. Watch for hijacked journals: compare the website URL with the one listed in Scopus or SJR.
5. **Practicalities:** article processing charge, open-access options and funder mandates, word and figure limits, typical time to first decision, and preprint policy.
6. **Indonesian national journals:** check the SINTA accreditation level (S1 highest to S6) and that the accreditation is current for the issue year.

## Cover Letter

```
Dear Dr [Editor name],

We submit "[Title]" for consideration as a [article type] in [Journal].

[One sentence: the problem.] [One or two sentences: what we did and the main result, with a number.]
[One sentence: why it fits this journal's readership, referring to its scope or recent related papers.]

The manuscript is original, is not under consideration elsewhere, and all authors approved it.
[Preprint: posted at (server, DOI).] [Competing interests: none.] [Data and code: (repository).]
[Suggested reviewers, if requested: name, affiliation, email, reason; no recent co-authors.]

Sincerely,
[Corresponding author, affiliation, ORCID, email]
```

## Response to Reviewers

Point by point, every comment, in the order received. Quote the comment, answer it, and say exactly what changed and where.

```
Reviewer 2, Comment 3
> The sample size seems small for the subgroup analysis.

Response: We agree. We added a power analysis (Section 3.4) showing 80% power to detect d = 0.5 only in
the full sample, and relabeled the subgroup analysis as exploratory (Section 4.3; Table 4 note).
Changes: p. 9, lines 212–220; p. 14, lines 340–342.
```

Rules: thank once at the top, not in every reply; disagree with evidence and courtesy when the reviewer is wrong; do not promise changes you did not make; submit a tracked-changes or highlighted version if the journal asks for one.

## Submission Checklist

- [ ] Contributions stated explicitly in the introduction and supported by the results
- [ ] Related work includes the closest and the most recent studies, compared fairly
- [ ] Methods sufficient to replicate; data and code availability stated
- [ ] Every main result has effect size and CI; tests, df, exact p reported; multiple comparisons handled
- [ ] Reporting guideline checklist completed where one applies
- [ ] Claims match the design (no causal claims from correlational data); limitations name their consequences
- [ ] Every equation verified; every symbol defined with units
- [ ] Every reference retrieved and verified (DOI, metadata, not retracted); placeholder BibTeX entry deleted
- [ ] Figures grayscale and vector; tables booktabs; all referenced in text in order
- [ ] Abstract within the word limit, numbers match the results; title informative
- [ ] Journal scope, quartile (subject category), indexing, and legitimacy checked
- [ ] Author guidelines followed: length, format, reference style, declarations, ORCID, ethics
- [ ] plain-style self-review passed; text proofread in the submission language
- [ ] Cover letter written; suggested reviewers have no conflicts

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Contribution described as "we study X" | State what is new and what it enables, as checkable claims |
| "To the best of our knowledge, no study has..." as the only evidence of a gap | Show the gap with a structured search and the closest work |
| Results section full of interpretation | Move interpretation to Discussion |
| Limitations as a ritual list | Say what each limitation does to the conclusions |
| Abstract written first and never updated | Write it last; check every number against Results |
| Choosing a journal by quartile alone | Scope and readership first, then quartile in the right category |
| Reference list exported once and never checked | Verify each entry; many exports have wrong years, cases, or missing DOIs |
| Submitting the generic template to a journal with its own class | Use the journal's template |
