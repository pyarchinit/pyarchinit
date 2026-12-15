"""Global image search window: entity types by code, UT, eleven languages (15 Dec 2026).

1. ``perform_search`` read the entity type from the visible text of
   ``comboBox_entity_type`` («Materiali» → 'REPERTO') and the inventory
   field appeared only when the text was «Materiali»: any translation broke
   both. Each item now carries its code (``modules/utility/combo_codes``),
   the code is what the search gets, whatever the item shows.
2. ``ENTITY_TYPE_MAP`` had UT but the combo box had no UT item (the UT form
   asked for it and silently got «all»): added, and «Go to record» on a UT
   image now passes ``nr_ut`` (it passed an empty value).
3. The window was Italian in every language: its texts now come from
   ``gui/image_search_i18n.py`` in it, en, de, es, fr, ar, ca, ro, pt, el, pl.
"""
from __future__ import annotations

import importlib
import re
import shutil
import string
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from gui import image_search_i18n as I  # noqa: E402

_UI = _ROOT / "gui" / "ui" / "pyarchinit_image_search_dialog.ui"
_SAMPLE_DB = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
_FORMS = ("US_USM.py", "pyarchinit_Pottery_mainapp.py", "Inv_Materiali.py", "Tomba.py",
          "Struttura.py", "UT.py")


def _fields(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


# ── the texts ──────────────────────────────────────────────────────────────

def test_every_language_has_every_text_with_the_same_placeholders():
    for key, entry in I._T.items():
        assert set(entry) == set(I.LANGS), (key, set(I.LANGS) ^ set(entry))
        expected = _fields(entry["it"])
        for lang in I.LANGS:
            assert entry[lang].strip(), (key, lang)
            assert _fields(entry[lang]) == expected, (key, lang, entry[lang])
            I.t(lang, key, error="e", trace="t", path="p", entity="x", us=1, sito="s", id=2,
                inv=3, nr=4, sigla="A", progetto="P")


def test_every_entity_type_has_a_name_in_every_language():
    assert set(I._ENTITIES) == set(I.ENTITY_CODES)
    for code in I.ENTITY_CODES:
        for lang in I.LANGS:
            name = I.entity_name(lang, code)
            assert name and "{" not in name, (code, lang)
    assert I.entity_name("el", "US") == "ΣΜ"
    assert I.entity_name("pl", "REPERTO") == "Zabytki"
    assert I.entity_name("it", "REPERTO") == "Materiali"
    assert I.entity_name("it", "XYZ") == "XYZ"


def test_the_unit_codes_are_the_plugin_ones():
    from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
    for lang in I.LANGS:
        assert I.unit_code(lang) == UNIT_TYPE_ABBREV[lang][0], lang
        assert I.t(lang, "unit") == UNIT_TYPE_ABBREV[lang][0] + ":"


@pytest.mark.parametrize("key", sorted(I._COUNTS))
def test_the_counts_have_every_plural_form(key):
    for lang in I.LANGS:
        forms = I._COUNTS[key][lang]
        for n in list(range(0, 130)) + [1000, 1001, 1002, 1012, 1022, 1100]:
            category = I.plural_category(lang, n)
            assert category in forms, (key, lang, n, category)
            text = I.count_text(lang, key, n)
            assert "{" not in text
        for category, form in forms.items():
            assert _fields(form) <= {"n"}, (key, lang, category)
            if category in ("few", "many", "other"):
                assert "{n}" in form, (key, lang, category)
    assert I.count_text("it", "found", 0) == "0 immagini trovate"
    assert I.count_text("it", "found", 1) == "1 immagine trovata"
    assert I.count_text("pl", "found", 3) == "Znaleziono 3 obrazy"
    assert I.count_text("pl", "found", 5) == "Znaleziono 5 obrazów"
    assert I.count_text("pl", "found", 22) == "Znaleziono 22 obrazy"
    assert I.count_text("ro", "found", 25) == "25 de imagini găsite"
    assert I.count_text("fr", "found", 0) == "0 image trouvée"


def test_language_codes_and_fallback():
    assert I.lang_code("el_GR") == "el"
    assert I.lang_code("pt_PT") == "pt"
    assert I.lang_code("ja_JP") == "en"
    assert I.lang_code("") == "en"
    assert I.t("ja", "search") == "Search"


def test_romanian_comma_below_and_monotonic_greek():
    def all_texts(lang):
        for entry in list(I._T.values()) + list(I._ENTITIES.values()):
            yield entry[lang]
        for counts in I._COUNTS.values():
            yield from counts[lang].values()
    for text in all_texts("ro"):
        assert not set(text) & {"ş", "ţ", "Ş", "Ţ"}, text   # ş ţ Ş Ţ
    for text in all_texts("el"):
        assert not any("ἀ" <= ch <= "῿" for ch in text), text          # polytonic


# ── the .ui and the callers ────────────────────────────────────────────────

def test_the_ui_combo_has_one_item_per_code_ut_included():
    from modules.utility.combo_codes import ui_combo_sources
    items = ui_combo_sources(str(_UI), ["comboBox_entity_type"])["comboBox_entity_type"]
    assert len(items) == len(I.ENTITY_CODES)
    assert items[-1] == "UT" and I.ENTITY_CODES[-1] == "UT"


def test_the_forms_select_the_entity_type_by_code():
    expected = {"US_USM.py": "US", "pyarchinit_Pottery_mainapp.py": "CERAMICA",
                "Inv_Materiali.py": "REPERTO", "Tomba.py": "TOMBA", "Struttura.py": "STRUTTURA",
                "UT.py": "UT"}
    for name in _FORMS:
        src = (_ROOT / "tabs" / name).read_text(encoding="utf-8")
        assert "comboBox_entity_type.setCurrentText" not in src, name
        assert "dialog.select_entity_type('%s')" % expected[name] in src, name


# ── the dialog, offscreen, without a database ─────────────────────────────

class _FakeDB:
    def __init__(self, tagged=()):
        self.calls = []
        self.tagged = list(tagged)

    def group_by(self, *a):
        return []

    def query_bool(self, *a):
        return []

    def search_tagged_media_flexible(self, **kw):
        self.calls.append(kw)
        return list(self.tagged)

    def search_untagged_media(self, **kw):
        self.calls.append(("untagged", kw))
        return []


class _FakeConnection:
    def thumb_path(self):
        return {"thumb_path": ""}

    def thumb_resize(self):
        return {"thumb_resize": ""}


@pytest.fixture(scope="module")
def mod():
    pytest.importorskip("qgis.PyQt.QtWidgets")
    if str(_ROOT.parent) not in sys.path:
        sys.path.insert(0, str(_ROOT.parent))
    try:
        importlib.import_module(_ROOT.name)
        return importlib.import_module(_ROOT.name + ".tabs.Image_search")
    except Exception as e:  # noqa: BLE001
        pytest.skip("Image_search not importable: %s" % e)


@pytest.fixture
def boxes(mod, monkeypatch):
    from qgis.PyQt.QtWidgets import QMessageBox
    shown = []
    for name in ("information", "warning", "critical", "question"):
        monkeypatch.setattr(QMessageBox, name,
                            staticmethod(lambda *a, _n=name, **k: shown.append((_n,) + a[1:3]) or 0))
    monkeypatch.setattr(QMessageBox, "exec", lambda self: pytest.fail("modal QMessageBox"))
    return shown


@pytest.fixture
def make(mod, monkeypatch, boxes):
    monkeypatch.setattr(mod, "Connection", _FakeConnection)
    made = []

    def build(lang="it", db=None):
        db = db or _FakeDB()

        def connect(self):
            self.DB_MANAGER = db
            self.DB_SERVER = "sqlite"
        monkeypatch.setattr(mod.pyarchinit_Image_Search, "connect_to_db", connect)
        monkeypatch.setattr(mod.I18N, "lang_code", lambda value=None: lang)
        dlg = mod.pyarchinit_Image_Search(None)
        made.append(dlg)
        return dlg, db
    yield build
    for dlg in made:
        dlg.close()
        dlg.deleteLater()


def test_the_combo_carries_a_code_for_every_item(make):
    from modules.utility.combo_codes import CODE_ROLE
    dlg, _ = make("el")
    combo = dlg.comboBox_entity_type
    assert [combo.itemData(i, CODE_ROLE) for i in range(combo.count())] == list(I.ENTITY_CODES)


@pytest.mark.parametrize("lang", ["it", "el", "ar", "pl"])
def test_the_search_gets_the_code_whatever_the_items_show(make, mod, lang):
    dlg, db = make(lang)
    combo = dlg.comboBox_entity_type
    for i in range(combo.count()):
        combo.setItemText(i, "garbled %d «Materiali»" % i)   # what a catalogue could do
    for i, code in enumerate(I.ENTITY_CODES):
        combo.setCurrentIndex(i)
        dlg.perform_search()
        assert db.calls[-1]["entity_type"] == mod.pyarchinit_Image_Search.ENTITY_TYPE_MAP[code]
        assert db.calls[-1]["entity_type"] == (None if code == "ALL" else code)


@pytest.mark.parametrize("lang", list(I.LANGS))
def test_the_inventory_field_is_for_finds_only(make, lang):
    dlg, _ = make(lang)
    assert dlg.lineEdit_inventario.isHidden()            # «all» at start
    for code in I.ENTITY_CODES:
        assert dlg.select_entity_type(code)
        hidden = code != "REPERTO"
        assert dlg.lineEdit_inventario.isHidden() is hidden, (lang, code)
        assert dlg.label_inventario.isHidden() is hidden, (lang, code)


@pytest.mark.parametrize("lang", ["it", "el", "ar"])
def test_the_texts_of_the_language_are_applied(make, lang):
    from qgis.PyQt.QtWidgets import QDialogButtonBox
    dlg, _ = make(lang)
    assert dlg.windowTitle() == I.t(lang, "window_title")
    assert dlg.groupBox_filters.title() == I.t(lang, "filters")
    assert dlg.label_us.text() == I.unit_code(lang) + ":"
    assert dlg.label_area_title.text() == I.t(lang, "area_unit")
    assert dlg.checkBox_untagged.text() == I.t(lang, "untagged_only")
    assert dlg.pushButton_goto_record.text() == I.t(lang, "goto_record")
    assert dlg.label_results_count.text() == I.count_text(lang, "found", 0)
    assert dlg.lineEdit_text_search.placeholderText() == I.t(lang, "search_text_hint")
    assert dlg.buttonBox.button(QDialogButtonBox.StandardButton.Close).text() == I.t(lang, "close")
    combo = dlg.comboBox_entity_type
    assert [combo.itemText(i) for i in range(combo.count())] == \
        [I.entity_name(lang, c) for c in I.ENTITY_CODES]
    if lang == "el":
        assert combo.itemText(1) == "ΣΜ" and dlg.windowTitle() == "pyArchInit - Αναζήτηση εικόνων"
    if lang == "it":
        assert combo.itemText(3) == "Materiali" and dlg.windowTitle() == "pyArchInit - Ricerca Immagini"


def test_ut_results_go_to_the_ut_record(make, mod, monkeypatch, boxes):
    db = _FakeDB(tagged=[("t1.png", "UT_7_1", "Progetto A", 7)])
    dlg, _ = make("el", db)
    opened = []
    monkeypatch.setattr(mod.pyarchinit_Image_Search, "_open_ut_form",
                        lambda self, progetto, nr: opened.append((progetto, nr)))
    assert dlg.select_entity_type("UT")
    dlg.perform_search()
    assert db.calls[-1]["entity_type"] == "UT"
    assert dlg.label_results_count.text() == I.count_text("el", "found", 1)
    dlg.listWidget_results.setCurrentRow(0)
    assert dlg.label_entity_info.text() == "UT"
    assert dlg.label_sito_info.text() == "Progetto A"
    dlg.goto_record()
    assert opened == [("Progetto A", "7")]
    assert not boxes


def test_finds_and_pottery_go_to_their_own_number(make, mod, monkeypatch):
    opened = []
    monkeypatch.setattr(mod.pyarchinit_Image_Search, "_open_inventario_form",
                        lambda self, sito, inv: opened.append(("REPERTO", sito, inv)))
    monkeypatch.setattr(mod.pyarchinit_Image_Search, "_open_pottery_form",
                        lambda self, sito, nr: opened.append(("CERAMICA", sito, nr)))
    for code, number in (("REPERTO", 412), ("CERAMICA", 88)):
        db = _FakeDB(tagged=[("t.png", "IMG_1", "Sito", "1", "30", number)])
        dlg, _ = make("pl", db)
        dlg.select_entity_type(code)
        dlg.perform_search()
        dlg.listWidget_results.setCurrentRow(0)
        assert dlg.label_entity_info.text() == I.entity_name("pl", code)
        dlg.goto_record()
        assert opened[-1] == (code, "Sito", str(number))


def test_all_types_shows_the_type_not_a_site_and_does_not_guess_a_record(make, boxes):
    db = _FakeDB(tagged=[("t.png", "IMG_1", "REPERTO")])
    dlg, _ = make("ar", db)
    dlg.perform_search()
    assert db.calls[-1]["entity_type"] is None
    dlg.listWidget_results.setCurrentRow(0)
    assert dlg.label_entity_info.text() == I.entity_name("ar", "REPERTO")
    assert dlg.label_sito_info.text() == "-"
    dlg.goto_record()
    assert boxes[-1][1:] == (I.t("ar", "title_info"), I.t("ar", "choose_entity_type"))


def test_messages_are_in_the_language(make, boxes):
    dlg, _ = make("pl")
    dlg.goto_record()
    assert boxes[-1] == ("information", I.t("pl", "title_info"), I.t("pl", "select_image_first"))
    dlg.DB_MANAGER = None
    dlg.perform_search()
    assert boxes[-1] == ("warning", I.t("pl", "title_warning"), I.t("pl", "db_not_connected"))


# ── the queries, on a copy of the sample database ─────────────────────────

def test_every_code_finds_the_sample_media(tmp_path):
    if not _SAMPLE_DB.is_file():
        pytest.skip("no sample database")
    try:
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    except Exception as e:  # noqa: BLE001
        pytest.skip("db manager not importable: %s" % e)
    db_path = tmp_path / "sample.sqlite"
    shutil.copy(_SAMPLE_DB, db_path)
    db = Pyarchinit_db_management("sqlite:///%s" % db_path)
    db.connection()
    widths = {"US": 5, "CERAMICA": 6, "REPERTO": 6, "TOMBA": 5, "STRUTTURA": 5, "UT": 4}
    for code in I.ENTITY_CODES[1:]:
        rows = db.search_tagged_media_flexible(entity_type=code)
        assert rows, code
        assert all(len(r) == widths[code] for r in rows), code
    ut_rows = db.search_tagged_media_flexible(entity_type="UT", sito="Scavo")
    assert ut_rows and all(r[3] is not None for r in ut_rows)       # nr_ut
    db.engine.dispose()
