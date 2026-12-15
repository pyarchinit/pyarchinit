"""The tomb sheet PDF in every language (14 Dec 2026).

Every language but Italian crashed with ``AttributeError:
'single_Tomba_pdf_sheet' object has no attribute 'orientamento_asse'``: the
German and English layouts (fr/es/ar/ca/pl borrowed the English one) still
read twelve fields that moved to the Individui form. Now one layout, the
Italian one, with labels per language; empty records and '&' in a text are
fine too."""
from __future__ import annotations

import io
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

RECORD = ['Stanowisko Łódź', '3', 'TB', '7', '2', 'Inhumacja', 'Opis & <grób>', 'Interpretacja',
          'Brak', 'No', 'None', 'Dobry', 'Dachówki', 'Jama', 'Pierwotna', 'Pojedynczy', 'Tak',
          "[['12', '2', 'Brąz', 'Przy głowie', 'Na zewnątrz']]", 'Opis wyposażenia', '1', '2', '1', '3',
          'IV w. p.n.e.', '10.2 m', '10.5 m', '9.8', '10.9']


@pytest.fixture()
def tomba(tmp_path, monkeypatch):
    from PIL import Image
    (tmp_path / "pyarchinit_DB_folder").mkdir()
    (tmp_path / "pyarchinit_PDF_folder").mkdir()
    Image.new("RGB", (20, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / "logo.jpg")
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    try:
        from modules.utility import pyarchinit_exp_Tombasheet_pdf as m
    except Exception as e:                          # noqa: BLE001 — fonts / qgis missing
        pytest.skip(f"Tomba PDF module not importable here: {e}")

    class _Conn:
        def logo_path(self):
            return {"logo": ""}
    monkeypatch.setattr(m, "Connection", _Conn)
    return m


@pytest.mark.parametrize("suffix", ["", "_de", "_en", "_fr", "_es", "_ar", "_ca", "_pl", "_ro", "_pt", "_el"])
def test_the_sheet_builds_in_every_language(tomba, suffix):
    from reportlab.platypus import SimpleDocTemplate, PageBreak
    elements = []
    for record in (RECORD, [None] * 28):
        sheet = tomba.single_Tomba_pdf_sheet(record)
        elements += [getattr(sheet, "create_sheet" + suffix)(), PageBreak()]
    out = io.BytesIO()
    SimpleDocTemplate(out).build(elements)
    assert out.getvalue().startswith(b"%PDF")


def test_labels_are_in_the_chosen_language(tomba):
    labels = tomba.single_Tomba_pdf_sheet.LABELS
    keys = tomba.single_Tomba_pdf_sheet._LABEL_KEYS
    assert all(len(v) == len(keys) for v in labels.values())
    assert labels["pl"][0] == "KARTA GROBU" and labels["de"][0] == "GRABFORMULAR"
    assert all(v[keys.index("gg_item")].count("%s") == 5 for v in labels.values())


LIST_RECORD = RECORD + [[['S', '1', '5']], [['S', '1', '7'], ['S', '2', '8']]]


@pytest.mark.parametrize("lang", ["it", "en", "de", "fr", "es", "ca", "ro", "pt", "el", "ar", "pl"])
def test_the_two_tomb_lists_in_every_language(tomba, tmp_path, lang):
    """Before, the form exported the lists for Italian only."""
    g = tomba.generate_tomba_pdf()
    g.PDF_path = str(tmp_path / "pyarchinit_PDF_folder")
    g.build_index_Tomba([LIST_RECORD, [None] * 28], "Stanowisko Łódź", lang)
    labels = tomba._index_labels(lang)
    for key in ("file1", "file2"):
        assert (tmp_path / "pyarchinit_PDF_folder" / labels[key]).read_bytes().startswith(b"%PDF")


def test_page_numbers_follow_the_language():
    from modules.utility.pdf_page_label import page_label
    assert page_label(1, 2, "it") == "Pag. 1 di 2"
    assert page_label(1, 2, "en") == "Page 1 of 2"
    assert page_label(3, 4, "pl") == "Str. 3 z 4"
    # Greek «Σελ. 1 από 2» since 15 Dec 2026 (drawn in Cambria); Arabic stays neutral
    assert page_label(1, 2, "el") == "Σελ. 1 από 2" and page_label(1, 2, "ar") == "1 / 2"


# --------------------------------------------------------------------------- Arabic (15 Dec 2026)
# The Arabic sheet and lists used the English labels (Cambria has no Arabic
# glyphs). Now: Arabic labels in DejaVu Sans, right to left, the lists read
# from the right; English when arabic-reshaper/python-bidi or the font miss.
AR_DESC = ("قبر فردي محفور في الصخر الطبيعي، وجد الهيكل العظمي ممددا على ظهره ورأسه نحو الغرب، "
           "ومعه جرة صغيرة ومصباح زيت قرب القدمين. الغطاء من بلاطات حجرية كبيرة مثبتة بالطين، "
           "وحالة الحفظ جيدة رغم بعض الاضطرابات في الجزء الشمالي من القبر بسبب جذور الأشجار "
           "والحيوانات الحفارة في الطبقة العليا النهائية")
AR_RECORD = list(RECORD)
AR_RECORD[0], AR_RECORD[6], AR_RECORD[7] = "موقع تل الحصن", AR_DESC + " & <x>", "قبر فردي"


def _arabic_ready():
    try:
        from modules.utility.pdf_arabic import arabic_ready
        return arabic_ready()
    except Exception:                               # noqa: BLE001
        return False


def _logical(path):
    import re
    import shutil
    import subprocess
    import unicodedata
    if not shutil.which("pdftotext"):
        return None
    text = subprocess.run(["pdftotext", "-q", str(path), "-"], capture_output=True, text=True).stdout
    text = re.sub("[‎‏‪-‮⁦-⁩]", "", unicodedata.normalize("NFKC", text))
    return " ".join(text.split())


@pytest.mark.parametrize("record", [RECORD, AR_RECORD], ids=["latin", "arabic"])
def test_arabic_sheet_and_lists(tomba, tmp_path, record):
    if not _arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi or DejaVu Sans missing")
    out = tmp_path / "pyarchinit_PDF_folder"
    g = tomba.generate_tomba_pdf()
    g.PDF_path = str(out)
    g.build_Tomba_sheets_ar([record, [None] * 28])
    g.build_index_Tomba([record + LIST_RECORD[28:], [None] * 28], record[0], "ar")
    labels = tomba._index_labels("ar")
    assert labels["file1"] == "Qaimat_al_Qubur.pdf"
    for name, word, english in (("Bitaqa_Tafonomia.pdf", "بطاقة القبر", "TOMB FORM"),
                                (labels["file1"], "قائمة القبور", "LIST OF TOMBS"),
                                (labels["file2"], "قائمة المراجع الطبقية للقبور", "STRATIGRAPHIC")):
        pdf = out / name
        assert b"DejaVu" in pdf.read_bytes(), name
        text = _logical(pdf)
        if text is None:
            continue
        assert word in text and english not in text, name
        assert "&amp;" not in text and "<b>" not in text, name
    text = _logical(out / "Bitaqa_Tafonomia.pdf")
    if text is not None and record is AR_RECORD:
        # the long description wraps top to bottom
        assert text.index("قبر فردي محفور") < text.index("العليا النهائية")


def test_arabic_tomb_list_cells(tomba):
    if not _arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi or DejaVu Sans missing")
    row = tomba.Tomba_index_pdf_sheet(LIST_RECORD)
    ar, it = row.getTable("ar"), row.getTable("it")
    assert len(ar) == len(it) == 7
    assert ar[0].style.fontName == "DejaVuAr" and ar[0].style.alignment == 2


def test_arabic_without_the_libraries_is_english(tomba, tmp_path, monkeypatch):
    import modules.utility.pdf_arabic_paragraph as pap
    monkeypatch.setattr(pap, "arabic_ready", lambda: False)
    assert tomba._index_labels("ar")["file1"] == "List_tombs.pdf"
    g = tomba.generate_tomba_pdf()
    g.PDF_path = str(tmp_path / "pyarchinit_PDF_folder")
    g.build_Tomba_sheets_ar([RECORD, [None] * 28])
    g.build_index_Tomba([LIST_RECORD, [None] * 28], RECORD[0], "ar")
    for name in ("Bitaqa_Tafonomia.pdf", "List_tombs.pdf", "List_tomb_stratigraphic_references.pdf"):
        data = (tmp_path / "pyarchinit_PDF_folder" / name).read_bytes()
        assert data.startswith(b"%PDF") and b"DejaVu" not in data, name
    text = _logical(tmp_path / "pyarchinit_PDF_folder" / "Bitaqa_Tafonomia.pdf")
    if text is not None:
        assert "TOMB FORM" in text



# --------------------------------------------------------------------------- fr, es, ca, ro, pt, el (15 Dec 2026)
# Romanian, Portuguese and Greek got the English sheet (the form sent every
# language without its own branch to build_Tomba_sheets_en) and Greek the
# English lists. Now each of the six has its own sheet and lists.
SIX = {  # sheet file, sheet title, list title
    "fr": ("Fiche_Taphonomie.pdf", "FICHE TOMBE", "LISTE DES TOMBES"),
    "es": ("Ficha_Tafonomia.pdf", "FICHA TUMBA", "LISTA DE TUMBAS"),
    "ca": ("Fitxa_Tafonomia.pdf", "FITXA TOMBA", "LLISTA DE TOMBES"),
    "ro": ("Fisa_mormant.pdf", "FIȘA MORMÂNTULUI", "LISTA MORMINTELOR"),
    "pt": ("Ficha_sepultura.pdf", "FICHA DE SEPULTURA", "LISTA DE SEPULTURAS"),
    "el": ("Deltio_tafou.pdf", "ΔΕΛΤΙΟ ΤΑΦΟΥ", "ΚΑΤΑΛΟΓΟΣ ΤΑΦΩΝ"),
}


@pytest.mark.parametrize("lang", sorted(SIX))
def test_six_languages_tomb_sheet_and_lists(tomba, tmp_path, lang):
    from modules.utility.pdf_lang_builder import pdf_builder
    out = tmp_path / "pyarchinit_PDF_folder"
    g = tomba.generate_tomba_pdf()
    g.PDF_path = str(out)
    pdf_builder(g, "build_Tomba_sheets", lang)([RECORD, [None] * 28])      # as the export window calls it
    g.build_index_Tomba([LIST_RECORD, [None] * 28], RECORD[0], lang)
    sheet, sheet_title, list_title = SIX[lang]
    labels = tomba._index_labels(lang)
    names = sorted(f.name for f in out.glob("*.pdf"))
    assert names == sorted([sheet, labels["file1"], labels["file2"]])
    assert all(n.isascii() and " " not in n for n in names)
    for name, word, english in ((sheet, sheet_title, "TOMB FORM"),
                                (labels["file1"], list_title, "LIST OF TOMBS"),
                                (labels["file2"], labels["title2"], "STRATIGRAPHIC")):
        data = (out / name).read_bytes()
        assert data.startswith(b"%PDF") and b"Cambria" in data, name
        text = _logical(out / name)
        if text is None:
            continue
        assert word in text and english not in text, (name, word)
        assert "Łódź" in text and "&amp;" not in text, name


def test_six_languages_label_tables(tomba):
    labels = tomba.single_Tomba_pdf_sheet.LABELS
    keys = tomba.single_Tomba_pdf_sheet._LABEL_KEYS
    for lang in SIX:
        assert lang in labels and lang in tomba.INDEX_LABELS
        assert len(labels[lang]) == len(keys) and len(tomba.INDEX_LABELS[lang]) == len(tomba.INDEX_KEYS)
        assert labels[lang] != labels["en"] and tomba.INDEX_LABELS[lang] != tomba.INDEX_LABELS["en"]
    assert tomba._index_labels("el")["structure"] == "Κωδικός κατασκευής"
    assert "ΣΜ" in tomba._index_labels("el")["str_item"]
    assert labels["ro"][0] == "FIȘA MORMÂNTULUI" and labels["pt"][0] == "FICHA DE SEPULTURA"


def test_the_tomb_form_reaches_every_sheet():
    from pathlib import Path as _P
    src = (_P(__file__).resolve().parents[2] / "tabs" / "Tomba.py").read_text(encoding="utf-8")
    assert "getattr(US_pdf_sheet, 'build_Tomba_sheets_' + str(self.L)[:2]," in src
