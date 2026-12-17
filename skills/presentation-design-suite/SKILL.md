---
name: presentation-design-suite
description: Creative but disciplined PowerPoint (.pptx) deck maker for thesis defenses, research dissemination, seminars, business pitches, and executive briefings. Covers storyline and agenda (daftar isi), section dividers, action titles, a one-accent visual system with three ready themes, slide patterns, charts and tables that stay readable, a python-pptx builder that generates a consistent deck from a YAML outline with automatic agenda and slide numbers, and a QA linter plus rendering that catches missing agenda, wrong slide numbers, blank embedded Excel objects, tiny text, and overloaded slides. Use when making, redesigning, or reviewing a presentation, PPT, PPTX, slide deck, sidang/diseminasi slides, pitch deck, or when slides look messy or inconsistent.
---

# Presentation Design Suite

Decks that look designed and read clearly: a visible structure (agenda, section dividers, numbered slides), one idea per slide, one accent color, and nothing on a slide the audience does not need.

Read `storytelling/deck-structure` first, then the topic for the task.

---

## Catalog & Quick Navigation

| Topic | Subpath | Use for |
| :--- | :--- | :--- |
| **deck-structure** | `storytelling/deck-structure` | Storyline, agenda/daftar isi, section dividers, action titles, slide budget, academic vs business structures, speaker notes. |
| **visual-system** | `design/visual-system` | One accent color, two fonts, type scale, grid and margins, imagery treatment, where creativity goes, what to avoid. |
| **slide-patterns** | `design/slide-patterns` | Proven layouts: cover, agenda, divider, numbered points, two-column, comparison, key number, image + caption, closing. |
| **data-on-slides** | `design/data-on-slides` | Native charts with one highlighted series, booktabs-style tables, no raw data dumps, no embedded Excel, sources on slide. |
| **deck-builder** | `building/deck-builder` | `build_deck.py`: YAML outline → .pptx with themes (`academic-clean`, `editorial-bold`, `mono-minimal`) or an organization template. |
| **deck-qa** | `quality/deck-qa` | `qa_deck.py`: lint + render to PDF/PNG contact sheet; the review checklist before sending a deck. |

**Fonts:** Montserrat, Open Sans, and League Spartan (OFL) ship in assets/fonts with an install script; see assets/fonts/README.md.

**Related:** content quality, sources, and anti-slop writing rules → `document-master-suite` (its plain-style and source-validation topics).

---

## Workflow

```
1. Brief     → audience, goal (decide / approve / understand), duration, venue (projector, screen share, print)
2. Story     → one-sentence message, sections, action title per slide (deck-structure)
3. Outline   → write the YAML outline: sections → slides → type + content (deck-builder)
4. Build     → build_deck.py with a theme or the organization template
5. QA        → qa_deck.py --render; open the contact sheet and every slide; fix and rebuild
6. Deliver   → .pptx plus a PDF export; fonts embedded or a safe theme; speaker notes filled
```

## Non-Negotiable Rules

1. **Agenda slide** (Daftar Isi) after the cover for any deck of 8+ slides, and a divider per section showing where the audience is.
2. **Slide numbers are generated**, never typed by hand. Hand-typed numbers drift when slides move.
3. **One message per slide**, stated in the title as a full claim ("Margin naik 3 poin setelah..."), not a topic label ("Hasil").
4. **Readable from the back of the room:** body ≥ 18 pt (16 pt absolute minimum), captions ≥ 14 pt on a 13.33 × 7.5 in slide; ≤ 6 bullets; ≤ ~80 words.
5. **One accent color + neutrals; one or two font families.** Creativity comes from scale, layout, and photography, not from more colors.
6. **No embedded Excel/OLE objects or raw spreadsheet screenshots.** Native tables and charts, summarized; full data in an appendix or handout.
7. **Every number and borrowed figure has a source** on the slide, verified per `document-master-suite`.
8. **Render and look before sending.** The linter does not see overlaps; your eyes on the contact sheet do.
