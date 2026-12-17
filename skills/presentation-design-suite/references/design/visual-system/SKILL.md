---
name: visual-system
description: Defines a slide visual system that looks creative without clutter, covering one accent color plus neutrals, two font families, a type scale for 16:9, margins and grid, repeated chrome (header band, footer label, slide number, section badge), photo treatment, where creativity belongs (scale, cropping, layout rhythm), and the anti-slop list for slides. Use when choosing colors or fonts for a deck, making slides look professional or premium, matching a reference deck's style, or fixing a deck with random colors, too many fonts, or inconsistent layouts.
---

# Visual System

## Contents
- Overview
- Color
- Typography
- Grid, Margins, and Repeated Elements
- Imagery
- Where Creativity Belongs
- Anti-Slop for Slides
- Themes in This Suite
- Checklist

## Overview

A deck looks "rapi" when every slide obeys the same few rules: the same margins, the same title position, the same accent, the same footer. A deck looks creative when, inside those rules, it uses scale (huge numbers and headings), confident cropping, and rhythm (full-bleed dividers between calm content slides). Decide the system once, encode it in a theme, and let the builder apply it.

## Color

| Role | Rule |
| :--- | :--- |
| Accent | **One** saturated color: section numbers, highlighted data series, key numbers, small marks. Not body text. |
| Accent light | A tint of the accent (10–20%) for large quiet areas (cover panel, top band). |
| Text | Near-black (#1A1A1A–#222). Pure black is fine for print-like decks. |
| Muted | Gray (#5F–#6B range) for captions, footers, secondary labels, non-highlighted series. |
| Rule | Light gray (#CC–#DD) for dividers and gridlines. |
| Background | White or near-white. Dark slides only for dividers/closing, not for dense content. |

- Choose the accent from the organization's brand or the subject (teal/green for agriculture or environment, blue for corporate/tech, navy for formal). Check contrast: accent text on white needs ≥ 4.5:1 for small text; use accent only for large text if it is lighter.
- Data: highlight one series in the accent, everything else in grays. More colors only when categories truly need distinguishing, and then a coordinated palette, not rainbow defaults.
- Red/green for good/bad only with a second cue (icon, label) for color-blind viewers.

## Typography

- **Two families max:** one display/heading face (can have character: geometric sans such as Montserrat, League Spartan, Glacial Indifference) and one highly readable body face (Open Sans, Inter, Source Sans, Calibri, Arial). One family for both is also fine.
- **Type scale on a 13.33 × 7.5 in slide:**

| Element | Size |
| :--- | :--- |
| Cover title | 40–54 pt |
| Slide title | 28–40 pt (uppercase editorial headings at the top of that range only if short) |
| Body / bullets | 18–24 pt, never below 16 |
| Captions, sources, footer | 12–14 pt |
| Key numbers | 54–72 pt |
| Divider numbers | 96–120 pt |

Canva/Google Slides decks often use a 20 × 11.25 in page; multiply these sizes by 1.5 there.
- Left-align body text. Do not justify on slides (rivers of space). Centered text only for short titles, captions, closing.
- Line spacing 1.1–1.2 for body; 0.9–1.0 for big headings.
- **Fonts must exist where the deck is shown.** Montserrat, Open Sans, and League Spartan ship with this suite (`../../assets/fonts/README.md`, OFL-licensed, with an install script). Non-default fonts need to be installed on the presenting machine or embedded (PowerPoint: File > Options > Save > Embed fonts, Windows only). When unsure, use the `mono-minimal` theme (Arial) or export a PDF as the backup.

## Grid, Margins, and Repeated Elements

- Outer margin ≥ 0.5 in (the builder uses 0.6 in). Nothing important closer to the edge.
- Title always at the same position and size; body starts at the same y on every content slide.
- Footer: short deck label (e.g. DISEMINASI, USULAN INOVASI) + accent bar + generated slide number, bottom right. Optional logo top right, small, same place on every slide.
- Two-column layouts split 50/50 or 40/60 consistently; align column tops.
- Repeat, don't vary: if slide 3 uses numbered points with rules, every list of steps uses the same pattern.

## Imagery

- Use photos that show the actual subject (field, product, users, site) over generic stock. Your own screenshots and site photos beat stock.
- **One treatment for all photos:** same crop style (full-bleed or framed), same color grade. Tinting photos toward the accent (duotone / color overlay at 20–40%) makes mixed photos look like one set.
- Crop to fill boxes (`crop: true` in the builder), never stretch. Minimum ~150 px per inch at display size.
- Diagrams: redraw in the deck's colors and fonts when possible; a screenshot of a tiny flowchart is unreadable from the back.
- Logos: official files only, on white or their approved background.

## Where Creativity Belongs

| Lever | Example |
| :--- | :--- |
| Scale | A 110 pt section number; a 64 pt key metric with a one-line label |
| Contrast of rhythm | Full-bleed accent dividers between white content slides |
| Cropping | A tall building photo bleeding off the slide edge next to a bold heading |
| Structure as decoration | Numbered points 01/02/03 separated by hairline rules |
| Restraint | Lots of white space around one strong statement |

Not levers: extra colors, gradients on text, drop shadows, 3D charts, animations on every element, clip art, emoji, decorative icons with no meaning.

## Anti-Slop for Slides

Delete on sight: rainbow palettes or a different color per slide; gradient text; heavy shadows and glows; stock "business handshake" photos; icons beside every bullet; emoji; WordArt; slide transitions other than none/fade; text boxes with borders and fills for no reason; walls of text pasted from the report; "Thank you for your attention!!" in script fonts.

## Themes in This Suite

| Theme | Character | Use for |
| :--- | :--- | :--- |
| `academic-clean` | White, teal accent, thin top band, sentence-case titles | Sidang, diseminasi, seminar, research talks |
| `editorial-bold` | Large uppercase headings in the accent, section badge, photo-led | Innovation pitch, proposals, management briefing |
| `mono-minimal` | Black and grays, Arial, short rule under titles | Formal reviews, print, when color is unwanted |

Change the accent or fonts by copying a theme JSON in `../../building/deck-builder/themes/`.

## Checklist

- [ ] One accent color; everything else neutral
- [ ] ≤ 2 font families, installed or embedded on the presenting machine (or PDF backup)
- [ ] Type sizes within the scale; body ≥ 18 pt
- [ ] Same title position, margins, footer, and slide-number placement on every content slide
- [ ] All photos share one treatment; none stretched or blurry
- [ ] No items from the anti-slop list
