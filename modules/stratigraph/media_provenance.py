"""The provenance of the files a site sends to a StratiGraph room.

A file enters the room's bucket WITH the record of where it comes from, in one
request (``POST /v1/rooms/{room}/objects``, profile ``em-bucket-dtc/1``): who
made it, under which licence, when it was captured, how it came to be. The
depositor is the token's identity, never a field. A record without a licence,
or a capture without its date, is refused by the node.

Where the values come from — nobody fills them in medium by medium:

* **licence** — the medium's own (``media_table.licenza``), else the site's
  (``site_table.licenza``). Neither: the medium is not deposited and is named
  in the report, so the room window can ask «apply the site's licence?».
* **author** — the medium's own, else the photo's EXIF ``Artist``, else the
  site's default photographer. None: left out, and the depositor answers.
  NOT the record's ``schedatore``: who fills in the record is not necessarily
  who took the photo (E.D., 14 Dec 2026).
* **date** — the medium's own, else the EXIF ``DateTimeOriginal``, else the
  date of the unit's record, said so in ``source.note``.
* **kind** — a picture is a ``photo`` (a capture); a file with a source URL or
  DOI is a ``download``; anything else (video, 3D model, PDF) a
  ``local_import``; an excavation plan a ``field_drawing``. The act itself is
  NOT ours to write: the node records the acquisition, and ``/dtc`` reads it
  back.

The values used are written into the medium's row when they were empty, so
the row says what was declared with the file — a licence changed on the site
later does not change, silently, the licence of files already deposited.

The deposit comes BEFORE s3dgraphy's room import: its upload asks the room
first (HEAD by sha256) and finds the bytes already there, so no file goes
through the old door (``PUT …/asset``, deprecated, removed in 1.8).

Qt-free.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import re
import urllib.parse
import urllib.request
import uuid
from typing import Any, Dict, List, Optional, Tuple

PROFILE = "em-bucket-dtc/1"

#: the columns this module reads and fills (same list as the DB updaters')
MEDIA_COLUMNS = ("autore", "autore_orcid", "licenza", "data_acquisizione", "fonte_url")
SITE_COLUMNS = ("fotografo", "fotografo_orcid", "licenza")

#: picture formats: a photograph, i.e. a capture with its date
IMAGE_TYPES = {"jpg", "jpeg", "png", "tif", "tiff", "bmp", "gif", "webp", "heic",
               "heif", "dng", "cr2", "cr3", "nef", "arw", "orf", "raf"}

#: licences offered in the dialogs (SPDX ids); any other text is accepted
LICENCES = ("CC-BY-4.0", "CC-BY-SA-4.0", "CC-BY-NC-4.0", "CC-BY-NC-SA-4.0",
            "CC-BY-ND-4.0", "CC0-1.0", "all-rights-reserved")

_ORCID = re.compile(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$")
_URL_OR_DOI = re.compile(r"^(https?://\S+|doi:\S+|10\.\d{4,9}/\S+)$", re.I)


# ── values ───────────────────────────────────────────────────────────────────

def iso_date(value: Any) -> str:
    """``YYYY-MM-DD`` from the forms dates take in pyArchInit and in EXIF
    (``2022-06-14``, ``14/06/2022``, ``14-06-2022``, ``2022:06:14 10:31:02``),
    or ``''`` when it is not a full date."""
    text = str(value or "").strip()
    if not text:
        return ""
    m = re.match(r"^(\d{4})[-:/.](\d{1,2})[-:/.](\d{1,2})", text)
    if m:
        y, mo, d = (int(g) for g in m.groups())
    else:
        m = re.match(r"^(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})", text)
        if not m:
            return ""
        d, mo, y = (int(g) for g in m.groups())
    try:
        return _dt.date(y, mo, d).isoformat()
    except ValueError:
        return ""


def orcid(value: Any) -> str:
    """The bare ORCID iD (``0000-0002-1825-0097``) from an iD or its URL; ``''``
    when it is not one."""
    text = str(value or "").strip().rstrip("/")
    text = text.rsplit("/", 1)[-1] if "orcid.org" in text else text
    return text.upper() if _ORCID.match(text.upper()) else ""


def exif_facts(path: str) -> Dict[str, str]:
    """``{made_at, author}`` from a picture's EXIF, when the camera wrote them.
    Pillow absent, not a picture, no EXIF: ``{}``."""
    try:
        from PIL import Image
    except ImportError:
        return {}
    try:
        with Image.open(path) as im:
            exif = im.getexif()
            # DateTimeOriginal (36867) lives in the Exif sub-IFD (0x8769)
            try:
                sub = exif.get_ifd(0x8769)
            except Exception:  # noqa: BLE001 — old Pillow, odd files
                sub = {}
            made = sub.get(36867) or sub.get(36868) or exif.get(306)
            author = exif.get(315) or ""
    except Exception:  # noqa: BLE001 — anything Pillow cannot read has no EXIF for us
        return {}
    out = {}
    if iso_date(made):
        out["made_at"] = iso_date(made)
    if str(author).strip():
        out["author"] = str(author).strip().strip("\x00")
    return out


def kind_for(filetype: Any, fonte_url: Any = "", *, plan: bool = False) -> str:
    """The acquisition kind of a file (the datamodel's acquisition axis)."""
    if plan:
        return "field_drawing"
    if str(fonte_url or "").strip():
        return "download"
    if str(filetype or "").lower().lstrip(".") in IMAGE_TYPES:
        return "photo"
    return "local_import"


CAPTURES = {"photo", "field_drawing", "topographic", "gnss_survey", "laserscanner",
            "audio_recording", "coring", "recording_sheet"}


def media_type_of(path: str) -> str:
    try:
        from s3dgraphy.room_import.inventory import media_type_for
        return media_type_for(path)
    except Exception:  # noqa: BLE001
        import mimetypes
        return mimetypes.guess_type(path)[0] or "application/octet-stream"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ── the database ─────────────────────────────────────────────────────────────

def _columns(conn, table: str) -> set:
    from sqlalchemy import inspect
    try:
        return {c["name"] for c in inspect(conn).get_columns(table)}
    except Exception:  # noqa: BLE001
        return set()


def site_defaults(conn, site: str) -> Dict[str, str]:
    """The site's photographer and licence (``{}`` on a database without the
    columns: pyArchInit adds them when it opens the database)."""
    from sqlalchemy import text
    have = [c for c in SITE_COLUMNS if c in _columns(conn, "site_table")]
    if not have:
        return {}
    row = conn.execute(text(f"SELECT {', '.join(have)} FROM site_table WHERE sito = :s"),
                       {"s": site}).mappings().first()
    return {k: str(v).strip() for k, v in (dict(row) if row else {}).items() if v and str(v).strip()}


def save_site_defaults(connection_url: str, site: str, values: Dict[str, Any]) -> None:
    from sqlalchemy import create_engine, text
    sets = {k: (str(v).strip() or None) if v is not None else None
            for k, v in values.items() if k in SITE_COLUMNS}
    if not sets:
        return
    with create_engine(connection_url).begin() as conn:
        conn.execute(text("UPDATE site_table SET " + ", ".join(f"{k} = :{k}" for k in sets)
                          + " WHERE sito = :sito"), dict(sets, sito=site))


def unit_media(conn, site: str) -> List[Dict[str, Any]]:
    """The site's unit media with their provenance columns and the unit they
    belong to (the first, when one file shows several units)."""
    from sqlalchemy import text
    have = [c for c in MEDIA_COLUMNS if c in _columns(conn, "media_table")]
    extra = "".join(f", m.{c}" for c in have)
    rows = conn.execute(text(f"""
        SELECT m.id_media, m.entity_uuid, m.filename, m.filetype, m.filepath{extra},
               u.us, u.area, u.unita_tipo, u.data_schedatura
        FROM media_to_entity_table e
        JOIN media_table m ON m.id_media = e.id_media
        JOIN us_table u ON u.id_us = e.id_entity
        WHERE e.entity_type = 'US' AND u.sito = :site
        ORDER BY m.id_media, u.id_us"""), {"site": site}).mappings().all()
    seen, out = set(), []
    for r in rows:
        if r["id_media"] in seen:
            continue
        seen.add(r["id_media"])
        out.append({k: r.get(k) for k in r.keys()})
    return out


def without_licence(connection_url: str, site: str) -> Dict[str, Any]:
    """How many unit media of the site have no licence of their own, and
    whether the site has one to give them — for the room window, before
    sending."""
    from sqlalchemy import create_engine
    with create_engine(connection_url).connect() as conn:
        if "licenza" not in _columns(conn, "media_table"):
            return {"media": 0, "without": 0, "site_licence": ""}
        rows = unit_media(conn, site)
        defaults = site_defaults(conn, site)
    without = [r for r in rows if not str(r.get("licenza") or "").strip()]
    return {"media": len(rows), "without": len(without),
            "site_licence": defaults.get("licenza", "")}


def apply_site_defaults(connection_url: str, site: str, *,
                        ids: Optional[List[int]] = None) -> int:
    """Write the site's licence (and photographer) into the unit media that
    have none — all of them, or only ``ids``. Returns how many rows changed."""
    from sqlalchemy import create_engine, text
    changed = 0
    with create_engine(connection_url).begin() as conn:
        defaults = site_defaults(conn, site)
        if not defaults:
            return 0
        rows = unit_media(conn, site)
        for r in rows:
            if ids is not None and r["id_media"] not in ids:
                continue
            sets = {}
            if defaults.get("licenza") and not str(r.get("licenza") or "").strip():
                sets["licenza"] = defaults["licenza"]
            # what the camera wrote comes before the site's photographer
            facts = {}
            if not str(r.get("autore") or "").strip() or not str(r.get("data_acquisizione") or "").strip():
                facts = exif_facts(str(r.get("filepath") or ""))
            if facts.get("made_at") and not str(r.get("data_acquisizione") or "").strip():
                sets["data_acquisizione"] = facts["made_at"]
            if not str(r.get("autore") or "").strip():
                if facts.get("author"):
                    sets["autore"] = facts["author"]
                elif defaults.get("fotografo"):
                    sets["autore"] = defaults["fotografo"]
                    if defaults.get("fotografo_orcid") and not str(r.get("autore_orcid") or "").strip():
                        sets["autore_orcid"] = defaults["fotografo_orcid"]
            if sets:
                conn.execute(text("UPDATE media_table SET " + ", ".join(f"{k} = :{k}" for k in sets)
                                  + " WHERE id_media = :i"), dict(sets, i=r["id_media"]))
                changed += 1
    return changed


def set_media_values(connection_url: str, ids: List[int], values: Dict[str, Any]) -> int:
    """The same values on several media at once (the media manager's «provenance»
    on a selection). ``None`` leaves a column alone, ``''`` empties it."""
    from sqlalchemy import create_engine, text
    sets = {k: (str(v).strip() or None) for k, v in values.items()
            if k in MEDIA_COLUMNS and v is not None}
    if "data_acquisizione" in sets and sets["data_acquisizione"]:
        sets["data_acquisizione"] = iso_date(sets["data_acquisizione"]) or sets["data_acquisizione"]
    if "autore_orcid" in sets and sets["autore_orcid"]:
        sets["autore_orcid"] = orcid(sets["autore_orcid"]) or sets["autore_orcid"]
    if not sets or not ids:
        return 0
    with create_engine(connection_url).begin() as conn:
        for i in ids:
            conn.execute(text("UPDATE media_table SET " + ", ".join(f"{k} = :{k}" for k in sets)
                              + " WHERE id_media = :i"), dict(sets, i=int(i)))
    return len(ids)


# ── the record ───────────────────────────────────────────────────────────────

def record_for(*, name: str, media_type: str, kind: str, room: str, lot_name: str,
               site: str, author: str = "", author_orcid: str = "",
               made_at: str = "", licence: str = "", retrieved_from: str = "",
               note: str = "", document_id: str = "") -> Dict[str, Any]:
    """One ``em-bucket-dtc/1`` record, the shape of E.D.'s example (14 Dec 2026)."""
    capture = kind in CAPTURES
    rec: Dict[str, Any] = {
        "profile": PROFILE, "formalism": "dtc",
        "object": {"name": name, "media_type": media_type},
        "source": {"dtc_kind": kind, "family": "capture" if capture else "retrieval"},
        "rights": {"license": licence},
        "target": {"room": room, "lot_name": lot_name},
    }
    who = {}
    if author:
        who["author"] = author
    if author_orcid:
        who["author_orcid"] = author_orcid
    if who:
        rec["who"] = who
    if made_at:
        rec["when"] = {"made_at": made_at}
    if capture:
        year = made_at[:4] if made_at else ""
        rec["source"]["campaign"] = f"{site} {year}".strip()
        rec["transformation"] = {"technique": "fotografia digitale" if kind == "photo"
                                 else "rilievo di scavo"}
    if retrieved_from:
        rec["source"]["retrieved_from"] = retrieved_from
    if note:
        rec["source"]["note"] = note
    if document_id:
        rec["target"]["document_id"] = document_id
    return rec


def plan_media(row: Dict[str, Any], path: str, *, site: str, room: str, lot_name: str,
               names_kept: bool = False,
               defaults: Dict[str, str]) -> Tuple[Optional[Dict[str, Any]], Dict[str, str], List[str]]:
    """``(record or None, values to write back into the row, problems)`` for
    one unit medium. The record is None when the node would refuse it."""
    fonte = str(row.get("fonte_url") or "").strip()
    kind = kind_for(row.get("filetype"), fonte)
    exif = exif_facts(path) if kind == "photo" else {}
    fill: Dict[str, str] = {}
    problems: List[str] = []
    notes: List[str] = []

    licence = str(row.get("licenza") or "").strip() or defaults.get("licenza", "")
    if not str(row.get("licenza") or "").strip() and licence:
        fill["licenza"] = licence
    if not licence:
        problems.append("licence")

    author = str(row.get("autore") or "").strip()
    author_id = orcid(row.get("autore_orcid"))
    if not author:
        author = exif.get("author") or defaults.get("fotografo", "")
        if author:
            fill["autore"] = author
            if not author_id and author == defaults.get("fotografo") and orcid(defaults.get("fotografo_orcid")):
                author_id = orcid(defaults.get("fotografo_orcid"))
                fill["autore_orcid"] = author_id
    if author and not author_id and not names_kept:
        # a node older than s3dgraphy 1.6.0.dev195 keeps an author only with an
        # ORCID iD (the statement's value WAS the iD): the name stays in the note.
        # From dev195 the name is the statement (E.D., 14 Dec 2026)
        notes.append(f"autore: {author}")

    made_at = iso_date(row.get("data_acquisizione"))
    if not made_at and exif.get("made_at"):
        made_at = exif["made_at"]
        fill["data_acquisizione"] = made_at
    if not made_at and kind in CAPTURES:
        made_at = iso_date(row.get("data_schedatura"))
        if made_at:
            notes.append("data dalla scheda US: la foto non ne ha una propria")
        else:
            problems.append("date")

    if fonte and not _URL_OR_DOI.match(fonte):
        problems.append("source")

    if problems:
        return None, fill, problems
    name = os.path.basename(path)
    return record_for(name=name, media_type=media_type_of(path), kind=kind, room=room,
                      lot_name=lot_for(lot_name, kind, made_at, author), site=site,
                      author=author, author_orcid=author_id, made_at=made_at,
                      licence=licence, retrieved_from=fonte,
                      note="; ".join(notes)), fill, []


#: how a lot's kind is said in its name
KIND_WORDS = {"photo": "fotografie", "field_drawing": "piante di scavo",
              "download": "file scaricati", "local_import": "file importati"}


def lot_for(prefix: str, kind: str, made_at: str = "", author: str = "") -> str:
    """The lot a file joins. The node makes ONE acquisition of a lot (measured
    14 Dec 2026: 193 files under one name became one act, with one date and
    one note), so the files of a lot must share kind, day and author — the
    photographs one person took on one day."""
    return " · ".join(p for p in (prefix, KIND_WORDS.get(kind, kind), made_at, author) if p)


# ── the node ─────────────────────────────────────────────────────────────────

#: the s3dgraphy release from which an author without ORCID is kept by name,
#: and an attribution act takes ``author_name`` alone (E.D., 14 Dec 2026)
NAMES_KEPT_FROM = 195


def _dev_number(version: Any) -> int:
    m = re.search(r"1\.6\.0[.-]?dev\.?(\d+)", str(version or ""))
    return int(m.group(1)) if m else 0


def node_keeps_names(node: str, timeout: float = 10.0) -> bool:
    """Whether the node's s3dgraphy keeps an author by name (``/health``).
    A node that cannot say is taken as older: the name then also travels in
    the acquisition's note, which costs nothing."""
    from .node_client import NodeError, _json, node_base
    try:
        health = _json(urllib.request.Request(f"{node_base(node)}/health"), timeout)
    except (NodeError, ValueError):
        return False
    version = str(health.get("s3dgraphy") or "")
    if version and not re.search(r"dev", version):
        return True                                   # a final release: after 1.6.0.devN
    return _dev_number(version) >= NAMES_KEPT_FROM


def _room_url(node: str, room: str) -> str:
    from .node_client import node_base
    return f"{node_base(node)}/v1/rooms/{urllib.parse.quote(room, safe='')}"


def story(node: str, room: str, token: str, sha: str) -> Dict[str, Any]:
    """``GET …/objects/{sha}/dtc`` — what the node can say about these bytes."""
    from .node_client import _json
    return _json(urllib.request.Request(
        f"{_room_url(node, room)}/objects/{sha}/dtc",
        headers={"Authorization": f"Bearer {token}"}))


def told(answer: Dict[str, Any]) -> bool:
    """The node already holds a story for these bytes (a licence or an
    acquisition in its register)."""
    nodes = ((answer or {}).get("corpus") or {}).get("nodes") or []
    return any(n.get("node_type") in ("license", "dtc_acquisition") for n in nodes)


def _multipart(record: Dict[str, Any], path: str, media_type: str) -> Tuple[bytes, str]:
    boundary = "pyarchinit-" + uuid.uuid4().hex
    with open(path, "rb") as fh:
        data = fh.read()
    name = os.path.basename(path).replace('"', "_")
    body = b"".join([
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="dtc"\r\n',
        b"Content-Type: application/json\r\n\r\n",
        json.dumps(record, ensure_ascii=False).encode("utf-8"), b"\r\n",
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{name}"\r\n'.encode("utf-8"),
        f"Content-Type: {media_type}\r\n\r\n".encode(),
        data, b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ])
    return body, f"multipart/form-data; boundary={boundary}"


#: the node refuses one piece above this (64 MiB): bigger files keep going
#: through s3dgraphy's resumable upload, and their story waits
SINGLE_POST_LIMIT = 64 * 1024 * 1024


def deposit(node: str, room: str, token: str, path: str, record: Dict[str, Any]) -> Dict[str, Any]:
    """The file with its story, in one request — or only the story, when the
    room already holds the bytes; nothing, when it holds the story too.

    → ``{sha256, how}``, ``how`` one of ``told`` (story already there),
    ``described`` (bytes there, story added), ``deposited`` (both sent),
    ``too_big`` (left to the resumable upload)."""
    from .node_client import NodeError, _json
    sha = sha256_of(path)
    try:
        answer = story(node, room, token, sha)
    except NodeError:
        answer = {}
    if told(answer):
        return {"sha256": sha, "how": "told"}
    url = f"{_room_url(node, room)}/objects"
    if answer.get("held"):
        rec = json.loads(json.dumps(record))
        rec["object"]["sha256"] = sha
        _json(urllib.request.Request(
            url, data=json.dumps(rec, ensure_ascii=False).encode("utf-8"), method="POST",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}))
        return {"sha256": sha, "how": "described"}
    if os.path.getsize(path) > SINGLE_POST_LIMIT:
        return {"sha256": sha, "how": "too_big"}
    body, ctype = _multipart(record, path, record["object"]["media_type"])
    _json(urllib.request.Request(url, data=body, method="POST",
                                 headers={"Authorization": f"Bearer {token}",
                                          "Content-Type": ctype}), timeout=300.0)
    return {"sha256": sha, "how": "deposited"}


def _write_back(connection_url: str, fills: Dict[int, Dict[str, str]]) -> int:
    from sqlalchemy import create_engine, text
    done = 0
    with create_engine(connection_url).begin() as conn:
        have = _columns(conn, "media_table")
        for id_media, sets in fills.items():
            sets = {k: v for k, v in sets.items() if k in have}
            if not sets:
                continue
            # only where the row is still empty: never over somebody's value
            where = " AND ".join(f"({k} IS NULL OR {k} = '')" for k in sets)
            conn.execute(text("UPDATE media_table SET " + ", ".join(f"{k} = :{k}" for k in sets)
                              + f" WHERE id_media = :i AND {where}"), dict(sets, i=id_media))
            done += 1
    return done


def _graphs(doc: Dict[str, Any]) -> List[Dict[str, Any]]:
    graphs = doc.get("graphs") or {}
    return list(graphs.values()) if isinstance(graphs, dict) else list(graphs)


def deposit_site(em_json: str, connection_url: str, site: str, *, node: str, room: str,
                 token: str, lot_name: Optional[str] = None) -> Dict[str, Any]:
    """Every file of the exported site — unit media and excavation plans —
    deposited with its story, before the room import uploads anything."""
    with open(em_json, encoding="utf-8") as fh:
        doc = json.load(fh)
    nodes = [n for g in _graphs(doc) for n in g.get("nodes") or []]
    plans_doc = next((n["id"] for n in nodes if (n.get("data") or {}).get("pyarchinit_plans")), "")
    return deposit_nodes([n for n in nodes if n.get("node_type") == "resource"],
                         connection_url, site, node=node, room=room, token=token,
                         lot_name=lot_name, plans_doc=plans_doc)


def deposit_nodes(resources: List[Dict[str, Any]], connection_url: str, site: str, *,
                  node: str, room: str, token: str, lot_name: Optional[str] = None,
                  plans_doc: str = "") -> Dict[str, Any]:
    """``resource`` nodes whose ``data.url`` is a local file, deposited with
    their story (send site, send changes).

    A medium the node would refuse (no licence, a capture without a date) is
    NOT deposited and is listed under ``refused``: the upload that follows
    sends it the old way, without a story, so the site still arrives whole.
    """
    from sqlalchemy import create_engine
    from .node_client import NodeError

    lot_name = lot_name or f"pyArchInit · Send site {_dt.date.today().isoformat()}"
    names_kept = node_keeps_names(node)
    with create_engine(connection_url).connect() as conn:
        if "licenza" not in _columns(conn, "media_table"):
            return {"skipped": "media_table has no provenance columns (open the database in pyArchInit once)"}
        rows = {str(r["entity_uuid"]): r for r in unit_media(conn, site) if r.get("entity_uuid")}
        defaults = site_defaults(conn, site)
        from sqlalchemy import text
        record_dates = {(str(a), str(u)): iso_date(d) for a, u, d in conn.execute(text(
            "SELECT area, us, data_schedatura FROM us_table WHERE sito = :s"), {"s": site})}

    report: Dict[str, Any] = {"deposited": 0, "described": 0, "told": 0, "too_big": 0,
                              "refused": [], "errors": [], "filled": 0}
    fills: Dict[int, Dict[str, str]] = {}
    for n in resources:
        data = n.get("data") or {}
        path = str(data.get("url") or "")
        if not path or not os.path.isfile(path):
            continue
        plan = data.get("pyarchinit_plan")
        row, fill = None, {}
        if isinstance(plan, dict):
            made_at = iso_date(plan.get("date"))
            note = f"pyArchInit {plan.get('layer')}"
            if not made_at:
                made_at = record_dates.get((str(plan.get("area")), str(plan.get("us"))), "")
                if made_at:
                    note += "; data dalla scheda US: la pianta non ne ha una propria"
            licence = defaults.get("licenza", "")
            if not licence or not made_at:
                report["refused"].append({"name": n.get("name"),
                                          "missing": [k for k, v in (("licence", licence), ("date", made_at)) if not v]})
                continue
            rec = record_for(name=os.path.basename(path), media_type=media_type_of(path),
                             kind="field_drawing", room=room,
                             lot_name=lot_for(lot_name, "field_drawing", made_at), site=site,
                             made_at=made_at, licence=licence, document_id=plans_doc,
                             note=note)
        else:
            row = rows.get(str(n.get("id")))
            if row is None:
                continue
            rec, fill, problems = plan_media(row, path, site=site, room=room,
                                             lot_name=lot_name, defaults=defaults,
                                             names_kept=names_kept)
            if rec is None:
                report["refused"].append({"name": n.get("name"), "id_media": row["id_media"],
                                          "missing": problems})
                continue
        try:
            got = deposit(node, room, token, path, rec)
        except (NodeError, OSError) as exc:
            report["errors"].append(f"{n.get('name')}: {exc}")
            continue
        report[got["how"]] += 1
        if row is not None and fill:
            fills[int(row["id_media"])] = fill
    if fills:
        report["filled"] = _write_back(connection_url, fills)
    return report


# ── from the room ────────────────────────────────────────────────────────────

#: what s3dgraphy's AuthorNode writes when no iD was declared
NO_ORCID = "noorcid"
#: the warning a node (s3dgraphy ≥ dev195) gives for an author kept by name
AUTHOR_WITHOUT_ORCID = "author without ORCID: kept by name"


def facts_of(answer: Dict[str, Any], sha: str = "", *, notes: bool = True) -> Dict[str, str]:
    """The provenance columns of a medium, from the node's story of its bytes.

    The story's corpus holds the whole lot the file came in with: only the
    file's own statements count (its licence, its author, the acquisition
    that output it) — another file's licence is not this one's."""
    corpus = (answer or {}).get("corpus") or {}
    nodes = {n.get("id"): n for n in corpus.get("nodes") or []}
    edges = corpus.get("edges") or []
    wanted = str(sha or "").replace("sha256:", "")
    me = next((nid for nid, n in nodes.items() if n.get("node_type") == "resource"
               and str((n.get("data") or {}).get("checksum") or "").replace("sha256:", "") == wanted), None) \
        if wanted else None
    if me is None:
        return {}
    out: Dict[str, str] = {}
    acquisition = None
    for e in edges:
        t = e.get("edge_type")
        if e.get("source") == me and t in ("has_license", "has_author"):
            n = nodes.get(e.get("target")) or {}
            d = n.get("data") or {}
            if t == "has_license" and n.get("name"):
                out["licenza"] = str(d.get("license_type") or n["name"])
                out["_at"] = str(d.get("attributed_at") or "")
            elif t == "has_author":
                if d.get("orcid") and str(d["orcid"]) != NO_ORCID:
                    out["autore_orcid"] = str(d["orcid"])
                if n.get("name") and n.get("name") != d.get("orcid"):
                    out["autore"] = str(n["name"])
        elif e.get("target") == me and t == "dtc_had_output":
            acquisition = nodes.get(e.get("source"))
    at = iso_date(out.pop("_at", ""))
    if acquisition:
        d = acquisition.get("data") or {}
        if d.get("retrieved_from"):
            out["fonte_url"] = str(d["retrieved_from"])
        made = iso_date(d.get("created_at"))
        if d.get("dtc_kind") in CAPTURES and (made or at):
            # a capture's act is dated the day it was made; the licence's
            # signature only until somebody corrects it (then it is the day of
            # the correction: measured on a dev195 node, 14 Dec 2026)
            out["data_acquisizione"] = made or at
        elif d.get("content_date"):
            out["data_acquisizione"] = iso_date(d["content_date"])
        m = re.search(r"autore: ([^;]+)", str(d.get("source_note") or "")) if notes else None
        if m and "autore" not in out:
            out["autore"] = m.group(1).strip()
    return {k: v for k, v in out.items() if v}


def pull_facts(connection_url: str, node: str, room: str, token: str,
               shas: Dict[int, str]) -> Dict[str, Any]:
    """Fill the provenance of media just downloaded (``{id_media: sha256}``)
    from the node's story — only the columns still empty."""
    from .node_client import NodeError
    fills, errors = {}, []
    for id_media, sha in shas.items():
        try:
            facts = facts_of(story(node, room, token, sha), sha)
        except NodeError as exc:
            errors.append(str(exc))
            continue
        if facts:
            fills[int(id_media)] = facts
    filled = _write_back(connection_url, fills) if fills else 0
    return {"asked": len(shas), "filled": filled, "errors": errors}


# ── correcting a story already deposited ─────────────────────────────────────
#
# The node's register is keyed on the file's checksum: depositing the same
# bytes again does not rewrite what was said about them. A story is corrected
# with an ACT — ``POST /v1/corpus/append``, act ``attribution`` — signed by
# whoever is signed in (the token), with its own date: the reader can tell the
# correction from the first statement (stratigraph-server docs, «Correcting a
# story», 14 Dec 2026). Each field: left out = not touched, a value replaces,
# "" withdraws. pyArchInit never withdraws: an empty column here means «not
# filled in», not «this file has no author».

def attribution(node: str, token: str, sha: str, *, license: Optional[str] = None,
                author: Optional[str] = None, author_name: Optional[str] = None) -> Dict[str, Any]:
    """One attribution act on the node's register (only the fields given)."""
    from .node_client import _json, node_base
    body: Dict[str, Any] = {"act": "attribution",
                            "checksum": "sha256:" + str(sha).replace("sha256:", "")}
    for key, value in (("license", license), ("author", author), ("author_name", author_name)):
        if value is not None:
            body[key] = value
    return _json(urllib.request.Request(
        f"{node_base(node)}/v1/corpus/append",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"), method="POST",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}))


def correction_for(local: Dict[str, Any], there: Dict[str, str], *,
                   names_kept: bool) -> Tuple[Dict[str, str], List[str]]:
    """What to send so the node says what the database says.

    ``local`` = the row's provenance columns, ``there`` = :func:`facts_of`
    without the note (the statements the node really holds). → (fields of the
    attribution act, what cannot be said on this node)."""
    out: Dict[str, str] = {}
    held_back: List[str] = []
    licence = str(local.get("licenza") or "").strip()
    if licence and licence != there.get("licenza", ""):
        out["license"] = licence
    name = str(local.get("autore") or "").strip()
    iid = orcid(local.get("autore_orcid"))
    if iid:
        if iid != there.get("autore_orcid", "") or (name and name != there.get("autore", "")):
            out["author"] = iid
            if name:
                out["author_name"] = name
    elif name and (name != there.get("autore", "") or there.get("autore_orcid")):
        if names_kept:
            out["author_name"] = name
        else:
            held_back.append("author without ORCID (node older than s3dgraphy 1.6.0.dev195)")
    return out, held_back


def corrections(connection_url: str, site: str, *, node: str, room: str, token: str,
                names_kept: Optional[bool] = None) -> Dict[str, Any]:
    """Compare the site's unit media with the stories the node holds.

    → ``{"items": [{id_media, name, sha256, send, now}], "not_on_node": n,
    "no_file": n, "held_back": [...], "errors": [...], "names_kept": bool}``.
    Nothing is sent: :func:`send_corrections` does that."""
    from sqlalchemy import create_engine, text
    from .node_client import NodeError
    from .room_media import media_dirs, media_file

    if names_kept is None:
        names_kept = node_keeps_names(node)
    resize_dir = media_dirs()[1]
    report: Dict[str, Any] = {"items": [], "told": 0, "not_on_node": 0, "no_file": 0, "held_back": [],
                              "errors": [], "names_kept": names_kept}
    with create_engine(connection_url).connect() as conn:
        if "licenza" not in _columns(conn, "media_table"):
            report["errors"].append("media_table has no provenance columns (open the database in pyArchInit once)")
            return report
        rows = unit_media(conn, site)
        resize = {int(i): p for i, p in conn.execute(text(
            "SELECT id_media, path_resize FROM media_thumb_table"))}
    for row in rows:
        path = media_file(row.get("filepath"), resize.get(int(row["id_media"])), resize_dir)
        if not path:
            report["no_file"] += 1
            continue
        sha = sha256_of(path)
        try:
            answer = story(node, room, token, sha)
        except NodeError as exc:
            report["errors"].append(f"{row.get('filename')}: {exc}")
            continue
        if not told(answer):
            report["not_on_node"] += 1
            continue
        report["told"] += 1
        there = facts_of(answer, sha, notes=False)
        send, held = correction_for(row, there, names_kept=names_kept)
        for h in held:
            report["held_back"].append(f"{row.get('filename')}: {h}")
        if send:
            report["items"].append({"id_media": int(row["id_media"]),
                                    "name": str(row.get("filename") or os.path.basename(path)),
                                    "sha256": sha, "send": send, "now": there})
    return report


def send_corrections(node: str, token: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
    """The attribution acts of :func:`corrections`' items, one per file."""
    from .node_client import NodeError
    done, warnings, errors = 0, [], []
    for it in items:
        try:
            got = attribution(node, token, it["sha256"], **it["send"])
        except NodeError as exc:
            errors.append(f"{it.get('name')}: {exc}")
            continue
        done += 1
        for w in ((got.get("report") or {}).get("warnings") or []):
            if w not in warnings:
                warnings.append(w)
    return {"sent": done, "warnings": warnings, "errors": errors}
