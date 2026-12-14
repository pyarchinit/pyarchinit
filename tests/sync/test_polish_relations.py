"""Polish units and relations end to end (5.25.0, 14 Dec 2026).

A Polish record says JS / JSM and «Przykrywa», «Przecięty przez»… The
s3dgraphy library knows ten languages, so pyArchInit grafts Polish into it
(`modules.s3dgraphy.sync.graft_polish`): these tests pin that a Polish row
becomes the right edges, that a row pulled from a room speaks Polish again,
and that the matrix tools read JS / JSM."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture()
def lib():
    # conftest purges s3dgraphy between modules: graft the live copy
    from modules.s3dgraphy.sync import graft_polish
    graft_polish()
    import s3dgraphy.rapporti as R
    return R


def test_polish_relations_become_the_right_edges(lib):
    rows = ("[['Przykrywa','2','1','S'],['Przykryty przez','3','1','S'],"
            "['Wypełnia','4','1','S'],['Przecina','5','1','S'],"
            "['Opiera się o','6','1','S'],['Wiąże się z','7','1','S'],"
            "['Równy','8','1','S']]")
    kinds = [p[0] for p in lib.parse_rapporti(rows)]
    assert kinds == ["overlies", "is_overlain_by", "fills", "cuts",
                     "abuts", "bonded_to", "equals"]


def test_js_and_jsm_are_us_and_usm(lib):
    assert lib.canonical_unita_tipo("JS") == "US"
    assert lib.canonical_unita_tipo("JSM") == "USM"
    assert lib.strip_us_prefix("1.JS12") == "12"
    assert lib.strip_us_prefix("JSM7") == "7"
    assert lib.select_rapporti_label("overlies", "JS", "JSM") not in (">", "<", ">>", "<<")


def test_a_row_pulled_from_a_room_speaks_polish(lib):
    from s3dgraphy.sync import graph_ingestor as G
    assert G._LANG_OF_CODE["JS"] == "pl" and G._LANG_OF_CODE["JSM"] == "pl"
    said = G._relabel_like("[['Copre','2','1','S'],['Tagliato da','3','1','S']]",
                           None, G._LANG_OF_CODE["JS"])
    assert "Przykrywa" in said and "Przecięty przez" in said
    assert lib.voice_in_language("Gli si appoggia", "pl") == "Jest oparty przez"


def test_the_reciprocal_of_a_polish_relation(lib):
    from modules.s3dgraphy.sync.em_native_import import inverse_rapporto
    assert inverse_rapporto("Przykrywa") == "Przykryty przez"
    assert inverse_rapporto("Wypełniony przez") == "Wypełnia"
    assert inverse_rapporto("Wiąże się z") == "Wiąże się z"
    from modules.utility.pyarchinit_i18n_stratigraphic import INVERSE_MAP
    assert INVERSE_MAP["Opiera się o"] == "Jest oparty przez"


def test_the_graphviz_matrix_reads_polish_relations():
    from modules.utility.extended_matrix_renderer import _to_italian
    assert _to_italian("Przykryty przez") == "Coperto da"
    assert _to_italian("Przecina") == "Taglia"
    assert _to_italian(">>") == ">>"


def test_the_yed_converters_know_js_and_jsm():
    for name, us, usm in (("dot.py", "_ALL_US", "_ALL_USM"),
                          ("dottoxml.py", "_ALL_US_PREFIXES", "_ALL_USM_PREFIXES")):
        src = (ROOT / "resources" / "dbfiles" / name).read_text(encoding="utf-8")
        us_line = next(l for l in src.splitlines() if l.startswith(us + " ="))
        usm_line = next(l for l in src.splitlines() if l.startswith(usm + " ="))
        assert "'JS'" in us_line and "'JSM'" in usm_line, name
