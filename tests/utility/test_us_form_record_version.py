"""The SU form reads a record's version_number from the database.

The US entity does not map version_number, so the form kept None while the
row said 1: the very first save of any record looked like someone else's
edit («Conflitto di versione») and was not written.
"""
import ast
import sqlite3
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "tabs" / "US_USM.py"


def _helper():
    tree = ast.parse(SRC.read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree)
              if isinstance(n, ast.FunctionDef) and n.name == "_db_record_version")
    ns = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(SRC), "exec"), ns)
    return ns["_db_record_version"]


class _Manager:
    def __init__(self):
        self.c = sqlite3.connect(":memory:")
        self.c.execute("CREATE TABLE us_table (id_us INTEGER, version_number INTEGER DEFAULT 1)")
        self.c.execute("INSERT INTO us_table (id_us) VALUES (7)")

    def query_sql(self, q):
        return self.c.execute(q).fetchall()


class _Form:
    def __init__(self, mgr):
        self.DB_MANAGER = mgr


def test_reads_the_stored_version():
    assert _helper()(_Form(_Manager()), 7) == 1


def test_unknown_record_or_no_manager_is_none():
    f = _helper()
    assert f(_Form(_Manager()), 99) is None
    assert f(_Form(_Manager()), None) is None
    assert f(_Form(None), 7) is None


def test_fill_fields_uses_it_when_the_entity_has_no_version():
    src = SRC.read_text(encoding="utf-8")
    assert "self.current_record_version = self._db_record_version(self.editing_record_id)" in src
