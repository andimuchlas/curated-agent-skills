---
name: d3js-visualization
description: Builds custom, responsive, accessible SVG charts with D3.js v7 using the data join, scales, axes, transitions, and tooltips. Use when the user asks for "a D3 chart", "custom bar/line/scatter chart in D3", "animate chart updates", "force-directed graph", "treemap", or a visualization that a charting library cannot express.
---

# D3.js Visualization (v7)

## Contents
- Overview
- When to Use
- Workflow
- Setup and Data Loading
- Reference Chart: Updatable Bar Chart
- Line Charts and Time Scales
- Tooltips and Interaction
- Accessibility
- Checklist
- Common Pitfalls

## Overview

D3 is a toolkit, not a chart library: you bind data to SVG elements, map values to pixels with scales, and draw axes from those scales. Structure every chart as **setup once** (svg, scales, axis groups) and an **`update(data)` function** that sets scale domains and joins data. This makes resizing, filtering, and animation the same code path.

## When to Use

- Custom or unusual charts, bespoke interactions, hierarchy/network layouts (`d3.treemap`, `d3.forceSimulation`)
- Precise control over animation and DOM structure

**When NOT to use:** a standard bar/line chart in a React app where a library (Recharts, Vega-Lite, Observable Plot) is already available; more than roughly 5k-10k marks (draw to `<canvas>` instead of SVG).

## Workflow

1. **Shape the data** into an array of plain objects with parsed types (numbers, `Date`s). Do this once, outside rendering.
2. **Fix the coordinate system:** `width`, `height`, `margin`, and `viewBox`.
3. **Create scales** with ranges inside the margins; set domains from data in `update`.
4. **Create persistent groups** for axes and marks, so `update` reuses them.
5. **Join data** with a key function using `selection.join()`.
6. **Draw axes** by calling axis generators on their groups.
7. **Add interaction and accessibility** (tooltips, titles, keyboard focus, reduced motion).
8. **Verify** with empty data, one item, many items, negative values, and a narrow viewport.

## Setup and Data Loading

```html
<div id="chart"></div>
<script type="module">
  import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7/+esm";
  // bundlers: npm install d3, then import * as d3 from "d3";

  const data = await d3.csv("sales.csv", d3.autoType); // numbers and ISO dates parsed
  // Explicit parsing when formats are not ISO:
  // const parse = d3.utcParse("%d/%m/%Y");
  // const data = await d3.csv("sales.csv", d => ({ date: parse(d.date), value: +d.value }));
</script>
```

Useful helpers: `d3.extent`, `d3.max`, `d3.sum`, `d3.group`, `d3.rollup(data, v => d3.sum(v, d => d.value), d => d.region)`, `d3.format(",.0f")`, `d3.utcFormat("%b %Y")`.

## Reference Chart: Updatable Bar Chart

```js
const width = 640, height = 400;
const margin = { top: 20, right: 20, bottom: 30, left: 48 };
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const svg = d3.select("#chart").append("svg")
    .attr("viewBox", [0, 0, width, height])        // scales with its container
    .attr("style", "max-width: 100%; height: auto;")
    .attr("role", "img")
    .attr("aria-labelledby", "chart-title");
svg.append("title").attr("id", "chart-title").text("Revenue by product");

const x = d3.scaleBand().range([margin.left, width - margin.right]).padding(0.1);
const y = d3.scaleLinear().range([height - margin.bottom, margin.top]);

const gx = svg.append("g").attr("transform", `translate(0,${height - margin.bottom})`);
const gy = svg.append("g").attr("transform", `translate(${margin.left},0)`);
const gBars = svg.append("g").attr("fill", "steelblue");

function update(data) {
  x.domain(data.map(d => d.name));
  y.domain([0, d3.max(data, d => d.value) || 1]).nice();  // || 1: empty or all-zero data
  const t = svg.transition().duration(reduceMotion ? 0 : 500);

  gBars.selectAll("rect")
    .data(data, d => d.name)                       // key: match bars by identity, not index
    .join(
      enter => enter.append("rect")
          .attr("x", d => x(d.name))
          .attr("width", x.bandwidth())
          .attr("y", y(0))
          .attr("height", 0)
          .call(r => r.append("title")),
      update => update,
      exit => exit.transition(t).attr("y", y(0)).attr("height", 0).remove()
    )
    .call(r => r.select("title").text(d => `${d.name}: ${d3.format(",")(d.value)}`))
    .transition(t)
      .attr("x", d => x(d.name))
      .attr("width", x.bandwidth())
      .attr("y", d => y(d.value))
      .attr("height", d => y(0) - y(d.value));

  gx.transition(t).call(d3.axisBottom(x).tickSizeOuter(0));
  gy.transition(t).call(d3.axisLeft(y).ticks(5, "~s"))
    .call(g => g.select(".domain").remove());
}

update([{ name: "A", value: 120 }, { name: "B", value: 340 }, { name: "C", value: 90 }]);
```

`.join()` returns the merged enter + update selection, so attributes set after it apply to both. `viewBox` scaling also scales text; if labels must stay a fixed pixel size, observe the container with `ResizeObserver`, recompute `width`, update scale ranges, and call `update` again.

## Line Charts and Time Scales

```js
const x = d3.scaleUtc().domain(d3.extent(data, d => d.date)).range([margin.left, width - margin.right]);
const y = d3.scaleLinear().domain([0, d3.max(data, d => d.value)]).nice().range([height - margin.bottom, margin.top]);

const line = d3.line()
    .defined(d => d.value != null)                 // gaps instead of drops to zero
    .x(d => x(d.date))
    .y(d => y(d.value));

svg.append("path")
    .datum(data)
    .attr("fill", "none")
    .attr("stroke", "currentColor")
    .attr("stroke-width", 1.5)
    .attr("d", line);

svg.append("g")
    .attr("transform", `translate(0,${height - margin.bottom})`)
    .call(d3.axisBottom(x).ticks(width / 80).tickSizeOuter(0));
```

Scale choice: `scaleLinear` (quantities), `scaleUtc`/`scaleTime` (dates), `scaleBand` (categories, bars), `scalePoint` (categories, dots), `scaleLog` (orders of magnitude, no zero), `scaleSqrt` (circle area), `scaleOrdinal(d3.schemeTableau10)` (categorical color), `scaleSequential(d3.interpolateBlues)` (continuous color). Bar charts start at zero; line charts may not.

## Tooltips and Interaction

```js
const tip = d3.select("#chart").style("position", "relative")
  .append("div")
    .attr("role", "tooltip")
    .style("position", "absolute").style("pointer-events", "none")
    .style("padding", "4px 8px").style("background", "white").style("border", "1px solid #ccc")
    .style("visibility", "hidden");

// Attach after every join (or inside the enter callback) so new bars get handlers too.
gBars.selectAll("rect")
    .on("pointerenter pointermove", (event, d) => {
      const [px, py] = d3.pointer(event, d3.select("#chart").node());
      tip.style("visibility", "visible")
         .style("left", `${px + 12}px`).style("top", `${py - 28}px`)
         .text(`${d.name}: ${d.value}`);
    })
    .on("pointerleave", () => tip.style("visibility", "hidden"));
```

Handlers receive `(event, d)` in v6+. Pointer events cover mouse, pen, and touch. For zoom/pan use `d3.zoom()`; for range selection `d3.brushX()`.

## Accessibility

- `role="img"` plus a `<title>` (and optional `<desc>`) on the `<svg>`, referenced with `aria-labelledby`.
- Provide the numbers another way: a visible data table, a `<details>` with the table, or a text summary of the key finding.
- Never encode meaning by color alone; add direct labels, patterns, or shape. Check contrast of marks against the background (3:1 minimum for graphics).
- Keyboard: give interactive marks `tabindex="0"`, handle `focus`/`blur` like hover, and show a visible focus outline.
- Respect `prefers-reduced-motion` by setting transition duration to 0.

## Checklist

- [ ] Data parsed once with correct types; dates parsed as UTC or local deliberately
- [ ] `viewBox` set; chart renders at 320px and 1200px container widths
- [ ] Data join uses a key function; enter, update, and exit all handled
- [ ] Axes labeled with units; tick count adapted to width; bars start at zero
- [ ] Empty array and single-item array render without errors or `NaN` attributes
- [ ] Title/description, non-color encoding, keyboard access, reduced motion
- [ ] No console errors

## Common Pitfalls

- **v5-era code:** `d3.event` and `d3.mouse` were removed in v6; use the `(event, d)` handler arguments and `d3.pointer(event, target)`.
- **Missing key function:** bars animate to the wrong positions when data reorders.
- **Domain from stale data:** set `domain` inside `update`, then `.nice()`.
- **`NaN` in attributes or tick labels:** caused by unparsed strings, `undefined` keys, or a degenerate domain; `d3.max([])` returns `undefined`, and a `[0, 0]` domain renders a `NaN` tick with `"~s"`.
- **Appending inside `update`:** re-running it stacks duplicate axes and groups; create containers once.
- **Overlapping transitions:** a new unnamed transition on the same element interrupts the previous one; that is usually what you want, but do not chain `.transition()` calls from different sources on the same element expecting both to finish.
- **Too many SVG nodes:** thousands of elements make interaction sluggish; aggregate, or render to canvas.
