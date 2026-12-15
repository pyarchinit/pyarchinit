"""What the room did with what was sent, record by record.

The node answers a batch of operations with ``applied``, ``refused`` (one entry
per operation it did not take: ``op``, ``id``, ``reason``, sometimes ``code``)
and ``conflicts`` (a field where a value with a clock lost: whose, when, which
value). Until 5.26 pyArchInit showed only the counts, and any refusal kept the
base from moving at all. Here each answer becomes a row a person can read —
which record, what (a field, a relation, a new record), what happened and why —
and the operations the room did take are told apart from those it did not, so
the base moves by exactly the first.

* ``idempotent`` / ``already removed, not older`` are not errors: the room
  already had it. Counted, not listed; taken into the base.
* An ``update_field`` refusal carries no id (the operation names its node in
  ``node_id``): it is placed by the node the reason names («node 'x' is not
  here»). When it names none, it is listed without a record, and NO field edit
  of that send goes into the base — they stay local edits; the ones that did
  land are then equal here and in the room, and nothing is sent twice.
* A conflict where the loser is the sender (an edit of yesterday replaced by
  today's) is not news and is left out.

Qt-free, language-free: the window words the rows (``gui/stratigraph_outcome_dialog``).
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, Iterable, List, Optional

#: Refusals that mean «the room already has it».
HARMLESS = ("idempotent", "already removed, not older")

_NODE_IN_REASON = re.compile(r"node '([^']+)'")
_FIELD_IN_REASON = re.compile(r"(?<![\w.])((?:data\.)?[A-Za-z_][\w]*)(?=\s+'|\s+of\b|'| is not)")


def post_ops(node: str, token: Optional[str], room: str, ops: List[Dict[str, Any]], *,
             graph_id: Optional[str] = None, timeout: float = 120.0) -> Dict[str, Any]:
    """``POST …/ops`` in parts, like ``s3dgraphy.room_import.node.send_ops``,
    keeping also the node's ``conflicts`` (send_ops drops them)."""
    from s3dgraphy.room_import import node as nodeio
    out: Dict[str, Any] = {"applied": 0, "refused": [], "conflicts": [], "requests": 0}
    url = nodeio._url(node, f"/v1/rooms/{urllib.parse.quote(room, safe='')}/ops")
    for start in range(0, len(ops), nodeio.OPS_PER_REQUEST):
        batch: Dict[str, Any] = {"ops": ops[start:start + nodeio.OPS_PER_REQUEST]}
        if graph_id:
            batch["graph_id"] = graph_id
        request = urllib.request.Request(
            url, data=json.dumps(batch, ensure_ascii=False).encode("utf-8"), method="POST",
            headers=nodeio._json_headers(token, json_body=True))
        answer = nodeio._call(request, timeout) or {}
        out["applied"] += int(answer.get("applied") or 0)
        out["refused"] += list(answer.get("refused") or [])
        out["conflicts"] += list(answer.get("conflicts") or [])
        out["requests"] += 1
    return out


def reason_key(reason: Any, code: Any = None) -> str:
    """A family for a refusal reason, for the window to word: harmless, stale,
    gone, field, lang, permission, model, other."""
    text = str(reason or "")
    low = text.lower()
    if text in HARMLESS:
        return "harmless"
    if text == "stale" or text == "tie-value":
        return "stale"
    if "is not here" in low or "removed" in low and "node" in low:
        return "gone"
    if "not an addressable field" in low:
        return "field"
    if "language tag" in low or "data.lang" in low:
        return "lang"
    if code in (401, 403) or any(w in low for w in ("permission", "not allowed to", "role",
                                                   "editor", "read-only", "forbidden")):
        return "permission"
    if any(w in low for w in ("datamodel", "edge type", "not allowed between", "unknown node type")):
        return "model"
    return "other"


def _target(op: Dict[str, Any], names: Dict[str, str], triples: Dict[str, tuple]) -> Dict[str, Any]:
    """Which record, and what of it, an operation is about."""
    kind = op.get("op")
    label = lambda nid: names.get(nid, nid) if nid else ""        # noqa: E731
    if kind == "add_node":
        nid = op.get("id") or (op.get("node") or {}).get("id")
        return {"record": label(nid), "node_id": nid, "what": "new_record"}
    if kind == "update_field":
        field = str(op.get("field") or "")
        return {"record": label(op.get("node_id")), "node_id": op.get("node_id"),
                "what": "field", "field": field[5:] if field.startswith("data.") else field}
    if kind in ("add_edge", "remove_edge"):
        src, etype, tgt = (op.get("source"), op.get("edge_type"), op.get("target"))
        if not src and op.get("id") in triples:
            src, etype, tgt = triples[op["id"]]
        return {"record": label(src), "node_id": src,
                "what": "relation" if kind == "add_edge" else "relation_removed",
                "relation": f"{etype or '?'} {label(tgt)}".strip()}
    return {"record": label(op.get("id")), "node_id": op.get("id"), "what": kind or "?"}


def outcome(ops: List[Dict[str, Any]], refused: Iterable[Dict[str, Any]],
            conflicts: Iterable[Dict[str, Any]] = (), *, names: Optional[Dict[str, str]] = None,
            triples: Optional[Dict[str, tuple]] = None, me: Iterable[str] = ()) -> Dict[str, Any]:
    """``{rows, accepted, harmless, refused, unplaced}``.

    ``rows``: one per refusal and per conflict that is news, each
    ``{record, what, field|relation, result, reason_key, reason, who, when, value}``
    with ``result`` refused / replaced (the sent value replaced someone's) /
    kept_room (the room kept its value). ``accepted``: the operations of
    ``ops`` the room took (or already had) — what moves the base."""
    names, triples = dict(names or {}), dict(triples or {})
    mine = {str(x) for x in me if x}
    by_id = {str(op.get("id")): op for op in ops
             if op.get("op") != "update_field" and op.get("id")}
    fields_of: Dict[str, List[Dict[str, Any]]] = {}
    for op in ops:
        if op.get("op") == "update_field":
            fields_of.setdefault(str(op.get("node_id")), []).append(op)
    rows: List[Dict[str, Any]] = []
    rejected: set = set()                     # id() of the operations not taken
    harmless = unplaced = 0
    conflicts = list(conflicts or [])
    # a field the room kept (stale, tie) comes back twice: as a refusal
    # without an id and as a conflict that names node and field — the
    # conflict says it, once
    lost = sum(1 for c in conflicts if not c.get("applied"))
    for r in refused or []:
        reason, code = r.get("reason"), r.get("code")
        key = reason_key(reason, code)
        if key == "harmless":
            harmless += 1
            continue
        if key == "stale" and lost and r.get("op") in ("update_field", None) and not r.get("id"):
            lost -= 1
            continue
        row = {"result": "refused", "reason_key": key, "reason": str(reason or ""),
               "who": "", "when": "", "value": None}
        if r.get("op") == "update_field" or (r.get("op") is None and not r.get("id")):
            m = _NODE_IN_REASON.search(str(reason or ""))
            hit = fields_of.get(m.group(1)) if m else None
            if not hit and not m:
                # no node in the reason: the field it names, when exactly
                # one field edit of this send not yet placed has it
                # («data.lang 'italiano' is not a language tag», measured on
                # the dev-stack, 15 Dec 2026)
                named = {f for f in _FIELD_IN_REASON.findall(str(reason or ""))}
                named |= {"data." + f for f in named if not f.startswith("data.")}
                cands = [op for ops_ in fields_of.values() for op in ops_
                         if op.get("field") in named and id(op) not in rejected]
                hit = cands if len(cands) == 1 else None
            if hit:
                for op in hit:
                    rejected.add(id(op))
                    rows.append(dict(row, **_target(op, names, triples)))
            else:
                unplaced += 1
                nid = m.group(1) if m else None
                rows.append(dict(row, record=names.get(nid, nid or ""), node_id=nid,
                                 what="field", field=""))
            continue
        op = by_id.get(str(r.get("id")))
        if op is not None:
            rejected.add(id(op))
            rows.append(dict(row, **_target(op, names, triples)))
        else:
            rows.append(dict(row, **_target({"op": r.get("op"), "id": r.get("id")}, names, triples)))
    for c in conflicts:
        applied = bool(c.get("applied"))
        loser, winner = c.get("loser") or {}, c.get("winner") or {}
        if applied and (str(loser.get("by") or "") in mine
                        or (loser.get("by") and loser.get("by") == winner.get("by"))):
            continue                          # one's own earlier value: not news
        field = str(c.get("field") or "")
        rows.append({"record": names.get(c.get("node_id"), c.get("node_id") or ""),
                     "node_id": c.get("node_id"), "what": "field",
                     "field": field[5:] if field.startswith("data.") else field,
                     "result": "replaced" if applied else "kept_room",
                     "reason_key": "conflict", "reason": str(c.get("reason") or ""),
                     "who": str((loser if applied else winner).get("by") or ""),
                     "when": str((loser if applied else winner).get("at") or ""),
                     "value": c.get("loser_value")})
        if not applied:
            for op in fields_of.get(str(c.get("node_id")), []):
                if op.get("field") == c.get("field"):
                    rejected.add(id(op))
    accepted = [op for op in ops if id(op) not in rejected
                and not (unplaced and op.get("op") == "update_field")]
    return {"rows": rows, "accepted": accepted, "harmless": harmless,
            "refused": sum(1 for r in rows if r["result"] == "refused"), "unplaced": unplaced}


def names_from_em_json(path: Optional[str]) -> Dict[str, str]:
    """Node id → name of an em.json (the one a send just exported)."""
    try:
        with open(str(path), encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError, TypeError):
        return {}
    graphs = doc.get("graphs") or {}
    sections = graphs.values() if isinstance(graphs, dict) else graphs
    out: Dict[str, str] = {}
    for section in sections:
        for n in (section or {}).get("nodes") or []:
            if isinstance(n, dict) and n.get("id"):
                out[str(n["id"])] = str(n.get("name") or n["id"])
    return out
