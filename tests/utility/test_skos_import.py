"""«Importa da SKOS» (5.33.0): il lettore Turtle, il confronto col thesaurus
del progetto, la scrittura (SQLite e PostgreSQL) e la finestra."""
from __future__ import annotations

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

from modules.db import skos_import as sk  # noqa: E402
from modules.utility.turtle_reader import RDF_TYPE, TurtleError, read_turtle  # noqa: E402

HEAD = """# commento con <strani> "segni"
@prefix dct: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix p2_3: <https://w3id.org/extendedmatrix/vocab/pyarchinit/us/2.3/> .

p2_3: a skos:ConceptScheme ;
    dct:license <https://spdx.org/licenses/GPL-2.0-or-later.html> ;
    dct:source "pyArchInit 5.33.0-alpha, thesaurus (pyarchinit_thesaurus_sigle), us_table 2.3 «Definizione», database d'esempio" ;
    owl:versionInfo "5.33.0-alpha" ;
    skos:prefLabel "Definizione"@it .
"""


def _concept(name, sigla, definition="", **labels):
    pref = ",\n        ".join('"%s"@%s' % (t, l) for l, t in labels.items())
    d = '    skos:definition "%s"@it ;\n' % definition if definition else ""
    return ('\np2_3:%s a skos:Concept ;\n    skos:inScheme p2_3: ;\n    skos:notation "%s" ;\n%s'
            '    skos:prefLabel %s ;\n    skos:topConceptOf p2_3: .\n' % (name, sigla, d, pref))


CENERE = _concept("sce", "SCE", "Resti di fuoco", it="Strato di cenere", en="Ash layer", pl="Warstwa popiołu")
MALTA = _concept("sma", "SMA", it="Strato di malta", en="Mortar layer")
TTL = HEAD + CENERE + MALTA


def _row(i, sigla, testo, lingua):
    return N(id_thesaurus_sigle=i, nome_tabella="us_table", tipologia_sigla="2.3", sigla=sigla,
             sigla_estesa=testo, lingua=lingua)


def _plan(rows, languages=("it", "en", "pl"), text=TTL):
    lists = sk.read_lists(text)
    return [(p.status, p.sigla, {l: v[0] for l, v in p.add.items()},
             {l: (v[0].sigla_estesa, v[1]) for l, v in p.replace.items()})
            for p in sk.plan(lists[0], rows, languages)]


# ── Turtle ──────────────────────────────────────────────────────────────

def test_il_lettore_turtle():
    t = read_turtle('''@prefix e: <http://e.org/> . PREFIX f: <http://f.org/#>
        @base <http://b.org/x/> .
        e:a.b a e:C ; e:p "uno \\"due\\" \\u00e8\\n"@it-IT , 'tre' ;; e:q """lungo "con" virgolette
su due righe""", 3.5, true, "4"^^e:int ; . # fine
        <rel> f:p\\-q e:x%20y, <http://z.org/#s> .''')
    assert ("http://e.org/a.b", RDF_TYPE, "http://e.org/C") in t
    testo = next(o for _, p, o in t if o.startswith("uno"))
    assert testo == 'uno "due" è\n' and testo.lang == "it-it"
    assert [str(o) for _, p, o in t if p.endswith("/q")] == [
        'lungo "con" virgolette\nsu due righe', "3.5", "true", "4"]
    assert ("http://b.org/x/rel", "http://f.org/#p-q", "http://e.org/x%20y") in t
    assert ("http://b.org/x/rel", "http://f.org/#p-q", "http://z.org/#s") in t


@pytest.mark.parametrize("rotto", ["<html><body>404</body>", "e:a e:b e:c .", '<a> <b> "senza fine .',
                                   "<a> <b> <c>", "<a> <b> [ <c> <d> ] .", '<a> <b> "\\q" .'])
def test_un_file_rotto_si_ferma_e_lo_dice(rotto):
    with pytest.raises(TurtleError):
        read_turtle(rotto)


# ── le liste ────────────────────────────────────────────────────────────

def test_dal_vocabolario_alle_liste():
    x, = sk.read_lists(TTL)
    assert (x.table, x.code, x.version, x.license) == ("us_table", "2.3", "5.33.0-alpha", "GPL-2.0-or-later")
    assert [c.sigla for c in x.concepts] == ["SCE", "SMA"]
    assert x.concepts[0].labels == {"it": "Strato di cenere", "en": "Ash layer", "pl": "Warstwa popiołu"}
    assert x.concepts[0].definitions == {"it": "Resti di fuoco"}


def test_le_liste_non_nostre_restano_fuori():
    for altro in ("us_table_x 2.3", "cantiere_budget_table 14.7", "senza lista"):
        assert sk.read_lists(TTL.replace("us_table 2.3", altro)) == []


def test_le_voci_ritirate_non_si_propongono():
    """La fonte le tiene come indirizzi (5.33.5): per il thesaurus non esistono,
    nemmeno come seconda voce con la stessa sigla."""
    for vero in ("true", '"true"^^<http://www.w3.org/2001/XMLSchema#boolean>', '"1"'):
        ritirata = _concept("reb", "SCE", it="Reperto in bronzo").replace(
            "skos:inScheme", "owl:deprecated %s ;\n    skos:inScheme" % vero)
        x, = sk.read_lists(TTL + ritirata)
        assert [c.labels["it"] for c in x.concepts] == ["Strato di cenere", "Strato di malta"]
        assert [p[0] for p in _plan([], text=TTL + ritirata)] == ["new", "new"]
        assert sk.read_lists(HEAD + ritirata) == []           # una lista tutta ritirata
    assert len(sk.read_lists(TTL + ritirata.replace('"1"', "false"))[0].concepts) == 3


# ── il confronto ────────────────────────────────────────────────────────

def test_thesaurus_vuoto_tutto_nuovo_nelle_lingue_scelte():
    assert _plan([], ["it"]) == [("new", "SCE", {"it": "Strato di cenere"}, {}),
                                 ("new", "SMA", {"it": "Strato di malta"}, {})]
    assert _plan([], ["pl"]) == [("new", "SCE", {"pl": "Warstwa popiołu"}, {})]   # malta in polacco non c'è


def test_le_traduzioni_prendono_la_mia_sigla():
    rows = [_row(1, "CEN", "strato di  Cenere", "IT"), _row(2, "SMA", "Strato di malta", "it_IT"),
            _row(3, "SMA", "Mortar layer", "EN_US")]
    assert _plan(rows) == [("translation", "CEN", {"en": "Ash layer", "pl": "Warstwa popiołu"}, {}),
                           ("present", "SMA", {}, {})]


def test_una_traduzione_diversa_dalla_mia_la_decido_io():
    rows = [_row(1, "SCE", "Strato di cenere", "IT"), _row(2, "SCE", "My ashes", "EN")]
    assert _plan(rows)[:2] == [("translation", "SCE", {"pl": "Warstwa popiołu"}, {}),
                               ("different", "SCE", {}, {"en": ("My ashes", "Ash layer")})]


def test_la_sigla_di_un_altro_termine_non_si_mescola():
    # SCE nel progetto è «Scavo»: la traduzione inglese gli andrebbe addosso
    rows = [_row(1, "SCE", "Scavo", "IT")]
    assert _plan(rows)[0] == ("different", "SCE", {"en": "Ash layer", "pl": "Warstwa popiołu"},
                              {"it": ("Scavo", "Strato di cenere")})
    assert _plan(rows, ["en"])[0] == ("ambiguous", "SCE", {}, {})


def test_sigle_ambigue_non_si_importano():
    # nella fonte: come nella versione 5.21 pubblicata
    due = HEAD + _concept("ver-a", "VER", it="Vernice a") + _concept("ver-b", "VER", it="Vernice b")
    assert [p[0] for p in _plan([], text=due)] == ["ambiguous", "ambiguous"]
    # nel progetto: «SCE» indica già due termini
    rows = [_row(1, "SCE", "Strato di cenere", "IT"), _row(2, "SCE", "Altro", "IT")]
    assert _plan(rows)[0][0] == "ambiguous"


def test_gemelli_nella_fonte_un_testo_solo():
    due = HEAD + _concept("fri", "FRI", it="Friabile") + _concept("frb", "FRB", it="Friabile")
    assert [p[0] for p in _plan([], text=due)] == ["new", "present"]


# ── la scrittura ────────────────────────────────────────────────────────

SEED = [(5, "us_table", "CEN", "Strato di cenere", "", "2.3", "IT"),
        (6, "us_table", "CEN", "My ashes", "mia", "2.3", "EN")]


@pytest.fixture
def manager(tmp_path):
    try:
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"db manager non importabile: {e}")
    path = tmp_path / "s.sqlite"
    shutil.copy(_ROOT / "resources" / "dbfiles" / "pyarchinit.sqlite", path)
    c = sqlite3.connect(path)
    c.executemany("INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, sigla_estesa, "
                  "descrizione, tipologia_sigla, lingua) VALUES (?,?,?,?,?,?,?)", SEED)
    c.commit(); c.close()
    m = Pyarchinit_db_management("sqlite:///%s" % path)
    m.connection()
    m.path = path
    yield m
    m.engine.dispose()


def test_scrittura_sqlite(manager):
    def sql(q):
        c = sqlite3.connect(manager.path)
        try:
            return [tuple(r) for r in c.execute(q)]
        finally:
            c.close()
    _apply_case(manager, sql)


def test_scrittura_postgres():
    sa = pytest.importorskip("sqlalchemy")
    from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
    from tests.sync.conftest_pg import PG_CONN_STR as PG_URL
    try:
        eng = sa.create_engine(PG_URL)
        with eng.connect() as c:
            c.execute(sa.text("SELECT 1"))
    except Exception as e:  # noqa: BLE001
        pytest.skip(f"PG non disponibile: {e}")
    schema = "skos_" + uuid.uuid4().hex[:8]
    with eng.begin() as c:
        c.execute(sa.text(f"CREATE SCHEMA {schema}"))
    eng2 = sa.create_engine(PG_URL, connect_args={"options": f"-csearch_path={schema}"})
    try:
        with eng2.begin() as c:
            c.execute(sa.text(
                "CREATE TABLE pyarchinit_thesaurus_sigle (id_thesaurus_sigle BIGSERIAL PRIMARY KEY, nome_tabella TEXT, "
                "sigla VARCHAR(100), sigla_estesa TEXT, descrizione TEXT, tipologia_sigla VARCHAR(100), "
                "lingua VARCHAR(10), order_layer INTEGER DEFAULT 0, id_parent INTEGER, parent_sigla VARCHAR(100), "
                "hierarchy_level INTEGER DEFAULT 0, n_tipologia INTEGER, n_sigla INTEGER, "
                "CONSTRAINT k1 UNIQUE (lingua, nome_tabella, tipologia_sigla, sigla_estesa), "
                "CONSTRAINT k2 UNIQUE (lingua, nome_tabella, tipologia_sigla, sigla))"))
            for r in SEED:
                c.execute(sa.text("INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, "
                                  "sigla_estesa, descrizione, tipologia_sigla, lingua) VALUES (:a,:b,:c,:d,:e,:f,:g)"),
                          dict(zip("abcdefg", r)))
        m = Pyarchinit_db_management.__new__(Pyarchinit_db_management)
        m.engine, m._local_cache = eng2, {}

        def sql(q):
            with eng2.connect() as c:
                return [tuple(r) for r in c.execute(sa.text(q))]
        _apply_case(m, sql)
        # il contatore è in pari: un INSERT senza id non trova un doppione
        with eng2.begin() as c:
            c.execute(sa.text("INSERT INTO pyarchinit_thesaurus_sigle (sigla) VALUES ('dopo')"))
    finally:
        eng2.dispose()
        with eng.begin() as c:
            c.execute(sa.text(f"DROP SCHEMA {schema} CASCADE"))
        eng.dispose()


def _apply_case(manager, sql):
    x, = sk.read_lists(TTL)
    everything = "SELECT sigla, sigla_estesa, descrizione, lingua FROM pyarchinit_thesaurus_sigle ORDER BY id_thesaurus_sigle"
    langs = ["it", "en", "pl"]
    trad, diversa, nuova = sk.plan(x, manager.thesaurus_rows("us_table", "2.3"), langs)
    assert (trad.status, diversa.status, nuova.status) == ("translation", "different", "new")
    assert sk.apply(manager, [trad, nuova]) == (3, 0)
    assert sql(everything) == [("CEN", "Strato di cenere", "", "IT"), ("CEN", "My ashes", "mia", "EN"),
                               ("CEN", "Warstwa popiołu", "", "PL"),
                               ("SMA", "Strato di malta", "", "IT"), ("SMA", "Mortar layer", "", "EN")]
    assert sk.apply(manager, [trad, nuova]) == (0, 0)             # due volte = una
    assert sk.apply(manager, [diversa]) == (0, 1)
    assert ("CEN", "Ash layer", "mia", "EN") in sql(everything)   # la mia descrizione resta
    assert {p.status for p in sk.plan(x, manager.thesaurus_rows("us_table", "2.3"), langs)} == {"present"}
    prima = sql(everything)                                       # tutte o nessuna
    rotta = sk.Proposal("us_table", "2.3", "new", "X", None, {"it": ("Primo", ""), "xx": ("Secondo", "")})
    with pytest.raises(KeyError):
        sk.apply(manager, [rotta])
    assert sql(everything) == prima


# ── la finestra ─────────────────────────────────────────────────────────

@pytest.fixture
def dialog(manager, monkeypatch):
    widgets = pytest.importorskip("qgis.PyQt.QtWidgets")
    if widgets.QApplication.instance() is None:
        pytest.skip("nessuna QApplication")
    from gui.thesaurus_skos_dialog import ThesaurusSkosDialog
    d = ThesaurusSkosDialog(manager, "pl", {"us_table": {"2.3": {"pl": "Definicja"}}}, lambda t: t)
    d.said = []
    d.answer = widgets.QMessageBox.StandardButton.Yes
    monkeypatch.setattr(d, "_box", lambda icon, text, *a: (d.said.append(text), d.answer)[1])
    yield d
    d.deleteLater()


def test_la_finestra_mostra_e_scrive_solo_cio_che_si_sceglie(dialog, manager):
    from qgis.PyQt.QtCore import Qt
    from qgis.PyQt.QtWidgets import QMessageBox
    d = dialog
    assert not d.btn_import.isEnabled()
    assert d.load(lambda: TTL, "prova") and "5.33.0-alpha" in d.info.text()
    assert d.list_view.item(0).text() == "2.3 Definicja"
    assert [(p.status, list(p.add)) for p in d.proposals()] == [("translation", ["pl"])]     # solo la mia lingua
    for i in range(d.lang_view.count()):
        if d.lang_view.item(i).data(Qt.ItemDataRole.UserRole) in ("it", "en"):
            d.lang_view.item(i).setCheckState(Qt.CheckState.Checked)
    assert [p.status for p in d.proposals()] == ["translation", "new"]                         # «diversa» no
    assert [p.status for p in d.proposals(False)] == ["translation", "different", "new"]
    d.answer = QMessageBox.StandardButton.No
    d.on_import()
    assert not d.imported and len(manager.thesaurus_rows("us_table")) == 2
    d.answer = QMessageBox.StandardButton.Yes
    d.on_import()
    assert d.imported and len(manager.thesaurus_rows("us_table")) == 5
    assert [p.status for p in d.proposals(False)] == ["different"] and not d.btn_import.isEnabled()
    testi = [d.lang_view.item(i).text() for i in range(d.lang_view.count())]
    assert "English (2)" in testi and "Polski (1)" in testi and "Deutsch (0)" in testi
    for i in range(d.lang_view.count()):
        d.lang_view.item(i).setCheckState(Qt.CheckState.Unchecked)
    assert d.count.text() == d._t("nothing")


def test_una_fonte_illeggibile_non_cambia_niente(dialog):
    d = dialog
    d.load(lambda: TTL, "prova")
    prima = d.info.text(), d.tree.topLevelItemCount()

    def senza_rete():
        raise OSError("host <b>non</b> trovato")
    for reader in (senza_rete, lambda: "<html>404</html>", lambda: ""):
        assert d.load(reader, "x") is False
    assert "host <b>non</b> trovato" in d.said[0]
    assert (d.info.text(), d.tree.topLevelItemCount()) == prima


def test_ogni_lista_del_repository_ha_un_nome_nella_scheda():
    """La scheda di ogni modulo scaricabile esiste nel vocabolario d'esempio."""
    tables = {t for t, _ in sk.catalogue()}
    assert set(sk.MODULES) <= tables
    assert tables - set(sk.MODULES) - {"tma_materiali_ripetibili"} == {
        t for t in tables if t.startswith("cantiere_")}
