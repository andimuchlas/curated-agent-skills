---
name: document-production
description: Produces clean monochrome DOCX and PDF from Markdown or LaTeX with Pandoc, covering a customized reference.docx (one font, black headings, three-rule tables), LaTeX math as native Word equations, citations with citeproc and CSL (APA 7, IEEE), numbered captions and cross-references, table of contents, PDF via xelatex, Typst, or HTML print CSS, python-docx post-processing, and page-by-page output QA. Use when asked to convert to Word or PDF, export a report or paper as DOCX/PDF, fix ugly or colorful Word output, set up a reference.docx, add citations or equations to a Word document, or konversi ke Word/PDF.
---

# Document Production

## Contents
- Overview
- When to Use
- Choosing a Route
- 1. Build a Monochrome reference.docx
- 2. Write the Source
- 3. Citations and CSL Styles
- 4. Numbering, Captions, Cross-References, Contents
- 5. PDF Routes
- 6. Post-Process DOCX with python-docx
- 7. Final QA
- Pitfalls

## Overview

Write the content once in plain text (Markdown for reports, LaTeX for papers), keep styling in one reusable style file, and let Pandoc generate the output. Never fix formatting by hand in the exported file: the next rebuild loses it. The visual target is the one in [plain-style](../../foundations/plain-style/SKILL.md): black on white, one font family, three-rule tables, grayscale figures, numbered captions. Verify bibliography entries first per [source-validation](../../foundations/source-validation/SKILL.md). Commands were tested with Pandoc 3.11; older versions lack some options.

## When to Use

- Turning a Markdown or LaTeX draft (including the [executive-report](../../reports/executive-report/SKILL.md) and [detailed-report](../../reports/detailed-report/SKILL.md) templates) into DOCX or PDF.
- Pandoc's default DOCX looks wrong (blue headings, Aptos theme font, blue links, unruled tables), or equations, citations, captions, or a table of contents must survive conversion to Word.

## Choosing a Route

| Need | Route |
| :--- | :--- |
| Editable Word file, tracked changes, client template | Markdown → DOCX with `--reference-doc` |
| PDF, TeX Live or MiKTeX installed | Markdown or LaTeX → PDF with `--pdf-engine=xelatex` |
| PDF, Typst installed | Markdown → PDF with `--pdf-engine=typst` |
| PDF, neither installed | HTML + print CSS → headless Chromium; or DOCX → PDF with LibreOffice |

## 1. Build a Monochrome reference.docx

Pandoc copies styles (not content) from a reference document. Extract the default and restyle it once:

```bash
pandoc -o custom-reference.docx --print-default-data-file reference.docx
```

Open it in Word or LibreOffice and **modify the styles**, not the text:

| Style | Setting |
| :--- | :--- |
| Normal (Body Text and First Paragraph inherit it) | One font (e.g. Times New Roman, Cambria, Calibri), 11 pt, black, line spacing 1.15, 6 pt after |
| Title, Subtitle | Same font, black, 16–18 pt bold / 12 pt |
| Heading 1–3 | Same font, black, bold, 14 / 12 / 11 pt, keep with next; no theme color |
| Caption, Table Caption, Image Caption | Same font, 10 pt, italic or regular, black |
| Hyperlink | Black (underline optional) |
| Table (table style) | Top and bottom rule 1 pt, header bottom rule 0.5 pt, no vertical lines, no shading |
| Page setup | A4 or Letter, 2.5 cm margins, page number in footer |

Theme fonts and theme colors in the default file override plain settings, so the faster and repeatable way is the tested script in this folder, which applies one font, black text, and three-rule tables to every style:

```bash
uv run --with python-docx python scripts/docx_booktabs.py custom-reference.docx mono-reference.docx \
  --font "Times New Roman" --size 11
pandoc report.md -o report.docx --reference-doc mono-reference.docx
```

Add page numbers and margins in Word once and save; they carry over. Keep `mono-reference.docx` with the project.

## 2. Write the Source

```markdown
---
title: "Payback of the Warehouse Consolidation Is 11 Months"
author: "Supply Chain Division"
date: "2026-12-17"
lang: en-US                 # id-ID localizes citation terms (e.g. "dan" for "and")
bibliography: references.bib
csl: apa.csl
link-citations: true
---

# Method {#sec-method}

Mean cost per pallet is $\bar{c} = C / n$ [@smith2020, p. 4], where $C$ is total cost (IDR) and $n$ the pallet count.

$$
\text{Payback} = \frac{I}{S_{\text{month}}} \qquad (1)
$$

: Table 1. Cost by option (IDR bn per year)

| Option | One-time | Annual |
|:-------|---------:|-------:|
| A      |      0.0 |   41.2 |
| B      |      6.5 |   33.8 |

See Section [Method](#sec-method) and Equation (1).
```

- `$...$` and `$$...$$` LaTeX math becomes native, editable Word equations (OMML) in DOCX; HTML uses MathML.
- Figures: `![Figure 1. Caption with the takeaway.](fig1.png){width=80%}`; export figures as PNG at 300 dpi or SVG.
- LaTeX input also works (`pandoc paper.tex -o paper.docx`); math and `\ref` to sections convert, but `\eqref` to equations comes out as `[eq:label]`. Number equations by hand for Word output.

## 3. Citations and CSL Styles

```bash
pandoc report.md -o report.docx --citeproc --bibliography references.bib --csl apa.csl \
  --reference-doc mono-reference.docx
```

- Without `--csl`, Pandoc uses Chicago author-date. Get CSL files from the official CSL styles repository, github.com/citation-style-language/styles (for example `apa.csl` for APA 7th edition and `ieee.csl`; raw file at `https://raw.githubusercontent.com/citation-style-language/styles/master/apa.csl`), or search the Zotero Style Repository (zotero.org/styles) for a journal's style.
- Cite as `[@key]`, `[@key, p. 12]`, `[@a; @b]`, or `@key` for narrative. The bibliography goes where a `::: {#refs}` div is placed, else at the end. Pandoc warns about missing keys; treat every warning as an error.

## 4. Numbering, Captions, Cross-References, Contents

- `-N` (`--number-sections`) numbers headings in DOCX and PDF. Mark unnumbered headings with `{-}`.
- Pandoc does not number captions itself. Two options:
  - **pandoc-crossref** filter, if installed: label `{#fig:map}`, `{#tbl:cost}`, `{#eq:payback}` and cite `@fig:map`, `@tbl:cost`, `@eq:payback`. Run it before citeproc: `pandoc in.md --filter pandoc-crossref --citeproc -o out.docx`.
  - **Manual**: write "Table 3.1." and "Figure 3.1." into captions and "(1)" into displayed equations; re-check every number and in-text reference after reordering. Table captions (`: Caption` line) go above, figure captions below.
- `--toc --toc-depth=2` inserts a table-of-contents **field** in DOCX. It is empty until updated: in Word, right-click > Update Field; in LibreOffice, Tools > Update > Update All. A headless LibreOffice conversion does not fill it.

## 5. PDF Routes

**(a) LaTeX engine** (best typography; needs TeX Live or MiKTeX). Pandoc's LaTeX template uses black links unless `colorlinks` is set, so do not set it.

```bash
pandoc report.md -o report.pdf --pdf-engine=xelatex --citeproc -N \
  -V mainfont="TeX Gyre Termes" -V fontsize=11pt -V geometry:margin=25mm -V linestretch=1.15
```

**(b) Typst** (fast, single binary). Set margins in YAML as `margin:` with `x: 25mm` and `y: 25mm`.

```bash
pandoc report.md -o report.pdf --pdf-engine=typst --citeproc -V mainfont="Libertinus Serif" -V papersize=a4
```

**(c) HTML + print CSS + headless browser** (no TeX needed; any Chromium or Chrome):

```bash
pandoc report.md -s --embed-resources --math-method=mathml --citeproc -N --css print.css -o report.html
chromium --headless --no-pdf-header-footer --print-to-pdf=report.pdf "file://$PWD/report.html"
```

```css
@page { size: A4; margin: 25mm; @bottom-center { content: counter(page); font-size: 9pt; } }
html { font: 11pt/1.4 "Times New Roman", "Liberation Serif", serif; color: #000; background: #fff; }
body { margin: 0; padding: 0; max-width: none; }
math { font-family: "STIX Two Math", "Latin Modern Math", "DejaVu Math TeX Gyre", math; }
h1, h2, h3 { line-height: 1.2; break-after: avoid; }  h1 { font-size: 16pt; }  h2 { font-size: 13pt; }
p { margin: 0 0 0.6em; orphans: 3; widows: 3; }  a { color: #000; text-decoration: none; }
table { border-collapse: collapse; border-top: 1pt solid #000; border-bottom: 1pt solid #000;
        margin: 0.8em 0; break-inside: avoid; font-size: 10pt; }
thead th { border-bottom: 0.5pt solid #000; }  th, td { padding: 0.2em 0.6em; border: none; }
caption { caption-side: top; text-align: left; font-style: italic; }
figure { margin: 1em 0; break-inside: avoid; }  figcaption { font-size: 10pt; }  img { max-width: 100%; }
```

**(d) DOCX → PDF with LibreOffice**, when the DOCX is the master: `soffice --headless --convert-to pdf --outdir out report.docx`. Fonts missing on the machine are substituted silently; check with `pdffonts`.

## 6. Post-Process DOCX with python-docx

Use when a DOCX comes from elsewhere or you cannot change the reference doc. For a whole file, run `scripts/docx_booktabs.py in.docx out.docx --font "Cambria"` (all styles, theme fonts removed, headings and links black, three-rule tables). A minimal tested version for body font and tables, run with `uv run --with python-docx python fix.py`:

```python
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

doc = Document("report.docx")
body = doc.styles["Normal"].font
body.name, body.size = "Times New Roman", Pt(11)   # headings keep theme fonts: use the script

def borders(tag, **sides):                     # size in eighths of a point; 0 = no line
    box = OxmlElement(tag)
    for side, size in sides.items():
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single" if size else "nil")
        if size:
            el.set(qn("w:sz"), str(size)); el.set(qn("w:color"), "000000")
        box.append(el)
    return box

for table in doc.tables:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    look = tblPr.find(qn("w:tblLook"))         # schema order: tblBorders before tblLook
    rules = borders("w:tblBorders", top=8, left=0, bottom=8, right=0, insideH=0, insideV=0)
    look.addprevious(rules) if look is not None else tblPr.append(rules)
    for cell in table.rows[0].cells:           # Pandoc cells have empty tcPr, so append is safe
        cell._tc.get_or_add_tcPr().append(borders("w:tcBorders", bottom=4))

doc.save("report-clean.docx")
```

## 7. Final QA

Open the output and look at every page; a successful build proves nothing about layout.

```bash
pdfinfo report.pdf | grep Pages            # expected page count
pdffonts report.pdf                        # every font "emb yes"; no unexpected substitutes
pdftoppm -r 60 -png report.pdf page        # page images to inspect
```

- [ ] One font family throughout (no Aptos leftovers in headings, captions, tables); PDF fonts embedded
- [ ] No table runs past the margin or splits its header from its body; long tables repeat the header
- [ ] Every equation renders (no raw `$...$`, no "[eq:label]"); numbers aligned
- [ ] Captions numbered in sequence; tables captioned above, figures below; all cross-references correct
- [ ] Citations resolved (no `[@key]` or "???"), bibliography present and in the chosen style
- [ ] Links and headings black; no color anywhere except a figure that genuinely needs it
- [ ] Page numbers present; table of contents updated and matching the headings
- [ ] Title, date, version correct; no placeholders left (search for "[")

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Headings stay blue after changing Normal | Heading styles use theme color and theme font; edit each style or run `docx_booktabs.py` on the reference doc |
| Empty table of contents | Update fields in Word or LibreOffice before sending |
| `--csl` file not found or wrong style | Download the exact `.csl` from the CSL styles repository; keep it beside the source |
| Citations print as `[@key]` | `--citeproc` missing or key absent from the `.bib`; treat Pandoc warnings as errors |
| Pipe table columns squeezed | Adjust dash counts in the separator line; they set relative widths when rows are long |
| PDF route chosen without checking tools | `which xelatex typst chromium soffice` first, then pick the route |
