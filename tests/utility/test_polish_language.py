"""Polish, the 11th language (5.25.0, 14 Dec 2026): the locale reaches its
.qm, the guide has every chapter, its links land on real headings, and the
pieces that list languages carry «pl». Pure Python."""
from __future__ import annotations

import re
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.utility import tutorial_links as tl  # noqa: E402

DOCS = _ROOT / "docs" / "tutorials"


def _source(rel):
    return (_ROOT / rel).read_text(encoding="utf-8")


def test_the_locale_reaches_the_polish_translation():
    assert "'pl': 'pl_PL'" in _source("pyarchinitPlugin.py")
    assert (_ROOT / "i18n" / "pyarchinit_plugin_pl_PL.ts").exists()
    assert (_ROOT / "i18n" / "pyarchinit_plugin_pl_PL.qm").stat().st_size > 10000


def test_the_guide_has_every_chapter_of_the_italian_one():
    it = sorted(p.name[:2] for p in (DOCS / "it").glob("[0-9][0-9]_*.md"))
    pl = sorted(p.name[:2] for p in (DOCS / "pl").glob("[0-9][0-9]_*.md"))
    assert pl == it and len(pl) == 38
    assert "pl/index" in (DOCS / "index.rst").read_text(encoding="utf-8")


def test_every_polish_table_of_contents_link_lands_on_a_heading():
    broken = []
    for md in (DOCS / "pl").glob("[0-9][0-9]_*.md"):
        text = md.read_text(encoding="utf-8")
        slugs = tl.heading_slugs(text)
        for anchor in re.findall(r"\]\(#([^)\s]+)\)", text):
            if anchor not in slugs:
                broken.append(f"{md.name}#{anchor}")
    assert not broken, broken[:10]


def test_the_viewer_lists_the_polish_chapters_that_exist():
    assert "'pl': 'Polski'" in _source("tabs/Tutorial_viewer.py")
    from modules.utility.tutorials_registry import TUTORIALS
    files = [f for f, _title, _desc in TUTORIALS["pl"]]
    assert len(files) == 38
    assert all((DOCS / "pl" / f).exists() for f in files)


def test_viewer_and_side_panel_share_one_list_of_every_language():
    # il pannello laterale aveva una copia ferma a 34 capitoli e 7 lingue
    from modules.utility.tutorials_registry import TUTORIALS
    assert len(TUTORIALS) == 11
    for lang, items in TUTORIALS.items():
        assert len(items) == 38, lang
        assert all((DOCS / lang / f).exists() for f, _t, _d in items), lang
    for rel in ("tabs/Tutorial_viewer.py", "pyarchinitDockWidget.py"):
        src = _source(rel)
        assert "tutorials_registry import TUTORIALS" in src, rel
        assert "(\"01_configurazione.md\"" not in src, rel     # nessuna copia rimasta


def test_the_stratigraph_windows_speak_polish():
    from gui import stratigraph_i18n, rapporti_check_i18n
    assert "pl" in stratigraph_i18n.LANGS and len(stratigraph_i18n.LANGS) == 11
    assert "pl" in rapporti_check_i18n.LANGS


def test_polish_unit_codes_and_relations():
    from modules.utility import pyarchinit_i18n_stratigraphic as st
    assert st.UNIT_TYPE_ABBREV["pl"] == ("JS", "JSM")
    assert len(st.RELATIONSHIPS["pl"]) == len(st.RELATIONSHIPS["en"])
