"""The US form shows only what concerns the unit type (30 Dec 2026).

«a seconda della unità tipo compaiono solo i dati che riguardano quella
unità». The rule runs here on the real form, loaded from its .ui file.
"""
import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

pytest.importorskip("qgis.PyQt.uic")
from qgis.PyQt import uic                                            # noqa: E402
from qgis.PyQt.QtWidgets import QMainWindow, QDialog, QTableWidgetItem  # noqa: E402

from modules.utility import us_form_by_type as by_type               # noqa: E402
from modules.utility import us_form_texts as texts                    # noqa: E402
from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV  # noqa: E402

UI = ROOT / "gui" / "ui" / "US_USM.ui"
DB = ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
USM = set(by_type.USM_TABS)
ALL = set(by_type.MANAGED_TABS)


@pytest.fixture(scope="module")
def loaded():
    base = QMainWindow if "<widget class=\"QMainWindow\"" in UI.read_text("utf-8")[:3000] else QDialog
    form = base()
    uic.loadUi(str(UI), form)
    return form


@pytest.fixture
def form(loaded):
    for tab in ALL:
        w = getattr(loaded, tab)
        for field in w.findChildren(by_type.QComboBox):
            field.setEditText("")
        for field in w.findChildren(by_type.QLineEdit):
            field.clear()
        for table in w.findChildren(by_type.QTableWidget):
            table.setRowCount(0)
            table.insertRow(0)
    by_type.show_for_unit_type(loaded, "")
    loaded.tabWidget.setCurrentIndex(0)
    return loaded


def hidden(form):
    tabs = form.tabWidget
    return {n for n in ALL if not tabs.isTabVisible(tabs.indexOf(getattr(form, n)))}


def length_shown(form):
    return not form.lineEdit_lunghezza_max.isHidden() and not form.label_87.isHidden()


@pytest.mark.parametrize("lang", sorted(UNIT_TYPE_ABBREV))
def test_layer_and_wall_in_every_language(form, lang):
    layer, wall = UNIT_TYPE_ABBREV[lang]
    by_type.show_for_unit_type(form, layer)
    assert hidden(form) == USM and length_shown(form)
    by_type.show_for_unit_type(form, wall)
    assert hidden(form) == set() and not length_shown(form)
    # width, thickness and heights are the wall's too
    assert not form.lineEdit_larghezza_media.isHidden()
    assert not form.lineEdit_quota_max_abs.isHidden()


@pytest.mark.parametrize("code", sorted(by_type.PARADATA_TYPES))
def test_paradata_have_no_measures(form, code):
    by_type.show_for_unit_type(form, code)
    assert hidden(form) == ALL


@pytest.mark.parametrize("code", ["SF", "USVs", "USVn"])
def test_the_other_units_are_like_a_layer(form, code):
    by_type.show_for_unit_type(form, code)
    assert hidden(form) == USM


@pytest.mark.parametrize("code", ["", None, "XYZ"])
def test_unknown_type_shows_everything(form, code):
    by_type.show_for_unit_type(form, "DOC")
    by_type.show_for_unit_type(form, code)
    assert hidden(form) == set() and length_shown(form)


@pytest.mark.parametrize("code", ["US", "USM", "DOC"])
def test_a_search_shows_everything(form, code):
    by_type.show_for_unit_type(form, code, searching=True)
    assert hidden(form) == set() and length_shown(form)


def notice(form):
    return not form.pushButton_hidden_data.isHidden()


def test_the_type_decides_and_the_button_tells_what_is_hidden(form):
    """US 1 of the example kept its wall tabs because of four values."""
    texts.translate_tabs(form, "it")
    by_type.show_for_unit_type(form, "US")
    assert hidden(form) == USM and not notice(form)
    form.lineEdit_lunghezza_max.setText("2.5")
    form.comboBox_tipo_legante_usm.setEditText("Malta")
    form.tableWidget_colore_materiale_usm.setItem(0, 0, QTableWidgetItem("Rosso"))
    by_type.show_for_unit_type(form, "US")
    assert hidden(form) == USM and notice(form)
    assert form.pushButton_hidden_data.toolTip() == "Leganti USM, Altre caratteristiche USM"
    by_type.show_for_unit_type(form, "US", with_values=True)
    assert hidden(form) == {"tab_6"} and not notice(form)
    by_type.show_for_unit_type(form, "USM")
    assert not length_shown(form) and notice(form)
    by_type.show_for_unit_type(form, "USM", with_values=True)
    assert length_shown(form) and not notice(form)
    by_type.show_for_unit_type(form, "DOC")
    assert hidden(form) == ALL and notice(form)
    by_type.show_for_unit_type(form, "DOC", searching=True)
    assert hidden(form) == set() and not notice(form)
    # nothing has been cleared on the way
    assert form.lineEdit_lunghezza_max.text() == "2.5"
    assert form.comboBox_tipo_legante_usm.currentText() == "Malta"


def test_nothing_covers_anything_in_a_low_window():
    """«+» and «-» ended up over the tables of «Altre caratteristiche USM»."""
    from qgis.PyQt.QtCore import QPoint, QRect
    from qgis.PyQt.QtWidgets import (QApplication, QComboBox, QLabel, QLineEdit,
                                     QPushButton, QTableWidget)
    from modules.utility.pyarchinit_theme_manager import ThemeManager
    form = QDialog()
    uic.loadUi(str(UI), form)
    ThemeManager.apply_theme(form, "light")
    by_type.tidy_layouts(form)
    by_type.tidy_layouts(form)                                        # twice is once
    form.comboBox_modulo_usm.setEditText("x")
    assert by_type.has_values(form.tab_6)                 # the fields are still found
    form.resize(1230, 800)
    form.show()
    for name in by_type.MANAGED_TABS:
        page = getattr(form, name)
        form.tabWidget.setCurrentWidget(page)
        for _ in range(5):
            QApplication.processEvents()
        boxes = {}
        for kind in (QPushButton, QTableWidget, QComboBox, QLineEdit, QLabel):
            for w in page.findChildren(kind):
                if (w.objectName() and not w.objectName().startswith("qt_") and w.isVisible()
                        and not isinstance(w.parentWidget(), (QComboBox, QTableWidget))):
                    boxes[w.objectName()] = QRect(w.mapTo(form, QPoint(0, 0)), w.size())
        names = sorted(boxes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                both = boxes[a].intersected(boxes[b])
                assert both.height() <= 2 or both.width() <= 2, (name, a, b)
    form.close()
    for name in ("label_116", "label_118"):                  # they were cut in half
        assert getattr(form, name).maximumHeight() > 100
    assert "tidy_layouts(self)" in (ROOT / "tabs" / "US_USM.py").read_text("utf-8")


def test_the_wheel_never_changes_a_value():
    from qgis.PyQt.QtCore import QPoint, QPointF, Qt
    from qgis.PyQt.QtGui import QWheelEvent
    from qgis.PyQt.QtWidgets import QApplication
    form = QDialog()
    uic.loadUi(str(UI), form)
    by_type.tidy_layouts(form)
    form.resize(1230, 700)
    form.tabWidget.setCurrentWidget(form.tab_6)
    form.show()
    QApplication.processEvents()
    combo = form.comboBox_lavorazione_lat
    combo.setCurrentIndex(1)
    bar = form.tab_6.findChild(by_type.QScrollArea).verticalScrollBar()
    assert bar.maximum() > 0
    middle = QPointF(combo.rect().center())
    QApplication.sendEvent(combo, QWheelEvent(
        middle, QPointF(combo.mapToGlobal(combo.rect().center())), QPoint(0, 0), QPoint(0, -120),
        Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase, False))
    assert combo.currentIndex() == 1 and bar.value() > 0
    form.close()


def test_the_open_tab_goes_somewhere_sensible(form):
    tabs = form.tabWidget
    tabs.setCurrentWidget(form.tab_6)
    by_type.show_for_unit_type(form, "US")
    assert tabs.currentWidget() is form.tab_7
    by_type.show_for_unit_type(form, "DOC")
    assert tabs.currentWidget() is form.tab
    tabs.setCurrentWidget(form.tab_5)
    by_type.show_for_unit_type(form, "US")
    assert tabs.currentWidget() is form.tab_5


@pytest.mark.parametrize("lang", sorted(UNIT_TYPE_ABBREV))
def test_tab_titles_in_every_language(form, lang):
    titles = texts.TAB_TITLES[lang]
    assert len(titles) == len(texts.TAB_ORDER) and all(titles)
    texts.translate_tabs(form, lang)
    tabs = form.tabWidget
    shown = [tabs.tabText(i) for i in range(tabs.count())]
    assert shown == list(titles[:len(shown)]) and len(shown) == 13
    # the wall tabs carry the code this language writes on a wall
    assert all(UNIT_TYPE_ABBREV[lang][1] in titles[i] for i in (8, 9, 10))
    if lang != "en":
        assert sum(a == b for a, b in zip(titles, texts.TAB_TITLES["en"])) <= 2


def test_the_form_uses_the_shared_titles():
    source = (ROOT / "tabs" / "US_USM.py").read_text("utf-8")
    assert "translate_tabs(self, self.L)" in source
    assert "self.tabWidget.setTabText(" not in source


def test_the_form_asks_at_the_right_moments():
    """US_USM.py cannot be imported here: its own method runs on a stand-in,
    and the calls are read from the syntax tree."""
    import ast
    tree = ast.parse((ROOT / "tabs" / "US_USM.py").read_text("utf-8"))
    methods = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}

    def calls(name):
        return [n for n in ast.walk(methods[name]) if isinstance(n, ast.Call)
                and getattr(n.func, "attr", "") == "show_fields_of_unit_type"]
    assert len(calls("empty_fields")) == len(calls("empty_fields_nosite")) == 1
    (fill,) = calls("fill_fields")
    assert [k.arg for k in fill.keywords] == ["filling"]

    space = {"QgsMessageLog": None, "Qgis": None}
    exec(compile(ast.Module([methods["show_fields_of_unit_type"]], []), "us", "exec"), space)
    seen = []
    original = by_type.show_for_unit_type
    by_type.show_for_unit_type = lambda f, t, searching, with_values: seen.append(
        (t, searching, with_values))
    try:
        me = SimpleNamespace(BROWSE_STATUS="f", label_gis_elevations=SimpleNamespace(
            clear=lambda: None), comboBox_unita_tipo=SimpleNamespace(
            currentText=lambda: "US"))
        space["show_fields_of_unit_type"](me, "US")
        space["show_fields_of_unit_type"](me, filling=True)
        me.BROWSE_STATUS = "n"
        space["show_fields_of_unit_type"](me, "US")
        space["show_fields_of_unit_type"](me, with_values=True)
    finally:
        by_type.show_for_unit_type = original
    assert seen == [("US", True, False), ("US", False, False), ("US", False, False),
                    ("US", False, True)]


def test_example_paradata_have_no_measures():
    from scripts.fill_example_us import MISURE
    con = sqlite3.connect(f"file:{DB}?mode=ro&immutable=1", uri=True)
    marks = ",".join("?" * len(by_type.PARADATA_TYPES))
    total, *filled = con.execute(
        "SELECT count(*), %s FROM us_table WHERE unita_tipo IN (%s)"
        % (",".join("count(%s)" % m for m in MISURE), marks),
        sorted(by_type.PARADATA_TYPES)).fetchone()
    con.close()
    assert total == 70 and set(filled) == {0}


def test_example_wall_data_are_only_on_walls():
    walls = sorted({pair[1] for pair in UNIT_TYPE_ABBREV.values()})
    con = sqlite3.connect(f"file:{DB}?mode=ro&immutable=1", uri=True)
    total, *filled = con.execute(
        "SELECT count(*), count(reimp), count(uso_primario_usm), count(cons_legante), "
        "count(un_ed_riass) FROM us_table WHERE unita_tipo NOT IN (%s)"
        % ",".join("?" * len(walls)), walls).fetchone()
    con.close()
    assert total == 480 and set(filled) == {0}
