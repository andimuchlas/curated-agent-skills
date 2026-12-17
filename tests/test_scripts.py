"""Smoke tests for every script shipped inside the skills.

Run: uv run --with pytest --with python-pptx --with pyyaml --with python-docx --with sympy pytest tests -q
"""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DECK = SKILLS / "presentation-design-suite/references"
DOCS = SKILLS / "document-master-suite/references"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(*args, **kw):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=300, **kw)


# ---------- repository validator ----------

def test_validate_passes():
    r = run(ROOT / "scripts/validate.py")
    assert r.returncode == 0, r.stdout + r.stderr


# ---------- presentation-design-suite ----------

BUILD = DECK / "building/deck-builder/scripts/build_deck.py"
QA = DECK / "quality/deck-qa/scripts/qa_deck.py"
OUTLINE = DECK / "building/deck-builder/templates/example-outline.yaml"


@pytest.mark.parametrize("theme", ["academic-clean", "editorial-bold", "mono-minimal"])
def test_build_deck_all_themes_strict(tmp_path, theme):
    out = tmp_path / f"{theme}.pptx"
    r = run(BUILD, OUTLINE, "-o", out, "--theme", theme, "--strict")
    assert r.returncode == 0, r.stdout + r.stderr
    from pptx import Presentation
    prs = Presentation(str(out))
    # cover + agenda + 5 dividers + 8 content + closing
    assert len(prs.slides) == 16
    q = run(QA, out)
    assert q.returncode == 0, q.stdout


def test_qa_flags_broken_deck(tmp_path):
    from pptx import Presentation
    from pptx.util import Inches, Pt
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    for i in range(1, 11):
        s = prs.slides.add_slide(prs.slide_layouts[6])
        title = s.shapes.add_textbox(Inches(0.6), Inches(0.5), Inches(10), Inches(1)).text_frame
        title.text = "Kesimpulan" if i in (8, 9) else f"Judul slide {i}"
        title.paragraphs[0].runs[0].font.size = Pt(32)
        shown = i if i < 7 else i - 2          # hand-typed numbers drift after slide 6
        num = s.shapes.add_textbox(Inches(12.5), Inches(6.9), Inches(0.5), Inches(0.4)).text_frame
        num.text = str(shown)
        body = s.shapes.add_textbox(Inches(0.6), Inches(2), Inches(12), Inches(4)).text_frame
        body.text = "teks kecil sekali yang tidak terbaca dari belakang ruangan " * 2
        body.paragraphs[0].runs[0].font.size = Pt(10)
    path = tmp_path / "broken.pptx"
    prs.save(str(path))
    q = run(QA, path)
    assert q.returncode == 1
    assert "no agenda" in q.stdout
    assert "slide number shows" in q.stdout
    assert "below 14 pt" in q.stdout
    assert "same title as previous slide" in q.stdout


def test_build_reports_missing_image(tmp_path):
    outline = tmp_path / "o.json"
    outline.write_text(json.dumps({
        "title": "T", "footer": "F",
        "sections": [{"title": "A", "slides": [{"type": "image", "title": "Img", "image": "nope.png"}]},
                     {"title": "B", "slides": [{"type": "bullets", "title": "B1", "bullets": ["x"]}]}],
    }))
    r = run(BUILD, outline, "-o", tmp_path / "o.pptx", "--strict")
    assert r.returncode == 1 and "image not found" in r.stdout


# ---------- document-master-suite: verify_refs (network mocked) ----------

VR = load(DOCS / "foundations/source-validation/scripts/verify_refs.py", "verify_refs")

BIB = r"""
@article{good, author = {LeCun, Yann and Bengio, Yoshua}, title = {Deep {L}earning}, year = {2015}, doi = {10.1038/nature14539}}
@article{badyear, author = "Yann LeCun", title = {Deep learning}, year = 2016, doi = {https://doi.org/10.1038/nature14539}}
@article{retracted, author = {Doe, J.}, title = {Old claim}, year = {1998}, doi = {10.1000/retracted}}
@article{missing, author = {Doe, J.}, title = {Nothing}, year = {2024}, doi = {10.1000/missing}}
@misc{nodoi, author = {Vaswani, Ashish}, title = {Attention is all you need}, year = {2017}}
"""

CROSSREF = {
    "10.1038/nature14539": {"title": ["Deep learning"], "author": [{"family": "LeCun"}],
                            "issued": {"date-parts": [[2015, 5, 27]]}, "container-title": ["Nature"], "type": "journal-article"},
    "10.1000/retracted": {"title": ["Old claim"], "author": [{"family": "Doe"}], "issued": {"date-parts": [[1998]]},
                          "container-title": ["J"], "type": "journal-article",
                          "updated-by": [{"type": "retraction", "DOI": "10.1000/notice"}]},
}


def fake_http(url, mailto=None):
    if "api.openalex.org" in url:
        return {"is_retracted": "retracted" in url, "primary_location": {"source": {"display_name": "Venue"}}}
    if "query.bibliographic" in url:
        return {"message": {"items": [{"DOI": "10.48550/arxiv.1706.03762", "title": ["Attention Is All You Need"],
                                       "issued": {"date-parts": [[2017]]}, "type": "posted-content"}]}}
    for doi, msg in CROSSREF.items():
        if url.endswith(doi.replace("/", "%2F")) or url.endswith(doi):
            return {"message": msg}
    return None


def test_parse_bib_handles_braces_quotes_and_bare_values():
    entries = {e["key"]: e for e in VR.parse_bib(BIB)}
    assert entries["good"]["title"] == "Deep {L}earning"
    assert entries["badyear"]["year"] == "2016"
    assert entries["badyear"]["author"] == "Yann LeCun"
    assert "doi" not in entries["nodoi"]


def test_verify_statuses(monkeypatch):
    monkeypatch.setattr(VR, "http_json", fake_http)
    got = {e["key"]: VR.check(e, None)["status"] for e in VR.parse_bib(BIB)}
    assert got == {"good": "OK", "badyear": "MISMATCH", "retracted": "RETRACTED",
                   "missing": "NOT_FOUND", "nodoi": "CANDIDATE"}


# ---------- document-master-suite: formula check ----------

CHECK = DOCS / "research/formula-verification/scripts/check_identity.py"


@pytest.mark.parametrize("lhs,rhs,extra,code", [
    ("sin(x)**2 + cos(x)**2", "1", [], 0),
    ("(1+r/n)**(n*t)", "exp(r*t)", [], 1),
    ("sqrt(x**2)", "x", ["--low", "-10"], 1),
])
def test_check_identity(lhs, rhs, extra, code):
    r = run(CHECK, lhs, rhs, *extra)
    assert r.returncode == code, r.stdout + r.stderr


# ---------- document-master-suite: report templates and docx post-processing ----------

@pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc not installed")
@pytest.mark.parametrize("template", ["reports/executive-report/templates/executive-report.md",
                                      "reports/detailed-report/templates/detailed-report.md"])
def test_report_templates_convert_and_restyle(tmp_path, template):
    src = DOCS / template
    out = tmp_path / "report.docx"
    r = subprocess.run(["pandoc", str(src), "-o", str(out)], capture_output=True, text=True, cwd=src.parent, timeout=300)
    assert r.returncode == 0, r.stderr
    styled = tmp_path / "styled.docx"
    r = run(DOCS / "production/document-production/scripts/docx_booktabs.py", out, styled, "--font", "Arial")
    assert r.returncode == 0, r.stdout + r.stderr
    from docx import Document
    doc = Document(str(styled))
    assert doc.paragraphs, "empty document"
    xml = doc.element.xml
    assert "w:asciiTheme" not in xml


@pytest.mark.skipif(not shutil.which("pandoc"), reason="pandoc not installed")
def test_latex_template_parses_with_pandoc(tmp_path):
    tpl = DOCS / "research/academic-manuscript/templates"
    r = subprocess.run(["pandoc", "article.tex", "-o", str(tmp_path / "a.docx")], capture_output=True, text=True,
                       cwd=tpl, timeout=300)
    assert r.returncode == 0, r.stderr


def test_image_pair_aligns_images(tmp_path):
    from PIL import Image as PILImage
    for name, size in (("a.png", (1600, 900)), ("b.png", (1600, 1000))):
        PILImage.new("RGB", size, "white").save(tmp_path / name)
    outline = tmp_path / "pair.json"
    outline.write_text(json.dumps({
        "title": "T", "footer": "F", "agenda": False,
        "sections": [{"title": "A", "slides": [{"type": "image-pair", "title": "Before and after",
                      "images": [{"image": "a.png", "label": "Before", "caption": "c1"},
                                 {"image": "b.png", "label": "After", "caption": "c2"}]}]}],
    }))
    out = tmp_path / "pair.pptx"
    r = run(BUILD, outline, "-o", out, "--strict")
    assert r.returncode == 0, r.stdout + r.stderr
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    slide = [s for s in Presentation(str(out)).slides if any(sh.shape_type == MSO_SHAPE_TYPE.PICTURE for sh in s.shapes)][0]
    pics = [sh for sh in slide.shapes if sh.shape_type == MSO_SHAPE_TYPE.PICTURE]
    assert len(pics) == 2 and pics[0].top == pics[1].top and pics[0].height == pics[1].height
