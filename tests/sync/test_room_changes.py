"""«What changed in the room»: the node's operations after the last sync, read
as pyArchInit changes — unit, field, before → after, who, and how it stands
in the local database (30 Nov 2026)."""
import json
import os

import pytest

pytest.importorskip("s3dgraphy")

from modules.stratigraph import room_changes as RC

HERE = os.path.dirname(__file__)
BASE = json.load(open(os.path.join(HERE, "fixtures", "room_changes_base.em.json"), encoding="utf-8"))
GID = "Scavo archeologico"
U1 = "019f8043-4f87-7e3b-b7e8-6736d398fc24"          # US 1
U2 = "019f8043-4f87-7e3b-b7e8-6736d398fc25"          # US 2
ME = "0000-0002-1825-0097"


def _row(us, colore, interp="Livellamento del piano di calpestio.", rapporti="[]", node=None):
    return {"node_uuid": node, "sito": "Scavo archeologico", "area": "1", "us": us, "unita_tipo": "US",
            "colore": colore, "d_interpretativa": interp, "d_stratigrafica": "Strato", "rapporti": rapporti}


def _local(**over):
    rows = {U1: _row("1", "Grigio", node=U1), U2: _row("2", "Marrone scuro", node=U2)}
    for nid, fields in over.items():
        rows[{"u1": U1, "u2": U2}[nid]].update(fields)
    return rows


def _op(op, at="2026-11-30T09:22:14Z", who="0000-0003-1111-2222"):
    return {"graph_id": GID, "op": {**op, "ts": at, "author": who}}


def _by_label(result):
    return {u["label"]: u for u in result["units"]}


def test_a_field_reads_before_and_after_and_the_unit_is_named_from_the_database():
    ops = [_op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Rossastro"})]
    r = RC.describe(ops, BASE, _local(), lang="it", me=ME)
    item, = _by_label(r)["US 2"]["items"]
    assert (item["column"], item["before"], item["after"]) == ("colore", "Marrone scuro", "Rossastro")
    assert item["state"] == "to_pull"                       # here it is still the old value
    assert r["people"][0]["author"] == "0000-0003-1111-2222" and not r["people"][0]["me"]


def test_already_here_and_changed_here():
    ops = [_op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Rossastro"})]
    already = RC.describe(ops, BASE, _local(u2={"colore": "Rossastro"}))
    assert _by_label(already)["US 2"]["items"][0]["state"] == "already_here"
    conflict = RC.describe(ops, BASE, _local(u2={"colore": "Bruno"}))
    item = _by_label(conflict)["US 2"]["items"][0]
    assert item["state"] == "changed_here" and item["here"] == "Bruno"


def test_two_edits_of_one_field_are_one_line_first_before_last_after():
    ops = [_op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Rossastro"}),
           _op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Nero"},
               at="2026-11-30T09:30:00Z")]
    item, = _by_label(RC.describe(ops, BASE, _local()))["US 2"]["items"]
    assert (item["before"], item["after"], item["at"]) == ("Marrone scuro", "Nero", "2026-11-30T09:30:00Z")


def test_a_field_on_the_units_interpretation_node_belongs_to_the_unit(tmp_path):
    # what a «Send changes» writes for an interpretation: its text and its value
    ops = [_op({"op": "update_field", "node_id": U1 + "_Interpretation", "field": field,
                "value": "Riempimento della buca di palo"}) for field in ("description", "data.value")]
    r = RC.describe(ops, BASE, _local(), workdir=str(tmp_path))
    unit = _by_label(r)["US 1"]
    cols = {i["column"]: i for i in unit["items"]}
    assert "d_interpretativa" in cols
    assert cols["d_interpretativa"]["before"] == "Fondazione in muratura"
    assert cols["d_interpretativa"]["after"] == "Riempimento della buca di palo"
    assert len(unit["items"]) == 1                              # two operations, one change
    assert "Interpretation" not in _by_label(r)                 # never a unit of its own
    assert r["people"][0]["operations"] == 2 and r["people"][0]["changes"] == 1  # counted as the page shows it


def test_a_relation_is_its_voice_in_the_language_and_checks_the_row():
    ops = [_op({"op": "add_edge", "id": "rap_x", "source": U1, "edge_type": "overlies", "target": U2})]
    it = _by_label(RC.describe(ops, BASE, _local(), lang="it"))["US 1"]["items"][0]
    assert (it["kind"], it["voice"], it["other"], it["state"]) == ("relation_added", "Copre", "US 2", "to_pull")
    en = _by_label(RC.describe(ops, BASE, _local(), lang="en"))["US 1"]["items"][0]
    assert en["voice"] == "Covers"
    here = RC.describe(ops, BASE, _local(u1={"rapporti": "[['Copre', '2', '1', 'Scavo archeologico']]"}), lang="it")
    assert _by_label(here)["US 1"]["items"][0]["state"] == "already_here"


def test_bookkeeping_is_counted_not_shown():
    ops = [_op({"op": "update_field", "node_id": "somewhere-else", "field": "data.x", "value": 1})]
    r = RC.describe(ops, BASE, _local())
    assert r["units"] == [] and r["other"] == 1 and r["operations"] == 1


def test_read_without_a_base_says_so(tmp_path):
    r = RC.read("sqlite:///" + str(tmp_path / "none.sqlite"), "S", node="https://n/em", room="r", token="t",
                home=str(tmp_path))
    assert r["state"] == "no_base" and r["units"] == []


def test_the_page_says_it_plainly(monkeypatch):
    qt = pytest.importorskip("qgis.PyQt.QtWidgets")  # noqa: F841
    from gui import stratigraph_changes_dialog as D
    ops = [_op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Rossastro"}, who=ME),
           _op({"op": "add_edge", "id": "rap_x", "source": U1, "edge_type": "overlies", "target": U2}, who=ME)]
    r = RC.describe(ops, BASE, _local(u2={"colore": "Bruno"}), lang="it", me=ME)
    r.update(state="ok", since="2026-11-30T08:38:00Z")
    page = D.render(r, room="scavo", code="it", me={"orcid": ME, "name": "Enzo"})
    for text in ("Cosa è cambiato nella stanza", "US 2", "Colore", "Marrone scuro", "Rossastro",
                 "da te ora: Bruno", "Cambiato anche da te", "copre", "Tu (Enzo)", "2</span>"):
        assert text in page, text
    assert "Da scaricare" in page
    empty = D.render({"state": "ok", "units": [], "people": [], "other": 0, "since": ""}, room="r", code="en")
    assert "Nothing has changed" in empty
    assert "not synced" in D.render({"state": "no_base"}, room="r", code="en")


def test_every_text_and_field_in_eleven_languages():
    from gui import stratigraph_changes_i18n as C
    for key, entry in list(C.TEXTS.items()) + list(C.FIELDS.items()):
        assert len(entry) == 11 and all(entry), key
    assert C.field("quota_relativa", "it") == "Quota relativa"


def test_a_colleague_is_named_when_the_node_knows_the_name(tmp_path, monkeypatch):
    """dev148+: ``/changes?detail=1`` gives ``people`` {orcid: name}; the page
    names the colleague, and keeps the ORCID when the node gives no name."""
    qt = pytest.importorskip("qgis.PyQt.QtWidgets")  # noqa: F841
    from gui import stratigraph_changes_dialog as D
    from modules.stratigraph import node_client as NC, room_state as RST
    other = "0000-0003-1111-2222"
    ops = [_op({"op": "update_field", "node_id": U2, "field": "data.colore", "value": "Rossastro"}, who=other)]
    monkeypatch.setattr(RST, "load", lambda *a, **k: {"cursor": "c1", "doc": BASE, "saved_at": "2026-11-30T08:38:00Z"})
    monkeypatch.setattr(RST, "ops_after", lambda *a, **k: {"granted": True, "operations": ops})
    monkeypatch.setattr(RC, "_local_units", lambda *a, **k: _local())
    asked = {}

    def names(node, room, token, since):
        asked["since"] = since
        return {other: "Maria Rossi"}
    monkeypatch.setattr(NC, "people_names", names)
    r = RC.read("sqlite://", "S", node="https://n/em", room="r", token="t", me=ME)
    assert r["people"][0]["name"] == "Maria Rossi" and asked["since"] == "2026-11-30T09:22:14Z"
    page = D.render(r, room="r", code="it", me={"orcid": ME, "name": "Enzo"})
    assert "Maria Rossi" in page and "ORCID" not in page
    monkeypatch.setattr(NC, "people_names", lambda *a, **k: {})
    r = RC.read("sqlite://", "S", node="https://n/em", room="r", token="t", me=ME)
    assert "name" not in r["people"][0]
    assert "ORCID " + other in D.render(r, room="r", code="it", me={"orcid": ME})


def test_people_names_reads_changes_detail_and_survives_an_old_node(monkeypatch):
    from modules.stratigraph import node_client as NC
    seen = {}

    def answer(request, timeout=30.0):
        seen["url"] = request.full_url
        return {"people": {"0000-0003-1111-2222": "Maria Rossi"}}
    monkeypatch.setattr(NC, "_json", answer)
    assert NC.people_names("https://n/em", "a room", "t", "2026-12-14T07:00:00Z") == {"0000-0003-1111-2222": "Maria Rossi"}
    assert "/v1/rooms/a%20room/changes?" in seen["url"] and "detail=1" in seen["url"]
    monkeypatch.setattr(NC, "_json", lambda *a, **k: {"units": []})          # an older node: no names
    assert NC.people_names("https://n/em", "r", "t", "") == {}

    def boom(*a, **k):
        raise NC.NodeError("unreachable")
    monkeypatch.setattr(NC, "_json", boom)
    assert NC.people_names("https://n/em", "r", "t", "") == {}
