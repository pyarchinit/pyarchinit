"""I nomi delle cinque icone della barra della gestione cantiere in tutte le
11 lingue (5.30.0): prima erano scritti a mano in quattro blocchi di
pyarchinitPlugin.py, in inglese fuori da it/en/de."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = (ROOT / "pyarchinitPlugin.py").read_text(encoding="utf-8")


def _names():
    for n in ast.walk(ast.parse(SRC)):
        if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "CANTIERE_ACTION_NAMES" for t in n.targets):
            return ast.literal_eval(n.value)


def test_undici_lingue_cinque_nomi():
    names = _names()
    assert set(names) == {"it", "en", "de", "es", "fr", "ar", "ca", "ro", "pt", "el", "pl"}
    assert all(len(v) == 5 and all(x.strip() for x in v) for v in names.values())
    assert names["pl"][0] == "Panel wykopalisk"


def test_nessun_nome_scritto_a_mano_nei_quattro_blocchi():
    assert SRC.count("_nomi = cantiere_action_names()") == 4
    assert 'QAction(QIcon(icon_cantiere), "' not in SRC
