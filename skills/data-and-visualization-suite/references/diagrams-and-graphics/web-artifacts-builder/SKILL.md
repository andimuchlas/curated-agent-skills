---
name: web-artifacts-builder
description: Builds self-contained single-file interactive web artifacts (vanilla JS or React via ES-module CDN imports, styled with Tailwind) that run with no build step. Use when the user asks for "an interactive widget", "a single HTML file app", "a small React app I can open directly", "a calculator/dashboard/tool as an artifact", or "a prototype without npm".
---

# Web Artifacts Builder

## Contents
- Overview
- When to Use
- Workflow
- Choosing Vanilla vs React
- Vanilla Pattern
- React Without a Build Step
- Host and CDN Constraints
- Checklist
- Common Pitfalls

## Overview

An artifact is one `.html` file that works when opened directly or embedded in a sandboxed iframe: no bundler, no `npm install`, no server. Dependencies come from pinned CDN URLs (or none at all), data is inlined, and state lives in memory with optional, failure-tolerant persistence. Smaller is better: every dependency is a network request that can fail.

## When to Use

- Interactive tools: calculators, filters over a small dataset, form-driven generators, mini dashboards, prototypes
- Demos that must be shared as a single file or rendered inside a chat/artifact host

**When NOT to use:** multi-page apps, anything needing a backend, auth, or secrets; production apps (set up a real project with a bundler). If the host provides its own artifact runtime with preinstalled libraries, follow that host's rules instead of these CDN patterns.

## Workflow

1. **Define the interaction** in one sentence: inputs, what changes, what is shown.
2. **Model the state** as one small object (e.g. `{ query, status, sort }`). Everything on screen is derived from state plus inlined data.
3. **Pick vanilla or React** (table below).
4. **Build the skeleton** with semantic HTML and Tailwind classes, mobile first (`sm:`/`md:` for wider layouts).
5. **Wire events** to state changes and a single render path.
6. **Handle empty, loading, and error states** explicitly.
7. **Verify** in a browser at 375px and 1280px with the console open.

## Choosing Vanilla vs React

| Situation | Choose |
|---|---|
| One view, a few inputs, under ~150 lines of logic | Vanilla JS |
| Several components, lists with per-item state, derived data | React + `htm` |
| Heavy charting | Vanilla + D3 or a single charting library |

## Vanilla Pattern

State object, one `render()`, event delegation, and escaping for any text inserted as HTML:

```html
<div id="app" class="mx-auto max-w-md p-4"></div>
<script type="module">
  const state = { items: [], draft: "" };
  const esc = s => s.replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const app = document.getElementById("app");

  function render() {
    app.innerHTML = `
      <form class="flex gap-2">
        <input name="draft" class="flex-1 rounded border px-3 py-2" value="${esc(state.draft)}" aria-label="New item">
        <button class="rounded bg-slate-900 px-4 py-2 text-white">Add</button>
      </form>
      <ul class="mt-4 space-y-1">
        ${state.items.map((t, i) => `<li class="flex justify-between"><span>${esc(t)}</span>
          <button data-remove="${i}" class="text-sm text-red-700">Remove</button></li>`).join("")}
      </ul>
      ${state.items.length ? "" : `<p class="mt-4 text-slate-500">Nothing yet.</p>`}`;
    app.querySelector("input").focus();
  }

  app.addEventListener("submit", e => {
    e.preventDefault();                                   // forms must never navigate
    const value = new FormData(e.target).get("draft").trim();
    if (value) state.items.push(value);
    state.draft = "";
    render();
  });
  app.addEventListener("input", e => { if (e.target.name === "draft") state.draft = e.target.value; });
  app.addEventListener("click", e => {
    const i = e.target.dataset.remove;
    if (i !== undefined) { state.items.splice(Number(i), 1); render(); }
  });
  render();
</script>
```

Re-rendering with `innerHTML` resets focus and scroll; it is fine for small views. For larger ones, update only the changed nodes or switch to React.

## React Without a Build Step

Import maps plus `esm.sh` give real ES-module React; `htm` replaces JSX with tagged templates, so no Babel is needed. Pin exact versions.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Order Explorer</title>
<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
<script type="importmap">
{ "imports": {
    "react": "https://esm.sh/react@18.3.1",
    "react-dom/client": "https://esm.sh/react-dom@18.3.1/client?deps=react@18.3.1",
    "htm": "https://esm.sh/htm@3.1.1"
} }
</script>
</head>
<body class="bg-slate-50 text-slate-900">
<div id="root"></div>
<script type="module">
import React, { useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import htm from "htm";
const html = htm.bind(React.createElement);   // JSX-like templates, no compiler

const ORDERS = [   // inline data: no fetch, works offline and in sandboxes
  { id: 1, customer: "Acme", status: "paid", total: 1200 },
  { id: 2, customer: "Globex", status: "pending", total: 340 },
  { id: 3, customer: "Initech", status: "refunded", total: 90 },
];
const STATUSES = ["all", "paid", "pending", "refunded"];

function useStoredState(key, initial) {      // storage may throw in sandboxed iframes
  const [value, setValue] = useState(() => {
    try { return JSON.parse(localStorage.getItem(key)) ?? initial; } catch { return initial; }
  });
  const set = v => { setValue(v); try { localStorage.setItem(key, JSON.stringify(v)); } catch {} };
  return [value, set];
}

function App() {
  const [query, setQuery] = useState("");
  const [status, setStatus] = useStoredState("order-status", "all");
  const rows = useMemo(() => ORDERS.filter(o =>
    (status === "all" || o.status === status) &&
    o.customer.toLowerCase().includes(query.trim().toLowerCase())), [query, status]);
  const total = rows.reduce((sum, o) => sum + o.total, 0);

  return html`
    <main className="mx-auto max-w-3xl p-4 sm:p-8 space-y-4">
      <h1 className="text-2xl font-semibold">Orders</h1>
      <div className="flex flex-col sm:flex-row gap-2">
        <label className="flex-1">
          <span className="sr-only">Search customers</span>
          <input className="w-full rounded border px-3 py-2" placeholder="Search customers"
                 value=${query} onChange=${e => setQuery(e.target.value)} />
        </label>
        <div role="group" aria-label="Status" className="flex gap-1">
          ${STATUSES.map(s => html`
            <button key=${s} aria-pressed=${status === s} onClick=${() => setStatus(s)}
              className=${"rounded px-3 py-2 text-sm " + (status === s ? "bg-slate-900 text-white" : "bg-white border")}>
              ${s}
            </button>`)}
        </div>
      </div>
      ${rows.length === 0
        ? html`<p className="text-slate-500">No orders match.</p>`
        : html`<table className="w-full text-left text-sm">
            <thead><tr><th className="py-2">Customer</th><th>Status</th><th className="text-right">Total</th></tr></thead>
            <tbody>${rows.map(o => html`
              <tr key=${o.id} className="border-t"><td className="py-2">${o.customer}</td><td>${o.status}</td>
                <td className="text-right tabular-nums">${o.total.toLocaleString()}</td></tr>`)}
            </tbody>
          </table>`}
      <p className="text-sm text-slate-600">${rows.length} orders, total ${total.toLocaleString()}</p>
    </main>`;
}

createRoot(document.getElementById("root")).render(html`<${App} />`);
</script>
</body>
</html>
```

htm syntax differences from JSX: attributes take `${value}`, components are `<${App} />`, closing tags may be `<//>`, and React still requires `className` (not `class`).

## Host and CDN Constraints

- **Pin versions** (`react@18.3.1`, `@tailwindcss/browser@4`); unpinned URLs change under you. Load each library once; the `?deps=` query keeps esm.sh packages on the same React copy.
- **Tailwind browser build** compiles classes at runtime in the page. It is meant for prototypes; for production, compile CSS with the Tailwind CLI.
- **Sandboxed iframes** may block `localStorage`/`sessionStorage` (throws), `alert`/`confirm`/`prompt`, pop-ups, form navigation, and downloads. Wrap storage in `try/catch`, render messages in the page, and `preventDefault()` every form submit.
- **Network:** `fetch` to third-party APIs fails on CORS or the host's CSP. Inline data as a JS constant; if the user supplies a file, read it with `<input type="file">` and `FileReader`/`file.text()`.
- **Offline use:** if the file must work without internet, use vanilla JS and plain CSS with no CDN at all.
- **Secrets:** never embed API keys; the whole file is readable by anyone who has it.

## Checklist

- [ ] Opens with no console errors or React warnings
- [ ] Works at 375px and 1280px wide; no horizontal scroll on mobile
- [ ] Every control is a real `<button>`, `<input>`, or `<select>` with a label or `aria-label`; visible focus styles
- [ ] Empty state and "no results" state render deliberately
- [ ] User text is escaped (vanilla) or rendered as text (React), never injected as raw HTML
- [ ] Storage access wrapped in `try/catch`; app still works when storage is blocked
- [ ] CDN URLs pinned to exact versions; no API keys in the file

## Common Pitfalls

- **Unescaped `innerHTML`** with user input: an XSS hole even in a toy.
- **`class` instead of `className`** in React (htm passes attributes through unchanged).
- **Controlled input without `onChange`** in React: React warns and the field becomes read-only.
- **Two copies of React** from mismatched CDN URLs: "Invalid hook call" errors. Pin and share one version.
- **Babel standalone for JSX** in the browser: works, but adds a large download and slow startup; prefer `htm`.
- **State scattered across DOM nodes** (reading values back from elements): keep one state object and render from it.
