"""The two forms of a room (29 Dec 2026, s3dgraphy dev252).

Since 5.34 a room gets a record's columns as nodes and edges, ``data`` only
what the mapping cannot say. A room filled before keeps the whole record in
``data``, and goes on in that form: comparing it in the new one showed 2748
edits nobody had made (51 units).
"""
from __future__ import annotations

import copy
import json
import shutil
import sqlite3
from pathlib import Path

import pytest

from modules.stratigraph import node_client as NC
from modules.stratigraph import room_records as RR
from modules.stratigraph import room_state as ST
from modules.stratigraph import room_sync as RS

FIXTURE_DB = Path(__file__).resolve().parent / "fixtures" / "mini_volterra.sqlite"


def _set(db, uuid_, **cells):
    con = sqlite3.connect(db)
    for col, v in cells.items():
        con.execute(f'UPDATE us_table SET "{col}" = ? WHERE node_uuid = ?', (v, uuid_))
    con.commit()
    con.close()


@pytest.fixture()
def site(tmp_path):
    from scripts.migrations._2026_05_node_uuid_backfill_lib import add_columns, backfill_uuids
    db = tmp_path / "s.sqlite"
    shutil.copy2(FIXTURE_DB, db)
    add_columns(db)
    backfill_uuids(db)
    con = sqlite3.connect(db)
    name = con.execute("SELECT sito FROM us_table GROUP BY sito ORDER BY COUNT(*) DESC").fetchone()[0]
    uuid_ = con.execute("SELECT node_uuid FROM us_table WHERE sito = ? AND unita_tipo = 'US' "
                        "ORDER BY id_us", (name,)).fetchone()[0]
    con.close()
    _set(db, uuid_, colore="Bruno", consistenza="Compatta", n_catalogo_interno="A1",
         criteri_distinzione="", d_stratigrafica="Strato", interpretazione="Crollo")
    return db, name, uuid_


def _compare(monkeypatch, tmp_path, db, name, doc):
    answer = {"doc": doc, "cursor": 1}
    monkeypatch.setattr(ST, "room_now", lambda *a, **k: (
        answer, {"doc": copy.deepcopy(doc), "cursor": 1}, "test"))
    return RS.contribution(f"sqlite:///{db}", name, node="http://n", room="r", token="t",
                           workdir=str(tmp_path / "cmp"))


def _room(tmp_path, db, name, in_data):
    _g, path = RS.local_graph(f"sqlite:///{db}", name, str(tmp_path / "room"), in_data=in_data)
    return json.loads(Path(path).read_text(encoding="utf-8"))


@pytest.mark.parametrize("in_data", [False, True])
def test_an_unchanged_site_has_nothing_to_send(site, tmp_path, monkeypatch, in_data):
    db, name, _u = site
    doc = _room(tmp_path, db, name, in_data)
    assert RR.keeps_records_in_data(doc) is in_data
    found = _compare(monkeypatch, tmp_path, db, name, doc)
    assert (found["new_nodes"], found["new_edges"], found["local_edits"], found["conflicts"],
            found["send_property_removals"]) == ([], 0, [], [], [])


@pytest.mark.parametrize("in_data", [False, True])
def test_each_cell_changed_here_is_one_edit(site, tmp_path, monkeypatch, in_data):
    db, name, u = site
    doc = _room(tmp_path, db, name, in_data)
    _set(db, u, colore="Verde", consistenza="", n_catalogo_interno="B2",
         criteri_distinzione="Colore")
    found = _compare(monkeypatch, tmp_path, db, name, doc)
    assert len(found["local_edits"]) == 4, found["local_edits"]
    assert found["conflicts"] == [] and found["new_nodes"] == []
    if in_data:
        assert found["send_property_removals"] == []
    else:                                    # an emptied cell: its property goes
        assert [r["op"] for r in found["send_property_removals"]] == ["remove_node"]
    at_risk = {e["field"]: (e["local"], e["room"]) for e in found["columns_at_risk"]}
    assert at_risk["data.colore"] == ("Verde", "Bruno")
    assert at_risk["data.consistenza"] == ("", "Compatta")


def test_a_cell_changed_on_both_sides_is_a_conflict(site, tmp_path, monkeypatch):
    db, name, u = site
    base = _room(tmp_path, db, name, False)
    room = copy.deepcopy(base)
    hit = 0
    for g in room["graphs"].values():
        for n in g["nodes"]:
            if n.get("node_type") == "property" and (n.get("data") or {}).get("value") == "Bruno":
                n["data"]["value"], hit = "Rosso", hit + 1
                if n.get("description") == "Bruno":
                    n["description"] = "Rosso"
    assert hit == 1
    _set(db, u, colore="Verde")
    monkeypatch.setattr(ST, "room_now", lambda *a, **k: (
        {"doc": room, "cursor": 2}, {"doc": base, "cursor": 1}, "test"))
    found = RS.contribution(f"sqlite:///{db}", name, node="http://n", room="r", token="t",
                            workdir=str(tmp_path / "cmp"))
    assert found["conflicts"] and all(c["room"] == "Rosso" for c in found["conflicts"])
    assert found["send_fields"] == []


def test_the_study_s_own_properties_never_become_records(site, tmp_path):
    """Its position and its date are nodes since dev253, not rows."""
    from modules.s3dgraphy.sync.em_native_import import row_nodes
    db, name, _u = site
    for in_data in (False, True):
        doc = _room(tmp_path, db, name, in_data)
        g = next(iter(doc["graphs"].values()))
        g["nodes"] += [{"id": "st", "node_type": "graph", "name": name, "data": {}},
                       {"id": "7f3a-position", "node_type": "property", "data": {},
                        "name": "absolute_position"}]
        g["edges"].append({"id": "x", "source": "st", "target": "7f3a-position",
                           "edge_type": "has_property"})
        path = tmp_path / "x.em.json"
        path.write_text(json.dumps(doc), encoding="utf-8")
        assert RR.drop_study_properties(str(path)) >= 1
        assert "absolute_position" not in path.read_text(encoding="utf-8")
        graph, _gid, _p = RS.room_graph({"doc": doc}, str(tmp_path), "y.em.json")
        assert "7f3a-position" not in row_nodes(graph, set(), lambda n: False)


def test_the_send_asks_the_room_its_form(monkeypatch):
    class Gone(Exception):
        status = 404

    def gone(*a):
        raise Gone()
    monkeypatch.setattr(RS, "fetch_document", gone)
    assert NC._room_keeps_records_in_data("n", "r", "t") is False       # a new room

    def broken(*a):
        raise OSError("no network")
    monkeypatch.setattr(RS, "fetch_document", broken)
    with pytest.raises(OSError):
        NC._room_keeps_records_in_data("n", "r", "t")


def test_a_file_written_before_the_slugs_keeps_its_graphs():
    from modules.s3dgraphy import em_export as EX
    old = {"Scavo|Saggio A": "a", "Altro": "x"}
    assert EX._with_current_ids(old, {"scavo|saggio_a": 1}) == {"scavo|saggio_a": "a", "Altro": "x"}
    assert EX._with_current_ids({"Scavo": "a"}, {"Scavo": 1}) == {"Scavo": "a"}


def test_two_sites_with_one_slug_do_not_share_a_file(tmp_path):
    from modules.s3dgraphy import em_export as EX
    path = tmp_path / "Scavo_1.em.json"
    path.write_text(json.dumps({"active_graph_id": "scavo_1|a", "graphs": {"scavo_1|a": {"nodes": [
        {"id": "g", "node_type": "graph", "name": "Scavo 1"}]}}}), encoding="utf-8")
    assert EX._claim_path(str(path), "Scavo 1") == str(path)
    assert EX._claim_path(str(path), "Scavo/1") != str(path)


def test_a_shared_document_keeps_its_id_whatever_the_order_of_the_rows():
    """PostgreSQL gives the rows back in another order after an UPDATE."""
    from s3dgraphy.graph import Graph
    from s3dgraphy.nodes.document_node import DocumentNode
    from modules.s3dgraphy.sync.graph_projector import _merge_checklist_documents
    left = []
    for units in (("u1", "u2"), ("u2", "u1")):
        g = Graph(graph_id="g")
        for u in units:
            g.add_node(DocumentNode(u + "_doc_fotografie", "Fotografie"))
        _merge_checklist_documents(g, by_answer=False)
        left.append([n.node_id for n in g.nodes if n.node_type == "document"])
    assert left == [["u1_doc_fotografie"]] * 2


@pytest.mark.parametrize("in_data", (False, True))
def test_an_entry_changed_on_one_unit_is_not_changed_on_the_others(site, tmp_path, monkeypatch, in_data):
    """«Tav. 77» on one unit went to every unit of the room that had the
    same entry: they shared a document named after that unit."""
    db, name, uuid_ = site
    con = sqlite3.connect(db)
    con.execute("UPDATE us_table SET documentazione = ? WHERE sito = ? AND unita_tipo = 'US'",
                (str([["Fotografie", "Si"], ["Sezioni", "Si"]]), name))
    con.commit()
    con.close()
    doc = _room(tmp_path, db, name, in_data)
    _set(db, uuid_, documentazione=str([["Fotografie", "Tav. 77"]]))
    found = _compare(monkeypatch, tmp_path, db, name, doc)
    if in_data:                          # the answer is in the record, as before 5.34
        assert [(o["node_id"], o["field"]) for o in found["send_fields"]] == [
            (uuid_, "data.documentazione")]
        assert not found["new_nodes"] and not found["send_removals"]
        return
    assert not found["send_fields"] and not found["conflicts"]
    assert found["new_nodes"] == ["Fotografie"] and found["new_edges"] == 1
    gone = [r["triple"] for r in found["send_removals"]]
    assert len(gone) == 2 and {t[0] for t in gone} == {uuid_}


def test_the_concept_waits_with_the_value_in_conflict(site, tmp_path, monkeypatch):
    """The word is in conflict: its concept is not sent alone."""
    db, name, uuid_ = site
    base = _room(tmp_path, db, name, False)
    for graph in base["graphs"].values():
        for node in graph["nodes"]:
            if node["id"] == uuid_ + "_Color":
                node["data"]["concept"] = {"concept_uri": "http://x/bruno", "label": "Bruno"}
    room = copy.deepcopy(base)
    for graph in room["graphs"].values():
        for node in graph["nodes"]:
            if node["id"] == uuid_ + "_Color":
                node["data"]["value"] = "Rosso"
    _set(db, uuid_, colore="Verde")
    monkeypatch.setattr(ST, "room_now", lambda *a, **k: (
        {"doc": room, "cursor": 2}, {"doc": base, "cursor": 1}, "test"))
    found = RS.contribution(f"sqlite:///{db}", name, node="http://n", room="r", token="t",
                            workdir=str(tmp_path / "cmp"))
    assert "data.value" in {c["field"] for c in found["conflicts"]}
    assert "data.concept" not in {op["field"] for op in found["send_fields"]}


def test_a_colleague_without_the_thesaurus_has_no_false_edits(site, tmp_path, monkeypatch):
    """s3dgraphy ties a word to its concept only where the vocabulary is
    installed: 154 edits nobody had made on the example site."""
    db, name, uuid_ = site
    doc = _room(tmp_path, db, name, False)
    for graph in doc["graphs"].values():
        for node in graph["nodes"]:
            if node["id"] == uuid_ + "_Color":
                node["data"]["concept"] = {"concept_uri": "http://x/bruno", "label": "Bruno"}
    found = _compare(monkeypatch, tmp_path, db, name, doc)
    assert (found["local_edits"], found["room_edits"], found["conflicts"]) == ([], [], [])
    _set(db, uuid_, colore="Verde")
    found = _compare(monkeypatch, tmp_path, db, name, doc)
    fields = {op["field"]: bool(op.get("remove")) for op in found["send_fields"]}
    assert fields.pop("data.concept") is True       # the old word's concept goes
    assert fields and len(found["local_edits"]) == 1


def test_a_reference_in_an_older_room_stays_on_its_unit(site, tmp_path):
    from modules.s3dgraphy.sync.graph_ingestor import hydrate_row_fields_from_data
    db, name, uuid_ = site
    con = sqlite3.connect(db)
    con.execute("UPDATE us_table SET documentazione = ? WHERE sito = ? AND unita_tipo = 'US'",
                (str([["Fotografie", "Si"]]), name))
    con.commit()
    con.close()
    doc = _room(tmp_path, db, name, True)
    for graph in doc["graphs"].values():
        for node in graph["nodes"]:
            if node["id"] == uuid_:
                node["data"]["documentazione"] = str([["Fotografie", "Tav. 77"]])
    graph, _gid, _path = RS.room_graph({"doc": doc}, str(tmp_path / "r"))
    hydrate_row_fields_from_data(graph)
    read = {n.node_id: n.attributes["documentazione"] for n in graph.nodes
            if (getattr(n, "attributes", None) or {}).get("documentazione")}
    assert len(read) > 1 and [u for u, v in read.items() if "77" in v] == [uuid_]


def test_the_older_column_does_not_fill_the_newer_one(site, tmp_path):
    from modules.s3dgraphy.sync.graph_ingestor import hydrate_row_fields_from_data
    db, name, uuid_ = site
    con = sqlite3.connect(db)
    have = {r[1] for r in con.execute("PRAGMA table_info(us_table)")}
    for col in {"organici", "componenti_organici"} - have:
        con.execute(f"ALTER TABLE us_table ADD COLUMN {col} TEXT")
    con.commit()
    con.close()
    _set(db, uuid_, organici="Carboni", componenti_organici="[]")
    doc = _room(tmp_path, db, name, False)
    graph, _gid, _path = RS.room_graph({"doc": doc}, str(tmp_path / "r"))
    hydrate_row_fields_from_data(graph)
    says = next(n.attributes for n in graph.nodes if n.node_id == uuid_)
    assert says["organici"] == "Carboni" and not says.get("componenti_organici")


@pytest.fixture()
def room_5335(tmp_path):
    """A room pyArchInit 5.33.5 made on a server, and the site it came from."""
    here = Path(__file__).resolve().parent / "fixtures"
    db = tmp_path / "a.sqlite"
    shutil.copy2(here / "room_5335.sqlite", db)
    return db, json.loads((here / "room_5335.json").read_text(encoding="utf-8"))


def test_a_room_made_by_5_33_5_is_recognised_and_has_no_false_differences(
        room_5335, tmp_path, monkeypatch):
    """It was taken for a new one: 2606 edits nobody had made, and 179 false
    records for the colleague who had not updated."""
    db, doc = room_5335
    assert RR.keeps_records_in_data(doc)
    found = _compare(monkeypatch, tmp_path, db, "TestSite", doc)
    assert (found["new_nodes"], found["new_edges"], found["local_edits"], found["conflicts"],
            found["send_removals"], found["send_property_removals"]) == ([], 0, [], [], [], [])


def test_a_room_made_by_5_33_5_gives_its_checklists_and_takes_an_edit(
        room_5335, tmp_path, monkeypatch):
    from modules.s3dgraphy.sync.graph_ingestor import hydrate_row_fields_from_data
    db, doc = room_5335
    graph, _gid, _path = RS.room_graph({"doc": doc}, str(tmp_path / "r"))
    hydrate_row_fields_from_data(graph)
    con = sqlite3.connect(db)
    written = {u: d or None for u, d in con.execute("SELECT node_uuid, documentazione FROM us_table")}
    con.close()
    says = {n.node_id: n.attributes.get("documentazione") for n in graph.nodes
            if n.node_id in written}
    assert says == written and any(says.values())
    unit = sorted(u for u, d in says.items() if d)[0]
    _set(db, unit, colore="Verde", documentazione=str([["Fotografie", "Tav. 77"]]))
    found = _compare(monkeypatch, tmp_path, db, "TestSite", doc)
    assert {(o["node_id"], o["field"]) for o in found["send_fields"]} == {
        (unit, "data.colore"), (unit, "data.documentazione")}
    assert not found["new_nodes"] and not found["new_edges"]
