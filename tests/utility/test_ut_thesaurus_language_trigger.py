"""Il thesaurus della UT in polacco (e ro, pt, el) deve arrivare anche ai
database SQLite che l'updater considerava già aggiornati: needs_update
scatta quando una lingua non ha NESSUNA voce UT, e dopo l'aggiornamento
non scatta più (5.29.0)."""
from __future__ import annotations

import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.db.sqlite_db_updater import SQLiteDBUpdater  # noqa: E402
from modules.db.ut_thesaurus import UT_THESAURUS  # noqa: E402

TEMPLATE = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"


def _copy(tmp_path):
    if not TEMPLATE.exists():
        pytest.skip("DB d'esempio non disponibile")
    p = tmp_path / "db.sqlite"
    shutil.copy(TEMPLATE, p)
    return p


def _updater(path):
    u = SQLiteDBUpdater(str(path))
    u.conn = sqlite3.connect(str(path))
    u.cursor = u.conn.cursor()
    return u


def test_una_lingua_senza_voci_ut_fa_scattare_l_aggiornamento(tmp_path):
    p = _copy(tmp_path)
    c = sqlite3.connect(p)
    c.execute("DELETE FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='ut_table' AND lingua='pl_PL'")
    c.execute("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, "
              "tipologia_sigla, lingua) VALUES ('ut_table','intensive','Ricognizione intensiva','x','12.1','IT')"
              if not c.execute("SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='ut_table'").fetchone()
              else "SELECT 1")
    c.commit(); c.close()
    assert _updater(p).ut_thesaurus_language_missing() is True


def test_dopo_l_aggiornamento_ogni_lingua_ha_le_sue_voci_e_non_scatta_piu(tmp_path):
    p = _copy(tmp_path)
    u = _updater(p)
    u.update_ut_thesaurus()
    assert u.ut_thesaurus_language_missing() is False
    langs = {r[0] for r in u.conn.execute(
        "SELECT DISTINCT lingua FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='ut_table'")}
    assert {e[5] for e in UT_THESAURUS} <= langs
    # una voce cancellata di proposito non fa ripartire l'aggiornamento
    u.conn.execute("DELETE FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='ut_table' "
                   "AND lingua='pl_PL' AND sigla='random'")
    u.conn.commit()
    assert u.ut_thesaurus_language_missing() is False


def test_senza_thesaurus_ut_non_scatta(tmp_path):
    p = _copy(tmp_path)
    c = sqlite3.connect(p)
    c.execute("DELETE FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='ut_table'")
    c.commit(); c.close()
    assert _updater(p).ut_thesaurus_language_missing() is False


def test_la_fauna_cerca_anche_le_quattro_lingue_nuove():
    src = (_ROOT / "tabs" / "Fauna.py").read_text(encoding="utf-8")
    for lang, code in (("pl", "PL"), ("ro", "RO"), ("pt", "PT"), ("el", "EL")):
        assert f"'{lang}': \"'{code}'\"" in src, lang
