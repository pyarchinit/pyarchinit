"""Page numbers of the PDF sheets in the QGIS language (14 Dec 2026).

Every sheet wrote «Pag. 1 di 2» whatever the language. The canvases draw
with the default Helvetica (WinAnsi), so Arabic gets a neutral «1 / 2»;
Greek «Σελ. 1 από 2» (15 Dec 2026) is drawn in Cambria (:func:`label_font`)."""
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
    'el': "Σελ. %d από %d",
}


def current_language() -> str:
    try:
        from qgis.core import QgsSettings
        return str(QgsSettings().value("locale/userLocale", "it", type=str) or "it")[:2]
    except Exception:                               # noqa: BLE001 — outside QGIS
        return "it"


def page_label(page: int, total: int, lang: str | None = None) -> str:
    """«Pag. 1 di 2», «Page 1 of 2», «Str. 1 z 2», «Σελ. 1 από 2» … ; «1 / 2» for ar."""
    fmt = _FORMATS.get(lang or current_language(), "%d / %d")
    return fmt % (page, total)


# 15 Dec 2026: the sheet's own language. The builders hand the canvas class
# to reportlab (``canvasmaker``), so the language rides on a subclass:
# ``doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_X, 'de'))``;
# the canvas reads ``self.pdf_lang`` (None: the QGIS language, as before).
_LANG_CANVASES = {}


def lang_canvas(canvas_cls, lang):
    """``canvas_cls`` with ``pdf_lang = lang`` (one class per pair, cached)."""
    key = (canvas_cls, lang)
    cls = _LANG_CANVASES.get(key)
    if cls is None:
        cls = type(canvas_cls.__name__, (canvas_cls,), {'pdf_lang': lang})
        _LANG_CANVASES[key] = cls
    return cls


def label_font(lang, font):
    """Font for the page label: ``font``, or Cambria for Greek when ``font``
    is a standard PDF font (Helvetica, Times… have no Greek letters)."""
    lang = lang or current_language()
    if str(lang)[:2] == 'el' and not str(font).lower().startswith(('cambria', 'dejavu')):
        try:
            from reportlab.pdfbase import pdfmetrics
            if 'Cambria' in pdfmetrics.getRegisteredFontNames():
                return 'Cambria'
        except Exception:                           # noqa: BLE001
            pass
    return font
