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
# arabic-reshaper / python-bidi live in the plugin's ext_libs (on sys.path in
# QGIS); tests/conftest.py is not read here (pyproject: --confcutdir=tests/sync)
if (_ROOT / "ext_libs").is_dir() and str(_ROOT / "ext_libs") not in sys.path:
    sys.path.append(str(_ROOT / "ext_libs"))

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
    if lang in ("pl", "fr", "es", "ca", "ro", "pt", "el"):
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
    arabic = "القطعة:" if _arabic_ready() else "OBJECT:"         # English without the Arabic libraries
    assert m._a5_labels(lang)["object"] == {
        "it": "OGGETTO:", "pl": "PRZEDMIOT:", "ar": arabic, "fr": "OBJET :", "es": "OBJETO:", "ca": "OBJECTE:",
        "ro": "OBIECT:", "pt": "OBJETO:", "el": "ΕΥΡΗΜΑ:", "de": "OBJEKT:"}.get(lang, "OBJECT:")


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


# --------------------------------------------------------------------------- Polish labels (14 Dec 2026)
# Samples, documentation, stone finds and the finds lists used to fall back to
# the English PDFs in Polish; now the English layout reads its labels from a
# dict with an 'en' and a 'pl' entry, so both share one layout.
def _pdf_text(path):
    import shutil
    import subprocess
    if not shutil.which("pdftotext"):
        return None
    return subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True,
                          text=True, check=False).stdout


def _polish_exports(home, monkeypatch):
    out = str(home / "pyarchinit_PDF_folder")
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = ca.generate_campioni_pdf()
    g.PDF_path = out
    calls = [(g.build_Champ_sheets_pl, (SAMPLES,), "Karta_probki.pdf"),
             (g.build_index_Campioni_pl, (SAMPLES, PLT), "Wykaz_probek.pdf"),
             (g.build_index_Casse_pl, (BOXES, PLT), "Wykaz_skrzynek_probek.pdf"),
             (g.build_box_labels_Campioni_pl, (BOXES, PLT), "Etykiety_skrzynek_probek.pdf")]
    g = do.generate_documentazione_pdf()
    g.PDF_path = out
    calls += [(g.build_Documentazione_sheets_pl, (DOCS,), "Karta_dokumentacji.pdf"),
              (g.build_index_Documentazione_pl, (DOCS, PLT), "Wykaz_dokumentacji.pdf")]
    g = il.generate_reperti_pdf()
    g.PDF_path = out
    calls += [(g.build_Invlap_sheets_pl, (STONES,), "Karta_zabytkow_kamiennych.pdf")]
    g = fi.generate_reperti_pdf()
    g.PDF_path = out
    calls += [(g.build_Finds_sheets_pl, (FINDS,), "Karta_Zabytkow.pdf"),
              (g.build_index_Finds_pl, (FINDS, PLT), "Wykaz_zabytkow.pdf"),
              (g.build_index_Casse_pl, (BOXES, PLT), "Wykaz_skrzynek.pdf"),
              (g.build_index_Foto_pl, (PHOTOS, PLT), "Wykaz_zabytkow_miniatury_"),
              (g.build_index_Foto_2_pl, (INVENTORY, PLT), "Wykaz_inwentarzowy_")]
    return calls


# a few labels of each Polish export, and English ones that must be gone
_PL_WORDS = {
    "Karta_probki.pdf": ("Karta próbki", "Rodzaj próbki", "Nr inwentarza zabytku", "Miejsce przechowywania"),
    "Wykaz_probek.pdf": ("WYKAZ PRÓBEK", "Nr próbki", "Nr skrzynki"),
    "Wykaz_skrzynek_probek.pdf": ("WYKAZ SKRZYNEK Z PRÓBKAMI", "Nr inw./Rodzaj próbki", "JS(struktura)"),
    "Etykiety_skrzynek_probek.pdf": ("Skrzynka nr", "Wykaz JS/(struktura)", "Wykaz nr inw./rodzaj próbki"),
    "Karta_dokumentacji.pdf": ("KARTA DOKUMENTACJI", "Nazwa dokumentacji", "Rysownik", "Skala"),
    "Wykaz_dokumentacji.pdf": ("WYKAZ DOKUMENTACJI", "Źródło", "Rysownik", "Uwagi"),
    "Karta_zabytkow_kamiennych.pdf": ("KAMIENNYCH", "Umiejscowienie", "D (łoże dolne)", "Szerokość",
                                      "Obróbka i stan zachowania", "Autor karty",
                                      "Autor: %s, Rok: 1999, Tytuł: Tytuł, Str.: 3, Ryc.: 1" % PLT),
    "Karta_Zabytkow.pdf": ("KARTA ZABYTKU", "Nr zabytku", "Klasa materiału", "Elementy zabytku",
                           "Odniesienia bibliograficzne", "Pomiary", "Umyty"),
    "Wykaz_zabytkow.pdf": ("WYKAZ ZABYTKÓW", "Rodzaj zabytku", "ID rysunku"),
    "Wykaz_skrzynek.pdf": ("WYKAZ SKRZYNEK", "Nr inw. / rodzaj materiału"),
    "Wykaz_zabytkow_miniatury_": ("WYKAZ INWENTARZOWY ZABYTKÓW", "Rodzaj pojemnika", "Brak w bazie danych"),
    "Wykaz_inwentarzowy_": ("WYKAZ INWENTARZOWY", "Miejsce", "Zinwent."),
}
_EN_WORDS = ("Site", "Sample", "Box", "Place of conservation", "Documentation", "Draftman", "Description",
             "Year", "Title", "Bibliography", "Material", "Container", "Washed", "Whashed", "Inventor",
             "Photo ID", "Drawing ID", "Artefact", "Filing", "Thikness", "Lenght", "Filler", "Comparision",
             "Lavorazione", "Diagnostico", "Immagine")


def test_polish_exports_have_polish_labels(home, monkeypatch):
    for build, args, name in _polish_exports(home, monkeypatch):
        build(*args)
        found = [f for f in Path(home / "pyarchinit_PDF_folder").glob("*.pdf") if f.name.startswith(name)]
        assert len(found) == 1, name
        assert _uses_cambria(found), name
        text = _pdf_text(found[0])
        if text is None:                               # no poppler here: names and fonts only
            continue
        flat = " ".join(text.split())
        assert PLT in flat, name
        for word in _PL_WORDS[name]:
            assert word in flat, (name, word)
        for word in _EN_WORDS:
            assert word not in flat, (name, word)


def test_polish_and_english_label_tables_match(monkeypatch):
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    for table in (ca.CAMP_LABELS, do.DOC_LABELS, il.INVLAP_LABELS, fi.FINDS_LABELS):
        assert set(table["pl"]) == set(table["en"])
        names = [v for k, v in table["pl"].items() if k.startswith("file_")]
        assert names and all(n.isascii() and " " not in n for n in names)
        # every %s of a formatted English string is in the Polish one too
        assert all(v.count("%s") == table["en"][k].count("%s") for k, v in table["pl"].items())
    # English text unchanged (typos included): English exports must not move
    assert ca.CAMP_LABELS["en"]["inv_no"] == "Invatary N."
    assert il.INVLAP_LABELS["en"]["length"] == "Weight" and il.INVLAP_LABELS["pl"]["length"] == "Długość"
    assert fi.FINDS_LABELS["en"]["washed"] == "Whashed"


@pytest.mark.parametrize("lang, sheet, index, words", [
    ("en", "Documentation_form.pdf", "documentation_list.pdf", ["DOCUMENTATION LIST", "Draughtsman"]),
    ("de", "Dokumentation_formular.pdf", "liste_dokumentation.pdf", ["LISTE DER DOKUMENTATION", "Zeichner"]),
])
def test_documentation_exports_speak_their_language(home, monkeypatch, lang, sheet, index, words):
    """Until 5.25.2 English and German drew the Italian sheet and list."""
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    g = do.generate_documentazione_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    getattr(g, "build_Documentazione_sheets_" + lang)(DOCS)
    getattr(g, "build_index_Documentazione_" + lang)(DOCS, PLT)
    names = sorted(f.name for f in _pdfs(home / "pyarchinit_PDF_folder"))
    assert names == sorted([sheet, index])
    for name in (sheet, index):
        text = _pdf_text(home / "pyarchinit_PDF_folder" / name)
        if text is None:
            continue
        assert "Disegnatore" not in text and AMP in text
        if name == index:
            assert all(w in text for w in words)


@pytest.mark.parametrize("lang", ["it", "de", "en", "pl"])
def test_sample_box_list_keeps_number_and_markup(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    g = ca.generate_campioni_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    pdf_builder(g, "build_index_Casse", lang)([["<b>1234</b>", " N.inv:1/" + AMP, "Area:1", AMP]], PLT)
    (f,) = _pdfs(home / "pyarchinit_PDF_folder")
    text = _pdf_text(f)
    if text is not None:
        assert "1234" in text and AMP in text and "<b>" not in text


def test_ut_analysis_labels_speak_polish():
    from modules.analysis.ut_labels import UTAnalysisLabels as L
    pl = L.get_labels("pl")
    assert pl["headers"]["potential_section"] == "Potencjał archeologiczny"
    assert pl["pdf"]["report_title"] == "Raport z analizy archeologicznej"
    assert L.get_score_level(85, "PL") == "Bardzo wysoki"
    for name in ("HEADERS", "POTENTIAL_FACTORS", "RISK_FACTORS", "HEATMAP_METHODS", "SCORE_LEVELS",
                 "UI_LABELS", "METHODOLOGY", "PDF_LABELS"):
        table = getattr(L, name)
        assert set(table["EN"]) <= set(table["PL"]), name
    # Romanian, Portuguese and Greek have their own tables since 5.25.4
    for lang in ("RO", "PT", "EL"):
        assert L.get_labels(lang)["headers"] != L.HEADERS["EN"], lang


def test_ut_analysis_report_in_polish(home, monkeypatch):
    ua = _module("pyarchinit_exp_UT_analysis_pdf", monkeypatch)
    if not ua.REPORTLAB_AVAILABLE:
        pytest.skip("reportlab missing")
    pot = {"total_score": 75.0, "interpretation": "Interpretacja " + PLT,
           "factor_contributions": {"site_proximity": {"score": 80, "weight": 0.3, "contribution": 24}}}
    risk = {"total_score": 45.0, "recommendations": ["Zalecenie"],
            "factor_contributions": {"urban_development": {"score": 50, "weight": 0.5, "contribution": 25}}}
    out = home / "pyarchinit_PDF_folder" / "analysis.pdf"
    ua.generate_analysis_pdf(str(out), {"progetto": PLT, "nr_ut": "3", "comune": PLT, "provincia": "X"},
                             pot, risk, lang="PL")
    text = _pdf_text(out)
    if text is None:
        pytest.skip("pdftotext missing")
    flat = " ".join(text.split())
    for word in ("Raport z analizy archeologicznej", "Gmina:", "Prowincja:", "Czynnik", "Wynik", "Waga",
                 "Bliskość znanych stanowisk", "24.0 pkt", "Metodyka", "Potencjał:", "Uwaga:"):
        assert word in flat, word
    for word in ("Comune", "Provincia", "Factor", "punti", "Potenziale", "Rischio", "Nota:", "UT Analysis Module"):
        assert word not in flat, word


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
    if lang in ("fr", "es", "ca", "ro", "pt", "el"):     # own UT labels since 5.25.4
        assert ut.get_label("title", lang.upper()) != ut.LABELS["EN"]["title"]
    if lang == "ar":                                    # Arabic via LABELS_AR; get_label stays English
        assert ut.get_label("title", "AR") == ut.LABELS["EN"]["title"]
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


# --------------------------------------------------------------------------- finds sheet / box list layout (15 Dec 2026)
# The finds sheet had fixed row heights: a long description, many elements or
# references ran over the rows below. The box list's first column was 20 pt:
# «Nr.» and the box number wrapped letter by letter. Values went into the
# Paragraphs raw: '<b>&x' crashed the export.
XS = "<b>&x"
SHEET_BUILDERS = ("create_sheet", "create_sheet_de", "create_sheet_en", "create_sheet_pl")


def _long_find(desc_words=230, n_elements=15, n_refs=10):
    desc = "Frammento " + XS + " " + " ".join("parola%d" % k for k in range(desc_words))
    elements = [["elemento%d" % k, "n", str(k)] for k in range(n_elements)]
    refs = [["Autore%d" % k, "1999", "Un titolo molto lungo di una pubblicazione sui materiali %d" % k,
             "p. %d" % k, "fig. %d" % k] for k in range(n_refs)]
    rec = _finds_rec("Sito " + XS)
    rec[6], rec[14], rec[16] = desc, repr(elements), repr(refs)
    rec[15] = repr([["Misura%d" % k, "cm", str(k)] for k in range(8)])
    rec[17] = repr([["tecnologia%d" % k, "esterna", "n", "n", str(k)] for k in range(6)])
    return rec


def _sheet_cells(table):
    """(row, paragraph, width, row height) of every single-row cell."""
    spans = {tuple(c[1]): tuple(c[2]) for c in table._spanCmds}
    W, H = table._colWidths, table._argH
    for r, row in enumerate(table._cellvalues):
        for c, v in enumerate(row):
            c1, r1 = spans.get((c, r), (c, r))
            if r1 == r and hasattr(v, "wrap") and not hasattr(v, "drawWidth"):
                yield r, v, sum(W[c:c1 + 1]) - 12, H[r]


@pytest.mark.parametrize("builder", SHEET_BUILDERS)
def test_finds_sheet_rows_grow_with_their_text(home, monkeypatch, builder):
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    table = getattr(m.single_Finds_pdf_sheet(_long_find()), builder)()
    cells = list(_sheet_cells(table))
    assert len(cells) > 15
    for r, par, width, height in cells:
        assert par.wrap(width, 1e7)[1] <= height, (builder, r)      # no text over the next row
    short = getattr(m.single_Finds_pdf_sheet(_finds_rec(PLT)), builder)()
    assert short._argH[0] == 30 and short._argH[6] >= 220           # the usual header and description box
    assert sum(short._argH) < 686                                    # one A4 page


@pytest.mark.parametrize("lang", ["it", "de", "en", "pl", "fr"])
def test_finds_sheet_long_record_and_markup_in_values(home, monkeypatch, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = m.generate_reperti_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    pdf_builder(g, "build_Finds_sheets", lang)([_long_find()])
    (pdf,) = _pdfs(home / "pyarchinit_PDF_folder")
    text = _pdf_text(pdf)
    if text is None:
        pytest.skip("pdftotext missing")
    assert XS in text
    assert "elemento14" in text and "Autore9" in text and "parola229" in text


@pytest.mark.parametrize("builder", ["build_Finds_sheets", "build_Finds_sheets_de",
                                     "build_Finds_sheets_en", "build_Finds_sheets_pl"])
def test_finds_sheet_longer_than_a_page_is_continued(home, monkeypatch, builder):
    """A row cannot break across pages: a description of 1800 words and 90
    elements go on in rows below instead of failing with LayoutError."""
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = m.generate_reperti_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    getattr(g, builder)([_long_find(desc_words=1800, n_elements=90)])
    (pdf,) = _pdfs(home / "pyarchinit_PDF_folder")
    text = _pdf_text(pdf)
    if text is not None:
        assert "parola0" in text and "parola1799" in text and "elemento89" in text


@pytest.mark.parametrize("lang, label", [("it", "N."), ("de", "Nr."), ("en", "Nr."), ("pl", "Nr"), ("ca", "Núm."),
                                         ("pt", "N.º"), ("el", "Αρ.")])
def test_box_list_number_column_is_wide_enough(home, monkeypatch, lang, label):
    from modules.utility.pdf_lang_builder import pdf_builder
    m = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = m.generate_reperti_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    boxes = [["<b>1234-AB</b>", "Nr.inv:1/" + XS, "Area:1,US:2", "Magazzino " + XS], ["<b>7</b>", None, None, None]]
    pdf_builder(g, "build_index_Casse", lang)(boxes, "Sito " + XS)
    (pdf,) = _pdfs(home / "pyarchinit_PDF_folder")
    text = _pdf_text(pdf)
    if text is None:
        pytest.skip("pdftotext missing")
    tokens = text.split()
    assert tokens.count(label) >= 2                      # label not cut letter by letter
    assert "1234-AB" in tokens and "7" in tokens
    assert text.count(XS) >= 3                           # title, inventory list, place
    assert "None" not in tokens


# --------------------------------------------------------------------------- Arabic (15 Dec 2026)
# Arabic PDFs used the English labels in Cambria (no Arabic glyphs). Now the
# labels are Arabic, drawn in DejaVu Sans, shaped and right to left
# (pdf_arabic); lists read from the right; a long Arabic value is broken
# into lines before it is put in visual order, so it reads top to bottom.
# Without arabic-reshaper/python-bidi or the font: English, as before.
import re as _re
import unicodedata as _ud

AR_DESC = ("عثر على هذه القطعة الفخارية في الطبقة الثانية من الحفرية بالقرب من الجدار الشمالي، "
           "وهي جزء من جرة كبيرة ذات مقبضين مزخرفة بخطوط حمراء متوازية على الكتف والبدن. "
           "يبلغ قطر الفوهة حوالي اثني عشر سنتيمترا والحالة العامة جيدة رغم وجود كسور صغيرة على الحافة. "
           "تشير الخصائص التقنية والزخرفية إلى العصر الروماني المتأخر، ويقارن هذا الشكل بأمثلة "
           "من مواقع ساحلية أخرى في المنطقة الختامية")
AR_SITE = "موقع تل الحصن"
AR_AMP = "خزف & فخار < 5 سم"
_ARABIC = _re.compile("[\u0600-\u06FF\uFB50-\uFDFF\uFE70-\uFEFF]")


def _arabic_ready():
    try:
        from modules.utility.pdf_arabic import arabic_ready
        return arabic_ready()
    except Exception:                               # noqa: BLE001
        return False


def _logical(path):
    """pdftotext of an Arabic PDF, presentation forms folded (NFKC), bidi
    embedding marks (added by pdftotext) dropped."""
    text = _pdf_text(path)
    if text is None:
        return None
    text = _re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", _ud.normalize("NFKC", text))
    return " ".join(text.split())


def _arabic_records():
    f = _finds_rec(AR_SITE)
    f[6], f[11], f[5], f[3] = AR_DESC, AR_AMP, AR_AMP, "جرة"
    f[14] = "[['حافة', 'عدد', '2']]"
    f[16] = "[['أحمد', '1999', 'الفخار الروماني', '3', '2']]"
    a5 = list(A5[0])
    a5[1], a5[6], a5[5], a5[3] = AR_SITE, AR_DESC, AR_AMP, "جرة"
    sample = [AR_SITE, "5", "فحم", AR_DESC + " " + AR_AMP, "1", "2", "12", AR_AMP, "3"]
    doc = [AR_SITE, "مخطط 1", "2026-12-14", "Pianta", "PH", "1:20", "رسام", AR_DESC, AR_AMP]
    stone = list(STONES[0])
    stone[1], stone[14], stone[15] = AR_SITE, AR_DESC, AR_AMP
    boxes = [["<b>3</b>", "Nr.inv:1/جرة,Nr.inv:2/" + AR_AMP, "Area:1,US:2", AR_AMP], BOXES[1]]
    photo = [AR_SITE, "7", "", "2", "جرة", "العصر الروماني", AR_AMP, "صندوق", "3", "F1; F2", "D1"]
    inventory = [AR_SITE, "12", "1", "2", "جرة", "Si", "7", "صندوق", "3", AR_AMP, "2026", "F1", "D1"]
    return dict(finds=[f] + FINDS[1:], a5=[a5, A5[1]], samples=[sample, SAMPLES[1]], docs=[doc, DOCS[1]],
                stones=[stone, STONES[1]], boxes=boxes, photos=[photo, PHOTOS[1]],
                inventory=[inventory, INVENTORY[1]])


def _build_arabic(home, monkeypatch, R, site):
    """Every export of these modules in Arabic, the way the forms call them."""
    from modules.utility.pdf_lang_builder import pdf_builder
    out = str(home / "pyarchinit_PDF_folder")
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = fi.generate_reperti_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Finds_sheets", "ar")(R["finds"])
    pdf_builder(g, "build_index_Finds", "ar")(R["finds"], site)
    pdf_builder(g, "build_index_Casse", "ar")(R["boxes"], site)
    g.build_box_labels_Finds(R["boxes"], site, "ar")
    pdf_builder(g, "build_index_Foto", "ar")(R["photos"], site)
    pdf_builder(g, "build_index_Foto_2", "ar")(R["inventory"], site)
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    monkeypatch.setattr(a5.single_Inventario_pdf_sheet_a5, "get_first_image", lambda self: None)
    g = a5.generate_inventario_pdf_a5()
    g.PDF_path = out
    g.build_Inventario_a5(R["a5"], site, "مدرسة", "حفريات " + site, "ar")
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    g = ca.generate_campioni_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Champ_sheets", "ar")(R["samples"])
    pdf_builder(g, "build_index_Campioni", "ar")(R["samples"], site)
    pdf_builder(g, "build_index_Casse", "ar")(R["boxes"], site)
    pdf_builder(g, "build_box_labels_Campioni", "ar")(R["boxes"], site)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    g = do.generate_documentazione_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Documentazione_sheets", "ar")(R["docs"])
    pdf_builder(g, "build_index_Documentazione", "ar")(R["docs"], site)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)
    g = il.generate_reperti_pdf()
    g.PDF_path = out
    pdf_builder(g, "build_Invlap_sheets", "ar")(R["stones"])
    return {f.name: f for f in _pdfs(out)}


# file → an Arabic label it must show, the English label it replaced
_AR_FILES = {
    "Bitaqa_Mawad.pdf": ("بطاقة القطعة الأثرية", "Artefact Card"),
    "Qaimat_al_Mawad.pdf": ("قائمة المواد", "LIST MATERIAL"),
    "Qaimat_al_Sanadiq.pdf": ("قائمة الصناديق", "BOX LIST"),
    "Mulsaqat_Sanadiq_al_Mawad.pdf": ("مكان الحفظ", "Storage location"),
    "Qaimat_al_Qita_suwar_": ("قائمة جرد القطع الأثرية", "INVENTORY LIST ARTIFACTS"),
    "Qaimat_al_Jard_": ("قائمة الجرد", "INVENTORY LIST"),
    "scheda_Inventario_A5.pdf": ("القطعة:", "OBJECT:"),
    "Bitaqat_al_Ayyina.pdf": ("بطاقة العينة", "Sample Form"),
    "Qaimat_al_Ayyinat.pdf": ("قائمة العينات", "SAMPLE LIST"),
    "Qaimat_Sanadiq_al_Ayyinat.pdf": ("قائمة صناديق العينات", "LIST BOX SAMPLES"),
    "Mulsaqat_Sanadiq_al_Ayyinat.pdf": ("صندوق رقم", "Box N."),
    "Bitaqat_al_Tawthiq.pdf": ("بطاقة التوثيق", "DOCUMENTATION FORM"),
    "Qaimat_al_Tawthiq.pdf": ("قائمة التوثيق", "DOCUMENTATION LIST"),
    "Bitaqat_al_Qita_al_Hajariyya.pdf": ("بطاقة القطع الحجرية", "STONE FORM"),
}


def _one(files, prefix):
    found = [f for name, f in files.items() if name.startswith(prefix)]
    assert len(found) == 1, (prefix, sorted(files))
    return found[0]


@pytest.mark.parametrize("arabic_values", [False, True])
def test_arabic_exports_have_arabic_labels_right_to_left(home, monkeypatch, arabic_values):
    if not _arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi or DejaVu Sans missing")
    R = _arabic_records() if arabic_values else dict(
        finds=FINDS, a5=A5, samples=SAMPLES, docs=DOCS, stones=STONES, boxes=BOXES, photos=PHOTOS,
        inventory=INVENTORY)
    files = _build_arabic(home, monkeypatch, R, AR_SITE if arabic_values else PLT)
    assert len(files) == len(_AR_FILES), sorted(files)
    for prefix, (arabic, english) in _AR_FILES.items():
        pdf = _one(files, prefix)
        assert b"DejaVu" in pdf.read_bytes(), prefix
        text = _logical(pdf)
        if text is None:                           # no poppler: fonts only
            continue
        assert _ARABIC.search(text), prefix
        assert arabic in text, (prefix, arabic)
        assert english not in text, (prefix, english)
        assert "<b>" not in text and "&amp;" not in text, prefix
    text = _logical(_one(files, "Bitaqa_Mawad.pdf"))
    if text is None or not arabic_values:
        return
    # the long description: every word there, the first line first
    assert "عثر على هذه" in text and "المنطقة الختامية" in text
    assert text.index("عثر على هذه") < text.index("المنطقة الختامية")
    assert "خزف & فخار" in text                     # '&' kept as text, not markup


def test_arabic_lists_read_from_the_right(home, monkeypatch):
    """One row per record: the first column is the rightmost one."""
    if not _arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi or DejaVu Sans missing")
    from reportlab.platypus import Table
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    g = fi.generate_reperti_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    seen = []
    monkeypatch.setattr(fi.SimpleDocTemplate, "build",
                        lambda self, flow, **kw: seen.extend(x for x in flow if isinstance(x, Table)))
    g.build_index_Finds_ar(FINDS, PLT)
    g.build_index_Finds_en(FINDS, PLT)
    ar, en = seen
    assert ar._colWidths[-1] == en._colWidths[0] and len(ar._colWidths) == len(en._colWidths)
    assert ar._cellvalues[0][-1].text != en._cellvalues[0][0].text      # Arabic label
    assert "12" in ar._cellvalues[0][-1].text                           # inventory number, rightmost
    assert ar.hAlign == "RIGHT" and en.hAlign == "LEFT"


def test_arabic_paragraph_lines_and_bold():
    if not _arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi or DejaVu Sans missing")
    from modules.utility.pdf_arabic_paragraph import ar_wrap_markup, ar_paragraph
    from reportlab.lib.styles import getSampleStyleSheet
    out = ar_wrap_markup("<b>الموقع</b><br/>" + AR_DESC + "<br/>12 &amp; 13", 150, 7)
    lines = out.split("<br/>")
    assert lines[0].startswith("<b>") and lines[0].endswith("</b>")    # label line stays bold
    assert len(lines) > 4 and lines[-1] == "12 &amp; 13"               # Latin line untouched
    assert all(_ARABIC.search(l) for l in lines[1:-1])
    # visual order is the logical one reversed: the value starts on its
    # first line and ends on its last one (top to bottom)
    logical = [_ud.normalize("NFKC", l)[::-1] for l in lines[1:-1]]
    assert logical[0].startswith("عثر على") and logical[-1].endswith("الختامية")
    p = ar_paragraph("<b>الوصف</b><br/>" + AR_DESC, getSampleStyleSheet()["Normal"])
    w1, h1 = p.wrap(150, 1e6)
    w2, h2 = p.wrap(400, 1e6)
    assert h1 > h2                                   # broken again at the new width


def test_arabic_falls_back_to_english_without_the_libraries(home, monkeypatch):
    """No arabic-reshaper/python-bidi or no font: the English labels in
    Cambria, as before 5.25.3, and every export still written."""
    import modules.utility.pdf_arabic_paragraph as pap
    monkeypatch.setattr(pap, "arabic_ready", lambda: False)
    files = _build_arabic(home, monkeypatch, dict(
        finds=FINDS, a5=A5, samples=SAMPLES, docs=DOCS, stones=STONES, boxes=BOXES, photos=PHOTOS,
        inventory=INVENTORY), PLT)
    assert len(files) == 14, sorted(files)
    for f in files.values():
        assert b"DejaVu" not in f.read_bytes(), f.name
    for name, english in (("Sample_form.pdf", "Sample Form"), ("documentation_list.pdf", "DOCUMENTATION LIST"),
                          ("Stone_form.pdf", "STONE FORM"), ("List Material.pdf", "LIST MATERIAL"),
                          ("list_box_material.pdf", "Storage location"), ("scheda_Inventario_A5.pdf", "OBJECT:")):
        assert name in files, (name, sorted(files))
        text = _pdf_text(files[name])
        if text is not None:
            assert english in " ".join(text.split()), name
            assert not _ARABIC.search(text), name



# --------------------------------------------------------------------------- fr, es, ca, ro, pt, el (15 Dec 2026)
# These six languages got the English PDFs (the finds sheet's fr/es/ca
# methods were English copies): now every export of these modules has its own
# labels, in Cambria (ș ț and Greek), with an ASCII file name in the language.
SIX = ["fr", "es", "ca", "ro", "pt", "el"]


def _six_exports(home, monkeypatch, lang):
    """key -> (builder, args) of every export of these modules, as the forms call them."""
    from modules.utility.pdf_lang_builder import pdf_builder
    out = str(home / "pyarchinit_PDF_folder")
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    monkeypatch.setattr(a5.single_Inventario_pdf_sheet_a5, "get_first_image", lambda self: None)
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)

    def gen(m, cls):
        g = getattr(m, cls)()
        g.PDF_path = out
        return g

    f, c, d = gen(fi, "generate_reperti_pdf"), gen(ca, "generate_campioni_pdf"), gen(do, "generate_documentazione_pdf")
    return {
        "finds_sheet": lambda: pdf_builder(f, "build_Finds_sheets", lang)(FINDS),
        "finds_list": lambda: pdf_builder(f, "build_index_Finds", lang)(FINDS, PLT),
        "finds_boxes": lambda: pdf_builder(f, "build_index_Casse", lang)(BOXES, PLT),
        "finds_labels": lambda: f.build_box_labels_Finds(BOXES, PLT, lang),
        "finds_foto": lambda: pdf_builder(f, "build_index_Foto", lang)(PHOTOS, PLT),
        "finds_foto2": lambda: pdf_builder(f, "build_index_Foto_2", lang)(INVENTORY, PLT),
        "a5": lambda: gen(a5, "generate_inventario_pdf_a5").build_Inventario_a5(A5, PLT, "L", "R", lang),
        "camp_sheet": lambda: pdf_builder(c, "build_Champ_sheets", lang)(SAMPLES),
        "camp_list": lambda: pdf_builder(c, "build_index_Campioni", lang)(SAMPLES, PLT),
        "camp_boxes": lambda: pdf_builder(c, "build_index_Casse", lang)(BOXES, PLT),
        "camp_labels": lambda: pdf_builder(c, "build_box_labels_Campioni", lang)(BOXES, PLT),
        "doc_sheet": lambda: pdf_builder(d, "build_Documentazione_sheets", lang)(DOCS),
        "doc_list": lambda: pdf_builder(d, "build_index_Documentazione", lang)(DOCS, PLT),
        "stone_sheet": lambda: pdf_builder(gen(il, "generate_reperti_pdf"), "build_Invlap_sheets", lang)(STONES),
    }


# export -> a label of each language and the English one it replaced
_SIX_WORDS = {
    "finds_sheet": ({"fr": "FICHE MOBILIER", "es": "FICHA DE MATERIAL", "ca": "FITXA DE MATERIAL",
                     "ro": "FIȘA ARTEFACTULUI", "pt": "FICHA DE ACHADO", "el": "ΔΕΛΤΙΟ ΕΥΡΗΜΑΤΟΣ"}, "Artefact Card"),
    "finds_list": ({"fr": "LISTE DU MOBILIER", "es": "LISTA DE MATERIALES", "ca": "LLISTA DE MATERIALS",
                    "ro": "LISTA MATERIALELOR", "pt": "LISTA DE MATERIAIS", "el": "ΚΑΤΑΛΟΓΟΣ ΕΥΡΗΜΑΤΩΝ"},
                   "LIST MATERIAL"),
    "finds_boxes": ({"fr": "LISTE DES CAISSES", "es": "LISTA DE CAJAS", "ca": "LLISTA DE CAIXES",
                     "ro": "LISTA CUTIILOR", "pt": "LISTA DE CAIXAS", "el": "ΚΑΤΑΛΟΓΟΣ ΚΙΒΩΤΙΩΝ"}, "BOX LIST"),
    "finds_labels": ({"fr": "Lieu de conservation", "es": "Lugar de conservación", "ca": "Lloc de conservació",
                      "ro": "Loc de păstrare", "pt": "Local de conservação", "el": "ΚΙΒΩΤΙΟ"}, "Storage location"),
    "finds_foto": ({"fr": "INVENTAIRE DU MOBILIER", "es": "INVENTARIO DE HALLAZGOS", "ca": "INVENTARI DE TROBALLES",
                    "ro": "INVENTARUL ARTEFACTELOR", "pt": "INVENTÁRIO DOS ACHADOS",
                    "el": "ΚΑΤΑΛΟΓΟΣ ΑΠΟΓΡΑΦΗΣ ΕΥΡΗΜΑΤΩΝ"}, "INVENTORY LIST ARTIFACTS"),
    "finds_foto2": ({"fr": "LISTE D'INVENTAIRE", "es": "LISTA DE INVENTARIO", "ca": "LLISTA D'INVENTARI",
                     "ro": "LISTA DE INVENTAR", "pt": "LISTA DE INVENTÁRIO", "el": "ΚΑΤΑΛΟΓΟΣ ΑΠΟΓΡΑΦΗΣ"},
                    "INVENTORY LIST"),
    "a5": ({"fr": "OBJET :", "es": "OBJETO:", "ca": "OBJECTE:", "ro": "OBIECT:", "pt": "OBJETO:",
            "el": "ΕΥΡΗΜΑ:"}, "OBJECT:"),
    "camp_sheet": ({"fr": "Fiche échantillon", "es": "Ficha de muestra", "ca": "Fitxa de mostra",
                    "ro": "Fișa eșantionului", "pt": "Ficha de amostra", "el": "Δελτίο δείγματος"}, "Sample Form"),
    "camp_list": ({"fr": "LISTE DES ÉCHANTILLONS", "es": "LISTA DE MUESTRAS", "ca": "LLISTA DE MOSTRES",
                   "ro": "LISTA EȘANTIOANELOR", "pt": "LISTA DE AMOSTRAS", "el": "ΚΑΤΑΛΟΓΟΣ ΔΕΙΓΜΑΤΩΝ"},
                  "SAMPLE LIST"),
    "camp_boxes": ({"fr": "LISTE DES CAISSES D'ÉCHANTILLONS", "es": "LISTA DE CAJAS DE MUESTRAS",
                    "ca": "LLISTA DE CAIXES DE MOSTRES", "ro": "LISTA CUTIILOR CU EȘANTIOANE",
                    "pt": "LISTA DE CAIXAS DE AMOSTRAS", "el": "ΚΑΤΑΛΟΓΟΣ ΚΙΒΩΤΙΩΝ ΔΕΙΓΜΑΤΩΝ"}, "LIST BOX SAMPLES"),
    "camp_labels": ({"fr": "Caisse n° 3", "es": "Caja n.º 3", "ca": "Caixa núm. 3", "ro": "Cutia nr. 3",
                     "pt": "Caixa n.º 3", "el": "Κιβώτιο αρ. 3"}, "Box N."),
    "doc_sheet": ({"fr": "FICHE DOCUMENTATION", "es": "FICHA DE DOCUMENTACIÓN", "ca": "FITXA DE DOCUMENTACIÓ",
                   "ro": "FIȘA DOCUMENTAȚIEI", "pt": "FICHA DE DOCUMENTAÇÃO", "el": "ΔΕΛΤΙΟ ΤΕΚΜΗΡΙΩΣΗΣ"},
                  "DOCUMENTATION FORM"),
    "doc_list": ({"fr": "Dessinateur", "es": "Dibujante", "ca": "Dibuixant", "ro": "Desenator",
                  "pt": "Desenhador", "el": "Σχεδιαστής"}, "Draughtsman"),
    "stone_sheet": ({"fr": "FICHE LAPIDAIRE", "es": "FICHA DE MATERIAL LAPÍDEO", "ca": "FITXA DE MATERIAL LAPIDI",
                     "ro": "FIȘA PIESEI LAPIDARE", "pt": "FICHA DE MATERIAL PÉTREO",
                     "el": "ΔΕΛΤΙΟ ΛΙΘΙΝΟΥ ΕΥΡΗΜΑΤΟΣ"}, "STONE FORM"),
}
# words of the English (or Italian) labels that no export of these languages may show
_SIX_NOT = ("Box", "Sample", "Washed", "Whashed", "Inventory", "Inventoried", "Draughtsman",
            "Storage", "Thikness", "Lenght", "Filler", "Comparision", "Lavorazione", "Diagnostico",
            "Immagine", "Description:", "Artefact", "Drawing", "Container", "Bibliography", "Elenco")


@pytest.mark.parametrize("lang", SIX)
def test_six_languages_have_their_own_labels(home, monkeypatch, lang):
    out = home / "pyarchinit_PDF_folder"
    names = {}
    for key, build in _six_exports(home, monkeypatch, lang).items():
        for f in out.glob("*.pdf"):
            f.unlink()
        build()
        (pdf,) = _pdfs(out)
        names[key] = pdf.name
        assert pdf.name.isascii() and " " not in pdf.name, (key, pdf.name)
        assert _uses_cambria([pdf]), key
        text = _pdf_text(pdf)
        if text is None:                               # no poppler here: names and fonts only
            continue
        flat = " ".join(text.split())
        own, english = _SIX_WORDS[key]
        assert own[lang] in flat, (key, own[lang])
        assert english not in flat, (key, english)
        for word in _SIX_NOT:
            assert word not in flat, (key, word)
        assert "ĄĆĘŁŃÓŚŹŻ" in flat, key                # the values too, in Cambria
        assert "<b>" not in flat and "&amp;" not in flat, key
    # one file name per export, none of them the English one
    assert len(set(names.values())) == len(names)
    assert not {"Finds_form.pdf", "List Material.pdf", "list_box.pdf", "Sample_form.pdf",
                "documentation_list.pdf", "Stone_form.pdf", "list_box_material.pdf"} & set(names.values())


def test_six_language_label_tables_match_english(monkeypatch):
    ca = _module("pyarchinit_exp_Campsheet_pdf", monkeypatch)
    do = _module("pyarchinit_exp_Documentazionesheet_pdf", monkeypatch)
    il = _module("pyarchinit_exp_Invlapsheet_pdf", monkeypatch)
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    a5 = _module("pyarchinit_exp_Inventario_A5_pdf", monkeypatch)
    for table in (ca.CAMP_LABELS, do.DOC_LABELS, il.INVLAP_LABELS, fi.FINDS_LABELS, a5.A5_LABELS):
        for lang in SIX:
            assert set(table[lang]) == set(table["en"]), lang
            assert all(v.count("%s") == table["en"][k].count("%s") for k, v in table[lang].items()), lang
            names = [v for k, v in table[lang].items() if k.startswith("file_")]
            assert all(n.isascii() and " " not in n for n in names), (lang, names)
    assert all(n.isascii() for n in fi.FINDS_SHEET_FILES.values())
    assert all(n.isascii() for n in fi.generate_reperti_pdf.BOX_LABEL_FILES.values())
    # unit codes as in pyarchinit_i18n_stratigraphic
    from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
    for lang in SIX:
        assert fi.FINDS_LABELS[lang]["su"] == UNIT_TYPE_ABBREV[lang][0] == ca.CAMP_LABELS[lang]["su"]
        assert a5.A5_LABELS[lang]["su"] == UNIT_TYPE_ABBREV[lang][0]
    # diacritics, not their look-alikes (ş ţ with cedilla)
    assert "Ș" in fi.FINDS_LABELS["ro"]["sheet_title"] and "ţ" not in str(fi.FINDS_LABELS["ro"])
    assert "Paral·lels" == il.INVLAP_LABELS["ca"]["comparisons"]


def test_greek_capitals_have_no_accents(monkeypatch):
    fi = _module("pyarchinit_exp_Findssheet_pdf", monkeypatch)
    assert fi._caps("Κιβώτιο", "el") == "ΚΙΒΩΤΙΟ"
    assert fi._caps("Caisse", "fr") == "CAISSE"
    import unicodedata
    for table in (fi.FINDS_LABELS["el"],):
        for k in ("sheet_title", "list_title", "boxes_title", "foto_title", "foto2_title"):
            caps = table[k].split("</b>")[0]
            assert "\u0301" not in unicodedata.normalize("NFD", caps), k

