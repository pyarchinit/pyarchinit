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


@pytest.mark.parametrize("suffix", ["", "_de", "_en", "_fr", "_es", "_ar", "_ca", "_pl"])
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
    assert page_label(1, 2, "el") == "1 / 2" and page_label(1, 2, "ar") == "1 / 2"
