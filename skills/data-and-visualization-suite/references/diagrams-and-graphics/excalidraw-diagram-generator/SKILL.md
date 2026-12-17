---
name: excalidraw-diagram-generator
description: Generates valid .excalidraw JSON files for architecture diagrams, flowcharts, and system topologies, with labeled shapes, bound arrows, and a consistent grid layout. Use when the user asks to "draw an architecture diagram", "make an Excalidraw diagram", "create a .excalidraw file", "sketch the system design", or "diagram this flow".
---

# Excalidraw Diagram Generator

## Contents
- Overview
- When to Use
- Workflow
- File Format
- Element Reference
- Minimal Valid Example
- Layout Rules
- Validation
- Common Pitfalls

## Overview

An `.excalidraw` file is JSON: a top-level envelope plus a flat `elements` array. Shapes, labels, and arrows are separate elements linked by ids in both directions. Most broken diagrams come from one-sided links (text that names a container the container does not list, arrows bound to shapes that do not list the arrow). Plan coordinates on a grid first, then emit elements, then validate the links.

## When to Use

- Architecture, data-flow, sequence-like, or deployment diagrams the user will open and edit in Excalidraw (excalidraw.com, the VS Code extension, Obsidian Excalidraw)
- Hand-drawn style diagrams for docs and design reviews

**When NOT to use:** diagrams that must live as text in a repo and render in Markdown (use Mermaid); data charts (use `d3js-visualization`).

## Workflow

1. **List nodes and edges** in plain text first: `Web App -> REST API -> Postgres`, plus groupings (VPC, service boundary).
2. **Assign grid positions**: column = tier or step in the flow, row = parallel components. Compute `x`, `y` from the grid rules below.
3. **Emit shapes** (rectangle/ellipse/diamond), each with a bound text label.
4. **Emit arrows** between shape edges with `startBinding`/`endBinding`, and add each arrow id to both shapes' `boundElements`.
5. **Add containers** for boundaries (dashed rectangles drawn first, so they sit behind nodes).
6. **Validate** with the script below, then save as `name.excalidraw`.

## File Format

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [],
  "appState": { "viewBackgroundColor": "#ffffff", "gridSize": 20 },
  "files": {}
}
```

Array order is z-order: earlier elements render underneath later ones. `files` holds embedded image data and stays `{}` without images.

## Element Reference

Fields every element carries: `id` (unique string), `type`, `x`, `y`, `width`, `height`, `angle` (radians, 0), `strokeColor`, `backgroundColor` (`"transparent"` for none), `fillStyle` (`"solid"`, `"hachure"`, `"cross-hatch"`), `strokeWidth` (1, 2, 4), `strokeStyle` (`"solid"`, `"dashed"`, `"dotted"`), `roughness` (0 architect, 1 artist, 2 cartoonist), `opacity` (0-100), `groupIds` (array), `frameId` (null), `roundness` (null or `{ "type": 3 }` for rounded rectangles, `{ "type": 2 }` for curved arrows), `seed` and `versionNonce` (random integers), `version` (1), `isDeleted` (false), `boundElements` (null or list of `{ "type", "id" }`), `updated` (epoch ms), `link` (null), `locked` (false).

| Type | Extra fields |
|---|---|
| `rectangle`, `ellipse`, `diamond` | none; list bound labels and arrows in `boundElements` |
| `text` | `text`, `originalText`, `fontSize` (16/20/28/36), `fontFamily` (1 hand-drawn, 2 normal, 3 code), `textAlign`, `verticalAlign`, `containerId` (shape id or null), `lineHeight` (1.25) |
| `arrow`, `line` | `points` (relative to `x`,`y`; first is `[0, 0]`), `lastCommittedPoint` (null), `startBinding`, `endBinding` (`{ "elementId", "focus": 0, "gap": 8 }` or null), `startArrowhead` (null), `endArrowhead` (`"arrow"`, `"triangle"`, `"bar"`, or null) |

**Bound label:** the shape lists `{ "type": "text", "id": "<text id>" }`; the text has `"containerId": "<shape id>"`, `textAlign: "center"`, `verticalAlign: "middle"`, and is positioned centered in the shape. Width estimate for font family 1: `chars * fontSize * 0.55`; height `fontSize * lineHeight * lines`. Use `\n` in `text` for line breaks.

**Arrow geometry:** `x`, `y` is the start point in scene coordinates; `points` are offsets from it; `width`/`height` are the absolute extents of the points. Arrow labels are text elements with `containerId` set to the arrow id, listed in the arrow's `boundElements`.

**Groups:** elements sharing a string in `groupIds` move together.

## Minimal Valid Example

Two labeled services connected by a bound arrow:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [
    {
      "id": "web", "type": "rectangle", "x": 100, "y": 100, "width": 200, "height": 80,
      "angle": 0, "strokeColor": "#1971c2", "backgroundColor": "#a5d8ff",
      "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
      "opacity": 100, "groupIds": [], "frameId": null, "roundness": { "type": 3 },
      "seed": 1001, "version": 1, "versionNonce": 2001, "isDeleted": false,
      "boundElements": [{ "type": "text", "id": "web-label" }, { "type": "arrow", "id": "web-api" }],
      "updated": 1735689600000, "link": null, "locked": false
    },
    {
      "id": "web-label", "type": "text", "x": 160, "y": 127.5, "width": 80, "height": 25,
      "angle": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent",
      "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
      "opacity": 100, "groupIds": [], "frameId": null, "roundness": null,
      "seed": 1002, "version": 1, "versionNonce": 2002, "isDeleted": false,
      "boundElements": null, "updated": 1735689600000, "link": null, "locked": false,
      "text": "Web App", "originalText": "Web App", "fontSize": 20, "fontFamily": 1,
      "textAlign": "center", "verticalAlign": "middle", "containerId": "web", "lineHeight": 1.25
    },
    {
      "id": "api", "type": "rectangle", "x": 420, "y": 100, "width": 200, "height": 80,
      "angle": 0, "strokeColor": "#2f9e44", "backgroundColor": "#b2f2bb",
      "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
      "opacity": 100, "groupIds": [], "frameId": null, "roundness": { "type": 3 },
      "seed": 1003, "version": 1, "versionNonce": 2003, "isDeleted": false,
      "boundElements": [{ "type": "text", "id": "api-label" }, { "type": "arrow", "id": "web-api" }],
      "updated": 1735689600000, "link": null, "locked": false
    },
    {
      "id": "api-label", "type": "text", "x": 475, "y": 127.5, "width": 90, "height": 25,
      "angle": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent",
      "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
      "opacity": 100, "groupIds": [], "frameId": null, "roundness": null,
      "seed": 1004, "version": 1, "versionNonce": 2004, "isDeleted": false,
      "boundElements": null, "updated": 1735689600000, "link": null, "locked": false,
      "text": "REST API", "originalText": "REST API", "fontSize": 20, "fontFamily": 1,
      "textAlign": "center", "verticalAlign": "middle", "containerId": "api", "lineHeight": 1.25
    },
    {
      "id": "web-api", "type": "arrow", "x": 308, "y": 140, "width": 104, "height": 0,
      "angle": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent",
      "fillStyle": "solid", "strokeWidth": 2, "strokeStyle": "solid", "roughness": 1,
      "opacity": 100, "groupIds": [], "frameId": null, "roundness": { "type": 2 },
      "seed": 1005, "version": 1, "versionNonce": 2005, "isDeleted": false,
      "boundElements": null, "updated": 1735689600000, "link": null, "locked": false,
      "points": [[0, 0], [104, 0]], "lastCommittedPoint": null,
      "startBinding": { "elementId": "web", "focus": 0, "gap": 8 },
      "endBinding": { "elementId": "api", "focus": 0, "gap": 8 },
      "startArrowhead": null, "endArrowhead": "arrow"
    }
  ],
  "appState": { "viewBackgroundColor": "#ffffff", "gridSize": 20 },
  "files": {}
}
```

Arrow math: `web` right edge is `100 + 200 = 300`; plus gap 8 gives `x = 308`. `api` left edge is 420, minus gap 8 gives 412, so the end point is `412 - 308 = 104`. `y = 100 + 80 / 2 = 140` (vertical centers).

## Layout Rules

- **Grid:** snap every `x`, `y`, `width`, `height` to multiples of 20.
- **Node size:** 200 x 80 default; widen to fit `chars * fontSize * 0.55 + 40` for long labels. Keep same-tier nodes the same size.
- **Spacing:** 120 horizontal gap between columns (room for arrow labels), 100 vertical gap between rows. Column `c`, row `r`: `x = 100 + c * 320`, `y = 100 + r * 180`.
- **Direction:** one dominant flow, left-to-right for request paths, top-to-bottom for hierarchies or pipelines. Arrows connect edge midpoints and do not cross nodes; reorder rows to remove crossings.
- **Colors (stroke / background):** clients and UI `#1971c2` / `#a5d8ff`; services and compute `#2f9e44` / `#b2f2bb`; queues and events `#6741d9` / `#d0bfff`; databases and storage `#f08c00` / `#ffec99`; external third parties `#e03131` / `#ffc9c9`. Text and arrows `#1e1e1e`. Add a small legend if more than three colors are used.
- **Boundaries:** a rectangle with `strokeStyle: "dashed"`, `backgroundColor: "transparent"`, 40 px padding around its children, placed earlier in `elements`, with an unbound text label at its top-left.
- **Text:** at most ~4 words per node; put detail in a note, not inside the box.

## Validation

Save as `validate_excalidraw.py`, run `python validate_excalidraw.py diagram.excalidraw`:

```python
import json, sys

doc = json.load(open(sys.argv[1]))
assert doc.get("type") == "excalidraw", "top-level type must be 'excalidraw'"
els = [e for e in doc["elements"] if not e.get("isDeleted")]
by_id = {e["id"]: e for e in els}
errors = []
if len(by_id) != len(els):
    errors.append("duplicate element ids")

def lists(parent, child_id):
    return any(r["id"] == child_id for r in parent.get("boundElements") or [])

for e in els:
    for ref in e.get("boundElements") or []:
        child = by_id.get(ref["id"])
        if child is None:
            errors.append(f"{e['id']}: boundElements -> missing {ref['id']}")
        elif ref["type"] == "text" and child.get("containerId") != e["id"]:
            errors.append(f"{ref['id']}: containerId should be {e['id']}")
    if e["type"] == "text" and e.get("containerId"):
        parent = by_id.get(e["containerId"])
        if not parent or not lists(parent, e["id"]):
            errors.append(f"{e['id']}: container does not list this text in boundElements")
    if e["type"] in ("arrow", "line"):
        pts = e.get("points", [])
        if len(pts) < 2 or pts[0] != [0, 0]:
            errors.append(f"{e['id']}: points must start at [0, 0] and have >= 2 entries")
        for side in ("startBinding", "endBinding"):
            b = e.get(side)
            if b and not (b["elementId"] in by_id and lists(by_id[b["elementId"]], e["id"])):
                errors.append(f"{e['id']}: {side} target must list the arrow in boundElements")

print("\n".join(errors) or f"OK: {len(els)} elements")
sys.exit(1 if errors else 0)
```

Then open the file in Excalidraw: labels must move with their shapes, and arrows must stay attached when a shape is dragged.

## Common Pitfalls

- **One-sided bindings:** an arrow's `startBinding` without the arrow id in the shape's `boundElements` (or vice versa) renders, but the arrow detaches on drag.
- **Absolute `points`:** points are relative to the arrow's `x`, `y`; the first point is always `[0, 0]`.
- **Duplicate ids** when copying element templates; derive ids from names (`web`, `web-label`, `web-api`).
- **Labels as free text on top of shapes** instead of bound text: they do not move or wrap with the shape.
- **Boundary rectangles emitted last:** they cover and block clicks on the nodes inside.
- **Diagonal spaghetti:** if arrows cross, change row order or split into two diagrams instead of adding bends.
