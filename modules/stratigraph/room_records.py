"""What the graph cannot say yet of a pyArchInit record, in the room.

The export writes every column the mapping of em-profiles knows as nodes and
edges (property, place, epoch, sample…). The columns the mapping still leaves
out — most of the masonry sheet, the ICCD catalogue numbers, the dating
elements… — have no node to live in: without them a room rebuilt elsewhere
would lose them (measured 29 Dec 2026: about 50 columns). Here ONLY those join
the unit's ``data``. Nothing is listed by hand: a column joins when
s3dgraphy's own reader (``unit_row.RowReader``) does not give it back from the
graph, so each column mapped upstream leaves ``data`` by itself, and with the
last one this module can go (E.D.: nothing stays in ``node.data``).

Qt-free.
"""
from __future__ import annotations

import datetime
import decimal
import json
from typing import Any, Dict, List

#: never travel: the local key, what the graph already carries as identity,
#: and PostgreSQL's activity bookkeeping (its triggers fill it on every write)
_NOT_SENT = frozenset({"id_us", "node_uuid", "sito",
                       "last_modified_by", "last_modified_timestamp"})


#: the node types a room gives pyArchInit's units (paradata rows aside: those
#: keep a few fields in ``data`` in both forms)
_UNIT_TYPES = frozenset({"US", "USD", "USVs", "USVn", "SF", "VSF", "RSF", "TSU", "BR",
                         "serSU", "serUSVn", "serUSVs", "serUSD"})


def us_columns(connection_url: str) -> set:
    """The columns this database's us_table has (SQLite and PostgreSQL)."""
    from sqlalchemy import create_engine, inspect
    return {c["name"] for c in inspect(create_engine(connection_url)).get_columns("us_table")}


def _plain(value: Any) -> Any:
    """A JSON value: Decimal → float, dates → ISO text, bytes skipped."""
    if isinstance(value, decimal.Decimal):
        return float(value)
    if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
        return value.isoformat()
    if isinstance(value, (bytes, bytearray, memoryview)):
        return None
    return value


def rapporti_of(graph, site: str = "") -> Dict[str, list]:
    """``{node_id: rapporti}`` a pull would write from the graph's edges."""
    from modules.s3dgraphy.sync import em_native_import as EN
    from modules.s3dgraphy.sync import graph_ingestor as GI
    GI.hydrate_row_fields_from_data(graph)
    trail = GI.footprint_chain_ids(graph)
    rows = EN.row_nodes(graph, GI._NON_STRAT_TYPES - GI._PARADATA_ROW_TYPES,
                        lambda n: GI._is_synthetic_node(n) or getattr(n, "node_id", None) in trail)
    names = EN.row_names(rows, getattr(graph, "edges", None) or [])
    areas = {nid: str((getattr(n, "attributes", None) or {}).get("area") or "1")
             for nid, (n, _t) in rows.items()}
    return EN.build_rapporti(graph, rows, names, site, areas)


def _said_by_the_graph(em_json: str) -> Dict[str, Dict[str, Any]]:
    """``{node_id: columns}`` as s3dgraphy reads them back from the file."""
    from s3dgraphy.container import load_container_file
    from s3dgraphy.nodes.stratigraphic_node import StratigraphicNode
    from s3dgraphy.unit_row import RowReader
    try:
        container, _ = load_container_file(em_json)
    except Exception:                               # noqa: BLE001 — not a whole em.json
        return {}
    out: Dict[str, Dict[str, Any]] = {}
    for graph in container.graphs.values():
        reader = RowReader(graph)
        relations = rapporti_of(graph)
        for node in graph.nodes:
            if isinstance(node, StratigraphicNode):
                nid = str(node.node_id)
                out[nid] = dict(reader.columns(node), rapporti=relations.get(nid))
    return out


#: columns the graph says since 5.34, with the name of their property: in a
#: unit's ``data`` only a room filled before has them (measured on a room
#: 5.33.5 made on the server of 29 Dec 2026)
_NOW_IN_THE_GRAPH = {
    "colore": "color", "consistenza": "texture", "formazione": "origin_type",
    "stato_di_conservazione": "conservation_state", "affidabilita": "certainty_level"}
_ONLY_BEFORE = frozenset(_NOW_IN_THE_GRAPH) | {
    "descrizione", "anno_scavo", "inclusi", "schedatore", "direttore_us", "responsabile_us",
    "criteri_distinzione", "modo_formazione", "componenti_organici", "componenti_inorganici",
    "osservazioni", "quota_abs", "quota_relativa", "lunghezza_max", "altezza_max",
    "larghezza_media", "profondita_max", "data_rilevazione", "data_rielaborazione"}


def keeps_records_in_data(doc: Dict[str, Any]) -> bool:
    """Whether a room was filled before 5.34, with the record in each unit's
    ``data``; now what the graph can say is nodes and edges.

    Such a room keeps its form: what goes there is written as it was, so a
    comparison shows the edits and not the change of form, and a colleague
    with an earlier pyArchInit goes on reading it.

    The place and the type are no sign: the room import moved them out of
    ``data`` already then. The units of each form are counted, so that one
    edit made by the other version does not turn a whole room."""
    graphs = (doc or {}).get("graphs") or {}
    before, now = set(), set()
    names = set(_names_of_the_properties())
    for graph in (graphs.values() if isinstance(graphs, dict) else graphs):
        said_by_a_node = set()
        for node in (graph or {}).get("nodes") or []:
            data = node.get("data") if isinstance(node, dict) else None
            if not isinstance(data, dict):
                continue
            if data.get("node_uuid") and str(node.get("node_type")) in _UNIT_TYPES:
                if any(data.get(c) not in (None, "", "[]") for c in _ONLY_BEFORE) \
                        or ("area" in data and "unita_tipo" in data):
                    before.add(node.get("id"))
            elif node.get("node_type") == "property" and (
                    str(node.get("name")) in names or str(data.get("property_type")) in names):
                said_by_a_node.add(node.get("id"))
        now |= {e.get("source") for e in (graph or {}).get("edges") or []
                if e.get("target") in said_by_a_node and e.get("edge_type") == "has_property"}
    return len(before) > len(now)


def _names_of_the_properties() -> List[str]:
    """How the mapping calls the properties of ``_ONLY_BEFORE``."""
    try:
        from s3dgraphy.unit_row import property_columns
        said = property_columns()
        return [said[c][0] for c in _ONLY_BEFORE if c in said]
    except Exception:                               # noqa: BLE001 — no mapping: the known ones
        return list(_NOW_IN_THE_GRAPH.values())


def checklists_in_records(graph, doc: Dict[str, Any]) -> None:
    """For a room filled before 5.34: the checklist stays in the record.

    s3dgraphy moves it onto documents when it loads the file, and there a
    document named after one unit is shared by the others: a reference
    written on that unit would be read on all of them. The import that made
    the room had already moved the plain ones there: a record without the
    column takes them from its own documents."""
    from s3dgraphy.documentation_checklist import YES
    raw = (doc or {}).get("graphs") or {}
    said = {}
    for one in (raw.values() if isinstance(raw, dict) else raw):
        entries, units = {}, {}
        for node in (one or {}).get("nodes") or []:
            data = node.get("data") if isinstance(node, dict) else None
            data = data if isinstance(data, dict) else {}
            if data.get("node_uuid"):
                units[str(node.get("id"))] = data.get("documentazione")
            elif node.get("node_type") == "document" and "_doc_" in str(node.get("id")):
                entries[str(node.get("id"))] = str(node.get("name") or "")
        ticked = {}
        for edge in (one or {}).get("edges") or []:
            if edge.get("edge_type") == "has_documentation" and entries.get(str(edge.get("target"))):
                found = ticked.setdefault(str(edge.get("source")), [])
                entry = [entries[str(edge.get("target"))], YES["it"]]
                if entry not in found:
                    found.append(entry)
        said.update({u: cell or str(ticked[u]) for u, cell in units.items() if cell or u in ticked})
    gone = set()
    for node in graph.nodes:
        data = getattr(node, "data", None)
        if str(node.node_id) in said and isinstance(data, dict):
            data["documentazione"] = said[str(node.node_id)]
        elif isinstance(data, dict) and data.get("node_uuid"):
            continue
        elif ((node.node_type == "document" and "_doc_" in str(node.node_id))
              or str(getattr(node, "description", "") or "").startswith("pyArchInit documentation, ")):
            gone.add(node.node_id)
    graph.nodes = [n for n in graph.nodes if n.node_id not in gone]
    graph.edges = [e for e in graph.edges
                   if e.edge_source not in gone and e.edge_target not in gone]
    if hasattr(graph, "invalidate_indices"):
        graph.invalidate_indices()


def drop_study_properties(em_json: str) -> int:
    """For a room that keeps its records in ``data``: without the properties
    of the STUDY (its position, its date), which are nodes since s3dgraphy
    dev253 and which a pyArchInit before 5.34 would take for records."""
    with open(em_json, encoding="utf-8") as fh:
        doc = json.load(fh)
    graphs = doc.get("graphs") or {}
    dropped = 0
    for g in (graphs.values() if isinstance(graphs, dict) else graphs):
        kinds = {n.get("id"): n for n in g.get("nodes") or []}
        gone = {e["target"] for e in g.get("edges") or []
                if e.get("edge_type") == "has_property"
                and (kinds.get(e.get("source")) or {}).get("node_type") in ("graph", "study")
                and not ((kinds.get(e.get("target")) or {}).get("data") or {}).get("node_uuid")}
        if gone:
            g["nodes"] = [n for n in g["nodes"] if n.get("id") not in gone]
            g["edges"] = [e for e in g["edges"]
                          if e.get("target") not in gone and e.get("source") not in gone]
            dropped += len(gone)
    if dropped:
        with open(em_json, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, ensure_ascii=False)
    return dropped


def add_unit_records(em_json: str, connection_url: str, site: str, *,
                     whole: bool = False) -> Dict[str, int]:
    """Add to the units' ``data``, in the exported em.json, the columns the
    graph does not say. ``whole``: every column, for a room that keeps its
    records in ``data`` (:func:`keeps_records_in_data`)."""
    from sqlalchemy import create_engine, text

    said = {} if whole else _said_by_the_graph(em_json)

    with open(em_json, encoding="utf-8") as fh:
        doc = json.load(fh)
    graphs = doc.get("graphs") or {}
    graphs = list(graphs.values()) if isinstance(graphs, dict) else list(graphs)
    with create_engine(connection_url).connect() as conn:
        result = conn.execute(text("SELECT * FROM us_table WHERE sito = :s"), {"s": site})
        keys = list(result.keys())
        rows = {str(r[keys.index("node_uuid")]): dict(zip(keys, r)) for r in result
                if r[keys.index("node_uuid")]}
    report = {"units": 0, "fields": 0}
    for graph in graphs:
        for node in graph.get("nodes") or []:
            data = node.get("data")
            if not isinstance(data, dict):
                continue
            row = rows.get(str(data.get("node_uuid") or ""))
            if row is None:
                continue
            added = 0
            says = said.get(str(node.get("id")), {})
            for col, value in row.items():
                if col in _NOT_SENT or col in data or says.get(col) not in (None, ""):
                    continue
                value = _plain(value)
                if value in (None, "", "[]"):
                    continue
                data[col] = value
                added += 1
            if says and row.get("d_stratigrafica") and "interpretazione" in data \
                    and "d_stratigrafica" not in data \
                    and str(row["d_stratigrafica"]) == str(data["interpretazione"]):
                # equal on purpose: without it the reader takes the definition
                # for one the importer made out of the interpretation
                data["d_stratigrafica"] = row["d_stratigrafica"]
                added += 1
            report["units"] += 1
            report["fields"] += added
    with open(em_json, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    return report
