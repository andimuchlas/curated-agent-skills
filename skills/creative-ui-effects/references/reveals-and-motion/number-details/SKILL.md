---
name: number-details
description: Build animated number counters and odometer-style digit rolls for stats and metrics, with tabular figures, eased requestAnimationFrame count-up, a one-time IntersectionObserver trigger, Intl.NumberFormat formatting, reduced-motion fallback, and an accessible final value. Use when asked for "animated stats", "count-up numbers", "metric counter", "odometer / rolling digits", "numbers that tick up on scroll", or KPI tiles that animate into view.
---

# Number Details (Animated Counters)

## Contents
- Use When / NOT
- Motion Defaults
- Markup and CSS
- Vanilla TS Count-Up
- React Hook
- Odometer Digit Columns
- Taste Rules
- Quick Checks

## Use When / NOT
- A landing page shows 2-6 headline stats ("12,500 teams", "99.9% uptime") that should count up once on reveal.
- A live value changes occasionally and an odometer roll makes the change legible.

Do NOT animate: tables, prices in checkout, dashboards users read for exact values, or numbers updating more than about once a second. Show those static.

## Motion Defaults
- Duration: `1.2s` to `2s` (scale with magnitude, cap at 2s).
- Ease: ease-out expo `t === 1 ? 1 : 1 - 2^(-10t)`, so it decelerates into the final value.
- Trigger: once, at about 50% visible. Unobserve immediately.
- Start value: `0`, or about 80% of the target for big numbers so it does not spin meaninglessly.
- Format every frame with the final value's precision (no `12,499.7314` mid-flight).

## Markup and CSS
The final value is real text in the HTML (works without JS, readable by screen readers, sizes the box). JS overlays an `aria-hidden` animated copy in the same grid cell, so the layout never shifts.

```html
<p class="stat">
  <span class="count" data-count-to="12500" data-count-decimals="0">
    <span class="count__final">12,500</span>
    <span class="count__live" aria-hidden="true"></span>
  </span>
  <span class="stat__label">teams onboarded</span>
</p>
```

```css
.count { display: inline-grid; font-variant-numeric: tabular-nums; } /* equal-width digits: no jitter */
.count > * { grid-area: 1 / 1; }
.count__live { display: none; }
.count.is-enhanced .count__live { display: inline; }
.count.is-enhanced .count__final { color: transparent; } /* still sizes the box and is read by AT */
```

## Vanilla TS Count-Up
```ts
type CountOptions = {
  from?: number;
  duration?: number;
  decimals?: number;
  locale?: string;
  format?: Intl.NumberFormatOptions; // e.g. { style: "percent" } or { notation: "compact" }
};

const easeOutExpo = (t: number) => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t));
const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export function animateCount(el: HTMLElement, to: number, opts: CountOptions = {}): () => void {
  const { from = 0, duration = 1600, decimals = 0, locale, format = {} } = opts;
  const fmt = new Intl.NumberFormat(locale, { ...format, minimumFractionDigits: decimals, maximumFractionDigits: decimals });

  if (prefersReducedMotion() || duration <= 0) {
    el.textContent = fmt.format(to);
    return () => {};
  }

  let raf = 0;
  const start = performance.now();
  const tick = (now: number) => {
    const t = Math.min((now - start) / duration, 1);
    el.textContent = fmt.format(from + (to - from) * easeOutExpo(t));
    if (t < 1) raf = requestAnimationFrame(tick);
  };
  el.textContent = fmt.format(from);
  raf = requestAnimationFrame(tick);
  return () => cancelAnimationFrame(raf);
}

export function initCounters(selector = "[data-count-to]") {
  const els = Array.from(document.querySelectorAll<HTMLElement>(selector));
  if (prefersReducedMotion() || !("IntersectionObserver" in window)) return; // static final text stays
  const live = (root: Element) => root.querySelector<HTMLElement>(".count__live")!;

  const io = new IntersectionObserver((entries) => {
    for (const { isIntersecting, target } of entries) {
      if (!isIntersecting) continue;
      io.unobserve(target);
      const { countTo, countDecimals } = (target as HTMLElement).dataset;
      animateCount(live(target), Number(countTo), { decimals: Number(countDecimals ?? 0) });
    }
  }, { threshold: 0.5 });

  for (const el of els) {
    el.classList.add("is-enhanced");
    live(el).textContent = "0";
    io.observe(el);
  }
}

document.addEventListener("DOMContentLoaded", () => initCounters());
```

## React Hook
Writes to the DOM node directly, so the component does not re-render 60 times per second.

```tsx
import { useEffect, useRef } from "react";
import { animateCount } from "./animateCount";

export function useCountUp<T extends HTMLElement>(to: number, decimals = 0, duration = 1600) {
  const ref = useRef<T>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || !("IntersectionObserver" in window)) return;
    let cancel = () => {};
    const io = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      io.disconnect();
      cancel = animateCount(el, to, { decimals, duration });
    }, { threshold: 0.5 });
    io.observe(el);
    return () => { io.disconnect(); cancel(); };
  }, [to, decimals, duration]);

  return ref;
}

export function Stat({ value, label }: { value: number; label: string }) {
  const live = useCountUp<HTMLSpanElement>(value);
  const final = new Intl.NumberFormat().format(value);
  return (
    <p className="stat">
      <span className="count is-enhanced">
        <span className="count__final">{final}</span>
        <span className="count__live" aria-hidden="true" ref={live}>{final}</span>
      </span>
      <span className="stat__label">{label}</span>
    </p>
  );
}
```
The live span renders the final value on the server and before the observer fires, so SSR, no-JS, and reduced-motion users all see the correct number (`animateCount` jumps straight to it under reduced motion). Make sure SSR and client format with the same locale to avoid hydration mismatches.

## Odometer Digit Columns
Each digit is a vertical strip of `0-9` clipped to one line; changing the value slides the strip.

```css
.odo { display: inline-flex; font-variant-numeric: tabular-nums; line-height: 1.1; }
.odo__cell { height: 1.1em; overflow: hidden; }
.odo__strip {
  display: flex; flex-direction: column;
  transform: translateY(calc(var(--d, 0) * -1.1em));
  transition: transform 1.2s cubic-bezier(0.16, 1, 0.3, 1);
  transition-delay: calc(var(--i, 0) * 40ms);
}
@media (prefers-reduced-motion: reduce) { .odo__strip { transition: none; } }
```

```ts
export function renderOdometer(el: HTMLElement, value: number, fmt = new Intl.NumberFormat()) {
  const text = fmt.format(value);
  el.setAttribute("aria-hidden", "true"); // pair with a visually-hidden or transparent final value
  el.classList.add("odo");
  el.textContent = "";
  [...text].forEach((ch, i) => {
    if (!/\d/.test(ch)) { el.append(ch); return; } // separators stay static
    const cell = Object.assign(document.createElement("span"), { className: "odo__cell" });
    const strip = Object.assign(document.createElement("span"), { className: "odo__strip" });
    strip.style.setProperty("--i", String(i));
    for (let d = 0; d <= 9; d++) strip.append(Object.assign(document.createElement("span"), { textContent: String(d) }));
    cell.append(strip);
    el.append(cell);
    requestAnimationFrame(() => requestAnimationFrame(() => strip.style.setProperty("--d", ch))); // start at 0, then roll
  });
}
```
For live updates, keep existing cells and only set `--d` on changed digits instead of rebuilding. Rebuild only when the digit count changes.

## Taste Rules
- Animate the number, not the label; keep units (`%`, `+`, `k`) static next to it or inside the formatter.
- All counters in a row should share duration and start together (or stagger by 80-120ms).
- Do not replay on every scroll; once is enough.
- Never use `aria-live` on the ticking element; it would announce every frame. If a value updates later, put `aria-live="polite"` on a separate hidden element and update it once with the final value.
- Compact notation (`12.5K`) changes string length; reserve space with the final-value ghost.

## Quick Checks
- Final value is in the HTML and correct with JS disabled.
- No horizontal digit jitter (font has `tnum`; else use mono digits) and no layout shift.
- Counts once on first reveal; scrolling back does not restart it.
- Reduced-motion users see the final value immediately.
- Screen reader reads the final value once, not intermediate numbers.
