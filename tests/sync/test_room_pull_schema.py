"""5.19.5-alpha: a pull into a database just created from the template, then
one edit, sends ONE field — not the columns the template lacked (organici,
inorganici, filled empty by pyArchInit afterwards) nor the scene's anchor."""
import shutil
import sqlite3
import sys
import types
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
for _p in (_ROOT, _ROOT / "ext_libs"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
pytest.importorskip("s3dgraphy")


def test_the_us_columns_are_completed_before_the_pull(tmp_path):
    from modules.stratigraph.room_sync import _complete_us_columns
    db = tmp_path / "e.sqlite"
    shutil.copy(_ROOT / "resources" / "dbfiles" / "pyarchinit.sqlite", db)
    cols = lambda: {r[1] for r in sqlite3.connect(db).execute("pragma table_info(us_table)")}
    _complete_us_columns(f"sqlite:///{db}")
    assert {"organici", "inorganici"} <= cols()
    _complete_us_columns("postgresql://x/y")          # nothing to do, no error


def test_the_scene_anchor_is_never_an_edit():
    from modules.stratigraph.room_sync import _without_noise
    delta = types.SimpleNamespace(nodes=[], edges=[], ops=[
        {"op": "update_field", "node_id": "geo_Scavo", "field": "data.shift_x", "value": 0.0},
        {"op": "update_field", "node_id": "u1", "field": "data.colore", "value": "Grigio"}])
    kept = _without_noise(delta, set()).ops
    assert [o["field"] for o in kept] == ["data.colore"]
