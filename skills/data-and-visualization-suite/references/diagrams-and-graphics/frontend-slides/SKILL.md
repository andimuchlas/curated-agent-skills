---
name: frontend-slides
description: Builds a single-file HTML slide deck with keyboard and touch navigation, fixed 16:9 scaling, deep links, a speaker-notes window, and clean print-to-PDF. Use when the user asks for "an HTML presentation", "slides in a single HTML file", "a web slide deck", "a talk deck I can open in the browser", or "slides that export to PDF" without asking for PowerPoint.
---

# Frontend Slides

## Contents
- Overview
- When to Use
- Workflow
- Template
- Content Rules
- Export to PDF
- Checklist
- Common Pitfalls

## Overview

One `.html` file, no build step, no dependencies. Every slide is laid out on a fixed 1920x1080 stage that is scaled to fit the window, so layouts look identical on a laptop, a projector, and in the PDF. Slides are `<section class="slide">` elements; speaker notes live in each slide as `<aside class="notes">`.

## When to Use

- Technical talks, design reviews, demos that are presented from a browser
- Decks that should be shared as a single file or exported to PDF

**When NOT to use:** the user needs an editable PowerPoint/Keynote file (produce `.pptx` instead); long-form documents (a slide is not a page of prose).

## Workflow

1. **Outline first:** one line per slide stating its single message. 10-20 slides for a 20-minute talk.
2. **Pick a slide type per line:** title, statement (one big sentence), bullets (max 5), code, image/diagram, comparison (two columns).
3. **Fill the template** below; put everything the speaker will say in `.notes`, not on the slide.
4. **Style through CSS variables** (`--bg`, `--fg`, `--accent`); keep one font family plus one monospace.
5. **Verify** in a browser: navigation keys, deep link `deck.html#5`, notes window (`S`), window resize, and print preview.

## Template

Keys: `ArrowRight`/`ArrowDown`/`PageDown`/`Space` next, `ArrowLeft`/`ArrowUp`/`PageUp` back, `Home`/`End`, `F` fullscreen, `S` speaker notes window (allow pop-ups; it also accepts navigation keys). Swipe works on touch screens. The URL hash tracks the current slide.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Deck Title</title>
<style>
  :root { --bg: #0f172a; --fg: #e2e8f0; --accent: #38bdf8; }
  * { box-sizing: border-box; margin: 0; }
  html, body { height: 100%; background: #000; overflow: hidden; }
  .stage { position: absolute; top: 50%; left: 50%; width: 1920px; height: 1080px;
           transform-origin: center; /* JS sets translate + scale */ }
  .slide { position: absolute; inset: 0; padding: 120px 160px; display: none;
           flex-direction: column; justify-content: center; gap: 48px;
           background: var(--bg); color: var(--fg);
           font: 40px/1.4 system-ui, -apple-system, "Segoe UI", sans-serif; }
  .slide.active { display: flex; }
  .slide h1 { font-size: 112px; line-height: 1.1; }
  .slide h2 { font-size: 72px; color: var(--accent); }
  .slide pre { font: 32px/1.5 ui-monospace, Menlo, Consolas, monospace;
               background: #1e293b; padding: 40px; border-radius: 16px; }
  .slide .notes { display: none; }
  .counter { position: absolute; right: 60px; bottom: 40px; font-size: 28px; opacity: .6; }
  @media print {
    @page { size: 1920px 1080px; margin: 0; }
    html, body { overflow: visible; background: none; }
    .stage { position: static; transform: none !important; }
    .slide { display: flex !important; position: relative; width: 1920px; height: 1080px;
             break-after: page; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
  }
</style>
</head>
<body>
<main class="stage" aria-live="polite">
  <section class="slide" aria-label="Title">
    <h1>Talk Title</h1>
    <p>Speaker Name · Event · 2026</p>
    <aside class="notes">Welcome. One sentence on why this matters.</aside>
  </section>
  <section class="slide">
    <h2>One idea per slide</h2>
    <ul><li>Short bullet</li><li>Another short bullet</li></ul>
    <aside class="notes">Expand on the bullets here, not on the slide.</aside>
  </section>
  <section class="slide">
    <h2>Code</h2>
    <pre><code>const answer = 42;</code></pre>
  </section>
</main>
<script>
  const slides = [...document.querySelectorAll(".slide")];
  const stage = document.querySelector(".stage");
  let i = 0, notesWin = null;

  function fit() {
    const s = Math.min(innerWidth / 1920, innerHeight / 1080);
    stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  }

  function show(n) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach((el, k) => {
      el.classList.toggle("active", k === i);
      el.setAttribute("aria-hidden", k !== i);
    });
    history.replaceState(null, "", `#${i + 1}`);
    renderNotes();
  }

  function renderNotes() {
    if (!notesWin || notesWin.closed) return;
    const note = slides[i].querySelector(".notes")?.innerHTML ?? "<em>No notes</em>";
    const next = slides[i + 1]?.querySelector("h1, h2")?.textContent ?? "End";
    notesWin.document.body.innerHTML =
      `<h3>${i + 1} / ${slides.length}</h3><div style="font-size:24px">${note}</div>` +
      `<p style="opacity:.6">Next: ${next}</p>`;
  }

  function openNotes() {
    notesWin = window.open("", "speaker-notes", "width=700,height=500");
    if (!notesWin) return alert("Allow pop-ups to open speaker notes.");
    notesWin.document.title = "Speaker notes";
    notesWin.document.body.style.font = "20px system-ui";
    notesWin.document.addEventListener("keydown", onKey);   // control the deck from the notes window
    renderNotes();
  }

  function onKey(e) {
    if (e.target.closest?.("input, textarea, [contenteditable]")) return;
    const k = e.key;
    if (["ArrowRight", "ArrowDown", "PageDown", " "].includes(k)) show(i + 1);
    else if (["ArrowLeft", "ArrowUp", "PageUp"].includes(k)) show(i - 1);
    else if (k === "Home") show(0);
    else if (k === "End") show(slides.length - 1);
    else if (k === "f" || k === "F") document.fullscreenElement
      ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    else if (k === "s" || k === "S") openNotes();
    else return;
    e.preventDefault();
  }

  let x0 = null;   // swipe on touch screens
  addEventListener("pointerdown", e => { x0 = e.pointerType === "touch" ? e.clientX : null; });
  addEventListener("pointerup", e => {
    if (x0 !== null && Math.abs(e.clientX - x0) > 50) show(i + (e.clientX < x0 ? 1 : -1));
    x0 = null;
  });

  slides.forEach((el, k) => el.insertAdjacentHTML("beforeend",
    `<div class="counter">${k + 1} / ${slides.length}</div>`));
  addEventListener("keydown", onKey);
  addEventListener("resize", fit);
  addEventListener("hashchange", () => show(parseInt(location.hash.slice(1), 10) - 1 || 0));
  fit();
  show((parseInt(location.hash.slice(1), 10) || 1) - 1);
</script>
</body>
</html>
```

Adding slide types: two columns with `<div style="display:grid; grid-template-columns:1fr 1fr; gap:80px">`; images with `<img src="data:image/svg+xml;base64,..." alt="...">` or a relative path shipped next to the file; syntax highlighting by wrapping tokens in `<span>`s or loading a highlighter from a CDN (only if the deck is presented online).

## Content Rules

- One message per slide; the heading states the conclusion ("Latency dropped 40%"), not the topic ("Latency").
- Minimum body text 32px on the 1920 stage; at most ~40 words per slide; code at most ~12 lines.
- Contrast ratio of at least 4.5:1 for text; projectors wash out low-contrast palettes.
- Do not animate for decoration. If you add step-by-step reveals, keep them inside `show()` logic and make sure print shows the final state.

## Export to PDF

- Browser: open the deck, Print, Destination "Save as PDF", Margins "None", enable "Background graphics". The `@media print` block lays out one slide per 1920x1080 page and hides notes.
- Scripted (Playwright):
  ```js
  await page.goto("file:///abs/path/deck.html");
  await page.pdf({ path: "deck.pdf", preferCSSPageSize: true, printBackground: true });
  ```

## Checklist

- [ ] Opens from `file://` with no network and no console errors
- [ ] All navigation keys work; first and last slide clamp; `#N` deep links open slide N
- [ ] Stage keeps 16:9 and is fully visible at 1280x720, 1920x1080, and a portrait window
- [ ] Notes window shows the current slide's notes and the next slide's title
- [ ] Print preview / PDF has exactly one page per slide, with backgrounds
- [ ] Every slide has one clear message; text is readable from the back of a room

## Common Pitfalls

- **Viewport units (`vw`, `vh`) inside slides:** they ignore the scaled stage and break the fixed layout. Use px on the 1920x1080 canvas.
- **Content taller than 1080px:** it spills past the slide edge on screen and is cut off in the PDF. Check the longest slide at full size.
- **Arrow keys captured by embedded inputs or code editors:** the handler skips inputs, textareas, and contenteditable elements; keep that guard.
- **Remote fonts and scripts:** decks are often presented offline; prefer system fonts or embed assets.
- **Notes left visible in print:** `.notes` is `display: none` everywhere; do not override it in print styles.
- **Pop-up blocked:** the notes window must be opened from a key press (a user gesture), not on load.
