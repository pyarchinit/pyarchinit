"""Vincolo a cascata fauna_table.id_us → us_table: con id_us ora compilato
(5.28.0) cancellare una US cancellerebbe le sue schede fauna. Chi ha quel
vincolo (database creati da sql/create_fauna_table.sql) non riceve id_us:
il collegamento passa da us_uuid."""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.db.sqlite_db_updater import fauna_has_cascade_fk, fauna_us_link_statements  # noqa: E402


def _db(on_delete):
    c = sqlite3.connect(":memory:")
    c.execute("PRAGMA foreign_keys=ON")
    c.execute("CREATE TABLE us_table (id_us INTEGER PRIMARY KEY, sito TEXT, area TEXT, us TEXT, entity_uuid TEXT)")
    fk = f", FOREIGN KEY (id_us) REFERENCES us_table(id_us) ON DELETE {on_delete}" if on_delete else ""
    c.execute("CREATE TABLE fauna_table (id_fauna INTEGER PRIMARY KEY, id_us INTEGER, sito TEXT, "
              f"area TEXT, us TEXT, us_uuid TEXT{fk})")
    c.execute("INSERT INTO us_table VALUES (1, 'Scavo', '1', '10', 'uuid-us-10')")
    c.execute("INSERT INTO fauna_table (id_fauna, sito, area, us) VALUES (1, 'Scavo', '1', '10')")
    return c


@pytest.mark.parametrize("rule,expected", [("CASCADE", True), ("SET NULL", False), (None, False)])
def test_riconosce_il_vincolo_a_cascata(rule, expected):
    assert fauna_has_cascade_fk(_db(rule).cursor()) is expected


def test_con_la_cascata_si_compila_solo_us_uuid_e_la_us_cancellata_non_porta_via_la_fauna():
    c = _db("CASCADE")
    cur = c.cursor()
    for sql in fauna_us_link_statements(True, with_id_us=not fauna_has_cascade_fk(cur)):
        cur.execute(sql)
    assert c.execute("SELECT id_us, us_uuid FROM fauna_table").fetchone() == (None, "uuid-us-10")
    c.execute("DELETE FROM us_table WHERE id_us = 1")
    assert c.execute("SELECT COUNT(*) FROM fauna_table").fetchone()[0] == 1


def test_senza_cascata_si_compilano_tutti_e_due():
    c = _db("SET NULL")
    cur = c.cursor()
    for sql in fauna_us_link_statements(True, with_id_us=not fauna_has_cascade_fk(cur)):
        cur.execute(sql)
    assert c.execute("SELECT id_us, us_uuid FROM fauna_table").fetchone() == (1, "uuid-us-10")
    c.execute("DELETE FROM us_table WHERE id_us = 1")
    assert c.execute("SELECT id_us FROM fauna_table").fetchone() == (None,)


def test_con_sqlalchemy_sqlite_risponde_uguale(tmp_path):
    sa = pytest.importorskip("sqlalchemy")
    p = tmp_path / "f.sqlite"
    c = sqlite3.connect(p)
    c.execute("CREATE TABLE us_table (id_us INTEGER PRIMARY KEY)")
    c.execute("CREATE TABLE fauna_table (id_fauna INTEGER PRIMARY KEY, id_us INTEGER, "
              "FOREIGN KEY (id_us) REFERENCES us_table(id_us) ON DELETE CASCADE)")
    c.commit(); c.close()
    with sa.create_engine(f"sqlite:///{p}").connect() as conn:
        assert fauna_has_cascade_fk(conn) is True


def test_il_file_sql_non_ha_piu_la_cascata():
    s = (_ROOT / "sql" / "create_fauna_table.sql").read_text(encoding="utf-8")
    assert "ON DELETE CASCADE" not in s and "ON DELETE SET NULL" in s


PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"


@pytest.mark.parametrize("rule,expected", [("CASCADE", True), ("SET NULL", False)])
def test_postgres_riconosce_il_vincolo_a_cascata(rule, expected):
    import uuid
    sa = pytest.importorskip("sqlalchemy")
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text("SELECT 1"))
    except Exception as e:                       # noqa: BLE001
        pytest.skip(f"PG non disponibile: {e}")
    schema = "fauna_fk_" + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f"CREATE SCHEMA {schema}"))
    try:
        eng2 = sa.create_engine(PG_URL, connect_args={"options": f"-csearch_path={schema}"})
        with eng2.begin() as c:
            c.execute(sa.text("CREATE TABLE us_table (id_us BIGINT PRIMARY KEY)"))
            c.execute(sa.text("CREATE TABLE fauna_table (id_fauna BIGINT PRIMARY KEY, id_us BIGINT "
                              f"REFERENCES us_table(id_us) ON DELETE {rule})"))
        with eng2.connect() as c:
            assert fauna_has_cascade_fk(c) is expected
        eng2.dispose()
    finally:
        with eng.begin() as c:
            c.execute(sa.text(f"DROP SCHEMA {schema} CASCADE"))
        eng.dispose()
