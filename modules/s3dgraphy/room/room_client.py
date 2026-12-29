"""La porta delle stanze del nodo StratiGraph: dove sta il nodo, quale stanza,
e l'indirizzo della sua pagina (menu «Apri il nodo», pulsante «Apri la stanza»).

Qui non si scrive in nessuna stanza: invio, confronto e scarico sono di
``modules/stratigraph`` (finestra StratiGraph).
"""
from __future__ import annotations

import json
import os
import urllib.request
from typing import Any, Callable, Dict, Optional, Tuple

SERVER_URL_VARIABLE = "STRATIGRAPH_SERVER_URL"
ROOM_ID_VARIABLE = "STRATIGRAPH_ROOM_ID"
TOKEN_VARIABLE = "STRATIGRAPH_TOKEN"          # SOLO env: un token non si salva
#: dove li salva gui/stratigraph_room_dialog.py
DIALOG_URL = "pyArchInit/stratigraph/node_url"
DIALOG_ROOM = "pyArchInit/stratigraph/room_id"
QSETTINGS_URL = "pyarchinit/stratigraph/server_url"
QSETTINGS_ROOM = "pyarchinit/stratigraph/room_id"
PROBE_TIMEOUT = 5.0   # una sonda (health, porta UI) non tiene in ostaggio


def _do_http(method, url, payload, token, timeout):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {"Content-Type": "application/json",
               "Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer %s" % token
    req = urllib.request.Request(url, data=body, method=method,
                                 headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as answer:
        raw = answer.read().decode("utf-8", "replace")
        try:
            return answer.status, json.loads(raw or "{}")
        except Exception:
            # una porta della UI risponde HTML: lo status basta
            return answer.status, {}


def _probe_http(method, url, payload, token):
    return _do_http(method, url, payload, token, PROBE_TIMEOUT)


Http = Callable[[str, str, Optional[Dict[str, Any]], str],
                Tuple[int, Dict[str, Any]]]


def _qsetting(key):
    try:
        from qgis.PyQt.QtCore import QSettings
        return str(QSettings().value(key, "") or "").strip()
    except Exception:
        return ""


class NodeSettings:
    """Dove sta il nodo e quale stanza. Env prima, QSettings poi; il token
    SOLO da env (pattern modules/storage/credentials.py)."""

    def __init__(self):
        # la finestra StratiGraph, poi quello che salvava la vecchia consegna
        url, room = _qsetting(DIALOG_URL), _qsetting(DIALOG_ROOM)
        if not url:
            url, room = _qsetting(QSETTINGS_URL), _qsetting(QSETTINGS_ROOM)
        self.server_url = (os.environ.get(SERVER_URL_VARIABLE, "").strip()
                           or url).rstrip("/")
        self.room_id = os.environ.get(ROOM_ID_VARIABLE, "").strip() or room
        self.token = os.environ.get(TOKEN_VARIABLE, "").strip()


def rooms_door(server_url, http: Http = _probe_http):
    """La porta della UI delle stanze: /em/rooms/ dietro Caddy, /rooms/ sul
    nodo nudo. La prima che risponde 200."""
    base = server_url.rstrip("/")
    paths = ("/rooms/",) if base.endswith("/em") else ("/em/rooms/", "/rooms/")
    for path in paths:
        try:
            status, _body = http("GET", base + path, None, "")
        except Exception:
            continue
        if status == 200:
            return base + path
    return base + ("/rooms/" if base.endswith("/em") else "/em/rooms/")


def room_work_url(server_url, room_id, http: Http = _probe_http):
    """L'indirizzo stabile della stanza: la pagina *work* del nodo.

    `/em/work/?room=<id>` dietro Caddy, `/work/?room=<id>` sul nodo nudo:
    le pagine-verbo sono montate IN CIMA (main.py:5265 — «MOUNTED AT THE
    TOP, not nested under /rooms/»); /rooms/work/ risponde 200 ma è una
    shell i cui asset relativi 404ano (review 2026-10-07). Su nodo muto si
    restituisce comunque il candidato Caddy: il pannello mostrerà il SUO
    errore — mai un'eccezione qui, due sonde da 5 s al massimo.
    """
    import urllib.parse
    base = server_url.rstrip("/")
    query = "?room=%s" % urllib.parse.quote(room_id, safe="")
    paths = ("/work/",) if base.endswith("/em") \
        else ("/em/work/", "/work/")
    for path in paths:
        try:
            status, _body = http("GET", base + path, None, "")
        except Exception:
            continue
        if status == 200:
            return base + path + query
    return base + ("/work/" if base.endswith("/em") else "/em/work/") + query
