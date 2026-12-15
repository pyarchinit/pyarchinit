"""Blank PDF sheets to fill in by hand (15 Dec 2026).

Every form that prints a sheet can also print it empty: same layout, same
language, no values, and the free-text rows (description, interpretation,
notes…) stretched so the table fills the page — room to write on paper in
the field. Two pieces, shared by every sheet:

* :func:`grow_rows` — a ReportLab ``Table`` rebuilt with taller rows so it
  reaches the bottom of the frame (spans, grid and backgrounds kept);
* :func:`add_blank_sheet_button` — a «Scheda vuota» button next to the
  form's own PDF button, labelled in the 11 languages.
"""
from __future__ import annotations

import copy

#: Button text in the 11 languages.
BUTTON_LABEL = {
    'it': "Scheda vuota",
    'en': "Blank sheet",
    'de': "Leeres Formular",
    'fr': "Fiche vierge",
    'es': "Ficha en blanco",
    'ca': "Fitxa en blanc",
    'ro': "Fișă goală",
    'pt': "Ficha em branco",
    'el': "Κενό δελτίο",
    'pl': "Pusta karta",
    'ar': "بطاقة فارغة",
}

#: Tooltip in the 11 languages.
BUTTON_TIP = {
    'it': "PDF della scheda senza valori, con i campi di testo allungati fino a riempire la pagina, da stampare e compilare a mano",
    'en': "PDF of the sheet with no values, the text fields stretched to fill the page, to print and fill in by hand",
    'de': "PDF des Formulars ohne Werte, Textfelder bis zum Seitenende verlängert, zum Ausdrucken und Ausfüllen von Hand",
    'fr': "PDF de la fiche sans valeurs, champs de texte agrandis jusqu'au bas de la page, à imprimer et remplir à la main",
    'es': "PDF de la ficha sin valores, con los campos de texto alargados hasta llenar la página, para imprimir y rellenar a mano",
    'ca': "PDF de la fitxa sense valors, amb els camps de text allargats fins a omplir la pàgina, per imprimir i omplir a mà",
    'ro': "PDF al fișei fără valori, cu câmpurile de text extinse până la sfârșitul paginii, de tipărit și completat de mână",
    'pt': "PDF da ficha sem valores, com os campos de texto alongados até encher a página, para imprimir e preencher à mão",
    'el': "PDF του δελτίου χωρίς τιμές, με τα πεδία κειμένου επεκταμένα ως το τέλος της σελίδας, για εκτύπωση και συμπλήρωση με το χέρι",
    'pl': "PDF karty bez wartości, z polami tekstowymi wydłużonymi do końca strony, do wydruku i wypełnienia ręcznie",
    'ar': "ملف PDF للبطاقة بدون قيم، مع توسيع حقول النص حتى نهاية الصفحة، للطباعة والتعبئة باليد",
}

_STYLE_ATTRS = ('_cellStyles', '_bkgrndcmds', '_linecmds', '_spanCmds',
                '_nosplitCmds', '_srflcmds', '_sircmds')


def _lang(lang) -> str:
    return str(lang or 'en').lower()[:2]


def button_label(lang) -> str:
    return BUTTON_LABEL.get(_lang(lang), BUTTON_LABEL['en'])


def grow_rows(table, avail_width, avail_height, rows=None, weights=None,
              min_extra=0.0):
    """Return ``table`` rebuilt so it is ``avail_height`` tall.

    ``rows``: indices of the rows that take the extra height (default: all
    rows); ``weights``: their shares (default: equal). Negative indices count
    from the end. The table is returned unchanged when it is already as tall
    as the frame (a sheet that runs over several pages), so a blank sheet
    never gains a page because of this.

    ReportLab keeps the row heights it computed in ``_argH``/``_rowHeights``
    and changing them in place moves the content of the wrong rows, so a new
    ``Table`` is built with the same cells, column widths and style commands.
    """
    from reportlab.platypus import Table

    table.wrap(avail_width, avail_height)
    heights = list(table._rowHeights)
    total = sum(heights)
    extra = float(avail_height) - total
    if extra <= min_extra or not heights:
        return table
    n = len(heights)
    rows = list(range(n)) if rows is None else [r % n for r in rows]
    if not rows:
        return table
    weights = list(weights) if weights is not None else [1.0] * len(rows)
    share = sum(weights) or 1.0
    for r, w in zip(rows, weights):
        heights[r] += extra * w / share

    new = Table(table._cellvalues, colWidths=table._argW, rowHeights=heights,
                repeatRows=getattr(table, 'repeatRows', 0),
                hAlign=getattr(table, 'hAlign', 'CENTER'))
    for attr in _STYLE_ATTRS:
        if hasattr(table, attr):
            setattr(new, attr, copy.copy(getattr(table, attr)))
    return new


def add_blank_sheet_button(form, anchor, callback, lang, object_name='pushButton_blank_sheet'):
    """Put a «Scheda vuota» button right after ``anchor`` (the form's PDF
    button) and connect it to ``callback``. Returns the button.

    The button goes into the anchor's layout when it has one; otherwise it is
    placed beside the anchor in the same parent widget."""
    from qgis.PyQt.QtWidgets import QPushButton

    existing = getattr(form, object_name, None)
    if existing is not None:
        return existing
    parent = anchor.parentWidget()
    button = QPushButton(button_label(lang), parent)
    button.setObjectName(object_name)
    button.setToolTip(BUTTON_TIP.get(_lang(lang), BUTTON_TIP['en']))
    button.clicked.connect(lambda *_: callback())
    # the layout holding the anchor, also a nested one (a QHBoxLayout inside
    # the tab's grid)
    layout = _layout_of(parent.layout() if parent is not None else None, anchor)
    placed = False
    if layout is not None:
        index = layout.indexOf(anchor)
        if hasattr(layout, 'getWidgetPosition') and hasattr(layout, 'insertRow'):   # QFormLayout
            row, _role = layout.getWidgetPosition(anchor)
            layout.insertRow(row + 1, button)
            placed = True
        else:
            insert = getattr(layout, 'insertWidget', None)
            if insert is not None:
                insert(index + 1, button)
                placed = True
            elif hasattr(layout, 'getItemPosition'):        # QGridLayout
                row, col, rspan, cspan = layout.getItemPosition(index)
                if not any(layout.itemAtPosition(row + rspan, c) for c in range(col, col + cspan)):
                    layout.addWidget(button, row + rspan, col, 1, cspan)
                else:
                    # the cell below is taken: anchor and button side by side
                    # in the anchor's cell
                    from qgis.PyQt.QtWidgets import QHBoxLayout, QWidget
                    box = QWidget(parent)
                    pair = QHBoxLayout(box)
                    pair.setContentsMargins(0, 0, 0, 0)
                    layout.removeWidget(anchor)
                    pair.addWidget(anchor)
                    pair.addWidget(button)
                    layout.addWidget(box, row, col, rspan, cspan)
                placed = True
    if not placed:
        g = anchor.geometry()
        button.setGeometry(g.x(), g.y() + g.height() + 4, max(g.width(), 120), g.height())
        button.show()
        if parent is not None and parent.layout() is None:      # room for it
            parent.setMinimumHeight(max(parent.minimumHeight(), button.geometry().bottom() + 6))
    setattr(form, object_name, button)
    return button


def _layout_of(layout, widget):
    """The layout (``layout`` or one nested in it) that holds ``widget``."""
    if layout is None:
        return None
    if layout.indexOf(widget) >= 0:
        return layout
    for i in range(layout.count()):
        child = layout.itemAt(i).layout()
        found = _layout_of(child, widget) if child is not None else None
        if found is not None:
            return found
    return None


#: ASCII word added to the sheet's file name («Scheda_US.pdf» →
#: «Scheda_US_vuota.pdf»), so a blank sheet never overwrites a filled one.
BLANK_SUFFIX = {
    'it': 'vuota', 'en': 'blank', 'de': 'leer', 'fr': 'vierge',
    'es': 'en_blanco', 'ca': 'en_blanc', 'ro': 'goala', 'pt': 'em_branco',
    'el': 'keno', 'pl': 'pusta', 'ar': 'farigha',
}


def blank_file_name(name: str, lang) -> str:
    """``'Scheda_US.pdf'`` → ``'Scheda_US_vuota.pdf'`` (any extension, or none)."""
    import os
    root, ext = os.path.splitext(str(name))
    return '%s_%s%s' % (root, BLANK_SUFFIX.get(_lang(lang), BLANK_SUFFIX['en']), ext)


# --------------------------------------------------------------------------
# Whole pages (15 Dec 2026): a page of a blank sheet can hold several
# flowables (the TMA sheet is a column of section tables); FillFrame lays them
# out one under the other and stretches the tables it is told to, so that the
# last line of the page sits on the frame's bottom edge. Short fields get
# first a minimum height (room for one handwritten line), then the rest of
# the page goes to the free-text rows by weight.

#: Minimum room for one handwritten line: 0.8 cm.
HAND_LINE = 0.8 * 72 / 2.54


class Grow(object):
    """How a table of a page grows.

    ``share``: its part of the free height among the page's growing tables;
    ``rows``/``weights``: the rows taking that height (default: all, equal);
    ``floor``: minimum height of the rows in ``floor_rows`` (default: every
    row taller than 0 but the first, the sheet's title), given before the
    weighted rows get the rest; ``reset``: the weighted rows start from the
    height of their content (an empty field), not from the minimum height
    the filled sheet gives them, so the short fields get their floor first;
    ``top``: every label at the top of its cell (the space under it is for
    writing). ``floor_rows='all'``: every row (a table with no title row)."""

    def __init__(self, rows=None, weights=None, share=1.0, floor=0.0, floor_rows=None,
                 reset=True, top=True):
        self.rows = rows
        self.weights = weights
        self.share = share
        self.floor = floor
        self.floor_rows = floor_rows
        self.reset = reset
        self.top = top


def _rebuild(table, heights):
    """``table`` with new row heights (cells, widths and styles kept)."""
    from reportlab.platypus import Table

    new = Table(table._cellvalues, colWidths=table._argW, rowHeights=heights,
                repeatRows=getattr(table, 'repeatRows', 0),
                hAlign=getattr(table, 'hAlign', 'CENTER'))
    for attr in _STYLE_ATTRS:
        if hasattr(table, attr):
            setattr(new, attr, copy.copy(getattr(table, attr)))
    return new


def _prepare(table, avail_width, grow):
    """Row heights of ``table`` before it grows (the weighted rows down to
    their content when ``grow.reset``) and the height each row lacks to
    reach ``grow.floor``: (heights, {row: missing})."""
    table.wrap(avail_width, 1e7)
    heights = list(table._rowHeights)
    n = len(heights)
    if not n:
        return heights, {}
    if grow.reset and grow.rows is not None:
        rows = [r % n for r in grow.rows]
        trial = list(heights)
        for r in rows:
            trial[r] = None
        natural = _rebuild(table, trial)
        natural.wrap(avail_width, 1e7)
        for r in rows:
            heights[r] = min(heights[r], natural._rowHeights[r])
    need = {}
    if grow.floor:
        if grow.floor_rows == 'all':
            floor_rows = list(range(n))
        elif grow.floor_rows is not None:
            floor_rows = [r % n for r in grow.floor_rows]
        else:
            floor_rows = [r for r in range(1, n) if heights[r] > 0]
        need = {r: grow.floor - heights[r] for r in floor_rows if heights[r] < grow.floor}
    return heights, need


def fill_rows(table, avail_width, target_height, grow):
    """``table`` rebuilt ``target_height`` tall following ``grow`` (a
    :class:`Grow`): floors first, then the weighted rows. Unchanged when
    already as tall."""
    heights, need = _prepare(table, avail_width, grow)
    n = len(heights)
    if not n:
        return table
    extra = float(target_height) - sum(heights)
    if extra <= 0.01:
        return table
    total = sum(need.values())
    if total > 0:
        take = min(extra, total)
        for r, k in need.items():
            heights[r] += k * take / total
        extra -= take
    if extra > 0.01:
        rows = list(range(n)) if grow.rows is None else [r % n for r in grow.rows]
        weights = list(grow.weights) if grow.weights is not None else [1.0] * len(rows)
        share = sum(weights) or 1.0
        for r, w in zip(rows, weights):
            heights[r] += extra * w / share
    new = _rebuild(table, heights)
    if grow.top:
        new.setStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')])
    return new


class FillFrame(object):
    """Placeholder, replaced below by the reportlab flowable (so that this
    module imports without reportlab)."""


def _fill_frame_class():
    from reportlab.platypus.flowables import Flowable

    class _FillFrame(Flowable):
        """One page of a blank sheet: ``flowables`` one under the other, the
        ones with a :class:`Grow` in ``grows`` stretched so the page is full.
        When they do not fit on the page they are handed back to the frame
        as they are (nothing is cut, nothing grows)."""

        _FUZZ = 0.01

        def __init__(self, flowables, grows=None):
            Flowable.__init__(self)
            self.flowables = list(flowables)
            grows = list(grows or [])
            self.grows = grows + [None] * (len(self.flowables) - len(grows))
            self.avail_height = None       # last wrap: the frame's free height
            self.used_height = None        # and the height filled

        def _natural(self, aw, ah):
            return [f.wrap(aw, ah)[1] + f.getSpaceBefore() + f.getSpaceAfter() for f in self.flowables]

        def wrap(self, aw, ah):
            heights = self._natural(aw, ah)
            self._laid = list(self.flowables)
            growing = [i for i, g in enumerate(self.grows) if g is not None]
            if growing:
                # the growing tables from their prepared heights; their
                # floors first (all of them, as far as the page allows),
                # then the rest of the page by share
                want, need = {}, {}
                for i in growing:
                    f = self.flowables[i]
                    hs, miss = _prepare(f, aw, self.grows[i])
                    pad = f.getSpaceBefore() + f.getSpaceAfter()
                    heights[i] = sum(hs) + pad
                    want[i], need[i] = sum(hs), sum(miss.values())
                extra = ah - self._FUZZ - sum(heights)
                total = sum(need.values())
                take = min(max(extra, 0), total)
                for i in growing:
                    if total:
                        want[i] += need[i] * take / total
                extra -= take
                share = sum(self.grows[i].share for i in growing) or 1.0
                for i in growing:
                    if extra > 0:
                        want[i] += extra * self.grows[i].share / share
                    self._laid[i] = fill_rows(self.flowables[i], aw, want[i], self.grows[i])
                heights = self._natural_laid(aw, ah)
            self._heights = heights
            self.width = aw
            self.height = sum(heights)
            self.avail_height = ah
            self.used_height = self.height
            return aw, self.height

        def _natural_laid(self, aw, ah):
            return [f.wrap(aw, ah)[1] + f.getSpaceBefore() + f.getSpaceAfter() for f in self._laid]

        def split(self, aw, ah):
            if self.wrap(aw, ah)[1] > ah + 0.5:
                return list(self.flowables)
            return []

        def draw(self):
            y = self.height
            for f, h in zip(self._laid, self._heights):
                y -= f.getSpaceBefore()
                w, fh = f.wrap(self.width, h)
                align = str(getattr(f, 'hAlign', 'LEFT')).upper()
                x = {'CENTER': (self.width - w) / 2.0, 'CENTRE': (self.width - w) / 2.0,
                     'RIGHT': self.width - w}.get(align, 0)
                f.drawOn(self.canv, x, y - fh)
                y -= fh + f.getSpaceAfter()

    return _FillFrame


try:
    FillFrame = _fill_frame_class()            # noqa: F811
except Exception:                               # noqa: BLE001 — reportlab missing
    pass


def blank_record(size, **values):
    """A record of ``size`` empty strings (``values``: index → value)."""
    rec = [''] * size
    for k, v in values.items():
        rec[int(k.lstrip('_'))] = v
    return rec


#: The last blank sheet written: file name and its pages (for the tests).
LAST_BLANK = {}


def write_blank_pdf(folder, name, lang, pages, canvasmaker, **doc_kwargs):
    """Write ``pages`` (one :data:`FillFrame` each, or any flowable) as the
    blank sheet ``blank_file_name(name, lang)`` in ``folder``; returns the
    path. ``doc_kwargs`` go to SimpleDocTemplate (as the normal export)."""
    import os
    from reportlab.platypus import PageBreak, SimpleDocTemplate

    filename = os.path.join(folder, blank_file_name(name, lang))
    story = []
    for i, page in enumerate(pages):
        if i:
            story.append(PageBreak())
        story.append(page)
    with open(filename, 'wb') as f:
        doc = SimpleDocTemplate(f, **doc_kwargs)
        doc.build(story, canvasmaker=canvasmaker)
    LAST_BLANK.clear()
    LAST_BLANK.update(filename=filename, pages=list(pages), doc=doc)
    return filename


def take_rows(table, rows):
    """A new Table made of ``rows`` of ``table`` (ascending; the same row may
    open several pages, e.g. the title row), spans, grid, backgrounds and
    cell styles kept: a blank sheet too long for one page is cut between
    whole rows, each part then filling its own page."""
    from reportlab.platypus import Table

    nr, nc = table._nrows, table._ncols
    rows = [r % nr for r in rows]
    index = {r: i for i, r in enumerate(rows)}

    def runs(r0, r1):
        out, cur = [], None
        for r in range(r0, r1 + 1):
            i = index.get(r)
            if i is not None and cur is not None and i == cur[1] + 1:
                cur[1] = i
                continue
            if cur is not None:
                out.append(tuple(cur))
                cur = None
            if i is not None:
                cur = [i, i]
        if cur is not None:
            out.append(tuple(cur))
        return out

    def remap(cmds):
        out = []
        for cmd in cmds or []:
            (sc, sr), (ec, er) = cmd[1], cmd[2]
            sr, er = (sr + nr if sr < 0 else sr), (er + nr if er < 0 else er)
            sc, ec = (sc + nc if sc < 0 else sc), (ec + nc if ec < 0 else ec)
            out += [(cmd[0], (sc, a), (ec, b)) + tuple(cmd[3:]) for a, b in runs(sr, er)]
        return out

    arg_h = list(table._argH) if table._argH else [None] * nr
    new = Table([table._cellvalues[r] for r in rows], colWidths=table._argW,
                rowHeights=[arg_h[r] for r in rows], hAlign=getattr(table, 'hAlign', 'CENTER'))
    new._cellStyles = [table._cellStyles[r] for r in rows]
    for attr in ('_linecmds', '_bkgrndcmds', '_spanCmds', '_nosplitCmds'):
        setattr(new, attr, remap(getattr(table, attr, [])))
    return new
