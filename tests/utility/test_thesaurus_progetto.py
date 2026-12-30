"""Il thesaurus è del progetto (5.32.0): usa le voci d'esempio, ne aggiunge,
le modifica, o cancella tutto e rifà. Quindi

- il plugin non scrive mai voci da solo, né su SQLite né su PostgreSQL;
- un database nuovo nasce vuoto; le voci d'esempio stanno solo in quello
  d'esempio, nelle 11 lingue, con la stessa sigla;
- una voce che nella lingua dell'utente non c'è si vede in quella in cui è
  stata scritta, segnalata solo a schermo.
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
import uuid
from pathlib import Path
from types import SimpleNamespace as N

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.db import thesaurus_example as ex  # noqa: E402
from modules.db import thesaurus_lookup as tl  # noqa: E402

DBFILES = _ROOT / "resources" / "dbfiles"
PG_URL = "postgresql+psycopg2://postgres:postgres@localhost:5433/pyarchinit_test_pg"
LANGS = {"it", "en", "de", "es", "fr", "ar", "ca", "ro", "pt", "el", "pl"}
COLS = "nome_tabella, tipologia_sigla, sigla, sigla_estesa, lingua"


# ── nessuna voce scritta dal plugin ─────────────────────────────────────

def test_un_database_nuovo_nasce_senza_voci():
    c = sqlite3.connect(f"file:{DBFILES / 'pyarchinit.sqlite'}?mode=ro", uri=True)
    assert c.execute("SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle").fetchone()[0] == 0
    c.close()
    sql = (DBFILES / "pyarchinit_schema_clean.sql").read_text(encoding="utf-8", errors="replace")
    assert not re.search(r"(INSERT INTO|COPY) (public\.)?pyarchinit_thesaurus_sigle", sql)


@pytest.mark.parametrize("name", ["sqlite_db_updater.py", "postgres_db_updater.py", "db_migrations.py"])
def test_gli_aggiornamenti_non_scrivono_voci(name):
    src = (_ROOT / "modules" / "db" / name).read_text(encoding="utf-8")
    assert not re.search(r"INTO\s+pyarchinit_thesaurus_sigle", src)
    assert "pottery_thesaurus" not in src


@pytest.mark.parametrize("prima", ["vuoto", "mie", "cancellate"])
def test_l_aggiornamento_sqlite_lascia_il_thesaurus_com_era(tmp_path, prima):
    from modules.db.sqlite_db_updater import SQLiteDBUpdater
    path = tmp_path / "p.sqlite"
    shutil.copy(DBFILES / ("pyarchinit_db.sqlite" if prima == "cancellate" else "pyarchinit.sqlite"), path)
    c = sqlite3.connect(path)
    c.execute("DELETE FROM pyarchinit_thesaurus_sigle")
    if prima == "mie":
        c.execute("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, tipologia_sigla, "
                  "lingua) VALUES ('us_table','mia','Mio strato','2.3','IT')")
    c.commit()
    attese = c.execute(f"SELECT {COLS} FROM pyarchinit_thesaurus_sigle").fetchall()
    c.close()
    for _ in range(2):
        SQLiteDBUpdater(str(path)).update_database()
    c = sqlite3.connect(path)
    assert c.execute(f"SELECT {COLS} FROM pyarchinit_thesaurus_sigle").fetchall() == attese
    c.close()


def test_l_aggiornamento_postgres_non_scrive_voci():
    sa = pytest.importorskip("sqlalchemy")
    from modules.db.postgres_db_updater import PostgresDbUpdater
    from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text("SELECT 1"))
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"PG non disponibile: {e}")
    schema = "thes_prog_" + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f"CREATE SCHEMA {schema}"))
    eng2 = sa.create_engine(PG_URL, connect_args={"options": f"-csearch_path={schema}"})
    try:
        with eng2.begin() as c:
            c.execute(sa.text("CREATE TABLE pyarchinit_thesaurus_sigle (id_thesaurus_sigle BIGSERIAL PRIMARY KEY, "
                              "nome_tabella TEXT, sigla TEXT, sigla_estesa TEXT, descrizione TEXT, "
                              "tipologia_sigla TEXT, lingua TEXT)"))
            c.execute(sa.text("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, "
                              "tipologia_sigla, lingua) VALUES ('us_table','mia','Mio strato','2.3','IT')"))

        class _Mgr:
            engine = eng2
            _execute_sql = Pyarchinit_db_management._execute_sql

        PostgresDbUpdater(_Mgr()).run_essential_migrations()
        with eng2.connect() as c:
            assert [tuple(r) for r in c.execute(sa.text(f"SELECT {COLS} FROM {schema}.pyarchinit_thesaurus_sigle"))] == [
                ("us_table", "2.3", "mia", "Mio strato", "IT")]
    finally:
        eng2.dispose()
        with eng.begin() as c:
            c.execute(sa.text(f"DROP SCHEMA {schema} CASCADE"))
        eng.dispose()


# ── il database d'esempio ───────────────────────────────────────────────

@pytest.fixture(scope="module")
def sample_rows():
    c = sqlite3.connect(f"file:{DBFILES / 'pyarchinit_db.sqlite'}?mode=ro", uri=True)
    rows = c.execute(f"SELECT {COLS} FROM pyarchinit_thesaurus_sigle").fetchall()
    c.close()
    return rows


def test_l_esempio_ha_ogni_lista_in_undici_lingue(sample_rows):
    assert ex.entries_missing_in(sample_rows) == []
    have = {}
    for t, c, _, _, l in sample_rows:
        have.setdefault((t, c), set()).add(ex.lang2(l))
    assert all(have[lista] >= LANGS for lista in ex.catalogue())


def test_le_voci_tradotte_dell_esempio_sono_legate_all_italiano(sample_rows):
    """Chi usa il plugin in italiano non vede ripieghi in altre lingue, tranne
    i colori Munsell che l'esempio ha solo in inglese."""
    rows = [N(id_thesaurus_sigle=i, nome_tabella=t, tipologia_sigla=c, sigla=s, sigla_estesa=e, lingua=l)
            for i, (t, c, s, e, l) in enumerate(sample_rows)]
    extra = [r for r in tl.dropdown_rows(rows, "IT") if ex.lang2(r.lingua) != "it"]
    assert {(r.nome_tabella, r.tipologia_sigla) for r in extra} <= {("Pottery", "11.7")}, [
        (r.nome_tabella, r.tipologia_sigla, r.sigla_estesa, r.lingua) for r in extra]


@pytest.mark.parametrize("lang", sorted(LANGS - {"it"}))
def test_nell_esempio_ripiegano_solo_le_voci_senza_traduzione(sample_rows, lang):
    rows = [N(id_thesaurus_sigle=i, nome_tabella=t, tipologia_sigla=c, sigla=s, sigla_estesa=e, lingua=l)
            for i, (t, c, s, e, l) in enumerate(sample_rows)]
    for r in tl.dropdown_rows(rows, lang):
        if ex.lang2(r.lingua) != lang:
            assert ex.suggestion(r.nome_tabella, r.tipologia_sigla, r.sigla_estesa, r.lingua, lang) is None or \
                (r.nome_tabella, lang) in {("Pottery", "en"), ("Pottery", "de")}, r


def test_la_ware_della_ceramica_e_una_classe(sample_rows):
    """Il grado (fine, media, grossa) è già dell'impasto, lista 11.1."""
    lista = {(ex.lang2(l), s): e for t, c, s, e, l in sample_rows if (t, c) == ("Pottery", "11.6")}
    assert {s for _, s in lista} == {"FN", "CS", "CC", "CFU", "TER", "VN", "CIN", "ING", "MAI"}
    assert len(lista) == 9 * len(LANGS)
    c = sqlite3.connect(f"file:{DBFILES / 'pyarchinit_db.sqlite'}?mode=ro", uri=True)
    usate = {r[0] for r in c.execute("SELECT DISTINCT ware FROM pottery_table")}
    c.close()
    assert usate <= set(lista.values())


def test_togliere_le_voci_d_esempio_tocca_solo_quelle(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("rm_ex", _ROOT / "scripts" / "remove_example_thesaurus.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    path = tmp_path / "s.sqlite"
    shutil.copy(DBFILES / "pyarchinit_db.sqlite", path)
    c = sqlite3.connect(path)
    c.execute("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, tipologia_sigla, lingua) "
              "VALUES ('us_table','moja','Moja warstwa','2.3','PL')")
    c.commit()
    q = "SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle WHERE substr(lingua,1,2) IN ('PL','pl')"
    it = "SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle WHERE lower(substr(lingua,1,2))='it'"
    prima, prima_it = c.execute(q).fetchone()[0], c.execute(it).fetchone()[0]
    assert m.run(str(path))[2] == 0 and c.execute(q).fetchone()[0] == prima      # conta e basta
    m.run(str(path), ["pl"], True)
    assert c.execute("SELECT sigla_estesa FROM pyarchinit_thesaurus_sigle WHERE sigla='moja'").fetchall() == [("Moja warstwa",)]
    assert c.execute(q).fetchone()[0] < prima * 0.1
    assert c.execute(it).fetchone()[0] == prima_it
    c.close()


# ── il ripiego ──────────────────────────────────────────────────────────

def _r(i, sigla, testo, lingua, codice="2.99", tabella="us_table"):
    return N(id_thesaurus_sigle=i, nome_tabella=tabella, tipologia_sigla=codice, sigla=sigla,
             sigla_estesa=testo, lingua=lingua)


def _show(rows, lang):
    return [(r.sigla_estesa, ex.lang2(r.lingua)) for r in tl.dropdown_rows(rows, lang)]


def test_un_termine_scritto_in_italiano_si_vede_in_inglese():
    rows = [_r(1, "CEN", "Cenere mia", "IT"), _r(2, "ZOL", "Zolla", "IT"), _r(3, "CEN", "My ash", "EN")]
    assert _show(rows, "EN_US") == [("My ash", "en"), ("Zolla", "it")]
    assert _show(rows, "IT") == [("Cenere mia", "it"), ("Zolla", "it")]


def test_fra_piu_lingue_vince_quella_in_cui_e_stata_scritta():
    rows = [_r(1, "A", "Uno", "IT"), _r(2, "A", "Eins", "DE"), _r(3, "A", "Un", "FR")]
    assert _show(rows, "PL") == [("Uno", "it")]


def test_doppioni_e_testi_uguali_non_si_ripetono():
    # Fri è il gemello di FRI, che in inglese c'è; Bos taurus è uguale ovunque
    rows = [_r(1, "FRI", "Friabile", "IT"), _r(2, "Fri", "Friabile", "IT"), _r(3, "FRI", "Friable", "EN"),
            _r(4, "BOS", "Bos taurus", "IT"), _r(5, "BT", "Bos taurus", "EN")]
    assert _show(rows, "EN") == [("Friable", "en"), ("Bos taurus", "en")]


def test_nella_gestione_cantiere_le_sigle_tradotte_non_fanno_ripiego():
    rows = [_r(i, v[1], v[2], v[5], v[4], v[0]) for i, v in enumerate(
        v for voci in ex.catalogue()[("cantiere_presenze_table", "14.3")].values() for _, v in voci)]
    for lang in LANGS:
        assert {l for _, l in _show(rows, lang)} == {lang}


def test_la_segnalazione_sa_la_lingua_e_ignora_i_testi_dell_utente():
    tl.forget()
    _show([_r(1, "A", "Zolla", "IT"), _r(2, "B", "Sand", "EN"), _r(3, "C", "Sabbia", "IT")], "EN")
    _show([_r(4, "Z", "Sabbia", "EN", "2.98")], "EN")            # in un'altra lista è nella sua lingua
    assert tl.fallback_language("Zolla", {"us_table"}) == "it"
    assert tl.fallback_language("Zolla", {"site_table"}) == ""
    assert tl.fallback_language("Sand") == "" and tl.fallback_language("Sabbia") == ""
    _show([_r(5, "1", "1", "IT", "2.97"), _r(6, "N", "N", "IT", "2.97")], "EN")
    assert tl.fallback_language("1") == tl.fallback_language("N") == ""      # senza lingua
    _show([_r(1, "A", "Zolla", "IT")], "IT")                     # ricaricata in italiano
    assert tl.fallback_language("Zolla") == ""


@pytest.fixture
def manager(tmp_path):
    try:
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"db manager non importabile: {e}")
    path = tmp_path / "s.sqlite"
    shutil.copy(DBFILES / "pyarchinit.sqlite", path)
    c = sqlite3.connect(path)
    c.executemany("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, "
                  "tipologia_sigla, lingua, parent_sigla) VALUES (?,?,?,?,?,?,?)", [
                      ("us_table", "ZOL", "Zolla", "", "2.3", "IT", None),
                      ("us_table", "SAB", "Sand", "", "2.3", "EN", None),
                      ("tma_materiali_archeologici", "A1", "Area uno", "", "10.7", "IT", "L1"),
                      ("tma_materiali_archeologici", "A1", "Area one", "", "10.7", "EN", "L1"),
                      ("tma_materiali_archeologici", "A2", "Area due", "", "10.7", "IT", "L2")])
    c.commit(); c.close()
    m = Pyarchinit_db_management("sqlite:///%s" % path)
    m.connection()
    yield m
    m.engine.dispose()


def _q(m, **p):
    return [r.sigla_estesa for r in m.query_bool({k: "'%s'" % v for k, v in p.items()}, "PYARCHINIT_THESAURUS_SIGLE")]


def test_le_ricerche_delle_schede_ripiegano(manager):
    assert _q(manager, lingua="EN_US", nome_tabella="us_table", tipologia_sigla="2.3") == ["Sand", "Zolla"]
    batch = manager.query_thesaurus_batch("us_table", "EN_US")
    assert [r.sigla_estesa for r in batch["2.3"]] == ["Sand", "Zolla"]
    # la gerarchia TMA: aree di una località nella lingua dell'utente
    tma = dict(nome_tabella="tma_materiali_archeologici", tipologia_sigla="10.7")
    assert _q(manager, lingua="EN", parent_sigla="L1", **tma) == ["Area one"]
    assert _q(manager, lingua="EN", parent_sigla="L2", **tma) == ["Area due"]
    assert _q(manager, lingua="IT", **tma) == ["Area uno", "Area due"]


def test_tma_chiede_sempre_la_lingua():
    import ast
    tree = ast.parse((_ROOT / "tabs" / "Tma.py").read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        if isinstance(n, ast.Dict):
            k = {x.value for x in n.keys if isinstance(x, ast.Constant)}
            if "nome_tabella" in k and "sigla_estesa" not in k:
                assert "lingua" in k, n.lineno


# ── a schermo ───────────────────────────────────────────────────────────

def test_la_tendina_segnala_ma_salva_il_testo_pulito(qgis_app_or_skip):
    from qgis.PyQt.QtWidgets import QComboBox, QDialog, QStyleOptionViewItem
    from modules.utility.thesaurus_fallback_view import mark_form
    tl.forget()
    _show([_r(1, "A", "Zolla", "IT"), _r(2, "B", "Sand", "EN")], "EN")
    form = QDialog()
    combo = QComboBox(form)
    mark_form(form, "us_table")
    combo.addItems(["Sand", "Zolla"])
    seen = []
    for i in range(2):
        opt = QStyleOptionViewItem()
        combo.view().itemDelegate().initStyleOption(opt, combo.model().index(i, 0))
        seen.append(opt.text)
    assert seen == ["Sand", "Zolla (it)"]
    combo.setCurrentIndex(1)
    assert combo.currentText() == "Zolla"


@pytest.fixture
def qgis_app_or_skip():
    widgets = pytest.importorskip("qgis.PyQt.QtWidgets")
    app = widgets.QApplication.instance()
    if app is None:
        pytest.skip("nessuna QApplication")
    return app


def test_il_pannello_di_traduzione(qgis_app_or_skip):
    from gui.thesaurus_translation_dialog import ThesaurusTranslationDialog as D
    it = next(v for _, v in ex.catalogue()[("us_table", "2.3")]["it"])
    en = ex.suggestion("us_table", "2.3", it[2], "it", "en")
    row = _r(1, it[1], it[2], "IT", "2.3")
    d = D(row, [], [row], "en")
    assert d.language() == "en" and d.values()[1] == en[0]        # propone l'esempio
    d.combo.setCurrentIndex(d.missing.index("de"))
    assert d.values()[1] == ex.suggestion("us_table", "2.3", it[2], "it", "de")[0]
    d.term.setText("Meine Schicht")
    d.combo.setCurrentIndex(d.missing.index("fr"))
    assert d.values()[1] == "Meine Schicht"                       # non copre ciò che ho scritto
    mia = _r(1, "ZOL", "Zolla", "IT")
    d = D(mia, [_r(2, "ZOL", "Clod", "EN")], [mia, _r(2, "ZOL", "Clod", "EN"), _r(3, "X", "Klumpen", "DE")], "de")
    assert "en" not in d.missing and "it" not in d.missing
    assert d.values()[1] == "" and d.problem()                    # voce mia: niente proposta, e vuota non va
    d.term.setText("klumpen")
    assert "klumpen" in d.problem()                               # c'è già nella lista
    d.term.setText("Scholle")
    assert d.problem() == ""


def test_i_messaggi_ci_sono_in_undici_lingue():
    from modules.utility.thesaurus_messages import LANGUAGE_NAMES, MESSAGES, _KEYS
    assert set(MESSAGES) == set(LANGUAGE_NAMES) == LANGS
    for lang, texts in MESSAGES.items():
        assert set(texts) == set(_KEYS), lang
        for k, v in texts.items():
            assert v.strip() and set(re.findall(r"\{(\w+)\}", v)) == set(re.findall(r"\{(\w+)\}", MESSAGES["it"][k])), (lang, k)


def test_la_fauna_cerca_in_ogni_lingua():
    src = (_ROOT / "tabs" / "Fauna.py").read_text(encoding="utf-8")
    for lang in LANGS:
        assert f"'{lang}': \"'{lang.upper()}'\"" in src, lang


@pytest.mark.parametrize("locale", ["en", "en_US", "en_GB", "it", "de_AT", "pt_BR", "pl"])
def test_ogni_scheda_riconosce_la_lingua_di_qgis(locale):
    """Sei schede conoscevano solo «en_US»: con «en» o «en_GB» la tendina non
    filtrava più la lingua."""
    import ast
    found = 0
    for p in sorted((_ROOT / "tabs").glob("*.py")):
        src = p.read_text(encoding="utf-8")
        m = re.search(r"\n    LANG = (\{.*?\n    \})", src, re.S)
        if not m or "THESAURUS_SIGLE" not in src:
            continue
        assert ".__contains__(l)" not in src, p.name
        keys = [k for k, v in ast.literal_eval(m.group(1)).items() if locale in v or locale[:2] in v]
        assert keys and {ex.lang2(k) for k in keys} == {locale[:2]}, (p.name, keys)
        found += 1
    assert found >= 11


def test_una_sigla_un_termine_nel_vocabolario_d_esempio(sample_rows):
    """Prima «VER» era Vernice nera e Vernice rossa: 59 termini erano senza
    traduzione, perché la sigla è ciò che lega le lingue. Vale anche senza
    contare le maiuscole: in SKOS l'indirizzo è la sigla in minuscolo."""
    forms = {(v[0], v[4]) for v in ex.forms_thesaurus.entries()}
    seen, langs = {}, {}
    for t, c, s, e, l in sample_rows:
        if (t, c) in forms:
            assert s == s.strip()
            k = (t, c, ex.lang2(l), s.casefold())
            assert seen.setdefault(k, e) == e, k
            langs.setdefault((t, c, s), set()).add(ex.lang2(l))
    for (t, c), lingue in ex.catalogue().items():
        if (t, c) in forms:
            assert len({frozenset(k for k, _ in v) for v in lingue.values()}) == 1, (t, c)
    assert langs[("inventario_materiali_table", "3.7", "VRO")] == LANGS
    assert langs[("struttura_table", "6.11", "NE")] == LANGS


def test_una_sigla_con_due_termini_non_ne_nasconde_uno():
    rows = [_r(1, "VER", "Verde mio", "IT"), _r(2, "VER", "Verdino mio", "IT"), _r(3, "VER", "My green", "EN")]
    assert ("Verdino mio", "it") in _show(rows, "EN")
    # le voci d'esempio di un database scritto con la 5.31: si riconoscono dal testo
    t = ("3.7", "inventario_materiali_table")
    rows = [_r(1, "VER", "Vernice nera", "IT", *t), _r(2, "VER", "Vernice rossa", "IT", *t),
            _r(3, "VER", "Black gloss", "EN", *t)]
    assert _show(rows, "EN") == [("Black gloss", "en"), ("Vernice rossa", "it")]
    assert [r.sigla_estesa for r in tl.translations(rows[0], rows)] == ["Black gloss"]
    assert tl.translations(rows[1], rows) == []


def test_la_scheda_thesaurus_non_cerca_da_sola_in_rete():
    """Mostrare una voce non deve chiamare un sito (vast-lab.org → 403)."""
    src = (_ROOT / "tabs" / "Thesaurus.py").read_text(encoding="utf-8")
    assert "vast-lab" not in src and "find_text" not in src


def test_le_voci_d_esempio_stanno_nella_lista_giusta():
    """Un reperto non è una definizione stratigrafica (5.33.2)."""
    import sqlite3
    from modules.db.thesaurus_example import catalogue
    conn = sqlite3.connect((_ROOT / "resources/dbfiles/pyarchinit_db.sqlite").as_uri() + "?mode=ro", uri=True)
    db = conn.execute("SELECT nome_tabella, tipologia_sigla, UPPER(SUBSTR(lingua, 1, 2)), sigla "
                      "FROM pyarchinit_thesaurus_sigle").fetchall()
    conn.close()
    us, inv = "us_table", "inventario_materiali_table"
    interpretate = {"Cav", "Mat", "Elc", "Blo", "Ass", "SM", "Stm"}
    fuori = {(us, "2.3"): {"Rec", "Rep", "Reb", "ROS", "Rel", "Reo", "Reu"} | interpretate,
             (us, "2.4"): {"CR"}, (us, "2.14"): {"MAN"}, (inv, "3.1"): {"Sia", "Med"},
             ("struttura_table", "6.6"): {"CAP", "CLT", "TNT"}, ("site_table", "1.1"): {"Sop", "Trp"}}
    dentro = {(us, "2.3"): {"CRO"}, (us, "2.4"): interpretate, (us, "2.15"): {"MAN"},
              (us, "2.7"): {"TeN", "MOT", "ABT", "POT", "FRI", "COM", "POR", "GRA"},
              (inv, "3.2"): {"Med", "TSA"}, ("tomba_table", "7.4"): {"CAP", "CAS", "TNT"},
              ("site_table", "1.1"): {"Son", "Tri"}, ("tma_materiali_archeologici", "10.8"): {"FOT"}}
    lingue = {l for _, _, l, _ in db}
    assert len(lingue) == 11
    for l in lingue:
        def sigle(k):
            return {s for t, c, x, s in db if (t, c) == k and x == l}
        assert all(not v & sigle(k) for k, v in fuori.items()), l
        assert all(v <= sigle(k) for k, v in dentro.items()), l
    for k, v in fuori.items():
        assert not any(v & {e[1] for _, e in voci} for voci in catalogue()[k].values())


@pytest.mark.parametrize("piene, foto, disegni", [
    ({"10.8": ["diapositiva"], "10.9": ["Rilievo"]}, ["diapositiva"], ["Rilievo"]),   # come a Festòs
    ({"10.9": ["Fotopiano"]}, ["Fotopiano"], None),           # riempito prima della 5.33.3
    ({}, None, None)])
def test_la_tma_legge_foto_da_10_8_e_disegni_da_10_9(monkeypatch, piene, foto, disegni):
    import ast
    src = (_ROOT / "tabs" / "Tma.py").read_text(encoding="utf-8")
    fun = next(n for n in ast.walk(ast.parse(src))
               if isinstance(n, ast.FunctionDef) and n.name == "setup_documentation_delegates")
    fun.body = [n for n in fun.body if "self.tableWidget_materiali" not in ast.unparse(n)
                or "Delegate()" in ast.unparse(n)]
    from modules.utility import thesaurus_voci
    monkeypatch.setattr(thesaurus_voci, "voci_vocabolario", lambda m, t, c, lingua=None: piene.get(c, []))

    class Delegate:
        def def_values(self, v):
            self.v = v

        def def_editable(self, v):
            pass

    class Tabella:
        scelte = None

        def setItemDelegateForColumn(self, n, d):
            self.scelte = d.v

    class Scheda:
        DB_MANAGER, L = object(), "it"
        tableWidget_foto, tableWidget_disegni = Tabella(), Tabella()
    ns = {"ComboBoxDelegate": Delegate}
    exec(compile(ast.Module([fun], []), "Tma", "exec"), ns)
    Scheda.tableWidget_foto, Scheda.tableWidget_disegni = Tabella(), Tabella()
    ns["setup_documentation_delegates"](Scheda())
    assert Scheda.tableWidget_foto.scelte == foto
    assert (Scheda.tableWidget_disegni.scelte == disegni) if disegni else "pianta" in Scheda.tableWidget_disegni.scelte
