"""The node's Catalogue, read from pyArchInit (Phase 3, task 3.3 «query on the
Catalog», 15 Dec 2026).

The Catalogue (``StratiGraph-ECCCH/stratigraph-catalog``) lists the PUBLISHED
studies of a node: a study IS its em.json container, the card is derived from it
by s3dgraphy (``study_metadata``). Three questions pyArchInit asks it:

* **which studies are there** — ``studies(q=, license=, kind=, view=)``: free
  text over titles, authors and places; ``view="hdt"`` groups them by heritage
  object (one monument, several campaigns);
* **is there already a digital twin for what I am digging** — ``twins(q=)``:
  the register the Catalogue keeps exactly so a new campaign does not mint a
  second twin for one monument. It suggests, never obliges; it says which
  registers it asked (``sources``) and how many studies have no twin;
* **give me that study** — ``download(study_id)``: the em.json, the one that
  can be edited again, which pyArchInit's own em.json import then reads.

Visibility is the Catalogue's rule, not ours: without a token only public
studies (embargo passed); signed in, the cards of the restricted ones too; the
CONTENT of a study that is not public opens only to a role in its room. A token
the Catalogue does not accept is not an error on the list routes: the answer is
simply the public catalogue (``signed_in`` in the answer says what was asked).

Where it is: the node says it (``GET {node}/v1/node`` → ``offers``, the
``stratigraph-catalog`` entry, a path relative to the node's origin); else the
sibling ``/catalog`` of the node's address. Qt-free, stdlib.
"""
from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from .node_client import NodeError, _json, node_base

CATALOG_SERVICE = "stratigraph-catalog"


def _origin(url: str) -> str:
    parts = urllib.parse.urlsplit(url if "://" in url else "https://" + url)
    return f"{parts.scheme}://{parts.netloc}"


def catalog_for(node: str, timeout: float = 10.0) -> str:
    """The Catalogue of a node: what the node declares, else ``<origin>/catalog``."""
    base = node_base(node)
    try:
        answer = _json(urllib.request.Request(base + "/v1/node",
                                              headers={"Accept": "application/json"}), timeout)
        for offer in answer.get("offers") or []:
            if offer.get("name") == CATALOG_SERVICE and offer.get("url"):
                return urllib.parse.urljoin(_origin(base) + "/", str(offer["url"])).rstrip("/")
    except NodeError:
        pass
    return _origin(base) + "/catalog"


def _get(catalog: str, path: str, token: Optional[str] = None,
         params: Optional[Dict[str, Any]] = None, timeout: float = 30.0) -> Dict[str, Any]:
    query = {k: v for k, v in (params or {}).items() if v not in (None, "")}
    url = catalog.rstrip("/") + path + (("?" + urllib.parse.urlencode(query)) if query else "")
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return _json(urllib.request.Request(url, headers=headers), timeout)


def health(catalog: str, timeout: float = 10.0) -> Dict[str, Any]:
    return _get(catalog, "/health", timeout=timeout)


def studies(catalog: str, *, q: str = "", license: str = "", kind: str = "",
            hc2: str = "", view: str = "flat", token: Optional[str] = None) -> Dict[str, Any]:
    """``{view, count, studies | groups, signed_in}``."""
    answer = _get(catalog, "/studies", token,
                  {"q": q.strip(), "license": license.strip(), "kind": kind.strip(),
                   "hc2": hc2.strip(), "view": view})
    answer["signed_in"] = bool(token)
    return answer


def twins(catalog: str, q: str = "", *, token: Optional[str] = None,
          limit: int = 50) -> Dict[str, Any]:
    """``{query, sources[{label, status, count, detail}], count, twins[…], untwinned}``."""
    answer = _get(catalog, "/twins", token, {"q": q.strip(), "limit": limit})
    answer["signed_in"] = bool(token)
    return answer


def card(catalog: str, study_id: str, *, token: Optional[str] = None) -> Dict[str, Any]:
    return _get(catalog, "/study/" + urllib.parse.quote(study_id, safe=":"), token)


def reading_url(catalog: str, study_id: str) -> str:
    """The study read as a story, in the browser (the Catalogue's own page)."""
    return catalog.rstrip("/") + "/study/" + urllib.parse.quote(study_id, safe=":") + "/narrative"


def page_url(catalog: str) -> str:
    return catalog.rstrip("/") + "/"


def _safe_name(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", text).strip("_")[:80] or "study"


def download(catalog: str, study_id: str, dest_dir: str, *, token: Optional[str] = None,
             timeout: float = 120.0) -> str:
    """The study's em.json into ``dest_dir``; its path. A study that is not
    public answers 401/403 without a role in its room: said as the Catalogue
    says it (``NodeError`` with ``kind`` signed_out / refused)."""
    url = catalog.rstrip("/") + "/study/" + urllib.parse.quote(study_id, safe=":") + "/emjson"
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    doc = _json(urllib.request.Request(url, headers=headers), timeout)
    if not isinstance(doc, dict) or "graphs" not in doc:
        raise NodeError(f"{url}: the Catalogue did not give an em.json container")
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, _safe_name(study_id) + ".em.json")
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    os.replace(tmp, path)
    return path


# ── a card, for a person ─────────────────────────────────────────────────────

def summary(c: Dict[str, Any]) -> Dict[str, Any]:
    """The facts of a card a table shows: code, title, kind, authors, licence
    (and whether it is the default one), visibility and embargo, place (with
    what it lies within), dates, room, version."""
    authors = []
    for a in c.get("authors") or []:
        if isinstance(a, dict):
            name, orcid = a.get("name") or "", a.get("orcid") or ""
            authors.append(f"{name} ({orcid})" if name and orcid else (name or orcid))
    place, within, date = "", [], ""
    for s in c.get("studies") or []:
        p = (s or {}).get("place") or {}
        if p.get("name") and not place:
            place = str(p["name"])
            within = [str(w.get("name")) for w in p.get("within") or [] if w.get("name")]
        d = ((s or {}).get("study") or {}).get("date")
        if d and not date:
            date = str(d)
    version = c.get("version") or {}
    return {
        "id": c.get("id") or "",
        "code": c.get("code") or "",
        "title": c.get("title") or c.get("code") or c.get("id") or "",
        "kind": c.get("kind") or "",
        "authors": ", ".join(x for x in authors if x),
        "license": c.get("license") or c.get("license_effective") or "",
        "license_is_default": bool(c.get("license_is_default")),
        "visibility": c.get("visibility") or "",
        "embargo": c.get("embargo") or "",
        "embargo_active": bool(c.get("embargo_active")),
        "place": place,
        "within": ", ".join(within),
        "date": date,
        "room": c.get("room") or "",
        "hc2": ((c.get("hc2") or {}).get("name") or (c.get("hc2") or {}).get("iri") or "")
        if isinstance(c.get("hc2"), dict) else str(c.get("hc2") or ""),
        "version": version.get("number"),
        "modified": str(version.get("modified_at") or "")[:10],
        "description": c.get("description") or "",
    }


def flat(answer: Dict[str, Any]) -> List[Dict[str, Any]]:
    """The cards of a ``studies`` answer, whatever the view."""
    if answer.get("studies") is not None:
        return list(answer["studies"])
    out = []
    for g in answer.get("groups") or []:
        out.extend(g.get("studies") or [])
    return out
