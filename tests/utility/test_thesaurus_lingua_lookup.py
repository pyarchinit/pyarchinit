"""Le schede chiedono la lingua del thesaurus con la chiave del loro LANG
('EN_US' quasi ovunque, 'EN' in ceramica e TMA, 'IT', 'PL'…) e le voci sono
salvate in forme diverse (IT, it, en_US, EN, pl_PL…). Con l'uguaglianza
esatta una scheda non trovava le voci scritte in un'altra forma: dalla
5.30.0 vale «stesse due lettere», e le tendine non mostrano doppi."""
from __future__ import annotations

import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

SAMPLE = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"


def test_le_due_lettere_della_lingua():
    from modules.db.pyarchinit_db_manager import thesaurus_lingua_prefix as p
    assert p("'IT'") == p("it") == p("it_IT") == "it"
    assert p("EN_US") == p("EN") == p("en") == "en"
    assert p("pl_PL") == p("PL") == "pl"
    assert p("") == ""


@pytest.fixture
def db(tmp_path):
    if not SAMPLE.is_file():
        pytest.skip("DB d'esempio non disponibile")
    try:
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"db manager non importabile: {e}")
    path = tmp_path / "s.sqlite"
    shutil.copy(SAMPLE, path)
    c = sqlite3.connect(path)
    c.execute("DELETE FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='us_table' AND tipologia_sigla='2.9'")
    rows = [("us_table", "nat", "Naturale", "", "2.9", "IT"),
            ("us_table", "nat", "Naturale", "", "2.9", "it"),        # stessa voce, altra forma
            ("us_table", "ant", "Antropica", "", "2.9", "it_IT"),
            ("us_table", "nat", "Natural", "", "2.9", "en_US"),
            ("us_table", "ant", "Anthropic", "", "2.9", "EN"),
            ("us_table", "nat", "Naturalna", "", "2.9", "pl_PL")]
    for r in rows:
        c.execute("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, "
                  "tipologia_sigla, lingua) VALUES (?,?,?,?,?,?)", r)
    c.commit(); c.close()
    m = Pyarchinit_db_management("sqlite:///%s" % path)
    m.connection()
    yield m
    m.engine.dispose()


def _estese(rows):
    return sorted(r.sigla_estesa for r in rows)


def test_query_bool_trova_ogni_forma_della_lingua_senza_doppi(db):
    def q(lang):
        return db.query_bool({"lingua": f"'{lang}'", "nome_tabella": "'us_table'",
                              "tipologia_sigla": "'2.9'"}, "PYARCHINIT_THESAURUS_SIGLE")
    assert _estese(q("IT")) == ["Antropica", "Naturale"]          # IT + it + it_IT, un «Naturale»
    assert _estese(q("EN_US")) == ["Anthropic", "Natural"]        # en_US + EN
    assert _estese(q("EN")) == ["Anthropic", "Natural"]
    # pl_PL chiesto come PL; «ant» in polacco non c'è: si vede in italiano
    assert _estese(q("PL")) == ["Antropica", "Naturalna"]


def test_query_thesaurus_batch_uguale(db):
    batch = db.query_thesaurus_batch("us_table", "'EN_US'")
    assert _estese(batch["2.9"]) == ["Anthropic", "Natural"]
    assert _estese(db.query_thesaurus_batch("us_table", "PL")["2.9"]) == ["Antropica", "Naturalna"]
