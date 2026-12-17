---
name: slide-patterns
description: Catalog of proven slide layouts and when to use each, covering cover, agenda (daftar isi), section divider, action-title bullets, numbered points, two-column, comparison (before/after), key number, chart with takeaway, table, image with caption, process steps, quote, closing, and appendix, each mapped to the deck builder's slide types. Use when deciding how to lay out a slide, turning text into a visual slide, or when every slide in a deck looks like the same bullet list.
---

# Slide Patterns

## Contents
- Overview
- Pattern Catalog
- Choosing a Pattern
- Pattern Rules
- Checklist

## Overview

Pick the layout from the content's shape: a sequence, a contrast, a single number, a trend. Each pattern below exists in the deck builder (`type:` in the outline) or is easy to compose. Using a small set of patterns consistently is what makes a deck feel designed.

## Pattern Catalog

| Pattern | Builder `type` | Content shape | Notes |
| :--- | :--- | :--- | :--- |
| Cover | (automatic) | Title, subtitle, presenter, affiliation, date | Split layout: text left, accent panel or cropped photo right (`cover_image`) |
| Agenda / Daftar Isi | (automatic) | 3–6 sections | Numbered 01–06 with hairline rules; two columns if > 5 |
| Section divider | (automatic) | Section number + title | Half accent block with huge number; agenda progress on the right |
| Action-title bullets | `bullets` | 2–5 supporting points | Add `image:` to put a cropped photo on the right half |
| Numbered points | `numbered` | 2–5 parallel items: problems, questions, objectives, steps | `01.` `02.` `03.` in the accent, item title bold, one-line explanation, rules between |
| Two-column | `two-column` | Two related groups (Data / Analisis, Scope / Out of scope) | Accent sub-headings; equal columns |
| Comparison | `comparison` | Before vs after, option A vs B, current vs proposed | Right panel highlighted with the accent bar |
| Key number | `key-number` | 1–3 headline metrics | Huge accent numbers, label with unit and CI or period, one line of context |
| Chart + takeaway | `chart` | Trend, ranking, composition | Native chart; highlighted series in accent; `takeaway:` sentence on the right |
| Table | `table` | Precise values to compare (≤ 8 rows × 6 cols) | Three rules, numbers right-aligned, notes below |
| Image + caption | `image` | Screenshot, map, diagram, photo evidence | "Gambar n." caption below stating what to notice |
| Process / timeline | `numbered` (vertical) | Ordered stages | For horizontal timelines, draw manually with the same accent and rules |
| Quote / statement | `key-number` with text value or a single bullet | One strong statement or stakeholder quote | Large text, attribution below |
| Closing | (automatic) | Takeaway or decision + contact | Accent background; not just "Terima Kasih" |
| Appendix | any type, in a final "Lampiran" section | Backup tables, methods, Q&A material | Numbered, referenced from main slides |

## Choosing a Pattern

1. Is it **one number** that matters? → key number.
2. Is it a **change over time or a comparison of quantities**? → chart with takeaway.
3. Is it **before/after or A vs B**? → comparison.
4. Is it **a list of parallel items** the audience should remember (problems, questions, steps)? → numbered points.
5. Is it **visual evidence** (map, UI, photo, diagram)? → image + caption.
6. Are **exact values** needed for discussion? → table (and consider an appendix).
7. Otherwise → action-title bullets, preferably with a relevant image.

If more than half the slides are plain bullets, revisit steps 1–6.

## Pattern Rules

- **Numbered points:** 2–5 items; item titles 1–3 words; explanations one line each. Number with `01.` style consistently across the deck.
- **Two-column / comparison:** both sides parallel in structure and length; the side you argue for gets the accent.
- **Key number:** state the unit and the comparison ("+14% vs kelompok pembanding"), never a bare number. At most three per slide.
- **Image + caption:** caption says what to look at ("Gambar 3. Antrean berpindah ke loket B setelah jam 10"), not "Gambar ini menunjukkan gambar". Maps and screenshots must be legible at slide size; crop to the relevant region.
- **Divider:** same section names as the agenda, same numbering. Generated, never typed.
- **Closing:** one-line takeaway or the decision requested, then contact details.

## Checklist

- [ ] Every slide's pattern matches its content shape
- [ ] No more than half the slides are plain bullets
- [ ] Repeated content types use the same pattern throughout
- [ ] Numbered items, dividers, and agenda use the same numbering style
- [ ] Captions state what to notice; key numbers carry unit and comparison
