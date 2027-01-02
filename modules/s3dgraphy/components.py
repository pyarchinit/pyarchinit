"""I componenti di un'unità: i laterizi, la pietra, il legante di un muro.

Dalla dev256 s3dgraphy li scrive come nodi propri (``COMP``, ``serCOMP``,
``COMPD``, ``serCOMPD``), legati all'unità con ``is_part_of``. Derivano dalla
classe delle unità stratigrafiche, ma non sono unità: le loro caratteristiche
sono colonne della scheda del muro, e non fanno né una scheda né un conteggio.

Senza Qt, e vale anche con una s3dgraphy che non li conosce.
"""
from __future__ import annotations

from typing import Any, Dict

COMPONENT_TYPES = frozenset({"COMP", "serCOMP", "COMPD", "serCOMPD"})


def is_component(node: Any) -> bool:
    return getattr(node, "node_type", None) in COMPONENT_TYPES


def unit_of_components(graph: Any) -> Dict[str, str]:
    """``{componente: unità di cui è parte}``."""
    parts = {n.node_id for n in getattr(graph, "nodes", None) or [] if is_component(n)}
    out: Dict[str, str] = {}
    for e in (getattr(graph, "edges", None) or []) if parts else ():
        if e.edge_type == "is_part_of" and e.edge_source in parts:
            out.setdefault(e.edge_source, e.edge_target)
    return out
