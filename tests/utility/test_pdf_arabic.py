"""Arabic PDF exports (15 Dec 2026): Struttura sheet/list, Struttura AR
sheet, Fauna, Pottery, UT sheet/list, UT analysis report, TMA sheet/list
and TMA labels.

Before: with the UI in Arabic these exports were English, or held Arabic
words drawn letter by letter, left to right, or as empty boxes. Now, when
``pdf_arabic.arabic_ready()`` (arabic-reshaper + python-bidi + a font with
Arabic glyphs), labels are Modern Standard Arabic and every value is shaped,
ordered right to left and wrapped before it is turned around. Without those
libraries each export is drawn exactly as before.

Also unit tests of ``modules/utility/pdf_arabic.py``.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if (_ROOT / "ext_libs").is_dir() and str(_ROOT / "ext_libs") not in sys.path:
    sys.path.append(str(_ROOT / "ext_libs"))

ARABIC = re.compile("[؀-ۿﭐ-﷿ﹰ-﻿]")
SITE = "موقع تل الحصن"
SHORT = "جدار حجري & <ملاط>"
AR_LONG = ("طبقة من التربة الطينية البنية الداكنة تحتوي على كسر فخارية وعظام حيوانية وفحم، "
           "تمتد على كامل مساحة المجس وتغطي الجدار الشمالي. يبلغ سمكها نحو ثلاثين سنتيمترا "
           "وتنحدر قليلا نحو الجنوب. عثر فيها على قطع من الفخار الروماني المتأخر وعملة برونزية "
           "متآكلة. تفسر على أنها طبقة ردم تكونت بعد هجر المبنى، وقد اختلطت بها مواد من الطبقات "
           "الأقدم نتيجة أعمال الحفر الحديثة. يجب التحقق من العلاقة مع الوحدة 12 & < 5 سم")


def _pa():
    try:
        from modules.utility import pdf_arabic
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    return pdf_arabic


def _arabic_or_skip():
    if not _pa().arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi / an Arabic font not available")


def _logical(visual_line):
    """A visual-order Arabic line back to logical order (for assertions)."""
    return unicodedata.normalize("NFKC", visual_line[::-1])


# --------------------------------------------------------------------------- pdf_arabic
def test_ar_text_leaves_latin_untouched():
    pa = _pa()
    assert pa.ar_text("Mur 12 & <b>") == "Mur 12 &amp; &lt;b&gt;"
    assert pa.ar_text("Mur 12 & <b>", escape=False) == "Mur 12 & <b>"
    assert pa.ar_text(None) == ""
    assert pa.ar_string("Page 1") == "Page 1"
    assert pa.ar_markup("<b>Site</b><br/>a &amp; b") == "<b>Site</b><br/>a &amp; b"


def test_ar_markup_keeps_tags_and_entities():
    _arabic_or_skip()
    pa = _pa()
    out = pa.ar_markup("<b>جدار &amp; ملاط</b><br/><font color='white'>نوع</font>")
    assert out.startswith("<b>") and "</b><br/><font color='white'>" in out and out.endswith("</font>")
    assert "&amp;" in out and "&amp;amp;" not in out
    runs = [r for r in re.split(r"<[^>]*>", out) if r]
    assert _logical(runs[0].replace("&amp;", "&")) == "جدار & ملاط" and _logical(runs[1]) == "نوع"


def test_ar_text_escapes_once_and_wraps_in_reading_order():
    _arabic_or_skip()
    pa = _pa()
    one = pa.ar_text(SHORT)
    assert "&amp;" in one and "&lt;" in one and "&amp;amp;" not in one and "<" not in one
    wrapped = pa.ar_text(AR_LONG, 200, 9)
    lines = wrapped.split("<br/>")
    assert len(lines) >= 4
    logical = [_logical(line) for line in lines]
    assert logical[0].startswith("طبقة من التربة")          # the beginning of the text on top
    assert "سم" in logical[-1] and "&amp;" in lines[-1]
    from reportlab.pdfbase.pdfmetrics import stringWidth
    assert all(stringWidth(_xml(line), pa.AR_FONT, 9) <= 200 for line in lines)
    # brackets around an Arabic word are mirrored: «(أ)» reads «(أ)», not «)أ(»
    visual = pa.ar_string("نوع (أ)")
    assert re.match(r"^\(.\) ", visual), visual


def _xml(text):
    from xml.sax.saxutils import unescape
    return unescape(text)


def test_arabic_ready_fallback(monkeypatch):
    pa = _pa()
    monkeypatch.setitem(pa._state, "libs", None)          # as if the libraries were missing
    assert pa.arabic_ready() is False
    assert pa.ar_text(SHORT) == "جدار حجري &amp; &lt;ملاط&gt;"
    assert pa.ar_string(SITE) == SITE
    assert pa.ar_markup("<b>%s</b>" % SITE) == "<b>%s</b>" % SITE


# --------------------------------------------------------------------------- builders
class _Conn:
    def logo_path(self):
        return {"logo": ""}

    def thumb_path(self):
        return {"thumb_path": ""}

    def thumb_resize(self):
        return {"thumb_resize": ""}


class _Rec:
    """A TMA record (every field the same value)."""

    def __init__(self, value):
        self._value = value

    def __getattr__(self, key):
        if key.startswith("__"):
            raise AttributeError(key)
        return self._value


class _Mat:
    def __init__(self, v):
        self.madi = v
        self.macl, self.macp, self.macd, self.cronologia_mac = v, v, SHORT, "I sec."
        self.macq, self.peso = "3", "12.5"


ST19 = [SITE, "ST", 1, SHORT, "نوع", "تعريف", AR_LONG, "تفسير", "1", "2", "3", "4", "القرن 15",
        "[['حجر']]", "[['آجر','3']]", "[['يقطع','%s','ST','2']]" % SITE, "[['الطول','م','2.5']]",
        "10.5 m", "11.2 m"]
ST19_EMPTY = [SITE, "None", 2] + ["None"] * 16
AR37 = ST19 + ["2026-12-14", "أحمد", "[['جيدة','الجدران']]", "12", AR_LONG, "[['قوس','نعم']]", "N",
               "مركبة", "3", "[['A','N']]", "مستطيل", "[['أساس','2']]", "لا", "عالية",
               "[['فخار','5']]", "عملة", "[['I','قبر']]", 7]
FAUNA = [["1", "5", SITE, "1", "A", "2", SITE, SITE, "2026-12-14", SITE, SITE, SITE, AR_LONG, "Si", SITE,
          SITE, "10", 2, SITE, SITE, "[['Bos', 'NR 3']]", "[['femur', 'GL', '200']]", SITE, SITE, 0,
          SITE, SITE, SITE, SITE, SITE, SITE, SITE, SITE, SITE, AR_LONG, SHORT],
         ["2"] + [""] * 16 + [0] + [""] * 6 + [0] + [""] * 11]
UT = [["مشروع " + SITE, "12", "a", SHORT, AR_LONG, SITE] + [SITE] * 35
      + [40, SITE, "GPS", 1.5, SITE, SITE, SITE, 1, SITE, SITE, SITE, 70.0, 30.0, "", "", "", ""],
      ["None"] * 41 + [None, "", "", None, "", "", "", 0, "", "", "", None, None, "", "", "", ""]]
POTTERY = [["1", "A1", SITE, "2", "Fabric", SHORT, "rim", "amph", "Dressel 1", "12", "yes", "10", SITE,
            "5YR", "7.5YR", "slip", "washed", "box 3", "Roman", "good", "none", "yes",
            "10", "8", "6", "30", "20", "5", "0.5", "1.2", "2026-12-14", "2026", AR_LONG, "yes", "no", "yes"]]

MODULES = ["pyarchinit_exp_Strutturasheet_pdf", "pyarchinit_exp_Struttura_AR_pdf",
           "pyarchinit_exp_Faunasheet_pdf", "pyarchinit_exp_POTTERYsheet_pdf",
           "pyarchinit_exp_UTsheet_pdf", "pyarchinit_exp_UT_analysis_pdf",
           "pyarchinit_exp_Tmasheet_pdf", "pyarchinit_tma_label_pdf"]


@pytest.fixture()
def home(tmp_path, monkeypatch):
    from PIL import Image
    for d in ("pyarchinit_DB_folder", "pyarchinit_PDF_folder"):
        (tmp_path / d).mkdir()
    for name in ("logo.jpg", "logo.png", "logo2.png"):
        Image.new("RGB", (40, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / name)
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    return tmp_path


def _module(name, monkeypatch):
    try:
        import importlib
        m = importlib.import_module("modules.utility." + name)
    except Exception as e:                          # noqa: BLE001 — fonts / qgis missing
        pytest.skip(f"{name} not importable here: {e}")
    if hasattr(m, "Connection"):
        monkeypatch.setattr(m, "Connection", _Conn)
    return m


def _build(job, home, monkeypatch, long_value=AR_LONG):
    """Run export *job* in Arabic; returns the PDFs it wrote."""
    from modules.utility.pdf_lang_builder import pdf_builder
    out = home / "out"
    out.mkdir(exist_ok=True)
    if job == "struttura":
        g = _module("pyarchinit_exp_Strutturasheet_pdf", monkeypatch).generate_struttura_pdf()
        g.PDF_path = str(out)
        g.build_index_Struttura_lang([ST19, ST19_EMPTY], SITE, "ar")
        g.build_Struttura_sheets_lang([ST19, ST19_EMPTY], "ar")
    elif job == "struttura_ar":
        g = _module("pyarchinit_exp_Struttura_AR_pdf", monkeypatch).generate_struttura_AR_pdf()
        g.PDF_path = str(out)
        g.build_Struttura_AR_sheets_lang([AR37, ST19_EMPTY + ["None"] * 17 + [8]], "ar")
    elif job == "fauna":
        g = _module("pyarchinit_exp_Faunasheet_pdf", monkeypatch).generate_fauna_pdf()
        g.HOME = str(home)
        pdf_builder(g, "build_Fauna_sheets", "ar")(FAUNA)
        out = home / "pyarchinit_PDF_folder"
    elif job == "pottery":
        g = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch).generate_POTTERY_pdf()
        g.PDF_path = str(out)
        pdf_builder(g, "build_POTTERY_sheets", "ar")(POTTERY)
    elif job == "ut":
        m = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
        monkeypatch.setattr(m.generate_pdf, "PDF_path", str(out))
        g = m.generate_pdf()
        g.build_UT_sheets(UT, lang="AR")
        g.build_UT_list(UT, lang="AR")
    elif job == "ut_analysis":
        m = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
        pot = {"total_score": 75.0, "interpretation": "تفسير " + SITE,
               "factor_contributions": {"site_proximity": {"score": 80, "weight": 0.3, "contribution": 24},
                                        "find_density": {"score": 60, "weight": 0.2, "contribution": 12}}}
        risk = {"total_score": 45.0, "recommendations": [AR_LONG],
                "factor_contributions": {"urban_development": {"score": 50, "weight": 0.5, "contribution": 25}}}
        m.generate_analysis_pdf(str(out / "ut_analysis.pdf"),
                                {"progetto": SITE, "nr_ut": "3", "comune": SITE, "provincia": "RM",
                                 "def_ut": AR_LONG}, pot, risk, lang="AR")
    elif job == "tma":
        m = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
        monkeypatch.setattr(m.generate_tma_pdf, "PDF_path", str(out))
        m.single_TMA_pdf([_Rec(SITE + " & 1"), [_Mat(SITE), _Mat(None)], ""], "ar")
        m.build_tma_list_pdf(str(out), [[SITE, "1", "2", "3", SITE, SITE, long_value, SITE, SHORT, "2", "10"],
                                        [SITE, "None", "", "4", "", "", "", "", "", "", ""]], "ar", 8, SITE, SHORT)
    elif job == "tma_labels":
        m = _module("pyarchinit_tma_label_pdf", monkeypatch)
        for style in ("standard", "minimal", "detailed", "qr_minimal"):
            m.TMALabelPDF(label_format="single_105x57", lang="ar").generate_labels(
                [_Rec(SITE), _Rec(None)], str(out / ("labels_%s.pdf" % style)), style)
    files = sorted(out.glob("*.pdf"))
    assert files, "no PDF written"
    for f in files:
        assert f.read_bytes().startswith(b"%PDF"), f.name
    return files


JOBS = ["struttura", "struttura_ar", "fauna", "pottery", "ut", "ut_analysis", "tma", "tma_labels"]
EXPECTED = {"struttura": {"structure_list_ar.pdf", "Bitaqa_Buniya.pdf"},
            "struttura_ar": {"Bitaqa_Buniya_AR.pdf"}, "fauna": {"fauna_bitaqa.pdf"},
            "pottery": {"Bitaqa_Fakhar.pdf"}, "ut": {"Bitaqa_UT.pdf", "UT_List.pdf"},
            "ut_analysis": {"ut_analysis.pdf"}}


def _ar_font_name():
    from reportlab.pdfbase import pdfmetrics
    return pdfmetrics.getFont(_pa().AR_FONT).face.name.decode() \
        if isinstance(pdfmetrics.getFont(_pa().AR_FONT).face.name, bytes) \
        else pdfmetrics.getFont(_pa().AR_FONT).face.name


def _pdftotext(path):
    return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout


def _pdffonts(path):
    return subprocess.run(["pdffonts", str(path)], capture_output=True, text=True).stdout


@pytest.mark.parametrize("job", JOBS)
def test_arabic_exports_draw_arabic(home, monkeypatch, job):
    _arabic_or_skip()
    files = _build(job, home, monkeypatch)
    if job in EXPECTED:
        assert EXPECTED[job] <= {f.name for f in files}
    font = _ar_font_name()
    for f in files:
        assert font.encode() in f.read_bytes(), f"{f.name}: no {font}"
    if not (shutil.which("pdftotext") and shutil.which("pdffonts")):
        return
    for f in files:
        assert font in _pdffonts(f), f.name
        text = _pdftotext(f)
        assert len(ARABIC.findall(text)) > 20, f"{f.name}: no Arabic letters"
        assert "&amp;" not in text and "&lt;" not in text, f"{f.name}: escaped twice"


def test_arabic_labels_in_reading_order(home, monkeypatch):
    """Sheet labels are Arabic words in logical order once read back."""
    _arabic_or_skip()
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext missing")
    want = {"struttura": "بطاقة البنية", "struttura_ar": "الموقع", "fauna": "الوحدة الطبقية",
            "pottery": "بطاقة الفخار", "ut": "الوحدة", "tma": "المواد الأثرية", "tma_labels": "الصندوق"}
    for job, word in want.items():
        files = _build(job, home, monkeypatch)
        text = unicodedata.normalize("NFKC", "\n".join(_pdftotext(f) for f in files))
        logical = "\n".join(line[::-1] for line in text.splitlines())
        assert word in logical or word in text, job
        shutil.rmtree(home / "out", ignore_errors=True)
        for f in (home / "pyarchinit_PDF_folder").glob("*.pdf"):
            f.unlink()


@pytest.mark.parametrize("job", JOBS)
def test_without_arabic_libraries_exports_as_before(home, monkeypatch, job):
    """``arabic_ready()`` False in every module: the old (non-Arabic font)
    drawing, still a valid PDF."""
    for name in MODULES:
        m = _module(name, monkeypatch)
        if hasattr(m, "arabic_ready"):
            monkeypatch.setattr(m, "arabic_ready", lambda: False)
    # (a 400-letter value in one cell of the old TMA list is taller than
    # the page: ReportLab LayoutError, as before in every language)
    files = _build(job, home, monkeypatch, long_value=SHORT)
    for f in files:
        assert b"DejaVuAr" not in f.read_bytes(), f.name
        if shutil.which("pdffonts"):
            assert "DejaVu" not in _pdffonts(f), f.name
