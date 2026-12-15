"""Import tool vs translated mapper names, and the Greek unit codes (15 Dec 2026).

1. The import tab of the configuration dialog read the mapper class from the
   visible text of ``comboBox_mapper_read`` / ``comboBox_geometry_read``;
   ten catalogues translated those items («POTTERY» → «CERAMICA», «PYUSM» →
   «PYWSU» …) and the import looked for a class that does not exist. Each
   item now carries its code (``modules/utility/combo_codes.py``) and the
   dialog reads the code. The same for ``sslmode`` (libpq keywords), «Si/No»
   of the experimental option and the Graphviz keywords of the matrix
   settings.
2. Greek: the masonry unit is ΤΣΜ (not ΤΚΕ), the stratigraphic unit ΣΜ (not
   SU/US/ΣΕ); old labels stay accepted where they were lookup keys.
"""
from __future__ import annotations

import ast
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.utility import combo_codes as cc  # noqa: E402

_CONFIG_PY = (_ROOT / "gui" / "pyarchinitConfigDialog.py").read_text(encoding="utf-8")
_LOCALES = sorted(Path(p).stem.replace("pyarchinit_plugin_", "")
                  for p in glob.glob(str(_ROOT / "i18n" / "pyarchinit_plugin_*.qm")))
_MATRIX_UI = str(_ROOT / "gui" / "ui" / "Setting_Matrix.ui")
_GRAPHVIZ_BOXES = ["combo_box"] + ["combo_box_%d" % n for n in range(2, 41)]

MAPPER_CODES = cc.ui_combo_sources(names=["comboBox_mapper_read"])["comboBox_mapper_read"]
GEOMETRY_CODES = cc.ui_combo_sources(names=["comboBox_geometry_read"])["comboBox_geometry_read"]


# ── the identifiers themselves ─────────────────────────────────────────────

def test_the_codes_are_the_ui_source_texts():
    assert MAPPER_CODES[:4] == ["", "SITE", "US", "PERIODIZZAZIONE"]
    assert {"POTTERY", "TMA", "TMA_MATERIALI", "MEDIATOENTITY", "ALL"} <= set(MAPPER_CODES)
    assert GEOMETRY_CODES[:4] == ["", "PYSITO_POLYGON", "PYSITO_POINT", "PYUS"]
    assert cc.ui_combo_sources(names=["comboBox_sslmode"])["comboBox_sslmode"] == \
        ["allow", "prefer", "require", "disable"]


def _mapper_module():
    try:
        from modules.db import pyarchinit_db_mapper as m
    except Exception as e:                          # noqa: BLE001
        pytest.skip("mapper not importable: %s" % e)
    return m


@pytest.mark.parametrize("code", [c for c in MAPPER_CODES + GEOMETRY_CODES if c and c != "ALL"])
def test_every_item_names_a_mapper_class_the_import_handles(code):
    from modules.db import db_migrator
    m = _mapper_module()
    assert getattr(m, code, None) is not None, code
    if code in GEOMETRY_CODES:
        assert "mapper_class_write == '%s'" % code in _CONFIG_PY
    else:
        assert cc.mapper_table(code), code
        assert (code in db_migrator.HANDLED_BY_MIGRATOR
                or "mapper_class_write == '%s'" % code in _CONFIG_PY
                or "mapper_class_write=='%s'" % code in _CONFIG_PY), code


def test_mapper_table():
    _mapper_module()
    assert cc.mapper_table("US") == "us_table"
    assert cc.mapper_table("POTTERY") == "pottery_table"
    assert cc.mapper_table("TMA_MATERIALI") and cc.mapper_table("TMA_MATERIALI") != cc.mapper_table("POTTERY")
    assert cc.mapper_table("") is None and cc.mapper_table("ALL") is None
    assert cc.mapper_table("CERAMICA") is None


def test_the_dialog_reads_codes_not_texts():
    for name in ("comboBox_mapper_read", "comboBox_geometry_read", "comboBox_sslmode",
                 "comboBox_experimental", "comboBox_server_rd", "comboBox_server_wt"):
        assert "%s.currentText()" % name not in _CONFIG_PY, name
    assert "combo_codes.tag_config_dialog(self)" in _CONFIG_PY
    # check_table used positions of an older list (TMA showed the pottery fields)
    assert "comboBox_mapper_read.currentIndex()==" not in _CONFIG_PY
    assert "comboBox_mapper_read.currentIndex() ==" not in _CONFIG_PY


def test_sslmode_and_experimental_values():
    for good in cc.SSLMODES:
        assert cc.normalize_sslmode(good) == good
    assert cc.normalize_sslmode("permetti") == "allow"
    assert cc.normalize_sslmode("erforderlich") == "require"
    assert cc.normalize_sslmode("désactiver") == "disable"
    assert cc.normalize_sslmode("PREFER") == "prefer"
    assert cc.normalize_sslmode("") == "allow" and cc.normalize_sslmode("rubbish") == "allow"
    for yes in ("Si", "Yes", "Ja", "Ναι", "Sim", "Tak", "نعم"):
        assert cc.experimental_code(yes) == "Si"
    for no in ("No", "Nein", "Όχι", "", None):
        assert cc.experimental_code(no) == "No"
    plugin = (_ROOT / "pyarchinitPlugin.py").read_text(encoding="utf-8")
    values = ast.literal_eval(re.search(r"EXPERIMENTAL_YES_VALUES = (\(.*?\))", plugin).group(1))
    assert set(cc.EXPERIMENTAL_YES_VALUES) <= set(values)


# ── the widgets, under every catalogue ────────────────────────────────────

@pytest.fixture(scope="module")
def qt():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from qgis.core import QgsApplication
        from qgis.PyQt.QtCore import QCoreApplication, QTranslator  # noqa: F401
        from qgis.PyQt.QtWidgets import QComboBox, QDialog  # noqa: F401
        from qgis.PyQt import uic  # noqa: F401
    except ImportError:
        pytest.skip("QGIS not available")
    app = QgsApplication.instance()
    if app is None:
        app = QgsApplication([], False)
        app.initQgis()
    return app


def _load_ui(path, locale):
    """The .ui as Qt builds it with the catalogue of *locale* installed."""
    from qgis.PyQt.QtCore import QCoreApplication, QTranslator
    from qgis.PyQt.QtWidgets import QDialog
    from qgis.PyQt import uic
    tr = QTranslator()
    assert tr.load(str(_ROOT / "i18n" / ("pyarchinit_plugin_%s.qm" % locale)))
    QCoreApplication.installTranslator(tr)
    try:
        dialog = QDialog()
        uic.loadUi(path, dialog)
    finally:
        QCoreApplication.removeTranslator(tr)
    return dialog


def _codes_of(combo):
    out = []
    for i in range(combo.count()):
        combo.setCurrentIndex(i)
        out.append(cc.combo_code(combo))
    return out


@pytest.mark.parametrize("locale", _LOCALES)
def test_import_tool_resolves_every_item_in_every_language(qt, locale):
    dialog = _load_ui(cc.CONFIG_UI, locale)
    cc.tag_config_dialog(dialog)
    assert _codes_of(dialog.comboBox_mapper_read) == MAPPER_CODES
    assert _codes_of(dialog.comboBox_geometry_read) == GEOMETRY_CODES
    assert _codes_of(dialog.comboBox_sslmode) == ["allow", "prefer", "require", "disable"]
    assert _codes_of(dialog.comboBox_experimental) == ["Si", "No"]
    assert _codes_of(dialog.comboBox_Database) == ["sqlite", "postgres"]
    # table / mapper names are shown as they are
    for i, code in enumerate(MAPPER_CODES):
        if code != "ALL":
            assert dialog.comboBox_mapper_read.itemText(i) == code, (locale, code)
    for i, code in enumerate(GEOMETRY_CODES):
        assert dialog.comboBox_geometry_read.itemText(i) == code, (locale, code)


def test_any_future_translation_cannot_reach_the_code(qt):
    """Whatever text an item shows, the code read is the .ui source."""
    from qgis.PyQt.QtWidgets import QComboBox
    combo = QComboBox()
    combo.setEditable(True)
    combo.addItems(["ΚΑΤΙ_%d" % i for i in range(len(MAPPER_CODES))])
    cc.tag_combo(combo, MAPPER_CODES, show_codes=False)        # keep the strange texts
    assert _codes_of(combo) == MAPPER_CODES
    combo.setCurrentIndex(MAPPER_CODES.index("POTTERY"))
    combo.clearEditText()                                      # the tab clears the other box
    assert cc.combo_code(combo) == ""
    combo.setEditText("pottery")                               # typed by hand
    assert cc.combo_code(combo) == "POTTERY"
    combo.setEditText("ΚΑΤΙ_%d" % MAPPER_CODES.index("TMA"))
    assert cc.combo_code(combo) == "TMA"
    assert cc.select_code(combo, "US") and cc.combo_code(combo) == "US"
    assert not cc.select_code(combo, "CERAMICA")


@pytest.mark.parametrize("locale", _LOCALES)
def test_matrix_settings_keep_the_graphviz_keywords(qt, locale):
    dialog = _load_ui(_MATRIX_UI, locale)
    cc.restore_source_texts(dialog, _MATRIX_UI, names=_GRAPHVIZ_BOXES)
    sources = cc.ui_combo_sources(_MATRIX_UI, _GRAPHVIZ_BOXES)
    for name, items in sources.items():
        combo = getattr(dialog, name)
        assert [combo.itemText(i) for i in range(len(items))] == items, (locale, name)
    src = (_ROOT / "tabs" / "pyarchinit_setting_matrix.py").read_text(encoding="utf-8")
    assert "restore_source_texts(self, _UI_PATH, names=_GRAPHVIZ_BOXES)" in src


def test_catalogues_leave_the_code_items_untranslated():
    """The .ts files: mapper, geometry, server and sslmode items translate to themselves."""
    codes = set()
    for name, show in cc.CONFIG_CODE_COMBOS.items():
        if show:
            codes |= {c for c in cc.ui_combo_sources(names=[name]).get(name, [])
                      if c and c not in cc.TRANSLATABLE_ITEMS.get(name, ())}
    for ts in sorted((_ROOT / "i18n").glob("pyarchinit_plugin_*.ts")):
        for ctx in ET.parse(ts).iter("context"):
            if ctx.findtext("name") != "Dialog_Config":
                continue
            for msg in ctx.findall("message"):
                src, tr = msg.findtext("source"), msg.find("translation")
                if src in codes and tr is not None and tr.get("type") not in ("vanished", "obsolete"):
                    assert tr.text in (None, src), (ts.name, src, tr.text)


# ── 2. Greek ────────────────────────────────────────────────────────────────

_GREEK = r"[Ͱ-Ͽἀ-῿]"
_TKE = re.compile(rf"(?<!{_GREEK})ΤΚΕ(?!{_GREEK})")
_SE = re.compile(rf"(?<!{_GREEK})Τ?ΣΕ(?!{_GREEK})")
_LATIN_SU = re.compile(r"(?<![A-Za-z_])(SU|US|USM|WSU|SUs)(?![A-Za-z_0-9])")


def _el_block(text, name):
    for m in re.finditer(r"elif L\s*==\s*'el':\s*\n(.*?)(?=\n\s*elif L|\n\s*else:|\n    [A-Za-z_]+ = |\Z)",
                         text, re.S):
        mm = re.search(rf"{name} = (\{{.*?\n\s*\}}|\[.*?\n\s*\])", m.group(1), re.S)
        if mm:
            return ast.literal_eval(mm.group(1).replace("ID_TABLE", "'ID'"))
    return None


def test_greek_masonry_label_is_tsm_and_tke_still_accepted():
    text = (_ROOT / "tabs" / "US_USM.py").read_text(encoding="utf-8")
    items = _el_block(text, "SORT_ITEMS")
    conv = _el_block(text, "CONVERSION_DICT")
    assert not any("ΤΚΕ" in i for i in items)
    tsm = [i for i in items if "ΤΣΜ" in i]
    assert len(tsm) == 14 and set(items) <= set(conv)
    for label in tsm:
        assert conv[label] == conv[label.replace("ΤΣΜ", "ΤΚΕ")]     # old label, same column
    for line in text.splitlines():
        if _TKE.search(line):
            assert "earlier label" in line, line


def test_no_tke_displayed_anywhere():
    paths = list((_ROOT / "tabs").glob("*.py")) + list((_ROOT / "gui").glob("*.py")) + [
        _ROOT / "modules" / "gis" / "pyarchinit_pyqgis.py",
        _ROOT / "i18n" / "pyarchinit_plugin_el_GR.ts"]
    paths += list((_ROOT / "docs" / "tutorials" / "el").glob("*.md"))
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if _TKE.search(line):
                assert "earlier label" in line, f"{path.name}: {line.strip()[:80]}"


def test_masonry_checks_know_both_codes():
    from modules.utility import pyarchinit_i18n_stratigraphic as I
    assert I.is_usm_type("ΤΣΜ") and I.is_usm_type("ΤΚΕ")
    assert I.get_unit_type_items("el")[:2] == ("ΣΜ", "ΤΣΜ")        # never offered
    try:
        from modules.utility import pyarchinit_exp_USsheet_pdf as m
    except Exception as e:                          # noqa: BLE001
        pytest.skip(str(e))
    assert m._is_masonry("ΤΣΜ") and m._is_masonry("ΤΚΕ") and not m._is_masonry("ΣΜ")


def test_greek_ts_has_no_latin_unit_codes():
    keep = {("Dialog_Config", "US")}                 # the mapper class name
    for ctx in ET.parse(_ROOT / "i18n" / "pyarchinit_plugin_el_GR.ts").iter("context"):
        name = ctx.findtext("name")
        for msg in ctx.findall("message"):
            tr = msg.find("translation")
            if tr is None or not tr.text or tr.get("type") in ("vanished", "obsolete"):
                continue
            if (name, msg.findtext("source")) in keep:
                continue
            assert not _LATIN_SU.search(tr.text), (name, tr.text[:80])
            assert not _TKE.search(tr.text) and not _SE.search(tr.text), (name, tr.text[:80])


@pytest.mark.parametrize("ctx,src,expected", [
    ("DialogUS", "US", "ΣΜ"),
    ("DialogUS", "USM", "ΤΣΜ"),
    ("DialogUS", "US/USM", "ΣΜ/ΤΣΜ"),
    ("DialogSite", "US", "ΣΜ"),         # stored as unita_tipo: the Greek unit codes
    ("DialogSite", "USM", "ΤΣΜ"),
    ("DialogUS", "Lunghezza USM  (metri)", "Μήκος ΤΣΜ (μέτρα)"),
    ("Dialog_Matrix", "USV connection", "Σύνδεση USV"),
    ("Dialog_eta", "1 s", "1 s"),
    ("Dialog_Config", "US", "US"),
    ("Dialog_Config", "POTTERY", "POTTERY"),
])
def test_greek_qm(qt, ctx, src, expected):
    from qgis.PyQt.QtCore import QTranslator
    tr = QTranslator()
    assert tr.load(str(_ROOT / "i18n" / "pyarchinit_plugin_el_GR.qm"))
    assert tr.translate(ctx, src) == expected


def test_greek_tutorials_and_codes_say_sm():
    paths = list((_ROOT / "docs" / "tutorials" / "el").glob("*.md")) + [_ROOT / "tabs" / "codici_el.html"]
    for path in paths:
        text = path.read_text(encoding="utf-8")
        assert not _SE.search(text), path.name
        assert not _TKE.search(text), path.name
    # words that merely contain the letters are untouched
    ext = (_ROOT / "docs" / "tutorials" / "el" / "36_extended_matrix_s3dgraphy.md").read_text(encoding="utf-8")
    assert "ΤΡΟΠΟΠΟΙΗΣΕ" in ext
