"""em.json export of a site (B1, spec 2026-10-07 §5).

The graph travels the library's canonical DB->graph path and the file
is read back before being handed over: a file that does not read back
clean is not given to the user. GraphML stays only as the one-time
import from yEd.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
for entry in (str(_ROOT), str(_ROOT / "ext_libs")):
    if entry not in sys.path:
        sys.path.append(entry)

from modules.s3dgraphy import em_export  # noqa: E402

if not em_export.emjson_available():
    pytest.skip("s3dgraphy senza em.json (pin pre-dev40)", allow_module_level=True)


@pytest.fixture()
def sample_db(tmp_path, monkeypatch):
    folder = tmp_path / "pyarchinit_DB_folder"
    folder.mkdir()
    resources = _ROOT / "resources" / "dbfiles"
    shutil.copy(resources / "config.cfg", folder / "config.cfg")
    shutil.copy(resources / "pyarchinit_db.sqlite", folder / "db.sqlite")
    # monkeypatch, non os.environ: una PYARCHINIT_HOME lasciata sporca
    # mandava in errore le dieci prove dei PDF quando giravano dopo
    # queste (il «rumore noto» di tests/utility, 2026-10-08).
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    return "sqlite:///%s" % (folder / "db.sqlite")


def test_a_site_travels_and_reads_back(sample_db, tmp_path):
    path, nodes, edges, warnings = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"))
    assert os.path.exists(path) and path.endswith(".em.json")
    assert nodes > 0 and edges > 0
    # dev252 says which connections wait for a type (an SU tied to an
    # extractor in the demo): about the data; nothing else to say
    assert [w for w in warnings if "to reconcile" not in w] == []


def test_a_site_recorded_in_english_keeps_its_units(sample_db, tmp_path):
    # Review Focus 1: SU/WSU rows (the sample ships the same site in 10 languages)
    # `per_saggio=False`: dall'11 ottobre 2026 il sito di esempio è
    # diviso in quattro saggi, e la modalità automatica lo esporterebbe
    # come container a quattro grafi. Qui si guardano le unità, non la
    # divisione: un grafo solo.
    path, nodes, edges, _ = em_export.export_site(
        sample_db, "Archaeological Excavation", str(tmp_path / "out"),
        per_saggio=False)
    from s3dgraphy.importer.emjson_importer import import_emjson
    check, _w = import_emjson(path)
    from s3dgraphy.nodes.stratigraphic_node import (
        StratigraphicNode, is_masonry)
    strat = [n for n in check.nodes if isinstance(n, StratigraphicNode)]
    # Le 51 righe del sito arrivano tutte; dal 2026-10-08 sei di esse
    # (property, DOC×2, Extractor×2, Combinar) viaggiano come paradati e
    # non come unità stratigrafiche.
    # since s3dgraphy dev143 a row is known by its node_uuid (unit_row)
    from s3dgraphy.unit_row import is_row_born
    from_rows = [n for n in check.nodes if is_row_born(n)]
    assert len(from_rows) >= 51, "le 51 righe inglesi devono arrivare nel file"
    assert len(strat) == 45, "le unità stratigrafiche inglesi devono arrivare"
    assert any(is_masonry(n) for n in strat), (
        "le WSU devono restare murarie anche rilette dal file")


def test_the_file_carries_the_matrix(sample_db, tmp_path):
    """C1 (final review 2026-10-07): an em.json with zero stratigraphic
    relations is a Harris matrix without the matrix. The graph must
    travel through the plugin's projector, which builds the rapporti
    edges the dev40 importer does not."""
    path, nodes, edges, _ = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"))
    from s3dgraphy.importer.emjson_importer import import_emjson
    check, _w = import_emjson(path)
    STRAT_EDGES = {
        "overlies", "is_overlain_by", "cuts", "is_cut_by", "fills",
        "is_filled_by", "abuts", "is_abutted_by", "equals", "bonded_to",
        "is_physically_equal_to", "is_bonded_to", "is_after", "is_before",
        "leans_on", "is_leaned_on_by",
    }
    rel = [e for e in check.edges
           if getattr(e, "edge_type", None) in STRAT_EDGES]
    assert len(rel) > 0, "nessun arco stratigrafico nel file: matrix vuoto"


def test_only_the_requested_site_travels(sample_db, tmp_path):
    """I1: the sample DB ships ~10 sites; the file must carry one."""
    path, nodes, edges, _ = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"))
    from s3dgraphy.importer.emjson_importer import import_emjson
    check, _w = import_emjson(path)
    from s3dgraphy.nodes.stratigraphic_node import StratigraphicNode
    strat = [n for n in check.nodes if isinstance(n, StratigraphicNode)]
    # since s3dgraphy dev143 a unit carries only its node_uuid: every unit of
    # the file must be a row of the requested site
    import sqlite3
    from s3dgraphy.unit_row import node_uuid_of
    db = str(sample_db).split("///", 1)[-1]
    of_site = {r[0] for r in sqlite3.connect(db).execute(
        "SELECT node_uuid FROM us_table WHERE sito = ?", ("Scavo archeologico",))}
    foreign = [n.name for n in strat if node_uuid_of(n) not in of_site]
    assert foreign == [], foreign
    assert len(strat) < 100, "più siti nel file (%d unità)" % len(strat)


def test_projector_warnings_reach_the_caller(tmp_path):
    """I3: a suspicious chronology must come back in the warnings the
    dialog shows — never a silent '0 avvisi'."""
    import sqlite3
    db = tmp_path / "warn.sqlite"
    conn = sqlite3.connect(db)
    conn.execute("""CREATE TABLE us_table (
        id_us INTEGER PRIMARY KEY AUTOINCREMENT,
        sito TEXT, area TEXT DEFAULT '1', us TEXT, unita_tipo TEXT,
        node_uuid TEXT, rapporti TEXT,
        periodo_iniziale TEXT, fase_iniziale TEXT,
        periodo_finale TEXT, fase_finale TEXT,
        d_stratigrafica TEXT, d_interpretativa TEXT,
        attivita TEXT, struttura TEXT, settore TEXT, ambient TEXT,
        saggio TEXT, quad_par TEXT, documentazione TEXT,
        other_locations TEXT)""")
    conn.execute("""CREATE TABLE periodizzazione_table (
        id_perfas INTEGER PRIMARY KEY AUTOINCREMENT,
        sito TEXT, periodo TEXT, fase TEXT,
        cron_iniziale INTEGER, cron_finale INTEGER,
        descrizione TEXT, datazione_estesa TEXT)""")
    conn.execute("""CREATE TABLE site_table (
        id_sito INTEGER PRIMARY KEY AUTOINCREMENT, sito TEXT,
        nazione TEXT, regione TEXT, provincia TEXT, comune TEXT)""")
    conn.execute(
        "INSERT INTO us_table (sito, us, unita_tipo, node_uuid, rapporti,"
        " periodo_iniziale, fase_iniziale) "
        "VALUES ('S', '1', 'US', 'uuid-1', '[]', '2', '1')")
    conn.execute(
        "INSERT INTO periodizzazione_table (sito, periodo, fase,"
        " cron_iniziale, cron_finale, descrizione) "
        "VALUES ('S', '2', '1', 1650, 1450, 'Bronzo')")
    conn.commit()
    conn.close()
    path, nodes, edges, warnings = em_export.export_site(
        "sqlite:///%s" % db, "S", str(tmp_path / "out"))
    assert any("1650" in str(w) for w in warnings), warnings


def test_internal_failures_speak_the_users_language(tmp_path):
    """I2: a DB without us_table must come back as EmExportError, not
    an ImportError traceback through the dialog."""
    import sqlite3
    db = tmp_path / "bare.sqlite"
    sqlite3.connect(db).close()
    with pytest.raises(em_export.EmExportError):
        em_export.export_site("sqlite:///%s" % db, "X", str(tmp_path / "out"))


def test_site_names_become_writable_filenames():
    # Review Focus 2
    assert em_export.site_filename("Scavo archeologico") == "Scavo_archeologico.em.json"
    assert em_export.site_filename("Festòs_2025") == "Festòs_2025.em.json"
    arabic = em_export.site_filename("تنقيب أثري")
    assert arabic.endswith(".em.json") and not arabic.startswith(".")


def test_an_empty_site_refuses_with_a_reason(sample_db, tmp_path):
    # Review Focus 3
    with pytest.raises(em_export.EmExportError) as err:
        em_export.export_site(sample_db, "SITO_CHE_NON_ESISTE", str(tmp_path / "out"))
    assert "niente da esportare" in str(err.value)
    assert not list((tmp_path / "out").glob("*.em.json")) if (tmp_path / "out").exists() else True


def test_a_stale_library_refuses_with_a_user_message(monkeypatch, tmp_path):
    # Review Focus 5
    monkeypatch.setattr(em_export, "emjson_available", lambda: False)
    with pytest.raises(em_export.EmExportError) as err:
        em_export.export_site("sqlite:///nowhere.sqlite", "X", str(tmp_path))
    assert "aggiorna le dipendenze" in str(err.value)


def test_the_opener_reports_failure_instead_of_raising(tmp_path):
    # Review Focus 4: EMStudio not installed
    target = tmp_path / "x.em.json"
    target.write_text("{}", encoding="utf-8")

    class _Run:                                     # finto subprocess.run
        def __init__(self, code): self.code = code
        def __call__(self, *a, **k):
            class R: returncode = self.code
            return R()

    assert em_export.open_in_emstudio(str(target), runner=_Run(0)) is True
    assert em_export.open_in_emstudio(str(target), runner=_Run(1)) is False

    def esplode(*a, **k): raise OSError("no app")
    assert em_export.open_in_emstudio(str(target), runner=esplode) is False


def test_the_menu_offers_the_export_and_handles_a_missing_emstudio():
    src = (_ROOT / "pyarchinitPlugin.py").read_text(encoding="utf-8")
    assert "Esporta sito in em.json" in src
    assert "open_in_emstudio" in src and "EMStudio/releases" in src
    # a plugin reload must not duplicate the entry (deferred minor)
    import re
    unload = re.search(r"def unload\(self\):(.*?)\n    def ", src, re.S)
    assert unload and "actionEmExport" in unload.group(1)


def test_the_opener_never_claims_success_without_emstudio(monkeypatch, tmp_path):
    """Deferred minor (final review): on Windows os.startfile and on
    Linux xdg-open follow the .json association — Notepad or an editor
    opens, the opener says True, and the 'where to get EMStudio' dialog
    never shows. Without a findable EMStudio the opener must say False."""
    import platform
    target = tmp_path / "x.em.json"
    target.write_text("{}", encoding="utf-8")
    for system in ("Windows", "Linux"):
        monkeypatch.setattr(platform, "system", lambda s=system: s)
        monkeypatch.setattr(em_export, "_find_emstudio_executable",
                            lambda: None)
        assert em_export.open_in_emstudio(str(target)) is False


def test_the_opener_launches_a_found_emstudio(monkeypatch, tmp_path):
    import platform
    target = tmp_path / "x.em.json"
    target.write_text("{}", encoding="utf-8")
    fake_exe = tmp_path / "EMStudio.exe"
    fake_exe.write_text("")
    launched = []
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(em_export, "_find_emstudio_executable",
                        lambda: str(fake_exe))

    def fake_popen(cmd, **k):
        launched.append(cmd)

        class P:
            pass
        return P()

    import subprocess
    monkeypatch.setattr(subprocess, "Popen", fake_popen)
    assert em_export.open_in_emstudio(str(target)) is True
    assert launched and launched[0][0] == str(fake_exe)
    assert launched[0][-1] == str(target)


def test_two_sites_with_the_same_safe_name_get_two_files(tmp_path):
    """Deferred minor (final review): 'Scavo 1' and 'Scavo/1' both
    sanitize to Scavo_1.em.json — the second export silently overwrote
    the first site's file. Same site -> same file (idempotent re-export);
    DIFFERENT site behind the same safe name -> a distinct file."""
    import sqlite3
    db = tmp_path / "two.sqlite"
    conn = sqlite3.connect(db)
    conn.execute("""CREATE TABLE us_table (
        id_us INTEGER PRIMARY KEY AUTOINCREMENT,
        sito TEXT, area TEXT DEFAULT '1', us TEXT, unita_tipo TEXT,
        node_uuid TEXT, rapporti TEXT,
        periodo_iniziale TEXT, fase_iniziale TEXT,
        periodo_finale TEXT, fase_finale TEXT,
        d_stratigrafica TEXT, d_interpretativa TEXT,
        attivita TEXT, struttura TEXT, settore TEXT, ambient TEXT,
        saggio TEXT, quad_par TEXT, documentazione TEXT,
        other_locations TEXT)""")
    conn.execute("""CREATE TABLE periodizzazione_table (
        id_perfas INTEGER PRIMARY KEY AUTOINCREMENT,
        sito TEXT, periodo TEXT, fase TEXT,
        cron_iniziale INTEGER, cron_finale INTEGER,
        descrizione TEXT, datazione_estesa TEXT)""")
    conn.execute("""CREATE TABLE site_table (
        id_sito INTEGER PRIMARY KEY AUTOINCREMENT, sito TEXT,
        nazione TEXT, regione TEXT, provincia TEXT, comune TEXT)""")
    for i, sito in enumerate(("Scavo 1", "Scavo/1")):
        conn.execute(
            "INSERT INTO us_table (sito, us, unita_tipo, node_uuid, rapporti) "
            "VALUES (?, ?, 'US', ?, '[]')", (sito, str(i + 1), "uuid-%d" % i))
    conn.commit()
    conn.close()
    url = "sqlite:///%s" % db
    out = str(tmp_path / "out")

    path_a, *_ = em_export.export_site(url, "Scavo 1", out)
    path_a2, *_ = em_export.export_site(url, "Scavo 1", out)
    assert path_a2 == path_a, "re-exporting the SAME site must reuse its file"
    path_b, *_ = em_export.export_site(url, "Scavo/1", out)
    assert path_b != path_a, "a different site must never overwrite another's file"

    from s3dgraphy.importer.emjson_importer import import_emjson
    assert import_emjson(path_a)[0].graph_id == "Scavo 1"
    assert import_emjson(path_b)[0].graph_id == "Scavo/1"


def test_the_file_carries_only_the_sites_epochs(sample_db, tmp_path):
    """Scoperto da Enzo sul demo in EMStudio: 57 epoche in dieci lingue
    nel file di un sito solo (e 483 avvisi di sovrapposizione). Nel file
    devono viaggiare le epoche del sito, non quelle dei vicini."""
    path, nodes, edges, _ = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"))
    from s3dgraphy.importer.emjson_importer import import_emjson
    check, _w = import_emjson(path)
    epochs = [n for n in check.nodes if type(n).__name__ == "EpochNode"]
    foreign = [n.node_id for n in epochs
               if str(n.node_id).startswith("epoch::")
               and "Scavo archeologico" not in str(n.node_id)]
    assert foreign == [], foreign[:5]
    assert len(epochs) < 15, "%d epoche per un sito solo" % len(epochs)


def test_the_file_speaks_only_forward_edge_types(sample_db, tmp_path):
    """Avviso datamodel di EMStudio sul demo: «is_overlain_by … is not
    allowed towards a US». Nel file viaggiano solo i tipi diretti."""
    path, _n, _e, _w = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"))
    from s3dgraphy.importer.emjson_importer import import_emjson
    check, _ = import_emjson(path)
    INVERSE = {"is_overlain_by", "is_cut_by", "is_filled_by",
               "is_abutted_by", "is_leaned_on_by", "is_before"}
    bad = [e for e in check.edges
           if getattr(e, "edge_type", None) in INVERSE]
    assert bad == [], sorted({e.edge_type for e in bad})


def test_the_file_draws_virtual_units_as_virtual(sample_db, tmp_path):
    """Dal database al file: le unità virtuali del sito di esempio escono
    come virtuali, non come US col rettangolo bianco (segnalato da Enzo
    sulla matrice EMStudio del 2026-10-08).

    Il database di esempio porta le sigle **nuove** — USVs e USVn — da
    quando `2026_05_us_vocabulary_alignment` ci è passato sopra
    (11 ottobre 2026); le vecchie USVA/USVB le regge
    `LEGACY_UNITA_TIPO`, ed è il test qui sotto a dirlo.
    """
    import json

    path, _, _, _ = em_export.export_site(
        sample_db, "Scavo archeologico", str(tmp_path / "out"),
        per_saggio=False)
    # since s3dgraphy dev143 the code is read from the node (unit_row)
    from s3dgraphy.importer.emjson_importer import import_emjson
    from s3dgraphy.unit_row import is_row_born, row_code
    check, _w = import_emjson(path)
    by_tipo = {}
    for node in check.nodes:
        if is_row_born(node) and row_code(node):
            by_tipo.setdefault(row_code(node), set()).add(node.node_type)
    assert by_tipo.get("USVs") == {"USVs"}, by_tipo
    assert by_tipo.get("USVn") == {"USVn"}, by_tipo
    assert not {"USVA", "USVB", "USVC"} & set(by_tipo), by_tipo
    assert by_tipo.get("SF") == {"SF"}, by_tipo
    assert by_tipo.get("US") == {"US"}, by_tipo
    assert by_tipo.get("USM") == {"US"}, by_tipo      # US + genere muraria
    graph = json.loads(Path(path).read_text())["graphs"]["Scavo archeologico"]
    virtuali = [n for n in graph["nodes"] if n["node_type"] == "USVs"]
    assert virtuali and all(
        (n.get("data") or {}).get("symbol") != "white rectangle"
        for n in virtuali)


def test_our_own_installation_is_found_first(tmp_path, monkeypatch):
    """Quello che installiamo noi dentro la cartella dati deve valere
    quanto un EMStudio di sistema: altrimenti l'utente lo installa e il
    plugin continua a dire che non c'è."""
    from modules.s3dgraphy import em_studio_installer

    app = tmp_path / "tools" / "EMStudio" / "EMStudio.app"
    app.mkdir(parents=True)
    monkeypatch.setattr(em_studio_installer, "install_dir",
                        lambda: tmp_path / "tools" / "EMStudio")
    assert str(em_export._find_emstudio_executable()) == str(app)


def test_the_mac_opener_uses_our_bundle_by_path(tmp_path, monkeypatch):
    """Un'applicazione dentro la nostra cartella dati può non essere
    registrata in LaunchServices: «open -a EMStudio» per nome non la
    troverebbe, il percorso sì."""
    from modules.s3dgraphy import em_studio_installer

    app = tmp_path / "tools" / "EMStudio" / "EMStudio.app"
    app.mkdir(parents=True)
    monkeypatch.setattr(em_studio_installer, "install_dir",
                        lambda: tmp_path / "tools" / "EMStudio")
    monkeypatch.setattr("platform.system", lambda: "Darwin")
    visti = []

    class _Esito:
        returncode = 0

    def _run(cmd, **kwargs):
        visti.append(list(cmd))
        return _Esito()

    assert em_export.open_in_emstudio("/tmp/x.em.json", runner=_run) is True
    assert visti == [["open", "-a", str(app), "/tmp/x.em.json"]]


def test_on_macos_an_app_in_applications_is_found(monkeypatch, tmp_path):
    """Con EMStudio in `/Applications` la ricerca dell'eseguibile risponde.

    Non lo faceva: l'elenco dei posti dove cercare aveva Windows e Linux e
    non macOS, e dentro il bundle l'eseguibile si chiama
    `emstudio-desktop`, quindi nemmeno `shutil.which` lo trovava.

    Non è un guasto che l'utente vedeva — su macOS `open_in_emstudio` non
    interroga questa funzione, perché `open -a EMStudio` risolve per nome
    tramite LaunchServices — ma una funzione che si chiama «trova
    l'eseguibile» e dice di no mentre l'applicazione c'è è una trappola per
    il primo che la usi come «c'è?».

    Il test non guarda la macchina su cui gira: si finge che **solo** il
    percorso del bundle esista, se no su questo portatile troverebbe
    EMStudio vera e passerebbe senza provare niente.
    """
    import os
    import shutil as _sh

    atteso = "/Applications/EMStudio.app/Contents/MacOS/emstudio-desktop"
    monkeypatch.setattr(em_export, "_our_installation", lambda: None)
    monkeypatch.setattr(_sh, "which", lambda _n: None)
    monkeypatch.setattr(os.path, "isfile", lambda p: str(p) == atteso)

    assert em_export._find_emstudio_executable() == atteso


def test_without_emstudio_anywhere_the_search_says_none(monkeypatch):
    """E se non c'è da nessuna parte, dice None invece di indovinare."""
    import os
    import shutil as _sh

    monkeypatch.setattr(em_export, "_our_installation", lambda: None)
    monkeypatch.setattr(_sh, "which", lambda _n: None)
    monkeypatch.setattr(os.path, "isfile", lambda _p: False)

    assert em_export._find_emstudio_executable() is None
