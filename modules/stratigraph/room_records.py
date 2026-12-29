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
from typing import Any, Dict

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


def keeps_records_in_data(doc: Dict[str, Any]) -> bool:
    """Whether a room was filled before 5.34, with the whole record in each
    unit's ``data`` (``area`` and ``unita_tipo`` are there on every unit; now
    they are the graph's: a place, the node's type).

    Such a room keeps its form: what goes there is written as it was, so a
    comparison shows the edits and not the change of form, and a colleague
    with an earlier pyArchInit goes on reading it."""
    graphs = (doc or {}).get("graphs") or {}
    for graph in (graphs.values() if isinstance(graphs, dict) else graphs):
        for node in (graph or {}).get("nodes") or []:
            data = node.get("data") if isinstance(node, dict) else None
            if (isinstance(data, dict) and data.get("node_uuid")
                    and str(node.get("node_type")) in _UNIT_TYPES
                    and "area" in data and "unita_tipo" in data):
                return True
    return False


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
