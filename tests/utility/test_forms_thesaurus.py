"""Il vocabolario delle schede nelle 11 lingue (5.30.0).

- i file ``modules/db/thesaurus_data/forms_<lingua>.json`` hanno tutti le
  stesse voci (tabella, codice, sigla) nello stesso ordine dell'italiano;
- fuori i dati del progetto d'esempio (persone, aree, anni…);
- una lista entra in una lingua solo se quella lingua non ne ha nessuna
  voce: un database nuovo la riceve intera, uno che l'ha già scritta resta
  com'era; due passaggi = uno; SQLite e PostgreSQL uguali.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import uuid
from collections import Counter
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.db import forms_thesaurus as ft  # noqa: E402

DATA = _ROOT / "modules" / "db" / "thesaurus_data"
TEMPLATES = _ROOT / "resources" / "dbfiles"
PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"


def _load(code):
    return json.loads((DATA / f"forms_{code}.json").read_text(encoding="utf-8"))


def test_ogni_lingua_ha_le_stesse_voci_dell_italiano():
    it = _load("it")
    keys = [(r[0], r[4], r[1]) for r in it]
    assert len(it) > 700
    for code in ft.LANGUAGES:
        rows = _load(code)
        assert [(r[0], r[4], r[1]) for r in rows] == keys, code
        assert all(str(r[2]).strip() for r in rows), code
        if code != "it":
            # tradotte davvero: la gran parte diversa dall'italiano
            uguali = sum(1 for a, b in zip(it, rows) if a[2] == b[2])
            assert uguali < len(it) * 0.4, (code, uguali)


def test_fuori_i_dati_del_progetto_d_esempio():
    esclusi = {("us_table", "2.16"), ("us_table", "2.17"), ("us_table", "2.18"), ("us_table", "2.1"),
               ("us_table", "2.2"), ("inventario_materiali_table", "3.14"),
               ("inventario_materiali_table", "3.13"), ("site_table", "1.4")}
    assert not {(r[0], r[4]) for r in _load("it")} & esclusi


def _copy(tmp_path, name):
    src = TEMPLATES / name
    if not src.exists():
        pytest.skip(f"{name} non disponibile")
    p = tmp_path / name
    shutil.copy(src, p)
    return p


def _updater(path):
    from modules.db.sqlite_db_updater import SQLiteDBUpdater
    u = SQLiteDBUpdater(str(path))
    u.conn = sqlite3.connect(str(path))
    u.cursor = u.conn.cursor()
    return u


def _per_lingua(conn):
    return Counter(str(l)[:2].lower() for (l,) in conn.execute(
        "SELECT lingua FROM pyarchinit_thesaurus_sigle WHERE nome_tabella IN "
        "(SELECT DISTINCT nome_tabella FROM pyarchinit_thesaurus_sigle) AND tipologia_sigla = '2.3'"))


def test_un_database_nuovo_riceve_tutte_le_liste_in_ogni_lingua(tmp_path):
    p = _copy(tmp_path, "pyarchinit.sqlite")
    u = _updater(p)
    assert u._forms_thesaurus_missing()
    u.update_forms_thesaurus()
    assert u._forms_thesaurus_missing() == []          # niente più da aggiungere: non riparte
    n = _per_lingua(u.conn)
    assert set(ft.LANGUAGES) <= set(n), n
    prima = u.conn.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle").fetchone()[0]
    u.update_forms_thesaurus()                          # secondo passaggio: niente
    assert u.conn.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle").fetchone()[0] == prima


def test_una_lista_gia_scritta_dal_progetto_resta_com_era(tmp_path):
    p = _copy(tmp_path, "pyarchinit_db.sqlite")
    u = _updater(p)
    it_23 = sorted(r[0] for r in u.conn.execute(
        "SELECT sigla_estesa FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='us_table' "
        "AND tipologia_sigla='2.3' AND lower(substr(lingua,1,2))='it'"))
    u.update_forms_thesaurus()
    dopo = sorted(r[0] for r in u.conn.execute(
        "SELECT sigla_estesa FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='us_table' "
        "AND tipologia_sigla='2.3' AND lower(substr(lingua,1,2))='it'"))
    assert dopo == it_23                                # l'italiano del progetto non cambia
    assert u.conn.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='us_table' "
                          "AND tipologia_sigla='2.3' AND lingua='PL'").fetchone()[0] > 0


def test_una_scheda_polacca_trova_le_sue_voci(tmp_path):
    p = _copy(tmp_path, "pyarchinit.sqlite")
    _updater(p).update_forms_thesaurus()
    try:
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"db manager non importabile: {e}")
    m = Pyarchinit_db_management("sqlite:///%s" % p)
    m.connection()
    try:
        rows = m.query_bool({"lingua": "'PL'", "nome_tabella": "'us_table'", "tipologia_sigla": "'2.3'"},
                            "PYARCHINIT_THESAURUS_SIGLE")
        pl = {e[2] for e in ft.entries(["pl"]) if e[0] == "us_table" and e[4] == "2.3"}
        assert {r.sigla_estesa for r in rows} == pl
        en = m.query_thesaurus_batch("us_table", "'EN_US'")
        assert en.get("2.3")
    finally:
        m.engine.dispose()


def test_postgres_come_sqlite(tmp_path):
    sa = pytest.importorskip("sqlalchemy")
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text("SELECT 1"))
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"PG non disponibile: {e}")
    schema = "forms_thes_" + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f"CREATE SCHEMA {schema}"))
    eng2 = sa.create_engine(PG_URL, connect_args={"options": f"-csearch_path={schema}"})
    try:
        from tests.utility.test_site_management_thesaurus_pg import _create_plugin_table, _updater as _pgup
        T = sa.text
        with eng2.begin() as c:
            _create_plugin_table(c, T)
            # il progetto ha già la sua lista 2.3 in italiano
            c.execute(T("INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, "
                        "sigla_estesa, tipologia_sigla, lingua) VALUES (1,'us_table','mia','Mio strato','2.3','IT')"))
        up = _pgup(eng2)
        up.update_forms_thesaurus()
        up.update_forms_thesaurus()
        with eng2.connect() as c:
            it23 = c.execute(T("SELECT sigla_estesa FROM pyarchinit_thesaurus_sigle WHERE tipologia_sigla='2.3' "
                               "AND lingua='IT'")).fetchall()
            pl23 = c.execute(T("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle WHERE tipologia_sigla='2.3' "
                               "AND lingua='PL'")).scalar()
            tot = c.execute(T("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle")).scalar()
        assert [r[0] for r in it23] == ["Mio strato"]
        assert pl23 == len([e for e in ft.entries(["pl"]) if e[0] == "us_table" and e[4] == "2.3"])
        assert tot == 1 + len(ft.missing_entries({("us_table", "2.3", "it")}))
    finally:
        eng2.dispose()
        with eng.begin() as c:
            c.execute(sa.text(f"DROP SCHEMA {schema} CASCADE"))
        eng.dispose()
