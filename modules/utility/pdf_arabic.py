"""Testo arabo nei PDF di ReportLab.

ReportLab non unisce le lettere arabe e non scrive da destra a sinistra:
senza aiuto l'arabo esce a lettere staccate e a rovescio, e Cambria non ha
nemmeno i caratteri (quadratini). Qui:

* ``arabic_reshaper`` sceglie la forma giusta di ogni lettera (iniziale,
  mediana, finale, isolata) e le legature;
* ``python-bidi`` mette i caratteri nell'ordine visivo (destra → sinistra,
  i numeri e le parole latine restano leggibili);
* il font è DejaVu Sans, che ha arabo, latino (anche ą ł ș), greco; arriva
  con matplotlib, già richiesto dal plugin, oppure dal sistema.

Se manca qualcosa (librerie non installate, nessun font), ``arabic_ready()``
è False e i moduli PDF tornano alle etichette inglesi, come prima della
5.25.3.

Uso tipico in un modulo PDF::

    from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT
    if lang == 'ar' and arabic_ready():
        style = ar_style(styNormal)                       # font + allineamento a destra
        cell = Paragraph(ar_markup("<b>%s</b><br/>%s" % (label, _esc(value))), style)

``ar_markup`` lavora solo sul testo fuori dai tag, quindi ``<b>``, ``<br/>``
e le entità (``&amp;``) restano come sono. Ogni riga (separata da ``<br/>``)
viene ordinata da sola. Un testo lungo che va a capo dentro la cella va
passato con ``width``/``size`` (``ar_text(t, width=200, size=9)``): le righe
si spezzano prima di girarle, altrimenti la prima riga visiva sarebbe la
fine della frase.
"""
from __future__ import annotations

import os
import re
import sys
from xml.sax.saxutils import escape as _xml_escape, unescape as _xml_unescape

AR_FONT = 'DejaVuAr'
AR_FONT_BOLD = 'DejaVuAr-Bold'

_ARABIC = re.compile('[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]')
_TAG = re.compile(r'(<[^>]*>)')
_state = {}


def _font_candidates():
    """(regular, bold) paths, in order of preference."""
    out = []
    try:
        import matplotlib
        d = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
        out.append((os.path.join(d, 'DejaVuSans.ttf'), os.path.join(d, 'DejaVuSans-Bold.ttf')))
    except Exception:
        pass
    for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/dejavu', '/usr/share/fonts/TTF',
              os.path.expanduser('~/Library/Fonts'), os.path.expanduser('~/.local/share/fonts')):
        out.append((os.path.join(d, 'DejaVuSans.ttf'), os.path.join(d, 'DejaVuSans-Bold.ttf')))
    windir = os.environ.get('WINDIR', r'C:\Windows')
    out.append((os.path.join(windir, 'Fonts', 'arial.ttf'), os.path.join(windir, 'Fonts', 'arialbd.ttf')))
    out.append(('/System/Library/Fonts/Supplemental/Arial Unicode.ttf',
                '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'))
    return out


def _ext_libs_on_path():
    """The plugin puts its ext_libs on sys.path at QGIS start-up; scripts
    and tests that import this module directly may not have it yet."""
    plugin_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ext_libs = os.path.join(plugin_dir, 'ext_libs')
    if os.path.isdir(ext_libs) and ext_libs not in sys.path:
        sys.path.append(ext_libs)          # last: never shadows what QGIS ships


def _libs():
    if 'libs' not in _state:
        try:
            try:
                import arabic_reshaper
            except ImportError:
                _ext_libs_on_path()
                import arabic_reshaper
            # The pure-Python algorithm mirrors brackets and < > in
            # right-to-left runs (rule L4); the compiled get_display of
            # python-bidi 0.5/0.6 does not: «(أ)» came out «)أ(» and
            # «القيمة < 5» turned into «> 5».
            from bidi.algorithm import get_display
            # keep the harakat (shadda, vowels): the default deletes them
            reshaper = arabic_reshaper.ArabicReshaper(configuration={'delete_harakat': False})
            _state['libs'] = (reshaper.reshape, get_display)
        except Exception:
            _state['libs'] = None
    return _state['libs']


def register_font():
    """Register AR_FONT / AR_FONT_BOLD (with a <b> family); True if done."""
    if 'font' in _state:
        return _state['font']
    ok = False
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.pdfmetrics import registerFontFamily
        from reportlab.pdfbase.ttfonts import TTFont
        for regular, bold in _font_candidates():
            if not os.path.isfile(regular):
                continue
            try:
                pdfmetrics.registerFont(TTFont(AR_FONT, regular))
                pdfmetrics.registerFont(TTFont(AR_FONT_BOLD, bold if os.path.isfile(bold) else regular))
                registerFontFamily(AR_FONT, normal=AR_FONT, bold=AR_FONT_BOLD,
                                   italic=AR_FONT, boldItalic=AR_FONT_BOLD)
                ok = True
                break
            except Exception:
                continue
    except Exception:
        ok = False
    _state['font'] = ok
    return ok


def arabic_ready():
    """True when Arabic can really be drawn (libraries + font)."""
    return _libs() is not None and register_font()


def has_arabic(text):
    return bool(text) and bool(_ARABIC.search(str(text)))


def _visual(line):
    reshape, get_display = _libs()
    return get_display(reshape(line), base_dir='R')


def _wrap(text, width, size, font):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    reshape = _libs()[0]
    lines, cur = [], ''
    for word in text.split():
        trial = (cur + ' ' + word).strip()
        if cur and stringWidth(reshape(trial), font, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def ar_text(text, width=None, size=None, font=AR_FONT, escape=True):
    """Plain text (not markup) → visual Arabic, XML-escaped for a Paragraph.

    Text with no Arabic letters is returned unchanged (only escaped). With
    ``width`` and ``size`` the text is broken into lines first, joined with
    ``<br/>``, so a long Arabic value reads top to bottom."""
    text = '' if text is None else str(text)
    if not has_arabic(text) or _libs() is None:
        return _xml_escape(text) if escape else text
    out = []
    for para in text.split('\n'):
        lines = _wrap(para, width, size, font) if (width and size) else [para]
        out.extend(_visual(line) for line in lines)
    out = [(_xml_escape(o) if escape else o) for o in out]
    return '<br/>'.join(out)


def ar_markup(markup):
    """Paragraph markup → same markup with every text run in visual Arabic.

    Tags are kept; each run between tags is unescaped, ordered, escaped
    again. Use it on label markup such as ``<b>label</b><br/>value``."""
    if markup is None:
        return ''
    markup = str(markup)
    if not has_arabic(markup) or _libs() is None:
        return markup
    parts = _TAG.split(markup)
    for i, part in enumerate(parts):
        if i % 2 == 0 and has_arabic(part):
            parts[i] = _xml_escape(_visual(_xml_unescape(part)))
    return ''.join(parts)


def ar_style(style, name=None, align_right=True):
    """A copy of ``style`` with the Arabic font (and right alignment)."""
    from reportlab.lib.styles import ParagraphStyle
    register_font()
    s = ParagraphStyle(name or (style.name + '_ar'), parent=style)
    s.fontName = AR_FONT
    if align_right:
        s.alignment = 2          # TA_RIGHT
    return s


def ar_string(text):
    """For canvas.drawString / drawRightString: visual order, no escaping."""
    text = '' if text is None else str(text)
    if not has_arabic(text) or _libs() is None:
        return text
    return _visual(text)
