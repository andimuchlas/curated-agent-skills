---
name: marquee-loop
description: Build a seamless infinite marquee (logo strip, ticker, testimonial or tag rail) with a duplicated CSS-keyframe track, seam-free gap math, constant speed via a CSS custom property, pause on hover/focus plus a pause button, edge fades, reduced-motion fallback, and an inert aria-hidden duplicate. Use when asked for an "infinite scrolling logo bar", "marquee", "ticker", "auto-scrolling carousel of chips", or when an existing marquee jumps, shows a gap, or stutters at the loop point.
---

# Marquee Loop

## Contents
- Use When / NOT
- Motion Defaults
- How the Loop Works
- HTML
- CSS
- Constant Speed (JS)
- React Version
- Taste Rules
- Quick Checks

## Use When / NOT
- Logos, short tags, feature chips, small screenshots, or one-line quotes that work as ambient texture.
- Content is glanceable; missing an item costs nothing.

Do NOT use for content users must read or act on (pricing, long testimonials, primary navigation). Use a static grid or a user-controlled carousel instead.

## Motion Defaults
- Speed: 40-80 px/s for logos, slower for text. Set speed, not duration, so long and short rails feel the same.
- Easing: `linear`, `infinite`.
- Edge fade: 8-12% mask on each side.
- Pause: on hover and on keyboard focus inside; plus an explicit pause button (WCAG 2.2.2 requires a way to pause motion that lasts over 5 seconds).
- Reduced motion: no animation; items wrap as a static row.

## How the Loop Works
The track holds two identical groups side by side and animates `translateX(0)` to `translateX(-50%)`. At `-50%` the second group sits exactly where the first started, so the jump back to `0` is invisible.

Seam math: put the gap inside each group as trailing space, not between groups.
- Each group: `gap: G` between items and `padding-inline-end: G` after the last item.
- Group width = `n * (item + G)`, track = exactly 2 groups, so `-50%` = one group including its trailing gap.
- Using `gap` on the track instead leaves the loop short by half a gap, which shows as a hitch.

Each group must be at least as wide as the viewport, or empty space shows before the loop. Repeat items inside each group until it is (server-side, or by cloning in JS).

## HTML
```html
<section class="marquee" aria-label="Customers" style="--marquee-speed: 60; --marquee-gap: 3rem">
  <button class="marquee__toggle" type="button" aria-pressed="false">Pause</button>
  <div class="marquee__viewport">
    <div class="marquee__track">
      <ul class="marquee__group">
        <li><img src="/logos/acme.svg" alt="Acme" width="120" height="40" /></li>
        <li><img src="/logos/globex.svg" alt="Globex" width="120" height="40" /></li>
      </ul>
      <ul class="marquee__group" aria-hidden="true" inert>
        <li><img src="/logos/acme.svg" alt="" width="120" height="40" /></li>
        <li><img src="/logos/globex.svg" alt="" width="120" height="40" /></li>
      </ul>
    </div>
  </div>
</section>
```
The duplicate is `aria-hidden` (no double announcement) and `inert` (links inside are not tabbable). Give images explicit `width`/`height` so widths are known before load.

## CSS
```css
.marquee {
  --marquee-gap: 2rem;
  --marquee-duration: 30s; /* overwritten by JS from --marquee-speed */
  --marquee-direction: normal; /* reverse for right-to-left travel */
  position: relative;
}
.marquee__viewport {
  overflow: hidden;
  mask-image: linear-gradient(to right, transparent, #000 10%, #000 90%, transparent);
}
.marquee__track {
  display: flex;
  width: max-content;
  animation: marquee var(--marquee-duration) linear infinite;
  animation-direction: var(--marquee-direction);
}
.marquee__group {
  display: flex;
  flex-shrink: 0;
  align-items: center;
  gap: var(--marquee-gap);
  padding-inline-end: var(--marquee-gap); /* trailing gap keeps -50% seamless */
  margin: 0;
  list-style: none;
}
@keyframes marquee {
  from { transform: translateX(0); }
  to { transform: translateX(-50%); }
}
.marquee:hover .marquee__track,
.marquee:focus-within .marquee__track,
.marquee.is-paused .marquee__track {
  animation-play-state: paused;
}
@media (prefers-reduced-motion: reduce) {
  .marquee__track { animation: none; width: auto; }
  .marquee__group { flex-wrap: wrap; justify-content: center; }
  .marquee__group[aria-hidden="true"], .marquee__toggle { display: none; }
  .marquee__viewport { mask-image: none; }
}
```

## Constant Speed (JS)
Duration = one group's width / speed. Recompute on resize and font/image load.
```ts
export function initMarquee(root: HTMLElement) {
  const group = root.querySelector<HTMLElement>(".marquee__group");
  const toggle = root.querySelector<HTMLButtonElement>(".marquee__toggle");
  if (!group) return;
  const speed = Number(getComputedStyle(root).getPropertyValue("--marquee-speed")) || 60; // px/s
  const ro = new ResizeObserver(() => {
    root.style.setProperty("--marquee-duration", `${group.offsetWidth / speed}s`);
  });
  ro.observe(group);
  toggle?.addEventListener("click", () => {
    const paused = root.classList.toggle("is-paused");
    toggle.setAttribute("aria-pressed", String(paused));
    toggle.textContent = paused ? "Play" : "Pause";
  });
  return () => ro.disconnect();
}
document.querySelectorAll<HTMLElement>(".marquee").forEach(initMarquee);
```

## React Version
```tsx
import { useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from "react";

type Props = { items: ReactNode[]; label: string; speed?: number; gap?: string; reverse?: boolean };

export function Marquee({ items, label, speed = 60, gap = "2rem", reverse = false }: Props) {
  const groupRef = useRef<HTMLUListElement>(null);
  const [duration, setDuration] = useState(30);
  const [paused, setPaused] = useState(false);

  useLayoutEffect(() => {
    const group = groupRef.current;
    if (!group) return;
    const ro = new ResizeObserver(() => setDuration(group.offsetWidth / speed));
    ro.observe(group);
    return () => ro.disconnect();
  }, [speed]);

  const style = {
    "--marquee-gap": gap,
    "--marquee-duration": `${duration}s`,
    "--marquee-direction": reverse ? "reverse" : "normal",
  } as CSSProperties;

  return (
    <section className={`marquee${paused ? " is-paused" : ""}`} aria-label={label} style={style}>
      <button className="marquee__toggle" type="button" aria-pressed={paused} onClick={() => setPaused((p) => !p)}>
        {paused ? "Play" : "Pause"}
      </button>
      <div className="marquee__viewport">
        <div className="marquee__track">
          <ul className="marquee__group" ref={groupRef}>
            {items.map((item, i) => <li key={i}>{item}</li>)}
          </ul>
          <ul className="marquee__group" aria-hidden="true" inert>
            {items.map((item, i) => <li key={i}>{item}</li>)}
          </ul>
        </div>
      </div>
    </section>
  );
}
```
Uses the CSS above. `inert` as a boolean prop needs React 19; on React 18 pass `inert=""` (with a type cast) or set the attribute in an effect.

## Taste Rules
- Animate `transform` only; never `left`/`margin` or `scrollLeft`.
- Keep items visually light: no per-item `filter`, big `box-shadow`, or `backdrop-filter` on moving content.
- Monochrome logos at equal optical size read calmer than mixed full-color marks.
- Two rails in opposite directions add energy; three or more is noise.
- Do not speed up on hover; pausing is the expected response.

## Quick Checks
- No visible hitch or gap at the loop point (watch for 2-3 full cycles).
- No blank space at the end on ultrawide screens (each group is at least viewport width).
- Same perceived speed on mobile and desktop.
- Hover, keyboard focus, and the pause button all stop motion.
- Screen reader reads each item once; Tab skips the duplicate.
- Reduced-motion users get a static, wrapped list.
