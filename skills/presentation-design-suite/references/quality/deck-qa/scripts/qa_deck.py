#!/usr/bin/env python3
"""Lint a .pptx for the problems that make decks look unprofessional, and optionally render it.

Usage:
  uv run --with python-pptx python qa_deck.py deck.pptx [--render out_dir] [--strict]

Checks (ERROR = must fix, WARN = review):
  - agenda / table of contents slide present near the start
  - slide numbers present, sequential, and matching the real position
  - embedded OLE objects (Excel tables pasted as objects render blank or as icons elsewhere)
  - text below 14 pt, too many words or bullets per slide
  - more than 3 font families, more than 2 saturated colors in text
  - shapes outside the slide, empty text boxes, pictures stretched or low resolution
  - missing titles, duplicate titles in a row, placeholder text left in ("lorem", "[...]", "TODO", "xxx")
--render writes PDF, one PNG per slide, and a contact sheet (needs LibreOffice, pdftoppm; ImageMagick
for the sheet). Look at every rendered page: the linter cannot see overlaps or overflow.
"""
import argparse
import colorsys
import os
import re
import shutil
import subprocess
import sys
from collections import Counter

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Emu

AGENDA_RE = re.compile(r"\b(agenda|daftar isi|outline|contents|table of contents|pokok bahasan|sistematika)\b", re.I)
PLACEHOLDER_RE = re.compile(r"lorem ipsum|\[\s*(isi|insert|todo|placeholder|tbd)[^\]]*\]|\bTODO\b|\bxxx\b|click to add", re.I)
MAX_WORDS, MAX_BULLETS, MIN_PT = 80, 7, 14


def iter_shapes(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from iter_shapes(sh.shapes)


def saturated(hex_rgb):
    r, g, b = (int(hex_rgb[i:i + 2], 16) / 255 for i in (0, 2, 4))
    _, light, sat = colorsys.rgb_to_hls(r, g, b)
    return sat > 0.25 and 0.15 < light < 0.9


def slide_texts(slide):
    out = []
    for sh in iter_shapes(slide.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip():
            out.append((sh, sh.text_frame.text.strip()))
    return out


def find_title(slide, texts, scale=1.0):
    if slide.shapes.title is not None and slide.shapes.title.text.strip():
        return slide.shapes.title.text.strip()
    best, best_size = None, 0
    for sh, text in texts:
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if r.font.size and r.font.size.pt > best_size and len(text) < 120 and not text.isdigit():
                    best, best_size = text, r.font.size.pt
    return best if best_size * scale >= 24 else None


def page_number_candidates(slide, sw, sh_):
    """Short numeric text boxes near an edge: likely hand-typed slide or section numbers."""
    nums = []
    for sh in iter_shapes(slide.shapes):
        if not sh.has_text_frame or sh.top is None:
            continue
        text = sh.text_frame.text.strip()
        if re.fullmatch(r"\d{1,3}", text):
            near_edge = sh.top > sh_ * 0.8 or sh.top + sh.height < sh_ * 0.22
            if near_edge:
                nums.append(int(text))
    return nums


def lint(path):
    prs = Presentation(path)
    sw, sh_ = prs.slide_width, prs.slide_height
    scale = 13.333 / (sw / 914400)   # sizes judged relative to a standard 13.33 in wide 16:9 slide
    issues, fonts, colors = [], Counter(), Counter()
    titles, numbered = [], []

    def add(level, idx, msg):
        issues.append((level, idx, msg))

    for idx, slide in enumerate(prs.slides, 1):
        texts = slide_texts(slide)
        words = sum(len(t.split()) for _, t in texts)
        title = find_title(slide, texts, scale)
        titles.append(title)
        if words > MAX_WORDS:
            add("WARN", idx, f"{words} words; aim for under {MAX_WORDS} (move detail to notes or an appendix)")
        if idx not in (1, len(prs.slides)) and not title and words > 0:
            add("WARN", idx, "no clear title (no text >= 24 pt)")

        small = []
        for shape in iter_shapes(slide.shapes):
            st = shape.shape_type
            if st in (MSO_SHAPE_TYPE.EMBEDDED_OLE_OBJECT, MSO_SHAPE_TYPE.LINKED_OLE_OBJECT):
                add("ERROR", idx, "embedded OLE object (e.g. pasted Excel); it may render blank. Rebuild as a native table or chart")
            if shape.left is not None and shape.width is not None:
                if (shape.left + shape.width > sw * 1.02 or shape.top + shape.height > sh_ * 1.02) and \
                        st not in (MSO_SHAPE_TYPE.AUTO_SHAPE, MSO_SHAPE_TYPE.FREEFORM, MSO_SHAPE_TYPE.GROUP, MSO_SHAPE_TYPE.PICTURE):
                    add("WARN", idx, f"'{shape.name}' extends beyond the slide edge")
            if st == MSO_SHAPE_TYPE.PICTURE:
                try:
                    px_w, px_h = shape.image.size
                    crop_w = 1 - shape.crop_left - shape.crop_right
                    crop_h = 1 - shape.crop_top - shape.crop_bottom
                    ratio_img = (px_w * crop_w) / max(1, px_h * crop_h)
                    ratio_box = shape.width / max(1, shape.height)
                    if abs(ratio_img / ratio_box - 1) > 0.05:
                        add("WARN", idx, f"picture '{shape.name}' is stretched ({ratio_img:.2f} vs {ratio_box:.2f} aspect)")
                    ppi = px_w * crop_w / (shape.width / 914400)
                    if ppi < 110:
                        add("WARN", idx, f"picture '{shape.name}' ~{int(ppi)} px/inch; may look blurry when projected")
                except Exception:
                    pass
            if shape.has_text_frame:
                text = shape.text_frame.text
                if PLACEHOLDER_RE.search(text):
                    add("ERROR", idx, f"placeholder text left in: '{text.strip()[:50]}'")
                bullets = [p for p in shape.text_frame.paragraphs if p.text.strip()]
                # footer chrome (label, slide number) in the bottom band is meta text, not content
                chrome = shape.top is not None and shape.top > sh_ * 0.88 and len(text.split()) <= 12
                if len(bullets) > MAX_BULLETS and len(text) > 200:
                    add("WARN", idx, f"{len(bullets)} paragraphs in one box; split or summarize")
                for p in shape.text_frame.paragraphs:
                    for r in p.runs:
                        if not r.text.strip():
                            continue
                        if r.font.name:
                            fonts[r.font.name.replace(" Bold", "").replace(" Light", "")] += 1
                        if r.font.size and r.font.size.pt * scale < MIN_PT and len(r.text.strip()) > 25 and not chrome:
                            small.append(r.font.size.pt * scale)
                        try:
                            if r.font.color and r.font.color.type is not None and r.font.color.rgb is not None:
                                colors[str(r.font.color.rgb)] += 1
                        except (AttributeError, TypeError):
                            pass
        if small:
            add("WARN", idx, f"{len(small)} text run(s) below {MIN_PT} pt (smallest {min(small):.0f} pt, normalized to a 13.33 in slide)")
        numbered.append(page_number_candidates(slide, sw, sh_))

    # agenda / table of contents
    n = len(prs.slides)
    agenda_at = [i for i, s in enumerate(prs.slides, 1)
                 if i <= 4 and any(AGENDA_RE.search(t) for _, t in slide_texts(s))]
    if n >= 8 and not agenda_at:
        add("ERROR", 0, "no agenda / daftar isi slide in the first 4 slides")

    # slide numbers: compare hand-typed numbers with real positions
    with_numbers = [(i, nums) for i, nums in enumerate(numbered, 1) if nums]
    if n >= 6 and len(with_numbers) < (n - 2) * 0.5:
        add("WARN", 0, "most slides have no visible slide number")
    offsets = Counter()
    for i, nums in with_numbers:
        for v in nums:
            offsets[v - i] += 1
    if offsets:
        offset = offsets.most_common(1)[0][0]
        for i, nums in with_numbers:
            if all(v - i != offset for v in nums):
                add("ERROR", i, f"slide number shows {nums} but position implies {i + offset}")
        seq = [min(nums, key=lambda v: abs(v - i - offset)) for i, nums in with_numbers]
        dupes = [v for v, c in Counter(seq).items() if c > 1]
        if dupes:
            add("ERROR", 0, f"duplicate slide/section numbers: {sorted(dupes)}")

    for i in range(1, n):
        if titles[i] and titles[i] == titles[i - 1]:
            add("WARN", i + 1, f"same title as previous slide ('{titles[i][:40]}'); use 'cont.' or merge, or say what differs")

    families = [f for f, _ in fonts.most_common()]
    if len(families) > 3:
        add("WARN", 0, f"{len(families)} font families ({', '.join(families[:6])}); use at most 2")
    accents = sorted({c for c in colors if saturated(c)})
    if len(accents) > 2:
        add("WARN", 0, f"{len(accents)} saturated text colors ({', '.join(accents[:6])}); use one accent")
    return prs, issues, families, accents


def render(path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    if not shutil.which("soffice"):
        print("render skipped: LibreOffice (soffice) not found")
        return
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out_dir, path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
    pdf = os.path.join(out_dir, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    print(f"PDF: {pdf}")
    if shutil.which("pdftoppm"):
        prefix = os.path.join(out_dir, "slide")
        subprocess.run(["pdftoppm", "-r", "60", "-png", pdf, prefix], check=True, timeout=600)
        pngs = sorted(f for f in os.listdir(out_dir) if f.startswith("slide") and f.endswith(".png"))
        print(f"{len(pngs)} slide images in {out_dir}")
        magick = shutil.which("magick") or shutil.which("montage")
        if magick and pngs:
            sheet = os.path.join(out_dir, "contact-sheet.png")
            cmd = ([magick, "montage"] if magick.endswith("magick") else [magick]) + \
                [os.path.join(out_dir, p) for p in pngs] + ["-tile", "4x", "-geometry", "+6+6", "-background", "#999999", sheet]
            subprocess.run(cmd, check=True, timeout=600)
            print(f"Contact sheet: {sheet}")
    print("Font substitution: fonts not installed on this machine render differently; check fc-list.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--render", metavar="DIR", help="render PDF, PNGs, and a contact sheet into DIR")
    ap.add_argument("--strict", action="store_true", help="exit 1 on warnings as well as errors")
    args = ap.parse_args()

    prs, issues, families, accents = lint(args.pptx)
    print(f"{os.path.basename(args.pptx)}: {len(prs.slides)} slides, "
          f"{prs.slide_width / 914400:.2f} x {prs.slide_height / 914400:.2f} in, "
          f"fonts: {', '.join(families) or '-'}, accent colors: {', '.join(accents) or '-'}")
    for level, idx, msg in sorted(issues, key=lambda x: (x[1], x[0])):
        where = f"slide {idx:>2}" if idx else "deck    "
        print(f"{level:<5} {where}  {msg}")
    errors = sum(1 for i in issues if i[0] == "ERROR")
    warns = len(issues) - errors
    print(f"\n{errors} error(s), {warns} warning(s)")
    if args.render:
        render(args.pptx, args.render)
    return 1 if errors or (args.strict and warns) else 0


if __name__ == "__main__":
    sys.exit(main())
