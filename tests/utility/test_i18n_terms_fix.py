"""Three terminology fixes (15 Dec 2026).

1. Spanish «Le se apoya» → «Se le apoya», Catalan «S’recolza en» → «Es
   recolza en» and «Li es recolza» → «Se li recolza». The words are STORED in
   us_table.rapporti and travel in StratiGraph rooms: the old spellings must
   still be grouped, inverted, checked, drawn, printed and synced exactly as
   the new ones (``LEGACY_RELATIONSHIPS``), and nothing rewrites old records.
2. The Greek unit code in the forms is ΣΜ (``UNIT_TYPE_ABBREV['el']``), not
   ΣΕ; ΣΕ stays accepted where it was a lookup key.
3. Romanian translations of archaeological terms (Saggio → Sondaj …).
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.utility import pyarchinit_i18n_stratigraphic as I  # noqa: E402

OLD_NEW = [
    ("Le se apoya", "Se le apoya"),          # es, index 9
    ("S’recolza en", "Es recolza en"),  # ca, index 8
    ("Li es recolza", "Se li recolza"),      # ca, index 9
]

GROUPS = ["SAME_AS_GROUP", "CONNECTED_GROUP", "COVERS_GROUP", "COVERED_BY_GROUP",
          "FILLS_GROUP", "FILLED_BY_GROUP", "CUTS_GROUP", "CUT_BY_GROUP",
          "ABUTS_GROUP", "SUPPORTS_GROUP", "POSITIVE_GROUP", "NEGATIVE_GROUP",
          "PASSIVE_COVERS_GROUP", "PASSIVE_CUTS_GROUP", "MATRIX_CONTEMPORARY_GROUP"]


# ── 1. relation names ───────────────────────────────────────────────────────

def test_the_combobox_offers_the_correct_words():
    es = I.get_relationship_values("es")
    ca = I.get_relationship_values("ca")
    assert es[8:10] == ["Se apoya en", "Se le apoya"]
    assert ca[8:10] == ["Es recolza en", "Se li recolza"]
    for old, _new in OLD_NEW:
        assert old not in es and old not in ca


@pytest.mark.parametrize("old,new", OLD_NEW)
def test_old_and_new_spelling_are_the_same_relation(old, new):
    assert I.RELATIONSHIP_ALIASES[old] == new
    assert I.canonical_relationship(old) == new
    assert I.canonical_relationship(old.lower()) == new
    assert I.canonical_relationship(new) == new
    for g in GROUPS:
        group = getattr(I, g)
        assert (old in group) == (new in group), g
    assert I.get_inverse_relationship(old) == I.get_inverse_relationship(new)
    assert I.INVERSE_MAP[old] == I.INVERSE_MAP[new]
    assert old in I.ALL_RELATIONSHIP_TERMS and new in I.ALL_RELATIONSHIP_TERMS
    assert old in I.RELATIONSHIP_TYPES and new in I.RELATIONSHIP_TYPES


def test_inverses_write_the_correct_words():
    assert I.get_inverse_relationship("Se apoya en") == "Se le apoya"
    assert I.get_inverse_relationship("Le se apoya") == "Se apoya en"
    assert I.get_inverse_relationship("Es recolza en") == "Se li recolza"
    assert I.get_inverse_relationship("S’recolza en") == "Se li recolza"
    assert I.get_inverse_relationship("Li es recolza") == "Es recolza en"
    assert I.is_abuts_group("S’recolza en") and I.is_supports_group("Le se apoya")


def test_searches_on_stored_text_include_the_old_spellings():
    assert I.relationship_spellings("es", 9) == ["Se le apoya", "Le se apoya"]
    assert I.relationship_spellings("ca", 8) == ["Es recolza en", "S’recolza en"]
    assert I.relationship_spellings("it", 9) == ["Gli si appoggia"]
    assert I.relationship_spellings("xx", 2) == ["Covers"]


@pytest.mark.parametrize("old,new,box", [
    ("Le se apoya", "Se le apoya", "gli_si_appoggia"),
    ("S’recolza en", "Es recolza en", "si_appoggia_a"),
    ("Li es recolza", "Se li recolza", "gli_si_appoggia"),
])
def test_an_old_record_lands_in_the_same_box_of_the_us_sheet(old, new, box):
    from modules.utility.pyarchinit_exp_USsheet_pdf import single_US_pdf_sheet
    attrs = ("si_lega_a", "uguale_a", "copre", "coperto_da", "riempie",
             "riempito_da", "taglia", "tagliato_da", "si_appoggia_a",
             "gli_si_appoggia")

    def sheet(term):
        ns = SimpleNamespace(rapporti=str([[term, "7", "1", "S"], ["Cubre", "8", "1", "S"]]),
                             **{a: "" for a in attrs})
        single_US_pdf_sheet.unzip_rapporti_stratigrafici(ns)
        return {a: getattr(ns, a) for a in attrs}

    old_sheet, new_sheet = sheet(old), sheet(new)
    assert old_sheet == new_sheet
    assert old_sheet[box] == "7" and old_sheet["copre"] == "8"


@pytest.mark.parametrize("old,new", OLD_NEW)
def test_the_matrix_readers_take_the_old_spelling(old, new):
    from modules.utility import em_matrix_records as R
    from modules.utility.extended_matrix_renderer import _to_italian
    R._KINDS = None
    assert R.kind_of(old) == R.kind_of(new) is not None
    assert _to_italian(old) == _to_italian(new) in ("Si appoggia a", "Gli si appoggia")


def test_the_relation_editor_opens_an_old_word_on_its_new_word():
    from qgis.PyQt.QtGui import QStandardItem, QStandardItemModel
    from qgis.PyQt.QtWidgets import QStyleOptionViewItem
    from modules.utility.delegateComboBox import ComboBoxDelegate
    delegate = ComboBoxDelegate()
    delegate.def_values(I.get_relationship_values("es"))
    delegate.def_editable("False")
    model = QStandardItemModel()
    model.appendRow([QStandardItem("Le se apoya")])
    index = model.index(0, 0)
    editor = delegate.createEditor(None, QStyleOptionViewItem(), index)
    delegate.setEditorData(editor, index)
    assert editor.currentText() == "Se le apoya"   # not «Igual a» (item 0)
    model.item(0, 0).setText("Cubre")
    delegate.setEditorData(editor, index)
    assert editor.currentText() == "Cubre"
    editor.deleteLater()


@pytest.fixture()
def lib():
    ext = str(_ROOT / "ext_libs")
    if ext not in sys.path:
        sys.path.insert(0, ext)
    try:
        from modules.s3dgraphy.sync import graft_polish
        graft_polish()       # re-graft the live copy (other tests purge s3dgraphy)
        import s3dgraphy.rapporti as R
    except Exception as exc:                        # noqa: BLE001
        pytest.skip(f"s3dgraphy not importable here: {exc}")
    return R


@pytest.mark.parametrize("old,new", OLD_NEW)
def test_old_and_new_spelling_give_the_same_edges(lib, old, new):
    def edges(term):
        return [p[0] for p in lib.parse_rapporti(str([[term, "2", "1", "S"]]))]
    assert edges(old) == edges(new) and edges(new) in (["abuts"], ["is_abutted_by"])


def test_rows_pulled_from_a_room_get_the_new_words(lib):
    assert lib.voice_in_language("Gli si appoggia", "es") == "Se le apoya"
    assert lib.voice_in_language("Si appoggia a", "ca") == "Es recolza en"
    assert lib.voice_in_language("Le se apoya", "es") == "Se le apoya"
    from modules.s3dgraphy.sync.em_native_import import inverse_rapporto
    assert inverse_rapporto("Le se apoya") == "Se apoya en"
    assert inverse_rapporto("S’recolza en") == "Se li recolza"
    assert inverse_rapporto("se apoya en") == "se le apoya"


def test_room_sync_sees_no_difference_between_old_and_new_words():
    from modules.stratigraph import room_sync
    old = str([["Le se apoya", "2", "1", "S"], ["S’recolza en", "3", "1", "S"]])
    new = str([["Se le apoya", "2", "1", "S"], ["Es recolza en", "3", "", ""]])
    assert room_sync._pairs(old, "1", "S") == room_sync._pairs(new, "1", "S")
    conflict = SimpleNamespace(field="rapporti", node_uuid="u1", db_value=old, graph_value=new)
    out = room_sync.classify(SimpleNamespace(conflicts=[conflict]),
                             {"u1": ("1", "US", "1")}, site="S")
    assert out == {"format_only": 1, "real": []}


# ── 2. Greek unit code ──────────────────────────────────────────────────────

_GREEK = r"[Ͱ-Ͽἀ-῿]"
_SE = re.compile(rf"(?<!{_GREEK})Τ?ΣΕ(?!{_GREEK})")


def _el_block(text, name):
    """The ``elif L == 'el':`` value of *name* (a dict or a list) in a tab."""
    for m in re.finditer(r"elif L\s*==\s*'el':\s*\n(.*?)(?=\n\s*elif L|\n\s*else:|\n    [A-Za-z_]+ = |\Z)",
                         text, re.S):
        body = m.group(1)
        mm = re.search(rf"{name} = (\{{.*?\n\s*\}}|\[.*?\n\s*\])", body, re.S)
        if mm:
            return ast.literal_eval(mm.group(1).replace("ID_TABLE", "'ID'"))
    return None


@pytest.mark.parametrize("tab,extra", [
    ("Campioni", ()), ("Inv_Materiali", ()), ("Schedaind", ()),
    ("US_USM", ("Διευθυντής ΣΜ", "Υπεύθυνος ΣΜ")),
])
def test_greek_forms_say_sm_and_still_accept_se(tab, extra):
    text = (_ROOT / "tabs" / f"{tab}.py").read_text(encoding="utf-8")
    items = _el_block(text, "SORT_ITEMS")
    conv = _el_block(text, "CONVERSION_DICT")
    assert items and conv
    assert "ΣΜ" in items and "ΣΕ" not in items
    for label in ("ΣΜ",) + extra:
        assert label in items
    assert set(items) <= set(conv)
    assert conv["ΣΜ"] == conv["ΣΕ"] == "us"       # old label kept as alias
    for line in text.splitlines():
        if _SE.search(line):
            assert "earlier label" in line, line


def test_no_greek_se_left_in_the_ui():
    for path in list((_ROOT / "tabs").glob("*.py")) + [
            _ROOT / "modules" / "gis" / "pyarchinit_pyqgis.py",
            _ROOT / "i18n" / "pyarchinit_plugin_el_GR.ts"]:
        for line in path.read_text(encoding="utf-8").splitlines():
            if _SE.search(line):
                assert "earlier label" in line, f"{path.name}: {line.strip()[:80]}"


# ── 3. Romanian / Greek translations reach the .qm ──────────────────────────

def _translator(locale):
    from qgis.PyQt.QtCore import QTranslator
    tr = QTranslator()
    assert tr.load(str(_ROOT / "i18n" / f"pyarchinit_plugin_{locale}.qm"))
    return tr


@pytest.mark.parametrize("ctx,src,expected", [
    ("DialogUS", "Saggio", "Sondaj"),
    ("DialogPeriodoFase", "Datazione", "Datare"),
    ("DialogUS", "Modo formazione", "Mod de formare"),
    ("DialogUS", "Consistenza", "Consistență"),
    ("DialogCampioni", "Calce", "Var"),
    ("DialogCampioni", "Malta", "Mortar"),
    ("DialogUS", "Sito", "Sit"),
    # codes the program reads back: never translated
    ("DialogUS", "CON", "CON"),
    ("DialogUS", "Combinar", "Combinar"),
    ("Dialog_Config", "TMA_MATERIALI", "TMA_MATERIALI"),
    ("Dialog_Config", "POTTERY", "POTTERY"),
])
def test_romanian_terms(ctx, src, expected):
    assert _translator("ro_RO").translate(ctx, src) == expected


def test_romanian_ts_is_clean():
    import xml.etree.ElementTree as ET
    path = _ROOT / "i18n" / "pyarchinit_plugin_ro_RO.ts"
    ET.parse(path)
    text = path.read_text(encoding="utf-8")
    assert not re.search("[şţŞŢ]", text), "cedilla instead of comma-below"
    # placeholders filled by str.format must stay as in the source
    for name in ("{baza de date}", "{gazdă}", "{diferențe}"):
        assert name not in text


def test_greek_qm_says_sm():
    src = ("Inserire come TESTO (non numero intero). Il campo accetta valori "
           "alfanumerici come '1', '1A', '42-bis', 'USM01'. Le US sono "
           "identificate per (sito, area, us, unita_tipo).")
    out = _translator("el_GR").translate("pyarchinit_US", src)
    assert "ΣΜ" in out and not _SE.search(out)
