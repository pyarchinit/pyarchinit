"""The room's answer record by record, and the offline fallback (15 Dec 2026,
the last two open rows of Phase 3 in STRATIGRAPH_INTEGRATION.md §3.5, §3.7).

* A refusal becomes a row with its record, what and why; «the room already had
  it» is counted, not listed.
* The base moves by what the room TOOK (before: any refusal kept it still).
* An ``update_field`` refusal has no id: placed by the node its reason names;
  when it names none, no field edit goes into the base.
* The node's conflicts (whose value was replaced) are kept — s3dgraphy's
  send_ops drops them.
* No network keeps the session and marks the room; the access refused drops
  the session; a later exchange that works clears the mark.
"""
from __future__ import annotations

import http.server
import json
import string
import threading
from types import SimpleNamespace

import pytest

from modules.stratigraph import node_client as NC
from modules.stratigraph import room_outcome as RO
from modules.stratigraph import room_state as RS_state

NAMES = {"u1": "US 1", "u2": "US 2", "u3": "US 3"}


def _ops():
    return [{"op": "add_node", "id": "u3", "node": {"id": "u3", "name": "US 3"}},
            {"op": "add_edge", "id": "e13", "source": "u1", "target": "u3", "edge_type": "is_after"},
            {"op": "update_field", "node_id": "u1", "field": "data.d_stratigrafica", "value": "x"},
            {"op": "update_field", "node_id": "u2", "field": "data.colore", "value": "rosso"},
            {"op": "remove_edge", "id": "e12"}]


def test_refusals_become_rows_and_the_rest_moves_the_base():
    ops = _ops()
    refused = [{"op": "add_edge", "id": "e13", "reason": "edge type 'is_after' not allowed between US and US"},
               {"op": "update_field", "id": None, "reason": "node 'u2' is not here"},
               {"op": "remove_edge", "id": "e12", "reason": "idempotent"}]
    told = RO.outcome(ops, refused, names=NAMES, triples={"e12": ("u1", "is_after", "u2")})
    rows = {(r["record"], r["what"]): r for r in told["rows"]}
    assert rows[("US 1", "relation")]["reason_key"] == "model"
    assert rows[("US 1", "relation")]["relation"] == "is_after US 3"
    assert rows[("US 2", "field")]["field"] == "colore"
    assert rows[("US 2", "field")]["reason_key"] == "gone"
    assert told["harmless"] == 1 and told["refused"] == 2 and told["unplaced"] == 0
    kept = [(o["op"], o.get("id") or o.get("node_id")) for o in told["accepted"]]
    assert kept == [("add_node", "u3"), ("update_field", "u1"), ("remove_edge", "e12")]


def test_a_field_refusal_without_a_record_keeps_every_field_edit_out_of_the_base():
    told = RO.outcome(_ops(), [{"op": "update_field", "id": None, "reason": "something new"}],
                      names=NAMES)
    assert told["unplaced"] == 1
    assert told["rows"][0]["field"] == "" and told["rows"][0]["reason_key"] == "other"
    assert [o["op"] for o in told["accepted"]] == ["add_node", "add_edge", "remove_edge"]


def test_conflicts_say_whose_value_was_replaced_and_not_ones_own():
    conflicts = [
        {"op": "update_field", "id": None, "applied": True, "node_id": "u1",
         "field": "data.d_stratigrafica", "reason": "newer",
         "winner": {"by": "0000-ME", "at": "2026-12-15T10:00:00Z"},
         "loser": {"by": "0000-COLLEAGUE", "at": "2026-12-14T09:30:00Z"}, "loser_value": "old"},
        {"op": "update_field", "id": None, "applied": True, "node_id": "u2", "field": "data.colore",
         "winner": {"by": "0000-ME"}, "loser": {"by": "0000-ME", "at": "2026-12-14T08:00:00Z"},
         "loser_value": "blu"}]
    told = RO.outcome(_ops(), [], conflicts, names=NAMES, me=["0000-ME"])
    assert len(told["rows"]) == 1
    row = told["rows"][0]
    assert (row["record"], row["result"], row["who"], row["value"]) == (
        "US 1", "replaced", "0000-COLLEAGUE", "old")
    assert len(told["accepted"]) == 5


def test_a_field_the_room_kept_is_one_row_not_two():
    conflicts = [{"op": "update_field", "applied": False, "node_id": "u2", "field": "data.colore",
                  "winner": {"by": "0000-COLLEAGUE", "at": "2026-12-16T00:00:00Z"},
                  "loser": {"by": "0000-ME", "at": "2026-12-15T00:00:00Z"}, "loser_value": "rosso"}]
    told = RO.outcome(_ops(), [{"op": "update_field", "id": None, "reason": "stale"}], conflicts,
                      names=NAMES)
    assert [r["result"] for r in told["rows"]] == ["kept_room"]
    assert told["unplaced"] == 0
    assert ("update_field", "u2") not in [(o["op"], o.get("node_id")) for o in told["accepted"]]


def test_a_refusal_that_names_only_the_field_is_placed_when_one_edit_has_it():
    """The node's own sentence, measured on the dev-stack (15 Dec 2026)."""
    ops = _ops() + [{"op": "update_field", "node_id": "u2", "field": "data.lang", "value": "italiano"}]
    reason = ("data.lang 'italiano' is not a language tag (BCP 47: 'it', 'en-GB', 'und'): "
              "nothing was written")
    told = RO.outcome(ops, [{"op": "update_field", "id": None, "reason": reason}], names=NAMES)
    assert told["unplaced"] == 0
    assert [(r["record"], r["field"], r["reason_key"]) for r in told["rows"]] == [("US 2", "lang", "lang")]
    assert len(told["accepted"]) == 5                      # the other field edits go in


def test_a_tie_with_oneself_is_not_a_conflict():
    me = {"by": "0000-0002-1825-0097", "at": "2026-12-15T12:08:54Z"}
    told = RO.outcome(_ops(), [], [{"op": "update_field", "applied": True, "node_id": "u1",
                                    "field": "data.description", "reason": "tie-explicit",
                                    "winner": dict(me, side="op"), "loser": dict(me, side="state"),
                                    "loser_value": "a"}], names=NAMES)
    assert told["rows"] == []


def test_reason_families():
    assert RO.reason_key("idempotent") == "harmless"
    assert RO.reason_key("stale") == "stale"
    assert RO.reason_key("node 'x' is not here") == "gone"
    assert RO.reason_key("'foo' is not an addressable field") == "field"
    assert RO.reason_key("'italiano' is not a language tag") == "lang"
    assert RO.reason_key("whatever", 403) == "permission"
    assert RO.reason_key("boh") == "other"


def test_names_from_the_exported_em_json(tmp_path):
    path = tmp_path / "x.em.json"
    path.write_text(json.dumps({"graphs": {"g": {"nodes": [{"id": "a", "name": "US 5"}, {"id": "b"}]}}}))
    assert RO.names_from_em_json(str(path)) == {"a": "US 5", "b": "b"}
    assert RO.names_from_em_json(str(tmp_path / "missing")) == {}


# ── a fake node for POST /ops ────────────────────────────────────────────────

class _OpsNode:
    def __init__(self, answer):
        self.answer, self.batches = answer, []
        fake = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):  # noqa: N802
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                fake.batches.append(body)
                data = json.dumps(fake.answer).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)

        self.server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def test_push_moves_the_base_by_what_the_room_took(tmp_path, monkeypatch):
    from modules.stratigraph import room_sync as RSY
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    node = _OpsNode({"applied": 1, "refused": [
        {"op": "add_edge", "id": "e13", "reason": "node 'u3' is not here"}], "conflicts": []})
    try:
        base = {"graphs": {"g": {"nodes": [{"id": "u1", "name": "US 1", "data": {}}], "edges": []}}}
        delta = SimpleNamespace(nodes=[{"id": "u3", "name": "US 3", "node_type": "US"}],
                                edges=[{"id": "e13", "source": "u1", "target": "u3",
                                        "edge_type": "is_after"}])
        url = "sqlite:///" + str(tmp_path / "site.sqlite")
        found = {"delta": delta, "graph_id": "g", "base": True, "base_doc": base,
                 "base_cursor": "e1:4", "connection_url": url, "site": "S", "names": NAMES,
                 "send_fields": [], "send_removals": [], "not_here": []}
        sent = RSY.push_new(found, node=node.url, room="r1", token="T")
    finally:
        node.close()
    assert node.batches[0]["graph_id"] == "g" and len(node.batches[0]["ops"]) == 2
    assert [r["record"] for r in sent["rows"]] == ["US 1"]
    assert len(sent["refused"]) == 1 and sent["base_saved"]
    saved = RS_state.load(url, "S", node.url, "r1")
    section = saved["doc"]["graphs"]["g"]
    assert {n["id"] for n in section["nodes"]} == {"u1", "u3"}       # the node the room took
    assert section["edges"] == []                                     # not the refused relation
    assert saved["cursor"] == "e1:4"


# ── offline fallback ─────────────────────────────────────────────────────────

def test_error_kinds():
    import urllib.error
    from s3dgraphy.room_import.errors import RoomError
    assert NC.error_kind(NC.NodeError("x", kind=NC.OFFLINE)) == NC.OFFLINE
    assert NC.error_kind(RoomError("could not reach the node: timed out")) == NC.OFFLINE
    assert NC.error_kind(RoomError("the node did not accept the access (401)", status=401)) == NC.SIGNED_OUT
    assert NC.error_kind(RoomError("the node refused (409)", status=409)) == NC.REFUSED
    assert NC.error_kind(urllib.error.URLError("no route")) == NC.OFFLINE
    assert NC.error_kind(TimeoutError()) == NC.OFFLINE
    assert NC.error_kind(ValueError("bug")) == NC.ERROR


def _dead_port():
    import socket
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def test_a_renewal_without_network_keeps_the_session():
    class Clock:
        t = 0.0

        def __call__(self):
            return self.t
    config = {"token_endpoint": f"http://127.0.0.1:{_dead_port()}/token"}
    session = NC.NodeSession("http://node", {"access_token": "AT", "refresh_token": "RT",
                                             "expires_in": 10}, config=config, client_id="c",
                             clock=Clock())
    with pytest.raises(NC.NodeError) as err:
        session.access_token()
    assert err.value.kind == NC.OFFLINE and not session.ended


def test_a_refused_renewal_ends_the_session():
    session = NC.NodeSession("http://node", {"access_token": "AT", "expires_in": 1},
                             config={"token_endpoint": "x"}, client_id="c")
    with pytest.raises(NC.NodeError) as err:
        session.access_token()
    assert err.value.kind == NC.SIGNED_OUT and session.ended


def test_pending_marks(tmp_path):
    url = "postgresql://enzo:SECRET@localhost:5433/scavo"
    first = RS_state.mark_pending(url, "Sito", "https://node", "r1", action="push",
                                  kind="offline", home=str(tmp_path))
    again = RS_state.mark_pending(url, "Sito", "https://node", "r1", action="compare",
                                  kind="offline", home=str(tmp_path))
    assert again["since"] == first["since"] and again["action"] == "compare"
    RS_state.mark_pending("sqlite:////x.sqlite", "B", "https://node", "r2", action="pull",
                          kind="signed_out", home=str(tmp_path))
    listed = RS_state.pending(home=str(tmp_path))
    assert [m["room"] for m in listed] == ["r1", "r2"]
    assert "SECRET" not in json.dumps(listed)
    RS_state.clear_pending(url, "Sito", "https://node", "r1", home=str(tmp_path))
    assert [m["room"] for m in RS_state.pending(home=str(tmp_path))] == ["r2"]


def test_the_window_keeps_the_work_and_marks_the_room(tmp_path, monkeypatch):
    import importlib
    import pathlib
    import sys
    root = pathlib.Path(__file__).resolve().parents[2]
    if str(root.parent) not in sys.path:
        sys.path.insert(0, str(root.parent))
    try:     # the window imports «..modules»: it lives in the plugin package
        importlib.import_module(root.name)
        StratiGraphRoomDialog = importlib.import_module(   # noqa: N806
            root.name + ".gui.stratigraph_room_dialog").StratiGraphRoomDialog
    except Exception as e:  # noqa: BLE001
        pytest.skip("room window not importable: %s" % e)
    monkeypatch.setenv("PYARCHINIT_HOME", str(tmp_path))
    url = "sqlite:///" + str(tmp_path / "s.sqlite")
    dlg = StratiGraphRoomDialog(url, ["Sito"])
    dlg.session = object()
    dlg._failed("unreachable", NC.OFFLINE, "push")
    assert dlg.session is not None                       # kept: the network may come back
    assert [m["kind"] for m in RS_state.pending()] == ["offline"]
    dlg._failed("401", NC.SIGNED_OUT, "compare")
    assert dlg.session is None and not dlg.btn_compare.isEnabled()
    assert [m["kind"] for m in RS_state.pending()] == ["signed_out"]
    dlg._pending(clear=True)
    assert RS_state.pending() == []
    dlg.deleteLater()


# ── words ────────────────────────────────────────────────────────────────────

def test_every_outcome_text_in_eleven_languages_with_the_same_placeholders():
    from gui import stratigraph_outcome_i18n as I
    fields = lambda txt: {f[1] for f in string.Formatter().parse(txt) if f[1]}  # noqa: E731
    for key, texts in I.TEXTS.items():
        assert set(texts) == set(I.LANGS), key
        for lang, txt in texts.items():
            assert fields(txt) == fields(texts["en"]), (key, lang)


def test_rows_are_worded(monkeypatch):
    from gui import stratigraph_i18n as base
    from gui import stratigraph_outcome_dialog as D
    monkeypatch.setattr(base, "lang", lambda: "it")
    monkeypatch.setattr("gui.stratigraph_outcome_i18n.lang", lambda: "it")
    gone = {"record": "US 2", "what": "field", "field": "colore", "result": "refused",
            "reason_key": "gone", "reason": "node 'u2' is not here"}
    assert D.words(gone) == ("US 2", "campo colore", "non accettato",
                             "la scheda non c'è più nella stanza (tolta da un collega?): scarica e guarda")
    replaced = {"record": "US 1", "what": "field", "field": "d_stratigrafica", "result": "replaced",
                "reason_key": "conflict", "who": "0000-X", "when": "2026-12-14T09:30:00Z",
                "value": "old"}
    assert D.words(replaced)[2:] == ("il tuo valore ha sostituito quello di 0000-X (2026-12-14 09:30)",
                                     "valore che non c'è più: «old»")
    lines = D.log_lines([gone, replaced])
    assert lines[-1].startswith("⚠ 2 righe")
    dlg = D.StratiGraphOutcomeDialog([gone, replaced], harmless=3)
    assert dlg.table.rowCount() == 2 and dlg._lines[1].startswith("US 2\tcampo colore")
    dlg.deleteLater()
