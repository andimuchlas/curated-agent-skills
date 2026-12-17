---
name: deck-builder
description: Generates a consistent 16:9 PowerPoint deck from a YAML outline with scripts/build_deck.py (python-pptx), with automatic cover, agenda (daftar isi), section dividers with progress, generated slide numbers, footer, speaker notes, native charts and three-rule tables, cropped photos, text-fit warnings, three themes (academic-clean, editorial-bold, mono-minimal) or an organization .pptx template. Use when asked to create or generate a PPT/PPTX, rebuild a messy deck cleanly, make slides from a report or outline, or produce a deck in a specific theme.
---

# Deck Builder

## Contents
- Overview
- Quick Start
- Outline Format
- Slide Types
- Themes and Templates
- Editing After Generation
- Limits
- Checklist

## Overview

`scripts/build_deck.py` turns a structured outline into a finished deck, so structure (agenda, dividers, numbering) and style (margins, fonts, accent, footer) are applied by code and cannot drift. Write content in the outline; never hand-place what the builder generates.

## Quick Start

```bash
# from this folder
uv run --with python-pptx --with pyyaml python scripts/build_deck.py templates/example-outline.yaml \
    -o example.pptx --theme academic-clean
# then QA (see ../../quality/deck-qa/SKILL.md)
uv run --with python-pptx python ../../quality/deck-qa/scripts/qa_deck.py example.pptx --render out/
```

Without `uv`: `pip install python-pptx pyyaml`, then run with `python`. JSON outlines work without PyYAML.

Workflow:
1. Write the story first (`../../storytelling/deck-structure/SKILL.md`): sections and action titles.
2. Copy `templates/example-outline.yaml` and fill it in. Image paths are relative to the outline file.
3. Build. Read every `WARNING` line (text overflow, too many bullets, low-resolution or missing images). Use `--strict` to fail on warnings.
4. Run the QA script with `--render` and look at the contact sheet and each slide.
5. Fix the outline (shorten, split slides, better images) and rebuild. Avoid hand-editing the .pptx until content is final.

## Outline Format

```yaml
theme: academic-clean           # or editorial-bold, mono-minimal, or path/to/theme.json
template: corporate.pptx        # optional organization template (masters, logo); should contain no slides
title: Judul presentasi
subtitle: Subjudul
author: Nama Penyaji
affiliation: Program Studi / Unit
date: Desember 2026
footer: Diseminasi              # short label on every content slide
agenda_title: Daftar Isi        # default; "Agenda" for English decks
agenda: true                    # default true when there are 2+ sections
dividers: true                  # section divider slides
cover_image: figures/cover.jpg  # optional, cropped to fill the right side of the cover
sections:
  - title: Latar Belakang       # becomes agenda item 01 and divider 01
    notes: speaker notes for the divider
    slides:
      - type: bullets
        title: Action title that states the point
        bullets: ["Point one", "Point two", ["sub-point under point two"]]
        image: figures/site.jpg # optional: right half, cropped
        source: "Sumber: ..."   # small line at the bottom
        notes: what you will say
closing: {title: Terima Kasih, subtitle: "Takeaway in one line\nnama@email"}
```

Quote YAML strings that contain `:`, `?`, `#`, `{`, or `[` characters.

## Slide Types

| `type` | Fields |
| :--- | :--- |
| `bullets` | `bullets` (strings; a nested list = sub-points), optional `image`, `crop` (default true) |
| `numbered` | `items: [{title, text}]` (2–5) |
| `two-column` | `left` / `right`: `{heading, bullets}` |
| `comparison` | `left` / `right`: `{heading, bullets}`; right side is highlighted |
| `key-number` | `stats: [{value, label}]` (1–3) or `value` + `label`; optional `context` |
| `chart` | `chart: {kind: column/bar/line/stacked, categories, series: [{name, values}], highlight, y_title, x_title, number_format}`; optional `takeaway` |
| `table` | `columns`, `rows` (≤ 8 × 6 recommended); numeric columns right-aligned automatically |
| `image` | `image`, optional `caption` (fit inside, not cropped) |
| `image-pair` | `images: [{image, label, caption}, {image, label, caption}]`: before/after or A vs B side by side; the right label is highlighted |

All types accept `title`, `kicker` (small accent line above the title), `source`, and `notes`.

## Themes and Templates

Themes are JSON files in `themes/`: colors (accent, accent_light, heading, text, muted, rule, background), fonts (heading, body), heading case, decorative switches (`top_band`, `title_rule`, `section_badge`), and a type scale. To brand a deck, copy a theme and change the accent and fonts; keep the type scale.

`template:` loads an organization .pptx/.potx so its slide masters (logo, background, theme fonts) are used; the builder draws on the template's Blank layout. Remove sample slides from the template first, and pick a theme whose accent matches the template.

Fonts: `academic-clean` uses Montserrat + Open Sans and `editorial-bold` uses League Spartan + Montserrat. Static TTFs with their OFL licenses ship in this suite at `../../assets/fonts/README.md` (run `bash ../../assets/fonts/install_fonts.sh` on Linux/macOS; on Windows right-click > Install for all users). Install them on every machine that builds, renders, or presents the deck, embed them in the .pptx, or use `mono-minimal` (Arial).

## Editing After Generation

The output is a normal .pptx: every element is an editable text box, shape, native chart (data editable in PowerPoint), or native table. For small fixes edit in PowerPoint; for content changes edit the outline and rebuild so numbering and agenda stay correct.

To post-process programmatically, open the file with python-pptx (`Presentation("deck.pptx")`), find shapes by text, and change them. Keep the theme values from the JSON so edits match.

## Limits

- Text fit is an estimate (character-width heuristic). The renderer is the truth: always run QA with `--render`.
- No animations or transitions (intentional). Add sparingly in PowerPoint if needed: fade only.
- Distribution charts (box plots, histograms, scatter) are inserted as images made with matplotlib (`../../design/data-on-slides/SKILL.md`).
- Slide size is fixed at 13.33 × 7.5 in (16:9).

## Checklist

- [ ] Outline has 3–6 sections with action titles on every slide
- [ ] Build ran without `WARNING` lines, or each warning was addressed
- [ ] Fonts installed/embedded, or `mono-minimal` chosen, or PDF exported as backup
- [ ] QA run with `--render`; contact sheet reviewed
- [ ] Speaker notes filled; sources on data slides
