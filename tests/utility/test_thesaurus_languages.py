"""Le 11 lingue dell'interfaccia nel thesaurus (polacco compreso).

- i nomi dei codici della scheda Thesaurus (``code_descriptions``) ci sono in
  tutte le 11 lingue;
- le voci predefinite UT (12.x) e della gestione cantiere (14.x) hanno le
  stesse voci in ogni lingua, una sola fonte per SQLite e PostgreSQL;
- lo script SQL della fauna ha le 4 lingue nuove per ogni voce spagnola.
"""
import ast
import os
import re
import sqlite3
import sys
import uuid
from collections import Counter

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.db.site_management_thesaurus import SITE_MANAGEMENT_THESAURUS  # noqa: E402
from modules.db.ut_thesaurus import UT_THESAURUS  # noqa: E402

SAMPLE = '/private/tmp/claude-501/s/948695370255/scratchpad/db/pyarchinit_db.sqlite'
PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"
UI_LANGS = {'it', 'en', 'de', 'es', 'fr', 'ar', 'ca', 'ro', 'pt', 'el', 'pl'}
NEW = ('pl_PL', 'ro_RO', 'pt_PT', 'el_GR')
PL_VARIANTS = ['pl_PL', 'pl', 'PL', 'PL_PL']   # LANG["PL"] di tabs/Thesaurus.py


# ── nomi dei codici ─────────────────────────────────────────────────────

def _class_assign(name):
    tree = ast.parse(open(os.path.join(ROOT, 'tabs', 'Thesaurus.py'), encoding='utf-8').read())
    node = next(n for n in ast.walk(tree)
                if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', None) == name)
    return ast.literal_eval(node.value)


def test_every_code_name_in_eleven_languages():
    codes = _class_assign('code_descriptions')
    assert sum(len(v) for v in codes.values()) >= 163
    missing = [(t, c, sorted(UI_LANGS - set(v))) for t, cc in codes.items() for c, v in cc.items()
               if UI_LANGS - set(v)]
    assert missing == []
    empty = [(t, c, l) for t, cc in codes.items() for c, v in cc.items() for l, s in v.items()
             if not str(s).strip()]
    assert empty == []
    ind = codes['individui_table']
    assert ind['8.1']['pl'] == 'Położenie czaszki' and ind['8.1']['it'] == 'Posizione del cranio'
    assert ind['801.801']['pl'] == 'Wartości tak/nie'


def test_code_names_language_fallback_knows_all_languages():
    src = open(os.path.join(ROOT, 'tabs', 'Thesaurus.py'), encoding='utf-8').read()
    m = re.search(r"supported_langs = (\[[^\]]*\])", src)
    assert set(ast.literal_eval(m.group(1))) == UI_LANGS
    assert _class_assign('LANG')['PL'] == PL_VARIANTS


# ── voci predefinite ────────────────────────────────────────────────────

@pytest.mark.parametrize('data,n_langs', [(UT_THESAURUS, 11), (SITE_MANAGEMENT_THESAURUS, 11)])
def test_same_entries_in_every_language(data, n_langs):
    by_lang = {}
    for e in data:
        by_lang.setdefault(e[5], set()).add((e[4], e[1] if e[0] == 'ut_table' else ''))
    assert len(by_lang) == n_langs
    assert set(NEW) <= set(by_lang)
    if data is UT_THESAURUS:  # in UT la sigla è la stessa in tutte le lingue
        assert len({frozenset(v) for v in by_lang.values()}) == 1
    counts = Counter((e[5], e[4]) for e in data)
    for code in {e[4] for e in data}:
        assert len({counts[(l, code)] for l in by_lang}) == 1, code
    assert len({(e[5], e[0], e[4], e[1]) for e in data}) == len(data)
    assert len({(e[5], e[0], e[4], e[2]) for e in data}) == len(data)
    assert all(e[2].strip() for e in data)


def test_updaters_have_no_private_copies():
    for name in ('sqlite_db_updater.py', 'postgres_db_updater.py'):
        src = open(os.path.join(ROOT, 'modules', 'db', name), encoding='utf-8').read()
        assert "('ut_table', 'intensive'" not in src, name
        assert "('cantiere_personale_table', 'direttore'" not in src, name
        assert 'ut_count >= 100' not in src, name
        assert 'existing_count >= 400' not in src, name

# ── fauna: script SQL ───────────────────────────────────────────────────

FAUNA_SQL = os.path.join(ROOT, 'sql', 'add_fauna_thesaurus_complete.sql')


def _fauna_rows():
    rx = re.compile(r"SELECT 'fauna_table', '((?:[^']|'')*)', '((?:[^']|'')*)', '((?:[^']|'')*)', "
                    r"'(13\.\d+)', '([A-Z]{2})'")
    return rx.findall(open(FAUNA_SQL, encoding='utf-8').read())


def test_fauna_sql_has_new_languages_for_every_spanish_entry():
    rows = _fauna_rows()
    es = Counter(r[3] for r in rows if r[4] == 'ES')
    for lang in ('PL', 'RO', 'PT', 'EL'):
        assert Counter(r[3] for r in rows if r[4] == lang) == es, lang
        assert len({(r[3], r[0]) for r in rows if r[4] == lang}) == sum(es.values())
        assert len({(r[3], r[1]) for r in rows if r[4] == lang}) == sum(es.values())


def test_fauna_sql_runs_twice_on_sqlite(tmp_path):
    db = str(tmp_path / 'f.sqlite')
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE pyarchinit_thesaurus_sigle (id_thesaurus_sigle INTEGER PRIMARY KEY "
                "AUTOINCREMENT, nome_tabella TEXT, sigla TEXT, sigla_estesa TEXT, descrizione TEXT, "
                "tipologia_sigla TEXT, lingua TEXT)")
    sql = open(FAUNA_SQL, encoding='utf-8').read()
    con.executescript(sql)
    first = con.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle").fetchone()[0]
    con.executescript(sql)
    again = con.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle").fetchone()[0]
    pl = con.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle WHERE lingua='PL'").fetchone()[0]
    con.close()
    assert first == again == len(_fauna_rows())
    # dalla 5.30.0 lo script è generato dai dati del plugin: tutte le voci
    # della fauna, uguali in ogni lingua
    assert pl == sum(1 for r in _fauna_rows() if r[4] == 'IT')
