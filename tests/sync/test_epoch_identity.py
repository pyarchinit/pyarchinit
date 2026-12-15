"""s3Dgraphy#49 (E.D., 15 Dec 2026): an epoch's id is its periodisation row's
``node_uuid`` (``epoch_<periodo>_<fase>`` only for a row without one). The
library's projector will name epochs that way; pyArchInit's way back must
then (1) still find periodo and fase — in the epoch's data, no longer in its
id — and (2) keep the id as the row's node_uuid. Here the room of tomorrow is
made from today's export by renaming each epoch to its row's node_uuid."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
for p in (str(_ROOT), str(_ROOT / "ext_libs")):
    if p not in sys.path:
        sys.path.insert(0, p)

SITE = "Scavo archeologico"
_SAMPLE = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
_EMPTY = _ROOT / "resources" / "dbfiles" / "pyarchinit.sqlite"


def _periods(db):
    con = sqlite3.connect(str(db))
    out = {(str(p), str(f)): u for p, f, u in con.execute(
        "SELECT periodo, fase, node_uuid FROM periodizzazione_table WHERE sito=?", (SITE,))}
    con.close()
    return out


def _room_of_tomorrow(tmp_path):
    """Today's export of the sample site, each epoch renamed to its row's
    node_uuid (edges too), as the projector will write it after #49."""
    pytest.importorskip("s3dgraphy")
    from modules.s3dgraphy.em_export import export_site
    folder = tmp_path / "pyarchinit_DB_folder"
    folder.mkdir()
    shutil.copy(_ROOT / "resources" / "dbfiles" / "config.cfg", folder / "config.cfg")
    os.environ["PYARCHINIT_HOME"] = str(tmp_path)
    src = folder / "A.sqlite"
    shutil.copy(_SAMPLE, src)
    path, *_ = export_site("sqlite:///%s" % src, SITE, str(tmp_path / "em"), per_saggio=False)  # as send_site
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    uuids = _periods(src)
    renamed = 0
    for section in doc["graphs"].values():
        names = {}
        for n in section["nodes"]:
            if n.get("node_type") == "EpochNode":
                key = (str(n["data"].get("periodo")), str(n["data"].get("fase")))
                if uuids.get(key):
                    names[n["id"]] = uuids[key]
                    n["id"] = uuids[key]
                    renamed += 1
        for e in section["edges"]:
            e["source"] = names.get(e["source"], e["source"])
            e["target"] = names.get(e["target"], e["target"])
    assert renamed == len(uuids) > 0
    return doc, uuids, folder


def test_an_epoch_named_by_uuid_comes_back_with_its_period_and_its_id(tmp_path):
    from modules.s3dgraphy.sync.graph_ingestor import GraphIngestor
    from modules.stratigraph.room_sync import room_graph
    doc, uuids, folder = _room_of_tomorrow(tmp_path)
    graph, _gid, _path = room_graph({"doc": doc}, str(tmp_path / "work"))
    empty = folder / "B.sqlite"
    shutil.copy(_EMPTY, empty)
    done = GraphIngestor().populate_list(graph, db_path="sqlite:///%s" % empty, sito=SITE,
                                         dry_run=False, create_missing_epochs=True)
    assert not done.errors, done.errors
    assert _periods(empty) == uuids                    # same periodo/fase, same node_uuid
    con = sqlite3.connect(str(empty))
    dated = con.execute("SELECT COUNT(*) FROM us_table WHERE sito=? AND periodo_iniziale "
                        "IS NOT NULL AND periodo_iniziale != ''", (SITE,)).fetchone()[0]
    con.close()
    assert dated > 0                                   # units still find their epochs


def test_a_period_made_before_learns_its_id_and_keeps_one_it_has(tmp_path):
    from modules.s3dgraphy.sync.graph_ingestor import GraphIngestor
    from modules.stratigraph.room_sync import room_graph
    doc, uuids, folder = _room_of_tomorrow(tmp_path)
    graph, _gid, _path = room_graph({"doc": doc}, str(tmp_path / "work"))
    target = folder / "C.sqlite"
    shutil.copy(_SAMPLE, target)
    con = sqlite3.connect(str(target))
    con.execute("UPDATE periodizzazione_table SET node_uuid=NULL WHERE sito=? AND periodo=1", (SITE,))
    con.execute("UPDATE periodizzazione_table SET node_uuid='mine' WHERE sito=? AND periodo=2 "
                "AND fase=1", (SITE,))
    con.commit()
    con.close()
    GraphIngestor().populate_list(graph, db_path="sqlite:///%s" % target, sito=SITE,
                                  dry_run=False, create_missing_epochs=True)
    after = _periods(target)
    assert {k: v for k, v in after.items() if k[0] == "1"} == {k: v for k, v in uuids.items() if k[0] == "1"}
    assert after[("2", "1")] == "mine"                 # never overwritten


def test_an_epoch_of_today_is_still_read(tmp_path):
    """Rooms sent before the library changes keep `epoch_<p>_<f>`."""
    from modules.s3dgraphy.sync import em_native_import as emn
    from types import SimpleNamespace
    assert emn.epoch_key(SimpleNamespace(node_id="epoch_3_2", attributes={}, data={})) == ("3", "2")
    assert emn.epoch_key(SimpleNamespace(node_id="019f-…", attributes={},
                                         data={"periodo": "3", "fase": "2"})) == ("3", "2")
    assert emn.epoch_key(SimpleNamespace(node_id="019f-…", attributes={}, data={})) is None
