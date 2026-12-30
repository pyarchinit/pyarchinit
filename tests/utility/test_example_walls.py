"""A wall of the example database has one length, the USM one (30 Dec 2026)."""
import sqlite3
from pathlib import Path


def test_a_wall_has_one_length():
    db = Path(__file__).resolve().parents[2] / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
    con = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
    both, walls = con.execute(
        "SELECT sum(lunghezza_max IS NOT NULL), count(*) FROM us_table "
        "WHERE lunghezza_usm IS NOT NULL").fetchone()
    con.close()
    assert (both, walls) == (0, 30)
