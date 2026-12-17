---
name: data-on-slides
description: Puts data on slides so it is readable and honest, covering choosing a chart type, native PowerPoint charts with one highlighted series and gray context, axis and label rules, tables with three rules and at most ~8 rows, replacing raw dataset dumps and embedded Excel (OLE) objects with summaries, statistics on slides, figure resolution, and source lines. Use when adding a chart, table, dataset, or results to a presentation, when an Excel table shows blank in PowerPoint, or when slides show unreadable spreadsheets or screenshots of data.
---

# Data on Slides

## Contents
- Overview
- Workflow
- Chart Choice
- Chart Rules
- Tables
- Datasets and Raw Data
- Embedded Excel and OLE Objects
- Statistics on Slides
- Sources
- Checklist
- Common Pitfalls

## Overview

A data slide answers one question with the minimum ink. The title states the finding, the chart or table proves it, a source line makes it checkable. Anything more detailed belongs in the appendix or handout.

## Workflow

1. Write the finding as the slide title ("Waktu proses median 0,9 s vs 2,4 s").
2. Choose the form (chart choice below) that makes that finding visible at a glance.
3. Reduce: only the series, categories, and decimals needed for the finding.
4. Highlight the series that carries the finding in the accent; everything else gray.
5. Build it as a **native** chart or table (the builder's `chart` / `table` types), not a picture of Excel.
6. Add a source line and, if useful, a one-sentence takeaway beside the chart.

## Chart Choice

| Finding | Chart | Builder `kind` |
| :--- | :--- | :--- |
| Change over time | Line | `line` |
| Compare quantities across few categories | Column | `column` |
| Ranking or long category names | Horizontal bar, sorted | `bar` |
| Part of a whole (≤ 4 parts) | Stacked column or a single 100% bar; avoid pies beyond 3 slices | `stacked` |
| Distribution / variability (e.g. run times) | Box plot or histogram (render with matplotlib in the deck's colors, insert as high-res image) | `image` |
| Relationship between two variables | Scatter (matplotlib image) | `image` |
| One headline number | No chart: key number pattern | `key-number` |

## Chart Rules

- Bar/column axes start at zero. Line charts may zoom, but label the axis clearly.
- Light gridlines or none; no chart borders, 3D, shadows, or background fills.
- Direct labels or a top legend; axis titles with units ("Waktu (ms)").
- Sort bars by value unless the order is inherent (time, scale).
- Same color means the same thing on every slide (the method you propose is always the accent).
- Text in charts ≥ 12–14 pt on a 13.33 in slide.
- matplotlib images: export at the display size × 2 (e.g. 2400 px wide for full-width), use the deck fonts and colors, white background.

```python
import matplotlib.pyplot as plt
ACCENT, GRAY = "#5DA295", "#9AA0A6"
plt.rcParams.update({"font.size": 14, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(10, 5), dpi=240)
ax.boxplot([proposed, baseline], tick_labels=["Proposed", "Baseline"], patch_artist=True,
           boxprops=dict(facecolor="white"), medianprops=dict(color=ACCENT, linewidth=3))
ax.set_ylabel("Processing time (ms)")
fig.tight_layout(); fig.savefig("fig-runtime.png", facecolor="white")
```

(`tick_labels` is the Matplotlib 3.9+ name; older versions use `labels`.)

## Tables

- At most ~8 rows × 6 columns on a slide; round to the precision that matters.
- Three horizontal rules (top, under header, bottom), no vertical lines, no fills, no zebra stripes. The builder's `table` type does this.
- Numbers right-aligned, units in the header, the key row or column emphasized with bold or the accent (one place only).
- If the audience must read many values, the table belongs in the handout; on the slide, show the 3 values that matter.

## Datasets and Raw Data

Never show a raw spreadsheet or dataset screenshot (hundreds of tiny cells). Instead:

| Instead of | Show |
| :--- | :--- |
| Dump of the node/edge table | A small table of the schema: column, meaning, example value; plus counts ("2.140 baris, 14 kolom") |
| Full results sheet | Summary table (mean, median, SD, n) or a chart |
| Screenshot of code or logs | The 3–5 relevant lines, enlarged, or a diagram of the flow |

Put the full data in an appendix slide or a shared file and say where it is.

## Embedded Excel and OLE Objects

Pasting an Excel range "as object" creates an OLE object. It often renders **blank or as an icon** on other machines, in Google Slides, in LibreOffice, and in PDF exports, and it carries the whole workbook. Rebuild it as a native table (paste as "Keep Text Only" and style it, or use the builder), or as a chart. `qa_deck.py` reports OLE objects as errors.

## Statistics on Slides

- Report the effect with its uncertainty: "median 0,9 s (IQR 0,6–1,4) vs 2,4 s", "+14% (95% CI 6–22%)".
- Say what n is. Say whether a difference is statistically significant only with the test named (details in notes).
- Use the decimal convention of the audience's language consistently (Indonesian: comma decimal).

## Sources

Small line at the bottom of the slide: "Sumber: BPS (2025), Tabel 4.1" or "Sumber: data penelitian, n = 120". Verify sources per `document-master-suite` (`foundations/source-validation`). Data you produced: say so.

## Checklist

- [ ] Title states the finding the data shows
- [ ] Native chart/table (no OLE, no Excel screenshot); one highlighted series
- [ ] Axes labeled with units; bars start at zero; text ≥ 12–14 pt
- [ ] Tables ≤ 8 × 6, three rules, right-aligned numbers
- [ ] Uncertainty and n reported for results
- [ ] Source line on every data slide

## Common Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Excel table pasted as object shows blank | Rebuild as native table/chart |
| 300-row dataset screenshot | Schema table + counts; data in appendix |
| Default Office colors, every series a different hue | Accent for the key series, grays for the rest |
| Chart without a takeaway | Action title + one-sentence takeaway |
| Mean only, no spread, for highly variable results | Median + IQR or box plot |
