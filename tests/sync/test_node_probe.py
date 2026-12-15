"""«Test the node» (Task 3.4, 15 Dec 2026): what a node is, whether one can
sign in and what it offers — read before signing in, from ``GET /v1/node`` and
``GET /v1/auth-config``. Against a fake node."""
from __future__ import annotations

import http.server
import json
import sys
import threading
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
for p in (str(_ROOT), str(_ROOT / "ext_libs")):
    if p not in sys.path:
        sys.path.insert(0, p)

from modules.stratigraph import node_client as NC  # noqa: E402

NODE = {"service": "stratigraph-server", "version": "1.6.0.dev150", "name": "CNR staging node",
        "kind": "institutional", "auth": "keycloak",
        "speaks": {"emjson": "3", "datamodel": "1.6.70", "connector_api": "1.1.0"},
        "offers": [{"name": "stratigraph-catalog", "label": "Catalogue", "state": "ok"},
                   {"name": "iiif", "label": "Images (IIIF)", "state": "not configured"}]}
AUTH = {"authorization_endpoint": "https://id/auth", "token_endpoint": "https://id/token",
        "native_client_id": "em-tools", "native_clients": {"pyarchinit": "pyarchinit"}}


@pytest.fixture
def node():
    answers = {"/em/v1/node": NODE, "/em/v1/auth-config": AUTH}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            body = answers.get(self.path)
            if body is None:
                self.send_error(404)
                return
            data = json.dumps(body).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/em", answers
    srv.shutdown()


def test_probe_reads_the_node_without_signing_in(node, monkeypatch):
    url, _ = node
    monkeypatch.setattr(NC, "local_speaks", lambda: {"emjson": "3", "datamodel": "1.6.70",
                                                     "connector_api": "1.1.0"})
    found = NC.probe(url)
    assert found["version"] == "1.6.0.dev150" and found["kind"] == "institutional"
    assert found["sign_in"] and found["client"] == "pyarchinit" and found["pyarchinit_client"]
    assert all(v["same"] for v in found["speaks"].values())
    assert [o["state"] for o in found["offers"]] == ["ok", "not configured"]
    assert found["ms"] >= 0


def test_a_setting_chooses_the_client_and_a_different_language_is_said(node, monkeypatch):
    url, _ = node
    monkeypatch.setattr(NC, "local_speaks", lambda: {"emjson": "3", "datamodel": "1.6.60"})
    found = NC.probe(url, client_id="em-tools")
    assert found["client"] == "em-tools"
    assert found["speaks"]["datamodel"] == {"node": "1.6.70", "here": "1.6.60", "same": False}


def test_a_node_without_sign_in_is_still_described(node):
    url, answers = node
    del answers["/em/v1/auth-config"]
    found = NC.probe(url)
    assert found["sign_in"] is False and "404" in found["sign_in_why"]
    assert found["service"] == "stratigraph-server"


def test_a_node_that_does_not_answer_is_offline():
    with pytest.raises(NC.NodeError) as err:
        NC.probe("http://127.0.0.1:9/em", timeout=2)
    assert err.value.kind == NC.OFFLINE


def test_the_lines_for_the_log(monkeypatch):
    pytest.importorskip("qgis.PyQt.QtWidgets")
    from gui import stratigraph_i18n as I
    from gui.stratigraph_room_dialog import probe_lines
    monkeypatch.setattr(I, "lang", lambda: "it")
    found = {"node": "https://x/em", "name": "CNR staging node", "service": "stratigraph-server",
             "version": "1.6.0.dev150", "kind": "institutional", "ms": 76, "auth": "keycloak",
             "speaks": {"emjson": {"node": "3", "here": "3", "same": True},
                        "datamodel": {"node": "1.6.70", "here": "1.6.60", "same": False}},
             "sign_in": True, "client": "em-tools",
             "offers": [{"label": "Catalogue", "state": "ok"},
                        {"label": "Images (IIIF)", "state": "not configured"}]}
    lines = probe_lines(found)
    assert lines[0] == ("Nodo CNR staging node: stratigraph-server 1.6.0.dev150, "
                        "nodo istituzionale, risponde in 76 ms")
    assert "datamodel diverso: nodo 1.6.70, questo pyArchInit 1.6.60" in lines[1]
    assert lines[2].startswith("Accesso: keycloak, come «em-tools»")
    assert lines[3] == "Servizi: Catalogue (attivo), Images (IIIF) (non attivo)"


def test_every_new_text_is_in_eleven_languages():
    from gui import stratigraph_i18n as I
    for key in ("test_node", "test_node_tip", "probe_head", "kind_field", "kind_institutional",
                "probe_speaks_same", "probe_speaks_diff", "probe_signin", "probe_no_signin",
                "probe_offers", "state_ok", "state_off"):
        assert set(I.TEXTS[key]) == set(I.LANGS), key
