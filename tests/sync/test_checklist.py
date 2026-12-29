"""``documentazione`` goes and comes back in the 11 languages (29 Dec 2026).

Spanish, Portuguese, Catalan, Romanian, Greek, Arabic and Polish checklists
were lost, references («Tav. 3») too; every «Yes» came back «Si»."""
from __future__ import annotations

import sqlite3

import pytest

from modules.s3dgraphy import em_export
from modules.s3dgraphy.sync import checklist as CL
from modules.s3dgraphy.sync.graph_ingestor import GraphIngestor, hydrate_row_fields_from_data
from tests.sync.test_room_forms import _set, site  # noqa: F401

CASES = [
    [["Fotografie", "Si"], ["Sezioni", "Si"]],
    [["Photographs", "Yes"], ["Plans", "Yes"]],
    [["Fotografien", "Ja"], ["Pläne", "Ja"]],
    [["Fotografías", "Sí"], ["Secciones", "Sí"]],
    [["Photographies", "Oui"], ["Coupes", "Oui"]],
    [["صور فوتوغرافية", "نعم"], ["مقاطع", "نعم"]],
    [["Seccions", "Sí"], ["Fotoplànols", "Sí"]],
    [["Fotografii", "Da"], ["Secțiuni", "Da"]],
    [["Secções", "Sim"], ["Diapositivos", "Sim"]],
    [["Φωτογραφίες", "Ναι"], ["Τομές", "Ναι"]],
    [["Przekroje", "Tak"], ["Slajdy", "Tak"]],
    [["Fotografie", "Tav. 3"], ["Fotografie", "Tav. 4"], ["Sezioni", "Si"]],
]


def _back(db, name, uuid_, tmp_path, delete):
    from s3dgraphy.container import load_container_file
    path, *_ = em_export.export_site(f"sqlite:///{db}", name, str(tmp_path / "o"), per_saggio=False)
    con = sqlite3.connect(db)
    if delete:
        con.execute("DELETE FROM us_table WHERE sito = ?", (name,))
        con.commit()
    container, _ = load_container_file(path)
    graph = next(iter(container.graphs.values()))
    hydrate_row_fields_from_data(graph)
    result = GraphIngestor().populate_list(
        graph, db_path=f"sqlite:///{db}", sito=name, dry_run=False, create_missing_epochs=True)
    assert not result.errors
    value = con.execute("SELECT documentazione FROM us_table WHERE node_uuid = ?",
                        (uuid_,)).fetchone()[0]
    con.close()
    return CL.pairs(value)


@pytest.mark.parametrize("rows", CASES, ids=lambda r: r[-1][0])
def test_every_answer_comes_back_as_written(site, tmp_path, rows):  # noqa: F811
    db, name, uuid_ = site
    con = sqlite3.connect(db)
    con.execute("UPDATE us_table SET documentazione = '[]' WHERE sito = ?", (name,))
    con.commit()
    con.close()
    _set(db, uuid_, documentazione=str(rows))
    assert sorted(_back(db, name, uuid_, tmp_path, True)) == sorted(rows)


def test_a_record_that_is_there_keeps_its_words_and_its_order(site, tmp_path):  # noqa: F811
    db, name, uuid_ = site
    rows = [["Voce mia", "sì"], ["Fotografie", "Tav. 3"], ["Altra voce", "X"]]
    _set(db, uuid_, documentazione=str(rows))
    assert _back(db, name, uuid_, tmp_path, False) == rows
