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
import re
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
# arabic-reshaper / python-bidi live in ext_libs (on sys.path in QGIS). The
# tests/conftest.py that adds it is not loaded here (pyproject's confcutdir),
# so add it too, last, so it never shadows what QGIS ships.
_EXT_LIBS = str(_ROOT / "ext_libs")
if os.path.isdir(_EXT_LIBS) and _EXT_LIBS not in sys.path:
    sys.path.append(_EXT_LIBS)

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
    # English for a language without labels (Greek has its own since 15 Dec
    # 2026) and for ar (Cambria: the Arabic labels need pdf_arabic)
    assert ar._labels("xx") is ar.AR_LABELS["en"] and ar._labels("ar") is ar.AR_LABELS["en"]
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


# --- Polish labels (14 Dec 2026): pl used the English labels -----------------

def _texts(flowable):
    """Plain text of every Paragraph of a Table (or of a list of cells)."""
    from reportlab.platypus.paragraph import Paragraph
    cells = flowable if isinstance(flowable, list) else [c for row in flowable._cellvalues for c in row]
    return [c.getPlainText() for c in cells if isinstance(c, Paragraph)]


def test_su_sheet_label_tables():
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as m
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    en, pl = m._SU_SHEET_LABELS['en'], m._SU_SHEET_LABELS['pl']
    assert set(en) == set(pl)
    assert all(en[k] == k for k in en if k != "ELEVATION (drawing)") and en["ELEVATION (drawing)"] == "ELEVATION"
    assert m._su_sheet_labels('pl_PL') is pl and m._su_sheet_labels('xx') is en
    assert m._su_sheet_labels('ro_RO') is m._SU_SHEET_LABELS['ro']     # own labels since 15 Dec 2026
    assert m._vertical("SEQUENCE STRATIGRAPHIC").startswith("S<br/>E<br/>Q") and "E<br/><br/>S" in \
        m._vertical("SEQUENCE STRATIGRAPHIC")
    assert m._rapporti_i18n('pl')['title'].startswith('ZAŁĄCZNIK') and len(m._rapporti_i18n('pl')['labels']) == 10


@pytest.mark.parametrize("unit_type", ["JS", "JSM", "US", "USM"])
def test_su_sheet_polish_has_no_english_label(home, monkeypatch, unit_type):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    text = "\n".join(_texts(m.single_US_pdf_sheet(_us(unit_type)).create_sheet_pl()))
    assert "STANOWISKO" in text and "PRZYKRYWA" in text and "WYMIARY" in text and "INSTYTUCJA ODPOWIEDZIALNA" in text
    if m._is_masonry(unit_type):
        assert "SPOIWO" in text and "TYP MURU" in text
    else:
        assert "SKŁADNIKI" in text and "KRYTERIA WYRÓŻNIENIA" in text and "PRÓBKI" in text
        assert "SEKWENCJASTRATYGRAFICZNA" in text   # the vertical label, one letter per line
    pl = m._SU_SHEET_LABELS['pl']
    # an English label left in the text («ORGANIC» is part of «NIEORGANICZNE»: skipped)
    left = [k for k in pl if pl[k] != k and k.strip() in text and not any(k.strip() in v for v in pl.values())]
    assert not left, left
    english = "\n".join(_texts(m.single_US_pdf_sheet(_us(unit_type)).create_sheet_en()))
    assert "RESPONSIBLE INSTITUTION" in english and "STANOWISKO" not in english


def test_su_sheet_polish_documentation_and_annex(home, monkeypatch):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    rec = _us("JS", rapporti=str([['Przykrywa', str(n), '1', 'S'] for n in range(100)]))
    rec[28] = "[['Maps', 'P1'], ['Photo', '']]"
    sheet = m.single_US_pdf_sheet(rec)
    text = "\n".join(_texts(sheet.create_sheet_pl()))
    assert "P1" in text and "Tak" in text and "Yes" not in text
    assert "zob. załącznik" in text
    annex = "\n".join(p.getPlainText() for p in sheet.create_rapporti_annex('pl') if hasattr(p, 'getPlainText'))
    assert "RELACJE STRATYGRAFICZNE JS 10" in annex


def test_su_lists_polish_columns(home, monkeypatch):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    row = " ".join(_texts(m.US_index_pdf_sheet(_us("JS")).getTable_pl()))
    assert "Obszar" in row and "Definicja JS" in row and "Przykrywa" in row and "Przecina" in row
    assert "Covers" not in row and "Area" not in row
    for unit_type, code in (("JSM", "JSM"), ("USM", "JSM"), ("JS", "JS"), ("US", "JS")):
        photo = [PLT, "1", "10", unit_type, AMP, "33", str(home / "missing.jpg")]
        for cls in (m.FOTO_index_pdf_sheet, m.FOTO_index_pdf_sheet_2):
            cells = _texts(cls(photo).getTable_pl())
            assert code + "10" in cells, cells            # «JSM<br/>10»: unit code from the type
            assert any("<grób>" in c for c in cells) and any("ID zdjęcia" in c for c in cells)


def test_individual_and_periodization_polish_labels(home, monkeypatch):
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    for labels in (ind.single_Individui_pdf_sheet.SHEET_LABELS, ind.Individui_index_pdf_sheet.TABLE_LABELS,
                   per.single_Periodizzazione_pdf_sheet.SHEET_LABELS):
        assert set(labels['en']) == set(labels['pl'])
    text = "\n".join(_texts(ind.single_Individui_pdf_sheet(IND23).create_sheet_pl()))
    assert "KARTA OSOBNIKA" in text and "Płeć" in text and "Autor karty" in text and "Sex" not in text
    assert "Nr osobnika" in " ".join(_texts(ind.Individui_index_pdf_sheet(IND23).getTable_pl()))
    text = "\n".join(_texts(per.single_Periodizzazione_pdf_sheet(PER7).create_sheet_pl()))
    assert "KARTA PERIODYZACJI" in text and "Chronologia początkowa" in text and "Period" not in text
    cells = _texts(per.Periodizzazione_index_pdf_sheet(PER7).getTable_pl())
    assert cells[2].endswith("-500") and cells[3].endswith("-300") and "Datowanie rozszerzone" in cells[4]


def test_polish_file_names(home, monkeypatch):
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    logo = str(home / "pyarchinit_DB_folder" / "logo.jpg")
    photos = [[PLT, "1", "10", "JS", AMP, "33", logo]]
    names = []
    for gen, fn in ((us.generate_US_pdf(), lambda g: g.build_US_sheets_lang([_us("JS")], "pl")),
                    (us.generate_US_pdf(), lambda g: g.build_index_US_lang([_us("JS")], PLT, "pl")),
                    (us.generate_US_pdf(), lambda g: g.build_index_Foto_lang(photos, PLT, "pl")),
                    (us.generate_US_pdf(), lambda g: g.build_index_Foto_2_lang(photos, PLT, "pl")),
                    (ind.generate_pdf(), lambda g: g.build_Individui_sheets_lang([IND23], "pl")),
                    (ind.generate_pdf(), lambda g: g.build_index_individui_lang([IND23], PLT, "pl")),
                    (per.generate_Periodizzazione_pdf(), lambda g: g.build_Periodizzazione_sheets_lang([PER7], "pl")),
                    (per.generate_Periodizzazione_pdf(),
                     lambda g: g.build_index_Periodizzazione_lang([PER7], PLT, "pl"))):
        names += [p.name for p in _build(home, gen, fn)]
    stems = [n.rsplit("_", 6)[0] if n[-5].isdigit() else n for n in names]
    assert stems == ["Karta_JS", "Wykaz_JS", "Wykaz_zdjec_z_miniaturami", "Wykaz_zdjec", "Karta_osobnika.pdf",
                     "Wykaz_osobnikow.pdf", "Karta_periodyzacji.pdf", "Wykaz_periodyzacji.pdf"], names
    assert all(n.isascii() for n in names)


# --- record values are text, not markup (15 Dec 2026) -------------------------
# ReportLab reads Paragraph text as markup: «strato <limo> & sabbia» lost
# «<limo>» and an unbalanced «a<b» made the whole PDF fail («unclosed tags»)
# in most en/de/pl/fr… builders and in the Italian lists.

POISON = "strato <limo> & sabbia"
LT = "a<b"
TXT = POISON + " " + LT


def _poison_us(unit_type):
    rec = _us(unit_type, rapporti=str([[rel, LT, "1", "S"] for rel in
                                       ("Copre", "Covers", "Liegt über", "Przykrywa")]))
    for i in (3, 4, 5, 6, 30, 34, 75, 76, 81):     # definitions, description, interpretation, notes…
        rec[i] = TXT
    rec[15] = str([[TXT, "2"]])
    rec[16] = str([[TXT]])
    return rec


def _pdf_text(paths):
    import shutil
    import subprocess
    if not shutil.which("pdftotext"):
        pytest.skip("pdftotext not installed")
    return "\n".join(subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True).stdout
                     for p in paths)


@pytest.mark.parametrize("lang", ["it", "en", "de", "pl", "fr"])
@pytest.mark.parametrize("unit_type", ["US", "USM"])
def test_su_sheet_prints_markup_like_text(home, monkeypatch, lang, unit_type):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    gen = m.generate_US_pdf()
    text = _pdf_text(_build(home, gen, lambda g: g.build_US_sheets_lang([_poison_us(unit_type)], lang)))
    assert not gen.skipped_records
    assert POISON in text and LT in text and "&amp;" not in text and "&lt;" not in text


@pytest.mark.parametrize("lang", ["it", "en", "de", "pl"])
def test_su_lists_print_markup_like_text(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    rec = _poison_us("US")
    text = _pdf_text(_build(home, m.generate_US_pdf(), lambda g: g.build_index_US_lang([rec], "S<1>", lang)))
    assert POISON in text and LT in text and "S<1>" in text
    photos = [[PLT, "1", "10", "US", TXT, "3<4", str(home / "missing.jpg")]]
    for fn in (lambda g: g.build_index_Foto_lang(photos, PLT, lang), lambda g: g.build_index_Foto_2_lang(photos, PLT, lang)):
        text = _pdf_text(_build(home, m.generate_US_pdf(), fn))
        assert POISON in text and "3<4" in text and "&amp;" not in text


def test_su_paragraph_cells_keep_record_text(home, monkeypatch):
    """Every free-text column reaches the sheet/list cells literally (no lost
    «<q>» tag, no double «&amp;»), in every layout. The sheets draw the logo,
    so the test needs its own PYARCHINIT_HOME (else it reads another test's)."""
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    for unit_type in ("US", "USM"):
        rec = ["v%d<q%d>&" % (i, i) for i in range(115)]
        rec[17], rec[29] = str([["Copre", "v17<q17>&"], ["Covers", "v17<q17>&"]]), unit_type
        for method in ("create_sheet_archeo3_usm_fields_2", "create_sheet_en", "create_sheet_de",
                       "create_sheet_pl", "create_sheet_fr"):
            text = "\n".join(_texts(getattr(m.single_US_pdf_sheet(list(rec)), method)()))
            # printed (v<i>) but not literally (markup lost or double-escaped)
            lost = [i for i in range(115) if re.search(r"v%d(?!\d)" % i, text) and "v%d<q%d>&" % (i, i) not in text]
            assert not lost, (unit_type, method, lost)
    for method in ("getTable", "getTable_en", "getTable_de", "getTable_pl"):
        cells = " ".join(_texts(getattr(m.US_index_pdf_sheet(rec), method)()))
        assert "v3<q3>&" in cells and "v17<q17>&" in cells and "v1<q1>&" in cells, method


@pytest.mark.parametrize("lang", ["it", "en", "de", "pl"])
def test_individual_and_periodization_print_markup_like_text(home, monkeypatch, lang):
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    rec = list(IND23)
    rec[10], rec[9], rec[2] = TXT, "20<x<30", "10<b>"
    text = _pdf_text(_build(home, ind.generate_pdf(), lambda g: g.build_Individui_sheets_lang([rec], lang)))
    assert POISON in text and LT in text and "20<x<30" in text and "&amp;" not in text
    text = _pdf_text(_build(home, ind.generate_pdf(), lambda g: g.build_index_individui_lang([rec], "S<1>", lang)))
    assert "10<b>" in text and "20<x<30" in text and "S<1>" in text
    rec = [PLT, "1<2>", "2", "-500", "-300", TXT, TXT]
    text = _pdf_text(_build(home, per.generate_Periodizzazione_pdf(),
                            lambda g: g.build_Periodizzazione_sheets_lang([rec], lang)))
    assert POISON in text and LT in text and "1<2>" in text and "&amp;" not in text
    text = _pdf_text(_build(home, per.generate_Periodizzazione_pdf(),
                            lambda g: g.build_index_Periodizzazione_lang([rec], "S<1>", lang)))
    assert POISON in text and "1<2>" in text and "S<1>" in text


def test_escape_helpers():
    for name in ("pyarchinit_exp_USsheet_pdf", "pyarchinit_exp_Individui_pdf",
                 "pyarchinit_exp_Periodizzazionesheet_pdf"):
        try:
            import importlib
            m = importlib.import_module("modules.utility." + name)
        except Exception as e:                      # noqa: BLE001
            pytest.skip(str(e))
        assert m._esc(None) == "" and m._esc(3) == "3"
        assert m._esc(POISON) == "strato &lt;limo&gt; &amp; sabbia"


# --- SU sheets: a broken record no longer hides the others (15 Dec 2026) ----
# Before, a TypeError opened a box with the whole record, the records after
# it were dropped and the form still said «export finished».

@pytest.mark.parametrize("lang", ["it", "en", "de", "pl", "fr"])
def test_su_sheets_skip_only_the_broken_record(home, monkeypatch, lang):
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    monkeypatch.setattr(m, "QMessageBox", None)     # any message box would now raise
    broken = _us("US")[:20]                         # too short: the sheet cannot be drawn
    broken[2] = "11"
    gen = m.generate_US_pdf()
    text = _pdf_text(_build(home, gen, lambda g: g.build_US_sheets_lang([_us("US"), broken, _poison_us("US")], lang)))
    assert [(r["us"], r["area"]) for r in gen.skipped_records] == [("11", "1")]
    assert "IndexError" in gen.skipped_records[0]["error"]
    assert POISON in text                           # the record after the broken one is there


def _load_pdf_report():
    """Source-extract the pure message helper of the SU form (tabs/US_USM.py
    needs QGIS and a whole form to import)."""
    import ast
    path = _ROOT / "tabs" / "US_USM.py"
    source = path.read_text(encoding="utf-8")
    parts = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "_PDF_EXPORT_PROBLEMS"
                                                for t in node.targets):
            parts.append(ast.get_source_segment(source, node))
        if isinstance(node, ast.FunctionDef) and node.name == "_pdf_export_report":
            parts.append(ast.get_source_segment(source, node))
    ns = {}
    exec("\n\n".join(parts), ns)                    # noqa: S102 — our own source
    return ns["_PDF_EXPORT_PROBLEMS"], ns["_pdf_export_report"]


def test_su_pdf_export_message_is_honest():
    problems, report = _load_pdf_report()
    assert set(problems) == set(LANGS)
    for lang, (names, failed, partial) in problems.items():
        assert len(names) == 4 and all(names), lang
        assert "{part}" in failed and "{error}" in failed, lang
        assert all(k in partial for k in ("{part}", "{n}", "{total}", "{records}")), lang
    # all fine -> the existing «export finished» text
    assert report("en", 0, "Export finished: SU forms", skipped=[], total=3) == (True, "Export finished: SU forms")
    # some records left out -> incomplete, names the part and the records
    skipped = [{"unit": "US", "us": "11", "area": "1", "error": "TypeError: boom"}]
    ok, text = report("en", 0, "Export finished: SU forms", skipped=skipped, total=3)
    assert not ok and "SU forms" in text and "1 of 3" in text and "US 11 (1): TypeError: boom" in text
    assert "finished" not in text
    # every record left out, or the part raised -> failed
    ok, text = report("it", 1, "Esportazione terminata Elenco US", skipped=skipped, total=1)
    assert not ok and text.startswith("Esportazione NON riuscita: Elenco US")
    ok, text = report("pl", 2, "Eksport zakończony: wykaz zdjęć", error=ValueError("x<y"))
    assert not ok and "Wykaz zdjęć" in text and "ValueError: x<y" in text
    ok, text = report("pt_PT", 3, "done", skipped=skipped * 12, total=20)
    assert not ok and "12 de 20 registos" in text and "… (+2)" in text
    assert report("xx", 0, "done", error=OSError("disk"))[1].startswith("Export FAILED: SU forms")


@pytest.mark.parametrize("method", ["getTable", "getTable_de", "getTable_en", "getTable_pl"])
def test_period_list_prints_the_chronology(monkeypatch, method):
    """German and English printed the chronology only when it was empty
    (inverted test), and the English start label had a broken <b tag."""
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    row = per.Periodizzazione_index_pdf_sheet(["Sito", "1", "2", "-800", "-500", "Età del ferro"])
    texts = " ".join(getattr(c, "text", str(c)) for c in getattr(row, method)())
    assert "-800" in texts and "-500" in texts
    empty = per.Periodizzazione_index_pdf_sheet(["Sito", "1", "2", None, None, ""])
    texts = " ".join(getattr(c, "text", str(c)) for c in getattr(empty, method)())
    assert "None" not in texts


# --- Arabic (15 Dec 2026): Arabic labels, shaped and right to left ------------
# Before, the Arabic SU sheet, lists, individual and periodization PDFs used
# the English labels (or Arabic in Cambria: boxes). With arabic-reshaper,
# python-bidi and DejaVu Sans (pdf_arabic.arabic_ready()) they are Arabic;
# without them they stay English.

AR_LONG = ("طبقة من التربة الطينية البنية الداكنة تحتوي على كسر فخارية وعظام حيوانية وقطع من الفحم، "
           "تمتد على كامل مساحة المربع وتغطي أرضية المبنى الحجرية. ") * 3 + "القيمة < 5 سم & أكثر."
_AR_CHARS = re.compile("[؀-ۿﭐ-﷿ﹰ-﻿]")


def _arabic_or_skip():
    try:
        from modules.utility.pdf_arabic import arabic_ready
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    if not arabic_ready():
        pytest.skip("arabic-reshaper / python-bidi / DejaVu Sans not available")


def _pdf_fonts(path):
    import shutil
    import subprocess
    if not shutil.which("pdffonts"):
        pytest.skip("pdffonts not installed")
    return subprocess.run(["pdffonts", str(path)], capture_output=True, text=True).stdout


def _ar_us(unit_type):
    rec = _us(unit_type)
    for i in (5, 6, 34, 75):                        # description, interpretation, dating elements, notes
        rec[i] = AR_LONG
    rec[0], rec[22] = "موقع الاختبار", "بني < داكن & رمادي"
    return rec


def _ar_jobs(us, ind, per, home):
    """(builder, expected file stem) of every Arabic export of the group."""
    logo = str(home / "pyarchinit_DB_folder" / "logo.jpg")
    photos = [[PLT, "1", "10", "US", AR_LONG, "33", logo], [PLT, "1", "11", "USM", "None", "34", logo]]
    su = [_us("US"), _ar_us("US"), _us("USM"), _ar_us("USM")]
    ind_rec = list(IND23)
    ind_rec[10] = AR_LONG
    per_rec = list(PER7)
    per_rec[6] = AR_LONG
    return [
        (us.generate_US_pdf(), lambda g: g.build_US_sheets_lang(su, "ar"), "Bitaqa_US"),
        (us.generate_US_pdf(), lambda g: g.build_index_US_lang(su, "موقع", "ar"), "List_SU_ar"),
        (us.generate_US_pdf(), lambda g: g.build_index_Foto_lang(photos, "موقع", "ar"),
         "List_photos_with_thumbnails_ar"),
        (us.generate_US_pdf(), lambda g: g.build_index_Foto_2_lang(photos, "موقع", "ar"), "List_photos_ar"),
        (ind.generate_pdf(), lambda g: g.build_Individui_sheets_lang([IND23, ind_rec], "ar"), "Individual_form_ar.pdf"),
        (ind.generate_pdf(), lambda g: g.build_index_individui_lang([IND23, ind_rec], "موقع", "ar"),
         "Individual_list_ar.pdf"),
        (per.generate_Periodizzazione_pdf(), lambda g: g.build_Periodizzazione_sheets_lang([PER7, per_rec], "ar"),
         "Periodization_form_ar.pdf"),
        (per.generate_Periodizzazione_pdf(), lambda g: g.build_index_Periodizzazione_lang([PER7, per_rec], "موقع", "ar"),
         "Periodization_list_ar.pdf"),
    ]


def _stem(name):
    return name.rsplit("_", 6)[0] if name[-5].isdigit() else name


def test_arabic_label_tables():
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as us
        from modules.utility import pyarchinit_exp_Individui_pdf as ind
        from modules.utility import pyarchinit_exp_Periodizzazionesheet_pdf as per
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    assert set(us._SU_SHEET_LABELS['ar']) == set(us._SU_SHEET_LABELS['en'])
    assert all(_AR_CHARS.search(v) for v in us._SU_SHEET_LABELS['ar'].values())
    assert len(us._RAPPORTI_I18N['ar']['labels']) == 10
    assert len(us.US_index_pdf_sheet._TABLE_LABELS['ar']) == len(us.US_index_pdf_sheet._TABLE_LABELS['en'])
    for labels in (ind.single_Individui_pdf_sheet.SHEET_LABELS, ind.Individui_index_pdf_sheet.TABLE_LABELS,
                   per.single_Periodizzazione_pdf_sheet.SHEET_LABELS):
        assert set(labels['ar']) == set(labels['en'])
        assert all(_AR_CHARS.search(v) for v in labels['ar'].values())
    # relation names are those of the Arabic UI
    from modules.utility.pyarchinit_i18n_stratigraphic import RELATIONSHIPS
    assert set(us._RAPPORTI_I18N['ar']['labels']) == set(RELATIONSHIPS['ar'])


def test_arabic_pdfs_are_arabic(home, monkeypatch):
    _arabic_or_skip()
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    for gen, fn, stem in _ar_jobs(us, ind, per, home):
        paths = _build(home, gen, fn)
        assert [_stem(p.name) for p in paths] == [stem] and paths[0].name.isascii()
        assert not getattr(gen, "skipped_records", None), gen.skipped_records
        assert "DejaVu" in _pdf_fonts(paths[0]), stem
        text = _pdf_text(paths)
        assert len(_AR_CHARS.findall(text)) > 20, stem      # Arabic labels, not English ones
        assert "Description" not in text and "Site:" not in text and "RESPONSIBLE" not in text, stem


def _logical(visual_line):
    """A visual-order Arabic line back to logical order (for assertions)."""
    import unicodedata
    return unicodedata.normalize("NFKC", visual_line[::-1])


def test_arabic_sheet_cells(home, monkeypatch):
    """Labels in Arabic, the long description wrapped before it is turned
    around (its first line is the beginning of the text), «<» and «&»
    kept, Latin values untouched, the annex in Arabic."""
    _arabic_or_skip()
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    for unit_type in ("US", "USM"):
        cells = [c.text for row in m.single_US_pdf_sheet(_ar_us(unit_type)).create_sheet_ar()._cellvalues
                 for c in row if hasattr(c, "text")]
        logical = "\n".join(_logical(line) for c in cells for line in re.split(r"<br/>", re.sub(r"</?b>", "", c)))
        assert "الجهة المسؤولة" in logical and "الوصف" in logical and "يغطي" in logical
        description = [c for c in cells if "الوصف" in _logical(re.sub(r"<[^>]+>", "", c))]
        lines = [_logical(line) for line in description[0].split("<br/>")[1:]]
        assert len(lines) >= 3 and lines[0].startswith("طبقة من التربة") and lines[-1].endswith("أكثر.")
        # «القيمة < 5» in a right-to-left run: the sign is mirrored (bidi rule
        # L4), so the visual string holds «5 >», escaped once
        assert "5 &gt;" in description[0] and "&amp;gt;" not in description[0]
        assert "&amp;" in description[0] and "&amp;amp;" not in description[0]
    rec = _us("US", rapporti="[['Copre', '12', '1', 'S'], ['Copre', '15', '1', 'S']]")
    assert "12, 15" in "\n".join(_texts(m.single_US_pdf_sheet(rec).create_sheet_ar()))  # Latin as it is
    rec = _us("US", rapporti=str([['Copre', str(n), '1', 'S'] for n in range(100)]))
    sheet = m.single_US_pdf_sheet(rec)
    sheet.create_sheet_ar()
    annex = "\n".join(_logical(p.getPlainText()) for p in sheet.create_rapporti_annex('ar')
                      if hasattr(p, 'getPlainText'))
    assert "العلاقات الطبقية للوحدة الطبقية" in annex


def test_arabic_lists_are_right_to_left(home, monkeypatch):
    _arabic_or_skip()
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    photo = [PLT, "1", "10", "USM", AR_LONG, "33", str(home / "missing.jpg")]
    for row, first, last in ((us.US_index_pdf_sheet(_us("US")).getTable_ar(), "يرتبط ب", "المنطقة"),
                             (us.FOTO_index_pdf_sheet(photo).getTable_ar(), "الوصف", "رقم الصورة"),
                             (us.FOTO_index_pdf_sheet_2(photo).getTable_ar(), "الوصف", "رقم الصورة"),
                             (ind.Individui_index_pdf_sheet(IND23).getTable_ar(), "الفئة العمرية", "رقم الفرد"),
                             (per.Periodizzazione_index_pdf_sheet(PER7).getTable_ar(), "التأريخ الموسع", "الفترة")):
        texts = [_logical(re.sub(r"<[^>]+>", " ", c.text)) for c in row if hasattr(c, "text")]
        assert first in texts[0] and last in texts[-1], texts
    assert any("WSU" in c.text for c in us.FOTO_index_pdf_sheet(photo).getTable_ar() if hasattr(c, "text"))


def test_arabic_disabled_falls_back_to_english(home, monkeypatch):
    """No arabic-reshaper / python-bidi / font: the English PDFs, as before."""
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    for m in (us, ind, per):
        monkeypatch.setattr(m, "arabic_ready", lambda: False)
    expected = ["Bitaqa_US", "List SU", "List Photo", "List Photo", "Individual_form.pdf", "individual_list.pdf",
                "form_Periodization.pdf", "list_periodization.pdf"]
    texts = []
    for (gen, fn, _), stem in zip(_ar_jobs(us, ind, per, home), expected):
        paths = _build(home, gen, fn)
        assert [_stem(p.name) for p in paths] == [stem]
        texts.append(_pdf_text(paths))
    assert "RESPONSIBLE INSTITUTION" in texts[0] and "COVERS" in texts[0]
    assert "LIST OF STRATIGRAPHIC UNITS" in texts[1] and "Covers" in texts[1]
    assert "Description" in texts[2] and "Description" in texts[3]
    assert "INDIVIDUAL FORM" in texts[4] and "INDIVIDUAL LIST" in texts[5]
    assert "PERIODIZATION FORM" in texts[6] and "LIST PERIODIZATION" in texts[7]
    sheet = us.single_US_pdf_sheet(_us("US"))
    assert "RESPONSIBLE INSTITUTION" in "\n".join(_texts(sheet.create_sheet_ar()))


# --- fr, es, ca, ro, pt, el (15 Dec 2026): their own labels -------------------
# Before, every SU, individual and periodization PDF of these six languages
# printed the English labels (ro/pt/el everything, fr/es/ca all but the
# photo list without thumbnails and the fr/es annex); the Catalan annex was
# English, and the es/ca photo list called an Italian 'US' record «UEM».
# The English layouts now take the language's labels; relation names are
# those of RELATIONSHIPS, unit codes those of UNIT_TYPE_ABBREV.

SIX = ["fr", "es", "ca", "ro", "pt", "el"]
#: per language: a label of the SU sheet, of the masonry sheet, of the
#: individual sheet, of the periodization sheet, file stems of the 8 exports
SIX_EXPECTED = {
    "fr": ("ORGANISME RESPONSABLE", "TYPE DE MAÇONNERIE", "FICHE INDIVIDU", "FICHE DE PÉRIODISATION",
           ["Fiche_US", "Liste_US", "Liste_photos_miniatures", "Liste_photos", "Fiche_individu.pdf",
            "Liste_individus.pdf", "Fiche_periodisation.pdf", "Liste_periodisation.pdf"]),
    "es": ("DESCRIPCIÓN", "TIPO DE FÁBRICA", "FICHA DE INDIVIDUO", "FICHA DE PERIODIZACIÓN",
           ["Ficha_UE", "Lista_UE", "Lista_fotos_miniaturas", "Lista_fotos", "Ficha_individuo.pdf",
            "Lista_individuos.pdf", "Ficha_periodizacion.pdf", "Lista_periodizacion.pdf"]),
    "ca": ("DESCRIPCIÓ", "TIPUS DE FÀBRICA", "FITXA D’INDIVIDU", "FITXA DE PERIODITZACIÓ",
           ["Fitxa_UE", "Llista_UE", "Llista_fotos_miniatures", "Llista_fotos", "Fitxa_individu.pdf",
            "Llista_individus.pdf", "Fitxa_perioditzacio.pdf", "Llista_perioditzacio.pdf"]),
    "ro": ("DESCRIERE", "TIP DE ZIDĂRIE", "FIȘA INDIVIDULUI", "FIȘA DE PERIODIZARE",
           ["Fisa_US", "Lista_US", "Lista_fotografii_miniaturi", "Lista_fotografii", "Fisa_individ.pdf",
            "Lista_indivizi.pdf", "Fisa_periodizare.pdf", "Lista_periodizare.pdf"]),
    "pt": ("DESCRIÇÃO", "TIPO DE ALVENARIA", "FICHA DE INDIVÍDUO", "FICHA DE PERIODIZAÇÃO",
           ["Ficha_UE", "Lista_UE", "Lista_fotografias_miniaturas", "Lista_fotografias", "Ficha_individuo.pdf",
            "Lista_individuos.pdf", "Ficha_periodizacao.pdf", "Lista_periodizacao.pdf"]),
    "el": ("ΠΕΡΙΓΡΑΦΗ", "ΤΥΠΟΣ ΤΟΙΧΟΠΟΙΙΑΣ", "ΔΕΛΤΙΟ ΑΤΟΜΟΥ", "ΔΕΛΤΙΟ ΠΕΡΙΟΔΟΛΟΓΗΣΗΣ",
           ["Deltio_SM", "Katalogos_SM", "Katalogos_fotografion_mikrografies", "Katalogos_fotografion",
            "Deltio_atomou.pdf", "Katalogos_atomon.pdf", "Deltio_periodologisis.pdf",
            "Katalogos_periodologisis.pdf"]),
}
#: English labels that must not be left in the six languages' PDFs (words
#: shared with a language, as «DESCRIPTION» in French, are not listed)
SIX_ENGLISH = ("RESPONSIBLE INSTITUTION", "SUPERINTENDENCE", "COVERED BY", "STATE OF PRESERVATION",
               "TYPE OF MASONRY", "DATING ELEMENTS", "SCIENTIFIC HEAD", "SEQUENCE", "see annex",
               "LIST OF STRATIGRAPHIC", "SU Definition", "Covered by", "Cutted by", "INDIVIDUAL FORM",
               "INDIVIDUAL LIST", "Age min", "Filler", "PERIODIZATION FORM", "LIST PERIODIZATION",
               "Start chronology", "Letteral datation")


def _caps(lang, text):
    """A relation name in capitals as the sheets print it (Greek capitals
    without accents)."""
    import unicodedata
    text = text.upper()
    if lang == "el":
        text = unicodedata.normalize("NFC", unicodedata.normalize("NFD", text).replace("́", ""))
    return text


def test_six_language_label_tables():
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as us
        from modules.utility import pyarchinit_exp_Individui_pdf as ind
        from modules.utility import pyarchinit_exp_Periodizzazionesheet_pdf as per
        from modules.utility.pyarchinit_i18n_stratigraphic import RELATIONSHIPS, UNIT_TYPE_ABBREV
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    en = us._SU_SHEET_LABELS["en"]
    for lang in SIX:
        T = us._SU_SHEET_LABELS[lang]
        assert set(T) == set(en), lang
        rel = RELATIONSHIPS[lang]
        # sheet and annex: connected, same as, covers … supports, in capitals
        expected = tuple(_caps(lang, rel[i]) for i in (1, 0, 2, 3, 4, 5, 6, 7, 8, 9))
        assert us._RAPPORTI_I18N[lang]["labels"] == expected, lang
        assert tuple(T[k] for k in us._RAPPORTI_SHEET_KEYS) == expected, lang
        # list: covers, covered by, cuts, cut by, fills, filled by, abuts, supports, same as, connected
        assert us.US_index_pdf_sheet._TABLE_LABELS[lang][3:] == tuple(rel[i] for i in (2, 3, 6, 7, 4, 5, 8, 9, 0, 1))
        su, wsu = UNIT_TYPE_ABBREV[lang]
        assert us.US_index_pdf_sheet._TABLE_LABELS[lang][1] == su and su in T["NUMBER/SU CODE"], lang
        assert su in us._RAPPORTI_I18N[lang]["title"], lang
        assert us._unit_code(lang, "USM") == wsu and us._unit_code(lang, "US") == su
        assert us._unit_code(lang, "WSU") == wsu and us._unit_code(lang, "USVs") == su
        for labels in (ind.single_Individui_pdf_sheet.SHEET_LABELS, ind.Individui_index_pdf_sheet.TABLE_LABELS,
                       per.single_Periodizzazione_pdf_sheet.SHEET_LABELS):
            assert set(labels[lang]) == set(labels["en"]), lang
        assert ind.single_Individui_pdf_sheet.SHEET_LABELS[lang]["su"] == su
    # Romanian comma-below letters, not the cedilla look-alikes ş ţ
    for lang in ("ro",):
        assert not any(c in v for v in us._SU_SHEET_LABELS[lang].values() for c in "şţŞŢ")


@pytest.mark.parametrize("lang", SIX)
def test_six_languages_reach_their_builders(lang):
    """The forms call ``*_lang``; ``pdf_builder`` picks ``name_<lang>``:
    both reach the language's own builder, not the English one."""
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as us
        from modules.utility import pyarchinit_exp_Individui_pdf as ind
        from modules.utility import pyarchinit_exp_Periodizzazionesheet_pdf as per
        from modules.utility.pdf_lang_builder import pdf_builder
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    for obj, names in ((us.generate_US_pdf(), ("build_US_sheets", "build_index_US", "build_index_Foto")),
                       (ind.generate_pdf(), ("build_Individui_sheets", "build_index_individui")),
                       (per.generate_Periodizzazione_pdf(), ("build_Periodizzazione_sheets",
                                                             "build_index_Periodizzazione"))):
        for name in names:
            assert pdf_builder(obj, name, lang).__name__ == "%s_%s" % (name, lang)
    assert us.generate_US_pdf._SHEET_SUFFIX[lang] == us.generate_US_pdf._LIST_SUFFIX[lang] == "_" + lang
    assert lang in us.generate_US_pdf._FOTO_2_LOCALIZED or lang in ("fr", "es", "ca")


@pytest.mark.parametrize("lang", SIX)
def test_six_languages_pdfs_are_translated(home, monkeypatch, lang):
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    ind = _module("pyarchinit_exp_Individui_pdf", monkeypatch)
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)
    from modules.utility.pyarchinit_i18n_stratigraphic import RELATIONSHIPS, UNIT_TYPE_ABBREV
    sheet_label, masonry_label, ind_title, per_title, stems = SIX_EXPECTED[lang]
    rel, (su, wsu) = RELATIONSHIPS[lang], UNIT_TYPE_ABBREV[lang]
    logo = str(home / "pyarchinit_DB_folder" / "logo.jpg")
    photos = [[PLT, "1", "10", "US", AMP, "33", logo], [PLT, "1", "11", "USM", "None", "34", logo]]
    big = _us("US", rapporti=str([["Copre", str(n), "1", "S"] for n in range(100)]))
    jobs = [
        (us.generate_US_pdf(), lambda g: g.build_US_sheets_lang([_us("US"), _us("USM"), big], lang)),
        (us.generate_US_pdf(), lambda g: g.build_index_US_lang([_us("US"), _us("USM")], PLT, lang)),
        (us.generate_US_pdf(), lambda g: g.build_index_Foto_lang(photos, PLT, lang)),
        (us.generate_US_pdf(), lambda g: g.build_index_Foto_2_lang(photos, PLT, lang)),
        (ind.generate_pdf(), lambda g: g.build_Individui_sheets_lang([IND23, IND23_EMPTY], lang)),
        (ind.generate_pdf(), lambda g: g.build_index_individui_lang([IND23, IND23_EMPTY], PLT, lang)),
        (per.generate_Periodizzazione_pdf(), lambda g: g.build_Periodizzazione_sheets_lang([PER7, PER7_EMPTY], lang)),
        (per.generate_Periodizzazione_pdf(),
         lambda g: g.build_index_Periodizzazione_lang([PER7, PER7_EMPTY], PLT, lang)),
    ]
    texts = []
    for (gen, fn), stem in zip(jobs, stems):
        paths = _build(home, gen, fn)
        assert [_stem(p.name) for p in paths] == [stem] and paths[0].name.isascii(), paths
        assert not getattr(gen, "skipped_records", None)
        texts.append(_pdf_text(paths))
    sheet, su_list, photo_thumb, photo_list, ind_sheet, ind_list, per_sheet, per_list = texts
    assert sheet_label in sheet and masonry_label in sheet
    assert _caps(lang, rel[2]) in sheet and _caps(lang, rel[3]) in sheet          # covers, covered by
    assert us._RAPPORTI_I18N[lang]["title"].split(" {us}")[0] in sheet          # the annex
    assert rel[2] in su_list and rel[3] in su_list and su in su_list
    for text in (photo_thumb, photo_list):
        assert us._PHOTO_LABELS[lang][0] in text and us._PHOTO_LABELS[lang][2] in text
        assert su in text and wsu in text                                      # 'US'/'USM' records
    assert ind_title in ind_sheet and ind.single_Individui_pdf_sheet.SHEET_LABELS[lang]["filler"] in ind_sheet
    assert ind.Individui_index_pdf_sheet.TABLE_LABELS[lang]["individual"] in ind_list
    assert per_title in per_sheet and per.single_Periodizzazione_pdf_sheet.SHEET_LABELS[lang]["extended"] in per_list
    every = "\n".join(texts)
    left = [w for w in SIX_ENGLISH if w in every]
    assert not left, left
    assert not re.search(r"\b(Covers|Cuts|Fills|Abuts|Same as|Connected to)\b", every)


def test_six_languages_fonts_have_their_letters(home, monkeypatch):
    """Romanian ș ț and Greek are drawn in Cambria (Helvetica has neither):
    pdftotext gives them back, so no glyph is missing."""
    us = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    text = _pdf_text(_build(home, us.generate_US_pdf(), lambda g: g.build_US_sheets_lang([_us("US")], "ro")))
    assert "INSTITUȚIA RESPONSABILĂ" in text and "ÎNCĂPERE" in text
    paths = _build(home, us.generate_US_pdf(), lambda g: g.build_US_sheets_lang([_us("USM")], "el"))
    assert "ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΗ ΑΞΙΟΠΙΣΤΙΑ" in _pdf_text(paths) and "Cambria" in _pdf_fonts(paths[0])


def test_six_languages_vertical_labels_split_between_words(home, monkeypatch):
    """A two-word vertical label (masonry sheet) is one word per run of lines
    with a blank line between words: ReportLab overprinted the last letter of
    the first word with the first of the second (English too, since 5.25.4)."""
    m = _module("pyarchinit_exp_USsheet_pdf", monkeypatch)
    cells = [c.text for row in m.single_US_pdf_sheet(_us("USM")).create_sheet_el()._cellvalues
             for c in row if hasattr(c, "text")]
    assert "<b>ΛΙΘΙΝΑ<br/><br/>ΣΤΟΙΧΕΙΑ</b>" in cells and "<b>ΣΥΝΔΕΤΙΚΟ<br/><br/>ΥΛΙΚΟ</b>" in cells
    cells = [c.text for row in m.single_US_pdf_sheet(_us("USM")).create_sheet_en()._cellvalues
             for c in row if hasattr(c, "text")]
    assert "<b>LITHICS<br/><br/>ELEMENTS</b>" in cells


def test_period_sheet_narrow_cells_fit(home, monkeypatch):
    """«Perioadă» and «Περίοδος» are wider than the 50 pt period column at
    10 pt: those two labels are drawn at 9 pt, English and Polish unchanged."""
    per = _module("pyarchinit_exp_Periodizzazionesheet_pdf", monkeypatch)

    def period_cell(lang):
        t = per.single_Periodizzazione_pdf_sheet(PER7).create_sheet_en(lang)
        return t._cellvalues[1][8]
    assert period_cell("ro").style.fontSize == 9 and period_cell("el").style.fontSize == 9
    assert period_cell("en").style.fontSize == 10 and period_cell("pl").style.fontSize == 10
    assert period_cell("fr").style.fontSize == 10
