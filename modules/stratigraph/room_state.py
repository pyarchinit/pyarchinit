"""What pyArchInit and a room last agreed on: the BASE of a three-way compare,
and the cursor to read only what arrived since.

Without a base, a field that differs between the local site and the room says
nothing about WHO changed it: it could be a local edit or a colleague's, so it
was shown and never sent; a relation only one side has could be an addition
here or a removal there. With the room as it was at the last sync (pull, or
send), each difference has an author:

* changed here only → a local edit, which can be sent;
* changed in the room only → the room's, which the pull brings;
* changed on both sides, differently → a conflict, shown;
* present in the base, gone on one side → removed there, not added here.

The base lives in ``<PYARCHINIT_HOME>/stratigraph_rooms/<key>/`` (``base.em.json``
and ``state.json``), one per database + site + node + room. It moves only at a
sync point: after a pull, to the room that was pulled; after a send, by what was
sent — NOT to the room's current state, which may hold others' changes not yet
pulled (taking them in would make them look like local edits to undo).

The base itself — where it lives, how the room is read from it (``GET
…/ops?after=``, applied with ``s3dgraphy.api.apply_op``; the whole document
when the node cannot serve the cursor), how it moves by what was sent — is
``s3dgraphy.room_base`` since 1.6.0.dev196 (ExtendedMatrix/s3Dgraphy#46, this
module's code made generic). What stays here is pyArchInit's: the key
(database without password, site, node, room), a base dropped when the site has
no rows any more, the clock a sent edit takes in the base, the log of what a
pull overwrote, the rooms with work waiting.

Qt-free.
"""
from __future__ import annotations

import datetime
import json
import os
from typing import Any, Dict, List, Optional, Tuple

from s3dgraphy import room_base as RB


# ── where the base lives ─────────────────────────────────────────────────────

def _database_identity(connection_url: str) -> str:
    """The database, without its password (the base folder is named from it)."""
    try:
        from sqlalchemy.engine import make_url
        url = make_url(connection_url)
        if url.get_backend_name() == "sqlite":
            return "sqlite:" + os.path.abspath(url.database or "")
        return url.render_as_string(hide_password=True)
    except Exception:                                       # noqa: BLE001
        return str(connection_url).split("@")[-1]


def _home(home: Optional[str] = None) -> str:
    return home or os.environ.get("PYARCHINIT_HOME") or os.path.join(os.path.expanduser("~"), "pyarchinit_5")


def _store(home: Optional[str] = None) -> "RB.BaseStore":
    return RB.BaseStore(os.path.join(_home(home), "stratigraph_rooms"))


def _key(connection_url: str, site: str, node: str, room: str) -> Tuple[str, ...]:
    """The same key (and so the same folder) as before 5.27.1: bases saved by
    earlier versions are still found."""
    return (_database_identity(connection_url), site, node.rstrip("/"), room)


def state_dir(connection_url: str, site: str, node: str, room: str, home: Optional[str] = None) -> str:
    return _store(home).folder(_key(connection_url, site, node, room))


def load(connection_url: str, site: str, node: str, room: str,
         home: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """``{doc, cursor, saved_at, …}`` of the last sync, or None."""
    return _store(home).load(_key(connection_url, site, node, room))


def save(connection_url: str, site: str, node: str, room: str, doc: Dict[str, Any],
         cursor: Optional[str], *, how: str, home: Optional[str] = None,
         not_here: Optional[List[str]] = None) -> str:
    """Write the base (the document both sides agree on) and its cursor.
    ``not_here``: ids of the room the pull did not bring here on purpose (a
    generated continuity unit and its media): absent locally, not removed."""
    return _store(home).save(_key(connection_url, site, node, room), doc, cursor, how=how,
                             database=_database_identity(connection_url), site=site,
                             node=node, room=room, not_here=sorted(set(not_here or [])))


def forget(connection_url: str, site: str, node: str, room: str, home: Optional[str] = None) -> None:
    _store(home).forget(_key(connection_url, site, node, room))


# ── the room now, incrementally ──────────────────────────────────────────────

def _site_has_rows(connection_url: str, site: str) -> bool:
    try:
        from sqlalchemy import create_engine, text
        with create_engine(connection_url).connect() as conn:
            return conn.execute(text("SELECT 1 FROM us_table WHERE sito = :s LIMIT 1"),
                                {"s": site}).fetchone() is not None
    except Exception:                                       # noqa: BLE001
        return True                                         # cannot tell: keep the base


#: the section of a graph id (strict: an id the document lacks is None)
_section = RB.section_of


def ops_after(node: str, room: str, token: str, cursor: str) -> Dict[str, Any]:
    """Every page of ``GET …/ops?after=cursor``: ``{granted, cursor, operations, reason}``."""
    from .node_client import node_base
    return RB.ops_after(node_base(node), room, token, cursor)


def room_now(connection_url: str, site: str, *, node: str, room: str, token: str,
             home: Optional[str] = None) -> Tuple[Dict[str, Any], Optional[Dict[str, Any]], Dict[str, Any]]:
    """``(answer, base, how)``: the room as ``{doc, cursor}`` like
    ``GET …/document`` gives it, the base (None before the first sync), and how
    the room was read (``incremental`` with the count of operations, or ``full``
    with the reason)."""
    from .node_client import node_base
    base = load(connection_url, site, node, room, home)
    if base is not None and not _site_has_rows(connection_url, site):
        # a base for a site this database does not hold (recreated or emptied
        # under the same name): there is no common history any more
        forget(connection_url, site, node, room, home)
        base = None
    answer, how = RB.room_now(node_base(node), room, token, base)
    return answer, base, how


# ── moving the base by what was sent ─────────────────────────────────────────

def _just_after(ts: str) -> Optional[str]:
    try:
        moment = datetime.datetime.fromisoformat(ts.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=datetime.timezone.utc)
    moment = moment.astimezone(datetime.timezone.utc) + datetime.timedelta(milliseconds=1)
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def _clocked_for_base(doc: Dict[str, Any], graph_id: Optional[str],
                      ops: List[Dict[str, Any]], author: str) -> List[Dict[str, Any]]:
    """The sent ``update_field`` ops with the clock they take IN THE BASE.

    pyArchInit sends them unstamped: the node stamps them on arrival, and they
    win there. Applied unstamped to the base, an edit of a field that already
    has a clock in the room would be refused as stale, and would come back as
    «to send» at the next compare. So each takes, for the base only, the
    field's own clock plus one millisecond: newer than what the base holds,
    older than anything the node stamped since — when the feed replays the
    real operation (with the node's stamp) and any colleague's later one, they
    land on top in the order the room took them.

    A ``remove_edge`` likewise: unstamped, the library marks the relation
    removed with an EMPTY mark, which ``live_document`` does not read as
    removed — the relation would stay in the base. It takes the edge's own
    stamp plus one millisecond (the epoch when the edge has none)."""
    from s3dgraphy.crdt import field_clock
    section = _section(doc, graph_id) or {}
    nodes = {n.get("id"): n for n in section.get("nodes") or []}
    edges = {e.get("id"): e for e in section.get("edges") or []}
    out = []
    for op in ops:
        ts = None
        if op.get("ts"):
            pass
        elif op.get("op") == "update_field" and op.get("node_id") in nodes:
            clock = field_clock(nodes[op["node_id"]], str(op.get("field") or ""))
            ts = _just_after(clock.ts) if clock.ts else None
        elif op.get("op") == "remove_edge" and op.get("id") in edges:
            attrs = edges[op["id"]].get("attributes") or {}
            own = attrs.get("modified_at") or attrs.get("created_at")
            ts = (_just_after(str(own)) if own else None) or "1970-01-01T00:00:00.001Z"
        out.append({**op, "ts": ts, "author": author} if ts else op)
    return out


def advance(doc: Dict[str, Any], graph_id: Optional[str], ops: List[Dict[str, Any]],
            *, author: str = "pyarchinit") -> Dict[str, Any]:
    """The base plus what was just sent (``add_node``, ``add_edge``,
    ``update_field``, ``remove_edge``), applied as the room applies them
    (``s3dgraphy.room_base.advance``). The cursor does not move: the room's
    log replays the same operations on top, idempotently."""
    return RB.advance(doc, _clocked_for_base(doc, graph_id, ops, author), graph_id=graph_id)


# ── what a pull overwrote, and putting it back ───────────────────────────────
#
# A confirmed pull lets the room win a conflict, or replaces a local edit not
# yet sent. The local value is not lost: it is written here first, one JSON
# line per field, and ``restore_overwritten`` puts back those of the last pull
# — they become local edits again, to send or to drop. (The idea of keeping
# the superseded value next to the one that replaced it comes from
# gogoymh/git-ontology-agent's «prev / corrects», MIT; no code taken.)

def _log_path(connection_url: str, site: str, node: str, room: str, home: Optional[str] = None) -> str:
    return os.path.join(state_dir(connection_url, site, node, room, home), "overwritten.jsonl")


def log_overwritten(connection_url: str, site: str, node: str, room: str,
                    entries: List[Dict[str, Any]], home: Optional[str] = None) -> str:
    """Append ``entries`` (``{node_uuid, name, field, local, room}``) as one pull."""
    if not entries:
        return ""
    path = _log_path(connection_url, site, node, room, home)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(path, "a", encoding="utf-8") as fh:
        for e in entries:
            fh.write(json.dumps(dict(e, pull=stamp, room_id=room, restored=False),
                                ensure_ascii=False, default=str) + "\n")
    return stamp


def overwritten(connection_url: str, site: str, node: str, room: str,
                home: Optional[str] = None) -> List[Dict[str, Any]]:
    """The entries of the LAST pull that overwrote something, not yet restored."""
    try:
        with open(_log_path(connection_url, site, node, room, home), encoding="utf-8") as fh:
            entries = [json.loads(line) for line in fh if line.strip()]
    except (OSError, ValueError):
        return []
    if not entries:
        return []
    last = entries[-1]["pull"]
    return [e for e in entries if e["pull"] == last and not e.get("restored")]


def _column_of(field: str, columns: set) -> Optional[str]:
    """The us_table column a node field is: ``data.X`` → X; the description of
    a record-born unit is its d_stratigrafica."""
    if field.startswith("data."):
        return field[5:] if field[5:] in columns else None
    if field == "description" and "d_stratigrafica" in columns:
        return "d_stratigrafica"
    return None


def restore_overwritten(connection_url: str, site: str, node: str, room: str,
                        home: Optional[str] = None) -> Dict[str, Any]:
    """Put back the local values the last pull overwrote."""
    from sqlalchemy import create_engine, inspect, text
    todo = overwritten(connection_url, site, node, room, home)
    if not todo:
        return {"restored": 0, "skipped": []}
    engine = create_engine(connection_url)
    columns = {c["name"] for c in inspect(engine).get_columns("us_table")}
    restored, skipped = 0, []
    with engine.begin() as conn:
        for e in todo:
            col = _column_of(e["field"], columns)
            if col is None:
                skipped.append(f"{e.get('name')} · {e['field']}")
                continue
            value = e.get("local")
            if isinstance(value, (list, dict)):
                value = json.dumps(value, ensure_ascii=False)
            done = conn.execute(text(f'UPDATE us_table SET "{col}" = :v WHERE sito = :s AND node_uuid = :u'),
                                {"v": value, "s": site, "u": e["node_uuid"]})
            restored += done.rowcount or 0
    path = _log_path(connection_url, site, node, room, home)
    with open(path, encoding="utf-8") as fh:
        entries = [json.loads(line) for line in fh if line.strip()]
    last = todo[0]["pull"]
    with open(path, "w", encoding="utf-8") as fh:
        for e in entries:
            if e["pull"] == last:
                e["restored"] = True
            fh.write(json.dumps(e, ensure_ascii=False, default=str) + "\n")
    return {"restored": restored, "skipped": skipped}


# ── work waiting for the node (offline, or signed out) ───────────────────────
#
# pyArchInit never needs the node to work: the records are in the database,
# and the base says what has not gone up yet. When a compare, a send or a pull
# cannot reach the node, or the node no longer accepts the access, the room
# gets a mark here — so the StratiGraph panel can say, when the network is
# back, which rooms have work waiting. The mark goes at the next exchange that
# succeeds. Nothing is queued: the next compare finds the work again, from the
# database and the base, as it would anyway.

def _pending_path(connection_url: str, site: str, node: str, room: str,
                  home: Optional[str] = None) -> str:
    return os.path.join(state_dir(connection_url, site, node, room, home), "pending.json")


def mark_pending(connection_url: str, site: str, node: str, room: str, *, action: str,
                 kind: str, home: Optional[str] = None) -> Dict[str, Any]:
    """Remember that ``action`` (compare, send, push, pull) did not reach the
    room because of ``kind`` (offline, signed_out). ``since`` keeps the first
    time; the database is named without its password."""
    path = _pending_path(connection_url, site, node, room, home)
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        with open(path, encoding="utf-8") as fh:
            since = json.load(fh).get("since") or now
    except (OSError, ValueError):
        since = now
    mark = {"database": _database_identity(connection_url), "site": site,
            "node": node, "room": room, "action": action, "kind": kind,
            "since": since, "at": now}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(mark, fh, ensure_ascii=False)
    os.replace(tmp, path)
    return mark


def clear_pending(connection_url: str, site: str, node: str, room: str,
                  home: Optional[str] = None) -> None:
    try:
        os.remove(_pending_path(connection_url, site, node, room, home))
    except OSError:
        pass


def pending(home: Optional[str] = None) -> List[Dict[str, Any]]:
    """Every room with a mark, oldest first."""
    root = os.path.join(_home(home), "stratigraph_rooms")
    out = []
    try:
        names = os.listdir(root)
    except OSError:
        return out
    for name in names:
        try:
            with open(os.path.join(root, name, "pending.json"), encoding="utf-8") as fh:
                out.append(json.load(fh))
        except (OSError, ValueError):
            continue
    return sorted(out, key=lambda m: str(m.get("since") or ""))
