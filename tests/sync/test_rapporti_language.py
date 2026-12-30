"""The relations come back in the words of the site (30 Dec 2026): an edge has
no language, and a colleague who started from an empty database read every
site in Italian."""
from __future__ import annotations

import ast
import sqlite3

import pytest

from modules.s3dgraphy import em_export
from modules.s3dgraphy.sync.graph_ingestor import GraphIngestor, hydrate_row_fields_from_data
from modules.utility.pyarchinit_i18n_stratigraphic import RELATIONSHIPS
from tests.sync.test_room_forms import site  # noqa: F401


def _relations(db, name):
    con = sqlite3.connect(db)
    got = {u: sorted((str(e[0]), str(e[1])) for e in ast.literal_eval(r or "[]"))
           for u, r in con.execute(
               "SELECT node_uuid, rapporti FROM us_table WHERE sito = ?", (name,))}
    con.close()
    return got


@pytest.mark.parametrize("empty", (True, False), ids=("empty", "there"))
@pytest.mark.parametrize("lang", sorted(RELATIONSHIPS))
def test_the_relations_keep_the_words_of_the_site(site, tmp_path, lang, empty):  # noqa: F811
    from s3dgraphy.container import load_container_file
    db, name, _uuid = site
    words = RELATIONSHIPS[lang]
    con = sqlite3.connect(db)
    units = con.execute("SELECT node_uuid, us FROM us_table WHERE sito = ? AND unita_tipo = 'US' "
                        "ORDER BY id_us LIMIT 3", (name,)).fetchall()
    con.execute("UPDATE us_table SET rapporti = '[]' WHERE sito = ?", (name,))
    (a, na), (b, nb), (c, nc) = units
    cells = {a: [[words[2], nb], [words[6], nc]], b: [[words[3], na], [words[8], nc]],
             c: [[words[7], na], [words[9], nb]]}
    for unit, entries in cells.items():
        con.execute("UPDATE us_table SET rapporti = ? WHERE node_uuid = ?",
                    (str([e + ["1", name] for e in entries]), unit))
    con.commit()
    con.close()
    before = _relations(db, name)
    path, *_ = em_export.export_site(f"sqlite:///{db}", name, str(tmp_path / "o"), per_saggio=False)
    if empty:
        con = sqlite3.connect(db)
        con.execute("DELETE FROM us_table WHERE sito = ?", (name,))
        con.commit()
        con.close()
    graph = next(iter(load_container_file(path)[0].graphs.values()))
    hydrate_row_fields_from_data(graph)
    done = GraphIngestor().populate_list(graph, db_path=f"sqlite:///{db}", sito=name,
                                         dry_run=False, create_missing_epochs=True)
    assert not done.errors
    after = _relations(db, name)
    assert {u: after[u] for u in cells} == {u: before[u] for u in cells}
