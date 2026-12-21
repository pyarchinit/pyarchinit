"""Scheda Fauna collegata alla sua US: id_us e us_uuid.

- la scheda salva id_us e l'entity_uuid della US scelta (``scegli_us_collegata``);
- gli updater ricostruiscono i record vecchi solo dove sito + area + us indicano
  UNA US, senza toccare valori già presenti (ripetibile), su SQLite e PostgreSQL.
"""
import ast
import os
import shutil
import sqlite3
import sys
import uuid
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.db.sqlite_db_updater import SQLiteDBUpdater, fauna_us_link_statements  # noqa: E402

SAMPLE = '/private/tmp/claude-501/s/948695370255/scratchpad/db/pyarchinit_db.sqlite'
PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"


# ── logica della scheda ──────────────────────────────────────────────────

def _resolver():
    src_path = os.path.join(ROOT, 'tabs', 'Fauna.py')
    src = open(src_path, encoding='utf-8').read()
    tree = ast.parse(src)
    keep = [n for n in tree.body if isinstance(n, ast.FunctionDef)
            and n.name in ('_norm_us', 'scegli_us_collegata')]
    assert len(keep) == 2, "scegli_us_collegata mancante in tabs/Fauna.py"
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), src_path, 'exec'), ns)
    return ns['scegli_us_collegata'], src


def _us(id_us, sito, area, us, uid):
    return SimpleNamespace(id_us=id_us, sito=sito, area=area, us=us, entity_uuid=uid)


def test_selected_us_is_saved_with_its_uuid():
    pick, _ = _resolver()
    scelta = {'id_us': 7, 'us_uuid': 'u-7', 'sito': 'S', 'area': '1', 'us': 12}
    # due US uguali (ambigue): vince quella scelta a mano
    cand = [_us(7, 'S', '1', 12, 'u-7'), _us(8, 'S', '1', '12', 'u-8')]
    assert pick(('S', '1', '12'), scelta, None, cand) == (7, 'u-7')


def test_choice_ignored_if_fields_changed_by_hand():
    pick, _ = _resolver()
    scelta = {'id_us': 7, 'us_uuid': 'u-7', 'sito': 'S', 'area': '1', 'us': '12'}
    cand = [_us(9, 'S', '1', '13', 'u-9')]
    assert pick(('S', '1', '13'), scelta, None, cand) == (9, 'u-9')
    assert pick(('S', '1', '14'), scelta, None, cand) == (None, None)


def test_saved_link_kept_and_ambiguous_left_empty():
    pick, _ = _resolver()
    salvata = {'id_us': 3, 'us_uuid': 'u-3', 'sito': 'S', 'area': '2', 'us': '5'}
    assert pick(('S', '2', '5'), None, salvata, []) == (3, 'u-3')
    cand = [_us(1, 'S', '2', '6', 'a'), _us(2, 'S ', '2', ' 6', 'b')]
    assert pick(('S', '2', '6'), None, None, cand) == (None, None)
    assert pick(('S', '2', ''), None, None, cand) == (None, None)


def test_form_writes_the_link_on_insert_and_update():
    _, src = _resolver()
    assert '"us_uuid"' in src  # TABLE_FIELDS
    assert 'None,  # id_us' not in src
    assert 'data.us_uuid = us_uuid' in src


# ── backfill SQLite ──────────────────────────────────────────────────────

def _run_sqlite_updater(path):
    up = SQLiteDBUpdater(path)
    up.conn = sqlite3.connect(path)
    up.cursor = up.conn.cursor()
    up.update_fauna_table()
    up.conn.commit()
    up.conn.close()


def _mini_db(path, us_type='TEXT'):
    con = sqlite3.connect(path)
    con.executescript(f"""
        CREATE TABLE us_table (id_us INTEGER PRIMARY KEY, sito TEXT, area TEXT,
                               us {us_type}, entity_uuid TEXT);
        CREATE TABLE fauna_table (id_fauna INTEGER PRIMARY KEY, id_us INTEGER,
                                  sito TEXT, area TEXT, us TEXT, entity_uuid TEXT);
        INSERT INTO us_table VALUES (1, 'S', '1', '10', 'uuid-1');
        INSERT INTO us_table VALUES (2, 'S', '1', '11', 'uuid-2');
        INSERT INTO us_table VALUES (3, 'S', '1', '11', 'uuid-3');   -- doppione
        INSERT INTO us_table VALUES (4, 'S', '2', '10', NULL);       -- senza uuid
        INSERT INTO fauna_table VALUES (1, NULL, 'S', '1', ' 10 ', 'f1');  -- unica
        INSERT INTO fauna_table VALUES (2, NULL, 'S', '1', '11', 'f2');    -- ambigua
        INSERT INTO fauna_table VALUES (3, NULL, 'S', '1', '99', 'f3');    -- mancante
        INSERT INTO fauna_table VALUES (4, 2, 'S', '1', '11', 'f4');       -- id già scelto
        INSERT INTO fauna_table VALUES (5, NULL, 'S', '2', '10', 'f5');    -- US senza uuid
        INSERT INTO fauna_table VALUES (6, '', 'S', '1', '10', 'f6');      -- id vuoto
    """)
    con.commit()
    con.close()


def _rows(path):
    con = sqlite3.connect(path)
    out = {r[0]: (r[1], r[2]) for r in
           con.execute("SELECT id_fauna, id_us, us_uuid FROM fauna_table")}
    con.close()
    return out


EXPECTED = {1: (1, 'uuid-1'), 2: (None, None), 3: (None, None), 4: (2, 'uuid-2'),
            5: (4, None), 6: (1, 'uuid-1')}


@pytest.mark.parametrize('us_type', ['TEXT', 'INTEGER'])
def test_sqlite_backfill_unique_only_and_idempotent(tmp_path, us_type):
    db = str(tmp_path / 'old.sqlite')
    _mini_db(db, us_type)
    _run_sqlite_updater(db)
    assert _rows(db) == EXPECTED
    _run_sqlite_updater(db)  # seconda volta: nulla cambia
    assert _rows(db) == EXPECTED


def test_sqlite_backfill_keeps_existing_values(tmp_path):
    db = str(tmp_path / 'old.sqlite')
    _mini_db(db)
    con = sqlite3.connect(db)
    con.execute("ALTER TABLE fauna_table ADD COLUMN us_uuid TEXT")
    con.execute("UPDATE fauna_table SET us_uuid = 'mio' WHERE id_fauna = 1")
    con.commit()
    con.close()
    _run_sqlite_updater(db)
    assert _rows(db)[1] == (1, 'mio')


def test_needs_update_when_us_uuid_missing():
    """Un database senza fauna_table.us_uuid va aggiornato (e quindi ricollegato)."""
    src = open(os.path.join(ROOT, 'modules', 'db', 'sqlite_db_updater.py'),
               encoding='utf-8').read()
    start = src.index('    def needs_update(self):')
    fn = src[start:src.index('\n    def ', start + 10)]
    assert "'us_uuid' not in {column[1] for column in self.cursor.fetchall()}" in fn


def test_sample_db_copy(tmp_path):
    if not os.path.exists(SAMPLE):
        pytest.skip('copia del DB d\'esempio non disponibile')
    db = str(tmp_path / 'sample.sqlite')
    src = sqlite3.connect(SAMPLE)
    dst = sqlite3.connect(db)
    src.backup(dst)
    src.close()
    dst.close()
    con = sqlite3.connect(db)
    # US uniche per sito/area/us, calcolate in Python: il risultato atteso
    us_rows = con.execute("SELECT id_us, sito, area, us, entity_uuid FROM us_table").fetchall()
    key = lambda s, a, u: tuple('' if v is None else str(v).strip() for v in (s, a, u))
    by_key = {}
    for r in us_rows:
        by_key.setdefault(key(r[1], r[2], r[3]), []).append(r)
    fauna = con.execute("SELECT id_fauna, sito, area, us FROM fauna_table "
                        "WHERE id_us IS NULL").fetchall()
    con.close()
    attesi = {}
    for f in fauna:
        m = by_key.get(key(f[1], f[2], f[3]), [])
        if len(m) == 1 and key(f[1], f[2], f[3])[2]:
            attesi[f[0]] = (m[0][0], (m[0][4] or '').strip() or None)
    _run_sqlite_updater(db)
    got = _rows(db)
    for idf in (f[0] for f in fauna):
        assert got[idf] == attesi.get(idf, (None, None)), idf
    assert attesi, "il DB d'esempio dovrebbe avere schede fauna collegabili"
    _run_sqlite_updater(db)
    assert _rows(db) == got


# ── PostgreSQL ───────────────────────────────────────────────────────────

@pytest.fixture
def pg_schema():
    sa = pytest.importorskip('sqlalchemy')
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text('SELECT 1'))
    except Exception as e:
        pytest.skip(f'PG non disponibile: {e}')
    schema = 'fauna_link_' + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f'CREATE SCHEMA {schema}'))
    eng2 = sa.create_engine(PG_URL, connect_args={'options': f'-csearch_path={schema}'})
    yield sa, eng2
    eng2.dispose()
    with eng.begin() as c:
        c.execute(sa.text(f'DROP SCHEMA {schema} CASCADE'))
    eng.dispose()


@pytest.mark.parametrize('fauna_id_type', ['BIGINT', 'TEXT'])
def test_postgres_backfill(pg_schema, fauna_id_type):
    sa, eng = pg_schema
    T = sa.text
    with eng.begin() as c:
        c.execute(T("CREATE TABLE us_table (id_us INTEGER PRIMARY KEY, sito TEXT, "
                    "area VARCHAR(20), us TEXT, entity_uuid TEXT)"))
        c.execute(T(f"CREATE TABLE fauna_table (id_fauna BIGSERIAL PRIMARY KEY, "
                    f"id_us {fauna_id_type}, sito TEXT, area TEXT, us TEXT, us_uuid TEXT)"))
        c.execute(T("INSERT INTO us_table VALUES (1,'S','1','10','uuid-1'),"
                    "(2,'S','1','11','uuid-2'),(3,'S','1','11','uuid-3'),(4,'S','2','10',NULL)"))
        id6 = "NULL" if fauna_id_type == 'BIGINT' else "''"
        c.execute(T(f"INSERT INTO fauna_table (id_fauna,id_us,sito,area,us) VALUES "
                    f"(1,NULL,'S','1',' 10 '),(2,NULL,'S','1','11'),(3,NULL,'S','1','99'),"
                    f"(4,2,'S','1','11'),(5,NULL,'S','2','10'),(6,{id6},'S','1','10')"))

    from modules.db.postgres_db_updater import PostgresDbUpdater

    class _Mgr:
        engine = eng

        def _execute_sql(self, q):
            with eng.connect() as c:
                return c.execute(q)

    up = PostgresDbUpdater(_Mgr())
    up.table_exists = lambda name: True
    up.column_exists = lambda t, col: True
    for _ in range(2):  # ripetibile
        up.backfill_fauna_us_link()
        with eng.connect() as c:
            got = {r[0]: (None if r[1] in (None, '') else int(r[1]), r[2]) for r in
                   c.execute(T("SELECT id_fauna, id_us, us_uuid FROM fauna_table"))}
        assert got == EXPECTED, up.updates_made
