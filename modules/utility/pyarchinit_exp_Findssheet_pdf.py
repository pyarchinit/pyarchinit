
#! /usr/bin/env python
# -*- coding: utf-8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
                             stored in Postgres
                             -------------------
    begin                : 2007-12-01
    copyright            : (C) 2008 by Luca Mandolesi; Enzo Cocca <enzo.ccc@gmail.com>
    email                : mandoluca at gmail.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""
import datetime
from datetime import date
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from .pdf_page_label import page_label, lang_canvas, label_font
from reportlab.lib import colors

# --- Safe eval override (post-2026-05-21 hotfix) ----------------------------
# This module stores some DB-side text fields (elementi_reperto, misurazioni,
# tecnologie, rif_biblio) as Python literal strings (e.g. "[('orlo','cm','1')]")
# and `eval()`s them in 12+ places with the pattern:
#     if self.X and eval(self.X):
#         for i in (eval(self.X) if self.X else []):
# When a user enters plain text instead of a literal (e.g. "orlo, collo"),
# eval() raises NameError/SyntaxError and aborts the WHOLE PDF export.
# Defining a module-level `eval` shadow that returns [] on any failure makes
# every call site degrade gracefully: the `if X and eval(X):` skips, and the
# `for i in eval(X):` iterates over the empty list. Legitimate literals still
# round-trip unchanged. This avoids touching the 12+ call sites individually.
# (Note: this only shadows `eval` within THIS module's namespace.)
import builtins as _builtins
def _safe_eval(expr, *args, **kwargs):
    if not expr:
        return []
    try:
        return _builtins.eval(expr, *args, **kwargs)
    except Exception:
        return []
eval = _safe_eval
# ----------------------------------------------------------------------------

# --- Box labels helpers (post-2026-05-21: professional redesign + QR) -------
import io as _io
import re as _re
try:
    import qrcode as _qrcode
    _QR_AVAILABLE = True
except ImportError:
    _QR_AVAILABLE = False


def _strip_html(s):
    """Strip HTML tags + collapse whitespace. Defensive against None."""
    if s is None:
        return ''
    return _re.sub(r'\s+', ' ', _re.sub(r'<[^>]+>', '', str(s))).strip()


def _build_qr_payload(sito, cassa_num, luogo, us_list, items_list, date_str):
    """Build a structured pipe-delimited payload for a box label QR code.

    Format::
        PYARCHINIT|SITE:Geta|BOX:5|PLACE:Magazzino C|US:Area:1,US:10|ITEMS:Nr.inv:9/LIT|GEN:2026-05-21

    Compact + human-readable when scanned to a phone, parseable by future
    inventory apps. Uses ASCII-only field separators to avoid encoding
    issues. Maximum length kept under QR version 10 capacity (~440 chars
    alphanumeric / ~340 bytes binary) by truncating ITEMS if needed.
    """
    parts = [
        "PYARCHINIT",
        f"SITE:{_strip_html(sito)}",
        f"BOX:{_strip_html(cassa_num)}",
    ]
    if luogo:
        parts.append(f"PLACE:{_strip_html(luogo)}")
    if us_list:
        parts.append(f"US:{_strip_html(us_list)}")
    if items_list:
        items_txt = _strip_html(items_list)
        # Truncate if total payload would exceed ~400 chars (safe QR v10)
        max_items_len = max(50, 400 - sum(len(p) + 1 for p in parts) - len("ITEMS:"))
        if len(items_txt) > max_items_len:
            items_txt = items_txt[:max_items_len - 3] + "..."
        parts.append(f"ITEMS:{items_txt}")
    parts.append(f"GEN:{date_str}")
    return "|".join(parts)


def _make_qr_image(text, size_cm=5.0):
    """Generate a QR code as a ReportLab Image flowable. Returns None if
    the qrcode lib isn't installed (falls back to text label in caller)."""
    if not _QR_AVAILABLE or not text:
        return None
    qr = _qrcode.QRCode(
        version=None,  # auto-fit to data size
        error_correction=_qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=2,
    )
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = _io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    # Import here to avoid module-load order issues with reportlab
    from reportlab.lib.units import cm as _cm
    from reportlab.platypus import Image as _RLImage
    return _RLImage(buf, width=size_cm * _cm, height=size_cm * _cm)


# i18n strings for box labels; a language without its own strings falls
# back to English.
TR_LABEL = {
    'it': {
        'sito': 'Sito',
        'cassa': 'Cassa',
        'luogo': 'Luogo di conservazione',
        'us': 'Unità Stratigrafiche',
        'materiali': 'Elenco materiali',
        'generato': 'Generato il',
        'scan_hint': 'Scansiona per ID',
        'no_data': '—',
    },
    'de': {
        'sito': 'Fundstelle',
        'cassa': 'Kiste',
        'luogo': 'Aufbewahrungsort',
        'us': 'Stratigraphische Einheiten',
        'materiali': 'Materialliste',
        'generato': 'Erstellt am',
        'scan_hint': 'Scannen für ID',
        'no_data': '—',
    },
    'en': {
        'sito': 'Site',
        'cassa': 'Box',
        'luogo': 'Storage location',
        'us': 'Stratigraphic Units',
        'materiali': 'Materials list',
        'generato': 'Generated on',
        'scan_hint': 'Scan for ID',
        'no_data': '—',
    },
    'fr': {
        'sito': 'Site',
        'cassa': 'Caisse',
        'luogo': 'Lieu de conservation',
        'us': 'Unités stratigraphiques',
        'materiali': 'Liste du mobilier',
        'generato': 'Généré le',
        'scan_hint': "Scanner pour l'ID",
        'no_data': '—',
    },
    'es': {
        'sito': 'Yacimiento',
        'cassa': 'Caja',
        'luogo': 'Lugar de conservación',
        'us': 'Unidades estratigráficas',
        'materiali': 'Lista de materiales',
        'generato': 'Generado el',
        'scan_hint': 'Escanear para ID',
        'no_data': '—',
    },
    'ca': {
        'sito': 'Jaciment',
        'cassa': 'Caixa',
        'luogo': 'Lloc de conservació',
        'us': 'Unitats estratigràfiques',
        'materiali': 'Llista de materials',
        'generato': 'Generat el',
        'scan_hint': "Escaneja per a l'ID",
        'no_data': '—',
    },
    'ro': {
        'sito': 'Sit',
        'cassa': 'Cutie',
        'luogo': 'Loc de păstrare',
        'us': 'Unități stratigrafice',
        'materiali': 'Lista materialelor',
        'generato': 'Generat la',
        'scan_hint': 'Scanați pentru ID',
        'no_data': '—',
    },
    'pt': {
        'sito': 'Sítio',
        'cassa': 'Caixa',
        'luogo': 'Local de conservação',
        'us': 'Unidades estratigráficas',
        'materiali': 'Lista de materiais',
        'generato': 'Gerado em',
        'scan_hint': 'Digitalizar para ID',
        'no_data': '—',
    },
    'el': {
        'sito': 'Θέση',
        'cassa': 'Κιβώτιο',
        'luogo': 'Τόπος φύλαξης',
        'us': 'Στρωματογραφικές μονάδες',
        'materiali': 'Κατάλογος ευρημάτων',
        'generato': 'Δημιουργήθηκε στις',
        'scan_hint': 'Σάρωση για ID',
        'no_data': '—',
    },
    'pl': {
        'sito': 'Stanowisko',
        'cassa': 'Skrzynka',
        'luogo': 'Miejsce przechowywania',
        'us': 'Jednostki stratygraficzne',
        'materiali': 'Wykaz zabytków',
        'generato': 'Wygenerowano',
        'scan_hint': 'Zeskanuj, aby odczytać ID',
        'no_data': '—',
    },
}
TR_LABEL['ar'] = {
    'sito': 'الموقع',
    'cassa': 'صندوق',
    'luogo': 'مكان الحفظ',
    'us': 'الوحدات الطبقية',
    'materiali': 'قائمة المواد',
    'generato': 'أُنشئ في',
    'scan_hint': 'امسح الرمز لقراءة المعرّف',
    'no_data': '—',
}
# Arabic is drawn in DejaVu Sans (pdf_arabic); without the Arabic libraries
# or the font the labels fall back to English (label_lang).
# ----------------------------------------------------------------------------
from reportlab.lib.pagesizes import (A4,A3)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image
from reportlab.platypus.paragraph import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
# Registered font family
pdfmetrics.registerFont(TTFont('Cambria', 'Cambria.ttc'))
pdfmetrics.registerFont(TTFont('cambriab', 'cambriab.ttf'))
pdfmetrics.registerFont(TTFont('VeraIt', 'VeraIt.ttf'))
pdfmetrics.registerFont(TTFont('VeraBI', 'VeraBI.ttf'))
# Registered fontfamily
registerFontFamily('Cambria',normal='Cambria')
from ..db.pyarchinit_conn_strings import Connection
from xml.sax.saxutils import escape as _xml_escape
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for
from .pdf_arabic import AR_FONT, AR_FONT_BOLD


def _val_for(lang):
    """How the lists write a value: str() as always; in Arabic escaped
    and without 'None' (the Arabic Paragraph reads markup)."""
    return _ar_val if is_arabic(lang) else str


def _ar_val(value):
    return '' if value is None or str(value) == 'None' else _esc(value)


def _esc(value):
    """DB value ready for a Paragraph: None -> '', «<» and «&» stay text
    (before, '<b>&x' crashed the export and '<' made text vanish)."""
    return '' if value is None else _xml_escape(str(value))


def _caps(text, lang):
    """Upper case; Greek capitals without accents (ΚΙΒΩΤΙΟ, not ΚΙΒΏΤΙΟ)."""
    text = str(text).upper()
    if lang == 'el':
        import unicodedata
        text = unicodedata.normalize('NFC', unicodedata.normalize('NFD', text).replace('\u0301', ''))
    return text


def _box_no(value):
    """Box number of the box list. The form sends it as '<b>N</b>': keep it
    bold, escape what is inside."""
    s = '' if value is None else str(value)
    m = _re.fullmatch(r'\s*<b>(.*)</b>\s*', s, _re.S)
    return '<b>%s</b>' % _esc(m.group(1)) if m else _esc(s)


# Finds sheet (all languages): 18 columns; the old fixed row heights are now
# minimum heights, so a short record looks as before and a long description,
# many elements, a long bibliography or a tall picture make their row grow
# instead of running over the rows below. A sheet taller than the page
# splits by row. Only the header row (title + logo) keeps its fixed 30 pt.
# The description used to span rows 6-9 (130+30+30+30 pt); it now sits in
# row 6 alone with 220 pt minimum and rows 7-9 are an empty band of height 0,
# so that a description too long for one page can be continued (below).
_SHEET_COL_WIDTHS = (15, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 20, 30, 30, 30, 30, 30)
_SHEET_MIN_ROW_HEIGHTS = (30, 40, 30, 30, 30, 30, 220, 0, 0, 0, 30, 30, 30, 30, 30, 30, 30)
_SHEET_ROW_HEIGHTS = (30, None, None, None, None, None, None, 0, 0, 0,
                      None, None, None, None, None, None, None)
_SHEET_DESCRIPTION_SPAN = ('SPAN', (0, 6), (17, 9))
# A table row cannot break across pages: a cell taller than this (a huge
# description, hundreds of elements) goes on in extra rows right below it.
_SHEET_MAX_CELL_HEIGHT = 560
_CELL_HPADDING = 12         # reportlab default: 6 pt left + 6 pt right
_CELL_VPADDING = 6          # and 3 pt top + 3 pt bottom


def _cell_pieces(par, width):
    """The Paragraph cut in pieces no taller than _SHEET_MAX_CELL_HEIGHT."""
    pieces, rest = [], par
    while True:
        h = rest.wrap(width, 1e7)[1]
        if h <= _SHEET_MAX_CELL_HEIGHT:
            return pieces + [rest]
        parts = rest.split(width, _SHEET_MAX_CELL_HEIGHT)
        if len(parts) < 2:
            return pieces + [rest]
        pieces.append(parts[0])
        rest = parts[1]


def _continue_tall_rows(rows, style, heights, mins):
    """Rows holding a cell taller than _SHEET_MAX_CELL_HEIGHT become several
    rows: the cell's pieces one under the other, the row's spans repeated,
    the other cells empty. Row indexes of the style commands follow."""
    spans = {tuple(c[1]): tuple(c[2]) for c in style if c[0] == 'SPAN'}
    new_rows, new_h, new_m, first, last = [], [], [], [], []
    for r, row in enumerate(rows):
        pieces = {}
        for c, v in enumerate(row):
            c1, r1 = spans.get((c, r), (c, r))
            if isinstance(v, Paragraph) and r1 == r:
                width = sum(_SHEET_COL_WIDTHS[c:c1 + 1]) - _CELL_HPADDING
                parts = _cell_pieces(v, width)
                if len(parts) > 1:
                    pieces[c] = parts
        n = max([len(p) for p in pieces.values()] or [1])
        first.append(len(new_rows))
        for k in range(n):
            new_rows.append([pieces[c][k] if c in pieces and k < len(pieces[c])
                             else (row[c] if k == 0 else '') for c in range(len(row))])
            new_h.append(heights[r] if k == 0 else None)
            new_m.append(mins[r] if k == 0 else 0)
        last.append(len(new_rows) - 1)
    if len(new_rows) == len(rows):
        return rows, style, heights, mins

    def at(cell, end):
        c, r = cell
        if r < 0 or r >= len(rows):
            return cell
        return (c, last[r] if end else first[r])

    new_style = []
    for cmd in style:
        (c0, r0), (c1, r1) = cmd[1], cmd[2]
        if cmd[0] == 'SPAN' and r0 == r1 and 0 <= r0 < len(rows):
            new_style += [('SPAN', (c0, k), (c1, k)) for k in range(first[r0], last[r0] + 1)]
        else:
            new_style.append((cmd[0], at(cmd[1], False), at(cmd[2], True)) + tuple(cmd[3:]))
    return new_rows, new_style, new_h, new_m


def _sheet_row_heights(rows, style, heights, mins):
    """Every row as tall as its tallest cell, never below its old height.
    Worked out here and handed to Table as fixed heights, so they hold on
    every page when the sheet splits (reportlab drops minRowHeights there)."""
    spans = {tuple(c[1]): tuple(c[2]) for c in style if c[0] == 'SPAN'}
    covered = set()
    for (c0, r0), (c1, r1) in spans.items():
        covered.update((c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1))
        covered.discard((c0, r0))
    H = [h if h is not None else m for h, m in zip(heights, mins)]
    multi = []
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            if (c, r) in covered or not hasattr(v, 'wrap'):
                continue
            c1, r1 = spans.get((c, r), (c, r))
            width = sum(_SHEET_COL_WIDTHS[c:c1 + 1]) - _CELL_HPADDING
            need = v.wrap(width, 1e7)[1] + _CELL_VPADDING + 1
            if r1 == r:
                if heights[r] is None:
                    H[r] = max(H[r], need)
            else:
                multi.append((r, r1, need))
    for r0, r1, need in multi:              # e.g. the picture over rows 1-5
        free = [r for r in range(r0, r1 + 1) if heights[r] is None]
        missing = need - sum(H[r0:r1 + 1])
        if missing > 0 and free:
            for r in free:
                H[r] += missing / len(free)
    return H


def _sheet_table(cell_schema, table_style):
    rows = [list(row) for row in cell_schema]
    for r in (7, 8, 9):
        rows[r] = [''] * len(rows[r])
    style = []
    for cmd in table_style:
        if tuple(cmd) == _SHEET_DESCRIPTION_SPAN:
            style += [('SPAN', (0, 6), (17, 6))]
        else:
            style.append(cmd)
    rows, style, heights, mins = _continue_tall_rows(
        rows, style, list(_SHEET_ROW_HEIGHTS), list(_SHEET_MIN_ROW_HEIGHTS))
    return Table(rows, colWidths=_SHEET_COL_WIDTHS,
                 rowHeights=_sheet_row_heights(rows, style, heights, mins), style=style)


# Box list (41 x 29 cm, margins 30 pt: 1102 pt of width). The first column
# was 20 pt in de/en/pl (50 in it): «Nr.» and the box number wrapped letter
# by letter. 60 pt holds every label ('N.', 'Nr.', 'Nr') and a number like
# '1234-AB'; the place column grows so its label stays on one line.
_BOXES_COL_WIDTHS_IT = [60, 350, 300, 300]
_BOXES_COL_WIDTHS = [60, 350, 250, 150]


# Labels of the English layouts of the finds sheet and lists, shared by
# Polish (14 Dec 2026) and Arabic (15 Dec 2026: right to left in DejaVu
# Sans, English when Arabic cannot be drawn). Before, Polish got the
# English sheet and lists. The
# English text is kept word for word ("Whashed", "Diagnostico" included) so
# English exports do not change.
FINDS_LABELS = {
    'en': {
        # sheet
        'sheet_title': 'Artefact Card', 'img': 'IMG',
        'no_image': 'Immagine non presente nel database',
        'thumb_missing': 'Tagged image \n but thumbnail missing',
        'site': 'Name Site', 'find_no': 'N° RA', 'inv_no': 'Inv-Nr.',
        'strat_ref': 'Stratigraphic Reference', 'area': 'Area', 'su': 'SU', 'year': 'Year',
        'typology': 'Tipology', 'structure': 'Structure', 'material_class': 'Filing criteria',
        'find_type': 'Artefact Type', 'definition': 'Definition',
        'preservation': 'Status of conservation', 'dating': 'Epoch', 'description': 'Description',
        'elements': 'Finds', 'element_item': 'Finds: %s, Measure unit: %s, Quantity: %s',
        'measurements': 'Measurement', 'technologies': 'Technologies',
        'technology_item': 'Technologies: %s, Position: %s, Quantity type: %s, Measure unit: %s, Quantity: %s',
        'biblio': 'Bibliography reference',
        # one reference per line (they used to run into each other)
        'biblio_item': '<b>Author: %s, Year: %s, Title: %s, Pag.: %s, Fig.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Found', 'diagnostic': 'Diagnostico', 'store': 'Store', 'washed': 'Whashed',
        'box': 'Box', 'place': 'Place of conservation',
        # finds list
        'list_title': '<b>LIST MATERIAL</b><br/><b>Site: %s,  Data: %s</b>',
        'list_inv': 'Inventory Nr.', 'list_find_type': 'Find Type', 'list_class': 'Material Class',
        'list_area': 'Area', 'list_washed': 'Washed', 'list_inventoried': 'Inventoried', 'list_diagnostic': 'Diagnostic',
        'list_box': 'Box Nr.', 'list_find_no': 'Find Nr.', 'photo_id': 'Photo ID', 'drawing_id': 'Drawing ID',
        # box list
        'boxes_title': '<b>BOX LIST</b><br/><b>Site: %s,  Date: %s</b>',
        'boxes_no': 'Nr.', 'boxes_inv': 'N° Inv. / Material type', 'boxes_su': 'SU(Structure)',
        # photo lists
        'foto_title': '<b>INVENTORY LIST ARTIFACTS</b><br/><b> Site: %s </b><br/><b>  Date: %s</b>',
        'foto_find_no': 'Artefact number', 'foto_type': 'Artefact type', 'foto_dating': 'Dating',
        'foto_preservation': 'State of preservation', 'foto_container_type': 'Container type',
        'foto_container_no': 'Container number', 'not_in_db': 'Not in database',
        'foto_thumb_missing': 'Tagged image \n but thumbnail missing',
        'foto2_title': '<b>INVENTORY LIST</b><br/><b> Site: %s </b><br/><b>  Date: %s</b>',
        'foto2_inv': 'Inv. Nr.', 'foto2_inventoried': 'Inventoried', 'foto2_container_no': 'Container Nr.',
        'foto2_place': 'Storage location',
        # file names
        'file_list': 'List Material.pdf', 'file_boxes': 'list_box.pdf',
        'file_foto': 'List Artefact thumbnail', 'file_foto2': 'List Inventory',
    },
    'pl': {
        'sheet_title': 'KARTA ZABYTKU', 'img': 'Zdjęcie',
        'no_image': 'Brak zdjęcia w bazie danych',
        'thumb_missing': 'Zdjęcie oznaczone, \n ale brak miniatury',
        'site': 'Stanowisko', 'find_no': 'Nr zabytku', 'inv_no': 'nr inw.',
        'strat_ref': 'Odniesienia stratygraficzne', 'area': 'Obszar', 'su': 'JS', 'year': 'Rok',
        'typology': 'Typologia', 'structure': 'Struktura', 'material_class': 'Klasa materiału',
        'find_type': 'Rodzaj zabytku', 'definition': 'Określenie',
        'preservation': 'Stan zachowania', 'dating': 'Datowanie', 'description': 'Opis',
        'elements': 'Elementy zabytku', 'element_item': 'Element: %s, jednostka miary: %s, ilość: %s',
        'measurements': 'Pomiary', 'technologies': 'Technologie',
        'technology_item': 'Technologia: %s, położenie: %s, rodzaj ilości: %s, jednostka miary: %s, ilość: %s',
        'biblio': 'Odniesienia bibliograficzne',
        'biblio_item': '<b>Autor: %s, Rok: %s, Tytuł: %s, Str.: %s, Ryc.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Zinwentaryzowany', 'diagnostic': 'Diagnostyczny', 'store': 'Magazyn', 'washed': 'Umyty',
        'box': 'Skrzynka', 'place': 'Miejsce przechowywania',
        'list_title': '<b>WYKAZ ZABYTKÓW</b><br/><b>Stanowisko: %s,  Data: %s</b>',
        'list_inv': 'Nr inw.', 'list_find_type': 'Rodzaj zabytku', 'list_class': 'Klasa materiału',
        'list_area': 'Obsz.', 'list_washed': 'Umyt.', 'list_inventoried': 'Zinw.', 'list_diagnostic': 'Diag.',
        'list_box': 'Nr skrz.', 'list_find_no': 'Nr zab.', 'photo_id': 'ID zdjęcia', 'drawing_id': 'ID rysunku',
        'boxes_title': '<b>WYKAZ SKRZYNEK</b><br/><b>Stanowisko: %s,  Data: %s</b>',
        'boxes_no': 'Nr', 'boxes_inv': 'Nr inw. / rodzaj materiału', 'boxes_su': 'JS(struktura)',
        'foto_title': '<b>WYKAZ INWENTARZOWY ZABYTKÓW</b><br/><b> Stanowisko: %s </b><br/><b>  Data: %s</b>',
        'foto_find_no': 'Nr zabytku', 'foto_type': 'Rodzaj zabytku', 'foto_dating': 'Datowanie',
        'foto_preservation': 'Stan zachowania', 'foto_container_type': 'Rodzaj pojemnika',
        'foto_container_no': 'Nr pojemnika', 'not_in_db': 'Brak w bazie danych',
        'foto_thumb_missing': 'Zdjęcie oznaczone, \n ale brak miniatury',
        'foto2_title': '<b>WYKAZ INWENTARZOWY</b><br/><b> Stanowisko: %s </b><br/><b>  Data: %s</b>',
        'foto2_inv': 'Nr inw.', 'foto2_inventoried': 'Zinwent.', 'foto2_container_no': 'Nr pojemnika',
        'foto2_place': 'Miejsce przechowywania',
        'file_list': 'Wykaz_zabytkow.pdf', 'file_boxes': 'Wykaz_skrzynek.pdf',
        'file_foto': 'Wykaz_zabytkow_miniatury', 'file_foto2': 'Wykaz_inwentarzowy',
    },
    'ar': {
        'sheet_title': 'بطاقة القطعة الأثرية', 'img': 'صورة',
        'no_image': 'لا توجد صورة في قاعدة البيانات',
        'thumb_missing': 'صورة موسومة \n لكن الصورة المصغرة مفقودة',
        'site': 'الموقع', 'find_no': 'رقم القطعة الأثرية', 'inv_no': 'رقم الجرد:',
        'strat_ref': 'المراجع الطبقية', 'area': 'المنطقة', 'su': 'الوحدة الطبقية', 'year': 'السنة',
        'typology': 'التصنيف النمطي', 'structure': 'الهيكل', 'material_class': 'فئة المواد',
        'find_type': 'نوع القطعة', 'definition': 'التعريف',
        'preservation': 'حالة الحفظ', 'dating': 'التأريخ', 'description': 'الوصف',
        'elements': 'عناصر القطعة', 'element_item': 'العنصر: %s، وحدة القياس: %s، الكمية: %s',
        'measurements': 'القياسات', 'technologies': 'التقنيات',
        'technology_item': 'التقنية: %s، الموضع: %s، نوع الكمية: %s، وحدة القياس: %s، الكمية: %s',
        'biblio': 'المراجع الببليوغرافية',
        'biblio_item': '<b>المؤلف: %s، السنة: %s، العنوان: %s، الصفحة: %s، الشكل: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'مسجّلة', 'diagnostic': 'تشخيصية', 'store': 'المخزن', 'washed': 'مغسولة',
        'box': 'الصندوق', 'place': 'مكان الحفظ',
        'list_title': '<b>قائمة المواد</b><br/><b>الموقع: %s، التاريخ: %s</b>',
        'list_inv': 'رقم الجرد', 'list_find_type': 'نوع القطعة', 'list_class': 'فئة المواد',
        'list_area': 'المنطقة', 'list_washed': 'مغسولة', 'list_inventoried': 'مسجّلة', 'list_diagnostic': 'تشخيص',
        'list_box': 'رقم الصندوق', 'list_find_no': 'رقم القطعة', 'photo_id': 'معرّف الصورة', 'drawing_id': 'معرّف الرسم',
        'boxes_title': '<b>قائمة الصناديق</b><br/><b>الموقع: %s، التاريخ: %s</b>',
        'boxes_no': 'رقم', 'boxes_inv': 'رقم الجرد / نوع المادة', 'boxes_su': 'الوحدة الطبقية / الهيكل',
        'foto_title': '<b>قائمة جرد القطع الأثرية</b><br/><b> الموقع: %s </b><br/><b>  التاريخ: %s</b>',
        'foto_find_no': 'رقم القطعة', 'foto_type': 'نوع القطعة', 'foto_dating': 'التأريخ',
        'foto_preservation': 'حالة الحفظ', 'foto_container_type': 'نوع الحاوية',
        'foto_container_no': 'رقم الحاوية', 'not_in_db': 'غير موجودة في قاعدة البيانات',
        'foto_thumb_missing': 'صورة موسومة \n لكن الصورة المصغرة مفقودة',
        'foto2_title': '<b>قائمة الجرد</b><br/><b> الموقع: %s </b><br/><b>  التاريخ: %s</b>',
        'foto2_inv': 'رقم الجرد', 'foto2_inventoried': 'مسجّلة', 'foto2_container_no': 'رقم الحاوية',
        'foto2_place': 'مكان الحفظ',
        'file_list': 'Qaimat_al_Mawad.pdf', 'file_boxes': 'Qaimat_al_Sanadiq.pdf',
        'file_foto': 'Qaimat_al_Qita_suwar', 'file_foto2': 'Qaimat_al_Jard',
    },
    # French, Spanish, Catalan, Romanian, Portuguese and Greek (15 Dec 2026):
    # before, the English labels (the sheet's fr/es/ca methods were English
    # copies). Unit codes as in pyarchinit_i18n_stratigraphic; drawn in
    # Cambria (ș ț and Greek included). The narrow list columns get short
    # labels, as Polish does.
    'fr': {
        'sheet_title': 'FICHE MOBILIER', 'img': 'Image',
        'no_image': 'Image absente de la base de données',
        'thumb_missing': 'Image associée, \n mais miniature manquante',
        'site': 'Site', 'find_no': 'N° RA', 'inv_no': 'N° inv.',
        'strat_ref': 'Références stratigraphiques', 'area': 'Zone', 'su': 'US', 'year': 'Année',
        'typology': 'Typologie', 'structure': 'Structure', 'material_class': 'Classe de matériau',
        'find_type': "Type d'objet", 'definition': 'Définition',
        'preservation': 'État de conservation', 'dating': 'Datation', 'description': 'Description',
        'elements': "Éléments de l'objet", 'element_item': 'Élément : %s, unité de mesure : %s, quantité : %s',
        'measurements': 'Mesures', 'technologies': 'Technologies',
        'technology_item': 'Technologie : %s, position : %s, type de quantité : %s, unité de mesure : %s, quantité : %s',
        'biblio': 'Références bibliographiques',
        'biblio_item': '<b>Auteur : %s, Année : %s, Titre : %s, P. : %s, Fig. : %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Répertorié', 'diagnostic': 'Diagnostique', 'store': 'Dépôt', 'washed': 'Lavé',
        'box': 'Caisse', 'place': 'Lieu de conservation',
        'list_title': '<b>LISTE DU MOBILIER</b><br/><b>Site : %s,  Date : %s</b>',
        'list_inv': 'N° inv.', 'list_find_type': "Type d'objet", 'list_class': 'Classe de matériau',
        'list_area': 'Zone', 'list_washed': 'Lavé', 'list_inventoried': 'Rép.', 'list_diagnostic': 'Diag.',
        'list_box': 'N° caisse', 'list_find_no': 'N° RA', 'photo_id': 'ID photo', 'drawing_id': 'ID dessin',
        'boxes_title': '<b>LISTE DES CAISSES</b><br/><b>Site : %s,  Date : %s</b>',
        'boxes_no': 'N°', 'boxes_inv': 'N° inv. / type de matériau', 'boxes_su': 'US (structure)',
        'foto_title': '<b>INVENTAIRE DU MOBILIER</b><br/><b> Site : %s </b><br/><b>  Date : %s</b>',
        'foto_find_no': 'N° RA', 'foto_type': "Type d'objet", 'foto_dating': 'Datation',
        'foto_preservation': 'État de conservation', 'foto_container_type': 'Type de contenant',
        'foto_container_no': 'N° contenant', 'not_in_db': 'Absente de la base de données',
        'foto_thumb_missing': 'Image associée, \n mais miniature manquante',
        'foto2_title': "<b>LISTE D'INVENTAIRE</b><br/><b> Site : %s </b><br/><b>  Date : %s</b>",
        'foto2_inv': 'N° inv.', 'foto2_inventoried': 'Rép.', 'foto2_container_no': 'N° contenant',
        'foto2_place': 'Lieu de conservation',
        'file_list': 'Liste_mobilier.pdf', 'file_boxes': 'Liste_caisses.pdf',
        'file_foto': 'Liste_mobilier_miniatures', 'file_foto2': 'Liste_inventaire',
    },
    'es': {
        'sheet_title': 'FICHA DE MATERIAL', 'img': 'Imagen',
        'no_image': 'Imagen no presente en la base de datos',
        'thumb_missing': 'Imagen asociada, \n pero falta la miniatura',
        'site': 'Sitio', 'find_no': 'N.º RA', 'inv_no': 'N.º inv.',
        'strat_ref': 'Referencias estratigráficas', 'area': 'Área', 'su': 'UE', 'year': 'Año',
        'typology': 'Tipología', 'structure': 'Estructura', 'material_class': 'Clase de material',
        'find_type': 'Tipo de hallazgo', 'definition': 'Definición',
        'preservation': 'Estado de conservación', 'dating': 'Datación', 'description': 'Descripción',
        'elements': 'Elementos del hallazgo', 'element_item': 'Elemento: %s, unidad de medida: %s, cantidad: %s',
        'measurements': 'Medidas', 'technologies': 'Tecnologías',
        'technology_item': 'Tecnología: %s, posición: %s, tipo de cantidad: %s, unidad de medida: %s, cantidad: %s',
        'biblio': 'Referencias bibliográficas',
        'biblio_item': '<b>Autor: %s, Año: %s, Título: %s, Pág.: %s, Fig.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Registrado', 'diagnostic': 'Diagnóstico', 'store': 'Almacén', 'washed': 'Lavado',
        'box': 'Caja', 'place': 'Lugar de conservación',
        'list_title': '<b>LISTA DE MATERIALES</b><br/><b>Sitio: %s,  Fecha: %s</b>',
        'list_inv': 'N.º inv.', 'list_find_type': 'Tipo de hallazgo', 'list_class': 'Clase de material',
        'list_area': 'Área', 'list_washed': 'Lav.', 'list_inventoried': 'Reg.', 'list_diagnostic': 'Diag.',
        'list_box': 'N.º caja', 'list_find_no': 'N.º RA', 'photo_id': 'ID foto', 'drawing_id': 'ID dibujo',
        'boxes_title': '<b>LISTA DE CAJAS</b><br/><b>Sitio: %s,  Fecha: %s</b>',
        'boxes_no': 'N.º', 'boxes_inv': 'N.º inv. / tipo de material', 'boxes_su': 'UE (estructura)',
        'foto_title': '<b>INVENTARIO DE HALLAZGOS</b><br/><b> Sitio: %s </b><br/><b>  Fecha: %s</b>',
        'foto_find_no': 'N.º RA', 'foto_type': 'Tipo de hallazgo', 'foto_dating': 'Datación',
        'foto_preservation': 'Estado de conservación', 'foto_container_type': 'Tipo de contenedor',
        'foto_container_no': 'N.º contenedor', 'not_in_db': 'No está en la base de datos',
        'foto_thumb_missing': 'Imagen asociada, \n pero falta la miniatura',
        'foto2_title': '<b>LISTA DE INVENTARIO</b><br/><b> Sitio: %s </b><br/><b>  Fecha: %s</b>',
        'foto2_inv': 'N.º inv.', 'foto2_inventoried': 'Reg.', 'foto2_container_no': 'N.º contenedor',
        'foto2_place': 'Lugar de conservación',
        'file_list': 'Lista_materiales.pdf', 'file_boxes': 'Lista_cajas.pdf',
        'file_foto': 'Lista_hallazgos_miniaturas', 'file_foto2': 'Lista_inventario',
    },
    'ca': {
        'sheet_title': 'FITXA DE MATERIAL', 'img': 'Imatge',
        'no_image': 'Imatge no present a la base de dades',
        'thumb_missing': 'Imatge associada, \n però falta la miniatura',
        'site': 'Jaciment', 'find_no': 'Núm. RA', 'inv_no': 'Núm. inv.',
        'strat_ref': 'Referències estratigràfiques', 'area': 'Àrea', 'su': 'UE', 'year': 'Any',
        'typology': 'Tipologia', 'structure': 'Estructura', 'material_class': 'Classe de material',
        'find_type': 'Tipus de troballa', 'definition': 'Definició',
        'preservation': 'Estat de conservació', 'dating': 'Datació', 'description': 'Descripció',
        'elements': 'Elements de la troballa', 'element_item': 'Element: %s, unitat de mesura: %s, quantitat: %s',
        'measurements': 'Mesures', 'technologies': 'Tecnologies',
        'technology_item': 'Tecnologia: %s, posició: %s, tipus de quantitat: %s, unitat de mesura: %s, quantitat: %s',
        'biblio': 'Referències bibliogràfiques',
        'biblio_item': '<b>Autor: %s, Any: %s, Títol: %s, Pàg.: %s, Fig.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Registrat', 'diagnostic': 'Diagnòstic', 'store': 'Magatzem', 'washed': 'Rentat',
        'box': 'Caixa', 'place': 'Lloc de conservació',
        'list_title': '<b>LLISTA DE MATERIALS</b><br/><b>Jaciment: %s,  Data: %s</b>',
        'list_inv': 'Núm. inv.', 'list_find_type': 'Tipus de troballa', 'list_class': 'Classe de material',
        'list_area': 'Àrea', 'list_washed': 'Rent.', 'list_inventoried': 'Reg.', 'list_diagnostic': 'Diag.',
        'list_box': 'Núm. caixa', 'list_find_no': 'Núm. RA', 'photo_id': 'ID foto', 'drawing_id': 'ID dibuix',
        'boxes_title': '<b>LLISTA DE CAIXES</b><br/><b>Jaciment: %s,  Data: %s</b>',
        'boxes_no': 'Núm.', 'boxes_inv': 'Núm. inv. / tipus de material', 'boxes_su': 'UE (estructura)',
        'foto_title': '<b>INVENTARI DE TROBALLES</b><br/><b> Jaciment: %s </b><br/><b>  Data: %s</b>',
        'foto_find_no': 'Núm. RA', 'foto_type': 'Tipus de troballa', 'foto_dating': 'Datació',
        'foto_preservation': 'Estat de conservació', 'foto_container_type': 'Tipus de contenidor',
        'foto_container_no': 'Núm. contenidor', 'not_in_db': 'No és a la base de dades',
        'foto_thumb_missing': 'Imatge associada, \n però falta la miniatura',
        'foto2_title': "<b>LLISTA D'INVENTARI</b><br/><b> Jaciment: %s </b><br/><b>  Data: %s</b>",
        'foto2_inv': 'Núm. inv.', 'foto2_inventoried': 'Reg.', 'foto2_container_no': 'Núm. contenidor',
        'foto2_place': 'Lloc de conservació',
        'file_list': 'Llista_materials.pdf', 'file_boxes': 'Llista_caixes.pdf',
        'file_foto': 'Llista_troballes_miniatures', 'file_foto2': 'Llista_inventari',
    },
    'ro': {
        'sheet_title': 'FIȘA ARTEFACTULUI', 'img': 'Imagine',
        'no_image': 'Imagine absentă din baza de date',
        'thumb_missing': 'Imagine asociată, \n dar miniatura lipsește',
        'site': 'Sit', 'find_no': 'Nr. RA', 'inv_no': 'Nr. inv.',
        'strat_ref': 'Referințe stratigrafice', 'area': 'Zonă', 'su': 'US', 'year': 'An',
        'typology': 'Tipologie', 'structure': 'Structură', 'material_class': 'Clasă de material',
        'find_type': 'Tip artefact', 'definition': 'Definiție',
        'preservation': 'Stare de conservare', 'dating': 'Datare', 'description': 'Descriere',
        'elements': 'Elementele artefactului', 'element_item': 'Element: %s, unitate de măsură: %s, cantitate: %s',
        'measurements': 'Măsurători', 'technologies': 'Tehnologii',
        'technology_item': 'Tehnologie: %s, poziție: %s, tip cantitate: %s, unitate de măsură: %s, cantitate: %s',
        'biblio': 'Referințe bibliografice',
        'biblio_item': '<b>Autor: %s, An: %s, Titlu: %s, Pag.: %s, Fig.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Înregistrat', 'diagnostic': 'Diagnostic', 'store': 'Depozit', 'washed': 'Spălat',
        'box': 'Cutie', 'place': 'Loc de conservare',
        'list_title': '<b>LISTA MATERIALELOR</b><br/><b>Sit: %s,  Data: %s</b>',
        'list_inv': 'Nr. inv.', 'list_find_type': 'Tip artefact', 'list_class': 'Clasă de material',
        'list_area': 'Zonă', 'list_washed': 'Spăl.', 'list_inventoried': 'Înreg.', 'list_diagnostic': 'Diag.',
        'list_box': 'Nr. cutie', 'list_find_no': 'Nr. RA', 'photo_id': 'ID foto', 'drawing_id': 'ID desen',
        'boxes_title': '<b>LISTA CUTIILOR</b><br/><b>Sit: %s,  Data: %s</b>',
        'boxes_no': 'Nr.', 'boxes_inv': 'Nr. inv. / tip de material', 'boxes_su': 'US (structură)',
        'foto_title': '<b>INVENTARUL ARTEFACTELOR</b><br/><b> Sit: %s </b><br/><b>  Data: %s</b>',
        'foto_find_no': 'Nr. RA', 'foto_type': 'Tip artefact', 'foto_dating': 'Datare',
        'foto_preservation': 'Stare de conservare', 'foto_container_type': 'Tip container',
        'foto_container_no': 'Nr. container', 'not_in_db': 'Absentă din baza de date',
        'foto_thumb_missing': 'Imagine asociată, \n dar miniatura lipsește',
        'foto2_title': '<b>LISTA DE INVENTAR</b><br/><b> Sit: %s </b><br/><b>  Data: %s</b>',
        'foto2_inv': 'Nr. inv.', 'foto2_inventoried': 'Înreg.', 'foto2_container_no': 'Nr. container',
        'foto2_place': 'Loc de conservare',
        'file_list': 'Lista_materiale.pdf', 'file_boxes': 'Lista_cutii.pdf',
        'file_foto': 'Lista_artefacte_miniaturi', 'file_foto2': 'Lista_inventar',
    },
    'pt': {
        'sheet_title': 'FICHA DE ACHADO', 'img': 'Imagem',
        'no_image': 'Imagem não presente na base de dados',
        'thumb_missing': 'Imagem associada, \n mas falta a miniatura',
        'site': 'Sítio', 'find_no': 'N.º RA', 'inv_no': 'N.º inv.',
        'strat_ref': 'Referências estratigráficas', 'area': 'Área', 'su': 'UE', 'year': 'Ano',
        'typology': 'Tipologia', 'structure': 'Estrutura', 'material_class': 'Classe de material',
        'find_type': 'Tipo de achado', 'definition': 'Definição',
        'preservation': 'Estado de conservação', 'dating': 'Datação', 'description': 'Descrição',
        'elements': 'Elementos do achado', 'element_item': 'Elemento: %s, unidade de medida: %s, quantidade: %s',
        'measurements': 'Medições', 'technologies': 'Tecnologias',
        'technology_item': 'Tecnologia: %s, posição: %s, tipo de quantidade: %s, unidade de medida: %s, quantidade: %s',
        'biblio': 'Referências bibliográficas',
        'biblio_item': '<b>Autor: %s, Ano: %s, Título: %s, Pág.: %s, Fig.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Registado', 'diagnostic': 'Diagnóstico', 'store': 'Depósito', 'washed': 'Lavado',
        'box': 'Caixa', 'place': 'Local de conservação',
        'list_title': '<b>LISTA DE MATERIAIS</b><br/><b>Sítio: %s,  Data: %s</b>',
        'list_inv': 'N.º inv.', 'list_find_type': 'Tipo de achado', 'list_class': 'Classe de material',
        'list_area': 'Área', 'list_washed': 'Lav.', 'list_inventoried': 'Reg.', 'list_diagnostic': 'Diag.',
        'list_box': 'N.º caixa', 'list_find_no': 'N.º RA', 'photo_id': 'ID foto', 'drawing_id': 'ID desenho',
        'boxes_title': '<b>LISTA DE CAIXAS</b><br/><b>Sítio: %s,  Data: %s</b>',
        'boxes_no': 'N.º', 'boxes_inv': 'N.º inv. / tipo de material', 'boxes_su': 'UE (estrutura)',
        'foto_title': '<b>INVENTÁRIO DOS ACHADOS</b><br/><b> Sítio: %s </b><br/><b>  Data: %s</b>',
        'foto_find_no': 'N.º RA', 'foto_type': 'Tipo de achado', 'foto_dating': 'Datação',
        'foto_preservation': 'Estado de conservação', 'foto_container_type': 'Tipo de contentor',
        'foto_container_no': 'N.º contentor', 'not_in_db': 'Não está na base de dados',
        'foto_thumb_missing': 'Imagem associada, \n mas falta a miniatura',
        'foto2_title': '<b>LISTA DE INVENTÁRIO</b><br/><b> Sítio: %s </b><br/><b>  Data: %s</b>',
        'foto2_inv': 'N.º inv.', 'foto2_inventoried': 'Reg.', 'foto2_container_no': 'N.º contentor',
        'foto2_place': 'Local de conservação',
        'file_list': 'Lista_materiais.pdf', 'file_boxes': 'Lista_caixas.pdf',
        'file_foto': 'Lista_achados_miniaturas', 'file_foto2': 'Lista_inventario',
    },
    'el': {
        'sheet_title': 'ΔΕΛΤΙΟ ΕΥΡΗΜΑΤΟΣ', 'img': 'Εικόνα',
        'no_image': 'Δεν υπάρχει εικόνα στη βάση δεδομένων',
        'thumb_missing': 'Συνδεδεμένη εικόνα, \n αλλά λείπει η μικρογραφία',
        'site': 'Θέση', 'find_no': 'Αρ. RA', 'inv_no': 'Αρ. ευρετ.',
        'strat_ref': 'Στρωματογραφικές αναφορές', 'area': 'Περιοχή', 'su': 'ΣΜ', 'year': 'Έτος',
        'typology': 'Τυπολογία', 'structure': 'Κατασκευή', 'material_class': 'Κατηγορία υλικού',
        'find_type': 'Τύπος ευρήματος', 'definition': 'Ορισμός',
        'preservation': 'Κατάσταση διατήρησης', 'dating': 'Χρονολόγηση', 'description': 'Περιγραφή',
        'elements': 'Στοιχεία ευρήματος', 'element_item': 'Στοιχείο: %s, μονάδα μέτρησης: %s, ποσότητα: %s',
        'measurements': 'Μετρήσεις', 'technologies': 'Τεχνολογίες',
        'technology_item': 'Τεχνολογία: %s, θέση: %s, τύπος ποσότητας: %s, μονάδα μέτρησης: %s, ποσότητα: %s',
        'biblio': 'Βιβλιογραφικές αναφορές',
        'biblio_item': '<b>Συγγραφέας: %s, Έτος: %s, Τίτλος: %s, Σελ.: %s, Εικ.: %s</b>', 'biblio_sep': '<br/>',
        'inventoried': 'Καταγεγραμμένο', 'diagnostic': 'Διαγνωστικό', 'store': 'Αποθήκη', 'washed': 'Πλυμένο',
        'box': 'Κιβώτιο', 'place': 'Τόπος φύλαξης',
        'list_title': '<b>ΚΑΤΑΛΟΓΟΣ ΕΥΡΗΜΑΤΩΝ</b><br/><b>Θέση: %s,  Ημερομηνία: %s</b>',
        'list_inv': 'Αρ. ευρετ.', 'list_find_type': 'Τύπος ευρήματος', 'list_class': 'Κατηγορία υλικού',
        'list_area': 'Περιοχή', 'list_washed': 'Πλυμ.', 'list_inventoried': 'Καταγρ.', 'list_diagnostic': 'Διαγν.',
        'list_box': 'Αρ. κιβ.', 'list_find_no': 'Αρ. RA', 'photo_id': 'ID φωτογρ.', 'drawing_id': 'ID σχεδίου',
        'boxes_title': '<b>ΚΑΤΑΛΟΓΟΣ ΚΙΒΩΤΙΩΝ</b><br/><b>Θέση: %s,  Ημερομηνία: %s</b>',
        'boxes_no': 'Αρ.', 'boxes_inv': 'Αρ. ευρετ. / τύπος υλικού', 'boxes_su': 'ΣΜ (κατασκευή)',
        'foto_title': '<b>ΚΑΤΑΛΟΓΟΣ ΑΠΟΓΡΑΦΗΣ ΕΥΡΗΜΑΤΩΝ</b><br/><b> Θέση: %s </b><br/><b>  Ημερομηνία: %s</b>',
        'foto_find_no': 'Αρ. RA', 'foto_type': 'Τύπος ευρήματος', 'foto_dating': 'Χρονολόγηση',
        'foto_preservation': 'Κατάσταση διατήρησης', 'foto_container_type': 'Τύπος περιέκτη',
        'foto_container_no': 'Αρ. περιέκτη', 'not_in_db': 'Δεν υπάρχει στη βάση δεδομένων',
        'foto_thumb_missing': 'Συνδεδεμένη εικόνα, \n αλλά λείπει η μικρογραφία',
        'foto2_title': '<b>ΚΑΤΑΛΟΓΟΣ ΑΠΟΓΡΑΦΗΣ</b><br/><b> Θέση: %s </b><br/><b>  Ημερομηνία: %s</b>',
        'foto2_inv': 'Αρ. ευρετ.', 'foto2_inventoried': 'Καταγρ.', 'foto2_container_no': 'Αρ. περιέκτη',
        'foto2_place': 'Τόπος φύλαξης',
        'file_list': 'Katalogos_evrimaton.pdf', 'file_boxes': 'Katalogos_kivotion.pdf',
        'file_foto': 'Katalogos_evrimaton_mikrografies', 'file_foto2': 'Katalogos_apografis',
    },
}
# The finds sheet of these languages: their own file names (fr/es/ca as before).
FINDS_SHEET_FILES = {
    'fr': 'Fiche_Materiel.pdf', 'es': 'Ficha_Materiales.pdf', 'ca': 'Fitxa_Materials.pdf',
    'ro': 'Fisa_Materiale.pdf', 'pt': 'Ficha_Materiais.pdf', 'el': 'Deltio_Evrimaton.pdf',
}

from .pyarchinit_OS_utility import *


class NumberedCanvas_Findssheet(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def define_position(self, pos):
        self.page_position(pos)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Cambria", 5)
        self.drawRightString(200 * mm, 20 * mm,
                             page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None)))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_FINDSindex(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def define_position(self, pos):
        self.page_position(pos)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Cambria", 5)
        self.drawRightString(270 * mm, 10 * mm,
                             page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None)))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_CASSEindex(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def define_position(self, pos):
        self.page_position(pos)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Cambria", 5)
        self.drawRightString(270 * mm, 10 * mm,
                             page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None)))  # scheda us verticale 200mm x 20 mm


class single_Finds_pdf_sheet(object):
    blank = False    # True: the sheet to fill in by hand (no image placeholder)

    def __init__(self, data):
        self.id_invmat = data[0]
        self.sito = data[1]
        self.numero_inventario = data[2]
        self.tipo_reperto = data[3]
        self.criterio_schedatura = data[4]
        self.definizione = data[5]
        self.descrizione = data[6]
        self.area = data[7]
        self.us = data[8]
        self.lavato = data[9]
        self.nr_cassa = data[10]
        self.luogo_conservazione = data[11]
        self.stato_conservazione = data[12]
        self.datazione_reperto = data[13]
        self.elementi_reperto = data[14]
        self.misurazioni = data[15]
        self.rif_biblio = data[16]
        self.tecnologie = data[17]
        self.tipo = data[18]
        self.repertato = data[21]
        self.diagnostico = data[22]
        self.n_reperto = data[23]
        self.struttura = data[25]
        self.years = data[26]
        self.thumbnail= data[27]
        #self.map = data[27]
    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def create_sheet(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontSize = 7
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = Paragraph("<b>SCHEDA REPERTI<br/></b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()


        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')

        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
            logo = Image(logo_path)
            logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 1.5 * inch
        else:
            logo_path = lo_path_str
            # logo = Image(logo_path)
            # logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            # logo.drawWidth = 1.5 * inch
            logo = Image(logo_path)
            width, height = logo.drawWidth, logo.drawHeight
            aspect = width / height

            max_width = .5 * inch
            max_height = .5 * inch

            if aspect > .4:
                # If image is wide
                logo.drawWidth = max_width
                logo.drawHeight = max_width / aspect
            else:
                # If image is tall or square
                logo.drawHeight = max_height
                logo.drawWidth = max_height * aspect
        try:
            if self.thumbnail:
                th= Image(self.thumbnail)
                th.drawHeight = 2.5 * inch * th.drawHeight / th.drawWidth
                th.drawWidth = 2.5 * inch
                th.hAlign = "CENTER"
            else:
                th = Paragraph("<b>IMG</b><br/>" + str('Not in database'), styNormal)
        except:
            th = Paragraph("<b>IMG</b><br/>" + str('Immagine taggata\n ma manca la thubmnail'), styNormal)




        if not self.thumbnail.endswith('.png') :

            # else:
            #     # if th == None:
            th=Paragraph("<b>IMG</b><br/>" + str('Immagine non presente nel database'), styNormal)
        #QMessageBox.information(None,'',str(self.map))
        # if self.map:
        #
        #     mp= Image(self.map)
        #
        #     mp.drawHeight = 6 * inch * mp.drawHeight / mp.drawWidth
        #     mp.drawWidth = 6 * inch

        # elif not self.map:
        #     mp = Paragraph("<b>Map</b><br/>" + str('Localizzazione non inserita'), styNormal)

        # elif not self.map.endswith('.png'):
        #
        #     # else:
        #     #     # if th == None:
        #     mp=Paragraph("<b>Map</b><br/>" + str('Localizzazione non inserita'), styNormal)
        if self.blank:  # blank sheet: an empty frame for the picture
            th = ''
        if str(self.n_reperto)=='0':
            print("no schede RA")
            pass
        else:
            # 1 row
            sito = Paragraph("<b>Sito</b><br/>" + _esc(self.sito), styNormal)
            n_reperto = Paragraph("<b>N° reperto</b><br/>" + _esc(self.n_reperto) +"<br/>" "<b>(n. inv.: </b>" + _esc(self.numero_inventario)+"<b>)</b>", styNormal)
            if self.blank:  # labels only, no «(n. inv.: )» around empty values
                n_reperto = Paragraph("<b>N° reperto</b><br/><br/><b>N° inventario</b>", styNormal)

            # 2 row
            #riferimenti_stratigrafici = Paragraph("<b>Riferimenti stratigrafici</b>", styNormal)
            area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
            us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)
            anno = Paragraph("<b>Anno</b><br/>" + _esc(self.years), styNormal)
            struttura = Paragraph("<b>Rif. Struttura</b><br/>" + _esc(self.struttura), styNormal)
            # 3 row
            criterio_schedatura = Paragraph("<b>Classe materiale</b><br/>" + _esc(self.criterio_schedatura), styNormal)

            tipo_reperto = Paragraph("<b>Tipo reperto</b><br/>" + _esc(self.tipo_reperto), styNormal)

            definizione = Paragraph("<b>Definizione</b><br/>" + _esc(self.definizione), styNormal)

            # 4 row
            stato_conservazione = Paragraph("<b>Stato Conservazione</b><br/>" + _esc(self.stato_conservazione), styNormal)

            datazione = Paragraph("<b>Datazione</b><br/>" + _esc(self.datazione_reperto), styNormal)

            # 5 row
            descrizione = ''
            try:
                descrizione = Paragraph("<b>Descrizione</b><br/>" + _esc(self.descrizione), styNormal)
            except:
                pass

            # 6 row
            elementi_reperto = ''
            if self.elementi_reperto and eval(self.elementi_reperto):
                for i in (eval(self.elementi_reperto) if self.elementi_reperto else []):
                    if elementi_reperto == '':
                        try:
                            elementi_reperto += ("Elemento rinvenuto: %s, Unita' di misura: %s, Quantita': %s") % (
                            _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            elementi_reperto += ("<br/>Elemento rinvenuto: %s, Unita' di misura: %s, Quantita': %s") % (
                            _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass

            elementi_reperto = Paragraph("<b>Elementi reperto</b><br/>" + elementi_reperto, styNormal)

            # 7 row
            misurazioni = ''
            if self.misurazioni and eval(self.misurazioni):
                for i in (eval(self.misurazioni) if self.misurazioni else []):
                    if misurazioni == '':
                        try:
                            misurazioni += ("%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            misurazioni += ("<br/>%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
            misurazioni = Paragraph("<b>Misurazioni</b><br/>" + misurazioni, styNormal)

            # 8 row
            tecnologie = ''
            if self.tecnologie and eval(self.tecnologie):
                for i in (eval(self.tecnologie) if self.tecnologie else []):
                    if tecnologie == '':
                        try:
                            tecnologie += (
                                          "Tipo tecnologia: %s, Posizione: %s, Tipo quantita': %s, Unita' di misura: %s, Quantita': %s") % (
                                          _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            tecnologie += (
                                          "<br/>Tipo tecnologia: %s, Posizione: %s, Tipo quantita': %s, Unita' di misura: %s, Quantita': %s") % (
                                          _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
            tecnologie = Paragraph("<b>Tecnologie</b><br/>" + tecnologie, styNormal)
            tipologia = Paragraph("<b>Tipologia</b><br/>" + _esc(self.tipo), styNormal)
            # 9 row
            rif_biblio = ''
            if self.rif_biblio and eval(self.rif_biblio):
                for i in (eval(self.rif_biblio) if self.rif_biblio else []):  # gigi
                    if rif_biblio == '':
                        try:
                            rif_biblio += ("Autore: %s, Anno: %s, Titolo: %s, Pag.: %s, Fig.: %s") % (
                            _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            rif_biblio += ("<br/>Autore: %s, Anno: %s, Titolo: %s, Pag.: %s, Fig.: %s") % (
                            _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass

            rif_biblio = Paragraph("<b>Riferimenti bibliografici</b><br/>" + rif_biblio, styNormal)

            # 10 row
            repertato = Paragraph("<b>Repertato</b><br/>" + _esc(self.repertato), styNormal)
            diagnostico = Paragraph("<b>Diagnostico</b><br/>" + _esc(self.diagnostico), styNormal)

            # 11 row
            riferimenti_magazzino = Paragraph("<b>Riferimenti magazzino</b>", styNormal)

            # 12 row
            lavato = Paragraph("<b>Lavato</b><br/>" + _esc(self.lavato), styNormal)
            nr_cassa = Paragraph("<b>N° cassa</b><br/>" + _esc(self.nr_cassa), styNormal)
            luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + _esc(self.luogo_conservazione), styNormal)

            # schema
            cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [intestazione, '01', '02', '03', '04', '05', '06', '07', '08', logo, '10', '11', '12', '13', '14', '15', '16', '17'],  # 0 row ok
                [sito, '01', '02', '03', '04', n_reperto, '06', '07','08' , '09', '10', th, '12', '13', '14', '15', '16', '17'],  # 1 row ok
                [area, '01', '02', us, '04','05', anno, '07', struttura, '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 2 row ok
                [tipo_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criterio_schedatura, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [definizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [descrizione,'01', '02', '03', '04', '05', '06', '07', '08','09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08','09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08','09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08','09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 5 row ok
                # 3 row ok
                [datazione, '01', '02', '03', '04', stato_conservazione, '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 4 row ok

                [elementi_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 6 row ok
                [misurazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 7 row ok
                [tecnologie, '01', '02', '03', '04', '05', '06', '07', '08', tipologia, '10', '11', '12', '13', '14', '15', '16', '17'],  # 8 row ok
                #[rif_biblio, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 9 row ok
                [repertato, '01', '02', diagnostico, '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],  # 10 row ok
                [lavato, '01', '02', nr_cassa, '04', '05', luogo_conservazione, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [rif_biblio, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 9 row ok
            ]

            # table style
            table_style = [

                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),

                # 0 row
                ('SPAN', (0, 0), (8, 0)),  # intestazione
                ('SPAN', (9, 0), (17, 0)),  # intestazione
                ('VALIGN', (9, 0), (17, 9), 'MIDDLE'),
                ('ALIGN', (9, 0), (17, 0), 'CENTER'),
                # 1 row
                ('SPAN', (0, 1), (4, 1)),  # sito
                ('SPAN', (5, 1), (10, 1)),  # nr_inventario
                ('SPAN', (11, 1), (17, 5)),  # img
                ('VALIGN', (0, 1), (10, 1), 'TOP'),
                ('VALIGN', (11, 1), (17, 5), 'MIDDLE'),
                ('ALIGN', (11, 1), (17, 5), 'CENTER'),
                # 2 row
                # ('SPAN', (0, 2), (3, 2)),  # rif stratigrafici
                ('SPAN', (0, 2), (2, 2)),  # area
                ('SPAN', (3, 2), (5, 2)),  # us
                ('SPAN', (6, 2), (7, 2)),  # anno
                ('SPAN', (8, 2), (10, 2)),  # struttura
                ('VALIGN', (0, 2), (10, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # tipo_reperto
                ('SPAN', (0, 4), (10, 4)),  # criterio_schedatura
                ('SPAN', (0, 5), (10, 5)),  # definizione
                # ('VALIGN', (0, 3), (17, 3), 'TOP'),
                ('SPAN', (0, 6), (17, 9)),  # descrizione
                ('VALIGN', (0, 6), (17, 17), 'TOP'),
                # 4 row
                ('SPAN', (0, 10), (4, 10)),  # datazione
                ('SPAN', (5, 10), (17, 10)),  # conservazione

                # 5 row

                # 6 row
                ('SPAN', (0, 11), (17, 11)),  # elementi_reperto

                # 7 row
                ('SPAN', (0, 12), (17, 12)),  # misurazioni

                # 8 row
                ('SPAN', (0, 13), (8, 13)),  # tecnologie
                ('SPAN', (9, 13), (17, 13)),  # tipologia

                # 10 row
                ('SPAN', (0, 14), (2, 14)),  # Repertato Diagnostico
                ('SPAN', (3, 14), (17, 14)),  # Repertato Diagnostico

                # 11 row
                # ('SPAN', (0, 15), (17, 15)),  # Riferimenti magazzino - Titolo

                # 12 row
                ('SPAN', (0, 15), (2, 15)),  # Riferimenti magazzino - lavato
                ('SPAN', (3, 15), (5, 15)),  # Riferimenti magazzino - nr_cassa
                ('SPAN', (6, 15), (17, 15)),  # Riferimenti magazzino - luogo conservazione
                # ('SPAN', (0, 17), (17, 17)),  # localizzazione us su mappa
                # ('VALIGN', (0, 17), (17, 17), 'MIDDLE'),
                # ('ALIGN', (0, 17), (17, 17), 'CENTER'),
                # 17 row
                ('SPAN', (0, 16), (17, 16)),  # bibliografia

                ('VALIGN', (0, 10), (-1, -1), 'TOP')

            ]
            t = _sheet_table(cell_schema, table_style)
            #lst.append(logo)
            #t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

            return t

    def create_sheet_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontSize = 7
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = Paragraph("<b>FORMULAR MATERIALINVENTAR<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
            logo = Image(logo_path)
            logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 1.5 * inch
        else:
            logo_path = lo_path_str
            # logo = Image(logo_path)
            # logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            # logo.drawWidth = 1.5 * inch
            logo = Image(logo_path)
            width, height = logo.drawWidth, logo.drawHeight
            aspect = width / height

            max_width = .5 * inch
            max_height = .5 * inch

            if aspect > .4:
                # If image is wide
                logo.drawWidth = max_width
                logo.drawHeight = max_width / aspect
            else:
                # If image is tall or square
                logo.drawHeight = max_height
                logo.drawWidth = max_height * aspect
        if self.thumbnail:
            th = Image(self.thumbnail)
            th.drawHeight = 2.5 * inch * th.drawHeight / th.drawWidth
            th.drawWidth = 2.5 * inch
            th.hAlign = "CENTER"
        elif not self.thumbnail.endswith('.png'):

            # else:
            #     # if th == None:
            th=Paragraph("<b>IMG</b><br/>" + str('Image not present into the db'), styNormal)
        if self.blank:  # blank sheet: an empty frame for the picture
            th = ''
        if str(self.n_reperto)=='0':
            print("no RA")
            pass
        else:
            # 1 row
            sito = Paragraph("<b>Ausgrabungsstätte</b><br/>" + _esc(self.sito), styNormal)
            n_reperto = Paragraph("<b>N° RA</b><br/>" + _esc(self.n_reperto) + "<br/>" "<b>(Referenzmaterial Best.-Nr. </b>" + _esc(
                self.numero_inventario) + "<b>)</b>", styNormal)
            if self.blank:  # labels only, no «( )» around empty values
                n_reperto = Paragraph("<b>N° RA</b><br/><br/><b>Referenzmaterial Best.-Nr.</b>", styNormal)

            # 2 row
            riferimenti_stratigrafici = Paragraph("<b>Stratigraphische Referenz</b>", styNormal)
            area = Paragraph("<b>Areal</b><br/>" + _esc(self.area), styNormal)
            us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)
            anno = Paragraph("<b>Year</b><br/>" + _esc(self.years), styNormal)
            tipologia = Paragraph("<b>Tipology</b><br/>" + _esc(self.tipo), styNormal)
            struttura = Paragraph("<b>Structure</b><br/>" + _esc(self.struttura), styNormal)
            # 3 row
            criterio_schedatura = Paragraph("<b>Anmeldeparameter</b><br/>" + _esc(self.criterio_schedatura), styNormal)
            tipo_reperto = Paragraph("<b>Art der Feststellung</b><br/>" + _esc(self.tipo_reperto), styNormal)
            definizione = Paragraph("<b>Definition</b><br/>" + _esc(self.definizione), styNormal)

            # 4 row
            stato_conservazione = Paragraph("<b>Erhaltungsstatus</b><br/>" + _esc(self.stato_conservazione), styNormal)
            datazione = Paragraph("<b>Datierung</b><br/>" + _esc(self.datazione_reperto), styNormal)

            # 5 row
            descrizione = ''
            try:
                descrizione = Paragraph("<b>Beschreibung</b><br/>" + _esc(self.descrizione), styDescrizione)
            except:
                pass

                # 6 row
            elementi_reperto = ''
            if self.elementi_reperto and eval(self.elementi_reperto):
                for i in (eval(self.elementi_reperto) if self.elementi_reperto else []):
                    if elementi_reperto == '':
                        try:
                            elementi_reperto += ("Gegenstand gefunden: %s, Maßeinheit: %s, Menge: %s") % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            elementi_reperto += ("<br/>Gegenstand gefunden: %s, Maßeinheit: %s, Menge: %s") % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass

            elementi_reperto = Paragraph("<b>Artefakt - Teile</b><br/>" + elementi_reperto, styNormal)

            # 7 row
            misurazioni = ''
            if self.misurazioni and eval(self.misurazioni):
                for i in (eval(self.misurazioni) if self.misurazioni else []):
                    if misurazioni == '':
                        try:
                            misurazioni += ("%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            misurazioni += ("<br/>%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
            misurazioni = Paragraph("<b>Messungen</b><br/>" + misurazioni, styNormal)

            # 8 row
            tecnologie = ''
            if self.tecnologie and eval(self.tecnologie):
                for i in (eval(self.tecnologie) if self.tecnologie else []):
                    if tecnologie == '':
                        try:
                            tecnologie += (
                                              "<br/>Technologies: %s, Position: %s, Quantitätstyp: %s, Maßeinheit: %s, Quantita': %s") % (
                                              _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            tecnologie += (
                                              "<br/>Technologies: %s, Position: %s, Quantitätstyp: %s, Maßeinheit: %s, Quantita': %s") % (
                                              _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
            tecnologie = Paragraph("<b>Technologies</b><br/>" + tecnologie, styNormal)

            # 9 row
            rif_biblio = ''
            if self.rif_biblio and eval(self.rif_biblio):
                for i in (eval(self.rif_biblio) if self.rif_biblio else []):  # gigi
                    if rif_biblio == '':
                        try:
                            # <b> was never closed: any German sheet with a reference crashed
                            rif_biblio += ("<b>Autor: %s, Jahr: %s, Titel: %s, Seite: %s, Bild: %s</b>") % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            rif_biblio += ("<br/><b>Autor: %s, Jahr: %s, Titel: %s, Seite: %s, Bild: %s</b>") % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass

            rif_biblio = Paragraph("<b>Referenzen</b><br/>" + rif_biblio, styNormal)

            # 11 row
            repertato = Paragraph("<b>Abgerufen</b><br/>" + _esc(self.repertato), styNormal)
            diagnostico = Paragraph("<b>Diagnose</b><br/>" + _esc(self.diagnostico), styNormal)

            # 12 row
            riferimenti_magazzino = Paragraph("<b>Bestandsdaten</b>", styNormal)

            # 13 row
            lavato = Paragraph("<b>Gewaschen</b><br/>" + _esc(self.lavato), styNormal)
            nr_cassa = Paragraph("<b>N° Box</b><br/>" + _esc(self.nr_cassa), styNormal)
            luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>" + _esc(self.luogo_conservazione), styNormal)

            # schema
            cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [intestazione, '01', '02', '03', '04', '05', '06', '07', '08', logo, '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 0 row ok
                [sito, '01', '02', '03', '04', n_reperto, '06', '07', '08', '09', '10', th, '12', '13', '14', '15',
                 '16', '17'],  # 1 row ok
                [area, '01', '02', us, '04', '05', anno, '07', struttura, '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 2 row ok
                [tipo_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],
                [criterio_schedatura, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                 '14', '15', '16', '17'],
                [definizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],
                [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                # 3 row ok
                [datazione, '01', '02', '03', '04', stato_conservazione, '06', '07', '08', '09', '10', '11', '12', '13',
                 '14', '15', '16', '17'],  # 4 row ok

                [elementi_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 6 row ok
                [misurazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 7 row ok
                [tecnologie, '01', '02', '03', '04', '05', '06', '07', '08', tipologia, '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 8 row ok
                [rif_biblio, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 9 row ok
                [repertato, '01', '02', diagnostico, '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 10 row ok
                [lavato, '01', '02', nr_cassa, '04', '05', luogo_conservazione, '07', '08', '09', '10', '11', '12',
                 '13', '14', '15', '16', '17'],
                # [mp, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                # '16', '17'],  # 5 row ok
                # 12 row ok
            ]

            # table style
            table_style = [

                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),

                # 0 row
                ('SPAN', (0, 0), (8, 0)),  # intestazione
                ('SPAN', (9, 0), (17, 0)),  # intestazione
                ('VALIGN', (9, 0), (17, 9), 'MIDDLE'),
                ('ALIGN', (9, 0), (17, 0), 'CENTER'),
                # 1 row
                ('SPAN', (0, 1), (4, 1)),  # sito
                ('SPAN', (5, 1), (10, 1)),  # nr_inventario
                ('SPAN', (11, 1), (17, 5)),  # img
                ('VALIGN', (0, 1), (10, 1), 'TOP'),
                ('VALIGN', (11, 1), (17, 5), 'MIDDLE'),
                ('ALIGN', (11, 1), (17, 5), 'CENTER'),
                # 2 row
                # ('SPAN', (0, 2), (3, 2)),  # rif stratigrafici
                ('SPAN', (0, 2), (2, 2)),  # area
                ('SPAN', (3, 2), (5, 2)),  # us
                ('SPAN', (6, 2), (7, 2)),  # anno
                ('SPAN', (8, 2), (10, 2)),  # struttura
                ('VALIGN', (0, 2), (10, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # tipo_reperto
                ('SPAN', (0, 4), (10, 4)),  # criterio_schedatura
                ('SPAN', (0, 5), (10, 5)),  # definizione
                # ('VALIGN', (0, 3), (17, 3), 'TOP'),
                ('SPAN', (0, 6), (17, 9)),  # descrizione
                ('VALIGN', (0, 6), (17, 17), 'TOP'),
                # 4 row
                ('SPAN', (0, 10), (4, 10)),  # datazione
                ('SPAN', (5, 10), (17, 10)),  # conservazione

                # 5 row

                # 6 row
                ('SPAN', (0, 11), (17, 11)),  # elementi_reperto

                # 7 row
                ('SPAN', (0, 12), (17, 12)),  # misurazioni

                # 8 row
                ('SPAN', (0, 13), (8, 13)),  # tecnologie
                ('SPAN', (9, 13), (17, 13)),  # tipologia

                # 17 row
                ('SPAN', (0, 14), (17, 14)),  # bibliografia

                # 10 row
                ('SPAN', (0, 15), (2, 15)),  # Repertato Diagnostico
                ('SPAN', (3, 15), (17, 15)),  # Repertato Diagnostico

                # 11 row
                # ('SPAN', (0, 15), (17, 15)),  # Riferimenti magazzino - Titolo

                # 12 row
                ('SPAN', (0, 16), (2, 16)),  # Riferimenti magazzino - lavato
                ('SPAN', (3, 16), (5, 16)),  # Riferimenti magazzino - nr_cassa
                ('SPAN', (6, 16), (17, 16)),  # Riferimenti magazzino - luogo conservazione
                # ('SPAN', (0, 17), (17, 17)),  # localizzazione us su mappa
                # ('VALIGN', (0, 17), (17, 17), 'MIDDLE'),
                # ('ALIGN', (0, 17), (17, 17), 'CENTER'),

                ('VALIGN', (0, 10), (-1, -1), 'TOP')

            ]
            t = _sheet_table(cell_schema, table_style)
            # lst.append(logo)
            # t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

            return t

        
    def create_sheet_en(self):
        return self._create_sheet_lang('en')

    def _create_sheet_lang(self, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontSize = 7
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = P("<b>" + T['sheet_title'] + "<br/></b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()

        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')

        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
            logo = Image(logo_path)
            logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 1.5 * inch
        else:
            logo_path = lo_path_str
            #logo = Image(logo_path)
            #logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
            #logo.drawWidth = 1.5 * inch
            logo = Image(logo_path)
            width, height = logo.drawWidth, logo.drawHeight
            aspect = width / height

            max_width = .5 * inch
            max_height = .5 * inch

            if aspect > .4:
                # If image is wide
                logo.drawWidth = max_width
                logo.drawHeight = max_width / aspect
            else:
                # If image is tall or square
                logo.drawHeight = max_height
                logo.drawWidth = max_height * aspect

        try:
            if self.thumbnail:
                th = Image(self.thumbnail)
                th.drawHeight = 2.5 * inch * th.drawHeight / th.drawWidth
                th.drawWidth = 2.5 * inch
                th.hAlign = "CENTER"
        except Exception:
            # tagged image whose thumbnail file is missing: th was left unset
            th = P("<b>" + T['img'] + "</b><br/>" + T['thumb_missing'], styNormal)
        if not self.thumbnail.endswith('.png'):
            # else:
            #     # if th == None:
            th = P("<b>" + T['img'] + "</b><br/>" + T['no_image'], styNormal)

        if self.blank:  # blank sheet: an empty frame for the picture
            th = ''
        if str(self.n_reperto) == '0':
            print("no RA")
            pass

        else:
            # 1 row
            # «(Inv. no. 12)»; Arabic without brackets (python-bidi does not mirror them)
            inv_open, inv_close = ('', '') if is_arabic(lang) else ('(', ')')
            sito = P("<b>" + T['site'] + "</b><br/>" + _esc(self.sito), styNormal)
            n_reperto = P(
                "<b>" + T['find_no'] + "</b><br/>" + _esc(self.n_reperto) + "<br/>" "<b>" + inv_open + T['inv_no'] + " </b>" + _esc(
                    self.numero_inventario) + "<b>" + inv_close + "</b>", styNormal)
            if self.blank:  # labels only, no «( )» around empty values
                n_reperto = P("<b>" + T['find_no'] + "</b><br/><br/><b>" + T['inv_no'].rstrip(': ') + "</b>",
                              styNormal)

            # 2 row
            riferimenti_stratigrafici = P("<b>" + T['strat_ref'] + "</b>", styNormal)
            area = P("<b>" + T['area'] + "</b><br/>" + _esc(self.area), styNormal)
            us = P("<b>" + T['su'] + "</b><br/>" + _esc(self.us), styNormal)
            anno = P("<b>" + T['year'] + "</b><br/>" + _esc(self.years), styNormal)
            tipologia = P("<b>" + T['typology'] + "</b><br/>" + _esc(self.tipo), styNormal)
            struttura = P("<b>" + T['structure'] + "</b><br/>" + _esc(self.struttura), styNormal)
            # 3 row
            criterio_schedatura = P("<b>" + T['material_class'] + "</b><br/>" + _esc(self.criterio_schedatura), styNormal)
            tipo_reperto = P("<b>" + T['find_type'] + "</b><br/>" + _esc(self.tipo_reperto), styNormal)
            definizione = P("<b>" + T['definition'] + "</b><br/>" + _esc(self.definizione), styNormal)

            # 4 row
            stato_conservazione = P("<b>" + T['preservation'] + "</b><br/>" + _esc(self.stato_conservazione), styNormal)
            datazione = P("<b>" + T['dating'] + "</b><br/>" + _esc(self.datazione_reperto), styNormal)

            # 5 row
            descrizione = ''
            try:
                descrizione = P("<b>" + T['description'] + "</b><br/>" + _esc(self.descrizione), styDescrizione)
            except:
                pass

                # 6 row
            elementi_reperto = ''
            if self.elementi_reperto and eval(self.elementi_reperto):
                for i in (eval(self.elementi_reperto) if self.elementi_reperto else []):
                    if elementi_reperto == '':
                        try:
                            elementi_reperto += ('<br/>' + T['element_item']) % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            elementi_reperto += ('<br/>' + T['element_item']) % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass

            elementi_reperto = P("<b>" + T['elements'] + "</b><br/>" + elementi_reperto, styNormal)

            # 7 row
            misurazioni = ''
            if self.misurazioni and eval(self.misurazioni):
                for i in (eval(self.misurazioni) if self.misurazioni else []):
                    if misurazioni == '':
                        try:
                            misurazioni += ("%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
                    else:
                        try:
                            misurazioni += ("<br/>%s: %s %s") % (_esc(i[0]), _esc(i[1]), _esc(i[2]))
                        except:
                            pass
            misurazioni = P("<b>" + T['measurements'] + "</b><br/>" + misurazioni, styNormal)

            # 8 row
            tecnologie = ''
            if self.tecnologie and eval(self.tecnologie):
                for i in (eval(self.tecnologie) if self.tecnologie else []):
                    if tecnologie == '':
                        try:
                            tecnologie += (
                                              '<br/>' + T['technology_item']) % (
                                              _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            tecnologie += (
                                              '<br/>' + T['technology_item']) % (
                                              _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
            tecnologie = P("<b>" + T['technologies'] + "</b><br/>" + tecnologie, styNormal)

            # 9 row
            rif_biblio = ''
            if self.rif_biblio and eval(self.rif_biblio):
                for i in (eval(self.rif_biblio) if self.rif_biblio else []):  # gigi
                    if rif_biblio == '':
                        try:
                            rif_biblio += (T['biblio_item']) % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass
                    else:
                        try:
                            rif_biblio += (T['biblio_sep'] + T['biblio_item']) % (
                                _esc(i[0]), _esc(i[1]), _esc(i[2]), _esc(i[3]), _esc(i[4]))
                        except:
                            pass

            rif_biblio = P("<b>" + T['biblio'] + "</b><br/>" + rif_biblio, styNormal)

            # 11 row
            repertato = P("<b>" + T['inventoried'] + "</b><br/>" + _esc(self.repertato), styNormal)
            diagnostico = P("<b>" + T['diagnostic'] + "</b><br/>" + _esc(self.diagnostico), styNormal)

            # 12 row
            riferimenti_magazzino = P("<b>" + T['store'] + "</b>", styNormal)

            # 13 row
            lavato = P("<b>" + T['washed'] + "</b><br/>" + _esc(self.lavato), styNormal)
            nr_cassa = P("<b>" + T['box'] + "</b><br/>" + _esc(self.nr_cassa), styNormal)
            luogo_conservazione = P("<b>" + T['place'] + "</b><br/>" + _esc(self.luogo_conservazione), styNormal)

            # schema
            cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [intestazione, '01', '02', '03', '04', '05', '06', '07', '08', logo, '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 0 row ok
                [sito, '01', '02', '03', '04', n_reperto, '06', '07', '08', '09', '10', th, '12', '13', '14', '15',
                 '16', '17'],  # 1 row ok
                [area, '01', '02', us, '04', '05', anno, '07', struttura, '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 2 row ok
                [tipo_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],
                [criterio_schedatura, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13',
                 '14', '15', '16', '17'],
                [definizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],
                [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16',
                 '17'],  # 5 row ok
                # 3 row ok
                [datazione, '01', '02', '03', '04', stato_conservazione, '06', '07', '08', '09', '10', '11', '12', '13',
                 '14', '15', '16', '17'],  # 4 row ok

                [elementi_reperto, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 6 row ok
                [misurazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 7 row ok
                [tecnologie, '01', '02', '03', '04', '05', '06', '07', '08', tipologia, '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 8 row ok

                [repertato, '01', '02', diagnostico, '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14',
                 '15', '16', '17'],  # 10 row ok
                [lavato, '01', '02', nr_cassa, '04', '05', luogo_conservazione, '07', '08', '09', '10', '11', '12',
                 '13', '14', '15', '16', '17'],
                [rif_biblio, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15',
                 '16', '17'],  # 9 row ok
            ]

            # table style
            table_style = [

                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),

                # 0 row
                ('SPAN', (0, 0), (8, 0)),  # intestazione
                ('SPAN', (9, 0), (17, 0)),  # intestazione
                ('VALIGN', (9, 0), (17, 9), 'MIDDLE'),
                ('ALIGN', (9, 0), (17, 0), 'CENTER'),
                # 1 row
                ('SPAN', (0, 1), (4, 1)),  # sito
                ('SPAN', (5, 1), (10, 1)),  # nr_inventario
                ('SPAN', (11, 1), (17, 5)),  # img
                ('VALIGN', (0, 1), (10, 1), 'TOP'),
                ('VALIGN', (11, 1), (17, 5), 'MIDDLE'),
                ('ALIGN', (11, 1), (17, 5), 'CENTER'),
                # 2 row
                # ('SPAN', (0, 2), (3, 2)),  # rif stratigrafici
                ('SPAN', (0, 2), (2, 2)),  # area
                ('SPAN', (3, 2), (5, 2)),  # us
                ('SPAN', (6, 2), (7, 2)),  # anno
                ('SPAN', (8, 2), (10, 2)),  # struttura
                ('VALIGN', (0, 2), (10, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # tipo_reperto
                ('SPAN', (0, 4), (10, 4)),  # criterio_schedatura
                ('SPAN', (0, 5), (10, 5)),  # definizione
                # ('VALIGN', (0, 3), (17, 3), 'TOP'),
                ('SPAN', (0, 6), (17, 9)),  # descrizione
                ('VALIGN', (0, 6), (17, 17), 'TOP'),
                # 4 row
                ('SPAN', (0, 10), (4, 10)),  # datazione
                ('SPAN', (5, 10), (17, 10)),  # conservazione

                # 5 row

                # 6 row
                ('SPAN', (0, 11), (17, 11)),  # elementi_reperto

                # 7 row
                ('SPAN', (0, 12), (17, 12)),  # misurazioni

                # 8 row
                ('SPAN', (0, 13), (8, 13)),  # tecnologie
                ('SPAN', (9, 13), (17, 13)),  # tipologia



                # 10 row
                ('SPAN', (0, 14), (2, 14)),  # Repertato Diagnostico
                ('SPAN', (3, 14), (17, 14)),  # Repertato Diagnostico

                # 11 row
                # ('SPAN', (0, 15), (17, 15)),  # Riferimenti magazzino - Titolo

                # 12 row
                ('SPAN', (0, 15), (2, 15)),  # Riferimenti magazzino - lavato
                ('SPAN', (3, 15), (5, 15)),  # Riferimenti magazzino - nr_cassa
                ('SPAN', (6, 15), (17, 15)),  # Riferimenti magazzino - luogo conservazione
                # ('SPAN', (0, 17), (17, 17)),  # localizzazione us su mappa
                # ('VALIGN', (0, 17), (17, 17), 'MIDDLE'),
                # ('ALIGN', (0, 17), (17, 17), 'CENTER'),
                # 17 row
                ('SPAN', (0, 16), (17, 16)),  # bibliografia

                ('VALIGN', (0, 10), (-1, -1), 'TOP')

            ]
            t = _sheet_table(cell_schema, table_style)
            # lst.append(logo)
            # t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

            return t

    # fr, es, ca, ro, pt, el (15 Dec 2026): the English layout with their own
    # labels (fr/es/ca used to be English copies; ro/pt/el reached English).
    def create_sheet_fr(self):
        return self._create_sheet_lang('fr')

    def create_sheet_es(self):
        return self._create_sheet_lang('es')

    def create_sheet_ca(self):
        return self._create_sheet_lang('ca')

    def create_sheet_ro(self):
        return self._create_sheet_lang('ro')

    def create_sheet_pt(self):
        return self._create_sheet_lang('pt')

    def create_sheet_el(self):
        return self._create_sheet_lang('el')

    def create_sheet_ar(self):
        """Arabic: the English layout, Arabic labels, text right to left
        (English labels when Arabic cannot be drawn)."""
        return self._create_sheet_lang('ar')

    def create_sheet_pl(self):
        """Polish version of Finds sheet: the English layout, Polish labels."""
        return self._create_sheet_lang('pl')


class Box_labels_Finds_pdf_sheet(object):
    def __init__(self, data, sito):
        self.sito = sito  # Sito
        self.cassa = data[0]  # 1 - Cassa
        self.elenco_inv_tip_rep = data[1]  # 2-  elenco US
        self.elenco_us = data[2]  # 3 - elenco Inventari
        self.luogo_conservazione = data[3]  # 4 - luogo conservazione

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    # ---- Box label: professional layout + QR (redesigned 2026-05-21) ----
    # Single _render_label(lang) replaces the 3 duplicated create_sheet*
    # methods (it/de/en) that lived here before. Old layout was an unstyled
    # 4-row table; new layout uses A4 portrait with a banner header (logo
    # + site + huge cassa badge), a storage band, a 2-column body (US +
    # materials | QR code), and a footer band. QR encodes a structured
    # PYARCHINIT pipe-delimited payload (site/box/place/us/items/date)
    # that future inventory apps can parse.

    def _render_label(self, lang='it'):
        lang = label_lang(lang)
        t = TR_LABEL.get(lang, TR_LABEL['en'])
        ar = is_arabic(lang)
        # Arabic: DejaVu Sans, right to left, the banner and the body mirrored
        P = paragraph_for(lang)
        esc = _esc if ar else (lambda v: v)

        # --- Styles ---
        styles = getSampleStyleSheet()
        styBanner = ParagraphStyle(
            'BoxLabelBanner', parent=styles['Normal'],
            fontName='cambriab', fontSize=22, leading=26,
            textColor=colors.HexColor('#1a2d4a'),
            alignment=0, spaceBefore=0, spaceAfter=0,
        )
        styCassaBadge = ParagraphStyle(
            'BoxLabelCassaBadge', parent=styles['Normal'],
            fontName='cambriab', fontSize=64, leading=70,
            textColor=colors.white,
            alignment=1, spaceBefore=0, spaceAfter=0,
        )
        styCassaLabel = ParagraphStyle(
            'BoxLabelCassaSmallLabel', parent=styles['Normal'],
            fontName='Cambria', fontSize=10, leading=12,
            textColor=colors.white,
            alignment=1, spaceBefore=0, spaceAfter=0,
        )
        styStorage = ParagraphStyle(
            'BoxLabelStorage', parent=styles['Normal'],
            fontName='Cambria', fontSize=14, leading=18,
            textColor=colors.HexColor('#333333'),
            alignment=0, spaceBefore=0, spaceAfter=0,
        )
        stySectionHeader = ParagraphStyle(
            'BoxLabelSectionHeader', parent=styles['Normal'],
            fontName='cambriab', fontSize=13, leading=16,
            textColor=colors.HexColor('#1a2d4a'),
            alignment=0, spaceBefore=0, spaceAfter=4,
        )
        styBody = ParagraphStyle(
            'BoxLabelBody', parent=styles['Normal'],
            fontName='Cambria', fontSize=11, leading=14,
            textColor=colors.black,
            alignment=0, spaceBefore=0, spaceAfter=0,
        )
        styScanHint = ParagraphStyle(
            'BoxLabelScanHint', parent=styles['Normal'],
            fontName='Cambria', fontSize=9, leading=11,
            textColor=colors.HexColor('#666666'),
            alignment=1, spaceBefore=2, spaceAfter=0,
        )
        styFooter = ParagraphStyle(
            'BoxLabelFooter', parent=styles['Normal'],
            fontName='Cambria', fontSize=8, leading=10,
            textColor=colors.HexColor('#888888'),
            alignment=0, spaceBefore=0, spaceAfter=0,
        )

        # --- Data prep ---
        sito_txt = _strip_html(self.sito) or t['no_data']
        cassa_num = _strip_html(self.cassa) or '?'
        luogo_txt = _strip_html(self.luogo_conservazione) or t['no_data']
        us_txt = _strip_html(self.elenco_us) or t['no_data']
        items_txt = _strip_html(self.elenco_inv_tip_rep) or t['no_data']
        today_str = self.datestrfdate()

        # --- Logo (resilient if missing) ---
        try:
            home = os.environ['PYARCHINIT_HOME']
            conn = Connection()
            lo_path = conn.logo_path()
            lo_path_str = lo_path['logo']
            home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
            logo_path = lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
            logo = Image(logo_path)
            logo.drawHeight = 2.0 * cm * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 2.0 * cm
        except Exception:
            logo = P("", styBody)

        # --- Header banner: logo + site + cassa badge (right) ---
        site_block = P(
            f"<b>{t['sito']}: {esc(sito_txt)}</b>" if ar else f"<b>{t['sito']}:</b> {sito_txt}", styBanner
        )
        cassa_badge_inner = Table(
            [
                [P(_caps(t['cassa'], lang), styCassaLabel)],
                [P(f"<b>{cassa_num}</b>", styCassaBadge)],
            ],
            colWidths=[4.5 * cm],
            rowHeights=[0.6 * cm, 2.4 * cm],
            style=TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#1a2d4a')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ('LEFTPADDING', (0, 0), (-1, -1), 4),
                ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                ('LINEABOVE', (0, 1), (-1, 1), 0.5, colors.HexColor('#7d8aa5')),
            ]),
        )

        header_cells, header_widths = [[logo, site_block, cassa_badge_inner]], [2.5 * cm, None, 5.0 * cm]
        if ar:
            header_cells, header_widths = mirror_rows(header_cells, header_widths)
        header_row = Table(
            header_cells,
            colWidths=header_widths,
            rowHeights=[3.2 * cm],
            style=TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('LINEBELOW', (0, 0), (-1, -1), 1.5, colors.HexColor('#1a2d4a')),
            ]),
        )

        # --- Storage band ---
        storage_block = P(
            f"<b>{t['luogo']}:</b> {esc(luogo_txt)}", styStorage
        )
        storage_row = Table(
            [[storage_block]],
            colWidths=[None],
            rowHeights=[1.4 * cm],
            style=TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f0f2f7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor('#1a2d4a')),
            ]),
        )

        # --- Body: 2 columns (US + items | QR) ---
        us_section = [
            P(t['us'], stySectionHeader),
            P(esc(us_txt).replace(', ', '<br/>'), styBody),
            Spacer(0, 0.4 * cm),
            P(t['materiali'], stySectionHeader),
            P(esc(items_txt).replace(',', '<br/>'), styBody),
        ]

        qr_payload = _build_qr_payload(
            sito_txt, cassa_num, luogo_txt, us_txt, items_txt, today_str
        )
        qr_img = _make_qr_image(qr_payload, size_cm=5.0)
        if qr_img is None:
            qr_cell = P(
                f"<font size=\'8\'>QR n/d<br/>(install qrcode)</font>", styBody
            )
        else:
            qr_cell = Table(
                [[qr_img], [P(t['scan_hint'], styScanHint)]],
                colWidths=[5.2 * cm],
                style=TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('TOPPADDING', (0, 0), (-1, -1), 0),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
                ]),
            )

        body_cells, body_widths = [[us_section, qr_cell]], [None, 5.5 * cm]
        text_col, qr_col = 0, 1
        if ar:
            body_cells, body_widths = mirror_rows(body_cells, body_widths)
            text_col, qr_col = 1, 0
        body_row = Table(
            body_cells,
            colWidths=body_widths,
            style=TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (text_col, 0), (text_col, 0), 10),
                ('RIGHTPADDING', (text_col, 0), (text_col, 0), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('LEFTPADDING', (qr_col, 0), (qr_col, 0), 4),
                ('RIGHTPADDING', (qr_col, 0), (qr_col, 0), 4),
            ]),
        )

        # --- Footer ---
        footer_row = Table(
            [[P(f"{t['generato']} {today_str}  —  pyArchInit", styFooter)]],
            colWidths=[None],
            rowHeights=[0.8 * cm],
            style=TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f8f8')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('LINEABOVE', (0, 0), (-1, -1), 0.3, colors.HexColor('#cccccc')),
            ]),
        )

        # --- Outer wrapper with border ---
        label = Table(
            [[header_row], [storage_row], [body_row], [footer_row]],
            colWidths=[None],
            style=TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('BOX', (0, 0), (-1, -1), 1.0, colors.HexColor('#1a2d4a')),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 0),
                ('TOPPADDING', (0, 0), (-1, -1), 0),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ]),
        )
        return label

    def create_sheet(self):
        return self._render_label(lang='it')

    def create_sheet_de(self):
        return self._render_label(lang='de')

    def create_sheet_en(self):
        return self._render_label(lang='en')

    def create_sheet_ar(self):
        return self._render_label(lang='ar')


class CASSE_index_pdf_sheet(object):
    def __init__(self, data):
        self.cassa = data[0]  # 1 - Cassa
        self.elenco_inv_tip_rep = data[1]  # 2-  elenco US
        self.elenco_us = data[2]  # 3 - elenco Inventari
        self.luogo_conservazione = data[3]  # 4 - luogo conservazione

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 10
        styNormal.fontName = 'Cambria'
        # self.unzip_rapporti_stratigrafici()

        num_cassa = Paragraph("<b>N.</b><br/>" + _box_no(self.cassa), styNormal)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = Paragraph("<b>N° inv./Tipo materiale</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = Paragraph("<b>N° inv./Tipo materiale</b><br/>" + _esc(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == 'None':
            elenco_us = Paragraph("<b>US(struttura)</b><br/>", styNormal)
        else:
            elenco_us = Paragraph("<b>US(struttura)</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_rep,
                elenco_us,
                luogo_conservazione]

        return data
        
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 10
        styNormal.fontName = 'Cambria'
        # self.unzip_rapporti_stratigrafici()

        num_cassa = Paragraph("<b>Nr.</b><br/>" + _box_no(self.cassa), styNormal)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = Paragraph("<b>Liste N° Inv. / Art material</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = Paragraph("<b>Liste N° Inv. / Art material</b><br/>" + _esc(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>SE(Struktur)</b><br/>", styNormal)
        else:
            elenco_us = Paragraph("<b>SE(Struktur)</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_rep,
                elenco_us,
                luogo_conservazione]

        return data
        
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 10
        styNormal.fontName = 'Cambria'
        # self.unzip_rapporti_stratigrafici()

        num_cassa = P("<b>" + T['boxes_no'] + "</b><br/>" + _box_no(self.cassa), styNormal)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = P("<b>" + T['boxes_inv'] + "</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = P("<b>" + T['boxes_inv'] + "</b><br/>" + _esc(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == None:
            elenco_us = P("<b>" + T['boxes_su'] + "</b><br/>", styNormal)
        else:
            elenco_us = P("<b>" + T['boxes_su'] + "</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = P("<b>" + T['place'] + "</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_rep,
                elenco_us,
                luogo_conservazione]

        return data 
    def makeStyles(self):
        styles = TableStyle(
            [('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')])  # finale

        return styles


class FINDS_index_pdf_sheet(object):
    def __init__(self, data):
        self.sito = data[1]  # 1 - sito
        self.num_inventario = data[2]  # 2 - numero_inventario
        self.tipo_reperto = data[3]  # 3 - tipo_reperto
        self.criterio_schedatura = data[4]  # 4 - criterio_schedatura
        self.definizione = data[5]  # 5 - definizione
        self.area = data[7]  # 7 - area
        self.us = data[8]  # 8 - us
        self.lavato = data[9]  # 9 - lavato
        self.numero_cassa = data[10]  # 10 - numero cassa
        self.repertato = data[21]  # 21 - repertato
        self.diagnostico = data[22]  # 22 - diagnostico
        self.n_reperto = data[23]  # 23 - n_reperto
        self.photo_id = data[28] if len(data) > 28 else ''  # 28 - photo_id
        self.drawing_id = data[29] if len(data) > 29 else ''  # 29 - drawing_id

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        num_inventario = Paragraph("<b>N° inv.</b><br/>" + str(self.num_inventario), styNormal)

        if self.tipo_reperto == None:
            tipo_reperto = Paragraph("<b>Tipo reperto</b><br/>", styNormal)
        else:
            tipo_reperto = Paragraph("<b>Tipo reperto</b><br/>" + str(self.tipo_reperto), styNormal)

        if self.criterio_schedatura == None:
            classe_materiale = Paragraph("<b>Classe materiale</b><br/>", styNormal)
        else:
            classe_materiale = Paragraph("<b>Classe materiale</b><br/>" + str(self.criterio_schedatura), styNormal)

        if self.definizione == None:
            definizione = Paragraph("<b>Definizione</b><br/>", styNormal)
        else:
            definizione = Paragraph("<b>Definizione</b><br/>" + str(self.definizione), styNormal)

        if str(self.area) == "None":
            area = Paragraph("<b>Area</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Area</b><br/>" + str(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>US</b><br/>", styNormal)
        else:
            us = Paragraph("<b>US</b><br/>" + str(self.us), styNormal)

        if self.lavato == None:
            lavato = Paragraph("<b>Lavato</b><br/>", styNormal)
        else:
            lavato = Paragraph("<b>Lavato</b><br/>" + str(self.lavato), styNormal)

        if self.repertato == None:
            repertato = Paragraph("<b>Repertato</b><br/>", styNormal)
        else:
            repertato = Paragraph("<b>Repertato</b><br/>" + str(self.repertato), styNormal)

        if self.diagnostico == None:
            diagnostico = Paragraph("<b>Diagnostico</b><br/>", styNormal)
        else:
            diagnostico = Paragraph("<b>Diagnostico</b><br/>" + str(self.diagnostico), styNormal)

        if str(self.numero_cassa) == "None":
            nr_cassa = Paragraph("<b>N° cassa</b><br/>", styNormal)
        else:
            nr_cassa = Paragraph("<b>N° cassa</b><br/>" + str(self.numero_cassa), styNormal)

        if str(self.n_reperto) == "None":
            n_reperto = Paragraph("<b>N° reperto</b><br/>", styNormal)
        else:
            n_reperto = Paragraph("<b>N° reperto</b><br/>" + str(self.n_reperto), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Photo ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Drawing ID</b><br/>" + drawing_id_text, styWrap)

        data = [num_inventario,
                tipo_reperto,
                classe_materiale,
                definizione,
                area,
                us,
                lavato,
                repertato,
                diagnostico,
                nr_cassa,
                n_reperto,
                photo_id,
                drawing_id]

        return data
    
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        num_inventario = Paragraph("<b>N° Inv.</b><br/>" + str(self.num_inventario), styNormal)

        if self.tipo_reperto == None:
            tipo_reperto = Paragraph("<b>Fundeart</b><br/>", styNormal)
        else:
            tipo_reperto = Paragraph("<b>Fundeart</b><br/>" + str(self.tipo_reperto), styNormal)

        if self.criterio_schedatura == None:
            classe_materiale = Paragraph("<b>Materialklasse</b><br/>", styNormal)
        else:
            classe_materiale = Paragraph("<b>Materialklasse</b><br/>" + str(self.criterio_schedatura), styNormal)

        if self.definizione == None:
            definizione = Paragraph("<b>Definition</b><br/>", styNormal)
        else:
            definizione = Paragraph("<b>Definition</b><br/>" + str(self.definizione), styNormal)

        if str(self.area) == "None":
            area = Paragraph("<b>Areal</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Areal</b><br/>" + str(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>SE</b><br/>", styNormal)
        else:
            us = Paragraph("<b>SE</b><br/>" + str(self.us), styNormal)

        if self.lavato == None:
            lavato = Paragraph("<b>Gewaschen</b><br/>", styNormal)
        else:
            lavato = Paragraph("<b>Gewaschen</b><br/>" + str(self.lavato), styNormal)

        if self.repertato == None:
            repertato = Paragraph("<b>Inventarisiert</b><br/>", styNormal)
        else:
            repertato = Paragraph("<b>Inventarisiert</b><br/>" + str(self.repertato), styNormal)

        if self.diagnostico == None:
            diagnostico = Paragraph("<b>Diagnostisch</b><br/>", styNormal)
        else:
            diagnostico = Paragraph("<b>Diagnostisch</b><br/>" + str(self.diagnostico), styNormal)

        if str(self.numero_cassa) == "None":
            nr_cassa = Paragraph("<b>Kisten-Nr.</b><br/>", styNormal)
        else:
            nr_cassa = Paragraph("<b>Kisten-Nr.</b><br/>" + str(self.numero_cassa), styNormal)

        if str(self.n_reperto) == "None":
            n_reperto = Paragraph("<b>Fund-Nr.</b><br/>", styNormal)
        else:
            n_reperto = Paragraph("<b>Fund-Nr.</b><br/>" + str(self.n_reperto), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Foto-ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Zeichnungs-ID</b><br/>" + drawing_id_text, styWrap)

        data = [num_inventario,
                tipo_reperto,
                classe_materiale,
                definizione,
                area,
                us,
                lavato,
                repertato,
                diagnostico,
                nr_cassa,
                n_reperto,
                photo_id,
                drawing_id]

        return data
        
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        num_inventario = P("<b>" + T['list_inv'] + "</b><br/>" + V(self.num_inventario), styNormal)

        if self.tipo_reperto == None:
            tipo_reperto = P("<b>" + T['list_find_type'] + "</b><br/>", styNormal)
        else:
            tipo_reperto = P("<b>" + T['list_find_type'] + "</b><br/>" + V(self.tipo_reperto), styNormal)

        if self.criterio_schedatura == None:
            classe_materiale = P("<b>" + T['list_class'] + "</b><br/>", styNormal)
        else:
            classe_materiale = P("<b>" + T['list_class'] + "</b><br/>" + V(self.criterio_schedatura), styNormal)

        if self.definizione == None:
            definizione = P("<b>" + T['definition'] + "</b><br/>", styNormal)
        else:
            definizione = P("<b>" + T['definition'] + "</b><br/>" + V(self.definizione), styNormal)

        if str(self.area) == "None":
            area = P("<b>" + T['list_area'] + "</b><br/>", styNormal)
        else:
            area = P("<b>" + T['list_area'] + "</b><br/>" + V(self.area), styNormal)

        if str(self.us) == "None":
            us = P("<b>" + T['su'] + "</b><br/>", styNormal)
        else:
            us = P("<b>" + T['su'] + "</b><br/>" + V(self.us), styNormal)

        if self.lavato == None:
            lavato = P("<b>" + T['list_washed'] + "</b><br/>", styNormal)
        else:
            lavato = P("<b>" + T['list_washed'] + "</b><br/>" + V(self.lavato), styNormal)

        if self.repertato == None:
            repertato = P("<b>" + T['list_inventoried'] + "</b><br/>", styNormal)
        else:
            repertato = P("<b>" + T['list_inventoried'] + "</b><br/>" + V(self.repertato), styNormal)

        if self.diagnostico == None:
            diagnostico = P("<b>" + T['list_diagnostic'] + "</b><br/>", styNormal)
        else:
            diagnostico = P("<b>" + T['list_diagnostic'] + "</b><br/>" + V(self.diagnostico), styNormal)

        if str(self.numero_cassa) == "None":
            nr_cassa = P("<b>" + T['list_box'] + "</b><br/>", styNormal)
        else:
            nr_cassa = P("<b>" + T['list_box'] + "</b><br/>" + V(self.numero_cassa), styNormal)

        if str(self.n_reperto) == "None":
            n_reperto = P("<b>" + T['list_find_no'] + "</b><br/>", styNormal)
        else:
            n_reperto = P("<b>" + T['list_find_no'] + "</b><br/>" + V(self.n_reperto), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = V(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = V(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = P("<b>" + T['photo_id'] + "</b><br/>" + photo_id_text, styWrap)
        drawing_id = P("<b>" + T['drawing_id'] + "</b><br/>" + drawing_id_text, styWrap)

        data = [num_inventario,
                tipo_reperto,
                classe_materiale,
                definizione,
                area,
                us,
                lavato,
                repertato,
                diagnostico,
                nr_cassa,
                n_reperto,
                photo_id,
                drawing_id]

        return data 
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles
class FOTO_index_pdf_sheet(object):


    def __init__(self, data):


        self.sito= data[0]
        self.n_reperto=data[1]
        self.thumbnail = data[2]
        self.us = data[3]
        self.definizione = data[4]
        self.datazione_reperto= data[5]
        self.stato_conservazione =data[6]
        self.tipo_contenitore =data[7]
        self.nr_cassa= data[8]
        self.photo_id = data[9] if len(data) > 9 else ''
        self.drawing_id = data[10] if len(data) > 10 else ''
        
        
        
        
        
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)


        n_reperto = Paragraph("<b>Numero reperto</b><br/>" + str(self.n_reperto), styNormal)
        us = Paragraph("<b>US</b><br/>" + str(self.us), styNormal)
        definizione = Paragraph("<b>Tipo materiale</b><br/>" + str(self.definizione), styNormal)
        datazione_reperto = Paragraph("<b>Datazione</b><br/>" + str(self.datazione_reperto), styNormal)
        stato_conservazione = Paragraph("<b>Stato di conservazione</b><br/>"+ str(self.stato_conservazione), styNormal)
        if self.tipo_contenitore=='None':
            tipo_contenitore = Paragraph("<b>Tipo di contenitore</b><br/>", styNormal)
        else:
            tipo_contenitore = Paragraph("<b>Tipo di contenitore</b><br/>"+ str(self.tipo_contenitore), styNormal)
        nr_cassa = Paragraph("<b>Numero contenitore</b><br/>"+ str(self.nr_cassa), styNormal)

        # Photo ID and Drawing ID with wordwrap (replace ; with line breaks for better display)
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Photo ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Drawing ID</b><br/>" + drawing_id_text, styWrap)

        try:
            if bool(self.thumbnail):
                th = Image(self.thumbnail)
                th.drawHeight = 1 * inch * th.drawHeight / th.drawWidth
                th.drawWidth = 1 * inch
                th.hAlign = "CENTER"
                foto = th
            else:
                foto = Paragraph("<b>IMG</b><br/>" + str('Not in database'), styNormal)
        except:
            foto = Paragraph("<b>IMG</b><br/>" + str('Immagine taggata\n ma manca la thubmnail'), styNormal)


        data = [
                n_reperto,
                foto,
                us,
                definizione,
                datazione_reperto,
                stato_conservazione,
                tipo_contenitore,
                nr_cassa,
                photo_id,
                drawing_id
                ]

        return data
    
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        n_reperto = P("<b>" + T['foto_find_no'] + "</b><br/>" + V(self.n_reperto), styNormal)
        us = P("<b>" + T['su'] + "</b><br/>" + V(self.us), styNormal)
        definizione = P("<b>" + T['foto_type'] + "</b><br/>" + V(self.definizione), styNormal)
        datazione_reperto = P("<b>" + T['foto_dating'] + "</b><br/>" + V(self.datazione_reperto), styNormal)
        stato_conservazione = P("<b>" + T['foto_preservation'] + "</b><br/>"+ V(self.stato_conservazione), styNormal)
        if self.tipo_contenitore=='None':
            tipo_contenitore = P("<b>" + T['foto_container_type'] + "</b><br/>", styNormal)
        else:
            tipo_contenitore = P("<b>" + T['foto_container_type'] + "</b><br/>"+ V(self.tipo_contenitore), styNormal)
        nr_cassa = P("<b>" + T['foto_container_no'] + "</b><br/>"+ V(self.nr_cassa), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = V(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = V(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = P("<b>" + T['photo_id'] + "</b><br/>" + photo_id_text, styWrap)
        drawing_id = P("<b>" + T['drawing_id'] + "</b><br/>" + drawing_id_text, styWrap)

        try:
            if bool(self.thumbnail):
                th = Image(self.thumbnail)
                th.drawHeight = 1 * inch * th.drawHeight / th.drawWidth
                th.drawWidth = 1 * inch
                th.hAlign = "CENTER"
                foto = th
            else:
                foto = P("<b>" + T['img'] + "</b><br/>" + T['not_in_db'], styNormal)
        except:
            foto = P("<b>" + T['img'] + "</b><br/>" + T['foto_thumb_missing'], styNormal)
        data = [
                n_reperto,
                foto,
                us,
                definizione,
                datazione_reperto,
                stato_conservazione,
                tipo_contenitore,
                nr_cassa,
                photo_id,
                drawing_id
                ]

        return data
    
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        n_reperto = Paragraph("<b>Artefaktnummer</b><br/>" + str(self.n_reperto), styNormal)
        us = Paragraph("<b>SE</b><br/>" + str(self.us), styNormal)
        definizione = Paragraph("<b>Artefakttyp</b><br/>" + str(self.definizione), styNormal)
        datazione_reperto = Paragraph("<b>Datierung</b><br/>" + str(self.datazione_reperto), styNormal)
        stato_conservazione = Paragraph("<b>Erhaltungszustand</b><br/>"+ str(self.stato_conservazione), styNormal)
        if self.tipo_contenitore=='None':
            tipo_contenitore = Paragraph("<b>Behältertyp</b><br/>", styNormal)
        else:
            tipo_contenitore = Paragraph("<b>Behältertyp</b><br/>"+ str(self.tipo_contenitore), styNormal)
        nr_cassa = Paragraph("<b>Behälternummer</b><br/>"+ str(self.nr_cassa), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Foto-ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Zeichnungs-ID</b><br/>" + drawing_id_text, styWrap)

        try:
            if bool(self.thumbnail):
                th = Image(self.thumbnail)
                th.drawHeight = 1 * inch * th.drawHeight / th.drawWidth
                th.drawWidth = 1 * inch
                th.hAlign = "CENTER"
                foto = th
            else:
                foto = Paragraph("<b>IMG</b><br/>" + str('Nicht in der Datenbank'), styNormal)
        except:
            foto = Paragraph("<b>IMG</b><br/>" + str('Bild markiert\n aber Thumbnail fehlt'), styNormal)
        data = [
                n_reperto,
                foto,
                us,
                definizione,
                datazione_reperto,
                stato_conservazione,
                tipo_contenitore,
                nr_cassa,
                photo_id,
                drawing_id
                ]

        return data
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles
class FOTO_index_pdf_sheet_2(object):
    """PDF sheet for inventory list WITHOUT thumbnail"""

    def __init__(self, data):
        self.sito = data[0]
        self.numero_inventario = data[1]
        self.area = data[2]
        self.us = data[3]
        self.tipo_reperto = data[4]
        self.repertato = data[5]
        self.n_reperto = data[6]
        self.tipo_contenitore = data[7]
        self.nr_cassa = data[8]
        self.luogo_conservazione = data[9]
        self.years = data[10]
        self.photo_id = data[11] if len(data) > 11 else ''
        self.drawing_id = data[12] if len(data) > 12 else ''
        
        
        
        
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        numero_inventario = Paragraph("<b>N° inv.</b><br/>" + str(self.numero_inventario), styNormal)
        us = Paragraph("<b>US</b><br/>" + str(self.us), styNormal)
        tipo_reperto = Paragraph("<b>Tipo reperto</b><br/>" + str(self.tipo_reperto), styNormal)
        repertato = Paragraph("<b>Repertato</b><br/>" + str(self.repertato), styNormal)
        if self.repertato == 'No':
            n_reperto = Paragraph("<b>N° reperto</b><br/>", styNormal)
        else:
            n_reperto = Paragraph("<b>N° reperto</b><br/>" + str(self.n_reperto), styNormal)
        tipo_contenitore = Paragraph("<b>Tipo contenitore</b><br/>" + str(self.tipo_contenitore), styNormal)
        nr_cassa = Paragraph("<b>N° contenitore</b><br/>" + str(self.nr_cassa), styNormal)
        luogo_conservazione = Paragraph("<b>Luogo conserv.</b><br/>" + str(self.luogo_conservazione), styNormal)
        anno = Paragraph("<b>Anno</b><br/>" + str(self.years), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Photo ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Drawing ID</b><br/>" + drawing_id_text, styWrap)

        data = [
                numero_inventario,
                us,
                tipo_reperto,
                repertato,
                n_reperto,
                tipo_contenitore,
                nr_cassa,
                luogo_conservazione,
                anno,
                photo_id,
                drawing_id
                ]

        return data
    
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        numero_inventario = P("<b>" + T['foto2_inv'] + "</b><br/>" + V(self.numero_inventario), styNormal)
        us = P("<b>" + T['su'] + "</b><br/>" + V(self.us), styNormal)
        tipo_reperto = P("<b>" + T['foto_type'] + "</b><br/>" + V(self.tipo_reperto), styNormal)
        repertato = P("<b>" + T['foto2_inventoried'] + "</b><br/>" + V(self.repertato), styNormal)
        if self.repertato == 'No':
            n_reperto = P("<b>" + T['list_find_no'] + "</b><br/>", styNormal)
        else:
            n_reperto = P("<b>" + T['list_find_no'] + "</b><br/>" + V(self.n_reperto), styNormal)
        tipo_contenitore = P("<b>" + T['foto_container_type'] + "</b><br/>" + V(self.tipo_contenitore), styNormal)
        nr_cassa = P("<b>" + T['foto2_container_no'] + "</b><br/>" + V(self.nr_cassa), styNormal)
        luogo_conservazione = P("<b>" + T['foto2_place'] + "</b><br/>" + V(self.luogo_conservazione), styNormal)
        years = P("<b>" + T['year'] + "</b><br/>" + V(self.years), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = V(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = V(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = P("<b>" + T['photo_id'] + "</b><br/>" + photo_id_text, styWrap)
        drawing_id = P("<b>" + T['drawing_id'] + "</b><br/>" + drawing_id_text, styWrap)

        data = [
                numero_inventario,
                us,
                tipo_reperto,
                repertato,
                n_reperto,
                tipo_contenitore,
                nr_cassa,
                luogo_conservazione,
                years,
                photo_id,
                drawing_id
                ]

        return data

    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'

        # Style for wordwrap on photo_id and drawing_id
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)

        numero_inventario = Paragraph("<b>Inv.-Nr.</b><br/>" + str(self.numero_inventario), styNormal)
        us = Paragraph("<b>SE</b><br/>" + str(self.us), styNormal)
        tipo_reperto = Paragraph("<b>Artefakttyp</b><br/>" + str(self.tipo_reperto), styNormal)
        repertato = Paragraph("<b>Inventarisiert</b><br/>" + str(self.repertato), styNormal)
        if self.repertato == 'No':
            n_reperto = Paragraph("<b>Fund-Nr.</b><br/>", styNormal)
        else:
            n_reperto = Paragraph("<b>Fund-Nr.</b><br/>" + str(self.n_reperto), styNormal)
        tipo_contenitore = Paragraph("<b>Behältertyp</b><br/>" + str(self.tipo_contenitore), styNormal)
        nr_cassa = Paragraph("<b>Behälter-Nr.</b><br/>" + str(self.nr_cassa), styNormal)
        luogo_conservazione = Paragraph("<b>Lagerort</b><br/>" + str(self.luogo_conservazione), styNormal)
        years = Paragraph("<b>Jahr</b><br/>" + str(self.years), styNormal)

        # Photo ID and Drawing ID with wordwrap
        photo_id_text = str(self.photo_id).replace('; ', '<br/>') if self.photo_id else ''
        drawing_id_text = str(self.drawing_id).replace('; ', '<br/>') if self.drawing_id else ''
        photo_id = Paragraph("<b>Foto-ID</b><br/>" + photo_id_text, styWrap)
        drawing_id = Paragraph("<b>Zeichnungs-ID</b><br/>" + drawing_id_text, styWrap)

        data = [
                numero_inventario,
                us,
                tipo_reperto,
                repertato,
                n_reperto,
                tipo_contenitore,
                nr_cassa,
                luogo_conservazione,
                years,
                photo_id,
                drawing_id
                ]

        return data
    
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles
   

class generate_reperti_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today
    
    def build_index_Foto(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path=lo_path_str
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(
            Paragraph("<b>ELENCO REPERTI</b><br/><b> Scavo: %s </b><br/>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns
        colWidths = [60, 80, 40, 60, 60, 60, 60, 50, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco Reperti thumbnail.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'it'))

        f.close()
    
    def build_index_Foto_en(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'en')

    def build_index_Foto_pl(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'pl')

    def build_index_Foto_ar(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'ar')

    def build_index_Foto_fr(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'fr')

    def build_index_Foto_es(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'es')

    def build_index_Foto_ca(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'ca')

    def build_index_Foto_ro(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'ro')

    def build_index_Foto_pt(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'pt')

    def build_index_Foto_el(self, records, sito):
        self._build_index_Foto_lang(records, sito, 'el')

    def _build_index_Foto_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path=lo_path_str
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        if is_arabic(lang):
            sito = _esc(sito)

        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(P(T['foto_title'] % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns
        colWidths = [60, 80, 40, 60, 60, 60, 60, 50, 80, 80]
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, T['file_foto'], dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, lang))

        f.close()
    
    
    def build_index_Foto_de(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = lo_path_str#'{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(
            Paragraph("<b>INVENTURLISTE gefertigter ARTIKEL</b><br/><b> Ausgrabungsstätte: %s </b><br/><b>  Datum: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns
        colWidths = [60, 80, 40, 60, 60, 60, 60, 50, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Liste der Artefakte thumbnail', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'de'))

        f.close()
    
    def build_index_Foto_2(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(
            Paragraph("<b>ELENCO INVENTARIO</b><br/><b> Scavo: %s </b><br/>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns (11 total)
        colWidths = [40, 35, 60, 35, 40, 50, 45, 70, 35, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco Inventario.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'it'))

        f.close()
    
    def build_index_Foto_2_en(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'en')

    def build_index_Foto_2_pl(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'pl')

    def build_index_Foto_2_ar(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'ar')

    def build_index_Foto_2_fr(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'fr')

    def build_index_Foto_2_es(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'es')

    def build_index_Foto_2_ca(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'ca')

    def build_index_Foto_2_ro(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'ro')

    def build_index_Foto_2_pt(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'pt')

    def build_index_Foto_2_el(self, records, sito):
        self._build_index_Foto_2_lang(records, sito, 'el')

    def _build_index_Foto_2_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path=lo_path_str
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"
        
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        if is_arabic(lang):
            sito = _esc(sito)

        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(P(T['foto2_title'] % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns (11 total)
        colWidths = [40, 35, 60, 35, 40, 50, 45, 70, 35, 80, 80]
        if is_arabic(lang):            # Arabic labels are wider; the first column on the right
            colWidths = [45, 50, 60, 45, 45, 55, 50, 70, 40, 70, 70]
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, T['file_foto2'], dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, lang))

        f.close()
    
    def build_index_Foto_2_de(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path=lo_path_str
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(
            Paragraph("<b>INVENTURLISTE</b><br/><b> Ausgrabungsstätte: %s </b><br/><b>  Datum: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        # Updated colWidths to include photo_id and drawing_id columns (11 total)
        colWidths = [40, 35, 60, 35, 40, 50, 45, 70, 35, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Inventurliste', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'de'))

        f.close()
    
    
    def build_Finds_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = single_Finds_pdf_sheet(records[i])
            sheet = single_finds_sheet.create_sheet()
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep,'Scheda Reperti.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, 'it'))
        f.close()
    def build_Finds_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = single_Finds_pdf_sheet(records[i])
            sheet = single_finds_sheet.create_sheet_de()
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Formular_Finds.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, 'de'))
        f.close()
    def build_Finds_sheets_en(self, records):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = single_Finds_pdf_sheet(records[i])
            sheet = single_finds_sheet.create_sheet_en()
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Finds_form.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, 'en'))
        f.close()

    def build_Finds_sheets_fr(self, records):
        self._build_Finds_sheets_lang(records, 'fr')

    def build_Finds_sheets_es(self, records):
        self._build_Finds_sheets_lang(records, 'es')

    def build_Finds_sheets_ca(self, records):
        self._build_Finds_sheets_lang(records, 'ca')

    def build_Finds_sheets_ro(self, records):
        self._build_Finds_sheets_lang(records, 'ro')

    def build_Finds_sheets_pt(self, records):
        self._build_Finds_sheets_lang(records, 'pt')

    def build_Finds_sheets_el(self, records):
        self._build_Finds_sheets_lang(records, 'el')

    def _build_Finds_sheets_lang(self, records, lang):
        """The finds sheets of fr, es, ca, ro, pt, el: their own labels."""
        elements = []
        for i in range(len(records)):
            sheet = single_Finds_pdf_sheet(records[i])._create_sheet_lang(lang)
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, FINDS_SHEET_FILES[lang])
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, lang))
        f.close()

    def build_Finds_sheets_ar(self, records):
        """Arabic version"""
        elements = []
        for i in range(len(records)):
            single_finds_sheet = single_Finds_pdf_sheet(records[i])
            sheet = single_finds_sheet.create_sheet_ar()
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Bitaqa_Mawad.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, 'ar'))
        f.close()

    def build_Finds_sheets_pl(self, records):
        """Polish version"""
        elements = []
        for i in range(len(records)):
            single_finds_sheet = single_Finds_pdf_sheet(records[i])
            sheet = single_finds_sheet.create_sheet_pl()
            if sheet is None:  # n_reperto 0: no RA sheet
                continue
            elements += [sheet, PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Karta_Zabytkow.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Findssheet, 'pl'))
        f.close()

    # Blank sheet to fill in by hand (15 Dec 2026): the sheet of the language
    # with no values, no picture, no date; the description takes most of the
    # free height, elements, measurements, technologies and bibliography the
    # rest, every other field at least one handwritten line.
    BLANK_FILES = {'it': 'Scheda Reperti.pdf', 'de': 'Formular_Finds.pdf', 'en': 'Finds_form.pdf',
                   'ar': 'Bitaqa_Mawad.pdf', 'pl': 'Karta_Zabytkow.pdf'}
    BLANK_GROW = dict(rows=(6, 8, 9, 10, 13), weights=(8, 1, 1, 1, 1.5))

    def build_Finds_sheets_blank(self, lang):
        """The finds sheet of ``lang`` with every field empty, filling the
        page; written as «<sheet>_<blank>.pdf». Returns the path."""
        from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, blank_record, take_rows, write_blank_pdf
        from .pdf_lang_builder import pdf_builder, pdf_lang
        lang = pdf_lang(lang)
        sheet = single_Finds_pdf_sheet(blank_record(30))
        sheet.blank = True
        sheet.datestrfdate = lambda: ''
        # without the empty band under the description (rows 7-9, 0 pt high:
        # it hid the line between description and dating)
        table = take_rows(pdf_builder(sheet, 'create_sheet', lang)(), list(range(7)) + list(range(10, 17)))
        name = self.BLANK_FILES.get(lang) or FINDS_SHEET_FILES.get(lang, 'Finds_form.pdf')
        page = FillFrame([table], [Grow(floor=HAND_LINE + 14.5, **self.BLANK_GROW)])
        return write_blank_pdf(self.PDF_path, name, lang, [page],
                               lang_canvas(NumberedCanvas_Findssheet, lang))

    def build_index_Finds(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>ELENCO MATERIALI</b><br/><b>Scavo: %s</b>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FINDS_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        # Updated colWidths to include n_reperto, photo_id and drawing_id columns (13 total)
        colWidths = [50, 70, 70, 70, 30, 30, 30, 30, 30, 40, 40, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Materiali.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'it'))

        f.close()
    def build_index_Finds_de(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>LISTE MATERIAL</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FINDS_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        # Updated colWidths to include n_reperto, photo_id and drawing_id columns (13 total)
        colWidths = [50, 70, 70, 70, 30, 30, 30, 30, 30, 40, 40, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Liste Material.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, 'de'))

        f.close()
    def build_index_Finds_en(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'en')

    def build_index_Finds_pl(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'pl')

    def build_index_Finds_ar(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'ar')

    def build_index_Finds_fr(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'fr')

    def build_index_Finds_es(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'es')

    def build_index_Finds_ca(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'ca')

    def build_index_Finds_ro(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'ro')

    def build_index_Finds_pt(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'pt')

    def build_index_Finds_el(self, records, sito):
        self._build_index_Finds_lang(records, sito, 'el')

    def _build_index_Finds_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        if is_arabic(lang):
            sito = _esc(sito)

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(P(T['list_title'] % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FINDS_index_pdf_sheet(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        # Updated colWidths to include n_reperto, photo_id and drawing_id columns (13 total)
        colWidths = [50, 70, 70, 70, 30, 30, 30, 30, 30, 40, 40, 80, 80]
        if is_arabic(lang) or lang == 'el':     # wider labels: wider short columns
            colWidths = [50, 70, 70, 70, 42, 42, 42, 42, 42, 46, 46, 70, 70]
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_list'])
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_FINDSindex, lang))

        f.close()   
    def build_index_Casse(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        # logo_2 = Image(logo_path2)
        # logo_2.drawHeight = 1.5 * inch * logo_2.drawHeight / logo_2.drawWidth
        # logo_2.drawWidth = 1.5 * inch
        # logo_2.hAlign = "CENTER"
        
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        #lst2=[]
        lst.append(logo)
        #lst2.append(logo_2)
        lst.append(
            Paragraph("<b>ELENCO CASSE</b><br/><b> Scavo: %s </b><br/>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = _BOXES_COL_WIDTHS_IT

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco Casse.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(41 * cm, 29 * cm), showBoundary=0, topMargin=15, bottomMargin=40,leftMargin=30, rightMargin=30)
        # doc.build(lst, canvasmaker=NumberedCanvas_Sindex)
        doc.build(lst)
        
        
        f.close()

        f.close()
    def build_index_Casse_de(self, records, sito):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()
        lst = [logo]
        lst.append(Paragraph("<b>KISTENLISTE</b><br/><b>Fundstelle: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = _BOXES_COL_WIDTHS

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        # table_data_formatted.setStyle(styles)

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'liste_box.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(41 * cm, 29 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        # doc.build(lst, canvasmaker=NumberedCanvas_Sindex)
        doc.build(lst)

        f.close()
    def build_index_Casse_en(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'en')

    def build_index_Casse_pl(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'pl')

    def build_index_Casse_ar(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'ar')

    def build_index_Casse_fr(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'fr')

    def build_index_Casse_es(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'es')

    def build_index_Casse_ca(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'ca')

    def build_index_Casse_ro(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'ro')

    def build_index_Casse_pt(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'pt')

    def build_index_Casse_el(self, records, sito):
        self._build_index_Casse_lang(records, sito, 'el')

    def _build_index_Casse_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = FINDS_LABELS[lang]
        P = paragraph_for(lang)
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()
        lst = [logo]
        lst.append(P(T['boxes_title'] % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        colWidths = _BOXES_COL_WIDTHS
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        # table_data_formatted.setStyle(styles)

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_boxes'])
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(41 * cm, 29 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        # doc.build(lst, canvasmaker=NumberedCanvas_Sindex)
        doc.build(lst)

        f.close()   
    # Box labels: one layout, strings per language (TR_LABEL); the file
    # name follows the language too (it/de/en kept as before).
    BOX_LABEL_FILES = {
        'it': 'Etichette Casse Materiali.pdf',
        'de': 'liste_box_material.pdf',
        'en': 'list_box_material.pdf',
        'fr': 'Etiquettes_caisses_mobilier.pdf',
        'es': 'Etiquetas_cajas_materiales.pdf',
        'ca': 'Etiquetes_caixes_materials.pdf',
        'ro': 'Etichete_cutii_materiale.pdf',
        'pt': 'Etiquetas_caixas_materiais.pdf',
        'el': 'Etiketes_kivotion_evrimaton.pdf',
        'pl': 'Etykiety_skrzynek_zabytkow.pdf',
        'ar': 'Mulsaqat_Sanadiq_al_Mawad.pdf',
    }

    def build_box_labels_Finds(self, records, sito, lang='it'):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = Box_labels_Finds_pdf_sheet(records[i], sito)
            elements.append(single_finds_sheet._render_label(lang=lang))
            elements.append(PageBreak())
        name = self.BOX_LABEL_FILES.get(label_lang(lang), self.BOX_LABEL_FILES['en'])
        filename = '{}{}{}'.format(self.PDF_path, os.sep, name)
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29.7 * cm), showBoundary=0.0, topMargin=20, bottomMargin=20,
                                leftMargin=20, rightMargin=20)
        doc.build(elements)
        f.close()

    def build_box_labels_Finds_de(self, records, sito):
        self.build_box_labels_Finds(records, sito, 'de')

    def build_box_labels_Finds_en(self, records, sito):
        self.build_box_labels_Finds(records, sito, 'en')

    def build_box_labels_Finds_ar(self, records, sito):
        self.build_box_labels_Finds(records, sito, 'ar')
