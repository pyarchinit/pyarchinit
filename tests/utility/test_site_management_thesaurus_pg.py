"""Thesaurus della gestione cantiere (14.1–14.7) su PostgreSQL come su SQLite.

- una sola fonte (``modules/db/site_management_thesaurus.py``);
- su PostgreSQL entrano le 11 lingue (prima 14.4–14.7 solo IT/en_US, e in
  realtà niente: i parametri arrivavano a ``_execute_sql`` come dict
  posizionale, TypeError taciuto);
- un DB con le sole voci IT/en_US riceve le altre lingue senza doppioni,
  anche se una voce è stata ritoccata a mano (stessa sigla estesa, altra
  sigla); due passaggi = uno; gli id seguono MAX e il contatore resta in pari.
"""
import ast
import os
import sys
import uuid
from collections import Counter

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.db.site_management_thesaurus import SITE_MANAGEMENT_THESAURUS  # noqa: E402

PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"
LANGS = {'IT', 'en_US', 'de_DE', 'es_ES', 'fr_FR', 'ar_AR', 'ca_ES', 'pt_PT', 'ro_RO', 'el_GR', 'pl_PL'}


def _local_entries(path):
    """L'elenco «entries» scritto dentro update_site_management_thesaurus, se c'è."""
    src = open(os.path.join(ROOT, *path), encoding='utf-8').read()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.FunctionDef) and n.name == 'update_site_management_thesaurus':
            for m in ast.walk(n):
                if (isinstance(m, ast.Assign) and getattr(m.targets[0], 'id', None) == 'entries'
                        and isinstance(m.value, ast.List)):
                    return [tuple(ast.literal_eval(e)) for e in m.value.elts]
    return None


def test_one_source_complete():
    data = list(SITE_MANAGEMENT_THESAURUS)
    assert {e[5] for e in data} == LANGS
    per_code = Counter(e[4] for e in data)
    for code in ('14.1', '14.2', '14.3', '14.4', '14.5', '14.6', '14.7'):
        langs = Counter(e[5] for e in data if e[4] == code)
        assert set(langs) == LANGS, code
        assert len(set(langs.values())) == 1, (code, langs)   # stesso numero di voci per lingua
        assert per_code[code] % 11 == 0, code
    # nessun doppione sui due vincoli unici della tabella
    assert len({(e[5], e[0], e[4], e[1]) for e in data}) == len(data)
    assert len({(e[5], e[0], e[4], e[2]) for e in data}) == len(data)


def test_updaters_have_no_private_copy():
    assert _local_entries(('modules', 'db', 'postgres_db_updater.py')) is None
    src = open(os.path.join(ROOT, 'modules', 'db', 'postgres_db_updater.py'), encoding='utf-8').read()
    assert 'site_management_thesaurus import SITE_MANAGEMENT_THESAURUS' in src
    sq = _local_entries(('modules', 'db', 'sqlite_db_updater.py'))
    assert sq is None or sq == list(SITE_MANAGEMENT_THESAURUS)


@pytest.fixture
def pg_schema():
    sa = pytest.importorskip('sqlalchemy')
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text('SELECT 1'))
    except Exception as e:
        pytest.skip(f'PG non disponibile: {e}')
    schema = 'cantiere_thes_' + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f'CREATE SCHEMA {schema}'))
    eng2 = sa.create_engine(PG_URL, connect_args={'options': f'-csearch_path={schema}'})
    yield sa, eng2
    eng2.dispose()
    with eng.begin() as c:
        c.execute(sa.text(f'DROP SCHEMA {schema} CASCADE'))
    eng.dispose()


def _updater(eng):
    from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    from modules.db.postgres_db_updater import PostgresDbUpdater

    class _Mgr:
        engine = eng
        # il vero wrapper (sql, **params): quello che faceva fallire gli INSERT
        _execute_sql = Pyarchinit_db_management._execute_sql

    return PostgresDbUpdater(_Mgr())


def _create_plugin_table(c, T):
    """Come lo schema del plugin: BIGINT con DEFAULT nextval, i due vincoli unici."""
    c.execute(T("CREATE SEQUENCE thes_seq"))
    c.execute(T("""CREATE TABLE pyarchinit_thesaurus_sigle (
        id_thesaurus_sigle BIGINT PRIMARY KEY DEFAULT nextval('thes_seq'),
        nome_tabella TEXT, sigla VARCHAR(100), sigla_estesa TEXT, descrizione TEXT,
        tipologia_sigla VARCHAR(100), lingua VARCHAR(10), order_layer INTEGER DEFAULT 0,
        id_parent INTEGER, parent_sigla VARCHAR(100), hierarchy_level INTEGER DEFAULT 0,
        n_tipologia INTEGER, n_sigla INTEGER,
        CONSTRAINT thesaurus_unique_key UNIQUE (lingua, nome_tabella, tipologia_sigla, sigla_estesa),
        CONSTRAINT thesaurus_unique_sigla UNIQUE (lingua, nome_tabella, tipologia_sigla, sigla))"""))
    c.execute(T("ALTER SEQUENCE thes_seq OWNED BY pyarchinit_thesaurus_sigle.id_thesaurus_sigle"))


def test_postgres_gets_all_languages_without_duplicates(pg_schema):
    sa, eng = pg_schema
    T = sa.text
    with eng.begin() as c:
        _create_plugin_table(c, T)
        # solo IT/en_US, id scritti a mano (MAX+1 come la scheda): contatore fermo a 1
        rows = [e for e in SITE_MANAGEMENT_THESAURUS if e[5] in ('IT', 'en_US')]
        for i, e in enumerate(rows, start=1):
            sigla = 'mio_veicolo' if e[1] == 'veicolo' else e[1]  # ritoccata a mano
            c.execute(T("INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, "
                        "sigla_estesa, descrizione, tipologia_sigla, lingua) VALUES (:i,:t,:s,:e,:d,:c,:l)"),
                      dict(i=i, t=e[0], s=sigla, e=e[2], d=e[3], c=e[4], l=e[5]))
        c.execute(T("INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, "
                    "sigla_estesa, tipologia_sigla, lingua) VALUES (500, 'us_table', 'x', 'X', '1.1', 'IT')"))

    up = _updater(eng)
    up.update_site_management_thesaurus()
    assert any('cantiere thesaurus' in m for m in up.updates_made), up.updates_made

    with eng.connect() as c:
        got = c.execute(T("SELECT nome_tabella, sigla, sigla_estesa, tipologia_sigla, lingua "
                          "FROM pyarchinit_thesaurus_sigle WHERE tipologia_sigla LIKE '14.%'")).fetchall()
        n_all = c.execute(T("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle")).scalar()
        ids_new_min = c.execute(T("SELECT MIN(id_thesaurus_sigle) FROM pyarchinit_thesaurus_sigle "
                                  "WHERE lingua = 'de_DE'")).scalar()
        nextval = c.execute(T("SELECT nextval('thes_seq')")).scalar()

    want = {(e[0], e[1], e[2], e[4], e[5]) for e in SITE_MANAGEMENT_THESAURUS}
    have = {tuple(r) for r in got}
    assert len(got) == len(SITE_MANAGEMENT_THESAURUS)           # niente doppioni
    # la voce ritoccata resta com'è e non si aggiunge la predefinita
    assert want - have == {('cantiere_attrezzature_table', 'veicolo', 'Veicolo', '14.4', 'IT')}
    assert {r[4] for r in got} == LANGS
    assert n_all == len(SITE_MANAGEMENT_THESAURUS) + 1
    assert ids_new_min > 500                                     # oltre il MAX, non dal contatore
    assert nextval > 500 + len(SITE_MANAGEMENT_THESAURUS) - len(rows)  # contatore in pari

    # ripetibile: il secondo passaggio non cambia niente
    up2 = _updater(eng)
    up2.update_site_management_thesaurus()
    with eng.connect() as c:
        again = c.execute(T("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle")).scalar()
    assert again == n_all
    assert not any('cantiere thesaurus' in m for m in up2.updates_made), up2.updates_made
    assert not any('Errore' in m for m in up2.updates_made), up2.updates_made


def test_postgres_old_table_without_constraints(pg_schema):
    """DB più vecchi: niente vincoli unici, nessuna voce 14.x."""
    sa, eng = pg_schema
    T = sa.text
    with eng.begin() as c:
        c.execute(T("CREATE TABLE pyarchinit_thesaurus_sigle (id_thesaurus_sigle BIGSERIAL PRIMARY KEY, "
                    "nome_tabella TEXT, sigla TEXT, sigla_estesa TEXT, descrizione TEXT, "
                    "tipologia_sigla TEXT, lingua TEXT)"))
    for _ in range(2):
        _updater(eng).update_site_management_thesaurus()
    with eng.connect() as c:
        n = c.execute(T("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle")).scalar()
        d = c.execute(T("SELECT COUNT(*) FROM (SELECT lingua, nome_tabella, tipologia_sigla, sigla "
                        "FROM pyarchinit_thesaurus_sigle GROUP BY 1,2,3,4 HAVING COUNT(*) > 1) x")).scalar()
    assert n == len(SITE_MANAGEMENT_THESAURUS)
    assert d == 0
