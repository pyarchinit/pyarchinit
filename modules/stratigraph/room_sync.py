"""A pyArchInit site and a StratiGraph room, in both directions.

Two questions E.D. asked on 26 Nov 2026, and the answer to each:

* **«Can pyArchInit be rebuilt from a room, in its own data structure?»** —
  ``pull_room``: the room's document (em.json) goes through pyArchInit's own
  ingestor into the native tables (us_table, periodizzazione…), rows matched
  by ``node_uuid``. A dry run by default; the report separates what differs
  only in FORMAT (``[type, us]`` written as ``[type, us, area, site]``) from
  what really differs. Applying a pull that would REMOVE relations the local
  site has and the room does not is refused unless asked for explicitly:
  without a common base nobody can tell «removed in the room» from «never
  known to the room» (a continuity relation the export does not carry, for
  instance).
* **«Connected to a room that already holds data, what is pyArchInit adding?»**
  — ``contribution``: the local site against the room, with
  ``s3dgraphy.em.write.diff``. ``push_new`` sends only the ADDITIONS (new
  nodes, new relations): a field that differs is shown, not sent, because a
  room value may be someone's newer edit; and what others added in the room
  is never removed.

The site always travels as ONE graph (``per_saggio=False``): s3dgraphy's
room import seats each graph's nodes and edges but not the links between
graphs, so a site split by trench lost its cross-trench relations on the way
(measured: 32 links in the export, 0 in the room).

Qt-free; the dialog and the command line call the same functions.
"""
from __future__ import annotations

import ast
import json
import os
import time
from typing import Any, Dict, Iterable, List, Optional, Tuple

from .node_client import NodeError, node_base


# ── the room's document ──────────────────────────────────────────────────────

def fetch_document(node: str, room: str, token: str) -> Dict[str, Any]:
    """``GET /v1/rooms/{room}/document`` → ``{doc, cursor, role, can_write…}``."""
    from s3dgraphy.room_base import fetch_document as fetch
    return fetch(node_base(node), room, token)


def live_document(doc: Dict[str, Any]) -> Dict[str, Any]:
    """The room's document without what was removed in it. A removal in a
    room is a TOMBSTONE (the node or edge stays, marked removed, so a late
    edit cannot bring it back): read as live, a relation a colleague removed
    was still «there», and a pull never removed it here (found 26 Nov 2026).
    Since 5.27.1 the library's (``s3dgraphy.room_base``, #46)."""
    from s3dgraphy.room_base import live_document as live
    return live(doc or {})


def room_graph(answer: Dict[str, Any], workdir: str, name: str = "room.em.json") -> Tuple[Any, str, str]:
    """The room as ONE s3dgraphy graph: ``(graph, graph_id, em_json_path)``.
    A room with several graphs is merged (``container.merge_graphs``)."""
    from s3dgraphy.container import load_container_file, merge_graphs
    os.makedirs(workdir, exist_ok=True)
    path = os.path.join(workdir, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(live_document(answer.get("doc") or {}), fh, ensure_ascii=False)
    container, _warnings = load_container_file(path)
    if not container.graphs:
        raise NodeError("the room holds no graph yet")
    from .room_records import checklists_in_records, keeps_records_in_data
    in_data = keeps_records_in_data(answer.get("doc"))
    if len(container.graphs) == 1:
        (gid, graph), = container.graphs.items()
        if in_data:
            checklists_in_records(graph, answer["doc"])
        return graph, gid, path
    graph, _report = merge_graphs(container)
    if in_data:
        checklists_in_records(graph, answer["doc"])
    return graph, str(answer.get("doc", {}).get("active_graph_id") or next(iter(container.graphs))), path


def local_graph(connection_url: str, site: str, workdir: str, *,
                in_data: bool = False) -> Tuple[Any, str]:
    """The local site as ONE graph, through pyArchInit's own exporter.
    ``in_data``: in the form of the rooms filled before 5.34
    (``room_records.keeps_records_in_data``)."""
    from modules.s3dgraphy import em_export
    from s3dgraphy.container import load_container_file
    out = os.path.join(workdir, "local")
    os.makedirs(out, exist_ok=True)
    path, _n, _e, _w = em_export.export_site(connection_url, site, out, per_saggio=False,
                                           column_properties=not in_data)
    from .room_media import add_media_resources
    from .room_records import add_unit_records
    add_unit_records(path, connection_url, site, whole=in_data)   # as in send_site
    add_media_resources(path, connection_url, site)        # the unit media, as in send_site
    from .room_plans import add_plan_resources
    add_plan_resources(path, connection_url, site, out)    # the excavation plans, as in send_site
    container, _ = load_container_file(path)
    (_gid, graph), = container.graphs.items()
    if in_data:
        from .room_records import checklists_in_records
        with open(path, encoding="utf-8") as fh:
            checklists_in_records(graph, json.load(fh))
    return graph, path


# ── room → pyArchInit ────────────────────────────────────────────────────────

def _pairs(value, area: str = "", site: str = "") -> Optional[set]:
    """A rapporti field as a set of ``(type, us, area, site)`` — pyArchInit's
    four elements. An empty area or site is the unit's own (how pyArchInit
    reads ``['Copre', '2', '', '']``), so it equals the written-out form;
    the same number in ANOTHER area is another unit. A relation word in an
    earlier spelling (Spanish «Le se apoya», Catalan «S’recolza en»…) counts
    as its current word, so old and new records are the same relation."""
    try:
        items = ast.literal_eval(value) if isinstance(value, str) else (value or [])
    except (ValueError, SyntaxError):
        return None
    try:
        from ..utility.pyarchinit_i18n_stratigraphic import canonical_relationship
    except Exception:                               # noqa: BLE001
        def canonical_relationship(term):
            return term
    out = set()
    for x in items:
        if not isinstance(x, (list, tuple)) or len(x) < 2:
            continue
        a = str(x[2]).strip() if len(x) > 2 and str(x[2] or "").strip() else str(area or "")
        z = str(x[3]).strip() if len(x) > 3 and str(x[3] or "").strip() else str(site or "")
        out.add((canonical_relationship(str(x[0]).strip()), str(x[1]).strip(), a, z))
    return out


def classify(result, rows_by_uuid: Dict[str, Tuple[str, ...]], site: str = "") -> Dict[str, Any]:
    """The ingest's conflicts, split: format only / real, and per real one
    what only the local row has and what only the room has."""
    format_only, real = 0, []
    for c in result.conflicts:
        if c.field == "rapporti":
            row = tuple(rows_by_uuid.get(c.node_uuid, ("?", "?", "")))
            us, tipo, area = (row + ("",))[:3]
            local, room = _pairs(c.db_value, area, site), _pairs(c.graph_value, area, site)
            if local is not None and local == room:
                format_only += 1
                continue
            real.append({"field": "rapporti", "us": us, "unita_tipo": tipo,
                         "only_local": sorted(local - room) if local is not None and room is not None else [],
                         "only_room": sorted(room - local) if local is not None and room is not None else []})
        else:
            us, tipo = tuple(rows_by_uuid.get(c.node_uuid, ("?", "?")))[:2]
            real.append({"field": c.field, "us": us, "unita_tipo": tipo,
                         "local": c.db_value, "room": c.graph_value})
    return {"format_only": format_only, "real": real}


def _rows_by_uuid(connection_url: str, site: str) -> Dict[str, Tuple[str, str, str]]:
    from sqlalchemy import create_engine, text
    with create_engine(connection_url).connect() as conn:
        return {str(u): (str(us), str(ut), str(area or "")) for u, us, ut, area in conn.execute(
            text("SELECT node_uuid, us, unita_tipo, area FROM us_table WHERE sito = :s"), {"s": site})
            if u}


def _site_exists(connection_url: str, site: str) -> bool:
    from sqlalchemy import create_engine, text
    with create_engine(connection_url).connect() as conn:
        return conn.execute(text("SELECT 1 FROM site_table WHERE sito = :s"),
                            {"s": site}).fetchone() is not None


def _site_identity(connection_url: str, site: str, graph) -> None:
    """A site row the pull CREATED takes the identity the site has in the
    room (its toponym group's ``entity_uuid``): with the one generated on
    insert the next export gave the site another id and its units' location
    links came out «new» (measured on PostgreSQL, 26 Nov 2026). Called only
    for a site the database did not have: an existing site is never
    touched."""
    from sqlalchemy import create_engine, inspect, text
    ident = None
    for n in getattr(graph, "nodes", None) or []:
        data = getattr(n, "data", None) or {}
        # the room's own site node carries entity_uuid; the ingestor adds a
        # site group of its own (no entity_uuid) that must not be taken
        if (type(n).__name__ == "LocationNodeGroup" and data.get("level") == "sito"
                and str(getattr(n, "name", "")) == site and data.get("entity_uuid")):
            ident = data["entity_uuid"]
            break
    if not ident:
        return
    engine = create_engine(connection_url)
    if "entity_uuid" not in {c["name"] for c in inspect(engine).get_columns("site_table")}:
        return
    with engine.begin() as conn:
        conn.execute(text("UPDATE site_table SET entity_uuid = :u WHERE sito = :s"),
                     {"u": str(ident), "s": site})


def _unsent(found: Optional[Dict[str, Any]]) -> Dict[str, list]:
    """What a pull would overwrite of the local work not yet sent: field
    edits, conflicts, and relations REMOVED here (the room still has them, the
    pull would bring them back). Relations ADDED here are not in it: they are
    kept through the pull (``_local_relation_entries``). Empty without a base:
    nobody can tell."""
    if not found or not found.get("base"):
        return {"edits": [], "conflicts": [], "removals": []}
    return {"edits": list(found.get("local_edits") or []),
            "conflicts": list(found.get("conflicts") or []),
            "removals": list(found.get("removed_relations") or [])}


def _local_relation_entries(connection_url: str, site: str, base_graph) -> Dict[str, list]:
    """``{node_uuid: [rapporto, …]}``: the rapporti a local record has and the
    base did not — added here, not yet in the room. A unit's relations are a
    SET: what someone else added in the room and what was added here are both
    true, so the pull brings the room's and these are put back after it."""
    from sqlalchemy import create_engine, text
    from .room_records import rapporti_of
    base_rap = {}
    built = rapporti_of(base_graph, site)
    for n in getattr(base_graph, "nodes", None) or []:
        data = getattr(n, "data", None) or {}
        if data.get("node_uuid"):
            # the text copy (rooms filled before dev252), else the edges
            said = data.get("rapporti") or built.get(getattr(n, "node_id", None))
            base_rap[str(data["node_uuid"])] = (said, str(data.get("area") or ""))
    out: Dict[str, list] = {}
    with create_engine(connection_url).connect() as conn:
        rows = conn.execute(text("SELECT node_uuid, area, rapporti FROM us_table WHERE sito = :s"),
                            {"s": site}).fetchall()
    for uuid_, area, rapporti in rows:
        if not uuid_ or str(uuid_) not in base_rap:
            continue                                    # a unit added here: sent whole
        try:
            items = ast.literal_eval(rapporti) if isinstance(rapporti, str) and rapporti.strip() else []
        except (ValueError, SyntaxError):
            continue
        before = _pairs(base_rap[str(uuid_)][0], str(area or ""), site) or set()
        added = [x for x in items or [] if isinstance(x, (list, tuple)) and len(x) >= 2
                 and next(iter(_pairs([x], str(area or ""), site) or {None})) not in before]
        if added:
            out[str(uuid_)] = [list(x) for x in added]
    return out


def _put_back_relations(connection_url: str, site: str, entries: Dict[str, list]) -> int:
    """After the pull: each record's relations added here, back where missing."""
    from sqlalchemy import create_engine, text
    put = 0
    with create_engine(connection_url).begin() as conn:
        for uuid_, added in entries.items():
            row = conn.execute(text("SELECT area, rapporti FROM us_table WHERE sito = :s AND node_uuid = :u"),
                               {"s": site, "u": uuid_}).fetchone()
            if row is None:
                continue
            try:
                items = ast.literal_eval(row[1]) if isinstance(row[1], str) and row[1].strip() else []
            except (ValueError, SyntaxError):
                items = []
            items = [list(x) for x in items or [] if isinstance(x, (list, tuple))]
            have = _pairs(items, str(row[0] or ""), site) or set()
            new = [x for x in added if next(iter(_pairs([x], str(row[0] or ""), site) or {None})) not in have]
            if new:
                conn.execute(text("UPDATE us_table SET rapporti = :r WHERE sito = :s AND node_uuid = :u"),
                             {"r": str(items + new), "s": site, "u": uuid_})
                put += len(new)
    return put


def column_owners(graph) -> Dict[str, str]:
    """``{property id: unit id}`` of the properties that say a column of a
    pyArchInit record (``<uuid>_Color``). The components of a wall (bricks,
    stone, binder) and their properties are columns of the wall's record."""
    from modules.s3dgraphy.components import unit_of_components
    from modules.s3dgraphy.sync.em_native_import import column_property_ids
    mine = column_property_ids(graph)
    whole = {str(part): str(unit) for part, unit in unit_of_components(graph).items()}
    said = {str(e.edge_target): str(e.edge_source) for e in getattr(graph, "edges", None) or []
            if e.edge_type == "has_property" and e.edge_target in mine
            and str(e.edge_target).startswith(str(e.edge_source) + "_")}
    return {**whole, **{prop: whole.get(unit, unit) for prop, unit in said.items()}}


def _overwritten_entries(found: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The local values a pull is about to replace: conflicts and edits not
    yet sent (``{node_uuid, name, field, local, room}``). What lives on a
    property is written down as the unit's column, with the cell as it is."""
    if not found or not found.get("base"):
        return []
    if found.get("columns_at_risk") is not None:
        return list(found["columns_at_risk"])
    names = dict((c["node_id"], c.get("name")) for c in found.get("conflicts") or [])
    out = [{"node_uuid": c["node_id"], "name": c.get("name"), "field": c["field"],
            "local": c.get("here"), "room": c.get("room")} for c in found.get("conflicts") or []]
    for op in found.get("send_fields") or []:
        out.append({"node_uuid": op["node_id"], "name": names.get(op["node_id"]),
                    "field": op["field"], "local": None if op.get("remove") else op.get("value"),
                    "room": None})
    return out


def _geometries(connection_url: str, site: str, graph, *, dry_run: bool) -> Dict[str, Any]:
    """The room's footprints into pyArchInit's GIS layers; a failure here is
    reported, it never undoes the records already written."""
    try:
        from .room_geometry import pull_geometries
        return pull_geometries(connection_url, site, graph, dry_run=dry_run)
    except Exception as e:  # noqa: BLE001
        return {"footprints": 0, "inserted": 0, "updated": 0, "same": 0, "kept_local": [],
                "skipped": [f"{type(e).__name__}: {e}"], "dry_run": dry_run}


def _plans(connection_url: str, site: str, graph, *, node: str, room: str, token: str,
           dry_run: bool) -> Dict[str, Any]:
    """The room's excavation plans into the unit layers; a failure is reported."""
    try:
        from .room_plans import pull_plans
        return pull_plans(connection_url, site, graph, node=node, room=room, token=token,
                          dry_run=dry_run)
    except Exception as e:  # noqa: BLE001
        return {"plans": 0, "written": 0, "features": 0, "same": 0, "kept_local": [],
                "skipped": [f"{type(e).__name__}: {e}"], "dry_run": dry_run}


def _complete_us_columns(connection_url: str) -> None:
    """The columns pyArchInit adds to an SQLite us_table when it opens the
    database (``SQLiteDBUpdater.update_us_table``), added BEFORE the pull
    writes. A database just created from the template lacks a few
    (organici, inorganici…): the pull had nowhere to put the room's values,
    pyArchInit then added the columns empty, and the next compare took the
    empties for edits made here and sent them — 100 values blanked in the
    room (28 Nov 2026)."""
    if not str(connection_url).startswith("sqlite"):
        return
    try:
        import sqlite3
        from modules.db.sqlite_db_updater import SQLiteDBUpdater
        path = str(connection_url).split("sqlite:///", 1)[-1]
        updater = SQLiteDBUpdater(path)
        updater.conn = sqlite3.connect(path)
        updater.cursor = updater.conn.cursor()
        try:
            updater.update_us_table()
            updater.conn.commit()
        finally:
            updater.conn.close()
    except Exception:                               # noqa: BLE001
        pass


def pull_room(connection_url: str, site: str, *, node: str, room: str, token: str,
              workdir: str, apply: bool = False, force: bool = False,
              media: bool = True, found: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """The room into the site's native tables. Dry run unless ``apply``.

    With a base (a previous sync), the apply that would overwrite local edits
    not yet sent, conflicts, or relations added here needs ``force``; a
    relation the room REMOVED since the base is simply removed here too.
    Without a base, any local relation the room lacks needs ``force`` (nobody
    can tell «removed there» from «added here»). After the apply, the room
    that was pulled becomes the base."""
    from modules.s3dgraphy.sync.graph_ingestor import GraphIngestor
    from . import room_state

    answer, base, how = room_state.room_now(connection_url, site, node=node, room=room, token=token)
    graph, gid, path = room_graph(answer, workdir)
    rows = _rows_by_uuid(connection_url, site)
    plan = GraphIngestor().populate_list(graph, db_path=connection_url, sito=site,
                                         dry_run=True, create_missing_epochs=True)
    kinds = classify(plan, rows, site)
    drops = [r for r in kinds["real"] if r.get("only_local")]
    if base is not None and found is None:
        found = contribution(connection_url, site, node=node, room=room, token=token,
                             workdir=os.path.join(workdir, "compare"))
    unsent = _unsent(found)
    report = {"room": room, "graph_id": gid, "cursor": answer.get("cursor"), "em_json": path,
              "inserted": plan.inserted, "updated": plan.updated, "skipped": plan.skipped,
              "format_only": kinds["format_only"], "real": kinds["real"],
              "errors": list(plan.errors), "applied": False, "read": how,
              "base": base is not None, "unsent": unsent}
    if not apply:
        if media:
            from .room_media import pull_media
            report["media"] = pull_media(connection_url, site, graph, path, node=node,
                                         room=room, token=token, dry_run=True)
        report["geometry"] = _geometries(connection_url, site, graph, dry_run=True)
        if media:
            report["plans"] = _plans(connection_url, site, graph, node=node, room=room,
                                     token=token, dry_run=True)
        return report
    if base is None and drops and not force:
        raise NodeError(
            f"applying the room would remove {sum(len(r['only_local']) for r in drops)} "
            f"relation(s) of {len(drops)} local unit(s) that the room does not have "
            f"(e.g. US {drops[0]['us']}: {drops[0]['only_local'][:3]}); "
            "review them, then apply with force")
    if base is not None and any(unsent.values()) and not force:
        raise NodeError(
            f"pulling would overwrite local work not yet sent: {len(unsent['edits'])} field edit(s), "
            f"{len(unsent['conflicts'])} conflict(s), {len(unsent['removals'])} relation(s) removed here "
            "— send your changes first, or apply with force")
    keep_relations: Dict[str, list] = {}
    if base is not None:
        base_graph, _bg, _ = room_graph({"doc": base["doc"]}, workdir, "base.em.json")
        keep_relations = _local_relation_entries(connection_url, site, base_graph)
        # what the room will overwrite, written down first (restore_overwritten)
        room_state.log_overwritten(connection_url, site, node, room, _overwritten_entries(found))
    new_site = not _site_exists(connection_url, site)
    _complete_us_columns(connection_url)
    done = GraphIngestor().populate_list(graph, db_path=connection_url, sito=site,
                                         dry_run=False, create_missing_epochs=True)
    report.update({"inserted": done.inserted, "updated": done.updated, "skipped": done.skipped,
                   "errors": list(done.errors), "applied": True})
    if keep_relations:
        report["relations_kept"] = _put_back_relations(connection_url, site, keep_relations)
    report["overwritten"] = len(room_state.overwritten(connection_url, site, node, room)) if base else 0
    if new_site:
        _site_identity(connection_url, site, graph)
    if media:
        # the excavation plans into the unit layers (s3Dgraphy#44) — BEFORE the
        # media: pull_media blanks the address of every resource it does not import
        report["plans"] = _plans(connection_url, site, graph, node=node, room=room,
                                 token=token, dry_run=False)
    if media:
        # after the units: the media attach to their id_us
        from modules.s3dgraphy.sync.graph_ingestor import hydrate_row_fields_from_data
        from .room_media import pull_media
        hydrate_row_fields_from_data(graph)
        report["media"] = pull_media(connection_url, site, graph, path, node=node,
                                     room=room, token=token)
    # the footprints into the GIS layers (site, trenches, areas, cuts)
    report["geometry"] = _geometries(connection_url, site, graph, dry_run=False)
    if not done.errors:
        # both sides now agree on this room: it is the base of the next compare;
        # what the pull did not bring here on purpose is remembered as such
        from .room_records import keeps_records_in_data
        local_now, _ = local_graph(connection_url, site, os.path.join(workdir, "after"),
                                   in_data=keeps_records_in_data(answer.get("doc")))
        here = {n.node_id for n in local_now.nodes} | _map_only(graph)
        not_here = [n.node_id for n in graph.nodes if n.node_id not in here]
        # relations the pull cannot reproduce here either (on PostgreSQL the
        # area → site links come from the GIS layers, which do not travel)
        local_edges = {(e.edge_source, e.edge_type, e.edge_target) for e in local_now.edges}
        not_here += ["|".join(t) for t in
                     ((e.edge_source, e.edge_type, e.edge_target) for e in graph.edges)
                     if t not in local_edges and t[0] in here and t[2] in here]
        room_state.save(connection_url, site, node, room, answer.get("doc") or {},
                        answer.get("cursor"), how="pull", not_here=not_here)
        report["base_saved"] = True
        report["not_here"] = len(not_here)
    return report


# ── pyArchInit → room ────────────────────────────────────────────────────────

def _map_only(graph) -> set:
    """The GIS footprint chain and the resource its plan points at: map
    artefacts the export rebuilds, with ids that follow the database file's
    path — not excavation data, in either direction."""
    from modules.s3dgraphy.sync.graph_ingestor import footprint_chain_ids
    ids = set(footprint_chain_ids(graph))
    for e in getattr(graph, "edges", None) or []:
        if e.edge_type == "has_linked_resource" and e.edge_source in ids:
            ids.add(e.edge_target)
    return ids


#: fields pyArchInit COMPUTES (stratigraphic order, period code, dating from
#: the periodisation): never a local edit nor a conflict — the pull recomputes
#: them (``room_derived``). Plus ``rapporti2``, retired on 8 May 2026
#: (7cd9588c: the «Rapporti per EM» tab is hidden, it duplicated ``rapporti``,
#: the s3dgraphy export reads ``rapporti``): it still travels with the record,
#: so a rebuild loses nothing, but it is never an edit nor a conflict.
#: (Merge rules by kind of value: the idea comes from
#: gogoymh/git-ontology-agent, MIT; no code taken.)
DERIVED_FIELDS = frozenset({"data.order_layer", "data.cont_per", "data.datazione"})
RETIRED_FIELDS = frozenset({"data.rapporti2"})


def _without_noise(delta, skip: set, resources: frozenset = frozenset(),
                   absent: frozenset = frozenset(), studies: frozenset = frozenset()):
    """The delta minus map artefacts, minus ``data.lang`` the node adds
    (``und``) where the local node simply has none, and minus
    ``data.rapporti`` — a text copy of the relations, which the delta
    already carries as edges."""
    delta.nodes = [n for n in delta.nodes if n.get("id") not in skip]
    delta.edges = [e for e in delta.edges if e.get("source") not in skip and e.get("target") not in skip]
    keep = []
    for op in delta.ops:
        if op.get("id") in skip or op.get("node_id") in skip:
            continue
        if op.get("op") == "update_field" and op.get("field") == "data.lang" and (
                op.get("remove") or op.get("node_id") in studies):
            continue      # the study's: declared since 5.34, no edit of an older room
        if op.get("op") == "remove_node" and str(op.get("id", "")).startswith("checklist_doc_"):
            continue      # an entry no unit here says: its edges are the edit, not the document
        if op.get("op") == "update_field" and op.get("field") == "data.rapporti":
            continue      # the text copy of the relations: they travel as edges
        if op.get("op") == "update_field" and op.get("field") in (DERIVED_FIELDS | RETIRED_FIELDS):
            continue      # computed by pyArchInit: recomputed after a pull
        if op.get("op") == "update_field" and str(op.get("node_id", "")).startswith("geo_"):
            continue      # where the scene is: computed at export from the GIS layers, not an edit
                          # (a database without a CRS «reset» the room's anchor to 0, 28 Nov 2026)
        if (op.get("op") == "update_field" and op.get("node_id") in resources
                and str(op.get("field", "")).startswith("data.")):
            continue      # where a file's bytes live (local path, room store): not an edit
        if (op.get("op") == "update_field" and op.get("remove")
                and str(op.get("field", ""))[5:] in absent):
            continue      # a column this database does not have (an older schema): not an edit
        keep.append(op)
    delta.ops = keep
    return delta


def _without_new_form(delta, remote) -> None:
    """For a room filled before 5.34, what only the present form says as
    nodes: samples, activities, structures, the dates of the acts, the site's
    position. There they are in the record and in its properties."""
    from s3dgraphy.documentation_checklist import same
    new = {n.get("id") for n in delta.nodes
           if n.get("node_type") in ("sample", "geo_position") or str(n.get("id", "")).startswith("group::")}
    # the act of a record the room has: who and when are in the record
    acts = {n.get("id") for n in delta.nodes if str(n.get("id", "")).startswith("act::")}
    here = {n.node_id for n in remote.nodes}
    new |= acts - {e.get("target") for e in delta.edges if e.get("source") not in here}
    delta.nodes = [n for n in delta.nodes if n.get("id") not in new]
    delta.edges = [e for e in delta.edges if not any(
        str(e.get(end, "")) in new or str(e.get(end, "")).startswith(("sample::", "group::"))
        for end in ("source", "target"))]
    kept = []
    for op in delta.ops:
        if op.get("op") == "update_field" and op.get("field") == "data.act_start":
            continue
        if op.get("op") == "update_field" and op.get("field") == "data.documentazione":
            node = remote.find_node_by_id(op["node_id"])
            if same((getattr(node, "data", None) or {}).get("documentazione"), op.get("value")):
                continue                     # the same entries, in another order or language
        kept.append(op)
    delta.ops = kept


def _same_number(op, remote) -> bool:
    """``2`` in the room and ``2.0`` here (a PostgreSQL numeric column) are
    the same value: not a field change."""
    if op.get("op") != "update_field":
        return False
    if op.get("field") == "description" and "_" in str(op.get("node_id", "")):
        op = dict(op, field="data.value")           # a property says its value twice
    if not str(op.get("field", "")).startswith("data."):
        return False
    node = remote.find_node_by_id(op.get("node_id")) if hasattr(remote, "find_node_by_id") else None
    data = getattr(node, "data", None)
    if not isinstance(data, dict):
        return False
    old, new = data.get(op["field"][5:]), op.get("value")
    if isinstance(old, bool) or isinstance(new, bool):
        return False
    try:
        return float(old) == float(new)
    except (TypeError, ValueError):
        return False


def contribution(connection_url: str, site: str, *, node: str, room: str, token: str,
                 workdir: str) -> Dict[str, Any]:
    """What the local site adds to the room: new nodes, new relations, fields
    that differ (shown, not sent), and what only the room has (others' work,
    never touched)."""
    from s3dgraphy.em.write import _snapshot, diff

    from . import room_state
    answer, base, how = room_state.room_now(connection_url, site, node=node, room=room, token=token)
    remote, gid, _ = room_graph(answer, workdir)
    from .room_records import keeps_records_in_data
    in_data = keeps_records_in_data(answer.get("doc"))
    local, local_path = local_graph(connection_url, site, workdir, in_data=in_data)
    resources = {n.node_id for n in list(local.nodes) + list(remote.nodes)
                 if getattr(n, "node_type", "") == "resource"}
    # A key this database cannot hold (not one of its us_table columns) and
    # that its export never writes: an older schema, not an edit — PostgreSQL
    # from pyarchinit_schema_updated.sql lacks five legacy columns of SQLite.
    from .room_records import us_columns

    def _keys(graph):
        return {k for n in graph.nodes if isinstance(getattr(n, "data", None), dict)
                for k in n.data}
    absent = frozenset(_keys(remote) - _keys(local) - us_columns(connection_url) - {"concept"})
    delta = _without_noise(diff(_snapshot(remote), local), _map_only(local) | _map_only(remote),
                           resources, absent,
                           frozenset(n.node_id for n in local.nodes if n.node_type == "study"))
    delta.ops = [op for op in delta.ops if not _same_number(op, remote)]
    if in_data:
        _without_new_form(delta, remote)
    names = {n.node_id: n.name for n in list(local.nodes) + list(remote.nodes)}
    owner = {**column_owners(remote), **column_owners(local)}
    part = {str(e.edge_target): str(e.edge_source) for g in (remote, local) for e in g.edges
            if e.edge_type == "has_property"}
    names.update({p: f"{names.get(part.get(p, u), u)} · {names.get(p, p)}"
                  for p, u in owner.items() if p in part})
    found = {"room": room, "graph_id": gid, "cursor": answer.get("cursor"),
             "connection_url": connection_url, "site": site,
             "local_em_json": local_path, "read": how, "base": base is not None,
             "base_doc": (base or {}).get("doc"), "base_cursor": (base or {}).get("cursor"),
             "not_here": list((base or {}).get("not_here") or []),
             "names": names}
    from .room_checks import ambiguous_numbers
    found["ambiguous_numbers"] = ambiguous_numbers(connection_url, site)
    if base is None:
        changes = [op for op in delta.ops if op.get("op") == "update_field"]
        room_only = [op for op in delta.ops if op.get("op") in ("remove_node", "remove_edge")]
        delta.ops = []                                    # without a base no field is sent
        found.update({"delta": delta, "send_fields": [],
                      "new_nodes": [names.get(n.get("id"), n.get("id")) for n in delta.nodes],
                      "new_edges": len(delta.edges),
                      "field_changes": [(names.get(op["node_id"], op["node_id"]), op["field"])
                                        for op in changes],
                      "room_only": len(room_only), "local_edits": [], "room_edits": [],
                      "conflicts": [], "removed_in_room": 0, "removed_here": 0,
                      "local_relations": []})
        return found
    base_graph, _bgid, _ = room_graph({"doc": base["doc"]}, workdir, "base.em.json")
    tw = three_way(delta, base_graph, remote, local, frozenset(base.get("not_here") or ()),
                   owner={**column_owners(base_graph), **owner})
    delta.nodes, delta.edges, delta.ops = tw["send_nodes"], tw["send_edges"], tw["send_fields"]
    label = lambda nid: names.get(nid, nid)
    known = {n.node_id for n in base_graph.nodes}
    # a column filled in here: a new property of a unit the room already has
    filled = [n.get("id") for n in tw["send_nodes"] if owner.get(n.get("id")) in known]
    edits = [(label(op["node_id"]), "value" if op["node_id"] in owner else op["field"])
             for op in tw["send_fields"]]
    edits += [(label(p), "value") for p in filled]
    edits += [(label(r["id"]), "value") for r in tw["send_property_removals"]]
    found["columns_at_risk"] = _columns_at_risk(found, tw, local, remote, owner, label)
    found.update({
        "delta": delta, "send_fields": tw["send_fields"],
        "new_nodes": [label(n.get("id")) for n in tw["send_nodes"] if n.get("id") not in filled],
        "new_edges": len(tw["send_edges"]),
        "local_edits": list(dict.fromkeys(edits)),
        "send_property_removals": tw["send_property_removals"],
        "room_edits": [(label(op["node_id"]), op["field"]) for op in tw["room_fields"]],
        "conflicts": [dict(c, name=label(c["node_id"])) for c in tw["conflicts"]],
        "field_changes": [(label(op["node_id"]), op["field"]) for op in tw["room_fields"]],
        "removed_in_room": tw["removed_in_room"], "removed_here": tw["removed_here"],
        "room_only": tw["room_added"],
        "local_relations": [(label(a), k, label(b)) for a, k, b in tw["local_relations"]],
        "send_removals": tw["send_removals"],
        "removed_relations": [(label(r["triple"][0]), r["triple"][1], label(r["triple"][2]))
                              for r in tw["send_removals"]]})
    return found


def _columns_at_risk(found: Dict[str, Any], tw: Dict[str, Any], local, remote,
                     owner: Dict[str, str], label) -> List[Dict[str, Any]]:
    """Per unit with something unsent, each column the room says otherwise:
    the cell of the database, to put back if the pull replaces it."""
    from modules.s3dgraphy.sync import graph_ingestor as GI
    from .room_changes import _local_units
    touched = [op["node_id"] for op in tw["send_fields"]] + [c["node_id"] for c in tw["conflicts"]]
    units = {owner.get(n, n) for n in touched} | {owner[r["id"]] for r in tw["send_property_removals"]}
    if not units:
        return []
    cells = _local_units(found["connection_url"], found["site"])
    GI.hydrate_row_fields_from_data(remote)
    room = {n.node_id: (getattr(n, "attributes", None) or {}) for n in remote.nodes}
    out = []
    for uid in sorted(units):
        row, says = cells.get(uid), room.get(uid) or {}
        for col, there in says.items():
            if row is None or col not in row or col in ("rapporti", "sito", "node_uuid") \
                    or "data." + col in (DERIVED_FIELDS | RETIRED_FIELDS) \
                    or there in (None, "") or _equal(row[col], there) \
                    or GI._values_equal(col, row[col], there):
                continue
            out.append({"node_uuid": uid, "name": label(uid), "field": "data." + col,
                        "local": row[col], "room": there})
    return out


def _value(nodes: Dict[str, Dict[str, Any]], nid: str, field: str):
    node = nodes.get(nid)
    if node is None:
        return None
    if field.startswith("data."):
        return (node.get("data") or {}).get(field[5:])
    return node.get(field)


def _equal(a, b) -> bool:
    """Same value: empty is empty, 2 is 2.0, otherwise as JSON."""
    if a in (None, "", [], {}) and b in (None, "", [], {}):
        return True
    if not isinstance(a, bool) and not isinstance(b, bool):
        try:
            return float(a) == float(b)
        except (TypeError, ValueError):
            pass
    try:
        return json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)
    except (TypeError, ValueError):
        return a == b


_CONCEPT = "data.concept"


def three_way(delta, base_graph, room, local, not_here: frozenset = frozenset(),
              owner: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Each difference between the room and the local site (``delta``: what
    turns the room into the local site), given its author by the base.
    ``not_here``: what the last pull left in the room on purpose — absent
    here, never removed here."""
    # ``owner``: {property: unit} of the properties that say a column. The unit
    # is their record: a property the base does not have was an empty cell.
    from s3dgraphy.em.write import _snapshot
    owner = owner or {}
    b_nodes, b_edges = _snapshot(base_graph)
    r_nodes, r_edges = _snapshot(room)
    l_nodes, _l = _snapshot(local)
    r_triple = {eid: triple for triple, eid in r_edges.items()}
    rows = {nid for nid, p in l_nodes.items() if (p.get("data") or {}).get("node_uuid")}
    out = {"send_nodes": [], "send_edges": [], "send_fields": [], "room_fields": [],
           "conflicts": [], "removed_in_room": 0, "removed_here": 0, "room_added": 0,
           "local_relations": [], "send_removals": [], "send_property_removals": []}
    for n in delta.nodes:
        if n.get("id") in b_nodes:
            out["removed_in_room"] += 1        # it was in the base: the room removed it
        else:
            out["send_nodes"].append(n)
    for e in delta.edges:
        triple = (e.get("source"), e.get("edge_type"), e.get("target"))
        if triple in b_edges:
            out["removed_in_room"] += 1
        else:
            out["send_edges"].append(e)
            if triple[0] in rows and triple[2] in rows:
                out["local_relations"].append(triple)
    # The concept of a value depends on who has the thesaurus installed for
    # s3dgraphy: alone it is nobody's edit, it goes with the value it is of.
    edited = {op["node_id"] for op in delta.ops
              if op.get("op") == "update_field" and op["field"] != _CONCEPT}
    for op in delta.ops:
        kind = op.get("op")
        if kind == "update_field":
            nid, field = op["node_id"], op["field"]
            if field == _CONCEPT and nid not in edited:
                continue
            here = None if op.get("remove") else op.get("value")
            there, was = _value(r_nodes, nid, field), _value(b_nodes, nid, field)
            if nid not in b_nodes and owner.get(nid) not in b_nodes:
                out["room_fields"].append(op)            # no common ancestor: shown, not sent
            elif _equal(there, was) and not _equal(here, was):
                out["send_fields"].append(op)            # changed here only
            elif _equal(here, was):
                out["room_fields"].append(op)            # changed in the room only
            else:
                out["conflicts"].append({"node_id": nid, "field": field, "here": here,
                                         "room": there, "base": was})
        elif kind == "remove_node":
            gone = op.get("id") in b_nodes and op.get("id") not in not_here
            out["removed_here" if gone else "room_added"] += 1
            if gone and op.get("id") in owner and owner[op["id"]] in l_nodes:
                # a cell emptied here: its property goes, its record stays
                if r_nodes.get(op["id"]) == b_nodes.get(op["id"]):
                    out["send_property_removals"].append({"op": "remove_node", "id": op["id"]})
                else:
                    out["conflicts"].append({
                        "node_id": op["id"], "field": "data.value", "here": None,
                        "room": _value(r_nodes, op["id"], "data.value"),
                        "base": _value(b_nodes, op["id"], "data.value")})
        elif kind == "remove_edge":
            triple = r_triple.get(op.get("id"))
            gone = (triple in b_edges and triple[0] not in not_here
                    and triple[2] not in not_here and "|".join(triple or ()) not in not_here)
            out["removed_here" if gone else "room_added"] += 1
            if gone and triple[0] in rows and (
                    triple[2] in rows or str(triple[2]).startswith("checklist_doc_")):
                # (or an entry of its checklist, changed or taken off here)
                # a relation between two units removed here: a local edit
                # like any other, sent with the others (a unit deleted here
                # is only reported — removing it from a shared room is not
                # done on its own)
                out["send_removals"].append({"op": "remove_edge", "id": op.get("id"),
                                             "triple": triple})
    # and with the value it stays: a value in conflict, or changed in the room
    # only, would otherwise get the concept of the other word
    held = {x["node_id"] for x in out["conflicts"] + out["room_fields"]
            if x.get("field") == "data.value"}
    out["send_fields"] = [op for op in out["send_fields"]
                          if op["field"] != _CONCEPT or op["node_id"] not in held]
    return out


def push_new(found: Dict[str, Any], *, node: str, room: str, token: str,
             me: Iterable[str] = ()) -> Dict[str, Any]:
    """Send what a ``contribution`` found: new records and relations, local
    field edits and relation removals. Idempotent on the node's side.

    The node's answer is read record by record (``room_outcome``): ``rows``
    says what it refused or decided otherwise and why, and the base moves by
    the operations it took — before 5.26.3 one refusal kept it from moving at
    all. ``me``: the sender's identities (ORCID), so that replacing one's own
    earlier value is not shown as a conflict."""
    from s3dgraphy.room_import import node as nodeio
    me = [m for m in me if m]
    delta = found["delta"]
    uploaded = 0
    provenance = None
    new_files = [n for n in delta.nodes if n.get("node_type") == "resource"
                 and os.path.isfile(str((n.get("data") or {}).get("url") or ""))]
    if new_files and found.get("connection_url"):
        # each new file WITH its story (POST …/objects): the upload below then
        # finds the bytes in the room and sends nothing
        try:
            from .media_provenance import deposit_nodes
            provenance = deposit_nodes(new_files, found["connection_url"], found["site"],
                                       node=node, room=room, token=token,
                                       lot_name=f"pyArchInit · Send changes {time.strftime('%Y-%m-%d')}")
        except Exception as e:  # noqa: BLE001 — the stories never stop the send
            provenance = {"error": f"{type(e).__name__}: {e}"}
    for n in delta.nodes:
        data = n.get("data") or {}
        local = str(data.get("url") or "")
        if n.get("node_type") == "resource" and local and os.path.isfile(local):
            # the bytes first, then the node that points at them
            from s3dgraphy.room_import.inventory import media_type_for
            put = nodeio.upload_asset(node_base(node), room, local, None,
                                      media_type_for(local), token)
            data["url"] = put["url"]
            data["checksum"] = f"sha256:{put['sha256']}"
            data["addresses"] = [{"locator": local}]
            n["data"] = data
            uploaded += 0 if put.get("already") else 1
    ops: List[Dict[str, Any]] = [{"op": "add_node", "id": n["id"], "node": n} for n in delta.nodes]
    ops += [{"op": "add_edge", "id": e["id"], "source": e["source"], "target": e["target"],
             "edge_type": e["edge_type"]} for e in delta.edges]
    fields = []
    for op in found.get("send_fields") or []:      # local edits: only with a base
        f = {"op": "update_field", "node_id": op["node_id"], "field": op["field"]}
        if op.get("remove"):
            f["remove"] = True
        else:
            f["value"] = op.get("value")
        fields.append(f)
    ops += fields
    removals = [{"op": "remove_edge", "id": r["id"]} for r in found.get("send_removals") or []]
    removals += [{"op": "remove_node", "id": r["id"]}
                 for r in found.get("send_property_removals") or []]
    ops += removals
    if not ops:
        return {"applied": 0, "refused": [], "requests": 0, "uploaded": 0, "fields": 0,
                "removals": 0, "rows": [], "harmless": 0}
    from .room_outcome import outcome, post_ops
    sent = post_ops(node_base(node), token, room, ops, graph_id=found["graph_id"])
    told = outcome(ops, sent["refused"], sent["conflicts"], names=found.get("names"),
                   triples={r["id"]: tuple(r["triple"]) for r in found.get("send_removals") or []},
                   me=me)
    sent["rows"] = told["rows"]
    sent["harmless"] = told["harmless"]
    sent["refused"] = [r for r in told["rows"] if r["result"] == "refused"]
    sent["uploaded"] = uploaded
    sent["provenance"] = provenance
    sent["fields"] = len(fields)
    sent["removals"] = len(removals)
    if found.get("base") and found.get("connection_url"):
        # the base moves by what the room TOOK — not to the room, which may
        # hold others' changes not yet pulled, and not by what it refused,
        # which stays a local edit to look at
        from . import room_state
        room_state.save(found["connection_url"], found["site"], node, room,
                        room_state.advance(found["base_doc"], found["graph_id"], told["accepted"],
                                           author=me[0] if me else "pyarchinit"),
                        found.get("base_cursor"), how="send", not_here=found.get("not_here"))
        sent["base_saved"] = True
    return sent
