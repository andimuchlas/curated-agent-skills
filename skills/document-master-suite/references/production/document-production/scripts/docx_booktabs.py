#!/usr/bin/env python3
"""Make a .docx monochrome and sober: one font, black text, three-rule tables.

Works on a Pandoc output file or on a reference.docx (then every later
`pandoc --reference-doc` build inherits the styles, including table rules).

  uv run --with python-docx python docx_booktabs.py in.docx out.docx \
      --font "Times New Roman" --size 11

What it changes:
  - document defaults and every style: one font family (theme fonts removed),
    text color black, heading sizes kept
  - body size (Normal) set to --size pt
  - the "Table" style and every table: top and bottom rule, a thinner rule under
    the header row, no vertical or inner lines, no cell shading
"""
import argparse

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

THEME_ATTRS = ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme")
OUTER = 8   # eighths of a point: 1 pt top/bottom rule
MID = 4     # 0.5 pt rule under the header row


def set_fonts(rpr, font):
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in THEME_ATTRS:
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font)


def set_black(rpr):
    color = rpr.get_or_add_color()          # python-docx keeps schema order
    for attr in ("w:themeColor", "w:themeShade", "w:themeTint"):
        if color.get(qn(attr)) is not None:
            del color.attrib[qn(attr)]
    color.set(qn("w:val"), "000000")


def get_or_add(parent, tag):
    el = parent.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        parent.append(el)
    return el


# Elements that must come after tblBorders / tcBorders (OOXML schema order).
AFTER = {
    "w:tblBorders": ("w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook",
                     "w:tblCaption", "w:tblDescription"),
    "w:tcBorders": ("w:shd", "w:noWrap", "w:tcMar", "w:textDirection",
                    "w:tcFitText", "w:vAlign", "w:hideMark"),
}


def insert_ordered(parent, el):
    successors = {qn(t) for t in AFTER[el.tag.replace(
        "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}", "w:")]}
    for i, child in enumerate(parent):
        if child.tag in successors:
            parent.insert(i, el)
            return
    parent.append(el)


def borders(parent, tag, spec):
    """Replace parent/<tag> with borders from spec {side: size or None}."""
    old = parent.find(qn(tag))
    if old is not None:
        parent.remove(old)
    box = OxmlElement(tag)
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        if side not in spec:
            continue
        b = OxmlElement(f"w:{side}")
        size = spec[side]
        if size is None:
            b.set(qn("w:val"), "nil")
        else:
            b.set(qn("w:val"), "single")
            b.set(qn("w:sz"), str(size))
            b.set(qn("w:space"), "0")
            b.set(qn("w:color"), "000000")
        box.append(b)
    insert_ordered(parent, box)


TABLE_SPEC = {"top": OUTER, "left": None, "bottom": OUTER, "right": None,
              "insideH": None, "insideV": None}


def fix_styles(doc, font, size):
    styles_el = doc.styles.element
    defaults = styles_el.find(qn("w:docDefaults"))
    if defaults is not None:
        rpr_default = get_or_add(defaults, "w:rPrDefault")
        set_fonts(get_or_add(rpr_default, "w:rPr"), font)
    for style in styles_el.findall(qn("w:style")):
        rpr = style.get_or_add_rPr()
        set_fonts(rpr, font)
        if style.get(qn("w:type")) in ("paragraph", "character"):
            set_black(rpr)
        for shd in style.iter(qn("w:shd")):
            shd.getparent().remove(shd)
    doc.styles["Normal"].font.size = Pt(size)
    try:
        table_style = doc.styles["Table"]
    except KeyError:
        return
    tblpr = table_style.element.find(qn("w:tblPr"))
    if tblpr is None:
        tblpr = OxmlElement("w:tblPr")
        later = [c for c in table_style.element
                 if c.tag in {qn("w:trPr"), qn("w:tcPr"), qn("w:tblStylePr")}]
        if later:
            later[0].addprevious(tblpr)
        else:
            table_style.element.append(tblpr)
    borders(tblpr, "w:tblBorders", TABLE_SPEC)


def fix_tables(doc):
    for table in doc.tables:
        tblpr = table._tbl.tblPr
        borders(tblpr, "w:tblBorders", TABLE_SPEC)
        rows = table.rows
        header_rows = [r for r in rows if r._tr.trPr is not None
                       and r._tr.trPr.find(qn("w:tblHeader")) is not None]
        last_header = header_rows[-1] if header_rows else None
        for row in rows:
            for cell in row.cells:
                tcpr = cell._tc.get_or_add_tcPr()
                for shd in tcpr.findall(qn("w:shd")):
                    tcpr.remove(shd)
                spec = {"left": None, "right": None}
                if last_header is not None and row._tr is last_header._tr:
                    spec["bottom"] = MID
                borders(tcpr, "w:tcBorders", spec)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--font", default="Times New Roman")
    ap.add_argument("--size", type=float, default=11)
    args = ap.parse_args()
    doc = Document(args.src)
    fix_styles(doc, args.font, args.size)
    fix_tables(doc)
    doc.save(args.dst)
    print(f"wrote {args.dst}: font={args.font}, {len(doc.tables)} table(s) set to three rules")


if __name__ == "__main__":
    main()
