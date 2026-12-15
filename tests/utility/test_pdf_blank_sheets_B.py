"""Blank sheets («Scheda vuota») of the finds, A5 card, samples,
documentation, stone finds, pottery and TMA forms, and the page numbers in
the sheet's language (15 Dec 2026).

A blank sheet is the form's sheet with ONE record of empty values: the
same labels in the same language, no «None», «[]», «0», «-», no date, no
picture, and every page filled down to the bottom margin so that it can be
printed and filled in by hand. The file is the normal sheet's name with
«_vuota», «_blank»… (``blank_file_name``), never the filled sheet's.
"""
from __future__ import annotations

import ast
import builtins
import os
import re
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if (_ROOT / "ext_libs").is_dir() and str(_ROOT / "ext_libs") not in sys.path:
    sys.path.append(str(_ROOT / "ext_libs"))

LANGS = ["it", "en", "de", "fr", "es", "ca", "ro", "pt", "el", "ar", "pl"]


class _Conn:
    def logo_path(self):
        return {"logo": ""}

    def thumb_path(self):
        return {"thumb_path": ""}

    def thumb_resize(self):
        return {"thumb_resize": ""}


@pytest.fixture()
def home(tmp_path, monkeypatch):
    from PIL import Image
    (tmp_path / "pyarchinit_DB_folder").mkdir()
    (tmp_path / "pyarchinit_PDF_folder").mkdir()
    for name in ("logo.jpg", "logo.png", "logo2.png"):
        Image.new("RGB", (20, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / name)
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    return tmp_path


def _module(name, monkeypatch, home=None):
    try:
        import importlib
        m = importlib.import_module("modules.utility." + name)
    except Exception as e:                          # noqa: BLE001 — fonts / qgis missing
        pytest.skip(f"{name} not importable here: {e}")
    if hasattr(m, "Connection"):
        monkeypatch.setattr(m, "Connection", _Conn)
    if home is not None:                            # write into the test's PDF folder
        for obj in list(vars(m).values()):
            if isinstance(obj, type) and "PDF_path" in vars(obj):
                monkeypatch.setattr(obj, "PDF_path", str(home / "pyarchinit_PDF_folder"))
    return m


#: form → (module, blank builder(module, lang) → path, normal sheet name in Italian)
FORMS = {
    "finds": ("pyarchinit_exp_Findssheet_pdf",
              lambda m, lang: m.generate_reperti_pdf().build_Finds_sheets_blank(lang), "Scheda Reperti.pdf"),
    "a5": ("pyarchinit_exp_Inventario_A5_pdf",
           lambda m, lang: m.generate_inventario_pdf_a5().build_Inventario_a5_blank(lang), "scheda_Inventario_A5.pdf"),
    "samples": ("pyarchinit_exp_Campsheet_pdf",
                lambda m, lang: m.generate_campioni_pdf().build_Champ_sheets_blank(lang), "Scheda Campioni.pdf"),
    "documentation": ("pyarchinit_exp_Documentazionesheet_pdf",
                      lambda m, lang: m.generate_documentazione_pdf().build_Documentazione_sheets_blank(lang),
                      "Scheda Documentazione.pdf"),
    "stone": ("pyarchinit_exp_Invlapsheet_pdf",
              lambda m, lang: m.generate_reperti_pdf().build_Invlap_sheets_blank(lang), "scheda_reperti_lapidei.pdf"),
    "pottery": ("pyarchinit_exp_POTTERYsheet_pdf",
                lambda m, lang: m.generate_POTTERY_pdf().build_POTTERY_sheets_blank(lang), "Scheda_Ceramica.pdf"),
    "tma": ("pyarchinit_exp_Tmasheet_pdf", lambda m, lang: m.build_tma_blank_pdf(lang), "Scheda_TMA.pdf"),
}

#: pages of each blank sheet
PAGES = {"stone": 2, "tma": 2}

#: a few labels each blank sheet must show (case and spacing ignored)
LABELS = {
    ("finds", "it"): ["SCHEDA REPERTI", "Sito", "Area", "US"],
    ("finds", "en"): ["Site", "Area"],
    ("finds", "el"): ["ΔΕΛΤΙΟ ΕΥΡΗΜΑΤΟΣ", "Θέση", "Περιοχή", "ΣΜ"],
    ("finds", "pl"): ["Stanowisko"],
    ("a5", "it"): ["DATA", "Vano o area", "Quota", "OGGETTO"],
    ("a5", "el"): ["ΗΜΕΡΟΜΗΝΙΑ", "Χώρος ή περιοχή", "ΕΥΡΗΜΑ"],
    ("samples", "it"): ["SCHEDA CAMPIONI", "Sito", "Tipo campione"],
    ("samples", "de"): ["FORMULAR PROBEN", "Probentyp"],
    ("samples", "el"): ["Θέση", "Περιοχή"],
    ("documentation", "it"): ["SCHEDA DOCUMENTAZIONE", "Tipo documentazione", "Scala"],
    ("documentation", "pt"): ["Sítio"],
    ("stone", "it"): ["SCHEDA REPERTI LAPIDEI", "Collocazione", "Materiale"],
    ("stone", "fr"): ["Matériau"],
    ("pottery", "it"): ["SCHEDA CERAMICA", "Sito", "Area"],
    ("pottery", "el"): ["ΔΕΛΤΙΟ ΚΕΡΑΜΙΚΗΣ", "Περιοχή"],
    ("tma", "it"): ["SCHEDA TMA", "Località", "Numero Cassetta"],
    ("tma", "en"): ["TMA"],
    ("tma", "el"): ["Τοποθεσία", "Περιοχή"],
}

_PLACEHOLDER_LINE = re.compile(r"^\s*(None|\[\]|0|0\.0|-|nan|null)\s*$", re.M)
#: brackets or separators left around an empty value: «(n. inv.: )», «()», «: ,»
_EMPTY_FRAME = re.compile(r"[(\[]\s*[^()\[\]\n]{0,40}:\s*[)\]]|\(\s*\)|\[\s*\]|:\s*[,;]|,\s*,")
_DATE = re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b")
_ARABIC = re.compile("[؀-ۿﭐ-﷿ﹰ-﻿]")


def _text(path, *args):
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext missing")
    return subprocess.run(["pdftotext", *args, str(path), "-"], capture_output=True, text=True).stdout


def _flat(text):
    return " ".join(text.split()).casefold()


def _arabic_drawable():
    try:
        from modules.utility.pdf_arabic import arabic_ready
        return bool(arabic_ready())
    except Exception:                               # noqa: BLE001
        return False


def _build(form, lang, monkeypatch, home):
    name, build, _ = FORMS[form]
    m = _module(name, monkeypatch, home)
    from modules.utility import pdf_blank_sheet as B
    path = Path(build(m, lang))
    return m, B, path


# --------------------------------------------------------------------------- every form × language
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("form", sorted(FORMS))
def test_blank_sheet_has_labels_and_no_values(form, lang, home, monkeypatch):
    m, B, path = _build(form, lang, monkeypatch, home)
    assert path.is_file() and path.read_bytes().startswith(b"%PDF")
    assert path.parent == home / "pyarchinit_PDF_folder"

    # the name: the sheet's own name + the language's «blank» word
    suffix = B.BLANK_SUFFIX[lang]
    assert path.name.endswith("_%s.pdf" % suffix), path.name
    normal = path.name[: -len("_%s.pdf" % suffix)] + ".pdf"
    assert B.blank_file_name(normal, lang) == path.name
    if lang == "it":
        assert normal == FORMS[form][2]

    text = _text(path)
    assert text.count("\f") == PAGES.get(form, 1), "pages"
    assert not _PLACEHOLDER_LINE.search(text), _PLACEHOLDER_LINE.search(text).group(0)
    assert not _EMPTY_FRAME.search(text), _EMPTY_FRAME.search(text).group(0)
    assert "None" not in text and "[]" not in text
    assert not _DATE.search(text), _DATE.search(text).group(0)
    words = re.findall(r"\w{3,}", text)
    assert len(words) >= 8, "the labels are missing"
    for label in LABELS.get((form, lang), []):
        assert _flat(label) in _flat(text), label
    if lang == "ar" and _arabic_drawable():
        assert _ARABIC.search(text), "Arabic labels expected"


# --------------------------------------------------------------------------- filled to the bottom
@pytest.mark.parametrize("lang", ["it", "el", "ar", "pl"])
@pytest.mark.parametrize("form", sorted(FORMS))
def test_every_page_reaches_the_bottom_of_the_frame(form, lang, home, monkeypatch):
    m, B, path = _build(form, lang, monkeypatch, home)
    pages = B.LAST_BLANK["pages"]
    assert len(pages) == PAGES.get(form, 1)
    for page in pages:
        assert page.avail_height, "page not measured"
        assert abs(page.used_height - page.avail_height) < 1.0, (page.used_height, page.avail_height)


def _dark_rows(png):
    from PIL import Image
    img = Image.open(png).convert("L")
    w, h = img.size
    px = img.load()
    rows = []
    for y in range(h):
        dark = sum(1 for x in range(0, w, 2) if px[x, y] < 128)
        rows.append(dark * 2 / w)
    return rows


@pytest.mark.parametrize("form,lang", [("finds", "it"), ("samples", "ro"), ("stone", "fr"),
                                       ("pottery", "ar"), ("tma", "en"), ("documentation", "pt")])
def test_the_last_ruled_line_sits_on_the_bottom_margin(form, lang, home, monkeypatch, tmp_path):
    """On the rendered page the table's last horizontal rule is at the
    bottom of the frame's content area (± 3 pt), on every page."""
    if not shutil.which("pdftoppm"):
        pytest.skip("pdftoppm missing")
    m, B, path = _build(form, lang, monkeypatch, home)
    doc = B.LAST_BLANK["doc"]
    # from the top, in pt; the frame keeps 6 pt of padding inside the margin
    frame_bottom = doc.pagesize[1] - doc.bottomMargin - 6
    subprocess.run(["pdftoppm", "-r", "72", "-gray", "-png", str(path), str(tmp_path / "p")], check=True)
    pngs = sorted(tmp_path.glob("p-*.png"))
    assert len(pngs) == PAGES.get(form, 1)
    for png in pngs:
        rows = _dark_rows(png)
        ruled = [y for y, share in enumerate(rows) if share > 0.4]
        assert ruled, "no ruled line"
        assert abs(max(y for y in ruled if y < frame_bottom + 6) - frame_bottom) <= 3, (png.name, ruled[-3:], frame_bottom)


def test_a5_card_fills_its_page(home, monkeypatch):
    m, B, path = _build("a5", "de", monkeypatch, home)
    doc = B.LAST_BLANK["doc"]
    from reportlab.lib.units import cm
    assert tuple(round(v) for v in doc.pagesize) == (round(24 * cm), round(12 * cm))
    page = B.LAST_BLANK["pages"][0]
    assert abs(page.used_height - page.avail_height) < 1.0


# --------------------------------------------------------------------------- page numbers
@pytest.mark.parametrize("lang,label", [("el", "Σελ. 1 από 1"), ("de", "Seite 1 von 1"), ("it", "Pag. 1 di 1"),
                                        ("pl", "Str. 1 z 1"), ("ar", "1 / 1")])
def test_blank_sheet_page_number_in_its_language(lang, label, home, monkeypatch):
    m, B, path = _build("finds", lang, monkeypatch, home)
    # pdftotext drops the spaces of an RTL page («1/1») and adds bidi marks
    squeeze = lambda t: re.sub("[\\s\u200e\u200f\u202a-\u202e]", "", t)
    assert squeeze(label) in squeeze(_text(path))


@pytest.mark.parametrize("form", ["finds", "samples", "documentation", "stone", "pottery", "tma"])
def test_page_number_follows_the_sheet_not_qgis(form, home, monkeypatch):
    """The canvas reads the sheet's language, not the QGIS one."""
    import modules.utility.pdf_page_label as P
    monkeypatch.setattr(P, "current_language", lambda: "it")
    m, B, path = _build(form, "el", monkeypatch, home)
    text = _text(path)
    pages = PAGES.get(form, 1)
    assert "Σελ. 1 από %d" % pages in text
    assert "Pag. " not in text


def test_lang_canvas_and_label_font():
    from reportlab.pdfgen.canvas import Canvas
    from modules.utility.pdf_page_label import label_font, lang_canvas, page_label
    el = lang_canvas(Canvas, "el")
    assert el.pdf_lang == "el" and issubclass(el, Canvas)
    assert lang_canvas(Canvas, "el") is el
    assert lang_canvas(Canvas, "de") is not el
    assert page_label(1, 2, "el") == "Σελ. 1 από 2"
    assert page_label(1, 2, "ar") == "1 / 2"
    assert label_font("de", "Helvetica") == "Helvetica"
    assert label_font("el", "Cambria-Bold") == "Cambria-Bold"


def test_greek_page_number_of_helvetica_canvases_is_drawn_in_cambria(home, monkeypatch, tmp_path):
    """POTTERY and TMA canvases draw the label in Helvetica: Greek
    switches to Cambria (Helvetica has no «ό»)."""
    m = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch, home)
    from modules.utility.pdf_page_label import label_font
    if label_font("el", "Helvetica") != "Cambria":
        pytest.skip("Cambria not registered")
    path = Path(m.generate_POTTERY_pdf().build_POTTERY_sheets_blank("el"))
    assert "Σελ. 1 από 1" in _text(path)
    assert "■" not in _text(path)


# --------------------------------------------------------------------------- Greek «Area»
def test_greek_area_is_periochi_not_tomeas(monkeypatch):
    finds = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    camp = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    assert finds.FINDS_LABELS["el"]["area"] == "Περιοχή"
    assert finds.FINDS_LABELS["el"]["list_area"] == "Περιοχή"
    assert camp.CAMP_LABELS["el"]["area"] == "Περιοχή"
    assert "περιοχή" in a5.A5_LABELS["el"]["room"]
    assert "τομέας" not in a5.A5_LABELS["el"]["room"].lower()


@pytest.mark.parametrize("name,table", [
    ("pyarchinit_exp_Findssheet_pdf", "FINDS_LABELS"), ("pyarchinit_exp_Campsheet_pdf", "CAMP_LABELS"),
    ("pyarchinit_exp_Documentazionesheet_pdf", "DOC_LABELS"), ("pyarchinit_exp_Invlapsheet_pdf", "INVLAP_LABELS"),
    ("pyarchinit_exp_POTTERYsheet_pdf", "POTTERY_LABELS"), ("pyarchinit_exp_Tmasheet_pdf", "TMA_SHEET_LABELS"),
    ("pyarchinit_exp_Inventario_A5_pdf", "A5_LABELS")])
def test_no_greek_area_label_says_sector(name, table, monkeypatch):
    """«Τομέας» is the sector (Settore); an area label never uses it."""
    labels = getattr(_module(name, monkeypatch), table).get("el", {})
    for key, value in labels.items():
        if "area" in key.lower() and "sector" not in key.lower() and "settore" not in key.lower():
            assert "Τομέας" not in str(value), (key, value)


# --------------------------------------------------------------------------- pottery
def test_italian_pottery_sheet_is_drawn_in_cambria(home, monkeypatch):
    m = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch, home)
    g = m.generate_POTTERY_pdf()
    plt, gr = "Zażółć gęślą jaźń", "Αμφορέας Περιοχή"
    rec = ["1", "A1", plt, gr] + [""] * 32
    g.build_POTTERY_sheets([rec])
    sheet = home / "pyarchinit_PDF_folder" / "Scheda_Ceramica.pdf"
    data = sheet.read_bytes()
    assert b"Cambria" in data
    text = _text(sheet)
    assert plt in text and gr in text
    assert "■" not in text


# --------------------------------------------------------------------------- helpers
def test_take_rows_keeps_styles_of_the_rows_taken():
    from reportlab.platypus import Table
    from modules.utility.pdf_blank_sheet import take_rows
    t = Table([["a", "b"], ["c", "d"], ["e", "f"], ["g", "h"]],
              colWidths=[50, 50], rowHeights=[10, 20, 30, 40],
              style=[("SPAN", (0, 2), (1, 2)), ("GRID", (0, 0), (-1, -1), 0.5, "black")])
    sub = take_rows(t, [0, 2, 3])
    assert [r[0] for r in sub._cellvalues] == ["a", "e", "g"]
    assert list(sub._argH) == [10, 30, 40]
    assert any(cmd[0] == "SPAN" and cmd[1] == (0, 1) and cmd[2] == (1, 1) for cmd in sub._spanCmds)


def test_fill_rows_reaches_the_target_and_honours_floors():
    from reportlab.platypus import Table
    from modules.utility.pdf_blank_sheet import Grow, HAND_LINE, fill_rows
    t = Table([["x"], ["y"], ["z"]], colWidths=[100])
    t2 = fill_rows(t, 100, 300, Grow(rows=(1,), floor=HAND_LINE, floor_rows="all"))
    t2.wrap(100, 1000)
    heights = list(t2._rowHeights)
    assert abs(sum(heights) - 300) < 0.5
    assert min(heights) >= HAND_LINE - 0.01
    assert heights[1] == max(heights)


def test_blank_file_name():
    from modules.utility.pdf_blank_sheet import blank_file_name
    assert blank_file_name("Scheda Reperti.pdf", "it") == "Scheda Reperti_vuota.pdf"
    assert blank_file_name("Finds_form.pdf", "en") == "Finds_form_blank.pdf"
    assert blank_file_name("Deltio_Evrimaton.pdf", "el") == "Deltio_Evrimaton_keno.pdf"
    assert blank_file_name("Bitaqa_Mawad.pdf", "ar") == "Bitaqa_Mawad_farigha.pdf"


# --------------------------------------------------------------------------- the forms
#: tab file → (anchor button, names the handler calls)
TABS = {
    "Inv_Materiali.py": ("pushButton_print", ["build_Finds_sheets_blank", "build_Inventario_a5_blank"]),
    "Campioni.py": ("pushButton_exp_champ_sheet_pdf", ["build_Champ_sheets_blank"]),
    "Documentazione.py": ("pushButton_exp_scheda_doc", ["build_Documentazione_sheets_blank"]),
    "Inv_Lapidei.py": ("pushButton_exp_pdf_sheet", ["build_Invlap_sheets_blank"]),
    "Tma.py": ("pushButton_print", ["build_tma_blank_pdf"]),
}


def _tab_source(filename):
    return (_ROOT / "tabs" / filename).read_text(encoding="utf-8")


@pytest.mark.parametrize("filename", sorted(TABS))
def test_form_adds_the_blank_sheet_button(filename):
    anchor, _ = TABS[filename]
    src = _tab_source(filename)
    assert "add_blank_sheet_button(self, self.%s, self.export_blank_sheet, self.L)" % anchor in src
    assert re.search(r'name="%s"' % anchor, (_ROOT / "gui" / "ui" / _UI[filename]).read_text(encoding="utf-8"))


_UI = {
    "Inv_Materiali.py": "Inv_Materiali.ui", "Campioni.py": "Campioni.ui",
    "Documentazione.py": "Documentazione.ui", "Inv_Lapidei.py": "Inv_Lapidei.ui",
    "Tma.py": "Tma.ui",
}


def _handler(filename, fake_modules, globals_):
    """The tab's ``export_blank_sheet`` compiled alone: its relative imports
    are answered from ``fake_modules`` (no QGIS form, no database)."""
    tree = ast.parse(_tab_source(filename))
    fn = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "export_blank_sheet")
    module = ast.Module(body=[fn], type_ignores=[])
    real_import = builtins.__import__

    def _import(name, g=None, l=None, fromlist=(), level=0):
        if level:
            return fake_modules[name.rsplit(".", 1)[-1]]
        return real_import(name, g, l, fromlist, level)

    ns = dict(globals_)
    ns["__builtins__"] = dict(vars(builtins), __import__=_import)
    exec(compile(module, filename, "exec"), ns)
    return ns["export_blank_sheet"]


@pytest.fixture()
def boxes(monkeypatch):
    """QMessageBox without windows: records what would have been shown."""
    from qgis.PyQt.QtWidgets import QMessageBox
    shown = []
    monkeypatch.setattr(QMessageBox, "information", staticmethod(lambda *a, **k: shown.append(("info", a))))
    monkeypatch.setattr(QMessageBox, "warning", staticmethod(lambda *a, **k: shown.append(("warn", a))))
    return shown


@pytest.mark.parametrize("lang", ["it", "el", "ar"])
@pytest.mark.parametrize("filename", sorted(TABS))
def test_form_handler_writes_the_blank_sheet(filename, lang, home, monkeypatch, boxes):
    """The button's handler, run with the real builders: writes the sheet(s)
    in the form's language and says where, without a modal box."""
    pytest.importorskip("qgis.PyQt.QtWidgets")
    from modules.utility import pdf_blank_export, pdf_lang_builder
    finds = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch, home)
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch, home)
    camp = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch, home)
    doc = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch, home)
    lap = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch, home)
    pot = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch, home)
    tma = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch, home)
    fakes = {"pdf_blank_export": pdf_blank_export, "pyarchinit_exp_Tmasheet_pdf": tma}
    globals_ = {
        "generate_reperti_pdf": lap.generate_reperti_pdf if filename == "Inv_Lapidei.py" else finds.generate_reperti_pdf,
        "generate_inventario_pdf_a5": a5.generate_inventario_pdf_a5,
        "generate_campioni_pdf": camp.generate_campioni_pdf,
        "generate_documentazione_pdf": doc.generate_documentazione_pdf,
        "generate_POTTERY_pdf": pot.generate_POTTERY_pdf,
        "pdf_lang": pdf_lang_builder.pdf_lang,
    }
    handler = _handler(filename, fakes, globals_)
    form = types.SimpleNamespace(L=lang)
    paths = handler(form)
    assert boxes and boxes[-1][0] == "info", boxes
    assert paths and all(Path(p).is_file() for p in paths)
    from modules.utility.pdf_blank_sheet import BLANK_SUFFIX
    assert all(Path(p).name.endswith("_%s.pdf" % BLANK_SUFFIX[lang]) for p in paths)
    assert len(paths) == (2 if filename == "Inv_Materiali.py" else 1)
    message = boxes[-1][1][2]
    assert all(str(p) in message for p in paths)


def test_pottery_form_has_no_blank_sheet():
    """The pottery PDF sheet is the underwater-survey layout (dive ID, depth,
    retrieved), not the Pottery form's fields: its export stays off, and so
    does the blank one (user's decision, 15 Dec 2026)."""
    src = _tab_source("pyarchinit_Pottery_mainapp.py")
    assert "add_blank_sheet_button" not in src and "export_blank_sheet" not in src
    assert "build_POTTERY_sheets(" not in "\n".join(
        l for l in src.splitlines() if not l.lstrip().startswith("#"))


def test_handler_reports_a_failure_instead_of_raising(monkeypatch, boxes):
    from modules.utility import pdf_blank_export

    class Broken:
        def build_Champ_sheets_blank(self, lang):
            raise RuntimeError("disk full")

    handler = _handler("Campioni.py", {"pdf_blank_export": pdf_blank_export}, {"generate_campioni_pdf": Broken})
    assert handler(types.SimpleNamespace(L="pt")) is None
    assert boxes[-1][0] == "warn" and "disk full" in boxes[-1][1][2]


def test_button_goes_next_to_the_anchor_in_every_layout():
    """Box, grid (cell below taken or free), form layout, no layout."""
    pytest.importorskip("qgis.PyQt.QtWidgets")
    from qgis.PyQt.QtWidgets import (QFormLayout, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                                     QVBoxLayout, QWidget)
    from modules.utility.pdf_blank_sheet import add_blank_sheet_button

    def place(build):
        host = QWidget()
        anchor = QPushButton("PDF", host)
        build(host, anchor)
        form = types.SimpleNamespace()
        b = add_blank_sheet_button(form, anchor, lambda: None, "it")
        assert form.pushButton_blank_sheet is b
        assert add_blank_sheet_button(form, anchor, lambda: None, "it") is b      # only once
        return host, anchor, b

    def nested(host, anchor):
        outer = QVBoxLayout(host)
        row = QHBoxLayout()
        outer.addLayout(row)
        row.addWidget(anchor)
    host, anchor, b = place(nested)
    row = host.layout().itemAt(0).layout()
    assert row.indexOf(b) == row.indexOf(anchor) + 1

    def grid_taken(host, anchor):
        g = QGridLayout(host)
        g.addWidget(anchor, 0, 0)
        g.addWidget(QLabel("below"), 1, 0)
    host, anchor, b = place(grid_taken)
    assert b.parentWidget() is anchor.parentWidget() and b.parentWidget() is not host

    def form_layout(host, anchor):
        f = QFormLayout(host)
        f.addRow("x", anchor)
    host, anchor, b = place(form_layout)
    assert host.layout().getWidgetPosition(b)[0] == host.layout().getWidgetPosition(anchor)[0] + 1

    host, anchor, b = place(lambda host, anchor: anchor.setGeometry(10, 10, 80, 20))
    assert b.geometry().top() > anchor.geometry().bottom()
    assert b.text() == "Scheda vuota" or b.text()


# --------------------------------------------------------------------------- fixes to the filled sheets
def test_blank_finds_sheet_has_no_inventory_brackets(home, monkeypatch):
    for lang in ("it", "de", "en", "el"):
        m, B, path = _build("finds", lang, monkeypatch, home)
        text = _text(path)
        assert "(" not in text and ")" not in text, (lang, text[:200])


def test_finds_sheet_draws_the_line_between_description_and_dating(monkeypatch):
    """The band rows 7-9 under the description are no longer one span: a
    span of zero height swallowed the rule above «Datazione»."""
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    from reportlab.platypus import Paragraph
    from reportlab.lib.styles import getSampleStyleSheet
    p = Paragraph("x", getSampleStyleSheet()["Normal"])
    cells = [[p] + [""] * 17 for _ in range(17)]
    t = m._sheet_table(cells, [m._SHEET_DESCRIPTION_SPAN, ("GRID", (0, 0), (-1, -1), 0.5, "black")])
    assert not any(c[0] == "SPAN" and c[1][1] == 7 for c in t._spanCmds)
    assert ("SPAN", (0, 6), (17, 6)) in [tuple(c) for c in t._spanCmds]


def test_finds_sheet_line_is_drawn_on_the_page(home, monkeypatch, tmp_path):
    if not shutil.which("pdftoppm"):
        pytest.skip("pdftoppm missing")
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch, home)
    from modules.utility import pdf_blank_sheet as B
    sheet = m.single_Finds_pdf_sheet(B.blank_record(30, _0="S", _1="1"))
    table = sheet.create_sheet()
    table.wrap(500, 2000)
    y_rows = table._rowpositions        # top of the table first
    dating_top = y_rows[10]             # the line above «Datazione»
    from reportlab.platypus import SimpleDocTemplate
    out = tmp_path / "s.pdf"
    doc = SimpleDocTemplate(str(out))
    doc.build([table])
    subprocess.run(["pdftoppm", "-r", "72", "-gray", "-png", "-f", "1", "-l", "1", str(out), str(tmp_path / "p")],
                   check=True)
    rows = _dark_rows(next(tmp_path.glob("p-*.png")))
    top = doc.topMargin + 6                                      # table top, from the page top
    y = round(top + (y_rows[0] - dating_top))
    assert max(rows[y - 2:y + 3]) > 0.4, "no rule above the dating row"


def test_german_finds_label_typo_is_fixed(monkeypatch):
    src = (_ROOT / "modules" / "utility" / "pyarchinit_exp_Findssheet_pdf.py").read_text(encoding="utf-8")
    assert "stättesstätte" not in src and "Ausgrabungsstätte" in src


def test_a5_card_has_german_labels(monkeypatch):
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    de, en = a5.A5_LABELS["de"], a5.A5_LABELS["en"]
    assert set(de) == set(en)
    assert de["date"] == "DATUM" and de["su"] == "SE" and de["description"] == "Beschreibung:"
    assert a5._a5_labels("de") is de


@pytest.mark.parametrize("lang", ["it", "en", "de", "fr", "es", "ca", "pl", "ro", "pt", "el"])
def test_pottery_sheets_are_drawn_in_cambria(lang, home, monkeypatch):
    m = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch, home)
    from modules.utility.pdf_lang_builder import pdf_builder
    rec = ["1", "A1", "Zażółć gęślą jaźń", "Αμφορέας"] + [""] * 32
    pdf_builder(m.generate_POTTERY_pdf(), "build_POTTERY_sheets", lang)([rec])
    files = sorted((home / "pyarchinit_PDF_folder").glob("*.pdf"))
    assert files
    text = _text(files[-1])
    assert b"Cambria" in files[-1].read_bytes()
    assert "Zażółć gęślą jaźń" in text and "■" not in text


def test_tafonomia_greek_page_number_in_cambria(monkeypatch, tmp_path):
    t = _module("pyarchinit_exp_Tafonomiasheet_pdf", monkeypatch)
    import modules.utility.pdf_page_label as P
    if P.label_font("el", "Helvetica") != "Cambria":
        pytest.skip("Cambria not registered")
    monkeypatch.setattr(P, "current_language", lambda: "el")
    out = tmp_path / "t.pdf"
    c = t.NumberedCanvas_TOMBAsheet(str(out))
    c.drawString(100, 700, "x")
    c.showPage()
    c.save()
    text = _text(out)
    assert "Σελ. 1 από 1" in text and "■" not in text
    assert b"Cambria" in out.read_bytes()
