"""The record's UUIDs travel with it (STRATIGRAPH_INTEGRATION.md §3.6,
verified 15 Dec 2026).

- the DB↔DB sync (``modules/db/database_sync.py``) skipped the «cantiere»
  sheets (not in its table list) and ``tomba_table`` (no declared primary key
  in the shipped SQLite files), so their records — UUIDs included — never
  reached the other database;
- the CIDOC-CRM / GraphML / JSON exports of the US sheet carried no UUID; the
  JSON-LD one did not even write (``P3_has_note`` was a string and got
  ``.append``), and the Turtle one wrote IRIs with spaces.
(The migration, ``db_migrator``, is in tests/migrations/test_db_migrator.py.)
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

_SAMPLE = _ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
_EMPTY = _ROOT / "resources" / "dbfiles" / "pyarchinit.sqlite"


# ── DB ↔ DB sync ─────────────────────────────────────────────────────────────

def test_the_sync_lists_every_sheet_with_a_uuid():
    from modules.db import database_sync as ds
    con = sqlite3.connect(str(_EMPTY))
    with_uuid = set()
    for (table,) in con.execute("select name from sqlite_master where type='table' "
                                "and sql not like '%VIRTUAL%'").fetchall():
        try:
            cols = [r[1] for r in con.execute("pragma table_info('%s')" % table)]
        except sqlite3.OperationalError:
            continue
        if "entity_uuid" in cols:
            with_uuid.add(table)
    con.close()
    assert with_uuid and not (with_uuid - set(ds.ALL_TABLES))


def test_a_table_without_a_declared_key_is_keyed_by_its_id_column(tmp_path):
    from modules.db.database_sync import SQLiteAdapter
    db = tmp_path / "x.sqlite"
    shutil.copy(_EMPTY, db)
    assert SQLiteAdapter(str(db)).get_primary_key("tomba_table") == "id_tomba"
    assert SQLiteAdapter(str(db)).get_primary_key("us_table") == "id_us"


@pytest.mark.parametrize("operation", ["upload", "differential_upload"])
def test_the_sync_keeps_every_uuid(tmp_path, operation):
    pytest.importorskip("qgis.PyQt.QtCore")
    from modules.db.database_sync import SyncConfig, SyncWorker
    local, remote = tmp_path / "L.sqlite", tmp_path / "R.sqlite"
    shutil.copy(_SAMPLE, local)
    shutil.copy(_EMPTY, remote)
    cfg = SyncConfig(local_db_type="sqlite", local_db_path=str(local),
                     remote_db_type="sqlite", remote_db_path=str(remote))
    SyncWorker(operation, cfg).run()

    def uuids(path, table):
        con = sqlite3.connect(str(path))
        out = {u for (u,) in con.execute(
            "select entity_uuid from %s where entity_uuid is not null and entity_uuid != ''" % table)}
        con.close()
        return out

    for table in ("us_table", "tomba_table", "personale_table", "budget_table", "media_table"):
        before = uuids(local, table)
        assert before and before <= uuids(remote, table), table


# ── CIDOC-CRM exports ────────────────────────────────────────────────────────

_GRAPH = {
    "graph_id": "g", "name": "Scavo archeologico",
    "nodes": [
        {"node_id": "Scavo archeologico_1_1", "name": "US 1", "us": 1, "sito": "Scavo archeologico",
         "area": "1", "description": 'Strato "grigio"\nsciolto', "d_interpretativa": "Crollo",
         "entity_uuid": "edb021af-6d88-4f46-a71f-10f2dc0782cb", "node_type": "stratigraphic_unit"},
        {"node_id": "Scavo archeologico_1_2", "name": "US 2", "us": 2, "sito": "Scavo archeologico",
         "area": "1", "description": "Taglio", "node_type": "stratigraphic_unit"},
    ],
    "edges": [{"edge_id": "e1", "edge_source": "Scavo archeologico_1_1",
               "edge_target": "Scavo archeologico_1_2", "edge_type": "covers"}],
}


def test_the_jsonld_export_writes_and_names_units_by_uuid(tmp_path):
    from modules.s3dgraphy.cidoc_crm_mapper import CIDOCCRMMapper
    out = tmp_path / "x.jsonld"
    assert CIDOCCRMMapper().export_to_cidoc_jsonld(_GRAPH, str(out))   # used to fail
    doc = json.loads(out.read_text(encoding="utf-8"))
    ids = [e["@id"] for e in doc["@graph"]]
    assert "urn:uuid:edb021af-6d88-4f46-a71f-10f2dc0782cb" in ids
    assert "http://pyarchinit.org/ontology/unit/Scavo%20archeologico_1_2" in ids   # no uuid: the old id, encoded
    unit = next(e for e in doc["@graph"] if e["@id"].startswith("urn:uuid:"))
    kinds = {i["crm:P2_has_type"]: i["crm:P190_has_symbolic_content"] for i in unit["crm:P1_is_identified_by"]}
    assert kinds["UUID"] == "edb021af-6d88-4f46-a71f-10f2dc0782cb"
    edge = next(e for e in doc["@graph"] if "relationship/" in e["@id"])
    assert edge["crm:P14_carried_out_by"] == {"@id": "urn:uuid:edb021af-6d88-4f46-a71f-10f2dc0782cb"}


def test_the_turtle_export_has_full_iris_and_escaped_literals(tmp_path):
    from modules.s3dgraphy.cidoc_crm_mapper import CIDOCCRMMapper
    out = tmp_path / "x.ttl"
    assert CIDOCCRMMapper().export_to_rdf_turtle(_GRAPH, str(out))
    text = out.read_text(encoding="utf-8")
    assert "<urn:uuid:edb021af-6d88-4f46-a71f-10f2dc0782cb> a crm:" in text
    assert "pyarchinit:unit/Scavo archeologico" not in text                 # no space in an IRI
    assert '"Strato \\"grigio\\"\\nsciolto"' in text
    assert ("<urn:uuid:edb021af-6d88-4f46-a71f-10f2dc0782cb> crm:P132_spatiotemporally_overlaps_with "
            "<http://pyarchinit.org/ontology/unit/Scavo%20archeologico_1_2> .") in text
    try:
        import rdflib
    except ImportError:
        return
    graph = rdflib.Graph()
    graph.parse(str(out), format="turtle")
    assert len(graph) > 5


def test_the_phased_matrix_says_who_each_unit_is(tmp_path):
    integration_mod = pytest.importorskip("modules.s3dgraphy.s3dgraphy_integration")
    if not integration_mod.S3DGRAPHY_AVAILABLE:
        pytest.skip("s3dgraphy not importable")
    integ = integration_mod.S3DGraphyIntegration(None)
    integ.create_stratigraphic_graph("Scavo archeologico")
    for us, uid in ((1, "edb021af-6d88-4f46-a71f-10f2dc0782cb"), (2, "")):
        integ.add_stratigraphic_unit({"sito": "Scavo archeologico", "area": "1", "us": us,
                                      "unita_tipo": "US", "entity_uuid": uid})
    integ.add_stratigraphic_relationship("Scavo archeologico_1_1", "Scavo archeologico_1_2", "covers")
    out = tmp_path / "phased.json"
    assert integ.export_phased_matrix(str(out))
    units = json.loads(out.read_text(encoding="utf-8"))["units"]
    assert units["Scavo archeologico_1_1"] == {"us": "1", "name": "US 1",
                                               "entity_uuid": "edb021af-6d88-4f46-a71f-10f2dc0782cb"}
    assert units["Scavo archeologico_1_2"]["entity_uuid"] == ""
