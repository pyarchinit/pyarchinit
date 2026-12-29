"""La porta delle stanze del nodo: indirizzi e impostazioni."""
from __future__ import annotations

import sys
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[2]
_EXT_LIBS = str(PLUGIN_ROOT / "ext_libs")
if _EXT_LIBS in sys.path:
    sys.path.remove(_EXT_LIBS)
sys.path.insert(0, _EXT_LIBS)
for _mod in [m for m in list(sys.modules)
             if m == "s3dgraphy" or m.startswith("s3dgraphy.")]:
    del sys.modules[_mod]


def test_rooms_door_prefers_the_caddy_path(monkeypatch):
    from modules.s3dgraphy.room import room_client

    def node(method, url, payload, token):
        return (200, {}) if url.endswith("/em/rooms/") else (404, {})

    assert room_client.rooms_door("http://x", http=node).endswith("/em/rooms/")

    def bare(method, url, payload, token):
        return (200, {}) if url.endswith("/rooms/") and "/em/" not in url \
            else (404, {})

    assert room_client.rooms_door("http://x", http=bare).endswith("/rooms/")


def test_the_menu_offers_delivery_and_the_node_door():
    import re
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    src = (root / "pyarchinitPlugin.py").read_text(encoding="utf-8")
    assert "Consegna sito alla stanza" in src
    # one way into a room: the StratiGraph dialog, not a second writer
    assert "deliver_site" not in src and "StratiGraphRoomDialog" in src and "rooms_door" in src
    unload = re.search(r"def unload\(self\):(.*?)\n    def ", src, re.S)
    assert unload and "actionRoomDelivery" in unload.group(1)
    assert "actionRoomOpen" in unload.group(1)


def test_probes_use_a_short_timeout():
    """Minor 10 review (metà client): le sonde (health, porta della UI) non
    tengono in ostaggio il chiamante per 30 s l'una."""
    from modules.s3dgraphy.room import room_client
    assert room_client.PROBE_TIMEOUT <= 5
    import inspect
    src = inspect.getsource(room_client.rooms_door)
    sig = inspect.signature(room_client.rooms_door)
    assert sig.parameters["http"].default is room_client._probe_http


def test_room_work_url_points_at_the_stable_per_room_address(monkeypatch):
    """B2: «/em/work/?room=<id>» è l'indirizzo stabile per stanza
    (rooms_ui/rooms.js:1745); sul nodo nudo la stessa pagina vive sotto
    /rooms/work/. L'id viaggia quotato."""
    from modules.s3dgraphy.room import room_client

    def bare(method, url, payload, token):
        # sul nodo nudo le pagine-verbo sono montate IN CIMA (/work/):
        # /rooms/work/ risponde 200 ma è una shell senza script (gli asset
        # relativi ../rooms/* vi risolvono su /rooms/rooms/* → 404) —
        # main.py:5265 «MOUNTED AT THE TOP, not nested under /rooms/»
        return (200, {}) if url.rstrip("/").endswith("/work") \
            and "/em/" not in url and "/rooms/" not in url else (404, {})

    url = room_client.room_work_url("http://x", "scavo 2026/α", http=bare)
    assert url == "http://x/work/?room=scavo%202026%2F%CE%B1"

    def caddy(method, url, payload, token):
        return (200, {}) if "/em/work/" in url else (404, {})

    url = room_client.room_work_url("http://x", "r1", http=caddy)
    assert url == "http://x/em/work/?room=r1"


def test_room_work_url_never_raises_on_a_mute_node(monkeypatch):
    from modules.s3dgraphy.room import room_client

    def dead(method, url, payload, token):
        raise OSError("no route to host")

    url = room_client.room_work_url("http://x", "r1", http=dead)
    assert url.endswith("/em/work/?room=r1")


def test_the_node_is_the_one_of_the_stratigraph_dialog(monkeypatch):
    from modules.s3dgraphy.room import room_client as RC
    for v in (RC.SERVER_URL_VARIABLE, RC.ROOM_ID_VARIABLE):
        monkeypatch.delenv(v, raising=False)
    saved = {RC.QSETTINGS_URL: "http://old", RC.QSETTINGS_ROOM: "r0"}
    monkeypatch.setattr(RC, "_qsetting", lambda k: saved.get(k, ""))
    st = RC.NodeSettings()
    assert (st.server_url, st.room_id) == ("http://old", "r0")
    saved.update({RC.DIALOG_URL: "https://new/em/"})       # never the old room on another node
    st = RC.NodeSettings()
    assert (st.server_url, st.room_id) == ("https://new/em", "")
    saved[RC.DIALOG_ROOM] = "r9"
    assert RC.NodeSettings().room_id == "r9"
    src = (PLUGIN_ROOT / "gui" / "stratigraph_room_dialog.py").read_text(encoding="utf-8")
    assert '"%s"' % RC.DIALOG_URL in src and '"%s"' % RC.DIALOG_ROOM in src
