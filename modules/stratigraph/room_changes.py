"""What changed in a room since this database last synced with it — read so a
person understands it: «US 1 · colour: Arancione → Grigio», who, when, and
whether it is already here.

The operations come from the node's log (``GET …/ops?after=<cursor of the
last sync>``, :func:`room_state.ops_after`); each one is described against the
room as it was just before it (the base, with the earlier operations applied),
so a field shows the value it replaced, not only the new one. Units are named
from the local database (the room's node id is ``us_table.node_uuid``), fields
by their us_table column, relations by the rapporti voice.

Nothing is written: neither here nor on the node. Qt-free.
"""
from __future__ import annotations

import ast
import copy
from typing import Any, Dict, List, Optional

from . import room_state as RST

#: relations shown as rapporti voices; the rest of the graph's edges (media,
#: places, acts…) are either media links or bookkeeping, counted apart
MEDIA_EDGES = {"has_linked_resource"}


def _norm(v: Any) -> str:
    return "" if v is None else str(v).strip()


def _local_units(connection_url: str, site: str) -> Dict[str, Dict[str, Any]]:
    """``{node_uuid: row}`` of the site's us_table (every column)."""
    from sqlalchemy import create_engine, text
    out: Dict[str, Dict[str, Any]] = {}
    with create_engine(connection_url).connect() as conn:
        rows = conn.execute(text("SELECT * FROM us_table WHERE sito = :s"), {"s": site}).mappings()
        for r in rows:
            r = dict(r)
            if r.get("node_uuid"):
                out[str(r["node_uuid"])] = r
    return out


def _rapporti_pairs(row: Optional[Dict[str, Any]]) -> set:
    try:
        entries = ast.literal_eval((row or {}).get("rapporti") or "[]")
    except (ValueError, SyntaxError):
        return set()
    return {(_norm(e[0]).lower(), _norm(e[1])) for e in entries if isinstance(e, (list, tuple)) and len(e) >= 2}


def _voice(edge_type: str, lang: str) -> Optional[str]:
    try:
        from s3dgraphy.rapporti import EDGE_TYPE_TO_RAPPORTI_IT, voice_in_language
    except ImportError:                                     # pragma: no cover
        return None
    it = EDGE_TYPE_TO_RAPPORTI_IT.get(edge_type)
    return voice_in_language(it, lang) if it else None


def _unit_label(node_id: str, local: Dict[str, Dict[str, Any]], nodes: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    row = local.get(node_id)
    if row:
        return {"label": f"{_norm(row.get('unita_tipo')) or 'US'} {_norm(row.get('us'))}",
                "area": _norm(row.get("area")), "here": True}
    n = nodes.get(node_id) or {}
    name = _norm(n.get("name")) or node_id
    # a room name like «1.1.US1»: the last dotted part is the unit
    short = name.split(".")[-1] if "." in name else name
    return {"label": short, "area": "", "here": False, "type": _norm(n.get("node_type"))}


#: columns not shown: computed by pyArchInit, or shown elsewhere (relations, media)
NOT_SHOWN = {"rapporti", "rapporti2", "order_layer", "cont_per", "datazione", "node_uuid", "entity_uuid",
             "id_us", "version_number", "last_modified_by", "last_modified_timestamp", "sito", "area", "us",
             "unita_tipo", "sync_status", "editing_by", "editing_since"}


def _owners(section: Dict[str, Any], local: Dict[str, Dict[str, Any]]) -> Dict[str, str]:
    """``{node id: unit id}`` for the nodes that carry a unit's column (its
    properties, its interpretation…): the unit is the source of the edge."""
    out: Dict[str, str] = {}
    for e in (section or {}).get("edges", []):
        if e.get("source") in local and e.get("target") not in local:
            out.setdefault(e.get("target"), e.get("source"))
    return out


def _says_definition(section: Optional[Dict[str, Any]]) -> bool:
    """Whether the room keeps the definition as a property (mapping 1.6.12+):
    then a unit's description is ``descrizione``."""
    return any(n.get("node_type") == "property"
               and _norm((n.get("data") or {}).get("property_type")).lower() == "definition"
               for n in (section or {}).get("nodes", []))


def _columns_of(doc: Dict[str, Any], unit_ids, workdir: str, name: str) -> Dict[str, Dict[str, Any]]:
    """The us_table columns the room says for ``unit_ids`` (``RowReader``,
    as the pull reads them)."""
    if not unit_ids:
        return {}
    from s3dgraphy.unit_row import RowReader
    from .room_sync import room_graph
    graph, _gid, _path = room_graph({"doc": doc}, workdir, name)
    reader = RowReader(graph)
    out = {}
    for nid in unit_ids:
        node = graph.find_node_by_id(nid)
        if node is not None:
            out[nid] = {k: v for k, v in (reader.columns(node) or {}).items() if k not in NOT_SHOWN}
    return out


def describe(ops: List[Dict[str, Any]], base_doc: Dict[str, Any], local: Dict[str, Dict[str, Any]],
             *, lang: str = "it", me: Optional[str] = None, workdir: Optional[str] = None) -> Dict[str, Any]:
    """The operations ``ops`` (the feed's items: ``{graph_id, op}``) as changes
    per unit, each with its value before (the room before that operation), its
    value now and the value in the local database.

    A field on a node that carries a unit's column (an interpretation, a
    property) belongs to that unit; its before/after are read as pyArchInit
    columns from the room before and after (``RowReader``)."""
    import tempfile
    from s3dgraphy.api import apply_op
    workdir = workdir or tempfile.mkdtemp(prefix="pyarchinit-changes-")
    doc = copy.deepcopy(base_doc)
    read_back: Dict[str, Dict[str, str]] = {}          # unit → {at, author} of ops on its other nodes
    units: Dict[str, Dict[str, Any]] = {}
    people: Dict[str, Dict[str, Any]] = {}
    other = 0
    columns = set(next(iter(local.values())).keys()) if local else set()

    def unit(nid: str, nodes) -> Dict[str, Any]:
        if nid not in units:
            units[nid] = {"node_id": nid, **_unit_label(nid, local, nodes), "items": [], "new": False}
        return units[nid]

    for item in ops:
        op = item.get("op") or {}
        section = RST._section(doc, item.get("graph_id"))
        nodes = {n.get("id"): n for n in (section or {}).get("nodes", [])}
        edges = {e.get("id"): e for e in (section or {}).get("edges", [])}
        who, at = _norm(op.get("author")), _norm(op.get("ts"))
        if who:
            p = people.setdefault(who, {"author": who, "operations": 0, "first_at": at, "last_at": at,
                                        "me": bool(me and who == me)})
            p["operations"] += 1
            p["last_at"] = max(p["last_at"], at) if at else p["last_at"]
            p["first_at"] = min(p["first_at"], at) if at and p["first_at"] else (p["first_at"] or at)
        kind = op.get("op")
        stamp = {"author": who, "at": at}
        if kind == "update_field":
            nid, field = op.get("node_id"), _norm(op.get("field"))
            column = RST._column_of(field, columns) if columns else (field[5:] if field.startswith("data.") else None)
            if field == "description" and _says_definition(section):
                column = "descrizione"
            owner = None if nid in local else _owners(section, local).get(nid)
            if owner:                                     # a node carrying a column of `owner`
                unit(owner, nodes)
                read_back[owner] = stamp
            elif nid in local or (nid in nodes and column):
                before_node = nodes.get(nid) or {}
                before = (before_node.get("data") or {}).get(field[5:]) if field.startswith("data.") \
                    else before_node.get(field)
                after = None if op.get("remove") else op.get("value")
                u = unit(nid, nodes)
                prev = next((x for x in u["items"] if x["kind"] == "field" and x["field"] == field), None)
                if prev:                                    # one line per field: first before, last after
                    prev.update(after=after, **stamp)
                else:
                    u["items"].append({"kind": "field", "field": field, "column": column or field,
                                       "before": before, "after": after, **stamp})
            else:
                other += 1
        elif kind == "add_edge":
            et = op.get("edge_type")
            src, tgt = op.get("source"), op.get("target")
            voice = _voice(et, lang)
            if et == "has_property" and src in local and str(tgt).startswith(str(src) + "_"):
                unit(src, nodes)                         # a column filled in
                read_back[src] = stamp
            elif voice and (src in local or src in nodes):
                u = unit(src, nodes)
                u["items"].append({"kind": "relation_added", "voice": voice, "edge_type": et,
                                   "other": _unit_label(tgt, local, nodes)["label"], **stamp})
            elif et in MEDIA_EDGES and (src in local or src in nodes):
                tn = nodes.get(tgt) or {}
                unit(src, nodes)["items"].append({"kind": "media_added", "name": _norm(tn.get("name")) or tgt,
                                                  **stamp})
            else:
                other += 1
        elif kind == "remove_edge":
            e = edges.get(op.get("id")) or {}
            voice = _voice(e.get("edge_type"), lang)
            if voice and e.get("source"):
                unit(e["source"], nodes)["items"].append({"kind": "relation_removed", "voice": voice,
                                                          "edge_type": e.get("edge_type"),
                                                          "other": _unit_label(e.get("target"), local, nodes)["label"],
                                                          **stamp})
            else:
                other += 1
        elif kind == "add_node":
            body = op.get("node") or {}
            nid = body.get("id") or op.get("id")
            if _norm(body.get("node_type")) == "property" and not (body.get("data") or {}).get("node_uuid"):
                pass                                     # a column: read with its edge
            elif _norm(body.get("node_type")) in ("US", "USM", "USVs", "USVn", "SF", "VSF", "CON", "DOC",
                                                "Extractor", "Combinar", "property"):
                u = unit(nid, {**nodes, nid: body})
                u["new"] = True
                u["items"].append({"kind": "unit_added", **stamp})
            else:
                other += 1
        elif kind == "remove_node":
            nid = op.get("id") or op.get("node_id")
            owner = None if nid in local else _owners(section, local).get(nid)
            if owner and str(nid).startswith(str(owner) + "_"):
                unit(owner, nodes)                       # a column emptied
                read_back[owner] = stamp
            elif nid in local or nid in nodes:
                unit(nid, nodes)["items"].append({"kind": "unit_removed", **stamp})
            else:
                other += 1
        else:
            other += 1
        if section is not None:
            apply_op(section, op)

    # the columns that live on other nodes: room before vs room after, as columns
    if read_back:
        before_cols = _columns_of(base_doc, read_back, workdir, "before.em.json")
        after_cols = _columns_of(doc, read_back, workdir, "after.em.json")
        for nid, stamp in read_back.items():
            u, b, a = units[nid], before_cols.get(nid, {}), after_cols.get(nid, {})
            shown = {x.get("column") for x in u["items"] if x["kind"] == "field"}
            for col in sorted(set(b) | set(a)):
                if col in shown or _norm(b.get(col)) == _norm(a.get(col)):
                    continue
                u["items"].append({"kind": "field", "field": col, "column": col,
                                   "before": b.get(col), "after": a.get(col), **stamp})

    # how each change stands in the local database
    for nid, u in units.items():
        row = local.get(nid)
        pairs = _rapporti_pairs(row)
        for it in u["items"]:
            if it["kind"] == "field":
                here = row.get(it["column"]) if row and it["column"] in row else None
                it["here"] = here
                if not row:
                    it["state"] = "to_pull"
                elif _norm(here) == _norm(it["after"]):
                    it["state"] = "already_here"
                elif _norm(here) == _norm(it["before"]):
                    it["state"] = "to_pull"
                else:
                    it["state"] = "changed_here"
            elif it["kind"] in ("relation_added", "relation_removed"):
                number = it["other"].split(" ")[-1]
                present = any(v == it["voice"].lower() and t == number for v, t in pairs)
                it["state"] = ("already_here" if present == (it["kind"] == "relation_added") else "to_pull") \
                    if row else "to_pull"
            else:
                it["state"] = "already_here" if (it["kind"] == "unit_added" and row) else "to_pull"
    ordered = sorted(units.values(), key=lambda u: (u["area"], _sort_key(u["label"])))
    # what each person changed, counted like the page counts it: one line, one change
    # (an interpretation is two operations but one change)
    for u in ordered:
        for it in u["items"]:
            if it.get("author") in people:
                people[it["author"]]["changes"] = people[it["author"]].get("changes", 0) + 1
    for p in people.values():
        p.setdefault("changes", 0)
    return {"units": [u for u in ordered if u["items"]],
            "people": sorted(people.values(), key=lambda p: (-p["changes"], -p["operations"])),
            "operations": len(ops), "other": other}


def _sort_key(label: str):
    kind, _, num = label.partition(" ")
    try:
        return (kind, int(num), "")
    except ValueError:
        return (kind, 0, num)


def read(connection_url: str, site: str, *, node: str, room: str, token: str, lang: str = "it",
         me: Optional[str] = None, home: Optional[str] = None) -> Dict[str, Any]:
    """``{state, since, …describe()}``. ``state``: ``ok``; ``no_base`` (this
    database never synced with the room: nothing to compare with); ``resync``
    (the node cannot serve the operations after the last sync — reason)."""
    base = RST.load(connection_url, site, node, room, home)
    if not base or not base.get("cursor"):
        return {"state": "no_base", "units": [], "people": [], "operations": 0, "other": 0}
    feed = RST.ops_after(node, room, token, base["cursor"])
    if not feed.get("granted"):
        return {"state": "resync", "reason": feed.get("reason"), "units": [], "people": [],
                "operations": 0, "other": 0, "since": base.get("saved_at")}
    out = describe(feed["operations"], base["doc"], _local_units(connection_url, site), lang=lang, me=me)
    out.update(state="ok", since=base.get("saved_at"), how=base.get("how"))
    # the names the node knows (dev148+): only who is not «me» needs one
    if any(not p["me"] for p in out["people"]):
        from . import node_client as NC
        first = min((p["first_at"] for p in out["people"] if p.get("first_at")), default="")
        names = NC.people_names(node, room, token, first or base.get("saved_at") or "")
        for p in out["people"]:
            if names.get(p["author"]):
                p["name"] = names[p["author"]]
    return out
