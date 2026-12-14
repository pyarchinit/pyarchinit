"""Page numbers of the PDF sheets in the QGIS language (14 Dec 2026).

Every sheet wrote «Pag. 1 di 2» whatever the language. The canvases draw
with the default Helvetica (WinAnsi), so Greek and Arabic get a neutral
«1 / 2» instead of letters it cannot show."""
from __future__ import annotations

_FORMATS = {
    'it': "Pag. %d di %d",
    'en': "Page %d of %d",
    'de': "Seite %d von %d",
    'fr': "Page %d sur %d",
    'es': "Pág. %d de %d",
    'ca': "Pàg. %d de %d",
    'pt': "Pág. %d de %d",
    'ro': "Pag. %d din %d",
    'pl': "Str. %d z %d",
}


def current_language() -> str:
    try:
        from qgis.core import QgsSettings
        return str(QgsSettings().value("locale/userLocale", "it", type=str) or "it")[:2]
    except Exception:                               # noqa: BLE001 — outside QGIS
        return "it"


def page_label(page: int, total: int, lang: str | None = None) -> str:
    """«Pag. 1 di 2», «Page 1 of 2», «Str. 1 z 2» … ; «1 / 2» for el, ar."""
    fmt = _FORMATS.get(lang or current_language(), "%d / %d")
    return fmt % (page, total)
