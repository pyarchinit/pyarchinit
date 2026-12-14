"""«View all» deve mostrare i record del sito su cui il plugin è settato.

Fino alla 5.13.64 il bottone caricava la tabella intera. Qui il database e
la scheda sono finti: conta che il sito arrivi davvero alla query.
"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
_EXT_LIBS = str(_ROOT / "ext_libs")
if _EXT_LIBS in sys.path:
    sys.path.remove(_EXT_LIBS)
sys.path.insert(0, _EXT_LIBS)

from modules.utility import site_records as SR


class FakeDB:
    def __init__(self, rows=None):
        self.rows = rows if rows is not None else []
        self.calls = []
        self.cache_cleared = 0

    def clear_cache(self):
        self.cache_cleared += 1

    def query_bool(self, params, table_class_name):
        self.calls.append((params, table_class_name))
        sito = params.get("sito")
        if sito is None:
            return list(self.rows)
        sito = sito.strip("'")
        # Se le righe portano un sito, la finta query lo rispetta davvero.
        return [r for r in self.rows
                if not hasattr(r, "sito") or r.sito == sito]


class Row:
    def __init__(self, id_us=None, sito=None, attr="id_us"):
        if id_us is not None:
            setattr(self, attr, id_us)
        if sito is not None:
            self.sito = sito


class FakeLabel:
    def __init__(self):
        self.text = None

    def setText(self, t):
        self.text = t


class FakeTab:
    MAPPER_TABLE_CLASS = "US"
    ID_TABLE = "id_us"

    def __init__(self, rows=None, all_rows=None):
        self.DB_MANAGER = FakeDB(rows)
        self.DATA_LIST = []
        self.REC_TOT = 99
        self.REC_CORR = 99
        self._all = all_rows or []
        self.counter = []
        self.BROWSE_STATUS = "b"
        self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = "vecchio"
        self.STATUS_ITEMS = {"b": "Usa", "n": "Nuovo"}
        self.label_status = FakeLabel()

    def set_rec_counter(self, tot, corr):
        self.counter.append((tot, corr))

    def charge_records(self):
        self.DATA_LIST = list(self._all)


def _site(monkeypatch, value):
    monkeypatch.setattr(SR, "current_site", lambda: value)


def test_records_for_site_passes_the_site_to_the_query():
    db = FakeDB(rows=["a", "b"])
    out = SR.records_for_site(db, "US", "Scavo")
    assert out == ["a", "b"]
    assert len(db.calls) == 1
    params, name = db.calls[0]
    assert name == "US"
    assert "Scavo" in params["sito"]


def test_charge_fills_data_list_and_returns_true(monkeypatch):
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=["r1", "r2", "r3"])
    assert SR.charge_records_for_site(tab) is True
    assert tab.DATA_LIST == ["r1", "r2", "r3"]
    assert (tab.REC_TOT, tab.REC_CORR) == (3, 0)
    assert "Scavo" in tab.DB_MANAGER.calls[0][0]["sito"]


def test_without_site_loads_everything(monkeypatch):
    _site(monkeypatch, "")
    tab = FakeTab(rows=["solo-sito"], all_rows=["x", "y"])
    assert SR.charge_records_for_site(tab) is True
    assert tab.DATA_LIST == ["x", "y"]
    assert tab.DB_MANAGER.calls == []
    assert (tab.REC_TOT, tab.REC_CORR) == (2, 0)


def test_site_without_records_returns_false_and_empty_list(monkeypatch):
    _site(monkeypatch, "Vuoto")
    tab = FakeTab(rows=[])
    tab.DATA_LIST = ["vecchio"]
    assert SR.charge_records_for_site(tab) is False
    assert tab.DATA_LIST == []


def test_current_site_returns_empty_string_when_config_unreadable(monkeypatch):
    import modules.db.pyarchinit_conn_strings as cs

    class Boom:
        def __init__(self, *a, **k):
            raise RuntimeError("config illeggibile")

    monkeypatch.setattr(cs, "Connection", Boom)
    assert SR.current_site() == ""


def test_filtered_list_is_sorted_by_the_forms_id_ascending(monkeypatch):
    # query_bool non ordina: senza l'ordinamento «view all» cambierebbe
    # il primo record mostrato rispetto a charge_records() (id crescente).
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=[Row(30), Row(5), Row(12)])
    assert SR.charge_records_for_site(tab) is True
    assert [r.id_us for r in tab.DATA_LIST] == [5, 12, 30]


def test_sorting_tolerates_missing_attribute_and_none_id(monkeypatch):
    _site(monkeypatch, "Scavo")
    senza_id = Row()          # manca l'attributo
    con_none = Row(None)
    con_none.id_us = None
    tab = FakeTab(rows=[Row(9), senza_id, Row(2), con_none])
    assert SR.charge_records_for_site(tab) is True
    ids = [getattr(r, "id_us", None) for r in tab.DATA_LIST]
    assert ids[:2] == [2, 9]
    assert len(tab.DATA_LIST) == 4


def test_cache_is_cleared_before_loading_with_a_site(monkeypatch):
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=[Row(1)])
    SR.charge_records_for_site(tab)
    assert tab.DB_MANAGER.cache_cleared == 1


def test_cache_is_cleared_also_without_a_site(monkeypatch):
    _site(monkeypatch, "")
    tab = FakeTab(all_rows=[Row(1)])
    SR.charge_records_for_site(tab)
    assert tab.DB_MANAGER.cache_cleared == 1


def test_a_failing_clear_cache_does_not_break_loading(monkeypatch):
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=[Row(1)])

    def boom():
        raise RuntimeError("cache rotta")
    tab.DB_MANAGER.clear_cache = boom
    assert SR.charge_records_for_site(tab) is True


def test_only_the_current_sites_rows_come_back(monkeypatch):
    _site(monkeypatch, "Scavo")
    rows = [Row(1, sito="Scavo"), Row(2, sito="Altro"), Row(3, sito="Scavo")]
    tab = FakeTab(rows=rows)
    assert SR.charge_records_for_site(tab) is True
    assert [r.id_us for r in tab.DATA_LIST] == [1, 3]


def test_sort_uses_the_forms_own_id_column(monkeypatch):
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=[Row(7, attr="id_tomba"), Row(2, attr="id_tomba"),
                        Row(5, attr="id_tomba")])
    tab.ID_TABLE = "id_tomba"
    SR.charge_records_for_site(tab)
    assert [r.id_tomba for r in tab.DATA_LIST] == [2, 5, 7]


def test_mixed_type_ids_sort_without_raising(monkeypatch):
    _site(monkeypatch, "Scavo")
    tab = FakeTab(rows=[Row(30), Row("5"), Row(None)])
    assert SR.charge_records_for_site(tab) is True
    ids = [getattr(r, "id_us", None) for r in tab.DATA_LIST]
    assert ids == ["5", 30, None]


def test_current_site_reads_and_strips_the_configured_site(monkeypatch):
    import modules.db.pyarchinit_conn_strings as cs

    class Conn:
        def sito_set(self):
            return {"sito_set": "  Villa Romana \n"}

    monkeypatch.setattr(cs, "Connection", Conn)
    assert SR.current_site() == "Villa Romana"


def test_current_site_empty_when_no_site_configured(monkeypatch):
    import modules.db.pyarchinit_conn_strings as cs

    class Conn:
        def sito_set(self):
            return {"sito_set": ""}

    monkeypatch.setattr(cs, "Connection", Conn)
    assert SR.current_site() == ""


def test_current_site_logs_a_warning_when_config_unreadable(monkeypatch, caplog):
    import logging
    import modules.db.pyarchinit_conn_strings as cs

    class Boom:
        def __init__(self, *a, **k):
            raise RuntimeError("config illeggibile")

    monkeypatch.setattr(cs, "Connection", Boom)
    with caplog.at_level(logging.WARNING):
        assert SR.current_site() == ""
    assert any("config" in r.getMessage().lower() for r in caplog.records)


def test_clear_form_state_resets_everything_navigation_reads():
    tab = FakeTab()
    tab.DATA_LIST = ["x"]
    SR.clear_form_state(tab)
    assert tab.DATA_LIST == []
    assert (tab.REC_TOT, tab.REC_CORR) == (0, 0)
    assert tab.DATA_LIST_REC_TEMP is None and tab.DATA_LIST_REC_CORR is None
    assert tab.BROWSE_STATUS == "x"
    assert tab.counter == [(0, 0)]


def test_clear_form_state_sets_label_when_status_x_exists():
    tab = FakeTab()
    tab.STATUS_ITEMS = {"b": "Usa", "x": "Nessun record"}
    SR.clear_form_state(tab)
    assert tab.label_status.text == "Nessun record"


def test_clear_form_state_adds_x_status_when_form_lacks_it():
    # Con BROWSE_STATUS = "x" un STATUS_ITEMS[BROWSE_STATUS] sulle schede
    # senza la voce solleverebbe KeyError.
    tab = FakeTab()
    SR.clear_form_state(tab)
    assert "x" in tab.STATUS_ITEMS
    assert tab.label_status.text == tab.STATUS_ITEMS["x"]


def test_clear_form_state_never_raises_on_a_bare_object():
    class Bare:
        pass
    SR.clear_form_state(Bare())


def test_clear_form_state_survives_failing_counter():
    tab = FakeTab()

    def boom(*a):
        raise RuntimeError("x")
    tab.set_rec_counter = boom
    SR.clear_form_state(tab)
    assert tab.REC_TOT == 0


# ---- lingue ---------------------------------------------------------------

_LANGS = ["it", "en", "de", "fr", "es", "ca", "ar", "pt", "ro", "el", "pl"]


def _fauna_status_x():
    """Le etichette «x» di tabs/Fauna.py, lette dal sorgente (mai copiate)."""
    import ast
    src = (_ROOT / "tabs" / "Fauna.py").read_text(encoding="utf-8")
    out = {}
    cls = [n for n in ast.parse(src).body
           if isinstance(n, ast.ClassDef) and n.name == "pyarchinit_Fauna"][0]
    for n in cls.body:
        if isinstance(n, ast.If):
            while True:
                lang = n.test.comparators[0].value if n.test.comparators else None
                for st in n.body:
                    if (isinstance(st, ast.Assign)
                            and st.targets[0].id == "STATUS_ITEMS"):
                        d = {k.value: v.value for k, v in
                             zip(st.value.keys, st.value.values)}
                        out[lang if lang else "en"] = d["x"]
                if n.orelse and isinstance(n.orelse[0], ast.If) and len(n.orelse) == 1:
                    n = n.orelse[0]
                    continue
                # ramo else finale = inglese
                for st in n.orelse:
                    if (isinstance(st, ast.Assign)
                            and st.targets[0].id == "STATUS_ITEMS"):
                        d = {k.value: v.value for k, v in
                             zip(st.value.keys, st.value.values)}
                        out["en"] = d["x"]
                break
    return out


def test_all_eleven_languages_have_both_texts():
    for lang in _LANGS:
        tab = type("T", (), {"L": lang})()
        msg, label = SR.no_records_texts(tab)
        assert msg.strip() and label.strip(), lang
    assert len(set(SR._TESTI)) == 11


def test_status_label_matches_fauna_for_its_eight_languages():
    fauna = _fauna_status_x()
    assert set(fauna) == {"it", "de", "fr", "es", "ar", "ca", "en", "pl"}
    for lang, voce in fauna.items():
        assert SR._TESTI[lang][1] == voce, lang


def test_texts_follow_the_forms_language():
    tab = type("T", (), {"L": "de"})()
    assert SR.no_records_texts(tab) == SR._TESTI["de"]
    assert "Ausgrabungsstätte" in SR._TESTI["de"][0]


def test_unknown_or_missing_language_falls_back_to_english():
    en = SR._TESTI["en"]
    assert SR.no_records_texts(type("T", (), {"L": "xx"})()) == en
    assert SR.no_records_texts(type("T", (), {"L": None})()) == en
    assert SR.no_records_texts(object()) == en


def test_clear_form_state_label_is_in_the_forms_language():
    class T:
        L = "fr"
        label_status = FakeLabel()
    t = T()
    SR.clear_form_state(t)
    assert t.label_status.text == "Aucun enregistrement"


# ---------------------------------------------------------------------------
# Il sito senza record, su un database di prova costruito da codice
# ---------------------------------------------------------------------------
# Caso 7 del generatore in tests/fixtures/realistic_site_db.py: un sito che
# esiste in `site_table` e ha una periodizzazione ma nessuna riga in
# `us_table`. I FakeDB qui sopra restituiscono liste a mano; questo legge un
# database vero.

sys.path.insert(0, str(_ROOT / "tests" / "fixtures"))
import realistic_site_db as RSD  # noqa: E402


class SqliteDB:
    """Un `DB_MANAGER` minimo che risponde a `query_bool` leggendo davvero la
    tabella `us_table` del database di prova."""

    def __init__(self, url):
        self.url = url.replace("sqlite:///", "")

    def clear_cache(self):
        pass

    def query_bool(self, params, table_class_name):
        import sqlite3
        assert table_class_name == "US"
        conn = sqlite3.connect(self.url)
        conn.row_factory = sqlite3.Row
        righe = conn.execute("SELECT * FROM us_table WHERE sito = ?",
                             (params["sito"].strip("'"),)).fetchall()
        conn.close()
        return [Row(id_us=r["id_us"], sito=r["sito"]) for r in righe]


def _scheda(tmp_path):
    tab = FakeTab()
    tab.DB_MANAGER = SqliteDB(RSD.build_realistic_site_db(tmp_path))
    return tab


def test_a_site_with_records_loads_them(tmp_path, monkeypatch):
    """Il controllo di non-vacuità: lo stesso database, il sito pieno, carica
    tutte le sue schede e dice vero.

    Quante sono lo dice il generatore, non un numero battuto qui: quando al
    generatore si aggiunge un caso — il 9, i rapporti di uguaglianza — un
    numero fisso fa cadere questo test per la ragione sbagliata.
    """
    attese = sum(1 for riga in RSD._schede() if riga[0] is not None)
    tab = _scheda(tmp_path)
    _site(monkeypatch, RSD.SITO)
    assert SR.charge_records_for_site(tab) is True
    assert len(tab.DATA_LIST) == tab.REC_TOT == attese


def test_a_site_in_site_table_without_us_rows_returns_false_and_an_empty_list(
        tmp_path, monkeypatch):
    """Il sito esiste, ha la periodizzazione, non ha schede US: la scheda
    riceve `False` e una `DATA_LIST` vuota, che è quello che si aspetta per
    aprire un record nuovo invece di fare `DATA_LIST[0]`."""
    tab = _scheda(tmp_path)
    _site(monkeypatch, RSD.SITO_VUOTO)
    assert SR.charge_records_for_site(tab) is False
    assert tab.DATA_LIST == []


def test_the_empty_site_leaves_the_form_usable(tmp_path, monkeypatch):
    """Dopo `clear_form_state` i contatori sono a zero, la scheda è nello
    stato «x» e l'etichetta dice il testo della lingua."""
    tab = _scheda(tmp_path)
    tab.L = "it"
    _site(monkeypatch, RSD.SITO_VUOTO)
    assert SR.charge_records_for_site(tab) is False
    SR.clear_form_state(tab)
    assert (tab.REC_TOT, tab.REC_CORR) == (0, 0)
    assert tab.DATA_LIST_REC_TEMP is tab.DATA_LIST_REC_CORR is None
    assert tab.BROWSE_STATUS == "x"
    assert tab.label_status.text == "Nessun record"
    assert SR.no_records_texts(tab)[0] == "Nessun record per il sito corrente."


# ---------------------------------------------------------------------------
# Ricaricare dopo una scrittura, restando sul sito e sul record di prima
# ---------------------------------------------------------------------------
# «Nella tab rapporti della scheda US, se faccio aggiornare area e sito nel
# table widget, finito compaiono tutti i record — 500 e passa — e non le
# 51, come se non tenesse conto del filtro sito» (Enzo, 12 ottobre 2026).
# Il bottone, finito di scrivere, ricaricava con `charge_records()`, che
# legge la tabella **intera**: dieci siti invece di uno, e il contatore a
# 500. La ricarica dopo una scrittura passa di qui: filtro di sito come
# «view all», e si resta sul record che si stava guardando.

import sys as _sys  # noqa: E402
from pathlib import Path as _Path  # noqa: E402

_RADICE = _Path(__file__).resolve().parents[2]
if str(_RADICE) not in _sys.path:
    _sys.path.insert(0, str(_RADICE))

from modules.utility import site_records as SR  # noqa: E402


class _Riga:
    def __init__(self, id_us, sito, us):
        self.id_us, self.sito, self.us = id_us, sito, us

    def __repr__(self):
        return "Riga(%s,%s,%s)" % (self.id_us, self.sito, self.us)


class _Db:
    """Dieci righe su due siti; `query_bool` filtra, `query_ordered` no."""
    def __init__(self):
        self.righe = [_Riga(i, "A" if i <= 6 else "B", str(i)) for i in range(1, 11)]
        self.svuotata = 0

    def query_bool(self, filtro, mapper):
        sito = str(filtro.get("sito", "")).strip("'")
        return [r for r in self.righe if r.sito == sito]

    def query_ordered(self, mapper, id_attr, verso):
        return list(self.righe)

    def clear_cache(self):
        self.svuotata += 1


class _Scheda:
    ID_TABLE = "id_us"
    MAPPER_TABLE_CLASS = "US"

    def __init__(self, db, corrente):
        self.DB_MANAGER = db
        self.DATA_LIST = list(db.righe)          # com'era: tutta la tabella
        self.REC_TOT = len(self.DATA_LIST)
        self.REC_CORR = corrente
        self.riempito = []
        self.contatore = None
        self.BROWSE_STATUS = "b"
        self.STATUS_ITEMS = {"b": "Usa", "x": "Nessun record"}

    def charge_records(self):
        self.DATA_LIST = self.DB_MANAGER.query_ordered(self.MAPPER_TABLE_CLASS, "id_us", "asc")

    def fill_fields(self, indice=0):
        self.riempito.append(indice)

    def set_rec_counter(self, t, c):
        self.contatore = (t, c)


def test_after_a_write_the_form_shows_only_the_site_and_stays_on_the_record(monkeypatch):
    monkeypatch.setattr(SR, "current_site", lambda: "A")
    scheda = _Scheda(_Db(), corrente=3)         # la riga con id_us 4, sito A
    assert SR.reload_keeping_record(scheda) is True
    assert [r.sito for r in scheda.DATA_LIST] == ["A"] * 6
    assert scheda.REC_TOT == 6
    assert scheda.DATA_LIST[scheda.REC_CORR].id_us == 4
    assert scheda.riempito == [scheda.REC_CORR]
    assert scheda.contatore == (6, scheda.REC_CORR + 1)
    assert scheda.DB_MANAGER.svuotata == 1      # la cache di cinque minuti


def test_a_record_of_another_site_falls_back_to_the_first_of_the_site(monkeypatch):
    monkeypatch.setattr(SR, "current_site", lambda: "A")
    scheda = _Scheda(_Db(), corrente=8)         # id_us 9, sito B
    assert SR.reload_keeping_record(scheda) is True
    assert scheda.REC_CORR == 0
    assert scheda.DATA_LIST[0].id_us == 1


def test_a_site_without_records_leaves_a_usable_empty_form(monkeypatch):
    monkeypatch.setattr(SR, "current_site", lambda: "Z")
    scheda = _Scheda(_Db(), corrente=0)
    assert SR.reload_keeping_record(scheda) is False
    assert scheda.DATA_LIST == [] and scheda.REC_TOT == 0 and scheda.REC_CORR == 0
    assert scheda.riempito == []
    assert scheda.BROWSE_STATUS == "x"


def test_without_a_configured_site_everything_is_loaded_as_before(monkeypatch):
    monkeypatch.setattr(SR, "current_site", lambda: "")
    scheda = _Scheda(_Db(), corrente=7)         # id_us 8
    assert SR.reload_keeping_record(scheda) is True
    assert scheda.REC_TOT == 10
    assert scheda.DATA_LIST[scheda.REC_CORR].id_us == 8


def test_the_us_form_reloads_after_its_writes_through_the_site_filter():
    """Le scritture della scheda US che poi ricaricano — l'aggiornamento di
    area e sito nei rapporti, le correzioni automatiche — non chiamano più
    `charge_records()` a secco."""
    import ast
    sorgente = (_RADICE / "tabs" / "US_USM.py").read_text(encoding="utf-8")
    albero = ast.parse(sorgente)
    da_controllare = {"update_all_areas", "update_rapporti_col_2",
                      "fix_missing_forms", "fix_missing_relationships",
                      "delete_orphan_forms", "delete_auto_created_forms",
                      "on_pushButton_fix_pressed"}
    colpevoli = []
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name in da_controllare:
            for c in ast.walk(nodo):
                if (isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
                        and c.func.attr == "charge_records"
                        and isinstance(c.func.value, ast.Name)
                        and c.func.value.id == "self"):
                    colpevoli.append(nodo.name)
    assert colpevoli == [], colpevoli
