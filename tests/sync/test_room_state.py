"""The base of a three-way compare, without a node.

Measured on the dev-stack (26 Nov 2026) with two computers on one room: a
field changed by B reached A as «changed in the room»; the same field changed
on both sides was a conflict; A's pull was refused until A sent its work; a
relation a colleague removed in the room was removed here without asking; a
relation removed here was sent, and reached the other computer.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

from modules.stratigraph import room_state as ST
from modules.stratigraph import room_sync as RS
from s3dgraphy import room_base as RB


def _doc(nodes, edges):
    return {"graphs": {"S": {"graph_id": "S", "nodes": nodes, "edges": edges}}}


def _unit(nid, us, **data):
    return {"id": nid, "node_type": "US", "name": f"1.US{us}", "description": "",
            "data": dict({"us": us, "node_uuid": nid}, **data)}


def _graph(tmp_path, doc, name):
    graph, _gid, _ = RS.room_graph({"doc": doc}, str(tmp_path), name)
    return graph


def _rel(a, b):
    return {"id": f"{a}_overlies_{b}", "source": a, "target": b, "edge_type": "overlies"}


def test_every_difference_gets_its_author(tmp_path):
    from s3dgraphy.em.write import _snapshot, diff
    base = _doc([_unit("u1", "1", colore="Bruno"), _unit("u2", "2", colore="Grigio"),
                 _unit("u3", "3", descrizione="Strato"), _unit("u4", "4")],
                [_rel("u1", "u2"), _rel("u3", "u4")])
    room = _doc([_unit("u1", "1", colore="Bruno"), _unit("u2", "2", colore="Rosso"),
                 _unit("u3", "3", descrizione="Rivista nella stanza"), _unit("u4", "4")],
                [_rel("u1", "u2")])                       # the room removed u3→u4
    local = _doc([_unit("u1", "1", colore="Giallo"), _unit("u2", "2", colore="Verde"),
                  _unit("u3", "3", descrizione="Strato"), _unit("u4", "4"), _unit("u5", "5")],
                 [_rel("u3", "u4"), _rel("u4", "u5")])  # removed u1→u2 here, added u4→u5
    B, R, L = (_graph(tmp_path, d, n) for d, n in ((base, "b.json"), (room, "r.json"), (local, "l.json")))
    tw = RS.three_way(diff(_snapshot(R), L), B, R, L)
    assert [op["field"] for op in tw["send_fields"]] == ["data.colore"]            # u1: here only
    assert [c["node_id"] for c in tw["conflicts"]] == ["u2"]                       # u2: both sides
    assert [(op["node_id"], op["field"]) for op in tw["room_fields"]] == [("u3", "data.descrizione")]
    assert [n["id"] for n in tw["send_nodes"]] == ["u5"]
    assert [(e["source"], e["target"]) for e in tw["send_edges"]] == [("u4", "u5")]
    assert tw["removed_in_room"] == 1                                              # u3→u4
    assert tw["removed_here"] == 1 and tw["send_removals"][0]["triple"] == ("u1", "overlies", "u2")


def test_what_the_pull_left_in_the_room_is_not_a_removal(tmp_path):
    from s3dgraphy.em.write import _snapshot, diff
    base = room = _doc([_unit("u1", "1"), _unit("con", "500")], [_rel("u1", "con")])
    local = _doc([_unit("u1", "1")], [])
    B, R, L = (_graph(tmp_path, d, n) for d, n in ((base, "b.json"), (room, "r.json"), (local, "l.json")))
    tw = RS.three_way(diff(_snapshot(R), L), B, R, L, frozenset({"con"}))
    assert tw["removed_here"] == 0 and tw["room_added"] == 1 and tw["send_removals"] == []   # the node takes its relation


def test_tombstones_are_not_read_as_live():
    doc = _doc([_unit("u1", "1"), dict(_unit("u2", "2"), attributes={"removed": {"ts": "x", "author": "a"}})],
               [_rel("u1", "u2"), dict(_rel("u2", "u1"))])
    from s3dgraphy.crdt import is_removed
    live = RS.live_document(doc)["graphs"]["S"]
    assert [n["id"] for n in live["nodes"]] == [n["id"] for n in doc["graphs"]["S"]["nodes"]
                                                 if not is_removed(n)]
    assert all(e["source"] in {n["id"] for n in live["nodes"]} for e in live["edges"])


def test_the_base_moves_by_what_was_sent_only():
    base = _doc([_unit("u1", "1", colore="Bruno")], [_rel("u1", "u1")])
    moved = ST.advance(base, "S", [
        {"op": "add_node", "id": "u9", "node": _unit("u9", "9")},
        {"op": "add_edge", "id": "e", "source": "u1", "target": "u9", "edge_type": "overlies"},
        {"op": "update_field", "node_id": "u1", "field": "data.colore", "value": "Giallo"},
        {"op": "remove_edge", "id": "u1_overlies_u1"}])
    sec = RS.live_document(moved)["graphs"]["S"]         # a removal is a tombstone
    assert [n["id"] for n in sec["nodes"]] == ["u1", "u9"]
    assert sec["nodes"][0]["data"]["colore"] == "Giallo"
    assert [(e["source"], e["target"]) for e in sec["edges"]] == [("u1", "u9")]
    assert base["graphs"]["S"]["nodes"][0]["data"]["colore"] == "Bruno"         # a copy


def test_the_room_is_read_from_the_cursor_and_again_whole_when_refused(tmp_path, monkeypatch):
    url = f"sqlite:///{tmp_path / 'x.sqlite'}"
    ST.save(url, "S", "https://n/em", "r", _doc([_unit("u1", "1", colore="Bruno")], []),
            "c:1", how="pull", home=str(tmp_path))
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    feed = {"granted": True, "cursor": "c:2", "reason": None, "operations": [
        {"graph_id": "S", "op": {"op": "update_field", "node_id": "u1", "field": "data.colore",
                                 "value": "Rosso", "ts": "2026-11-26T10:00:00.000Z",
                                 "author": "0000-0000-0000-0000"}}]}
    monkeypatch.setattr(ST.RB, "ops_after", lambda *a, **k: feed)
    answer, base, how = ST.room_now(url, "S", node="https://n/em", room="r", token="t")
    assert how == {"read": "incremental", "operations": 1, "applied": 1, "refused": 0,
                   "no_section": 0} and answer["cursor"] == "c:2"
    assert answer["doc"]["graphs"]["S"]["nodes"][0]["data"]["colore"] == "Rosso"
    assert base["doc"]["graphs"]["S"]["nodes"][0]["data"]["colore"] == "Bruno"   # the base stays
    monkeypatch.setattr(ST.RB, "ops_after", lambda *a, **k: {"granted": False, "reason": "unknown_cursor",
                                                          "operations": [], "cursor": None})
    monkeypatch.setattr(ST.RB, "fetch_document", lambda *a, **k: {"doc": {"graphs": {}}, "cursor": "c:9"})
    answer, _b, how = ST.room_now(url, "S", node="https://n/em", room="r", token="t")
    assert how == {"read": "full", "reason": "unknown_cursor"} and answer["cursor"] == "c:9"


def test_the_base_folder_never_carries_the_password(tmp_path):
    d = ST.state_dir("postgresql://postgres:segreta@localhost:5433/db", "S", "n", "r", str(tmp_path))
    ST.save("postgresql://postgres:segreta@localhost:5433/db", "S", "n", "r", _doc([], []), None,
            how="pull", home=str(tmp_path))
    assert "segreta" not in d and "segreta" not in open(f"{d}/state.json").read()


def test_a_relation_the_pull_could_not_reproduce_is_not_a_removal(tmp_path):
    from s3dgraphy.em.write import _snapshot, diff
    base = room = _doc([_unit("u1", "1"), _unit("u2", "2")], [_rel("u1", "u2")])
    local = _doc([_unit("u1", "1"), _unit("u2", "2")], [])
    B, R, L = (_graph(tmp_path, d, n) for d, n in ((base, "b.json"), (room, "r.json"), (local, "l.json")))
    tw = RS.three_way(diff(_snapshot(R), L), B, R, L, frozenset({"u1|overlies|u2"}))
    assert tw["removed_here"] == 0 and tw["send_removals"] == []


def test_a_base_for_a_site_the_database_no_longer_holds_is_dropped(tmp_path, monkeypatch):
    import sqlite3
    db = tmp_path / "x.sqlite"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE us_table (id_us INTEGER PRIMARY KEY, sito TEXT, us TEXT)")
    con.commit(); con.close()
    url = f"sqlite:///{db}"
    ST.save(url, "S", "https://n/em", "r", _doc([], []), "c:1", how="pull", home=str(tmp_path))
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    monkeypatch.setattr(ST.RB, "fetch_document", lambda *a, **k: {"doc": {"graphs": {}}, "cursor": "c:9"})
    answer, base, how = ST.room_now(url, "S", node="https://n/em", room="r", token="t")
    assert base is None and how == {"read": "full", "reason": "no_base"}
    assert ST.load(url, "S", "https://n/em", "r", str(tmp_path)) is None


def test_derived_fields_are_never_an_edit():
    from s3dgraphy.contract import Delta
    delta = Delta(nodes=[], edges=[])
    for f in ("data.order_layer", "data.cont_per", "data.datazione"):
        delta.update_field("u5", f, "x")
    delta.update_field("u5", "data.colore", "Giallo")
    delta.update_field("u5", "data.rapporti2", "[]")          # retired 8 May 2026: never an edit
    out = RS._without_noise(delta, set())
    assert [op["field"] for op in out.ops] == ["data.colore"]


def test_relations_added_here_survive_a_pull(tmp_path):
    import sqlite3
    db = tmp_path / "s.sqlite"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE us_table (sito TEXT, area TEXT, us TEXT, node_uuid TEXT, rapporti TEXT)")
    con.execute("INSERT INTO us_table VALUES ('S', '1', '5', 'u5', ?)",
                (str([["Copre", "6", "1", "S"], ["Copre", "7", "1", "S"]]),))
    con.commit()
    base = SimpleNamespace(nodes=[SimpleNamespace(node_id="u5", data={
        "node_uuid": "u5", "area": "1", "rapporti": str([["Copre", "6", "", ""]])})])
    url = f"sqlite:///{db}"
    kept = RS._local_relation_entries(url, "S", base)
    assert kept == {"u5": [["Copre", "7", "1", "S"]]}         # «Copre 6» was in the base
    # the pull writes the room's relations (someone added «Taglia 9»)
    con.execute("UPDATE us_table SET rapporti = ? WHERE node_uuid = 'u5'",
                (str([["Copre", "6", "1", "S"], ["Taglia", "9", "1", "S"]]),))
    con.commit()
    assert RS._put_back_relations(url, "S", kept) == 1
    after = con.execute("SELECT rapporti FROM us_table WHERE node_uuid = 'u5'").fetchone()[0]
    assert RS._pairs(after, "1", "S") == {("Copre", "6", "1", "S"), ("Taglia", "9", "1", "S"),
                                          ("Copre", "7", "1", "S")}
    assert RS._put_back_relations(url, "S", kept) == 0                    # idempotent


def test_a_replaced_value_is_logged_and_restored(tmp_path, monkeypatch):
    import sqlite3
    db = tmp_path / "s.sqlite"
    con = sqlite3.connect(db)
    con.execute("CREATE TABLE us_table (sito TEXT, node_uuid TEXT, colore TEXT, d_stratigrafica TEXT)")
    con.execute("INSERT INTO us_table VALUES ('S', 'u5', 'Rosso', 'Strato')")
    con.commit()
    url = f"sqlite:///{db}"
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    ST.log_overwritten(url, "S", "n", "r", [
        {"node_uuid": "u5", "name": "1.US5", "field": "data.colore", "local": "Giallo", "room": "Rosso"},
        {"node_uuid": "u5", "name": "1.US5", "field": "description", "local": "Strato rivisto", "room": "Strato"},
        {"node_uuid": "u5", "name": "1.US5", "field": "name", "local": "x", "room": "y"}])
    assert len(ST.overwritten(url, "S", "n", "r")) == 3
    done = ST.restore_overwritten(url, "S", "n", "r")
    assert done == {"restored": 2, "skipped": ["1.US5 · name"]}
    assert con.execute("SELECT colore, d_stratigrafica FROM us_table").fetchone() == ("Giallo", "Strato rivisto")
    assert ST.overwritten(url, "S", "n", "r") == []                       # done once


def test_a_sent_edit_moves_the_base_even_when_the_room_field_has_a_clock():
    """5.27.1: the base is moved by s3dgraphy.room_base, with apply_op. pyArchInit
    sends edits unstamped (the node stamps them); for the base each takes the
    field's clock + 1 ms, else a field a colleague had edited in the room would
    refuse it as stale and the edit would come back as «to send»."""
    unit = _unit("u1", "1", colore="Bruno")
    unit["data"]["field_clocks"] = {"data.colore": {"ts": "2026-12-15T10:00:00.000Z", "by": "0000-X"}}
    base = _doc([unit], [])
    moved = ST.advance(base, "S", [{"op": "update_field", "node_id": "u1",
                                    "field": "data.colore", "value": "Giallo"}], author="0000-ME")
    assert moved["graphs"]["S"]["nodes"][0]["data"]["colore"] == "Giallo"
    # the node's own stamp, replayed by the feed, and a colleague's later edit land on top
    feed = [{"graph_id": "S", "op": {"op": "update_field", "node_id": "u1", "field": "data.colore",
                                     "value": "Giallo", "ts": "2026-12-15T11:00:00.000Z",
                                     "author": "0000-ME"}},
            {"graph_id": "S", "op": {"op": "update_field", "node_id": "u1", "field": "data.colore",
                                     "value": "Rosso", "ts": "2026-12-15T12:00:00.000Z",
                                     "author": "0000-Y"}}]
    doc, counts = RB.apply_feed(moved, feed)
    assert doc["graphs"]["S"]["nodes"][0]["data"]["colore"] == "Rosso" and counts["applied"] == 2


def test_bases_saved_before_the_library_are_still_found(tmp_path):
    import hashlib
    import os
    url = f"sqlite:///{tmp_path / 'x.sqlite'}"
    key = "|".join(("sqlite:" + os.path.abspath(str(tmp_path / "x.sqlite")), "S", "https://n/em", "r"))
    old = os.path.join(str(tmp_path), "stratigraph_rooms", hashlib.sha1(key.encode()).hexdigest()[:16])
    assert ST.state_dir(url, "S", "https://n/em/", "r", str(tmp_path)) == old
