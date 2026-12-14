"""SU, structure, individual and periodization PDFs in every UI language
(14 Dec 2026).

Before: the SU form exported nothing in ro/pt/el and gave fr/es/ar/ca/pl the
Italian list and no photo list; every SU layout drew a sheet only for its
own two unit codes (an English user with 'US' records, or any USVs/DOC
record, got a page with the logo alone); a record whose relations were
NULL ('None') crashed sheet and list; one missing thumbnail crashed the
photo list. The individual form worked in Italian only (en/de called the SU
export, NameError), the structure list was exported for it/en/pl only and
the AR structure sheet was Italian for fr/es/ca and drawn in Helvetica (no
ą ę ł ń ś ź ż). Each module now has a ``*_lang`` entry point used by the
forms; languages without their own layout get the English one.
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
AMP = "Opis & <grób> 3 < 5 cm " + PLT

# records shaped like the forms' generate_list_pdf / generate_list_pdf_ar
ST19 = [PLT, "ST", 1, "Mur", "Typ", "Def", AMP, "Interp " + PLT, "1", "2", "3", "4", "XV w.",
        "[['kamień']]", "[['cegła','3']]", "[['przecina','" + PLT + "','ST','2']]",
        "[['długość','m','2.5']]", "10.5 m", "11.2 m"]
ST19_EMPTY = [PLT, "None", 2] + ["None"] * 16
AR37 = ST19 + ["2026-12-14", "Jan Łukasz", "[['dobry','ściany']]", "12", AMP, "[['łuk','tak']]", "N",
               "Złożona", "3", "[['A','N']]", "Prostokątny", "[['ława','2']]", "Brak", "Wysoka",
               "[['ceramika','5']]", "moneta", "[['I','grób']]", 7]
AR37_EMPTY = ST19_EMPTY + ["None"] * 17 + [8]
IND23 = [PLT, "1", "10", "3", "2026-12-14", "Jan Łukasz", "Mężczyzna", "20", "30", "Dorosły", AMP, "TB",
         "2", "Tak", "Nie", "Tak", "1.70", "Na plecach", "Prosto", "Wzdłuż", "Wyprostowane", "N-S", "12.5"]
IND23_EMPTY = [PLT] + ["None"] * 22
PER7 = [PLT, "1", "2", "-500", "-300", "V-IV w. p.n.e.", AMP]
PER7_EMPTY = [PLT, "", "", "", "", "None", "None"]


def _us(unit_type, rapporti="[['Copre', '2', '1', 'S'], ['Taglia', '3', '1', 'S']]"):
    rec = ["[]"] * 115
    for i, v in ((0, PLT), (1, "1"), (2, "10"), (3, "Warstwa " + PLT), (4, "Interp " + PLT),
                 (5, AMP), (6, AMP), (17, rapporti), (29, unit_type)):
        rec[i] = v
    return rec


US_EMPTY = [PLT] + ["None"] * 114


class _Conn:
    def logo_path(self):
        return {"logo": ""}

    def thumb_path(self):
        return {"thumb_path": ""}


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
    monkeypatch.setattr(m, "Connection", _Conn)
    return m


def _build(home, generator, fn):
    """Run *fn*; the PDFs it wrote (or rewrote: some names repeat, others
    carry the time to the second) must be real PDFs."""
    folder = home / "pyarchinit_PDF_folder"
    generator.PDF_path = str(folder)
    for f in folder.iterdir():                      # a clean folder for each export
        f.unlink()
    fn(generator)
    new = sorted(folder.iterdir())
    assert new, "no PDF written"
    for f in new:
        assert f.read_bytes().startswith(b"%PDF"), f.name
    return new


@pytest.mark.parametrize("lang", LANGS)
def test_structure_sheet_list_and_ar_sheet(home, monkeypatch, lang):
    st = _module("pyarchinit_exp_Strutturasheet_pdf", monkeypatch)
    ar = _module("pyarchinit_exp_Struttura_AR_pdf", monkeypatch)
    _build(home, st.generate_struttura_pdf(), lambda g: g.build_index_Struttura_lang([ST19, ST19_EMPTY], PLT, lang))
    _build(home, st.generate_struttura_pdf(), lambda g: g.build_Struttura_sheets_lang([ST19, ST19_EMPTY], lang))
    _build(home, ar.generate_struttura_AR_pdf(), lambda g: g.build_Struttura_AR_sheets_lang([AR37, AR37_EMPTY], lang))


def test_ar_sheet_labels():
    try:
        from modules.utility import pyarchinit_exp_Struttura_AR_pdf as ar
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    keys = set(ar.AR_LABELS["it"])
    assert all(set(v) == keys for v in ar.AR_LABELS.values())
    assert ar._labels("pl")["title"] == "KARTA STRUKTURY"
    assert ar._labels("fr")["title"] == "FICHE STRUCTURE"
    assert ar._labels("el") is ar.AR_LABELS["en"] and ar._labels("ar") is ar.AR_LABELS["en"]
    # escaped, so «<grób>» stays in the sheet
    assert ar.single_Struttura_AR_pdf_sheet(AR37).safe_str("a & <b>") == "a &amp; &lt;b&gt;"


@pytest.mark.parametrize("lang", LANGS)
def test_individual_sheet_and_list(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    _build(home, m.generate_pdf(), lambda g: g.build_Individui_sheets_lang([IND23, IND23_EMPTY], lang))
    _build(home, m.generate_pdf(), lambda g: g.build_index_individui_lang([IND23, IND23_EMPTY], PLT, lang))


@pytest.mark.parametrize("lang", LANGS)
def test_periodization_sheet_and_list(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    _build(home, m.generate_Periodizzazione_pdf(), lambda g: g.build_Periodizzazione_sheets_lang([PER7, PER7_EMPTY], lang))
    _build(home, m.generate_Periodizzazione_pdf(),
           lambda g: g.build_index_Periodizzazione_lang([PER7, PER7_EMPTY], PLT, lang))


@pytest.mark.parametrize("lang", LANGS)
def test_su_sheets_list_and_photo_lists(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    records = [_us("US"), _us("JSM"), _us("USVs"), US_EMPTY]
    _build(home, m.generate_US_pdf(), lambda g: g.build_US_sheets_lang(records, lang))
    _build(home, m.generate_US_pdf(), lambda g: g.build_index_US_lang(records, PLT, lang))
    logo = str(home / "pyarchinit_DB_folder" / "logo.jpg")
    photos = [[PLT, "1", "10", "US", AMP, "33", logo],
              [PLT, "1", "11", "USM", "None", "34", str(home / "missing.jpg")]]
    _build(home, m.generate_US_pdf(), lambda g: g.build_index_Foto_lang(photos, PLT, lang))
    _build(home, m.generate_US_pdf(), lambda g: g.build_index_Foto_2_lang(photos, PLT, lang))


@pytest.mark.parametrize("unit_type", ["US", "USM", "SU", "WSU", "SE", "MSE", "UE", "UEM", "JS", "JSM",
                                       "USZ", "ΣΜ", "ΤΣΜ", "USVs", "DOC"])
def test_every_su_layout_draws_every_unit_type(home, monkeypatch, unit_type):
    """Each layout used to return None for any code but its own two."""
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    for method in ("create_sheet_archeo3_usm_fields_2", "create_sheet_en", "create_sheet_de", "create_sheet_pl"):
        assert getattr(m.single_US_pdf_sheet(_us(unit_type)), method)() is not None, method


def test_null_relations_are_an_empty_list():
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as m
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    assert m._parse_rapporti("None") == [] and m._parse_rapporti(None) == []
    assert m._parse_rapporti("[['Copre', '2']]") == [["Copre", "2"]]
    assert m._parse_rapporti("not a list") == []
    assert m._is_masonry("JSM") and m._is_masonry("ΤΣΜ") and not m._is_masonry("USVs")
