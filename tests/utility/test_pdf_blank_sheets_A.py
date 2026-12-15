"""Blank sheets («Scheda vuota») of the SU, individual, periodization,
structure, tomb, UT and fauna forms, and their page numbers in the sheet's
language (15 Dec 2026).

A blank sheet is the form's own sheet built from ONE record of empty values
(``pdf_blank_export``): the same labels in the same language, no «None»,
«[]», «-», no date, no picture, every page filled down to the bottom margin
so that it can be printed and filled in by hand. The file is the normal
sheet's name with «_vuota», «_blank»… (``blank_file_name``).
"""
from __future__ import annotations

import ast
import builtins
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
    for name in ("logo.jpg", "logo.png"):
        Image.new("RGB", (60, 30), "white").save(tmp_path / "pyarchinit_DB_folder" / name)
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


def _generator(cls, home):
    g = cls()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    g.HOME = str(home)
    return g


#: form → module, generator class, blank builder, normal builder, record size,
#: fields left out of the label probe (they pick the layout), pages
FORMS = {
    "us": ("pyarchinit_exp_USsheet_pdf", "generate_US_pdf",
           lambda g, lang: g.build_US_blank_sheets_lang(lang),
           lambda g, recs, lang: g.build_US_sheets_lang(recs, lang), 115, {17, 28, 29}, None),
    "individual": ("pyarchinit_exp_Individui_pdf", "generate_pdf",
                   lambda g, lang: g.build_Individui_blank_sheet_lang(lang),
                   lambda g, recs, lang: g.build_Individui_sheets_lang(recs, lang), 23, set(), 1),
    "periodization": ("pyarchinit_exp_Periodizzazionesheet_pdf", "generate_Periodizzazione_pdf",
                      lambda g, lang: g.build_Periodizzazione_blank_sheet_lang(lang),
                      lambda g, recs, lang: g.build_Periodizzazione_sheets_lang(recs, lang), 7, set(), 1),
    "structure": ("pyarchinit_exp_Struttura_AR_pdf", "generate_struttura_AR_pdf",
                  lambda g, lang: g.build_Struttura_AR_blank_sheet_lang(lang),
                  lambda g, recs, lang: g.build_Struttura_AR_sheets_lang(recs, lang), 37, {16, 36}, 3),
    "tomb": ("pyarchinit_exp_Tombasheet_pdf", "generate_tomba_pdf",
             lambda g, lang: g.build_Tomba_blank_sheet_lang(lang),
             lambda g, recs, lang: g.build_Tomba_sheets_lang(recs, lang), 28, set(), 1),
    "ut": ("pyarchinit_exp_UTsheet_pdf", "generate_pdf",
           lambda g, lang: g.build_UT_blank_sheet_lang(lang),
           lambda g, recs, lang: g.build_UT_sheets(recs, lang=lang.upper()), 58, set(range(52, 58)), 2),
    "fauna": ("pyarchinit_exp_Faunasheet_pdf", "generate_fauna_pdf",
              lambda g, lang: g.build_Fauna_blank_sheet_lang(lang),
              lambda g, recs, lang: g.build_Fauna_sheets_lang(recs, lang), 36, {20, 21}, 2),
}

_PLACEHOLDER_LINE = re.compile(r"^\s*(None|\[\]|0|0\.0|-|nan|null)\s*$", re.M)
_PLACEHOLDER_CELL = re.compile(r"(?<!\S)(None|\[\]|nan)(?!\S)")
_DATE = re.compile(r"\b\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b")
_ARABIC = re.compile("[؀-ۿﭐ-﷿ﹰ-﻿]")
_WORD = re.compile(r"[^\W\d_]{3,}")


def _text(path):
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext missing")
    return subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True).stdout


def _words(text):
    """The words of ``text`` (3+ letters, case-folded); Arabic as pdftotext
    gives it (presentation forms, visual order) brought to plain letters in
    both orders."""
    import unicodedata
    out = set()
    for w in _WORD.findall(unicodedata.normalize("NFKC", text)):
        w = w.casefold()
        if "qz" not in w:
            out.add(w)
            if _ARABIC.search(w):
                out.add(w[::-1])
    return out


def _blank(form, lang, monkeypatch, home):
    name, cls, blank, _normal, *_ = FORMS[form]
    m = _module(name, monkeypatch)
    g = _generator(getattr(m, cls), home)
    return m, g, [Path(p) for p in blank(g, lang)]


def _probe_record(form, lang):
    """A normal record whose text fields show their marker «QZnQZ»: the
    normal sheet of it shows every label of the sheet."""
    _name, _cls, _blank_fn, _normal, size, skip, _pages = FORMS[form]
    rec = ["" if i in skip else "QZ%dQZ" % i for i in range(size)]
    if form == "us":
        from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
        rec[29] = UNIT_TYPE_ABBREV.get(lang, UNIT_TYPE_ABBREV["en"])[0]
    return rec


def _normal(form, lang, monkeypatch, tmp_path):
    """The normal sheet of the probe record, in its own folder: (paths, text)."""
    name, cls, _blank_fn, normal, *_ = FORMS[form]
    m = _module(name, monkeypatch)
    folder = tmp_path / "normal"
    (folder / "pyarchinit_PDF_folder").mkdir(parents=True)
    g = _generator(getattr(m, cls), folder)
    normal(g, [_probe_record(form, lang)], lang)
    paths = sorted((folder / "pyarchinit_PDF_folder").glob("*.pdf"))
    return paths, "".join(_text(p) for p in paths)


#: words of the filled sheet a blank one rightly leaves out: «Generated on»
#: (the date of the footer) and the yes/no of a yes/no field
def _allowed_missing(form, lang, m):
    if form == "fauna":
        seen = {}
        sheet = m.single_Fauna_pdf_sheet([""] * 36)
        sheet._create_professional_sheet = lambda labels: seen.update(labels)
        if hasattr(sheet, "_create_professional_sheet_ar"):
            sheet._create_professional_sheet_ar = lambda labels: seen.update(labels)
        try:
            getattr(sheet, "create_sheet" + ("" if lang == "it" else "_" + lang))()
        except Exception:                           # noqa: BLE001 — a builder not shaped like that
            pass
        return _words(" ".join(str(seen.get(k, "")) for k in ("generated", "yes", "no")))
    if form == "ut":
        return _words(" ".join(m._sheet_label(k, lang.upper()) for k in ("yes", "no")))
    if form == "structure":     # «no image» in the picture's box
        return _words(m.AR_LABELS[m._sheet_lang(lang)]["no_image"])
    if form == "us":            # «Len. 2 x Width 1 m»: the units of measures given
        T = m._su_sheet_labels(lang)
        return _words(" ".join(T.get(k, "") for k in ("Len. ", "Width ", "Thick. ", "Elev. "))
                      + " Lun Larg Alt Länge Breite Dicke Höhe")
    return set()


# --------------------------------------------------------------------------- every form × language
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("form", sorted(FORMS))
def test_blank_sheet_has_the_labels_and_no_values(form, lang, home, monkeypatch, tmp_path):
    m, g, paths = _blank(form, lang, monkeypatch, home)
    from modules.utility.pdf_blank_sheet import BLANK_SUFFIX, blank_file_name
    assert paths and all(p.is_file() and p.read_bytes().startswith(b"%PDF") for p in paths)
    assert all(p.parent == home / "pyarchinit_PDF_folder" for p in paths)
    assert not list((home / "pyarchinit_PDF_folder").glob(".blank_*")), "temporary folder left behind"
    assert len(paths) == (2 if form == "us" else 1)

    normal_paths, normal_text = _normal(form, lang, monkeypatch, tmp_path)
    # the file: the normal one + the language's «blank» word (+ the unit for SU)
    digits = lambda name: re.sub(r"\d+", "#", name)
    for p in paths:
        assert p.name.endswith("_%s.pdf" % BLANK_SUFFIX[lang]), p.name
    if form == "us":
        from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
        tags = {"ΣΜ": "SM", "ΤΣΜ": "TSM"}
        stem = normal_paths[0].stem
        expected = sorted(digits(blank_file_name("%s_%s.pdf" % (stem, tags.get(u, u)), lang))
                          for u in UNIT_TYPE_ABBREV[lang])
        assert sorted(digits(p.name) for p in paths) == expected
    else:
        assert [p.name for p in paths] == [blank_file_name(normal_paths[0].name, lang)]

    for p in paths:
        text = _text(p)
        assert not _PLACEHOLDER_LINE.search(text), _PLACEHOLDER_LINE.search(text).group(0)
        assert not _PLACEHOLDER_CELL.search(text), _PLACEHOLDER_CELL.search(text).group(0)
        assert not _DATE.search(text), _DATE.search(text).group(0)
        assert "QZ" not in text
        if form in FORMS and FORMS[form][6]:
            assert text.count("\f") == FORMS[form][6], "pages"
        if lang == "ar":
            assert _ARABIC.search(text), "Arabic labels expected"

    # every label of the sheet: the words of the normal sheet of the probe
    # record, but its values (the markers)
    if form == "us":            # the stratigraphic sheet against its blank
        blank_text = _text(next(p for p in paths if p.name == sorted(paths, key=lambda q: len(q.name))[0].name))
    else:
        blank_text = _text(paths[0])
    missing = _words(normal_text) - _words(blank_text) - _allowed_missing(form, lang, m)
    assert not missing, sorted(missing)[:20]


# --------------------------------------------------------------------------- filled to the bottom
def _measured_pages(monkeypatch, run):
    """Run ``run()`` and measure the story the blank export wrote."""
    from modules.utility import pdf_blank_export as E
    run()
    fill = dict(E.LAST_FILL)
    assert fill, "nothing filled"
    return E._measure(fill["story"], fill["doc_kwargs"]), fill["reserve"]


@pytest.mark.parametrize("lang", ["it", "el", "ar", "pl"])
@pytest.mark.parametrize("form", sorted(FORMS))
def test_every_page_ends_on_the_bottom_margin(form, lang, home, monkeypatch):
    """Under the last row of every page: no more free height than the page
    number's room (``reserve``) and a few points of rounding. A sheet with
    page breaks of its own (the structure sheet) may have a page its
    fixed rows already fill."""
    name, cls, blank, *_ = FORMS[form]
    m = _module(name, monkeypatch)
    g = _generator(getattr(m, cls), home)
    if form == "us":            # each of the two sheets
        from modules.utility import pdf_blank_export as E
        seen = []
        real = E.fill_story

        def spy(*a, **k):
            story = real(*a, **k)
            seen.append(dict(E.LAST_FILL))
            return story

        monkeypatch.setattr(E, "fill_story", spy)
        blank(g, lang)
        assert len(seen) == 2
        fills = [(E._measure(f["story"], f["doc_kwargs"]), f["reserve"]) for f in seen]
    else:
        fills = [_measured_pages(monkeypatch, lambda: blank(g, lang))]
    for pages, reserve in fills:
        assert pages
        for page, (free, rows) in pages.items():
            assert free - reserve <= 3.0, (page, free, reserve)


def _dark_rows(png):
    from PIL import Image
    img = Image.open(png).convert("L")
    w, h = img.size
    px = img.load()
    return [sum(1 for x in range(0, w, 2) if px[x, y] < 128) * 2 / w for y in range(h)]


@pytest.mark.parametrize("form,lang", [("us", "it"), ("tomb", "fr"), ("individual", "ar"),
                                       ("periodization", "pt")])
def test_the_last_ruled_line_sits_on_the_bottom_margin(form, lang, home, monkeypatch, tmp_path):
    """On the rendered pages the table's last rule is at the bottom of the
    frame (± 3 pt)."""
    if not shutil.which("pdftoppm"):
        pytest.skip("pdftoppm missing")
    from modules.utility import pdf_blank_export as E
    m, g, paths = _blank(form, lang, monkeypatch, home)
    kw = E.LAST_FILL["doc_kwargs"]
    from reportlab.platypus import SimpleDocTemplate
    import io
    doc = SimpleDocTemplate(io.BytesIO(), **kw)
    frame_bottom = doc.pagesize[1] - doc.bottomMargin - 6       # from the top, pt
    path = sorted(paths)[-1]                                     # the last written (US: the masonry one)
    subprocess.run(["pdftoppm", "-r", "72", "-gray", "-png", str(path), str(tmp_path / "p")], check=True)
    pngs = sorted(tmp_path.glob("p-*.png"))
    assert pngs
    for png in pngs:
        ruled = [y for y, share in enumerate(_dark_rows(png)) if share > 0.4]
        assert ruled, "no ruled line"
        assert abs(max(y for y in ruled if y < frame_bottom + 6) - frame_bottom) <= 3, (png.name, frame_bottom)


# --------------------------------------------------------------------------- the engine
def test_blank_record_and_empty_record():
    from modules.utility.pdf_blank_export import BlankRecord, empty_record, is_blank
    rec = empty_record(5, {2: "US"})
    assert isinstance(rec, BlankRecord) and is_blank(rec) and not is_blank(["", ""])
    assert list(rec) == ["", "", "US", "", ""]


def test_hand_lines_count_lines_not_fields():
    """MISURE shows three values on one line: one handwritten line."""
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph
    from modules.utility.pdf_blank_export import _hand_line_count
    sty = getSampleStyleSheet()["Normal"]
    one = Paragraph("<b>MISURE</b><br/>QZ1QZ QZ2QZ QZ3QZ", sty)
    four = Paragraph("<b>PERIODO</b><br/>a: QZ1QZ<br/>b: QZ2QZ<br/>c: QZ3QZ<br/>d: QZ4QZ", sty)
    assert _hand_line_count(one, 300) == 1
    assert _hand_line_count(four, 300) == 4


def test_normal_export_is_untouched_by_a_blank_export(home, monkeypatch):
    """After a blank export the module's SimpleDocTemplate and the
    generator's PDF folder are the real ones again."""
    m = _module("pyarchinit_exp_Tombasheet_pdf", monkeypatch)
    from reportlab.platypus import SimpleDocTemplate
    g = _generator(m.generate_tomba_pdf, home)
    before = m.SimpleDocTemplate
    g.build_Tomba_blank_sheet_lang("de")
    assert m.SimpleDocTemplate is before is SimpleDocTemplate
    assert g.PDF_path == str(home / "pyarchinit_PDF_folder")


def test_us_blank_sheets_are_stratigraphic_and_masonry(home, monkeypatch):
    m, g, paths = _blank("us", "it", monkeypatch, home)
    names = sorted(p.name for p in paths)
    assert names == ["Scheda USICCD_USM_vuota.pdf", "Scheda USICCD_US_vuota.pdf"]
    masonry = _text(home / "pyarchinit_PDF_folder" / "Scheda USICCD_USM_vuota.pdf")
    strat = _text(home / "pyarchinit_PDF_folder" / "Scheda USICCD_US_vuota.pdf")
    assert "TECNICA COSTRUTTIVA" in masonry and "TECNICA COSTRUTTIVA" not in strat
    for label in ("COPRE", "TAGLIA", "RIEMPIE", "DESCRIZIONE", "INTERPRETAZIONE"):
        assert label in strat and label in masonry


def test_structure_blank_sheet_has_no_picture_and_no_dash(home, monkeypatch):
    m = _module("pyarchinit_exp_Struttura_AR_pdf", monkeypatch)
    g = _generator(m.generate_struttura_AR_pdf, home)
    monkeypatch.setattr(m.single_Struttura_AR_pdf_sheet, "get_first_image",
                        lambda self: pytest.fail("a blank sheet must not look for a picture"))
    path = Path(g.build_Struttura_AR_blank_sheet_lang("de")[0])
    text = _text(path)
    assert path.name == "Strukturformular_AR_leer.pdf"
    assert "Kein Bild" not in text and not re.search(r"(?<!\S)-(?!\S)", text)


# --------------------------------------------------------------------------- page numbers
_LABEL = {"it": "Pag. 1 di", "en": "Page 1 of", "de": "Seite 1 von", "fr": "Page 1 sur", "es": "Pág. 1 de",
          "ca": "Pàg. 1 de", "ro": "Pag. 1 din", "pt": "Pág. 1 de", "el": "Σελ. 1 από", "pl": "Str. 1 z"}


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("form", sorted(FORMS))
def test_page_number_follows_the_sheet_not_qgis(form, lang, home, monkeypatch):
    """The normal sheet's page number is in the sheet's language, whatever
    the QGIS one; Arabic stays «1 / n»."""
    import modules.utility.pdf_page_label as P
    monkeypatch.setattr(P, "current_language", lambda: "it" if lang != "it" else "de")
    name, cls, _blank_fn, normal, *_ = FORMS[form]
    m = _module(name, monkeypatch)
    g = _generator(getattr(m, cls), home)
    normal(g, [_probe_record(form, lang)], lang)
    text = "".join(_text(p) for p in (home / "pyarchinit_PDF_folder").glob("*.pdf"))
    if lang == "ar":
        squeeze = re.sub("[\\s‎‏‪-‮]", "", text)
        assert re.search(r"1/\d", squeeze)
        assert "Pag." not in text
    else:
        assert _LABEL[lang] in text, text[-200:]
        other = r"Seite 1 von \d" if lang == "it" else r"Pag\. 1 di \d"
        assert not re.search(other, text)


def test_greek_page_number_is_drawn_with_greek_letters(home, monkeypatch):
    """UT draws its page number in its default font: Greek gets Cambria
    (Helvetica would print «■»)."""
    m, g, paths = _blank("ut", "el", monkeypatch, home)
    text = _text(paths[0])
    assert "Σελ. 1 από 2" in text and "■" not in text


# --------------------------------------------------------------------------- the forms
#: tab → (anchor, blank builder the handler calls)
TABS = {
    "US_USM.py": ("pushButton_print", "build_US_blank_sheets_lang", "US_USM.ui"),
    "Schedaind.py": ("pushButton_print", "build_Individui_blank_sheet_lang", "Schedaind.ui"),
    "Periodizzazione.py": ("pushButton_pdf_scheda_exp", "build_Periodizzazione_blank_sheet_lang",
                           "Periodizzazione.ui"),
    "Struttura.py": ("pushButton_print", "build_Struttura_AR_blank_sheet_lang", "Struttura.ui"),
    "Tomba.py": ("pushButton_print", "build_Tomba_blank_sheet_lang", "Tomba.ui"),
    "UT.py": ("pushButton_pdf_exp", "build_UT_blank_sheet_lang", "UT_ui.ui"),
}


def _tab_source(filename):
    return (_ROOT / "tabs" / filename).read_text(encoding="utf-8")


@pytest.mark.parametrize("filename", sorted(TABS))
def test_form_adds_the_blank_sheet_button(filename):
    anchor, builder, ui = TABS[filename]
    src = _tab_source(filename)
    assert "add_blank_sheet_button(self, self.%s, self.export_blank_sheet, self.L)" % anchor in src
    assert builder + "(self.L)" in src
    assert re.search(r'name="%s"' % anchor, (_ROOT / "gui" / "ui" / ui).read_text(encoding="utf-8"))


def test_fauna_adds_the_blank_sheet_action():
    src = _tab_source("Fauna.py")
    assert ("add_blank_sheet_action(self, self.toolbar, self.pushButton_exp_pdf_sheet, "
            "self.export_blank_sheet, self.L)") in src
    assert "build_Fauna_blank_sheet_lang(self.L)" in src


def test_blank_sheet_action_goes_right_after_the_pdf_action():
    pytest.importorskip("qgis.PyQt.QtWidgets")
    from qgis.PyQt.QtWidgets import QApplication, QToolBar, QWidget
    QApplication.instance() or QApplication([])
    from modules.utility.pdf_blank_export import add_blank_sheet_action
    host = QWidget()
    bar = QToolBar(host)
    pdf = bar.addAction("pdf")
    last = bar.addAction("last")
    calls = []
    action = add_blank_sheet_action(host, bar, pdf, lambda: calls.append(1), "pl")
    assert bar.actions() == [pdf, action, last]
    assert action.text() and host.pushButton_blank_sheet is action
    action.trigger()
    assert calls == [1]
    assert add_blank_sheet_action(host, bar, pdf, lambda: None, "pl") is action   # once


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
    pytest.importorskip("qgis.PyQt.QtWidgets")
    from qgis.PyQt.QtWidgets import QMessageBox
    shown = []
    monkeypatch.setattr(QMessageBox, "information", staticmethod(lambda *a, **k: shown.append(("info", a))))
    monkeypatch.setattr(QMessageBox, "warning", staticmethod(lambda *a, **k: shown.append(("warn", a))))
    return shown


_TAB_FORM = {"US_USM.py": "us", "Schedaind.py": "individual", "Periodizzazione.py": "periodization",
             "Struttura.py": "structure", "Tomba.py": "tomb", "UT.py": "ut", "Fauna.py": "fauna"}


@pytest.mark.parametrize("lang", ["it", "el", "ar"])
@pytest.mark.parametrize("filename", sorted(_TAB_FORM))
def test_form_handler_writes_the_blank_sheet(filename, lang, home, monkeypatch, boxes):
    """The button's handler with the real builder: the sheet(s) in the
    form's language, and a message (not modal here) that says where."""
    from modules.utility import pdf_blank_export
    form = _TAB_FORM[filename]
    name, cls, *_ = FORMS[form]
    m = _module(name, monkeypatch)
    real = getattr(m, cls)
    folder = str(home / "pyarchinit_PDF_folder")

    def make():
        return _generator(real, home)

    handler = _handler(filename, {"pdf_blank_export": pdf_blank_export}, {cls: make})
    paths = handler(types.SimpleNamespace(L=lang))
    assert boxes and boxes[-1][0] == "info", boxes
    assert paths and all(Path(p).is_file() and str(Path(p).parent) == folder for p in paths)
    from modules.utility.pdf_blank_sheet import BLANK_SUFFIX
    assert all(Path(p).name.endswith("_%s.pdf" % BLANK_SUFFIX[lang]) for p in paths)
    assert len(paths) == (2 if form == "us" else 1)
    message = boxes[-1][1][2]
    assert all(str(p) in message for p in paths)


def test_handler_reports_a_failure_instead_of_raising(monkeypatch, boxes):
    from modules.utility import pdf_blank_export

    class Broken:
        def build_Tomba_blank_sheet_lang(self, lang):
            raise RuntimeError("disk full")

    handler = _handler("Tomba.py", {"pdf_blank_export": pdf_blank_export}, {"generate_tomba_pdf": Broken})
    assert handler(types.SimpleNamespace(L="fr")) is None
    assert boxes[-1][0] == "warn" and "disk full" in boxes[-1][1][2]


def test_blank_message_is_in_the_form_language():
    from modules.utility.pdf_blank_export import blank_message
    assert blank_message(["/a/x.pdf"], "it").startswith("Scheda vuota")
    assert "/a/x.pdf" in blank_message(["/a/x.pdf"], "el")
    assert blank_message(["/a/x.pdf"], "xx") == blank_message(["/a/x.pdf"], "en")
