"""UT and TMA PDF fixes of 5.25.3: whole values in the UT list, date on one
line, page numbers in the sheet's language, «<» kept in the UT sheet; a TMA
list cell taller than a page no longer stops the export (LayoutError)."""
from __future__ import annotations

import importlib
import shutil
import subprocess

import pytest


class _Conn:
    def logo_path(self):
        return {"logo": ""}


@pytest.fixture()
def home(tmp_path, monkeypatch):
    from PIL import Image
    (tmp_path / "pyarchinit_DB_folder").mkdir()
    (tmp_path / "pyarchinit_PDF_folder").mkdir()
    Image.new("RGB", (40, 20), "white").save(tmp_path / "pyarchinit_DB_folder" / "logo.jpg")
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    return tmp_path


def _module(name, monkeypatch):
    try:
        m = importlib.import_module("modules.utility." + name)
    except Exception as e:                          # noqa: BLE001 — fonts / qgis missing
        pytest.skip(f"{name} not importable here: {e}")
    if hasattr(m, "Connection"):
        monkeypatch.setattr(m, "Connection", _Conn)
    return m


def _text(path):
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext missing")
    raw = subprocess.run(["pdftotext", str(path), "-"], capture_output=True, text=True).stdout
    return " ".join(raw.split())


def _ut_record():
    rec = ["Progetto Valle del Tevere 2026", "12"] + ["x"] * 58
    rec[5] = "Villa rustica di età imperiale con fasi tardoantiche & <muri>"
    rec[9] = "Castelnuovo di Porto"
    rec[16] = "42.1234567, 12.4567890"
    rec[32] = "Età imperiale romana"
    rec[52], rec[53] = 75, 40
    return rec


@pytest.mark.parametrize("lang, page, total", [
    ("IT", "Pag. 1 di", "Totale: 2 UT"), ("EN", "Page 1 of", "Total: 2 TU"),
    ("DE", "Seite 1 von", "Gesamt: 2 TE"), ("PL", "Str. 1 z", "Razem: 2 JT"),
])
def test_ut_pdfs_whole_values_and_page_language(home, monkeypatch, lang, page, total):
    ut = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
    g = ut.generate_pdf()
    out = home / "pyarchinit_PDF_folder"
    g.PDF_path = str(out)
    rec = _ut_record()
    g.build_UT_sheets([rec], lang=lang)
    listing = g.build_UT_list([rec, rec], lang=lang)
    text = _text(listing)
    # values used to be cut at 10–25 characters: their ends were lost
    # (pdftotext reads wrapped cells line by line, so look at the ends)
    words = text.split()
    for end in ("2026", "Porto", "12.4567890", "romana", "tardoantiche"):
        assert end in words, end
    assert "<muri>" in text and page in text and total in text
    (sheet,) = [p for p in out.glob("*.pdf") if p != __import__("pathlib").Path(listing)]
    sheet_text = _text(sheet)
    assert "<muri>" in sheet_text and page in sheet_text
    assert __import__("datetime").date.today().strftime("%d/%m/%Y") in sheet_text.split()


def test_ut_header_date_on_one_line(home, monkeypatch):
    ut = _module("pyarchinit_exp_UTsheet_pdf", monkeypatch)
    g = ut.generate_pdf()
    g.PDF_path = str(home / "pyarchinit_PDF_folder")
    g.build_UT_sheets([_ut_record()], lang="IT")
    (sheet,) = (home / "pyarchinit_PDF_folder").glob("*.pdf")
    raw = subprocess.run(["pdftotext", "-layout", str(sheet), "-"], capture_output=True, text=True).stdout
    today = __import__("datetime").date.today().strftime("%d/%m/%Y")
    assert today in raw, "the date was split («15/12/202 6»)"


@pytest.mark.parametrize("lang", ["it", "en", "ar"])
def test_tma_list_with_a_cell_taller_than_a_page(home, monkeypatch, lang):
    tma = _module("pyarchinit_exp_Tmasheet_pdf", monkeypatch)
    long = " ".join(["frammento%d di parete" % i for i in range(400)])
    rows = [["Villa", "1", "12", "3", "I sec. d.C.", "Ceramica", "Comune", "Olle", long, "15", "300"],
            ["Villa", "1", "13", "4", "II sec. d.C.", "Vetro", "", "Coppe", "orlo", "2", None]]
    path = tma.build_tma_list_pdf(str(home / "pyarchinit_PDF_folder"), rows, lang=lang)
    text = _text(path)
    assert "frammento0 " in text and "frammento399 " in text and "Coppe" in text


def test_split_tall_rows_keeps_short_rows():
    tma = importlib.import_module("modules.utility.pyarchinit_exp_Tmasheet_pdf")
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import Paragraph
    style = getSampleStyleSheet()["Normal"]
    short = [Paragraph("a", style), "b"]
    tall = [Paragraph(" ".join(["parola"] * 3000), style), "c"]
    rows, groups = tma._split_tall_rows([short, tall], [80, 80])
    assert rows[0] == short and groups[0] == 0
    assert len(rows) > 2 and set(groups[1:]) == {1}
    assert rows[1][1] == "c" and all(r[1] == "" for r in rows[2:])
