"""PDF exports of Inventario materiali, Campioni, Documentazione, Inventario
lapidei, Pottery, Fauna, UT, TMA and the "Esporta PDF" window, in all eleven
UI languages (14 Dec 2026).

Before: with the UI in fr/es/ar/ca/pl the finds form exported the sheets only
and silently skipped the box list, the box labels and both photo lists; the
stone finds sheet crashed for everyone without a custom logo (Image('')); the
"Esporta PDF" window crashed on finds (25 columns for a 30-column sheet) and
never passed the language to the tomb list; the A5 card, TMA labels/list
were Italian-only in Helvetica (no ą ę ł ś ż). Now every builder is reached
for every language — its own labels where the module has them, English
otherwise — and Polish text is drawn in Cambria.

Records are shaped exactly like the forms' ``generate_list_pdf`` (and
friends) build them, with Polish letters, a record of 'None' and '&'.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

LANGS = ["it", "en", "de", "fr", "es", "ca", "ro", "pt", "el", "ar", "pl"]
PLT = "Zażółć gęślą jaźń ĄĆĘŁŃÓŚŹŻ"
AMP = "Ceramika & szkło < 5 cm"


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
    Image.new("RGB", (20, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / "logo.jpg")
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


def _pdfs(folder):
    files = sorted(Path(folder).glob("*.pdf"))
    assert files, "no PDF written"
    for f in files:
        data = f.read_bytes()
        assert data.startswith(b"%PDF"), f.name
    return files


def _uses_cambria(files):
    return all(b"Cambria" in f.read_bytes() or b"cambria" in f.read_bytes() for f in files)


# --------------------------------------------------------------------------- the dispatcher
def test_builder_falls_back_to_english():
    from modules.utility.pdf_lang_builder import pdf_builder, pdf_lang, pdf_message

    class G:
        def build_X(self): return "it"
        def build_X_de(self): return "de"
        def build_X_en(self): return "en"
        def build_X_pl(self): return "pl"

    g = G()
    assert [pdf_builder(g, "build_X", l)() for l in ("it", "de", "pl", "ca", "ro", "el", "ar", None)] == \
        ["it", "de", "pl", "en", "en", "en", "en", "en"]
    assert pdf_lang("pl_PL") == "pl" and pdf_lang("") == "en"
    for kind in ("done", "failed", "empty"):
        assert all(pdf_message(kind, l) for l in LANGS)
    with pytest.raises(AttributeError):
        pdf_builder(g, "build_Y", "it")


# --------------------------------------------------------------------------- Inventario materiali
def _finds_rec(v, n_rep="7"):
    return ["1", v, 12, v, v, v, AMP + " " + v, "1", "2", "Si", "3", v, v, v,
            "[['orlo', 'n', '2']]", "[['Diametro', 'cm', '12']]", "[['%s', '1999', 'p. 3']]" % v,
            "[['tornio', 'esterna', 'n', 'n', '1']]", v, v, v, "Si", "No", n_rep, v, "TB-1", "2026", "",
            "F1; F2", "D1"]


FINDS = [_finds_rec(PLT), _finds_rec("None"), _finds_rec(PLT, "0")]   # n_reperto 0: no RA sheet
BOXES = [["<b>3</b>", "Nr.inv:1/" + PLT + ",Nr.inv:2/" + AMP, "Area:1,US:2(TB-1/), Area:1,US:3", PLT],
         ["<b>None</b>", "", "", None]]
PHOTOS = [[PLT, "7", "", "2", PLT, PLT, PLT, PLT, "3", "F1; F2", "D1"], ["None"] * 9 + ["", ""]]
INVENTORY = [[PLT, "12", "1", "2", PLT, "Si", "7", PLT, "3", AMP, "2026", "F1", "D1"], ["None"] * 11 + ["", ""]]


@pytest.mark.parametrize("lang", LANGS)
def test_finds_sheets_lists_and_box_labels(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = m.generate_reperti_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    pdf_builder(g, "build_Finds_sheets", lang)(FINDS)
    pdf_builder(g, "build_index_Finds", lang)(FINDS, PLT)        # Esporta PDF window
    pdf_builder(g, "build_index_Casse", lang)(BOXES, PLT)
    g.build_box_labels_Finds(BOXES, PLT, lang)
    pdf_builder(g, "build_index_Foto", lang)(PHOTOS, PLT)
    pdf_builder(g, "build_index_Foto_2", lang)(INVENTORY, PLT)
    files = _pdfs(home / "pyarchinit_PDF_folder")
    assert len(files) == 6
    if lang == "pl":
        assert _uses_cambria(files)


def test_box_labels_speak_polish(monkeypatch, home):
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    assert m.TR_LABEL["pl"]["cassa"] == "Skrzynka" and m.TR_LABEL["pl"]["sito"] == "Stanowisko"
    assert all(set(m.TR_LABEL[l]) == set(m.TR_LABEL["it"]) for l in m.TR_LABEL)
    assert m.generate_reperti_pdf.BOX_LABEL_FILES["pl"].endswith(".pdf")


A5 = [[1, PLT, 12, PLT, PLT, PLT, AMP, "1", "2", "Si", 3, PLT, PLT, PLT, "[['orlo', '2']]",
       "[['Diam.', '12', 'cm']]", "", "", 1, 2, 3, PLT, PLT, 12.5, 30, PLT, 0.5, "Si", "No"],
      [2] + [None] * 28]


@pytest.mark.parametrize("lang", LANGS)
def test_inventory_a5_card(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    monkeypatch.setattr(m.single_Inventario_pdf_sheet_a5, "get_first_image", lambda self: None)
    g = m.generate_inventario_pdf_a5()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    g.build_Inventario_a5(A5, PLT, "SCUOLA " + PLT, "SCAVI " + PLT, lang)
    files = _pdfs(home / "pyarchinit_PDF_folder")
    assert _uses_cambria(files)
    assert m._a5_labels(lang)["object"] == {"it": "OGGETTO:", "pl": "PRZEDMIOT:"}.get(lang, "OBJECT:")


# --------------------------------------------------------------------------- Campioni / Documentazione / Lapidei
SAMPLES = [[PLT, "5", PLT, AMP, "1", "2", "12", PLT, "3"], [PLT, "", "None", "None", "None", "", "", "None", ""]]
DOCS = [[PLT, "Plan 1 " + PLT, "2026-12-14", "Pianta", PLT, "1:20", PLT, AMP, AMP], ["None"] * 9]
STONES = [["1", PLT, 4, PLT, PLT, PLT, PLT, "1", "2", "3", "4", "5", "6", "7", AMP, PLT, PLT, PLT,
           "[['%s', '1999', 'Tytuł', '3', '1']]" % PLT, PLT],
          ["2", "None", 5] + ["None"] * 17,             # empty bibliography: eval('None') used to crash
          ["3", PLT, 6] + [PLT] * 17]                   # plain-text bibliography: SyntaxError before


@pytest.mark.parametrize("lang", LANGS)
def test_samples_documentation_and_stone_finds(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    out = str(home / "pyarchinit_PDF_folder")
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    g = ca.generate_campioni_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Champ_sheets", lang)(SAMPLES)
    pdf_builder(g, "build_index_Campioni", lang)(SAMPLES, PLT)
    pdf_builder(g, "build_index_Casse", lang)(BOXES, PLT)
    pdf_builder(g, "build_box_labels_Campioni", lang)(BOXES, PLT)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    g = do.generate_documentazione_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Documentazione_sheets", lang)(DOCS)
    pdf_builder(g, "build_index_Documentazione", lang)(DOCS, PLT)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)
    g = il.generate_reperti_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Invlap_sheets", lang)(STONES)       # crashed: Image('') without a custom logo
    files = _pdfs(out)
    assert len(files) == 7
    if lang == "pl":
        assert _uses_cambria(files)


# --------------------------------------------------------------------------- Pottery / Fauna / UT
def test_pottery_photo_lists(home, monkeypatch):
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    g = po.generate_POTTERY_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    rows = [[PLT, "1", "2", "A", "2026", "7", AMP, "15", str(home / "missing.png"), "F1; F2", "D1"],
            ["None"] * 9 + ["", ""]]
    g.build_index_Foto_2(rows, PLT)       # a missing thumbnail no longer aborts the list
    g.build_index_Foto(rows, PLT)
    assert _uses_cambria(_pdfs(home / "pyarchinit_PDF_folder"))


FAUNA = [["1", "5", PLT, "1", "A", "2", PLT, PLT, "2026-12-14", PLT, PLT, PLT, AMP, "Si", PLT, PLT, "10", 2,
          PLT, PLT, "[['Bos', 'NR 3']]", "[['femur', 'GL', '200']]", PLT, PLT, 0, PLT, PLT, PLT, PLT, PLT, PLT,
          PLT, PLT, PLT, AMP, PLT],
         ["2"] + [""] * 16 + [0] + [""] * 6 + [0] + [""] * 11]
UT = [["Projekt " + PLT, "12", "a", PLT, AMP, PLT] + [PLT] * 35
      + [40, PLT, "GPS", 1.5, PLT, PLT, PLT, 1, PLT, PLT, PLT, 70.0, 30.0, "", "", "", ""],
      ["None"] * 41 + [None, "", "", None, "", "", "", 0, "", "", "", None, None, "", "", "", ""]]


@pytest.mark.parametrize("lang", LANGS)
def test_fauna_and_ut(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    out = home / "pyarchinit_PDF_folder"
    fa = _module("pyarchinit_exp_Faunasheet_pdf", monkeypatch)
    g = fa.generate_fauna_pdf()
    g.HOME = str(home)
    pdf_builder(g, "build_Fauna_sheets", lang)(FAUNA)
    ut = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
    monkeypatch.setattr(ut.generate_pdf, "PDF_path", str(out))
    g = ut.generate_pdf()
    g.build_UT_sheets(UT, lang=lang.upper())          # as the UT form calls it
    g.build_UT_list(UT, lang=lang.upper())
    files = _pdfs(out)
    assert len(files) == 3
    if lang in ("fr", "es", "ca", "ro", "pt", "el", "ar"):     # no UT labels of their own: English, not Italian
        assert ut.get_label("title", lang.upper()) == ut.LABELS["EN"]["title"]
    if lang == "pl":
        assert _uses_cambria(files)


@pytest.mark.parametrize("lang", LANGS)
def test_ut_analysis_report(home, monkeypatch, lang):
    """Cambria for every language (Polish/Romanian/Greek values were boxes in
    Helvetica); Arabic gets the English report — no font here draws Arabic."""
    ua = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
    if not ua.REPORTLAB_AVAILABLE:
        pytest.skip("reportlab missing")
    pot = {"total_score": 75.0, "interpretation": "Interpretacja " + PLT,
           "factor_contributions": {"site_proximity": {"score": 80, "weight": 0.3, "contribution": 24}}}
    risk = {"total_score": 45.0, "recommendations": ["Zalecenie " + AMP],
            "factor_contributions": {"urban_development": {"score": 50, "weight": 0.5, "contribution": 25}}}
    out = home / "pyarchinit_PDF_folder" / "analysis.pdf"
    ua.generate_analysis_pdf(str(out), {"progetto": PLT, "nr_ut": "3", "comune": PLT, "def_ut": AMP},
                             pot, risk, lang=lang.upper())
    assert _uses_cambria(_pdfs(out.parent))


# --------------------------------------------------------------------------- TMA
class _Rec:
    def __init__(self, value):
        self._value = value

    def __getattr__(self, key):
        if key.startswith("__"):
            raise AttributeError(key)
        return self._value


@pytest.mark.parametrize("lang", LANGS)
def test_tma_sheet_list_and_labels(home, monkeypatch, lang):
    out = home / "pyarchinit_PDF_folder"
    tm = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    monkeypatch.setattr(tm.generate_tma_pdf, "PDF_path", str(out))
    path = tm.single_TMA_pdf([_Rec(PLT + " & 1"), [_Rec(PLT), _Rec(None)], ""], lang)
    assert path and Path(path).exists()                  # the form opens the returned path
    rows = [[PLT, "1", "2", "3", PLT, PLT, AMP, PLT, PLT, "2", "10"], [PLT, "None", "", "4", "", "", "", "", "", "", ""]]
    tm.build_tma_list_pdf(str(out), rows, lang, 8, PLT, AMP)
    tl = _module("pyarchinit_tma_label_pdf", monkeypatch)
    for style in ("standard", "minimal", "detailed", "qr_minimal"):
        tl.TMALabelPDF(label_format="single_105x57", lang=lang).generate_labels(
            [_Rec(PLT), _Rec(None)], str(out / ("labels_%s.pdf" % style)), style)
    files = _pdfs(out)
    assert len(files) == 6
    if lang == "pl":
        assert _uses_cambria(files)
        assert tl.LABEL_TEXT["pl"]["cassetta"] == "Skrzynka"
        assert tm.TMA_LIST_LABELS["pl"]["headers"][2] == "JS"


# --------------------------------------------------------------------------- the forms
@pytest.mark.parametrize("path, needle", [
    ("tabs/Inv_Materiali.py", "pdf_builder(Mat_casse_pdf, 'build_index_Casse', self.L)"),
    ("tabs/Inv_Materiali.py", "build_box_labels_Finds(data_list, sito_ec, pdf_lang(self.L))"),
    ("tabs/Inv_Materiali.py", "pdf_builder(US_index_pdf, 'build_index_Foto_2', self.L)"),
    ("tabs/Campioni.py", "pdf_builder(Mat_casse_pdf, 'build_box_labels_Campioni', self.L)"),
    ("tabs/Documentazione.py", "pdf_builder(Documentazione_index_pdf, 'build_index_Documentazione', self.L)"),
    ("tabs/Inv_Lapidei.py", "pdf_builder(Invlap_pdf_sheet, 'build_Invlap_sheets', self.L)"),
    ("tabs/Tma.py", "TMALabelPDF(label_format=label_format, lang=self.L)"),
    ("tabs/Pdf_export.py", "generator.build_index_Tomba(*args, pdf_lang(self.L))"),
])
def test_forms_reach_a_builder_for_every_language(path, needle):
    assert needle in (_ROOT / path).read_text(encoding="utf-8")


def test_export_window_finds_list_has_the_sheet_columns():
    """generate_list_reperti_pdf gave 25 columns; the finds sheet reads 28."""
    src = (_ROOT / "tabs/Pdf_export.py").read_text(encoding="utf-8")
    body = src[src.index("def generate_list_reperti_pdf"):src.index("def generate_list_individui_pdf")]
    assert "# 27 - thumbnail" in body and "# 29 - drawing_id" in body
