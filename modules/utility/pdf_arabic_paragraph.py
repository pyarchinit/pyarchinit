# -*- coding: utf-8 -*-
"""Arabic Paragraphs that wrap in the right order (15 Dec 2026).

``pdf_arabic.ar_markup`` turns each run of a markup into visual Arabic, but
a run longer than its cell is then broken by ReportLab, and the first visual
line holds the *end* of the sentence. ``ar_text(text, width, size)`` breaks
the lines first, but only for plain text and only when the width is known.

``ArabicParagraph`` waits for the width: ReportLab calls ``wrap(width, …)``
with the real width of the cell, and only then the markup is broken into
lines (``<br/>``) and every line is put in visual order. Each line of the
markup (separated by ``<br/>``) is handled on its own:

* a line with no Arabic letters stays as it is (tags included);
* a line with Arabic becomes plain visual text; it stays bold when all its
  text was bold (``<b>label</b>``), otherwise its inline tags are dropped,
  so «<b>(No.: </b>12<b>)</b>» reads right to left as one line.

So the PDF modules keep their markup (``"<b>" + label + "</b><br/>" +
_esc(value)``) and only swap ``Paragraph`` for ``paragraph_for(lang)``.
"""
from __future__ import annotations

import re
from xml.sax.saxutils import unescape as _xml_unescape

from reportlab.platypus.paragraph import Paragraph

from .pdf_arabic import AR_FONT, AR_FONT_BOLD, ar_style, ar_text, arabic_ready, has_arabic

_TOKENS = re.compile(r'(<[^>]*>)')
_TAG_NAME = re.compile(r'<\s*(/?)\s*([a-zA-Z]+)')


def is_arabic(lang):
    """True when ``lang`` is Arabic and Arabic can really be drawn."""
    return str(lang or '')[:2].lower() == 'ar' and arabic_ready()


def label_lang(lang):
    """The label table to use: 'ar' falls back to 'en' when Arabic cannot be
    drawn (no libraries or no font): English labels, as before."""
    lang = str(lang or 'en')[:2].lower()
    return 'en' if lang == 'ar' and not arabic_ready() else lang


def _tag(tok):
    m = _TAG_NAME.match(tok)
    if not m:
        return ''
    return m.group(1) + m.group(2).lower()


def ar_wrap_markup(markup, width=None, size=10):
    """Paragraph markup → markup whose Arabic lines are in visual order and,
    with ``width``, already broken to fit it (see the module docstring)."""
    markup = '' if markup is None else str(markup)
    if not has_arabic(markup):
        return markup
    lines, toks, runs = [], [], []
    bold = start_bold = False
    for i, tok in enumerate(_TOKENS.split(markup)):
        if i % 2:
            name = _tag(tok)
            if name == 'br':
                lines.append((toks, runs, start_bold, bold))
                toks, runs, start_bold = [], [], bold
                continue
            if name == 'b':
                bold = True
            elif name == '/b':
                bold = False
            toks.append(tok)
        elif tok:
            toks.append(tok)
            runs.append((_xml_unescape(tok), bold))
    lines.append((toks, runs, start_bold, bold))

    out = []
    for toks, runs, b_start, b_end in lines:
        plain = ' '.join(''.join(t for t, _ in runs).split())
        if not has_arabic(plain):
            out.append(''.join(toks))
            continue
        line_bold = all(b for t, b in runs if t.strip())
        font = AR_FONT_BOLD if line_bold else AR_FONT
        body = ar_text(plain, width=width, size=size, font=font) if width else ar_text(plain)
        if line_bold:
            body = '<b>%s</b>' % body.replace('<br/>', '</b><br/><b>')
        out.append(('</b>' if b_start else '') + body + ('<b>' if b_end else ''))
    return '<br/>'.join(out)


class ArabicParagraph(Paragraph):
    """A Paragraph whose Arabic lines are broken at the width it gets."""
    _ar_source = None
    _ar_width = None

    def wrap(self, availWidth, availHeight):
        if self._ar_source is not None and availWidth != self._ar_width:
            self._ar_width = availWidth
            st = self.style
            width = availWidth - st.leftIndent - st.rightIndent
            # a little room: bold, kerning and rounding must not add a line
            Paragraph.__init__(self, ar_wrap_markup(self._ar_source, width * 0.97, st.fontSize), st)
        return Paragraph.wrap(self, availWidth, availHeight)


def _is_bold_font(name):
    name = str(name or '').lower()
    return 'bold' in name or name.endswith('bd') or name in ('cambriab', 'calibrib', 'arialbd', 'verab')


def ar_paragraph(markup, style, **kw):
    """Paragraph for Arabic: Arabic font, lines in order, right aligned
    (centred text stays centred)."""
    st = ar_style(style, align_right=getattr(style, 'alignment', 0) != 1)
    if _is_bold_font(getattr(style, 'fontName', '')):
        st.fontName = AR_FONT_BOLD          # e.g. 'cambriab' headings
    p = ArabicParagraph(ar_wrap_markup(markup, None, st.fontSize), st, **kw)
    p._ar_source = '' if markup is None else str(markup)
    return p


def paragraph_for(lang):
    """``Paragraph`` for every language, ``ar_paragraph`` for Arabic."""
    return ar_paragraph if is_arabic(lang) else Paragraph


def mirror_rows(rows, col_widths=None):
    """A list (one record per row) read right to left: cells and column
    widths reversed. Returns (rows, col_widths)."""
    rows = [list(reversed(list(r))) for r in rows]
    if isinstance(col_widths, (list, tuple)):
        col_widths = list(reversed(list(col_widths)))
    return rows, col_widths
