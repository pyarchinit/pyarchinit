"""PDF sheets and lists of Structures, Fauna, Pottery, UT (sheet, list,
potential/risk report) and TMA (sheet, list, box labels) in French, Spanish,
Catalan, Romanian, Portuguese and Greek (15 Dec 2026).

Before: Romanian, Portuguese and Greek got the English Structure, Fauna and
Pottery sheets and the English UT report; all six got the English UT sheet
and list, TMA list and TMA labels, and the Italian TMA sheet; the fr/es/ca
UT report still printed «Comune», «Provincia», «punti», «Potenziale»,
«Rischio» and an English footer. Now each language has a label table that
drives the shared layout (as Polish and Arabic do), drawn in Cambria.

Each test builds the export, checks that a characteristic label of the
language is printed and that the English (or Italian) one is not.

Follow-up (same day, bottom of the file): own TMA sheet words in en/de/pl,
the Italian pottery builder draws the Italian sheet, pottery photo lists and
index in all 11 languages, record values escaped in every language, and the
en/de UT report without Italian words.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if (_ROOT / "ext_libs").is_dir() and str(_ROOT / "ext_libs") not in sys.path:
    sys.path.append(str(_ROOT / "ext_libs"))

SIX = ["fr", "es", "ca", "ro", "pt", "el"]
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
    for name in ("logo.jpg", "logo.png", "logo2.png"):
        Image.new("RGB", (20, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / name)
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    return tmp_path


def _module(name, monkeypatch, package="modules.utility."):
    try:
        import importlib
        m = importlib.import_module(package + name)
    except Exception as e:                          # noqa: BLE001 — fonts / qgis missing
        pytest.skip(f"{name} not importable here: {e}")
    if hasattr(m, "Connection"):
        monkeypatch.setattr(m, "Connection", _Conn)
    return m


def _pdfs(folder):
    files = sorted(Path(folder).glob("*.pdf"))
    assert files, "no PDF written"
    for f in files:
        assert f.read_bytes().startswith(b"%PDF"), f.name
    return files


def _text(path):
    """Text of the PDF, whitespace flattened (None without pdftotext)."""
    if not shutil.which("pdftotext"):
        return None
    out = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True,
                         text=True, check=False).stdout
    return " ".join(out.split())


def _speaks(path, words, not_words):
    """*path* prints every word of *words* and none of *not_words*."""
    text = _text(path)
    if text is None:
        pytest.skip("pdftotext missing")
    for word in words:
        assert word in text, (path.name, word)
    for word in not_words:
        assert word not in text, (path.name, word)
    return text


def _ascii_name(path):
    assert path.name.isascii(), path.name


def _cambria(path):
    data = path.read_bytes()
    assert b"Cambria" in data or b"cambria" in data, path.name


# --------------------------------------------------------------------------- records
# shaped like the forms' generate_list_pdf (Polish letters, '&', '<', 'None')
ST19 = [PLT, "ST", 1, "Mur", "Typ", "Def", AMP, "Interp " + PLT, "1", "2", "3", "4", "XV w.",
        "[['kamień']]", "[['cegła','3']]", "[['przecina','" + PLT + "','ST','2']]",
        "[['długość','m','2.5']]", "10.5 m", "11.2 m"]
ST19_EMPTY = [PLT, "None", 2] + ["None"] * 16
AR37 = ST19 + ["2026-12-14", "Jan Łukasz", "[['dobry','ściany']]", "12", AMP, "[['łuk','tak']]", "N",
               "Złożona", "3", "[['A','N']]", "Prostokątny", "[['ława','2']]", "Brak", "Wysoka",
               "[['ceramika','5']]", "moneta", "[['I','grób']]", 7]
AR37_EMPTY = ST19_EMPTY + ["None"] * 17 + [8]
FAUNA = [["1", "5", PLT, "1", "A", "2", PLT, PLT, "2026-12-14", PLT, PLT, PLT, AMP, "Si", PLT, PLT, "10", 2,
          PLT, PLT, "[['Bos', 'NR 3']]", "[['femur', 'GL', '200']]", PLT, PLT, 0, PLT, PLT, PLT, PLT, PLT, PLT,
          PLT, PLT, PLT, AMP, PLT],
         ["2"] + [""] * 16 + [0] + [""] * 6 + [0] + [""] * 11]
POTTERY = [["1", "A1", PLT, "2", "Fabric", "Mur", "rim", "amph", "Dressel 1", "12", "yes", "10", PLT,
            "5YR", "7.5YR", "slip", "washed", "box 3", "Roman", "good", "none", "yes",
            "10", "8", "6", "30", "20", "5", "0.5", "1.2", "2026-12-14", "2026", AMP, "yes", "no", "yes"]]
UT = [["Projekt " + PLT, "12", "a", PLT, AMP, PLT] + [PLT] * 35
      + [40, PLT, "GPS", 1.5, PLT, PLT, PLT, 1, PLT, PLT, PLT, 70.0, 30.0, "", "", "", ""],
      ["None"] * 41 + [None, "", "", None, "", "", "", 0, "", "", "", None, None, "", "", "", ""]]


class _Rec:
    def __init__(self, value):
        self._value = value

    def __getattr__(self, key):
        if key.startswith("__"):
            raise AttributeError(key)
        return self._value


# --------------------------------------------------------------------------- expected words
STRUCT = {   # sheet title, list title, sheet file, list file
    "fr": ("FICHE STRUCTURE", "LISTE DES STRUCTURES", "Fiche_Structure.pdf", "liste_structures.pdf"),
    "es": ("FICHA ESTRUCTURA", "LISTA DE ESTRUCTURAS", "Ficha_Estructura.pdf", "lista_estructuras.pdf"),
    "ca": ("FITXA ESTRUCTURA", "LLISTA D'ESTRUCTURES", "Fitxa_Estructura.pdf", "llista_estructures.pdf"),
    "ro": ("FIȘĂ STRUCTURĂ", "LISTA STRUCTURILOR", "Fisa_Structura.pdf", "lista_structuri.pdf"),
    "pt": ("FICHA DE ESTRUTURA", "LISTA DE ESTRUTURAS", "Ficha_Estrutura.pdf", "lista_estruturas.pdf"),
    "el": ("ΔΕΛΤΙΟ ΔΟΜΗΣ", "ΚΑΤΑΛΟΓΟΣ ΔΟΜΩΝ", "Deltio_Domis.pdf", "Katalogos_Domon.pdf"),
}
STRUCT_AR = {   # title and a section of the AR sheet, file
    "fr": ("FICHE STRUCTURE", "DONNÉES SPATIALES", "Fiche_Structure_AR.pdf"),
    "es": ("FICHA ESTRUCTURA", "DATOS ESPACIALES", "Ficha_Estructura_AR.pdf"),
    "ca": ("FITXA ESTRUCTURA", "DADES ESPACIALS", "Fitxa_Estructura_AR.pdf"),
    "ro": ("FIȘĂ STRUCTURĂ", "DATE SPAȚIALE", "Fisa_Structura_AR.pdf"),
    "pt": ("FICHA DE ESTRUTURA", "DADOS ESPACIAIS", "Ficha_Estrutura_AR.pdf"),
    "el": ("ΔΕΛΤΙΟ ΔΟΜΗΣ", "ΧΩΡΙΚΑ ΔΕΔΟΜΕΝΑ", "Deltio_Domis_AR.pdf"),
}
FAUNA_WORDS = {   # title, a field, file
    "fr": ("FICHE FAUNE ARCHÉOLOGIQUE", "Sondage", "fiche_Faune.pdf"),
    "es": ("FICHA DE FAUNA ARQUEOLÓGICA", "Sondeo", "ficha_Fauna.pdf"),
    "ca": ("FITXA DE FAUNA ARQUEOLÒGICA", "Sondeig", "fitxa_Fauna.pdf"),
    "ro": ("FIȘĂ FAUNĂ ARHEOLOGICĂ", "Sondaj", "fisa_Fauna.pdf"),
    "pt": ("FICHA DE FAUNA ARQUEOLÓGICA", "Sondagem", "ficha_Fauna.pdf"),
    "el": ("ΔΕΛΤΙΟ ΑΡΧΑΙΟΛΟΓΙΚΗΣ ΠΑΝΙΔΑΣ", "Τομή", "deltio_Panidas.pdf"),
}
POTTERY_WORDS = {
    "fr": ("FICHE CÉRAMIQUE", "Profondeur", "Fiche_Ceramique.pdf"),
    "es": ("FICHA CERÁMICA", "Profundidad", "Ficha_Ceramica.pdf"),
    "ca": ("FITXA CERÀMICA", "Profunditat", "Fitxa_Ceramica.pdf"),
    "ro": ("FIȘĂ CERAMICĂ", "Adâncime", "Fisa_Ceramica.pdf"),
    "pt": ("FICHA DE CERÂMICA", "Profundidade", "Ficha_Ceramica.pdf"),
    "el": ("ΔΕΛΤΙΟ ΚΕΡΑΜΙΚΗΣ", "Βάθος", "Deltio_Keramikis.pdf"),
}
UT_WORDS = {   # sheet title, unit header, list title, sheet file, list file
    "fr": ("FICHE D'UNITÉ TOPOGRAPHIQUE", "UT 12", "LISTE DES UNITÉS TOPOGRAPHIQUES", "Fiche_UT.pdf", "Liste_UT.pdf"),
    "es": ("FICHA DE UNIDAD TOPOGRÁFICA", "UT 12", "LISTA DE UNIDADES TOPOGRÁFICAS", "Ficha_UT.pdf", "Lista_UT.pdf"),
    "ca": ("FITXA D'UNITAT TOPOGRÀFICA", "UT 12", "LLISTA D'UNITATS TOPOGRÀFIQUES", "Fitxa_UT.pdf", "Llista_UT.pdf"),
    "ro": ("FIȘĂ DE UNITATE TOPOGRAFICĂ", "UT 12", "LISTA UNITĂȚILOR TOPOGRAFICE", "Fisa_UT.pdf", "Lista_UT.pdf"),
    "pt": ("FICHA DE UNIDADE TOPOGRÁFICA", "UT 12", "LISTA DE UNIDADES TOPOGRÁFICAS", "Ficha_UT.pdf", "Lista_UT.pdf"),
    "el": ("ΔΕΛΤΙΟ ΤΟΠΟΓΡΑΦΙΚΗΣ ΜΟΝΑΔΑΣ", "ΤΜ 12", "ΚΑΤΑΛΟΓΟΣ ΤΟΠΟΓΡΑΦΙΚΩΝ ΜΟΝΑΔΩΝ", "Deltio_TM.pdf",
           "Katalogos_TM.pdf"),
}
ANALYSIS_WORDS = {   # title, municipality, province, points, footer
    "fr": ("Rapport d'Analyse Archéologique", "Commune:", "Département:", "24.0 points", "module d'analyse des UT"),
    "es": ("Informe de Análisis Arqueológico", "Municipio:", "Provincia:", "24.0 puntos", "módulo de análisis de UT"),
    "ca": ("Informe d'Anàlisi Arqueològica", "Municipi:", "Província:", "24.0 punts", "mòdul d'anàlisi d'UT"),
    "ro": ("Raport de analiză arheologică", "Comună:", "Județ:", "24.0 puncte", "modul de analiză UT"),
    "pt": ("Relatório de análise arqueológica", "Concelho:", "Distrito:", "24.0 pontos", "módulo de análise UT"),
    "el": ("Αναφορά αρχαιολογικής ανάλυσης", "Δήμος:", "Νομός:", "24.0 μονάδες", "ενότητα ανάλυσης ΤΜ"),
}
TMA_WORDS = {   # sheet title, section, list title, label word, sheet file prefix
    "fr": ("FICHE TMA", "1. INFORMATIONS DE BASE", "LISTE DES TABLEAUX DU MOBILIER", "Localité:", "Fiche_TMA_"),
    "es": ("FICHA TMA", "1. INFORMACIÓN BÁSICA", "LISTA DE TABLAS DE MATERIALES", "Localidad:", "Ficha_TMA_"),
    "ca": ("FITXA TMA", "1. INFORMACIÓ BÀSICA", "LLISTA DE TAULES DE MATERIALS", "Localitat:", "Fitxa_TMA_"),
    "ro": ("FIȘĂ TMA", "1. INFORMAȚII DE BAZĂ", "LISTA TABELELOR DE MATERIALE", "Localitate:", "Fisa_TMA_"),
    "pt": ("FICHA TMA", "1. INFORMAÇÕES DE BASE", "LISTA DE TABELAS DE MATERIAIS", "Localidade:", "Ficha_TMA_"),
    "el": ("ΔΕΛΤΙΟ TMA", "1. ΒΑΣΙΚΕΣ ΠΛΗΡΟΦΟΡΙΕΣ", "ΚΑΤΑΛΟΓΟΣ ΠΙΝΑΚΩΝ", "Τοποθεσία:", "Deltio_TMA_"),
}


# --------------------------------------------------------------------------- Structures
@pytest.mark.parametrize("lang", SIX)
def test_structure_sheet_and_list(home, monkeypatch, lang):
    st = _module("pyarchinit_exp_Strutturasheet_pdf", monkeypatch)
    out = home / "pyarchinit_PDF_folder"
    g = st.generate_struttura_pdf()
    g.PDF_path = str(out)
    g.build_Struttura_sheets_lang([ST19, ST19_EMPTY], lang)       # as the Structure form calls them
    g.build_index_Struttura_lang([ST19, ST19_EMPTY], PLT, lang)
    title, list_title, sheet_file, list_file = STRUCT[lang]
    assert sorted(f.name for f in _pdfs(out)) == sorted([sheet_file, list_file])
    sheet = _speaks(out / sheet_file, [title, AMP], ["STRUCTURE FORM", "Extended dating"])
    _speaks(out / list_file, [list_title], ["STRUCTURE LIST"])
    assert "2.5 m" in sheet                                         # measure: value unit
    for f in _pdfs(out):
        _ascii_name(f)
        _cambria(f)


@pytest.mark.parametrize("lang", SIX)
def test_structure_ar_sheet(home, monkeypatch, lang):
    ar = _module("pyarchinit_exp_Struttura_AR_pdf", monkeypatch)
    out = home / "pyarchinit_PDF_folder"
    g = ar.generate_struttura_AR_pdf()
    g.PDF_path = str(out)
    path = Path(g.build_Struttura_AR_sheets_lang([AR37, AR37_EMPTY], lang))
    title, section, name = STRUCT_AR[lang]
    assert path.name == name
    _speaks(path, [title, section, AMP], ["STRUCTURE FORM", "SPATIAL DATA", "Form generated by"])
    _ascii_name(path)
    _cambria(path)


# --------------------------------------------------------------------------- Fauna / Pottery
@pytest.mark.parametrize("lang", SIX)
def test_fauna_sheet(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    fa = _module("pyarchinit_exp_Faunasheet_pdf", monkeypatch)
    g = fa.generate_fauna_pdf()
    g.HOME = str(home)
    pdf_builder(g, "build_Fauna_sheets", lang)(FAUNA)              # as the Fauna form calls it
    title, field, name = FAUNA_WORDS[lang]
    (path,) = _pdfs(home / "pyarchinit_PDF_folder")
    assert path.name == name
    _speaks(path, [title, field], ["ARCHAEOLOGICAL FAUNA RECORD", "Trench"])
    _cambria(path)


def test_fauna_form_uses_the_language_builder():
    src = (_ROOT / "tabs" / "Fauna.py").read_text(encoding="utf-8")
    assert "pdf_builder(Fauna_pdf_sheet, 'build_Fauna_sheets', self.L)(data_list)" in src
    for name in ("'ro': 'fisa_Fauna.pdf'", "'pt': 'ficha_Fauna.pdf'", "'el': 'deltio_Panidas.pdf'"):
        assert name in src


@pytest.mark.parametrize("lang", SIX)
def test_pottery_sheet(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    g = po.generate_POTTERY_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    pdf_builder(g, "build_POTTERY_sheets", lang)(POTTERY)
    title, field, name = POTTERY_WORDS[lang]
    (path,) = _pdfs(home / "pyarchinit_PDF_folder")
    assert path.name == name
    _speaks(path, [title, field], ["POTTERY FORM", "Depth"])
    if lang in ("ro", "pt", "el"):                                   # new: values escaped, Cambria
        _speaks(path, [AMP], [])
        _cambria(path)


# --------------------------------------------------------------------------- UT
@pytest.mark.parametrize("lang", SIX)
def test_ut_sheet_and_list(home, monkeypatch, lang):
    ut = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
    out = home / "pyarchinit_PDF_folder"
    monkeypatch.setattr(ut.generate_pdf, "PDF_path", str(out))
    g = ut.generate_pdf()
    g.build_UT_sheets(UT, lang=lang.upper())                         # as the UT form calls them
    g.build_UT_list(UT, lang=lang.upper())
    title, header, list_title, sheet_file, list_file = UT_WORDS[lang]
    assert sorted(f.name for f in _pdfs(out)) == sorted([sheet_file, list_file])
    _speaks(out / sheet_file, [title, header, AMP], ["TOPOGRAPHIC UNIT SHEET", "Municipality"])
    _speaks(out / list_file, [list_title], ["TOPOGRAPHIC UNITS LIST", "Total: 2 TU"])
    assert set(ut.LABELS["EN"]) <= set(ut.LABELS[lang.upper()])
    for f in _pdfs(out):
        _ascii_name(f)


@pytest.mark.parametrize("lang", ["it", "en", "de", "pl"])
def test_ut_list_header_unchanged_for_the_other_languages(monkeypatch, lang):
    ut = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
    assert ut.get_label("ut", lang.upper()) == "UT"
    assert "visibility_short" not in ut.LABELS[lang.upper()]
    assert ut.UT_LIST_FILES.get(lang.upper(), "UT_List.pdf") == ("Elenco_UT.pdf" if lang == "it" else "UT_List.pdf")


@pytest.mark.parametrize("lang", SIX)
def test_ut_analysis_report(home, monkeypatch, lang):
    ua = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
    if not ua.REPORTLAB_AVAILABLE:
        pytest.skip("reportlab missing")
    pot = {"total_score": 75.0, "interpretation": "Interp " + PLT,
           "factor_contributions": {"site_proximity": {"score": 80, "weight": 0.3, "contribution": 24},
                                    "find_density": {"score": 60, "weight": 0.2, "contribution": 12}}}
    risk = {"total_score": 45.0, "recommendations": ["Rec"],
            "factor_contributions": {"urban_development": {"score": 50, "weight": 0.5, "contribution": 25}}}
    out = home / "pyarchinit_PDF_folder" / "analysis.pdf"
    ua.generate_analysis_pdf(str(out), {"progetto": PLT, "nr_ut": "3", "comune": PLT, "provincia": "RM"},
                             pot, risk, lang=lang.upper())
    _speaks(out, list(ANALYSIS_WORDS[lang]),
            ["Archaeological Analysis Report", "Comune:", "punti", "Potenziale:", "Rischio:", "UT Analysis Module"])
    _cambria(out)


@pytest.mark.parametrize("lang", ["ro", "pt", "el"])
def test_ut_analysis_labels_have_every_key(lang):
    from modules.analysis.ut_labels import UTAnalysisLabels as L
    for name in ("HEADERS", "POTENTIAL_FACTORS", "RISK_FACTORS", "HEATMAP_METHODS", "SCORE_LEVELS",
                 "UI_LABELS", "METHODOLOGY", "PDF_LABELS"):
        table = getattr(L, name)
        assert set(table["EN"]) <= set(table[lang.upper()]), name
        assert L.get_labels(lang)[{"HEADERS": "headers", "POTENTIAL_FACTORS": "potential_factors",
                                   "RISK_FACTORS": "risk_factors", "HEATMAP_METHODS": "heatmap_methods",
                                   "SCORE_LEVELS": "score_levels", "UI_LABELS": "ui",
                                   "METHODOLOGY": "methodology", "PDF_LABELS": "pdf"}[name]] is table[lang.upper()]
    assert L.get_labels(lang)["headers"] != L.HEADERS["EN"]


# --------------------------------------------------------------------------- TMA
@pytest.mark.parametrize("lang", SIX)
def test_tma_sheet_list_and_labels(home, monkeypatch, lang):
    out = home / "pyarchinit_PDF_folder"
    tm = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    monkeypatch.setattr(tm.generate_tma_pdf, "PDF_path", str(out))
    sheet = Path(tm.single_TMA_pdf([_Rec("Sito 1"), [_Rec(PLT), _Rec(None)], ""], lang))
    rows = [[PLT, "1", "2", "3", PLT, PLT, AMP, PLT, PLT, "2", "10"], [PLT, "None", "", "4", "", "", "", "", "", "", ""]]
    tma_list = Path(tm.build_tma_list_pdf(str(out), rows, lang, 8, PLT, AMP))
    tl = _module("pyarchinit_tma_label_pdf", monkeypatch)
    labels = out / "labels_detailed.pdf"
    tl.TMALabelPDF(label_format="single_105x57", lang=lang).generate_labels(
        [_Rec(PLT), _Rec(None)], str(labels), "detailed")
    title, section, list_title, label_word, prefix = TMA_WORDS[lang]
    assert sheet.exists() and sheet.name.startswith(prefix), sheet.name   # the form opens this path
    _ascii_name(sheet)
    _speaks(sheet, [title, section], ["SCHEDA TMA", "INFORMAZIONI DI BASE", "Numero Cassetta"])
    _speaks(tma_list, [list_title], ["LIST OF ARCHAEOLOGICAL MATERIAL TABLES", "Filters:"])
    _speaks(labels, [label_word], ["Locality:", "Box:"])
    for f in (sheet, tma_list, labels):
        _cambria(f)


def test_tma_sheet_stays_italian_in_italian(home, monkeypatch):
    out = home / "pyarchinit_PDF_folder"
    tm = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    monkeypatch.setattr(tm.generate_tma_pdf, "PDF_path", str(out))
    sheet = Path(tm.single_TMA_pdf([_Rec("Sito 1"), [_Rec(PLT)], ""], "it"))
    assert sheet.name == "Scheda_TMA_Sito 1_cassetta_Sito 1.pdf"
    _speaks(sheet, ["SCHEDA TMA", "1. INFORMAZIONI DI BASE", "Numero Cassetta"], [])


# =========================================================================== follow-up, 15 Dec 2026
# The gaps found while doing the six languages: the TMA sheet was Italian in
# en/de/pl, the Italian pottery builder drew the English sheet, the pottery
# photo lists and index were English only, record values went into the
# Paragraph markup unescaped (Fauna, UT report, older Structure, Pottery and
# TMA sheets), and the en/de UT report printed «Comune», «punti», «Fattore»…
ALL = ["it", "en", "de", "pl", "fr", "es", "ca", "ro", "pt", "el", "ar"]
TAG = "<grób> & <b>A</b>"          # markup-looking value: must be printed as is


def _shows_tag(path, rtl=False):
    """*path* prints TAG as written, not escaped twice. Right to left
    (Arabic), pdftotext wraps the Latin run in bidi marks, mirrors and
    reorders the brackets of a wrapped value: look for its pieces."""
    if not rtl:
        return _speaks(path, ["<grób>", "<b>A</b>"], ["&amp;", "&lt;", "&gt;"])
    text = _speaks(path, [], ["&amp;", "&lt;", "&gt;"])
    flat = "".join(ch for ch in text if ch not in "\u202a\u202b\u202c\u202d\u202e\u200e\u200f ")
    assert "grób" in flat and "<b>A" in flat, path.name     # unescaped, both vanished
    return text


def _arabic_ready():
    from modules.utility.pdf_arabic import arabic_ready
    return arabic_ready()


TMA_OWN = {   # title, section, a label, a translated default, file prefix
    "en": ("TMA SHEET", "1. BASIC INFORMATION", "Box number", "archaeological excavation", "TMA_Sheet_Sito 1_box_"),
    "de": ("TMA-FORMULAR", "1. GRUNDDATEN", "Kistennummer", "archäologische Ausgrabung",
           "TMA_Formular_Sito 1_Kiste_"),
    "pl": ("KARTA TMA", "1. INFORMACJE PODSTAWOWE", "Numer skrzynki", "wykopaliska archeologiczne",
           "Karta_TMA_Sito 1_skrzynka_"),
}


@pytest.mark.parametrize("lang", ["en", "de", "pl"])
def test_tma_sheet_has_its_own_words_in_en_de_pl(home, monkeypatch, lang):
    out = home / "pyarchinit_PDF_folder"
    tm = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    monkeypatch.setattr(tm.generate_tma_pdf, "PDF_path", str(out))
    sheet = Path(tm.single_TMA_pdf([_Rec("Sito 1"), [_Rec(PLT)], ""], lang))
    title, section, label, default, prefix = TMA_OWN[lang]
    assert sheet.exists() and sheet.name.startswith(prefix), sheet.name
    _ascii_name(sheet)
    _speaks(sheet, [title, section, label, default],
            ["SCHEDA TMA", "INFORMAZIONI DI BASE", "Numero Cassetta", "scavo archeologico", "Magazzino"])
    if lang == "pl":
        _cambria(sheet)


def test_tma_sheet_labels_cover_the_whole_layout():
    import importlib
    tm = importlib.import_module("modules.utility.pyarchinit_exp_Tmasheet_pdf")
    keys = set(tm.TMA_SHEET_LABELS["fr"])
    for lang in ("en", "de", "pl", "fr", "es", "ca", "ro", "pt", "el"):
        assert set(tm.TMA_SHEET_LABELS[lang]) == keys, lang
        assert lang in tm.TMA_SHEET_FILES
    assert "ar" not in tm.TMA_SHEET_LABELS          # Arabic keeps its own table


def test_italian_pottery_builder_draws_the_italian_sheet(home, monkeypatch):
    from modules.utility.pdf_lang_builder import pdf_builder
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    g = po.generate_POTTERY_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    pdf_builder(g, "build_POTTERY_sheets", "it")(POTTERY)
    (path,) = _pdfs(home / "pyarchinit_PDF_folder")
    assert path.name == "Scheda_Ceramica.pdf"
    # the Italian layout is in Helvetica (no ł): check the escaped part only
    _speaks(path, ["SCHEDA CERAMICA", "Profondità", "Diametro Orlo", "Ceramika & szk", "< 5 cm"],
            ["POTTERY FORM", "Depth", "Site"])


LIST_WORDS = {   # photo list title, a column label
    "it": ("Elenco foto ceramica", "Settore"), "en": ("List photo pottery", "Sector"),
    "de": ("Fotoliste Keramik", "Sektor"), "pl": ("Wykaz zdjęć ceramiki", "Rysunek"),
    "fr": ("Liste des photos de céramique", "Secteur"), "es": ("Lista de fotos de cerámica", "Dibujo"),
    "ca": ("Llista de fotos de ceràmica", "Dibuix"), "ro": ("Lista fotografiilor ceramicii", "Desen"),
    "pt": ("Lista de fotografias de cerâmica", "Desenho"), "el": ("Κατάλογος φωτογραφιών κεραμικής", "Σχέδιο"),
}


@pytest.mark.parametrize("lang", ALL)
def test_pottery_photo_lists_and_index_speak_every_language(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    out = home / "pyarchinit_PDF_folder"
    g = po.generate_POTTERY_pdf()
    g.PDF_path = str(out)
    rows = [[PLT, "1", "2", "A", "2026", "7", TAG, "15", str(home / "missing.png"), "F1; F<2>", "D1"],
            ["None"] * 9 + ["", ""]]
    if lang == "it":                       # the bare builder follows the QGIS language
        made = [g.build_index_Foto_2(rows, PLT, "it"), g.build_index_Foto(rows, PLT, "it"),
                g.build_index_POTTERY([["7", TAG, "2026"], ["8", None, None]], "x", "it")]
    else:
        made = [pdf_builder(g, "build_index_Foto_2", lang)(rows, PLT),
                pdf_builder(g, "build_index_Foto", lang)(rows, PLT),
                pdf_builder(g, "build_index_POTTERY", lang)([["7", TAG, "2026"], ["8", None, None]], "x")]
    assert sorted(Path(p).name for p in made) == [f.name for f in _pdfs(out)]
    for path in map(Path, made):
        _ascii_name(path)
        text = _shows_tag(path, rtl=lang == "ar")
        assert "None" not in text, path.name
        if lang == "ar" and _arabic_ready():
            assert b"DejaVu" in path.read_bytes(), path.name
            assert "Pottery ID" not in text and "List photo" not in text
        else:
            _cambria(path)
    if lang in LIST_WORDS:
        title, label = LIST_WORDS[lang]
        english = [] if lang == "en" else ["List photo pottery", "Pottery ID", "Drawing", "Year"]
        _speaks(Path(made[1]), [title, label], english)


def test_pottery_lists_default_to_the_qgis_language(home, monkeypatch):
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    import modules.utility.pdf_page_label as pl
    monkeypatch.setattr(pl, "current_language", lambda: "de")
    g = po.generate_POTTERY_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    path = Path(g.build_index_Foto([[PLT, "1", "2", "A", "2026", "7", "", "15", "", "", ""]], PLT))
    assert path.name.startswith("Fotoliste Keramik_")
    _speaks(path, ["Fotoliste Keramik", "Fundort"], ["List photo pottery"])
    labels = po.POTTERY_LIST_LABELS
    assert all(set(labels[k]) == set(labels["en"]) for k in labels)
    assert set(labels) == set(ALL)


TAG_POTTERY = [POTTERY[0][:5] + [TAG] + POTTERY[0][6:32] + [TAG] + POTTERY[0][33:],
               ["2"] + [None] * 35]


@pytest.mark.parametrize("lang", ALL)
def test_record_values_are_escaped_everywhere(home, monkeypatch, lang):
    """A value like «<grób> & <b>A</b>» is printed as written (it vanished,
    turned bold or broke the export), in every language, never escaped twice."""
    from modules.utility.pdf_lang_builder import pdf_builder
    out = home / "pyarchinit_PDF_folder"
    # Fauna
    fa = _module("pyarchinit_exp_Faunasheet_pdf", monkeypatch)
    g = fa.generate_fauna_pdf()
    g.HOME = str(home)
    record = list(FAUNA[0])
    record[12] = record[34] = TAG
    pdf_builder(g, "build_Fauna_sheets", lang)([record])
    # Pottery sheet (the older layouts too), with a row of None
    po = _module("pyarchinit_exp_POTTERYsheet_pdf", monkeypatch)
    gp = po.generate_POTTERY_pdf()
    gp.PDF_path = str(out)
    pdf_builder(gp, "build_POTTERY_sheets", lang)(TAG_POTTERY)
    # Structure sheet and list (older layouts: it/en/de/fr/es/ca/pl)
    st = _module("pyarchinit_exp_Strutturasheet_pdf", monkeypatch)
    gs = st.generate_struttura_pdf()
    gs.PDF_path = str(out)
    rec = list(ST19)
    rec[3] = rec[6] = TAG
    gs.build_Struttura_sheets_lang([rec, ST19_EMPTY], lang)
    gs.build_index_Struttura_lang([rec, ST19_EMPTY], PLT, lang)
    # TMA sheet (definition header and value paragraphs)
    tm = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    monkeypatch.setattr(tm.generate_tma_pdf, "PDF_path", str(out))
    tm.single_TMA_pdf([_Rec("Sito 1"), [_Rec(TAG)], ""], lang)
    # UT potential/risk report: interpretation and recommendations
    ua = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
    ua.generate_analysis_pdf(str(out / "analysis.pdf"), {"progetto": "P", "nr_ut": "3", "comune": "C"},
                             {"total_score": 75.0, "interpretation": TAG, "factor_contributions": {}},
                             {"total_score": 45.0, "recommendations": [TAG], "factor_contributions": {}},
                             lang=lang.upper())
    files = _pdfs(out)
    assert len(files) == 6, [f.name for f in files]
    for path in files:
        text = _shows_tag(path, rtl=lang == "ar")
        if path.name != "analysis.pdf":
            assert " None" not in text, path.name


ANALYSIS_OWN = {   # words that must be there, Italian/English leftovers that must not
    "it": (["Comune:", "Provincia:", "punti", "Fattore", "Potenziale:", "Rischio:", "Nota:",
            "PyArchInit - Modulo di analisi UT"], ["UT Analysis Module", "Municipality", "Factor"]),
    "en": (["Municipality:", "Province:", "points", "Factor", "Potential:", "Risk:", "Note:",
            "PyArchInit - UT Analysis Module"], ["Comune", "Provincia", "punti", "Fattore", "Potenziale",
                                                 "Rischio", "Nota:"]),
    "de": (["Gemeinde:", "Provinz:", "Punkte", "Faktor", "Potenzial:", "Risiko:", "Hinweis:",
            "PyArchInit - UT-Analysemodul"], ["Comune", "Provincia", "punti", "Fattore", "Potenziale",
                                              "Rischio", "Nota:", "Factor", "UT Analysis Module"]),
}


@pytest.mark.parametrize("lang", ["it", "en", "de"])
def test_ut_analysis_report_has_no_foreign_leftovers(home, monkeypatch, lang):
    ua = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
    pot = {"total_score": 75.0, "interpretation": "Interp",
           "factor_contributions": {"site_proximity": {"score": 80, "weight": 0.3, "contribution": 24}}}
    risk = {"total_score": 45.0, "recommendations": ["Rec"],
            "factor_contributions": {"urban_development": {"score": 50, "weight": 0.5, "contribution": 25}}}
    out = home / "pyarchinit_PDF_folder" / "analysis.pdf"
    ua.generate_analysis_pdf(str(out), {"progetto": "P", "nr_ut": "3", "comune": "C", "provincia": "RM"},
                             pot, risk, lang=lang.upper())
    words, leftovers = ANALYSIS_OWN[lang]
    _speaks(out, words, leftovers)


def test_ut_analysis_labels_complete_in_every_language():
    from modules.analysis.ut_labels import UTAnalysisLabels as L
    for name in ("HEADERS", "POTENTIAL_FACTORS", "RISK_FACTORS", "HEATMAP_METHODS", "SCORE_LEVELS",
                 "UI_LABELS", "METHODOLOGY", "PDF_LABELS"):
        table = getattr(L, name)
        keys = set().union(*(set(v) for v in table.values()))
        for lang in [l.upper() for l in ALL]:
            assert set(table[lang]) == keys, (name, lang, keys - set(table[lang]))
