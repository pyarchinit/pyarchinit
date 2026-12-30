"""The nine measures that nobody could fill in, and the GIS elevations
(30 Dec 2026). Blocked in the .ui since 2020; now written by hand, or the
min and max absolute elevation taken from the points of the unit."""
import ast
import string
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
pytest.importorskip("qgis.PyQt.uic")

from sqlalchemy import create_engine, text                            # noqa: E402

from modules.db.pyarchinit_db_manager import Pyarchinit_db_management  # noqa: E402
from modules.utility import us_form_by_type as by_type                 # noqa: E402
from modules.utility import us_form_texts as texts                     # noqa: E402
from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV  # noqa: E402
from modules.utility.us_elevations import gis_elevations               # noqa: E402
from tests.utility.test_us_form_by_type import form, loaded            # noqa: E402,F401

DB = ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
SITE = "Scavo archeologico"


class Manager:
    """The plugin's own execute_sql on any engine."""
    def __init__(self, engine):
        self.engine = engine

    execute_sql = Pyarchinit_db_management.execute_sql


ROWS = [("pyarchinit_quote", "5", 10.0, "m", None), ("pyarchinit_quote", "5", 0.0, "m", "US"),
        ("pyarchinit_quote", "5", 99.0, "m", "USM"), ("pyarchinit_quote_usm", "5", 77.0, "m", None),
        ("pyarchinit_quote", "6", 1.0, "m", None), ("pyarchinit_quote", "6", 2.0, "s.l.m.", None),
        ("pyarchinit_quote", "7", None, "m", None)]


@pytest.fixture(params=["sqlite", "postgresql"])
def manager(request):
    if request.param == "sqlite":
        engine = create_engine("sqlite://", poolclass=__import__(
            "sqlalchemy.pool", fromlist=["StaticPool"]).StaticPool)
    else:
        from tests.sync.conftest_pg import PG_CONN_STR
        engine = create_engine(PG_CONN_STR, connect_args={
            "connect_timeout": 3, "options": "-csearch_path=prova_quote"})
        try:
            with engine.begin() as con:
                con.execute(text("CREATE SCHEMA IF NOT EXISTS prova_quote"))
        except Exception:
            pytest.skip("PostgreSQL not reachable")
    with engine.begin() as con:
        for table in ("pyarchinit_quote", "pyarchinit_quote_usm"):
            con.execute(text("CREATE TABLE %s (sito_q TEXT, area_q TEXT, us_q TEXT, "
                             "quota_q FLOAT, unita_misu_q TEXT, unita_tipo_q TEXT)" % table))
        for table, unit, value, measure, kind in ROWS:
            con.execute(text("INSERT INTO %s VALUES ('L''Aquila','1',:u,:v,:m,:k)" % table),
                        {"u": unit, "v": value, "m": measure, "k": kind})
    yield Manager(engine)
    if request.param == "postgresql":
        with engine.begin() as con:
            con.execute(text("DROP SCHEMA prova_quote CASCADE"))
    engine.dispose()


def test_points_of_the_right_unit(manager):
    read = lambda unit, kind: tuple(gis_elevations(manager, "L'Aquila", "1", unit, kind))  # noqa: E731
    assert read("5", "US") == (2, 0.0, 10.0, ["m"])
    assert read("5", "USM") == (3, 10.0, 99.0, ["m"])
    assert read("6", "US")[3] == ["m", "s.l.m."]
    assert read("7", "US") == read("999", "US") == (0, None, None, [])


def _press(form, manager, **state):                                    # noqa: F811
    tree = ast.parse((ROOT / "tabs" / "US_USM.py").read_text("utf-8"))
    method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                  and n.name == "take_gis_elevations")
    space = {"QgsMessageLog": SimpleNamespace(logMessage=lambda *a: None),
             "Qgis": SimpleNamespace(Warning=1)}
    exec(compile(ast.Module([method], []), "us", "exec"), space)
    form.BROWSE_STATUS, form.L, form.DB_MANAGER = state.get("mode", "b"), "it", manager
    form.label_gis_elevations.clear()
    form.comboBox_sito.setEditText("L'Aquila")
    form.comboBox_area.setEditText("1")
    form.lineEdit_us.setText(state["unit"])
    form.comboBox_unita_tipo.setEditText("US")
    space["take_gis_elevations"](form)
    return (form.lineEdit_quota_min_abs.text(), form.lineEdit_quota_max_abs.text(),
            form.label_gis_elevations.text())


def test_the_button_fills_only_what_is_empty(form, manager):            # noqa: F811
    low, high, said = _press(form, manager, unit="5")
    assert (low, high) == ("0.00", "10.00") and "Punti quota: 2" in said
    form.lineEdit_quota_min_abs.setText("3.5")
    form.lineEdit_quota_max_abs.clear()
    low, high, said = _press(form, manager, unit="5")
    assert (low, high) == ("3.5", "10.00") and "già compilati" in said


@pytest.mark.parametrize("unit,mode,words", [
    ("6", "b", "diverse"), ("7", "b", "Nessun punto"), ("5", "f", "")])
def test_the_button_leaves_the_fields_alone(form, manager, unit, mode, words):  # noqa: F811
    low, high, said = _press(form, manager, unit=unit, mode=mode)
    assert low == high == "" and (words in said if words else said == "")


def test_a_database_that_fails_is_said(form):                          # noqa: F811
    broken = Manager(create_engine("sqlite://"))
    assert "Impossibile" in _press(form, broken, unit="5")[2]


def test_the_example_has_points():
    manager = Manager(create_engine(f"sqlite:///file:{DB}?mode=ro&immutable=1&uri=true"))
    units = manager.execute_sql(
        "SELECT area, us, unita_tipo FROM us_table WHERE sito = :s AND unita_tipo = 'US'",
        {"s": SITE}, raise_on_error=True)
    found = [gis_elevations(manager, SITE, *u) for u in units]
    assert sum(f.count > 0 for f in found) > 10


def test_every_measure_can_be_written(form):                           # noqa: F811
    by_type.set_up_measures(form)
    for name in by_type.MEASURE_FIELDS:
        assert getattr(form, name).isEnabledTo(form.tab_7), name


@pytest.mark.parametrize("typed,shown", [
    ("12,5", "12.5"), ("-0,30", "-0.30"), ("0", "0"), ("12a", "12"),
    ("1.234", "1.23"), ("12345", "1234"), ("", "")])
def test_what_is_typed_is_a_number(form, typed, shown):                # noqa: F811
    by_type.set_up_measures(form)
    field = form.lineEdit_quota_relativa
    field.clear()
    for letter in typed:
        field.insert(letter)
    assert field.text() == shown


def test_zero_is_a_value():
    fields = by_type.MEASURE_FIELDS[3:]
    for path in ("tabs/US_USM.py", "tabs/Pdf_export.py"):
        source = (ROOT / path).read_text("utf-8")
        for name in fields:
            column = name.replace("lineEdit_", "")
            assert f"].{column}:" not in source, (path, column)
            assert f"].{column} is None:" in source, (path, column)


@pytest.mark.parametrize("lang", sorted(UNIT_TYPE_ABBREV))
def test_buttons_and_messages_in_every_language(form, lang):           # noqa: F811
    assert len(texts.BUTTON_TEXTS[lang]) == len(texts.BUTTONS)
    texts.translate_buttons(form, lang)
    for name, (label, tip) in zip(texts.BUTTONS, texts.BUTTON_TEXTS[lang]):
        assert getattr(form, name).text() == label
        # its tip is the list of what is hidden
        assert tip or name == "pushButton_hidden_data"
    names = lambda t: {f for _, f, _, _ in string.Formatter().parse(t) if f}  # noqa: E731
    for key, italian in texts.ELEVATION_MESSAGES["it"].items():
        here = texts.ELEVATION_MESSAGES[lang][key]
        assert names(here) == names(italian) and (lang == "it" or here != italian)
