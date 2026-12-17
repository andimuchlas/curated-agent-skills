---
name: document-master-suite
description: Research and document-writing suite for publication-grade academic work and professional reports. Covers literature search with verified sources (DOI, retraction, journal quartile checks), formula and derivation verification, Q1-standard journal manuscripts and articles with LaTeX math, executive reports and detailed reports, plain anti-slop writing and monochrome typography, and producing clean DOCX/PDF via Pandoc or LaTeX. Use when researching a theory that needs journal or formula validation, writing a paper, journal article, thesis chapter, literature review, research report, executive summary, or detailed report, checking citations, or turning findings into a clean Word/PDF document.
---

# Document Master Suite

Write documents a demanding reviewer or executive would accept: every claim traceable to a verified source, every formula checked, no decoration, no filler.

Read `foundations/plain-style` and `foundations/source-validation` for **every** document. Then read the topic for the document type.

---

## Catalog & Quick Navigation

### 1. Foundations (`references/foundations/`) — always apply
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **plain-style** | `foundations/plain-style` | Writing without filler or AI tells; monochrome typography, tables, figures, equations. |
| **source-validation** | `foundations/source-validation` | Finding, verifying, and citing sources: DOI/metadata check script, retractions, quartile, claim-to-source traceability. |

### 2. Research & Academic Writing (`references/research/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **literature-review** | `research/literature-review` | Search strategy, screening, evidence tables, synthesizing what the literature actually shows about a theory. |
| **formula-verification** | `research/formula-verification` | Checking equations and derivations: dimensional analysis, symbolic (SymPy) and numerical checks, limiting cases, notation. |
| **academic-manuscript** | `research/academic-manuscript` | Q1 journal articles and research papers: IMRaD structure, contribution statement, methods, statistics reporting, LaTeX template, submission checklist. |

### 3. Reports (`references/reports/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **executive-report** | `reports/executive-report` | 1–3 page decision documents: answer first, recommendation, evidence, risks, next steps. |
| **detailed-report** | `reports/detailed-report` | Full analytical reports: scope, method, findings, discussion, appendices, traceable numbers. |

### 4. Production (`references/production/`)
| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **document-production** | `production/document-production` | Markdown/LaTeX to DOCX/PDF with Pandoc, reference.docx styling, equations in Word, captions, cross-references, final layout QA. |

For slide decks, use `presentation-design-suite`. For spreadsheets, use a dedicated xlsx skill if your agent has one.

---

## Non-Negotiable Rules

1. **No fabricated sources.** Cite only works you have retrieved and checked: the DOI or URL resolves and title, authors, and year match. If you cannot verify a reference, say so and leave it out. Never write a plausible-looking citation from memory.
2. **Claim → source.** Every factual or numeric claim that is not common knowledge or your own computation carries a citation to a source that actually states it. Read the relevant passage, not only the abstract.
3. **Formulas are checked, not copied.** Every equation is verified (dimensions, a symbolic or numerical check, a known limiting case) or explicitly attributed with equation number from the source.
4. **Say what is uncertain.** Distinguish established findings, contested findings, and your inference. Report limitations plainly.
5. **No decoration.** Black text on white, one serif or sans family, grayscale figures (patterns or line styles, not color, to distinguish series), no emoji, no icons, no colored boxes or gradient headers.
6. **No filler.** Each sentence must carry information the reader needs. Cut throat-clearing, restated conclusions, and intensifiers.
7. **Language:** write in the language the user asked for (Bahasa Indonesia or English). Use the formal register (EYD/PUEBI for Indonesian) and keep technical terms consistent throughout.

## Workflow

```
1. Define    → question, audience, document type, length, citation style, output format
2. Gather    → search, retrieve, verify sources (source-validation); log them in an evidence table
3. Verify    → recompute numbers, check formulas (formula-verification)
4. Outline   → structure from the topic file; answer/contribution first
5. Draft     → plain-style rules; cite as you write
6. Review    → run the checklists: sources, formulas, style, layout
7. Produce   → DOCX/PDF (document-production); open the output and inspect every page
```
