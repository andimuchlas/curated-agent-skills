---
name: deck-qa
description: Quality-checks a PowerPoint deck before it is sent or presented, using scripts/qa_deck.py to lint for missing agenda (daftar isi), hand-typed slide numbers that are wrong or duplicated, embedded Excel/OLE objects that render blank, text below 14 pt, overloaded slides, too many fonts or colors, stretched or low-resolution pictures, duplicate titles, and leftover placeholders, then renders the deck to PDF, PNGs, and a contact sheet for visual review. Use when reviewing or auditing any PPT/PPTX (generated or hand-made), before sending slides, or when a deck looks messy and you need a concrete fix list.
---

# Deck QA

## Contents
- Overview
- Run the Linter
- What It Checks
- Render and Look
- Visual Review Checklist
- Fixing Common Findings
- Limits

## Overview

Most embarrassing deck problems are mechanical: a slide number that says 11 on slide 13, an Excel table that shows blank on the projector PC, a caption at 9 pt. A linter catches those in seconds. Layout problems (overlaps, overflow, awkward crops) need eyes on a rendered image. Do both, every time, including on decks you did not make.

## Run the Linter

```bash
uv run --with python-pptx python scripts/qa_deck.py deck.pptx
uv run --with python-pptx python scripts/qa_deck.py deck.pptx --render qa-out/    # + PDF, PNGs, contact sheet
uv run --with python-pptx python scripts/qa_deck.py deck.pptx --strict            # exit 1 on warnings too
```

Exit code 1 means at least one ERROR. Example output on a hand-made deck:

```
ERROR deck      no agenda / daftar isi slide in the first 4 slides
ERROR deck      duplicate slide/section numbers: [11, 12]
ERROR slide  8  embedded OLE object (e.g. pasted Excel); it may render blank. Rebuild as a native table or chart
ERROR slide 13  slide number shows [11] but position implies 13
WARN  slide  7  same title as previous slide ('Dataset Penelitian'); ...
WARN  slide  8  16 text run(s) below 14 pt (smallest 12 pt, normalized to a 13.33 in slide)
```

## What It Checks

| Check | Level | Why |
| :--- | :--- | :--- |
| Agenda / daftar isi slide in the first 4 slides (decks ≥ 8 slides) | ERROR | Audience needs the structure |
| Hand-typed slide/section numbers vs real position; duplicates | ERROR | Numbers drift when slides are moved |
| Embedded or linked OLE objects | ERROR | Render blank/as icons on other machines and in PDF |
| Placeholder text ("lorem", "[isi ...]", "TODO", "click to add") | ERROR | Unfinished content |
| Text below 14 pt (normalized to a 13.33 in slide width, so 20 in Canva pages are judged fairly; short footer label and slide number in the bottom 12% are exempt) | WARN | Unreadable when projected |
| > 80 words per slide; > 7 paragraphs in one box | WARN | Slide is a document |
| No title ≥ 24 pt on a content slide; same title twice in a row | WARN | Structure and story |
| > 3 font families; > 2 saturated text colors | WARN | Visual inconsistency |
| Pictures stretched (aspect off by > 5%) or < 110 px per inch | WARN | Distorted or blurry |
| Text boxes beyond the slide edge | WARN | Cut-off content |

## Render and Look

`--render DIR` uses LibreOffice (`soffice`) to make a PDF, `pdftoppm` for one PNG per slide, and ImageMagick for `contact-sheet.png`. Open the contact sheet first for consistency (does every slide share margins, title position, footer?), then each slide at full size for overflow and overlaps.

Fonts that are not installed on the rendering machine are substituted, so line breaks may differ from PowerPoint. If the presenting machine lacks the fonts too, that substitution is what the audience will see: install the suite's fonts (`bash ../../assets/fonts/install_fonts.sh`), embed them, or switch to a safe theme. Install them before rendering so QA shows the real line breaks.

## Visual Review Checklist

- [ ] Agenda present; dividers match agenda names and numbers
- [ ] Every slide: title in the same place, same margins, footer and number in the same place
- [ ] No text overflowing boxes or touching edges; nothing overlapping
- [ ] Charts and tables readable at thumbnail size of the contact sheet (if not, they are too dense)
- [ ] Photos consistent in treatment, not stretched, not pixelated
- [ ] One accent color; no stray default blues or reds from pasted content
- [ ] Sources on data slides; captions say what to notice
- [ ] Closing slide carries the takeaway or the decision requested
- [ ] PDF export reviewed if the deck will be shared as a file

## Fixing Common Findings

| Finding | Fix |
| :--- | :--- |
| Wrong/duplicate slide numbers | Use PowerPoint's slide number field (Insert > Slide Number) or rebuild with the builder |
| No agenda | Add a Daftar Isi slide after the cover; add dividers per section |
| OLE / Excel object | Paste as native table, or rebuild with the builder's `table`/`chart` type |
| Tiny text | Cut words; split the slide; move detail to notes/appendix. Do not shrink below the minimum |
| Duplicate titles | Merge slides or give each a title stating its own point |
| Many fonts/colors from pasted content | Paste with "Use Destination Theme / Keep Text Only"; reapply theme fonts |
| Blurry images | Re-export at 2× display size; use vector (SVG/EMF) for diagrams where supported |

## Limits

The linter reads the file structure; it cannot see visual overlap, judge image relevance, or know whether a number is correct. Hand-typed slide numbers are detected as short numeric text near the top or bottom edge, so section badges that intentionally differ from slide positions may need judgment. Content accuracy is checked with `document-master-suite`.
