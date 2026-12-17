#!/usr/bin/env python3
"""Build a clean, consistent 16:9 .pptx from a YAML/JSON outline.

Usage:
  uv run --with python-pptx --with pyyaml python build_deck.py deck.yaml -o deck.pptx [--theme editorial-bold] [--strict]

Generates: title slide, agenda (daftar isi), a divider per section with agenda progress, content slides,
closing slide. Slide numbers, section numbers, and agenda are computed, never typed by hand.
Slide types: bullets, numbered, two-column, image, image-pair, chart, table, key-number, comparison.
See ../SKILL.md for the outline format. Prints fit warnings; --strict makes them errors (exit 1).
"""
import argparse
import json
import math
import os
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.parts.image import Image
from pptx.util import Emu, Inches, Pt
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
THEMES = os.path.join(HERE, "..", "themes")
W, H = 13.333, 7.5            # slide size in inches (16:9)
M = 0.6                       # outer margin
NO_GRID_TABLE_STYLE = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"   # built-in "No Style, No Grid"
WARNINGS = []


# ---------- loading ----------

def load_outline(path):
    text = open(path, encoding="utf-8").read()
    if path.endswith((".yaml", ".yml")):
        import yaml
        return yaml.safe_load(text)
    return json.loads(text)


def load_theme(name_or_path):
    path = name_or_path if name_or_path.endswith(".json") else os.path.join(THEMES, f"{name_or_path}.json")
    theme = json.load(open(path, encoding="utf-8"))
    theme["rgb"] = {k: RGBColor.from_string(v) for k, v in theme["colors"].items()}
    return theme


# ---------- primitives ----------

def rect(slide, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def estimate_lines(text, width_in, size_pt, char_w=0.52):
    if str(text).isupper():
        char_w = 0.66  # capitals are wider than mixed case
    per_line = max(1, int(width_in * 72 / (size_pt * char_w)))
    return sum(max(1, math.ceil(len(part) / per_line)) for part in str(text).split("\n"))


def fit_size(paragraphs, width_in, height_in, start, minimum, where, spacing=1.25, gap_pt=6, upper=False):
    """Largest font size (pt) at which the paragraphs fit the box, by a conservative estimate."""
    size = start
    if upper:
        paragraphs = [str(p).upper() for p in paragraphs]
    while size >= minimum:
        lines = sum(estimate_lines(p, width_in, size) for p in paragraphs)
        needed = (lines * size * spacing + len(paragraphs) * gap_pt) / 72
        if needed <= height_in:
            return size
        size -= 1
    WARNINGS.append(f"{where}: text likely overflows even at {minimum} pt; split the slide or cut text")
    return minimum


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.vertical_anchor = anchor
    for side in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, side, 0)
    return tf


def style_run(run, theme, size, color="text", bold=False, font="body", italic=False):
    f = run.font
    f.name = theme["fonts"][font]
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = theme["rgb"][color]


def add_para(tf, text, theme, size, color="text", bold=False, font="body", align=PP_ALIGN.LEFT,
             space_after=6, first=False, line_spacing=1.15):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    style_run(p.add_run(), theme, size, color, bold, font)
    p.runs[0].text = str(text)
    return p


def set_bullet(p, theme, level=0, char="•"):
    pPr = p._p.get_or_add_pPr()
    indent = Inches(0.28)
    pPr.set("marL", str(int(indent * (level + 1))))
    pPr.set("indent", str(-int(indent)))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buNone"):
        for el in pPr.findall(qn(tag)):
            pPr.remove(el)
    clr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:srgbClr")).set("val", theme["colors"]["accent"])
    etree.SubElement(pPr, qn("a:buFont")).set("typeface", "Arial")
    etree.SubElement(pPr, qn("a:buChar")).set("char", char if level == 0 else "–")


def bullets(slide, items, theme, x, y, w, h, where, start=None):
    flat = []
    for item in items:
        if isinstance(item, list):
            flat.extend((1, str(s)) for s in item)
        else:
            flat.append((0, str(item)))
    if len([f for f in flat if f[0] == 0]) > 6:
        WARNINGS.append(f"{where}: {len(flat)} bullets; keep to 6 or fewer per slide")
    t = theme["type"]
    size = fit_size([s for _, s in flat], w - 0.4, h, start or t.get("body_max", t["body"]), t["body_min"], where)
    tf = textbox(slide, x, y, w, h)
    for i, (level, text) in enumerate(flat):
        p = add_para(tf, text, theme, size - 2 * level, first=(i == 0), space_after=size * 0.5)
        set_bullet(p, theme, level)
    return size


def picture_fit(slide, path, x, y, w, h, crop=False, valign="middle"):
    """Place an image in a box; returns the placed (width, height) in inches."""
    if not os.path.exists(path):
        WARNINGS.append(f"image not found: {path}")
        rect(slide, x, y, w, h, RGBColor(0xEE, 0xEE, 0xEE))
        return w, h
    px_w, px_h = Image.from_file(path).size
    if crop:  # fill the box and crop the overflow (editorial photos)
        pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
        box_ratio, img_ratio = w / h, px_w / px_h
        if img_ratio > box_ratio:
            c = (1 - box_ratio / img_ratio) / 2
            pic.crop_left = pic.crop_right = c
        else:
            c = (1 - img_ratio / box_ratio) / 2
            pic.crop_top = pic.crop_bottom = c
        dpi = px_w * (1 - 2 * pic.crop_left) / w
        dw, dh = w, h
    else:     # fit inside the box, keep aspect ratio, center
        scale = min(w / px_w, h / px_h)
        dw, dh = px_w * scale, px_h * scale
        dy = 0 if valign == "top" else (h - dh) / 2
        slide.shapes.add_picture(path, Inches(x + (w - dw) / 2), Inches(y + dy), Inches(dw), Inches(dh))
        dpi = px_w / dw
    if dpi < 120:
        WARNINGS.append(f"{os.path.basename(path)}: only ~{int(dpi)} px per inch at this size; use a higher-resolution image")
    return dw, dh


# ---------- chrome (repeated elements) ----------

class Deck:
    def __init__(self, outline, theme):
        self.o, self.t = outline, theme
        template = outline.get("template")
        if template:  # organization template: keep its masters, fonts, logo; it should contain no slides
            self.prs = Presentation(template)
            if len(self.prs.slides):
                WARNINGS.append(f"template has {len(self.prs.slides)} existing slide(s); they stay at the start of the deck")
            if abs(self.prs.slide_width / self.prs.slide_height - 16 / 9) > 0.01:
                WARNINGS.append("template is not 16:9; layouts assume 13.33 x 7.5 in")
            layouts = list(self.prs.slide_layouts)
            self.blank = next((l for l in layouts if "blank" in l.name.lower()), layouts[-1])
        else:
            self.prs = Presentation()
            self.prs.slide_width, self.prs.slide_height = Inches(W), Inches(H)
            self.blank = self.prs.slide_layouts[6]
        self.sections = [s["title"] for s in outline.get("sections", [])]
        self.current_section = 0

    @property
    def number(self):
        return len(self.prs.slides)

    def new_slide(self, notes=None):
        slide = self.prs.slides.add_slide(self.blank)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = self.t["rgb"]["background"]
        if notes:
            slide.notes_slide.notes_text_frame.text = str(notes)
        return slide

    def heading_text(self, text):
        return str(text).upper() if self.t.get("heading_case") == "upper" else str(text)

    def chrome(self, slide, title, kicker=None):
        """Header, accent marks, footer label and slide number for a content slide."""
        t, ty = self.t, self.t["type"]
        if t.get("top_band"):
            rect(slide, 0, 0, W, 0.12, t["rgb"]["accent_light"])
        if t.get("section_badge") and self.current_section:
            badge = rect(slide, W - 1.25, -0.55, 1.8, 1.8, t["rgb"]["accent"], MSO_SHAPE.OVAL)
            tf = badge.text_frame
            tf.margin_left, tf.margin_bottom = Inches(0), Inches(0.25)
            tf.vertical_anchor = MSO_ANCHOR.BOTTOM
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            style_run(p.add_run(), t, 24, "background", True, "heading")
            p.runs[0].text = f"{self.current_section:02d}"
        y = 0.45
        if kicker:
            tf = textbox(slide, M, y, W - 2 * M - 1.4, 0.35)
            add_para(tf, kicker, t, ty["kicker"], "accent", True, first=True)
            y += 0.4
        upper = self.t.get("heading_case") == "upper"
        size = fit_size([title], W - 2 * M - 1.4, 1.1, ty["title"], ty["title_min"], f"slide {self.number} title", upper=upper)
        tf = textbox(slide, M, y, W - 2 * M - 1.4, 1.1, MSO_ANCHOR.TOP)
        add_para(tf, self.heading_text(title), t, size, "heading", True, "heading", first=True, line_spacing=0.95)
        lines = estimate_lines(self.heading_text(title), W - 2 * M - 1.4, size)
        body_top = y + lines * size * 1.05 / 72 + 0.35
        if t.get("title_rule"):
            rect(slide, M, body_top - 0.2, 0.9, 0.06, t["rgb"]["accent"])
        self.footer(slide)
        return max(body_top, 1.7)

    def footer(self, slide):
        t = self.t
        label = self.o.get("footer", "")
        tf = textbox(slide, M, H - 0.6, W - 2 * M - 0.9, 0.35, MSO_ANCHOR.MIDDLE)
        add_para(tf, label.upper(), t, t["type"]["footer"], "muted", True, first=True, align=PP_ALIGN.RIGHT)
        rect(slide, W - M - 0.7, H - 0.62, 0.05, 0.4, t["rgb"]["accent"])
        tf = textbox(slide, W - M - 0.55, H - 0.6, 0.55, 0.35, MSO_ANCHOR.MIDDLE)
        add_para(tf, str(self.number), t, t["type"]["footer"] + 2, "text", True, first=True, align=PP_ALIGN.RIGHT)

    def source_line(self, slide, source):
        if source:
            tf = textbox(slide, M, H - 1.0, W - 2 * M - 1.2, 0.35, MSO_ANCHOR.BOTTOM)
            add_para(tf, source, self.t, self.t["type"]["caption"], "muted", first=True)

    # ---------- fixed slides ----------

    def title_slide(self):
        o, t, ty = self.o, self.t, self.t["type"]
        s = self.new_slide(o.get("title_notes"))
        if o.get("cover_image"):
            picture_fit(s, o["cover_image"], W * 0.55, 0, W * 0.45, H, crop=True)
            text_w = W * 0.55 - 2 * M
        else:
            rect(s, W * 0.62, 0, W * 0.38, H, t["rgb"]["accent_light"])
            text_w = W * 0.62 - 2 * M
        rect(s, M, 1.2, 0.12, 0.9, t["rgb"]["accent"])
        size = fit_size([o["title"]], text_w, 2.6, ty["cover"], ty["title"], "cover title")
        tf = textbox(s, M + 0.35, 1.1, text_w - 0.35, 2.8)
        add_para(tf, self.heading_text(o["title"]), t, size, "heading", True, "heading", first=True, line_spacing=0.95)
        if o.get("subtitle"):
            add_para(tf, o["subtitle"], t, ty["body"], "muted", space_after=0)
        tf = textbox(s, M + 0.35, H - 2.2, text_w - 0.35, 1.5, MSO_ANCHOR.BOTTOM)
        first = True
        for key, color, bold in (("author", "text", True), ("affiliation", "muted", False), ("date", "muted", False)):
            if o.get(key):
                add_para(tf, o[key], t, ty["body"] - 2, color, bold, first=first, space_after=2)
                first = False

    def agenda_slide(self):
        t, ty = self.t, self.t["type"]
        s = self.new_slide()
        top = self.chrome(s, self.o.get("agenda_title", "Daftar Isi"))
        n = len(self.sections)
        cols = 1 if n <= 5 else 2
        per_col = math.ceil(n / cols)
        col_w = (W - 2 * M) / cols
        row_h = min(0.95, (H - top - 1.0) / per_col)
        for i, name in enumerate(self.sections):
            c, r = divmod(i, per_col)
            x, y = M + c * col_w, top + r * row_h
            tf = textbox(s, x, y, 1.0, row_h, MSO_ANCHOR.MIDDLE)
            add_para(tf, f"{i + 1:02d}", t, ty["agenda_number"], "accent", True, "heading", first=True)
            tf = textbox(s, x + 1.05, y, col_w - 1.3, row_h, MSO_ANCHOR.MIDDLE)
            add_para(tf, name, t, ty["body"] + 2, "text", True, first=True)
            rect(s, x + 1.05, y + row_h - 0.06, col_w - 1.4, 0.015, t["rgb"]["rule"])

    def divider_slide(self, idx, section):
        t, ty = self.t, self.t["type"]
        s = self.new_slide(section.get("notes"))
        rect(s, 0, 0, W * 0.5, H, t["rgb"]["accent"])
        tf = textbox(s, M, 1.4, W * 0.5 - 2 * M, 2.2, MSO_ANCHOR.BOTTOM)
        add_para(tf, f"{idx:02d}", t, ty["divider_number"], "background", True, "heading", first=True, line_spacing=0.9)
        size = fit_size([section["title"]], W * 0.5 - 2 * M, 2.0, ty["title"] + 4, ty["title_min"], f"divider {idx}")
        tf = textbox(s, M, 3.75, W * 0.5 - 2 * M, 2.2)
        add_para(tf, self.heading_text(section["title"]), t, size, "background", True, "heading", first=True, line_spacing=0.95)
        if section.get("subtitle"):
            add_para(tf, section["subtitle"], t, ty["body"] - 2, "background")
        # agenda progress on the right: current section highlighted
        x, y0 = W * 0.5 + 0.8, 1.2
        row = min(0.7, (H - 2.4) / max(1, len(self.sections)))
        for i, name in enumerate(self.sections, 1):
            cur = i == idx
            tf = textbox(s, x, y0 + (i - 1) * row, W * 0.5 - 1.6, row, MSO_ANCHOR.MIDDLE)
            p = add_para(tf, f"{i:02d}   {name}", t, ty["body"] - 2 if not cur else ty["body"],
                         "accent" if cur else "muted", cur, first=True)
        self.footer(s)

    def closing_slide(self):
        c = self.o.get("closing") or {"title": "Terima Kasih"}
        t, ty = self.t, self.t["type"]
        s = self.new_slide(c.get("notes"))
        rect(s, 0, 0, W, H, t["rgb"]["accent"])
        rect(s, M, H / 2 - 1.15, 0.12, 0.9, t["rgb"]["background"])
        tf = textbox(s, M + 0.4, H / 2 - 1.5, W - 2 * M, 1.6, MSO_ANCHOR.MIDDLE)
        add_para(tf, self.heading_text(c["title"]), t, ty["cover"], "background", True, "heading", first=True)
        if c.get("subtitle"):
            tf = textbox(s, M + 0.4, H / 2 + 0.3, W - 2 * M, 1.5)
            for i, line in enumerate(str(c["subtitle"]).split("\n")):
                add_para(tf, line, t, ty["body"], "background", first=(i == 0), space_after=2)

    # ---------- content slides ----------

    def content(self, spec):
        kind = spec.get("type", "bullets")
        s = self.new_slide(spec.get("notes"))
        where = f"slide {self.number} ({kind}: {spec.get('title', '')[:30]})"
        top = self.chrome(s, spec.get("title", ""), spec.get("kicker"))
        bottom = H - (1.15 if spec.get("source") else 0.85)
        box_h = bottom - top
        getattr(self, "c_" + kind.replace("-", "_"))(s, spec, top, box_h, where)
        self.source_line(s, spec.get("source"))

    def c_bullets(self, s, spec, top, box_h, where):
        if spec.get("image"):
            bullets(s, spec["bullets"], self.t, M, top, W * 0.5 - M, box_h, where)
            picture_fit(s, spec["image"], W * 0.55, top, W * 0.45 - M, box_h, crop=spec.get("crop", True))
        else:
            bullets(s, spec["bullets"], self.t, M, top, W - 2 * M, box_h, where)

    def c_numbered(self, s, spec, top, box_h, where):
        t, ty = self.t, self.t["type"]
        items = spec["items"]
        if len(items) > 5:
            WARNINGS.append(f"{where}: {len(items)} numbered items; keep to 5 or fewer")
        row = box_h / len(items)
        texts = [f"{i.get('title', '')} {i.get('text', '')}" for i in items]
        size = min(fit_size([x], W - 2 * M - 1.4, row - 0.15, ty["body"], ty["body_min"], where) for x in texts)
        for n, item in enumerate(items):
            y = top + n * row
            tf = textbox(s, M, y, 1.1, row, MSO_ANCHOR.MIDDLE)
            add_para(tf, f"{n + 1:02d}.", t, ty["agenda_number"], "accent", True, "heading", first=True)
            tf = textbox(s, M + 1.25, y + 0.05, W - 2 * M - 1.25, row - 0.1, MSO_ANCHOR.MIDDLE)
            if item.get("title"):
                add_para(tf, item["title"], t, size, "text", True, first=True, space_after=2)
            if item.get("text"):
                add_para(tf, item["text"], t, size - 1, "text", first=not item.get("title"), space_after=0)
            if n < len(items) - 1:
                rect(s, M + 1.25, y + row - 0.01, W - 2 * M - 1.25, 0.015, t["rgb"]["rule"])

    def c_two_column(self, s, spec, top, box_h, where):
        t, ty = self.t, self.t["type"]
        col_w = (W - 2 * M - 0.6) / 2
        for i, side in enumerate(("left", "right")):
            col = spec[side]
            x = M + i * (col_w + 0.6)
            y = top
            if col.get("heading"):
                tf = textbox(s, x, y, col_w, 0.5)
                add_para(tf, col["heading"], t, ty["body"] + 2, "accent", True, first=True)
                y += 0.6
            bullets(s, col.get("bullets", []), t, x, y, col_w, box_h - (y - top), f"{where} {side}")

    def c_comparison(self, s, spec, top, box_h, where):
        """Before/after or option A/B: two panels, the second highlighted."""
        t, ty = self.t, self.t["type"]
        col_w = (W - 2 * M - 0.5) / 2
        for i, side in enumerate(("left", "right")):
            col = spec[side]
            x = M + i * (col_w + 0.5)
            rect(s, x, top, col_w, 0.08, t["rgb"]["accent"] if i else t["rgb"]["rule"])
            tf = textbox(s, x, top + 0.2, col_w, 0.5)
            add_para(tf, col["heading"], t, ty["body"] + 2, "accent" if i else "muted", True, first=True)
            bullets(s, col.get("bullets", []), t, x, top + 0.85, col_w, box_h - 0.85, f"{where} {side}")

    def c_image(self, s, spec, top, box_h, where):
        cap_h = 0.6 if spec.get("caption") else 0
        picture_fit(s, spec["image"], M, top, W - 2 * M, box_h - cap_h)
        if spec.get("caption"):
            tf = textbox(s, M, top + box_h - cap_h + 0.1, W - 2 * M, cap_h)
            add_para(tf, spec["caption"], self.t, self.t["type"]["caption"], "muted", first=True, align=PP_ALIGN.CENTER)

    def c_image_pair(self, s, spec, top, box_h, where):
        """Two images side by side (before/after, A vs B), each with an optional caption."""
        pair = spec.get("images", [])
        if len(pair) != 2:
            WARNINGS.append(f"{where}: image-pair needs exactly 2 images, got {len(pair)}")
            return
        gap = 0.4
        col_w = (W - 2 * M - gap) / 2
        cap_h = 0.6 if any(p.get("caption") for p in pair) else 0
        lab_h = 0.5 if any(p.get("label") for p in pair) else 0
        avail_h = box_h - cap_h - lab_h
        # one shared height so both images line up; limited by the narrower aspect ratio
        sizes = [Image.from_file(p["image"]).size if os.path.exists(p["image"]) else (4, 3) for p in pair]
        img_h = min(avail_h, *(col_w * ph / pw for pw, ph in sizes))
        y0 = top + lab_h + (avail_h - img_h) / 2
        for i, item in enumerate(pair):
            x = M + i * (col_w + gap)
            if item.get("label"):
                tf = textbox(s, x, y0 - lab_h, col_w, 0.45)
                add_para(tf, item["label"], self.t, self.t["type"]["body_min"], "accent" if i else "muted", True, first=True)
            picture_fit(s, item["image"], x, y0, col_w, img_h, valign="top")
            if item.get("caption"):
                tf = textbox(s, x, y0 + img_h + 0.1, col_w, cap_h)
                add_para(tf, item["caption"], self.t, self.t["type"]["caption"], "muted", first=True, align=PP_ALIGN.CENTER)

    def c_key_number(self, s, spec, top, box_h, where):
        t, ty = self.t, self.t["type"]
        stats = spec.get("stats") or [{"value": spec["value"], "label": spec.get("label", "")}]
        col_w = (W - 2 * M) / len(stats)
        for i, st in enumerate(stats):
            x = M + i * col_w
            tf = textbox(s, x, top + 0.3, col_w - 0.4, 1.6, MSO_ANCHOR.BOTTOM)
            add_para(tf, st["value"], t, ty["key_number"], "accent", True, "heading", first=True)
            tf = textbox(s, x, top + 2.05, col_w - 0.4, 1.4)
            add_para(tf, st.get("label", ""), t, ty["body"], "text", first=True)
        if spec.get("context"):
            tf = textbox(s, M, top + 3.6, W - 2 * M, box_h - 3.6)
            add_para(tf, spec["context"], t, ty["body"] - 2, "muted", first=True)

    def c_table(self, s, spec, top, box_h, where):
        t, ty = self.t, self.t["type"]
        cols, rows = spec["columns"], spec["rows"]
        if len(rows) > 8 or len(cols) > 6:
            WARNINGS.append(f"{where}: table {len(rows)}x{len(cols)}; show at most ~8 rows x 6 columns, move the rest to an appendix")
        size = max(ty["table_min"], min(ty["body"] - 2, int((box_h * 72) / ((len(rows) + 1) * 1.9))))
        row_h = size * 1.9 / 72
        shape = s.shapes.add_table(len(rows) + 1, len(cols), Inches(M), Inches(top), Inches(W - 2 * M),
                                   Inches(row_h * (len(rows) + 1)))
        tbl = shape.table
        tbl.first_row, tbl.horz_banding = True, False
        lengths = [max(len(str(cols[c])), *(len(str(r[c])) for r in rows)) + 4 for c in range(len(cols))]
        for c, n in enumerate(lengths):
            tbl.columns[c].width = Emu(int(Inches(W - 2 * M) * n / sum(lengths)))
        shape._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = NO_GRID_TABLE_STYLE
        numeric = [all(_is_number(r[c]) for r in rows) for c in range(len(cols))]
        for r in range(len(rows) + 1):
            for c in range(len(cols)):
                cell = tbl.cell(r, c)
                cell.fill.background()
                cell.margin_left = cell.margin_right = Inches(0.08)
                value = cols[c] if r == 0 else rows[r - 1][c]
                p = cell.text_frame.paragraphs[0]
                p.alignment = PP_ALIGN.RIGHT if numeric[c] else PP_ALIGN.LEFT
                style_run(p.add_run(), t, size, "text", bold=(r == 0))
                p.runs[0].text = str(value)
                edges = {}
                if r == 0:
                    edges = {"lnT": 1.5, "lnB": 0.75}
                if r == len(rows):
                    edges["lnB"] = 1.5
                _cell_borders(cell, edges, t["colors"]["text"])

    def c_chart(self, s, spec, top, box_h, where):
        t, ty = self.t, self.t["type"]
        ch = spec["chart"]
        kinds = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED,
                 "line": XL_CHART_TYPE.LINE_MARKERS, "stacked": XL_CHART_TYPE.COLUMN_STACKED}
        data = CategoryChartData()
        data.categories = ch["categories"]
        for series in ch["series"]:
            data.add_series(series["name"], series["values"])
        chart_w = W - 2 * M if not spec.get("takeaway") else (W - 2 * M) * 0.68
        chart = s.shapes.add_chart(kinds[ch.get("kind", "column")], Inches(M), Inches(top),
                                   Inches(chart_w), Inches(box_h), data).chart
        chart.font.name, chart.font.size = t["fonts"]["body"], Pt(ty["caption"])
        chart.font.color.rgb = t["rgb"]["text"]
        chart.has_legend = len(ch["series"]) > 1
        if chart.has_legend:
            chart.legend.position, chart.legend.include_in_layout = XL_LEGEND_POSITION.TOP, False
        highlight = ch.get("highlight", ch["series"][0]["name"])
        palette = [t["rgb"]["muted"], t["rgb"]["rule"], t["rgb"]["text"]]
        for i, series in enumerate(chart.plots[0].series):
            color = t["rgb"]["accent"] if series.name == highlight else palette[i % len(palette)]
            if ch.get("kind") == "line":
                series.format.line.color.rgb = color
                series.format.line.width = Pt(2.5)
                series.smooth = False
            else:
                series.format.fill.solid()
                series.format.fill.fore_color.rgb = color
        if ch.get("kind", "column") != "line":
            chart.plots[0].gap_width = 60
        va = chart.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = t["rgb"]["rule"]
        va.format.line.fill.background()
        if ch.get("number_format"):
            va.tick_labels.number_format, va.tick_labels.number_format_is_linked = ch["number_format"], False
        for axis, key in ((va, "y_title"), (chart.category_axis, "x_title")):
            if ch.get(key):
                axis.has_title = True
                axis.axis_title.text_frame.text = ch[key]
                r = axis.axis_title.text_frame.paragraphs[0].runs[0]
                style_run(r, t, ty["caption"], "muted")
        if spec.get("takeaway"):
            x = M + chart_w + 0.4
            tf = textbox(s, x, top + 0.3, W - M - x, box_h - 0.3)
            add_para(tf, spec["takeaway"], t, ty["body"], "text", True, first=True)


def _is_number(v):
    try:
        float(str(v).replace(",", "").replace("%", "").replace("Rp", "").strip())
        return True
    except ValueError:
        return False


def _cell_borders(cell, edges, color_hex):
    """Booktabs-style rules: only the given edges get a line; all others are explicitly none."""
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        for el in tcPr.findall(qn(tag)):
            tcPr.remove(el)
    for i, tag in enumerate(("lnL", "lnR", "lnT", "lnB")):
        ln = etree.Element(qn(f"a:{tag}"))
        if tag in edges:
            ln.set("w", str(int(Pt(edges[tag]))))
            fill = etree.SubElement(ln, qn("a:solidFill"))
            etree.SubElement(fill, qn("a:srgbClr")).set("val", color_hex)
        else:
            ln.set("w", "0")
            etree.SubElement(ln, qn("a:noFill"))
        tcPr.insert(i, ln)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("outline", help="deck outline (.yaml/.yml/.json)")
    ap.add_argument("-o", "--output", default="deck.pptx")
    ap.add_argument("--theme", help="theme name in ../themes or path to a theme .json (overrides outline)")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any fit/quality warning")
    args = ap.parse_args()

    def resolve(spec):  # file paths are relative to the outline file
        for key in ("image", "cover_image", "template"):
            if spec.get(key) and not os.path.isabs(spec[key]):
                spec[key] = os.path.join(base, spec[key])
        for item in spec.get("images", []) or []:
            resolve(item)
        return spec

    outline = load_outline(args.outline)
    base = os.path.dirname(os.path.abspath(args.outline))
    theme = load_theme(args.theme or outline.get("theme", "academic-clean"))
    resolve(outline)
    deck = Deck(outline, theme)
    deck.title_slide()
    if outline.get("agenda", True) and len(deck.sections) >= 2:
        deck.agenda_slide()
    for idx, section in enumerate(outline.get("sections", []), 1):
        deck.current_section = idx
        if outline.get("dividers", True):
            deck.divider_slide(idx, section)
        for spec in section.get("slides", []):
            deck.content(resolve(spec))
    deck.current_section = 0
    if outline.get("closing", True) is not False:
        deck.closing_slide()

    deck.prs.save(args.output)
    print(f"Wrote {args.output}: {len(deck.prs.slides)} slides, theme '{theme['name']}'")
    for w in WARNINGS:
        print("WARNING:", w)
    return 1 if (args.strict and WARNINGS) else 0


if __name__ == "__main__":
    sys.exit(main())
