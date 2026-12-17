---
name: source-validation
description: Finds, verifies, and cites sources for research papers and reports, covering source hierarchy, retrieving the actual text, verifying DOIs and metadata with a Crossref/OpenAlex script, retraction checks, journal quartile and predatory-journal checks (SJR, Scopus, SINTA, DOAJ), claim-to-source evidence tables, quoting vs paraphrasing, and citation styles (APA 7, IEEE, Vancouver). Use when citing sources, validating references or a bibliography, checking whether a journal is Q1, checking whether a paper is retracted, or making sure a report's numbers are backed by real sources.
---

# Source Validation

## Contents
- Overview
- Source Hierarchy
- Workflow
- Verify References with the Script
- Journal Quality Checks
- Claim-to-Source Evidence Table
- Citing Correctly
- Citation Styles
- Checklist
- Common Pitfalls

## Overview

A citation is a promise that the reader can find the source and that it says what you claim. Language models produce plausible but non-existent references and misattribute findings, so **nothing is cited from memory**. Every source is retrieved, read at the relevant passage, and its metadata verified before it enters the document.

## Source Hierarchy

Prefer the highest tier that answers the question. State the tier when it matters ("a single observational study suggests…").

| Tier | Academic | Reports / business |
| :--- | :--- | :--- |
| 1 | Systematic reviews and meta-analyses in indexed journals; authoritative standards (ISO, IEEE, NIST) | Primary data: official statistics (BPS, World Bank, IMF, central banks), regulator filings, audited financial statements, laws and regulations (JDIH, peraturan.go.id) |
| 2 | Peer-reviewed empirical studies (Q1/Q2 journals, top conferences in CS) | Company reports and filings, peer-reviewed research |
| 3 | Books from academic publishers, theses | Reputable research firms and industry bodies (state their methodology) |
| 4 | Preprints (arXiv, SSRN, medRxiv): unreviewed, label them as such | Quality journalism citing primary sources: trace to the primary source and cite that |
| Avoid | Predatory journals, retracted papers, unsourced web pages, AI-generated summaries, Wikipedia (use it only to find primary sources) | Blogs, press releases as evidence of fact, unsourced statistics, "studies show" claims |

## Workflow

1. **Search with tools, not memory.** Use web search, Google Scholar, Scopus/Web of Science (if available), OpenAlex, Semantic Scholar, Crossref, or the official statistics portal. Record the query and date.
2. **Retrieve the source itself.** Open the DOI landing page or PDF. For paywalled papers, use the abstract only for what the abstract states, and say so in your notes if the full text was unavailable.
3. **Read the passage** that supports your claim. Record page, section, table, or equation number.
4. **Check the source's quality:** venue (next sections), methods and sample size, date (is it superseded?), conflicts of interest, and whether later work contradicts it.
5. **Verify metadata** with `scripts/verify_refs.py` (below).
6. **Log it** in the evidence table before writing the sentence that uses it.

## Verify References with the Script

`scripts/verify_refs.py` (stdlib Python, no install) checks a `.bib` file or a list of DOIs:

```bash
python3 scripts/verify_refs.py references.bib --json ref-report.json
# optional: --mailto <email> to use the Crossref/OpenAlex polite pool (ask the user before using their address)
```

| Status | Meaning | Action |
| :--- | :--- | :--- |
| `OK` | DOI resolves; title, first author, and year match | Keep |
| `MISMATCH` | DOI resolves but metadata differs | Fix the entry from the landing page; a mismatch often means the DOI belongs to a different paper |
| `NOT_FOUND` | DOI does not resolve in Crossref | Check for typos; DataCite DOIs (datasets, some repositories) need checking at doi.org; otherwise the reference may be fabricated, so remove it |
| `RETRACTED` | Crossref or OpenAlex flags a retraction | Do not cite as evidence; cite only when discussing the retraction itself |
| `CANDIDATE` | No DOI in the entry; best search match shown | Confirm by hand that it is the version of record (journal/proceedings, not a repost); add its DOI |
| `ERROR` | Network or parsing problem | Re-run; check the entry manually |

The script does not check quartile or indexing. Books, laws, statistics tables, and web pages without DOIs need manual verification: the URL opens, title/author/date match, and you record an access date.

## Journal Quality Checks

- **Quartile:** look up the journal in SCImago Journal Rank (scimagojr.com) or Scopus. Quartile is per **subject category and year**; report it as such ("Q1 in Applied Mathematics, SJR 2024").
- **Indexing:** Scopus / Web of Science for international work; **SINTA** (the ministry's Science and Technology Index; its domain has changed with ministry restructurings, so search for the current portal) ranks Indonesian national journals S1–S6.
- **Predatory signals:** not in DOAJ despite claiming open access, aggressive solicitation, review promised in days, fake impact metrics, scope that covers everything, journal name imitating a known journal. Check Think.Check.Submit criteria. Delisted or discontinued titles in Scopus are a red flag.
- **Conferences (CS/engineering):** use the publisher (IEEE, ACM, Springer LNCS) and the venue's reputation in the field; note that conference papers are not "Q1" in the journal sense.

## Claim-to-Source Evidence Table

Keep this table while researching. It is the audit trail for every claim, and an appendix in detailed reports.

| ID | Claim as written in the document | Source (verified) | Location | Tier | Exact support | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | "[claim text]" | [Author Year, DOI] | p. 7, Table 2 | 2 | Quote or paraphrase of the supporting passage | Verified |
| C2 | "[claim text]" | [Statistics table, URL, accessed date] | Table 3.1 | 1 | Value as published | Verified |
| C3 | "[claim text]" | — | — | — | No source found | Removed / rephrased as hypothesis |

Rules: the claim in the document must not be stronger than the "exact support" column. Correlation stays correlation; "in a sample of 120 Indonesian SMEs" stays scoped.

## Citing Correctly

- Paraphrase in your own words and cite. Quote only when the wording itself matters, with quotation marks and page number.
- Cite the original source, not a paper that cites it ("secondary citation"), unless the original is unobtainable; then use "as cited in" and say so.
- One claim, the smallest sufficient set of sources. Do not pad with five citations where one decisive study exists.
- Numbers: cite the table/page; if you computed something from sourced data, say how ("calculated from BPS 2025, Table 4").
- Self-check for plagiarism: no sentence copied without quotation marks; similarity-check tools (e.g. Turnitin, iThenticate) if the institution provides them.

## Citation Styles

Use the style the journal or organization requires. Defaults: **APA 7** for social sciences, business, and reports; **IEEE** for engineering and computer science; **Vancouver** for medicine. Manage references in BibTeX/Zotero and render with citeproc/BibTeX (see `../../production/document-production/SKILL.md`), never by hand.

```
APA 7 (journal article):
LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. Nature, 521(7553), 436–444. https://doi.org/10.1038/nature14539

IEEE:
[1] Y. LeCun, Y. Bengio, and G. Hinton, "Deep learning," Nature, vol. 521, no. 7553, pp. 436–444, 2015, doi: 10.1038/nature14539.
```

## Checklist

- [ ] Every source was retrieved and the supporting passage read; none cited from memory
- [ ] `verify_refs.py` run on the bibliography: no NOT_FOUND, MISMATCH, or RETRACTED left; CANDIDATEs confirmed
- [ ] Non-DOI sources opened and recorded with access dates
- [ ] Journal quartile/indexing checked where quality is claimed; no predatory venues
- [ ] Evidence table complete; no claim stronger than its source
- [ ] Preprints and grey literature labeled as such
- [ ] Citation style consistent and generated from the reference manager

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Reference "recalled" by the model, with real-looking authors and a DOI | Search and retrieve; if it cannot be found, it does not exist for this document |
| Citing an abstract for a claim found only in the full text | Get the full text or weaken the claim to what the abstract states |
| Citing a review for a specific number that comes from the original study | Trace to and cite the original |
| "Q1 journal" without category or year | Report SJR category and year |
| Mixing citation styles from copy-pasted references | Generate all references from one `.bib` with one style |
