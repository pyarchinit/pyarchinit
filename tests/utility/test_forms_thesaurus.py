"""Il vocabolario delle schede nelle 11 lingue (5.30.0).

- i file ``modules/db/thesaurus_data/forms_<lingua>.json`` hanno tutti le
  stesse voci (tabella, codice, sigla) nello stesso ordine dell'italiano;
- fuori i dati del progetto d'esempio (persone, aree, anni…);
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.db import forms_thesaurus as ft  # noqa: E402

DATA = _ROOT / "modules" / "db" / "thesaurus_data"


def _load(code):
    return json.loads((DATA / f"forms_{code}.json").read_text(encoding="utf-8"))


def test_ogni_lingua_ha_le_stesse_voci_dell_italiano():
    it = _load("it")
    keys = [(r[0], r[4], r[1]) for r in it]
    assert len(it) > 700
    for code in ft.LANGUAGES:
        rows = _load(code)
        assert [(r[0], r[4], r[1]) for r in rows] == keys, code
        assert all(str(r[2]).strip() for r in rows), code
        if code != "it":
            # tradotte davvero: la gran parte diversa dall'italiano
            uguali = sum(1 for a, b in zip(it, rows) if a[2] == b[2])
            assert uguali < len(it) * 0.4, (code, uguali)


def test_fuori_i_dati_del_progetto_d_esempio():
    esclusi = {("us_table", "2.16"), ("us_table", "2.17"), ("us_table", "2.18"), ("us_table", "2.1"),
               ("us_table", "2.2"), ("inventario_materiali_table", "3.14"),
               ("inventario_materiali_table", "3.13"), ("site_table", "1.4")}
    assert not {(r[0], r[4]) for r in _load("it")} & esclusi
