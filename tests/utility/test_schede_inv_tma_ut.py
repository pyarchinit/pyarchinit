"""Schede Inventario materiali, TMA e UT: campi persi, audit, thesaurus (21-12-2026).

1. Inventario materiali: schedatore, date_scheda, punto_rinv, negativo_photo
   e diapositiva li scriveva solo ``insert_new_rec``; mancavano da
   ``TABLE_FIELDS`` e da ``set_LIST_REC_TEMP``, quindi modificando un record
   esistente le modifiche si perdevano, e ``fill_fields`` non ricaricava
   schedatore e data.
2. TMA: ogni salvataggio riscriveva ``nsc`` vuoto; created_at/created_by e
   updated_at/updated_by non si riempivano mai, e ``check_for_duplicate``
   (che filtra su created_at) non poteva scattare; il riempimento dei
   materiali dall'inventario scriveva 8 valori in una tabella di 7 colonne.
3. UT: le tendine del thesaurus cercavano lingua 'it_IT', l'updater scrive
   'IT': in italiano restavano vuote.

Le schede non si costruiscono intere (media, mappa, database): si prendono i
metodi veri dalla classe e si fanno girare su un oggetto con widget Qt veri.
"""
from __future__ import annotations

import datetime
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import pytest

_ROOT = Path(__file__).resolve().parents[2]
for p in (str(_ROOT), str(_ROOT.parent), str(_ROOT / "gui" / "ui")):
    if p not in sys.path:
        sys.path.insert(0, p)


def _import_tab(name):
    pytest.importorskip("qgis.PyQt.QtWidgets")
    try:
        importlib.import_module(_ROOT.name)
        return importlib.import_module(_ROOT.name + ".tabs." + name)
    except Exception as e:  # noqa: BLE001
        pytest.skip("%s non importabile: %s" % (name, e))


@pytest.fixture(scope="module")
def inv():
    return _import_tab("Inv_Materiali")


@pytest.fixture(scope="module")
def tma():
    return _import_tab("Tma")


@pytest.fixture(scope="module")
def ut():
    return _import_tab("UT")


def _stand_in(cls, names, **attrs):
    """Oggetto con i metodi veri di `cls` e widget creati al primo uso."""
    from qgis.PyQt.QtWidgets import QComboBox, QLineEdit, QTableWidget, QTextEdit
    from qgis.gui import QgsDateTimeEdit

    def make(prefix_cls):
        w = prefix_cls()
        if isinstance(w, QComboBox):
            w.setEditable(True)
        if isinstance(w, QTableWidget):
            w.setColumnCount(2)
        return w

    kinds = (("lineEdit", QLineEdit), ("comboBox", QComboBox), ("textEdit", QTextEdit),
             ("tableWidget", QTableWidget), ("mDateTimeEdit", QgsDateTimeEdit))

    def __getattr__(self, name):
        if name.startswith("_"):
            raise AttributeError(name)
        for prefix, k in kinds:
            if name.startswith(prefix):
                w = make(k)
                break
        else:
            w = mock.MagicMock(name=name)
        object.__setattr__(self, name, w)
        return w

    body = {n: cls.__dict__[n] for n in names}
    body["__getattr__"] = __getattr__
    obj = type("StandIn", (object,), body)()
    for k, v in attrs.items():
        object.__setattr__(obj, k, v)
    return obj


# ── 1. Inventario materiali ───────────────────────────────────────────────

_INV_METHODS = ("set_LIST_REC_TEMP", "set_LIST_REC_CORR", "records_equal_check", "table2dict",
                "_get_sub_inv_value", "_safe_str", "fill_fields", "tableInsertData")
_INV_NEW = ("_get_date_scheda", "_date_scheda_shown", "_set_date_scheda", "_list_field_value",
            "_empty_scheda_fields")
_CINQUE = ("schedatore", "date_scheda", "punto_rinv", "negativo_photo", "diapositiva")


def _inv_form(inv, record):
    C = inv.pyarchinit_Inventario_reperti
    names = _INV_METHODS + tuple(n for n in _INV_NEW if n in C.__dict__)
    form = _stand_in(C, names, TABLE_FIELDS=C.TABLE_FIELDS,
                     _DATE_SCHEDA_FORMATS=getattr(C, "_DATE_SCHEDA_FORMATS", ()),
                     DATA_LIST=[record], REC_CORR=0)
    form.fill_fields(0)
    return form


def _inv_record(**over):
    rec = {f: None for f in ("sito", "numero_inventario", "tipo_reperto", "criterio_schedatura",
                             "definizione", "descrizione", "area", "us", "lavato", "nr_cassa",
                             "luogo_conservazione", "stato_conservazione", "datazione_reperto",
                             "elementi_reperto", "misurazioni", "rif_biblio", "tecnologie",
                             "forme_minime", "forme_massime", "totale_frammenti", "corpo_ceramico",
                             "rivestimento", "diametro_orlo", "peso", "tipo", "eve_orlo",
                             "repertato", "diagnostico", "n_reperto", "tipo_contenitore",
                             "struttura", "years", "sub_inv") + _CINQUE}
    rec.update(sito="Sito A", numero_inventario=12, area="1", us="101",
               elementi_reperto="[]", misurazioni="[]", rif_biblio="[]", tecnologie="[]")
    rec.update(over)
    return SimpleNamespace(**rec)


def test_inv_the_five_fields_are_saved_on_update_in_the_same_order(inv):
    C = inv.pyarchinit_Inventario_reperti
    for f in _CINQUE:
        assert f in C.TABLE_FIELDS, f
    form = _inv_form(inv, _inv_record())
    form.comboBox_compilatore.setEditText("Rossi")
    form.lineEdit_punto_rinv.setText("angolo NE")
    form.tableWidget_negative.setRowCount(1)
    from qgis.PyQt.QtWidgets import QTableWidgetItem
    form.tableWidget_negative.setItem(0, 0, QTableWidgetItem("N12"))
    form.set_LIST_REC_TEMP()
    assert len(form.DATA_LIST_REC_TEMP) == len(C.TABLE_FIELDS)
    temp = dict(zip(C.TABLE_FIELDS, form.DATA_LIST_REC_TEMP))
    assert temp["sito"] == "Sito A" and temp["us"] == "101"
    assert temp["schedatore"] == "Rossi"
    assert temp["punto_rinv"] == "angolo NE"
    assert temp["negativo_photo"] == str([["N12"]])
    assert form.records_equal_check() == 1


def test_inv_fill_fields_reloads_them_and_an_untouched_record_is_unchanged(inv):
    rec = _inv_record(schedatore="Bianchi", date_scheda="2019-05-03", punto_rinv="P3",
                      negativo_photo=str([["n1", "a"]]), diapositiva=str([["d1", "b"]]))
    form = _inv_form(inv, rec)
    assert form.comboBox_compilatore.currentText() == "Bianchi"
    assert form.mDateTimeEdit_date.dateTime().toString("yyyy-MM-dd") == "2019-05-03"
    assert form.lineEdit_punto_rinv.text() == "P3"
    assert form.records_equal_check() == 0

    from qgis.PyQt.QtCore import QDate, QDateTime, QTime
    form.mDateTimeEdit_date.setDateTime(QDateTime(QDate(2020, 1, 2), QTime(0, 0)))
    form.set_LIST_REC_TEMP()
    temp = dict(zip(form.TABLE_FIELDS, form.DATA_LIST_REC_TEMP))
    assert temp["date_scheda"] == "2020-01-02"
    assert form.records_equal_check() == 1


@pytest.mark.parametrize("stored", [None, "", "None", "maggio 2019", "03/05/2019"])
def test_inv_old_records_empty_or_odd_dates_are_kept_as_they_are(inv, stored):
    """Un record vecchio non toccato non risulta modificato e non riceve la
    data di oggi; un testo che non è una data resta com'era."""
    rec = _inv_record(date_scheda=stored, negativo_photo=None, diapositiva="[]")
    form = _inv_form(inv, rec)
    assert form.records_equal_check() == 0
    form.set_LIST_REC_TEMP()
    temp = dict(zip(form.TABLE_FIELDS, form.DATA_LIST_REC_TEMP))
    assert str(temp["date_scheda"] or "") in ("", "None", str(stored))
    if not stored or stored == "None":
        assert form.mDateTimeEdit_date.isNull()
        assert form._get_date_scheda() in ("", None, "None")


def test_inv_a_new_record_starts_with_the_five_fields_empty(inv):
    rec = _inv_record(schedatore="Bianchi", date_scheda="2019-05-03", punto_rinv="P3",
                      negativo_photo=str([["n1", "a"]]))
    form = _inv_form(inv, rec)
    form._empty_scheda_fields()
    assert form.comboBox_compilatore.currentText() == ""
    assert form.lineEdit_punto_rinv.text() == ""
    assert form.tableWidget_negative.rowCount() == 0
    assert form._get_date_scheda() == datetime.date.today().isoformat()


def test_inv_the_columns_exist_in_the_shipped_database(inv, tmp_path):
    """TABLE_FIELDS va tutto nell'UPDATE: ogni nome dev'essere una colonna."""
    import shutil
    import sqlite3
    src = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
    if not src.exists():
        pytest.skip("database d'esempio assente")
    db = tmp_path / "copy.sqlite"
    shutil.copy(src, db)
    con = sqlite3.connect(db)
    try:
        cols = {r[1] for r in con.execute("PRAGMA table_info(inventario_materiali_table)")}
    finally:
        con.close()
    missing = [f for f in inv.pyarchinit_Inventario_reperti.TABLE_FIELDS if f not in cols]
    assert not missing, missing


# ── 2. TMA ────────────────────────────────────────────────────────────────

_TMA_FIELDS_REC = None


def _tma_record(tma, **over):
    rec = {f: "" for f in tma.pyarchinit_Tma.TABLE_FIELDS}
    rec.update(id=7, sito="Sito A", area="1", nsc="Inventariati 1-40",
               created_at="2025-01-01 10:00:00", created_by="anna",
               updated_at=None, updated_by=None)
    rec.update(over)
    return SimpleNamespace(**rec)


def _tma_form(tma, record=None):
    C = tma.pyarchinit_Tma
    names = ["set_LIST_REC_TEMP", "get_foto_data", "get_disegni_data", "update_record_to_db",
             "insert_new_rec", "check_for_duplicate", "on_pushButton_auto_fill_materials_pressed"]
    names += [n for n in ("_audit_value", "_audit_now", "_audit_user") if n in C.__dict__]
    form = _stand_in(C, names, TABLE_FIELDS=C.TABLE_FIELDS, ID_TABLE="id",
                     MAPPER_TABLE_CLASS="TMA", DATA_LIST=[record] if record else [],
                     REC_CORR=0, DB_MANAGER=mock.MagicMock(),
                     concurrency_manager=SimpleNamespace(get_username=lambda: "marco"))
    form.save_materials_data = mock.MagicMock()
    return form


def _fake_sessions(monkeypatch):
    import sqlalchemy.orm
    session = mock.MagicMock()
    session.execute.return_value.scalar.return_value = 1
    monkeypatch.setattr(sqlalchemy.orm, "sessionmaker", lambda **k: (lambda: session))


def test_tma_update_keeps_nsc_and_creation_and_stamps_the_update(tma, monkeypatch):
    _fake_sessions(monkeypatch)
    form = _tma_form(tma, _tma_record(tma))
    assert form.update_record_to_db() == 1
    args = form.DB_MANAGER.update.call_args[0]
    values = dict(zip(args[3], args[4]))
    assert values["nsc"] == "Inventariati 1-40"
    assert values["created_at"] == "2025-01-01 10:00:00"
    assert values["created_by"] == "anna"
    assert values["updated_by"] == "marco"
    stamp = datetime.datetime.strptime(values["updated_at"], "%Y-%m-%d %H:%M:%S")
    assert abs((datetime.datetime.now() - stamp).total_seconds()) < 60


def test_tma_insert_stamps_creation(tma, monkeypatch):
    _fake_sessions(monkeypatch)
    form = _tma_form(tma)
    form.DB_MANAGER.max_num_id.return_value = 3
    with mock.patch.object(tma.QMessageBox, "warning", side_effect=lambda *a, **k: pytest.fail(a)):
        assert form.insert_new_rec() == 1
    args = form.DB_MANAGER.insert_tma_values.call_args[0]
    created_at, updated_at, created_by, updated_by = args[28:32]
    datetime.datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
    assert created_by == "marco"
    assert not updated_at and not updated_by


def _dup_table(conn, text):
    conn.execute(text("DROP TABLE IF EXISTS tma_materiali_archeologici"))
    conn.execute(text("CREATE TABLE tma_materiali_archeologici "
                      "(id INTEGER, sito TEXT, area TEXT, inventario TEXT, dscu TEXT, created_at TEXT)"))


def _dup_check(tma, engine, monkeypatch, created_at):
    from sqlalchemy import text
    with engine.begin() as conn:
        _dup_table(conn, text)
        conn.execute(text("INSERT INTO tma_materiali_archeologici VALUES "
                          "(1, 'Sito A', '1', '', '101', :c)"), {"c": created_at})
    form = _tma_form(tma)
    form.DB_MANAGER = SimpleNamespace(engine=engine)
    form.comboBox_sito.setEditText("Sito A")
    form.comboBox_area.setEditText("1")
    form.lineEdit_us.setText("101")
    return form.check_for_duplicate()


@pytest.mark.parametrize("which", ["now", "old", "", None])
def test_tma_duplicate_check_on_sqlite(tma, monkeypatch, tmp_path, which):
    from sqlalchemy import create_engine
    engine = create_engine("sqlite:///" + str(tmp_path / "dup.sqlite"))
    value = {"now": tma.pyarchinit_Tma._audit_now() if hasattr(tma.pyarchinit_Tma, "_audit_now")
             else datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             "old": "2020-01-01 00:00:00"}.get(which, which)
    assert _dup_check(tma, engine, monkeypatch, value) is (which == "now")


@pytest.mark.parametrize("which", ["now", "", None])
def test_tma_duplicate_check_on_postgres(tma, monkeypatch, which):
    """created_at è Text: confrontato con un datetime PostgreSQL dava errore
    (text >= timestamp) e il controllo rispondeva sempre «nessun doppione»."""
    from sqlalchemy import create_engine, text
    url = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"
    try:
        base = create_engine(url, connect_args={"connect_timeout": 3})
        with base.begin() as conn:
            conn.execute(text("CREATE SCHEMA IF NOT EXISTS test_tma_dup"))
    except Exception as e:  # noqa: BLE001
        pytest.skip("PostgreSQL di prova non raggiungibile: %s" % e)
    engine = create_engine(url, connect_args={"options": "-csearch_path=test_tma_dup"})
    value = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") if which == "now" else which
    try:
        assert _dup_check(tma, engine, monkeypatch, value) is (which == "now")
    finally:
        with base.begin() as conn:
            conn.execute(text("DROP SCHEMA IF EXISTS test_tma_dup CASCADE"))


def test_tma_auto_fill_puts_each_value_in_its_column(tma, monkeypatch):
    from qgis.PyQt.QtWidgets import QMessageBox, QTableWidget
    form = _tma_form(tma)
    table = QTableWidget(0, 7)
    form.tableWidget_materiali = table
    form.comboBox_sito.setEditText("Sito A")
    form.comboBox_area.setEditText("1")
    form.lineEdit_us.setText("101")
    form.DB_MANAGER.query_bool.return_value = [SimpleNamespace(
        n_reperto=5, tipo_reperto="Ceramica", tipo="Sigillata", criterio_schedatura="Dr. 18",
        definizione="Piatto", datazione_reperto="I sec. d.C.", totale_frammenti=4, peso=12.5)]
    monkeypatch.setattr(QMessageBox, "question", staticmethod(lambda *a, **k: QMessageBox.StandardButton.Yes))
    monkeypatch.setattr(QMessageBox, "information", staticmethod(lambda *a, **k: 0))
    monkeypatch.setattr(QMessageBox, "warning", staticmethod(lambda *a, **k: pytest.fail(a)))
    form.on_pushButton_auto_fill_materials_pressed()
    assert table.columnCount() == 7
    row = [table.item(0, c).text() if table.item(0, c) else None for c in range(7)]
    assert row == ["Ceramica", "Sigillata", "Dr. 18", "Piatto", "I sec. d.C.", "4", "12.5"]


# ── 3. UT ─────────────────────────────────────────────────────────────────

def _row(lingua, sigla, estesa, tip="12.1"):
    return SimpleNamespace(nome_tabella="ut_table", lingua=lingua, sigla=sigla,
                           sigla_estesa=estesa, tipologia_sigla=tip)


_UT_ROWS = [
    _row("IT", "intensive", "Ricognizione intensiva"),
    _row("it", "extensive", "Ricognizione estensiva"),
    _row("it_IT", "targeted", "Ricognizione mirata"),
    _row("IT_IT", "random", "Campionamento casuale"),
    _row("en_US", "intensive", "Intensive Survey"),
    _row("IT", "rain", "Pioggia", tip="12.6"),
]


class _FakeThesaurusDB:
    """query_bool con le regole di quello vero: ogni forma della lingua, poi
    le voci che esistono solo in un'altra."""

    def query_bool(self, search, table):
        assert table == "PYARCHINIT_THESAURUS_SIGLE"
        from modules.db.thesaurus_lookup import dropdown_rows
        want = {k: str(v).strip("'") for k, v in search.items()}
        lingua = want.pop("lingua")
        return dropdown_rows([r for r in _UT_ROWS if all(str(getattr(r, k)) == v
                                                         for k, v in want.items())], lingua)


@pytest.mark.parametrize("lang, expected", [
    ("it", ["Campionamento casuale", "Ricognizione estensiva", "Ricognizione intensiva",
            "Ricognizione mirata"]),
    # ciò che manca nella lingua dell'utente si vede in quella in cui c'è
    ("en", ["Campionamento casuale", "Intensive Survey", "Ricognizione estensiva", "Ricognizione mirata"]),
    ("pt", ["Campionamento casuale", "Ricognizione estensiva", "Ricognizione intensiva",
            "Ricognizione mirata"]),
])
def test_ut_dropdowns_accept_every_spelling_of_the_language(ut, lang, expected):
    C = ut.pyarchinit_UT
    form = _stand_in(C, ["charge_thesaurus_combos"], L=lang, DB_MANAGER=_FakeThesaurusDB())
    form.charge_thesaurus_combos()
    items = [form.comboBox_survey_type.itemText(i) for i in range(form.comboBox_survey_type.count())]
    assert items == expected
    if lang == "it":
        w = form.comboBox_weather_conditions
        assert [w.itemText(i) for i in range(w.count())] == ["Pioggia"]
