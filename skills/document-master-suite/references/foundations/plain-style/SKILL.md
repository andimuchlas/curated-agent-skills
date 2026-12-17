---
name: plain-style
description: Writing and visual style rules for professional and academic documents without AI slop, covering concise sentences, banned filler and AI-tell phrases, hedging only where evidence is uncertain, numbers and units, monochrome typography, tables, figures, and equation layout, plus a self-review checklist in English and Bahasa Indonesia. Use when writing or editing any report, paper, article, or summary, or when a document feels wordy, generic, colorful, or AI-generated.
---

# Plain Style

## Contents
- Overview
- Sentence Rules
- Banned Patterns
- Paragraph and Section Rules
- Numbers, Units, and Terms
- Visual Rules
- Tables
- Figures
- Equations
- Self-Review Checklist

## Overview

The reader's time is the budget. A document is good when a reader can find the answer, check the evidence, and act, without wading through prose that sounds impressive and says nothing. Plain does not mean simplistic: precise terms, exact numbers, and qualified claims are the substance of a Q1 paper or a board report.

## Sentence Rules

1. One idea per sentence. Prefer 15–25 words; split anything over 35.
2. Subject and verb early. Active voice when the actor matters ("We measured…", "Tim keuangan menyetujui…"); passive is fine in Methods when the actor is irrelevant.
3. Concrete over abstract: "Latency fell from 820 ms to 310 ms" not "Performance improved significantly."
4. "Significant" is reserved for statistical significance, reported with the test and p-value or CI.
5. Hedge exactly as much as the evidence requires: "X increases Y (r = 0.42, 95% CI 0.30–0.53)" needs no "may potentially".
6. Define each abbreviation at first use. Do not abbreviate terms used fewer than three times.

## Banned Patterns

Delete on sight. They signal generated text and add nothing.

| Type | English examples | Indonesian examples |
| :--- | :--- | :--- |
| Throat-clearing openers | "In today's rapidly evolving landscape", "It is important to note that", "In this section, we will discuss" | "Di era digital yang terus berkembang", "Penting untuk dicatat bahwa", "Pada bagian ini akan dibahas" |
| Inflated verbs/nouns | delve, leverage, harness, unlock, empower, navigate (figurative), tapestry, realm, landscape, journey, game-changer, cutting-edge, robust (non-statistical), seamless | memanfaatkan secara optimal, mengoptimalkan potensi, solusi inovatif, revolusioner |
| Empty intensifiers | very, really, truly, highly, extremely, crucial, vital, pivotal, paramount | sangat, sungguh, benar-benar, krusial (tanpa alasan) |
| Formulaic structures | "not only X but also Y" used for emphasis; triplets of adjectives; "Whether you're X or Y"; rhetorical questions as section openers | "Tidak hanya X, tetapi juga Y" sebagai hiasan |
| Restating summaries | "In conclusion,", "Overall,", "To sum up," followed by a repeat of what was just said | "Kesimpulannya," lalu mengulang paragraf sebelumnya |
| Unsupported universals | "Studies show", "Experts agree", "It is widely known" without a citation | "Banyak penelitian menunjukkan" tanpa sitasi |
| Decoration | Emoji, decorative em-dash chains, bold on every other phrase, exclamation marks | Sama |

## Paragraph and Section Rules

- First sentence of a paragraph states its point. The rest supports it.
- Lead with the answer: conclusion or recommendation first, then evidence (reports); contribution stated in the introduction (papers).
- Headings are informative: "Revenue fell 12% because of churn in SME segment" for reports; conventional IMRaD headings for papers.
- Bullet lists only for genuinely parallel, discrete items. Arguments and explanations go in paragraphs.
- No section exists to fill a template. Remove any heading with nothing specific under it.

## Numbers, Units, and Terms

- SI units with a space: `5 kg`, `20 °C`, `3.2 MPa`. Use the same unit throughout.
- Significant figures match measurement precision. Do not write 42.857% from 3/7 respondents; write 3 of 7 (43%).
- Percent vs percentage points: a rise from 10% to 12% is 2 percentage points (20%).
- Indonesian documents: decimal comma and thousands point (1.234,5) unless the publication specifies otherwise. English: 1,234.5. Be consistent.
- Every number has a source (citation, appendix table, or stated calculation).
- Keep one term per concept. Do not alternate "customer", "client", "user" for variety.

## Visual Rules

| Element | Rule |
| :--- | :--- |
| Color | Black text on white. At most one dark accent (e.g. dark gray or navy) for headings or rules, if any. No colored backgrounds, callout boxes, or gradients. |
| Fonts | One family for body and headings (serif such as Times New Roman, Cambria, Libertinus, or STIX for papers; a clean sans or serif for reports), plus a monospace for code. Body 10–12 pt, line spacing 1.0–1.5 per the venue. |
| Emphasis | Italic for terms and variables; bold only for headings and at most a few key figures per page. No underlining except links if required. |
| Layout | Generous margins (2.5 cm / 1 in), left-aligned or justified consistently, numbered headings for reports over 5 pages, page numbers. |
| Icons, emoji, stock imagery | None. |

## Tables

- Three horizontal rules only (top, below header, bottom), the "booktabs" style. No vertical lines, no shading, no zebra stripes.
- Caption **above** the table, numbered ("Table 2. …"), self-explanatory without the text.
- Units in column headers, not in cells. Right-align numbers on the decimal point. Same decimals within a column.
- Notes below the table for abbreviations, sources, and significance markers.

## Figures

- Grayscale: distinguish series by line style (solid, dashed, dotted) and marker shape, labeled directly where possible.
- Caption **below**, numbered, stating what is shown and the key takeaway in one sentence.
- Axis labels with units; start bar-chart axes at zero; no 3D, no pie charts with more than 3 slices, no chart junk.
- Vector format (PDF/SVG) or ≥ 300 dpi raster. Fonts in the figure match the body text size.
- Every figure is referenced in the text before it appears.

```python
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.prop_cycle": plt.cycler(color=["black"]*4)})
fig, ax = plt.subplots(figsize=(3.5, 2.4))          # single-column width
for (x, y, label), ls in zip(series, ["-", "--", ":", "-."]):
    ax.plot(x, y, ls, label=label)
ax.set_xlabel("Time (s)"); ax.set_ylabel("Displacement (mm)")
ax.legend(frameon=False); fig.tight_layout(); fig.savefig("fig1.pdf")
```

## Equations

- Displayed and numbered when referenced; punctuated as part of the sentence.
- Every symbol defined at first use, with units: "where $k$ is the stiffness (N m⁻¹)".
- Variables italic, functions and units upright (`\sin`, `\mathrm{d}x` if the venue requires, `\,\mathrm{kg}`), vectors bold or per venue.
- Use the same notation for the same quantity throughout; keep a notation table for papers with more than ~10 symbols.

## Self-Review Checklist

- [ ] Search the draft for every banned pattern above; delete or rewrite each hit
- [ ] Each paragraph's first sentence states its point; the answer/contribution comes first
- [ ] Every number has a source or a shown calculation; units consistent
- [ ] No sentence can be deleted without losing information
- [ ] No color, emoji, icons, or decorative boxes; tables use three rules; figures are grayscale
- [ ] Abbreviations defined once; one term per concept
- [ ] Read the first sentence of every paragraph in sequence: it should read as a coherent summary
