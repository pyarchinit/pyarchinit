"""Blank sheets made by the sheets' own builders (15 Dec 2026).

The SU, individual, periodization, structure, tomb, UT and fauna forms print
a blank sheet, to fill in by hand in the field, with the same builder as the
filled sheet: same layout, labels and language, the record being ONE
:class:`BlankRecord` of empty values. :func:`export_blank` then

1. runs the builder twice without writing anything (the module's
   ``SimpleDocTemplate`` is swapped for one that keeps the story): with the
   blank record, and with a *probe* record whose fields hold markers
   (``QZ5QZ`` for field 5). The cells where a marker shows up are the value
   cells of the sheet, and the markers of the free-text fields (description,
   interpretation, notes…) tell which rows take the free space of the page;
2. runs the builder once more with :class:`FillingDoc`, which before writing
   gives every value cell room for one handwritten line (:data:`HAND_LINE`,
   0.8 cm) per line of values it shows, and the free-text cells one line
   more per unit of weight (a one-page sheet keeps its one page when it
   can: then the weights, else the extra lines, are dropped). It evens out
   the pages (a section, or the rows of a table cut over two pages, moves
   to the next page while that balances them) and hands the rest of each
   page to the free-text rows of that page, measuring the pages with
   ReportLab itself, so that every page ends on the bottom margin. A sheet
   longer than a page is cut by ReportLab between whole rows, as the
   filled sheet is; a sheet with page breaks of its own keeps its pages;
3. moves the PDF to the PDF folder as ``blank_file_name(name)``: the normal
   file name with «_vuota», «_blank»… so a blank sheet never overwrites a
   filled one.

The normal export is untouched: the swap lasts the blank export only, and a
sheet tells a blank record from a real one by ``is_blank(record)`` only to
leave out what it prints for an empty value («-», «No», today's date).
"""
from __future__ import annotations

import contextlib
import io
import os
import re
import shutil
import sys
import tempfile

from .pdf_blank_sheet import HAND_LINE, blank_file_name

#: A probe value: a list (for the list columns) whose text is the marker.
_PROBE = "[['QZ%dQZ', 'QZ%dQZ']]"
_MARK_RE = re.compile(r'QZ(\d+)QZ')
#: Points left free under the last row of a page (rounding).
_FIT = 0.6
_MISSING = object()


class BlankRecord(list):
    """The record of a blank sheet: a list of empty values that says so."""
    blank = True


def is_blank(data) -> bool:
    """True for the record of a blank sheet."""
    return bool(getattr(data, 'blank', False))


def empty_record(size, values=None):
    """A :class:`BlankRecord` of ``size`` empty strings (``values``: index → value)."""
    rec = BlankRecord([''] * size)
    for k, v in (values or {}).items():
        rec[k] = v
    return rec


# --- messages ----------------------------------------------------------------

BLANK_DONE = {
    'it': "Scheda vuota esportata:",
    'en': "Blank sheet exported:",
    'de': "Leeres Formular exportiert:",
    'fr': "Fiche vierge exportée :",
    'es': "Ficha en blanco exportada:",
    'ca': "Fitxa en blanc exportada:",
    'ro': "Fișă goală exportată:",
    'pt': "Ficha em branco exportada:",
    'el': "Το κενό δελτίο εξήχθη:",
    'pl': "Pusta karta wyeksportowana:",
    'ar': "تم تصدير البطاقة الفارغة:",
}

BLANK_FAILED = {
    'it': "Esportazione della scheda vuota non riuscita",
    'en': "Blank sheet export failed",
    'de': "Export des leeren Formulars fehlgeschlagen",
    'fr': "Échec de l'export de la fiche vierge",
    'es': "Error al exportar la ficha en blanco",
    'ca': "Error en exportar la fitxa en blanc",
    'ro': "Exportul fișei goale a eșuat",
    'pt': "A exportação da ficha em branco falhou",
    'el': "Η εξαγωγή του κενού δελτίου απέτυχε",
    'pl': "Eksport pustej karty nie powiódł się",
    'ar': "فشل تصدير البطاقة الفارغة",
}


def _lang2(lang):
    return str(lang or 'en').lower()[:2]


def blank_message(paths, lang):
    """«Scheda vuota esportata:» and the files, in ``lang``."""
    head = BLANK_DONE.get(_lang2(lang), BLANK_DONE['en'])
    return head + '\n' + '\n'.join(str(p) for p in paths)


def run_blank_export(form, lang, export):
    """Run ``export()`` (→ list of paths) for a form's «blank sheet» button
    and tell the user where the files are, or why it failed."""
    from qgis.PyQt.QtWidgets import QMessageBox
    try:
        paths = export()
    except Exception as e:                      # noqa: BLE001 — shown to the user, never silent
        QMessageBox.warning(form, 'PDF', '%s:\n%s' % (BLANK_FAILED.get(_lang2(lang), BLANK_FAILED['en']), e),
                            QMessageBox.StandardButton.Ok)
        return None
    QMessageBox.information(form, 'PDF', blank_message(paths, lang), QMessageBox.StandardButton.Ok)
    return paths


def add_blank_sheet_action(form, toolbar, after, callback, lang, object_name='pushButton_blank_sheet'):
    """The «blank sheet» button of a form whose PDF button is a toolbar
    action (Fauna): a toolbar action right after ``after``."""
    from qgis.PyQt.QtGui import QAction
    from .pdf_blank_sheet import BUTTON_TIP, button_label

    existing = getattr(form, object_name, None)
    if existing is not None:
        return existing
    action = QAction(button_label(lang), form)
    action.setObjectName(object_name)
    action.setToolTip(BUTTON_TIP.get(_lang2(lang), BUTTON_TIP['en']))
    action.triggered.connect(lambda *_: callback())
    actions = toolbar.actions()
    try:
        following = actions[actions.index(after) + 1]
    except (ValueError, IndexError):
        following = None
    if following is not None:
        toolbar.insertAction(following, action)
    else:
        toolbar.addAction(action)
    setattr(form, object_name, action)
    return action


# --- the story: its tables, cells and markers ---------------------------------

def _table_class():
    from reportlab.platypus import Table
    return Table


def _tables(story):
    """``[(path, table)]`` of every Table of the story, nested ones too.
    ``(k,)`` is the k-th flowable; ``path + (r, c, j)`` a table in cell
    (r, c) of ``path`` (``j``: its place in a list of flowables, -1 alone)."""
    Table = _table_class()
    out = []

    def walk(obj, path):
        if not isinstance(obj, Table):
            return
        out.append((path, obj))
        for r, row in enumerate(obj._cellvalues):
            for c, cell in enumerate(row):
                if isinstance(cell, (list, tuple)):
                    for j, x in enumerate(cell):
                        walk(x, path + (r, c, j))
                else:
                    walk(cell, path + (r, c, -1))

    for k, f in enumerate(story):
        walk(f, (k,))
    return out


def _resolve(story, path):
    obj = story[path[0]] if path[0] < len(story) else None
    for i in range(1, len(path), 3):
        r, c, j = path[i:i + 3]
        try:
            cell = obj._cellvalues[r][c]
        except (AttributeError, IndexError, TypeError):
            return None
        # laying a table out turns a flowable cell into a 1-tuple of it
        if isinstance(cell, (list, tuple)):
            if j < 0 and len(cell) == 1:
                j = 0
            obj = cell[j] if 0 <= j < len(cell) else None
        else:
            obj = cell if j <= 0 else None
    return obj


def _replace(story, path, new):
    if len(path) == 1:
        story[path[0]] = new
        return
    parent = _resolve(story, path[:-3])
    r, c, j = path[-3:]
    old = parent._cellvalues[r][c]
    if j < 0 or not isinstance(old, (list, tuple)) or len(old) == 1:
        parent._cellvalues[r][c] = new
    else:
        cell = list(parent._cellvalues[r][c])
        cell[j] = new
        parent._cellvalues[r][c] = cell


def _shape(story):
    return (len(story),) + tuple((p, t._nrows, t._ncols) for p, t in _tables(story))


def _spans(table):
    """``({(r, c): (r0, r1, c0, c1)}, covered cells)`` of the table's spans."""
    nr, nc = table._nrows, table._ncols
    origin, covered = {}, set()
    for cmd in getattr(table, '_spanCmds', None) or []:
        (sc, sr), (ec, er) = cmd[1], cmd[2]
        sc, ec = sorted(x + nc if x < 0 else x for x in (sc, ec))
        sr, er = sorted(x + nr if x < 0 else x for x in (sr, er))
        origin[(sr, sc)] = (sr, er, sc, ec)
        for r in range(sr, er + 1):
            for c in range(sc, ec + 1):
                if (r, c) != (sr, sc):
                    covered.add((r, c))
    return origin, covered


def _text(cell):
    """The visible text of a cell (nested tables left out)."""
    Table = _table_class()
    if isinstance(cell, str):
        return cell
    if isinstance(cell, (list, tuple)):
        return ' '.join(_text(x) for x in cell if not isinstance(x, Table))
    if isinstance(cell, Table):
        return ''
    plain = getattr(cell, 'getPlainText', None)
    if plain is not None:
        return plain()
    return str(getattr(cell, 'text', '') or '')


def _line_texts(cell, width):
    """The lines of a paragraph laid out ``width`` wide (``[text]`` for
    anything else)."""
    if not hasattr(cell, 'frags'):             # not a Paragraph
        return [_text(cell)]
    try:
        cell.wrap(max(width, 10), 1e6)
        lines = cell.blPara.lines
    except Exception:                           # noqa: BLE001
        return [_text(cell)]
    out = []
    for line in lines:
        if isinstance(line, tuple):             # simple paragraph: (space, [words])
            out.append(' '.join(str(w) for w in line[1]))
        else:                                   # markup: fragments with their text
            out.append(''.join(str(getattr(w, 'text', '')) for w in getattr(line, 'words', [])))
    return out


def _hand_line_count(cell, width):
    """How many lines a probe cell writes values on: lines showing a marker,
    a value wrapped over consecutive lines counted once."""
    runs, prev = 0, set()
    for line in _line_texts(cell, width):
        fields = set(_MARK_RE.findall(line))
        if fields and not fields & prev:
            runs += 1
        prev = fields
    return max(runs, 1)


def _plan_from(story, free_text, width=500.0, notes=None):
    """``{path: [(r0, r1, c0, c1, fields, lines, weight)]}``: the value cells
    of every table (the cells showing a marker), how many handwritten lines
    they need and their free-text weight."""
    plan = {}
    for path, t in _tables(story):
        origin, covered = _spans(t)
        try:
            t.wrap(width, 1e6)
            cols = list(t._colWidths)
        except Exception:                       # noqa: BLE001
            cols = [width / max(t._ncols, 1)] * t._ncols
        cells = []
        for r, row in enumerate(t._cellvalues):
            for c, cell in enumerate(row):
                if (r, c) in covered:
                    continue
                text = _text(cell)
                fields = frozenset(int(m) for m in _MARK_RE.findall(text))
                r0, r1, c0, c1 = origin.get((r, c), (r, r, c, c))
                if fields:
                    lines = _hand_line_count(cell, sum(cols[c0:c1 + 1]) - 12)
                    cells.append((r0, r1, c0, c1, fields, lines))
                elif notes and _squash(text) in notes:
                    # a box for notes with no field behind it: its label is its key
                    cells.append((r0, r1, c0, c1, frozenset([_squash(text)]), 1))
        if cells:
            plan[path] = cells
    return _weigh(plan, free_text)


def _squash(text):
    return ''.join(str(text).split())


def _weigh(plan, free_text):
    return {path: [cell[:6] + (sum(free_text.get(f, 0.0) for f in cell[4]),) for cell in cells]
            for path, cells in plan.items()}


def _merge(plans, free_text):
    merged = {}
    for plan in plans:
        for path, cells in plan.items():
            by_cell = merged.setdefault(path, {})
            for r0, r1, c0, c1, fields, lines, _w in cells:
                old = by_cell.get((r0, c0))
                if old:
                    fields, lines = fields | old[4], max(lines, old[5])
                by_cell[(r0, c0)] = (r0, r1, c0, c1, fields, lines)
    return _weigh({p: list(c.values()) for p, c in merged.items()}, free_text)


# --- running the builder -------------------------------------------------------

@contextlib.contextmanager
def _redirected(generator, folder, doc_class):
    """The builder of ``generator`` writes into ``folder`` with ``doc_class``."""
    module = sys.modules[type(generator).__module__]
    old_doc = module.SimpleDocTemplate
    own = vars(generator).get('PDF_path', _MISSING)
    generator.PDF_path = folder
    module.SimpleDocTemplate = doc_class
    try:
        yield
    finally:
        module.SimpleDocTemplate = old_doc
        if own is _MISSING:
            vars(generator).pop('PDF_path', None)
        else:
            generator.PDF_path = own


def _empty(folder):
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isfile(path):
            os.remove(path)


def _check_skipped(generator):
    skipped = getattr(generator, 'skipped_records', None)
    if skipped:
        raise RuntimeError(skipped[0].get('error', 'sheet not drawn') if isinstance(skipped[0], dict)
                           else str(skipped[0]))


def _capture(generator, build, record, folder):
    """The story the builder makes for ``record`` (nothing written)."""
    from reportlab.platypus import SimpleDocTemplate
    stories = []

    class _Capture(SimpleDocTemplate):
        def build(self, flowables, *args, **kwargs):
            stories.append(list(flowables))

    if hasattr(generator, 'skipped_records'):
        generator.skipped_records = []
    try:
        with _redirected(generator, folder, _Capture):
            build([record])
        _check_skipped(generator)
    finally:
        _empty(folder)
    if len(stories) != 1:
        raise RuntimeError('the sheet builder made %d documents' % len(stories))
    return stories[0]


def _probe_plan(generator, build, record, free_text, skip, folder, shape, probes=None, notes=None):
    fields = [i for i in range(len(record)) if i not in skip and record[i] in ('', None)]
    probes = dict(probes or {})
    notes = {_squash(k): v for k, v in (notes or {}).items()}
    free_text = dict(free_text, **notes)

    def probe(idx):
        rec = BlankRecord(record)
        for i in idx:
            rec[i] = probes[i] if i in probes else _PROBE % (i, i)
        try:
            story = _capture(generator, build, rec, folder)
        except Exception:                       # noqa: BLE001 — a field that cannot hold text
            return None
        return story if _shape(story) == shape else None

    story = probe(fields)
    if story is not None:
        return _plan_from(story, free_text, notes=notes)
    # one field at a time, leaving out those that break the sheet or change it
    plans = []
    for i in fields:
        story = probe([i])
        if story is not None:
            plans.append(_plan_from(story, free_text, notes=notes))
    return _merge(plans, free_text)


# --- filling the pages ---------------------------------------------------------

def _reheight(table, heights):
    """``table`` with new row heights; rows holding a nested table keep
    their natural height (``None``), so they follow the nested table."""
    Table = _table_class()

    def nested(row):
        return any(isinstance(c, Table) or (isinstance(c, (list, tuple)) and any(isinstance(x, Table) for x in c))
                   for c in row)

    heights = [None if nested(row) else h for row, h in zip(table._cellvalues, heights)]
    new = Table(table._cellvalues, colWidths=table._argW, rowHeights=heights,
                repeatRows=getattr(table, 'repeatRows', 0), normalizedData=1)
    for attr in ('_cellStyles', '_bkgrndcmds', '_linecmds', '_spanCmds', '_nosplitCmds', '_srflcmds',
                 '_sircmds', 'hAlign', 'vAlign', 'spaceBefore', 'spaceAfter', 'splitByRow', 'splitInRow',
                 '_rowSplitRange', 'repeatCols', '_cornerRadii', '_roundingRectDef'):
        if attr in vars(table):
            setattr(new, attr, vars(table)[attr])
    return new


def _content_height(cell, width):
    """Height of what a blank cell shows (0 when it shows nothing)."""
    Table = _table_class()
    if isinstance(cell, str):
        return 0.0
    if isinstance(cell, (list, tuple)):
        return sum(_content_height(x, width) for x in cell)
    if isinstance(cell, Table):
        return cell.wrap(width, 1e6)[1]
    if hasattr(cell, 'getPlainText') and not cell.getPlainText().strip():
        return 0.0
    try:
        return cell.wrap(width, 1e6)[1]
    except Exception:                           # noqa: BLE001
        return 0.0


def _heights(table, width):
    table.wrap(width, 1e6)
    return list(table._rowHeights)


def _hand_lines(story, plan, width, weighted=True):
    """Every value cell at least as tall as its label plus one handwritten
    line (0.8 cm) per line of values it shows (free text: one more per unit
    of weight, unless ``weighted`` is False)."""
    for path in sorted(plan, key=len, reverse=True):
        t = _resolve(story, path)
        if not isinstance(t, _table_class()):
            continue
        h = _heights(t, width)
        cols = t._colWidths
        for r0, r1, c0, c1, _fields, lines, w in plan[path]:
            if weighted and w >= 1:             # free text: a line per unit of weight more
                lines = max(lines, int(round(1 + w)))
            st = t._cellStyles[r0][c0]
            inner = sum(cols[c0:c1 + 1]) - st.leftPadding - st.rightPadding
            need = (_content_height(t._cellvalues[r0][c0], inner) + lines * HAND_LINE
                    + st.topPadding + st.bottomPadding)
            have = sum(h[r0:r1 + 1])
            if need > have + 0.01:
                for r in range(r0, r1 + 1):
                    h[r] += (need - have) / (r1 - r0 + 1)
        new = _reheight(t, h)
        if len(path) == 1:
            # a row of labels only (a heading) stays with the row under it
            values = {r for cell in plan[path] for r in range(cell[0], cell[1] + 1)}
            new._nosplitCmds = list(getattr(new, '_nosplitCmds', None) or []) + [
                ('NOSPLIT', (0, r), (-1, r + 1)) for r in range(t._nrows - 1) if r not in values]
        _replace(story, path, new)


def _fresh(story):
    """Forget what a layout left on the flowables: ReportLab marks a
    flowable moved to the next page (``_postponed``) and refuses to move
    it again in the next layout of the same story."""
    for f in story:
        if '_postponed' in vars(f):
            del f._postponed


def _measure(story, doc_kwargs):
    """``{page: (free points under the last flowable, {(k, row)})}``: how
    ReportLab lays the story out (k: flowable of the story, row: its row)."""
    from reportlab.platypus import SimpleDocTemplate
    Table = _table_class()
    log = []

    class _Measure(SimpleDocTemplate):
        def afterFlowable(self, flowable):
            log.append((self.page, flowable, self.frame._y - self.frame._y1p))

    _fresh(story)
    _Measure(io.BytesIO(), **doc_kwargs).build(list(story))
    _fresh(story)
    rows_of = {}
    for k, f in enumerate(story):
        if isinstance(f, Table):
            for r, row in enumerate(f._cellvalues):
                rows_of[id(row)] = (k, r)
    pages = {}
    for page, flowable, left in log:
        free, rows = pages.get(page, (left, set()))
        if isinstance(flowable, Table):
            rows |= {rows_of[id(row)] for row in flowable._cellvalues if id(row) in rows_of}
        pages[page] = (min(free, left), rows)
    return pages


def _on_page(path, cell, rows):
    k = path[0]
    if len(path) == 1:
        return any((k, r) in rows for r in range(cell[0], cell[1] + 1))
    return (k, path[1]) in rows


def _fill_pages(story, plan, pages, width, reserve=0.0):
    """Give the free height of each page to its free-text rows (or, when a
    page has none, to its value cells). Returns True when anything grew."""
    add = {}
    for page, (free, rows) in pages.items():
        extra = free - _FIT - reserve
        if extra <= 0.3 or not rows:
            continue
        cells = [(path, cell) for path, cs in plan.items() for cell in cs if _on_page(path, cell, rows)]
        use = [(p, c, c[6]) for p, c in cells if c[6] > 0] or [(p, c, 1.0) for p, c in cells]
        if not use:
            k = max(k for k, _r in rows)
            use = [((k,), (r, r, 0, 0, frozenset(), 1, 1.0), 1.0) for kk, r in rows if kk == k]
        total = sum(w for _p, _c, w in use)
        for path, cell, w in use:
            r0, r1 = cell[0], cell[1]
            for r in range(r0, r1 + 1):
                add.setdefault(path, {})
                add[path][r] = add[path].get(r, 0.0) + extra * w / total / (r1 - r0 + 1)
    for path in sorted(add, key=len, reverse=True):
        t = _resolve(story, path)
        if not isinstance(t, _table_class()):
            continue
        h = list(t._argH) if t._argH and None not in t._argH else _heights(t, width)
        _replace(story, path, _reheight(t, [x + add[path].get(r, 0.0) for r, x in enumerate(h)]))
    return bool(add)


def _row_groups(table):
    """``{row: (first, last)}``: the rows tied by a span to their neighbours
    (a page can only end after ``last``)."""
    origin, _covered = _spans(table)
    ends = list(range(table._nrows))
    ties = [(r0, r1) for r0, r1, _c0, _c1 in origin.values()]
    for cmd in getattr(table, '_nosplitCmds', None) or []:
        r0, r1 = sorted(x + table._nrows if x < 0 else x for x in (cmd[1][1], cmd[2][1]))
        ties.append((r0, r1))
    for r0, r1 in ties:
        for r in range(r0, r1):
            ends[r] = max(ends[r], r1)
    groups, start = {}, 0
    reach = -1
    for r in range(table._nrows):
        reach = max(reach, ends[r])
        if reach == r:
            for x in range(start, r + 1):
                groups[x] = (start, r)
            start = r + 1
    return groups


def _balance(story, pages, width):
    """Move the last rows of a table cut over two pages to the next page
    while that evens out their free height: a long sheet then ends on a
    page as full as the others, not on a few rows stretched over a page."""
    pages = {p: [free, set(rows)] for p, (free, rows) in pages.items()}
    order = sorted(pages)
    for _ in range(2):
        for i in range(len(order) - 2, -1, -1):
            p, q = order[i], order[i + 1]
            while True:
                (fp, rp), (fq, rq) = pages[p], pages[q]
                shared = {k for k, _r in rp} & {k for k, _r in rq}
                if not shared:
                    break
                k = max(shared)
                t = story[k]
                rows = sorted(r for kk, r in rp if kk == k)
                g0, g1 = _row_groups(t).get(rows[-1], (rows[-1], rows[-1]))
                if g0 <= rows[0]:
                    break
                h = _heights(t, width)
                hg = sum(h[g0:g1 + 1])
                if not 0 < hg < fq - fp:
                    break
                moved = {(k, r) for r in range(g0, g1 + 1)}
                pages[p] = [fp + hg, rp - moved]
                pages[q] = [fq - hg, rq | moved]
    return {p: (free, rows) for p, (free, rows) in pages.items()}


#: the last filled story, for checks: ``story``, ``doc_kwargs``, ``reserve``
LAST_FILL = {}


def _designed_pages(story):
    """True when the sheet breaks its own pages (a PageBreak before its
    last flowable): those pages must stay as many as they are."""
    from reportlab.platypus import PageBreak
    breaks = [k for k, f in enumerate(story) if isinstance(f, PageBreak)]
    return any(k < len(story) - 1 for k in breaks)


def _balance_sections(story, doc_kwargs, width):
    """On a sheet of separate tables, start a page earlier (a Spacer between
    two sections becomes a PageBreak) while that evens out the free height
    of two pages: the next page takes the last section of the fuller one."""
    from reportlab.platypus import PageBreak, Spacer
    Table = _table_class()
    count = None
    for _ in range(12):
        pages = _measure(story, doc_kwargs)
        count = count or len(pages)
        order = sorted(pages)
        for p, q in zip(order, order[1:]):
            (fp, rp), (fq, rq) = pages[p], pages[q]
            on_p, on_q = {k for k, _r in rp}, {k for k, _r in rq}
            if not on_p or on_p & on_q:
                continue                        # a table cut over the pages: _balance's work
            first, e = min(on_p), max(on_p)
            s = e
            while s - 1 > first and not isinstance(story[s - 1], (Spacer, PageBreak)):
                s -= 1
            if s - 1 <= first or type(story[s - 1]) is not Spacer:
                continue
            h = sum(f.wrap(width, 1e6)[1] for f in story[s:e + 1] if isinstance(f, Table))
            if not 0 < h < fq - fp:
                continue
            old = story[s - 1]
            story[s - 1] = PageBreak()
            if len(_measure(story, doc_kwargs)) != count:
                story[s - 1] = old
                continue
            break
        else:
            return


def fill_story(story, plan, doc_kwargs, rounds=6, reserve=0.0):
    """The blank story with every page full (see the module docstring).
    ``reserve``: points kept free at the bottom of every page (a page
    number drawn inside the frame)."""
    from reportlab.platypus import SimpleDocTemplate
    probe = SimpleDocTemplate(io.BytesIO(), **doc_kwargs)
    width = probe.width - 12                  # the frame's padding, 6 + 6
    natural = len(_measure(story, doc_kwargs))
    fixed = _designed_pages(story)
    # handwriting lines as the weights ask, else one per line of values;
    # when not even those fit the pages of the sheet, a sheet that breaks
    # its own pages keeps its rows as they are, another one takes a page
    # more. A sheet already longer than a page just takes the pages it needs.
    modes = (True,) if natural > 1 and not fixed else (True, False, None if fixed else False)
    for weighted in modes:
        trial = list(story)
        if weighted is not None:
            _hand_lines(trial, plan, width, weighted)
        pages = _measure(trial, doc_kwargs)
        if len(pages) <= natural:
            break
    story = trial
    if not fixed and len(pages) > 1:
        _balance_sections(story, doc_kwargs, width + 12)
        pages = _measure(story, doc_kwargs)
    count = len(pages)
    pages = _balance(story, pages, width)
    for _ in range(rounds):
        before = list(story)
        if not _fill_pages(story, plan, pages, width, reserve):
            break
        try:
            new_pages = _measure(story, doc_kwargs)
        except Exception:                       # noqa: BLE001 - ReportLab LayoutError: one step back
            story = before
            break
        if len(new_pages) != count:             # a row went over a page: one step back
            story = before
            break
        pages = new_pages
        if all(free - _FIT - reserve <= 0.3 for free, rows in pages.values() if rows):
            break
    LAST_FILL.clear()
    LAST_FILL.update(story=list(story), doc_kwargs=dict(doc_kwargs), reserve=reserve)
    return story


def _filling_doc(plan, reserve=0.0):
    from reportlab.platypus import SimpleDocTemplate

    class FillingDoc(SimpleDocTemplate):
        """SimpleDocTemplate whose story is filled before it is written."""

        def __init__(self, filename, **kwargs):
            self._fill_kwargs = dict(kwargs)
            SimpleDocTemplate.__init__(self, filename, **kwargs)

        def build(self, flowables, *args, **kwargs):
            story = fill_story(list(flowables), plan, self._fill_kwargs, reserve=reserve)
            return SimpleDocTemplate.build(self, story, *args, **kwargs)

    return FillingDoc


def export_blank(generator, build, record, lang, free_text=None, skip=(), tag=None, probes=None, notes=None,
                 reserve=0.0):
    """Write the blank sheet of ``record`` (a :class:`BlankRecord`) with
    ``build(records)``, a builder of ``generator``, into the PDF folder.

    ``free_text``: ``{field index: weight}`` of the fields whose rows take
    the free height of the pages; ``skip``: fields not to probe (the ones
    that pick the layout, e.g. the unit type); ``tag``: a word added to the
    file name (two blank sheets of one form); ``probes``: ``{field index:
    value}`` for the fields whose probe must be shaped as the sheet reads
    them (e.g. the relations: their type picks the box); ``notes``:
    ``{label text: weight}`` of boxes with no field (notes to write by hand);
    ``reserve``: points left free at the bottom of each page. Returns the
    paths written."""
    free_text = dict(free_text or {})
    real = getattr(generator, 'PDF_path', None) or os.path.join(generator.HOME, 'pyarchinit_PDF_folder')
    os.makedirs(real, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='.blank_', dir=real)
    try:
        blank_story = _capture(generator, build, record, tmp)
        plan = _probe_plan(generator, build, record, free_text, set(skip), tmp, _shape(blank_story), probes,
                           notes)
        if hasattr(generator, 'skipped_records'):
            generator.skipped_records = []
        with _redirected(generator, tmp, _filling_doc(plan, reserve)):
            build([record])
        _check_skipped(generator)
        paths = []
        for name in sorted(os.listdir(tmp)):
            src = os.path.join(tmp, name)
            if not name.lower().endswith('.pdf') or not os.path.getsize(src):
                continue
            root, ext = os.path.splitext(name)
            dest = os.path.join(real, blank_file_name(root + ('_' + tag if tag else '') + ext, lang))
            os.replace(src, dest)
            paths.append(dest)
        if not paths:
            raise RuntimeError('no PDF written')
        return paths
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
