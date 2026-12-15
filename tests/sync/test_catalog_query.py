"""The query on the Catalogue (15 Dec 2026, Phase 3 task 3.3,
STRATIGRAPH_INTEGRATION.md §3.8 «nessuna query sul Catalog»).

* the node says where its Catalogue is (``/v1/node`` → offers); when it does
  not, ``<origin>/catalog``;
* without a token only what the Catalogue shows to anybody; with one, the
  restricted cards too (the rule is the Catalogue's: it is only asked);
* the twins register answers with the registers it asked;
* the em.json downloads whole; a study that is not public says why
  (signed out / no role in its room) in the kinds every node call uses.
"""
from __future__ import annotations

import http.server
import json
import string
import threading
import urllib.parse

import pytest

from modules.stratigraph import catalog_client as C
from modules.stratigraph import node_client as NC

PUBLIC = {"id": "study:pub", "code": "SA12", "title": "Scavo · pubblico", "kind": "site",
          "authors": [{"name": "Tizia Caia", "orcid": "0000-0001"}, {"name": "Anonimo", "orcid": None}],
          "license": None, "license_effective": "CC-BY-SA-4.0", "license_is_default": True,
          "visibility": "public", "embargo": None, "embargo_active": False,
          "hc2": {"id": "h1", "name": "Portico di Saggio B", "iri": None},
          "studies": [{"study": {"date": "2012–2022"},
                       "place": {"name": "Scavo", "within": [{"name": "Rimini"}, {"name": "Italia"}]}}],
          "version": {"number": 3, "modified_at": "2026-11-28T19:41:04Z"}, "room": "scavo"}
RESTRICTED = {"id": "study:res", "code": "R1", "title": "Riservato", "visibility": "restricted",
              "embargo": "2099-01-01", "embargo_active": True, "license": "CC-BY-4.0", "room": None}
CONTAINER = {"header": {"title": "Scavo"}, "graphs": {"g": {"nodes": []}}, "version": "1.1"}


class _Catalog:
    """A node and its Catalogue on one port: /em/v1/node and /catalog/…"""

    def __init__(self, *, offers=True):
        fake = self
        self.asked = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, status, body):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):  # noqa: N802
                url = urllib.parse.urlsplit(self.path)
                q = dict(urllib.parse.parse_qsl(url.query))
                signed = (self.headers.get("Authorization") or "") == "Bearer good"
                fake.asked.append((url.path, q, signed))
                if url.path == "/em/v1/node":
                    if not offers:
                        return self._send(200, {"offers": []})
                    return self._send(200, {"offers": [
                        {"name": "iiif", "url": ""},
                        {"name": "stratigraph-catalog", "url": "/cat-here"}]})
                path = url.path.replace("/cat-here", "/catalog", 1)
                if path == "/catalog/studies":
                    cards = [PUBLIC, RESTRICTED] if signed else [PUBLIC]
                    if q.get("view") == "hdt":
                        return self._send(200, {"view": "hdt", "count": len(cards),
                                                "groups": [{"key": "h1", "studies": cards}]})
                    return self._send(200, {"view": "flat", "count": len(cards), "studies": cards})
                if path == "/catalog/twins":
                    return self._send(200, {"query": q.get("q", ""), "count": 1, "untwinned": 4,
                                            "sources": [{"id": "catalog", "label": "this catalogue",
                                                         "status": "ok", "count": 1},
                                                        {"id": "cloud", "label": "cloud",
                                                         "status": "not_configured", "count": 0}],
                                            "twins": [{"key": "h1", "label": "Portico di Saggio B",
                                                       "studies": 2, "provisional": True,
                                                       "source": "catalog",
                                                       "custodians": [{"name": "Tizia Caia",
                                                                       "orcid": "0000-0001"}]}]})
                if path == "/catalog/study/study:pub/emjson":
                    return self._send(200, CONTAINER)
                if path == "/catalog/study/study:res/emjson":
                    if not signed:
                        return self._send(401, {"detail": "missing bearer token"})
                    return self._send(403, {"detail": "this study is not public, and it names no room"})
                return self._send(404, {"detail": "no such route"})

        self.server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.origin = f"http://127.0.0.1:{self.server.server_port}"
        self.node = self.origin + "/em"

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def fake():
    f = _Catalog()
    yield f
    f.close()


def test_the_node_says_where_its_catalogue_is(fake):
    assert C.catalog_for(fake.node) == fake.origin + "/cat-here"


def test_without_the_offer_the_sibling_catalog_is_used():
    f = _Catalog(offers=False)
    try:
        assert C.catalog_for(f.node) == f.origin + "/catalog"
    finally:
        f.close()


def test_a_node_that_does_not_answer_still_gives_an_address():
    assert C.catalog_for("http://127.0.0.1:9/em", timeout=2) == "http://127.0.0.1:9/catalog"


def test_anonymous_sees_the_public_studies_signed_in_the_restricted_cards_too(fake):
    cat = C.catalog_for(fake.node)
    anon = C.studies(cat, q="scavo")
    assert [c["id"] for c in C.flat(anon)] == ["study:pub"] and anon["signed_in"] is False
    signed = C.studies(cat, q="scavo", token="good")
    assert [c["id"] for c in C.flat(signed)] == ["study:pub", "study:res"]
    grouped = C.studies(cat, view="hdt", token="good")
    assert len(C.flat(grouped)) == 2
    path, query, was_signed = fake.asked[-1]
    assert path == "/cat-here/studies" and query == {"view": "hdt"} and was_signed
    # empty filters are not sent at all
    assert "license" not in fake.asked[-2][1] and fake.asked[-2][1]["q"] == "scavo"


def test_the_twin_register_says_which_registers_it_asked(fake):
    answer = C.twins(C.catalog_for(fake.node), "portico")
    assert answer["count"] == 1 and answer["untwinned"] == 4
    assert [s["status"] for s in answer["sources"]] == ["ok", "not_configured"]
    assert fake.asked[-1][1]["q"] == "portico"


def test_a_public_study_downloads_whole(fake, tmp_path):
    path = C.download(C.catalog_for(fake.node), "study:pub", str(tmp_path))
    assert path.endswith("study_pub.em.json")
    assert json.load(open(path, encoding="utf-8")) == CONTAINER
    assert not list(tmp_path.glob("*.part"))


def test_a_study_that_is_not_public_says_why(fake, tmp_path):
    cat = C.catalog_for(fake.node)
    with pytest.raises(NC.NodeError) as signed_out:
        C.download(cat, "study:res", str(tmp_path))
    assert signed_out.value.kind == NC.SIGNED_OUT
    with pytest.raises(NC.NodeError) as no_role:
        C.download(cat, "study:res", str(tmp_path), token="good")
    assert no_role.value.kind == NC.REFUSED and "403" in str(no_role.value)
    assert list(tmp_path.iterdir()) == []


def test_a_catalogue_that_is_not_there_is_offline():
    with pytest.raises(NC.NodeError) as e:
        C.studies("http://127.0.0.1:9/catalog")
    assert e.value.kind == NC.OFFLINE


def test_a_card_for_a_person():
    s = C.summary(PUBLIC)
    assert (s["code"], s["title"], s["kind"], s["place"], s["within"], s["date"]) == (
        "SA12", "Scavo · pubblico", "site", "Scavo", "Rimini, Italia", "2012–2022")
    assert s["authors"] == "Tizia Caia (0000-0001), Anonimo"
    assert (s["license"], s["license_is_default"]) == ("CC-BY-SA-4.0", True)
    assert (s["hc2"], s["version"], s["modified"], s["room"]) == (
        "Portico di Saggio B", 3, "2026-11-28", "scavo")
    bare = C.summary({"id": "study:x"})
    assert bare["title"] == "study:x" and bare["authors"] == "" and bare["place"] == ""


# ── words and the window ─────────────────────────────────────────────────────

def test_every_catalogue_text_in_eleven_languages_with_the_same_placeholders():
    from gui import stratigraph_catalog_i18n as I
    fields = lambda txt: {f[1] for f in string.Formatter().parse(txt) if f[1]}  # noqa: E731
    for key, texts in I.TEXTS.items():
        assert set(texts) == set(I.LANGS), key
        for lang, txt in texts.items():
            assert fields(txt) == fields(texts["en"]), (key, lang)


def _window_module():
    import importlib
    import pathlib
    import sys
    root = pathlib.Path(__file__).resolve().parents[2]
    if str(root.parent) not in sys.path:
        sys.path.insert(0, str(root.parent))
    try:     # the window imports «..modules»: it lives in the plugin package
        importlib.import_module(root.name)
        return importlib.import_module(root.name + ".gui.stratigraph_catalog_dialog")
    except Exception as e:  # noqa: BLE001
        pytest.skip("catalogue window not importable: %s" % e)


def test_rows_and_failures_are_worded(monkeypatch):
    D = _window_module()                                       # noqa: N806
    monkeypatch.setattr(D.t.__module__ + ".lang", lambda: "it")
    s = C.summary(PUBLIC)
    assert D.study_row(s)[5:] == ["CC-BY-SA-4.0 (predefinita)", "tutti", "Portico di Saggio B"]
    r = C.summary(RESTRICTED)
    assert D.study_row(r)[6] == "chi ha un ruolo nella stanza, embargo fino al 2099-01-01"
    twin = {"label": "Portico", "studies": 2, "provisional": True, "source": "catalog",
            "custodians": [{"name": "Tizia Caia", "orcid": "0000-0001"}]}
    assert D.twin_row(twin) == ["Portico", "2", "Tizia Caia (0000-0001)", "sì", "catalog"]
    line = D.sources_line({"sources": [{"label": "this catalogue", "status": "ok", "count": 1},
                                       {"label": "cloud", "status": "not_configured"}]})
    assert line == "this catalogue: risponde (1) · cloud: non ancora attivo"
    assert D.failure_words("x", NC.OFFLINE).startswith("⚠ Il Catalogo non risponde")
    assert D.failure_words("x", NC.SIGNED_OUT).startswith("Questo studio non è pubblico")
    assert D.failure_words("http://c/emjson → 403: names no room", NC.REFUSED).endswith(
        "Il Catalogo dice: names no room")


def test_the_window_lists_the_studies_and_the_twins(fake, monkeypatch):
    D = _window_module()                                       # noqa: N806
    from qgis.PyQt.QtCore import QCoreApplication
    import time
    dlg = D.StratiGraphCatalogDialog(fake.node, query="scavo")
    assert dlg.btn_import.isEnabled() is False

    def wait():
        deadline = time.time() + 10
        while dlg._job is not None and dlg._job.isRunning() and time.time() < deadline:
            QCoreApplication.processEvents()
            time.sleep(0.01)
        for _ in range(20):
            QCoreApplication.processEvents()

    dlg.search()
    wait()
    assert dlg.catalog == fake.origin + "/cat-here"
    assert dlg.table.rowCount() == 1 and dlg.table.item(0, 1).text() == "Scavo · pubblico"
    dlg.table.selectRow(0)
    assert dlg.btn_download.isEnabled() and dlg._chosen()["id"] == "study:pub"
    dlg.twins()
    wait()
    assert dlg.table.rowCount() == 1 and dlg.table.item(0, 0).text() == "Portico di Saggio B"
    dlg.table.selectRow(0)
    assert dlg._chosen() is None and not dlg.btn_import.isEnabled()   # a twin is not a study
    dlg.deleteLater()
