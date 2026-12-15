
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

import ast
import functools
from datetime import date
from xml.sax.saxutils import escape as _xml_escape

from .pdf_page_label import page_label, lang_canvas, label_font
from reportlab.lib import colors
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
from .pyarchinit_OS_utility import *
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT_BOLD


# Arabic sheet and list (15 Dec 2026): until 5.25.2 they printed the English
# labels, because ReportLab draws Arabic unshaped and left to right. With
# arabic_ready() the labels are Arabic, drawn through pdf_arabic.
AR_STRUCT = {
    'title': 'بطاقة البنية', 'list_title': 'قائمة البنى',
    'site': 'الموقع', 'code_nr': 'الرمز/الرقم', 'code': 'الرمز', 'nr': 'رقم البنية',
    'category': 'الفئة', 'typology': 'النمط', 'definition': 'التعريف',
    'description': 'الوصف', 'interpretation': 'التفسير',
    'periodization': 'التحقيب', 'initial': 'البداية', 'final': 'النهاية',
    'period': 'الفترة', 'phase': 'المرحلة',
    'period_start': 'الفترة الابتدائية', 'phase_start': 'المرحلة الابتدائية',
    'period_end': 'الفترة النهائية', 'phase_end': 'المرحلة النهائية',
    'extended_dating': 'التأريخ الموسّع', 'materials': 'المواد المستخدمة',
    'elements': 'العناصر الإنشائية', 'element_line': 'نوع العنصر: %s، الكمية: %s',
    'relations': 'علاقات البنية',
    'relation_line': 'نوع العلاقة: %s، الموقع: %s، الرمز: %s، الرقم: %s',
    'measurements': 'القياسات', 'measure_line': 'نوع القياس: %s = %s %s',
    'elevations': 'المناسيب', 'elev_min': 'أدنى منسوب', 'elev_max': 'أعلى منسوب',
    'site_date': 'الموقع: %s، التاريخ: %s',
}


def _ar_value(value):
    """'' for None / 'None', else the value as text."""
    return '' if value is None or str(value) == 'None' else str(value)


def _ar_cell(label, value, style, width):
    """Arabic cell: bold label, then the value wrapped at *width* points
    (each line of a multi-line value on its own)."""
    markup = '<b>%s</b>' % ar_text(label, width, style.fontSize, font=AR_FONT_BOLD)
    value = _ar_value(value)
    if value:
        markup += '<br/>' + '<br/>'.join(ar_text(line, width, style.fontSize)
                                         for line in value.split('\n'))
    return Paragraph(markup, style)


def _ar_list(data, label):
    """Lines of a [[...], ...] field formatted with *label* (a % template)."""
    try:
        rows = eval(data) if data and str(data) != 'None' else []
    except Exception:
        return ''
    lines = []
    for row in rows or []:
        try:
            lines.append(label(row))
        except Exception:
            pass
    return '\n'.join(lines)


# Sheet and list in Romanian, Portuguese and Greek (15 Dec 2026): until then
# these three languages got the English sheet and list. One label table per
# language drives the shared layout (the Polish one): create_sheet_labels,
# getTable_labels, _build_sheets_labels, _build_index_labels.
STRUCT_LABELS = {
    'ro': {
        'title': 'FIȘĂ STRUCTURĂ', 'list_title': 'LISTA STRUCTURILOR',
        'site': 'Sit', 'code_nr': 'Cod/Nr.', 'code': 'Cod', 'nr': 'Nr. structură',
        'category': 'Categorie', 'typology': 'Tipologie', 'definition': 'Definiție',
        'description': 'Descriere', 'interpretation': 'Interpretare',
        'periodization': 'PERIODIZARE', 'initial': 'INIȚIAL', 'final': 'FINAL',
        'period': 'Perioadă', 'phase': 'Fază',
        'period_start': 'Perioadă inițială', 'phase_start': 'Fază inițială',
        'period_end': 'Perioadă finală', 'phase_end': 'Fază finală',
        'extended_dating': 'Datare extinsă', 'extended_dating_head': 'DATARE EXTINSĂ',
        'materials': 'Materiale folosite',
        'elements': 'Elemente structurale', 'element_line': 'Tip element: %s, cantitate: %s',
        'relations': 'Relațiile structurii',
        'relation_line': 'Tip relație: %s, sit: %s, cod: %s, nr.: %s',
        'measurements': 'Dimensiuni', 'measure_line': 'Tip măsurătoare: %s = %s %s',
        'elevations': 'COTE', 'elev_min': 'Cotă min.', 'elev_max': 'Cotă max.',
        'site_date': 'Sit: %s, Data: %s',
        'sheet_file': 'Fisa_Structura.pdf', 'list_file': 'lista_structuri.pdf',
    },
    'pt': {
        'title': 'FICHA DE ESTRUTURA', 'list_title': 'LISTA DE ESTRUTURAS',
        'site': 'Sítio', 'code_nr': 'Sigla/N.º', 'code': 'Sigla', 'nr': 'N.º estrutura',
        'category': 'Categoria', 'typology': 'Tipologia', 'definition': 'Definição',
        'description': 'Descrição', 'interpretation': 'Interpretação',
        'periodization': 'PERIODIZAÇÃO', 'initial': 'INICIAL', 'final': 'FINAL',
        'period': 'Período', 'phase': 'Fase',
        'period_start': 'Período inicial', 'phase_start': 'Fase inicial',
        'period_end': 'Período final', 'phase_end': 'Fase final',
        'extended_dating': 'Datação alargada', 'extended_dating_head': 'DATAÇÃO ALARGADA',
        'materials': 'Materiais utilizados',
        'elements': 'Elementos estruturais', 'element_line': 'Tipo de elemento: %s, quantidade: %s',
        'relations': 'Relações da estrutura',
        'relation_line': 'Tipo de relação: %s, sítio: %s, sigla: %s, n.º: %s',
        'measurements': 'Medidas', 'measure_line': 'Tipo de medida: %s = %s %s',
        'elevations': 'COTAS', 'elev_min': 'Cota mín.', 'elev_max': 'Cota máx.',
        'site_date': 'Sítio: %s, Data: %s',
        'sheet_file': 'Ficha_Estrutura.pdf', 'list_file': 'lista_estruturas.pdf',
    },
    'el': {
        'title': 'ΔΕΛΤΙΟ ΔΟΜΗΣ', 'list_title': 'ΚΑΤΑΛΟΓΟΣ ΔΟΜΩΝ',
        'site': 'Θέση', 'code_nr': 'Κωδ./Αρ.', 'code': 'Κωδικός', 'nr': 'Αρ. δομής',
        'category': 'Κατηγορία', 'typology': 'Τυπολογία', 'definition': 'Ορισμός',
        'description': 'Περιγραφή', 'interpretation': 'Ερμηνεία',
        'periodization': 'ΠΕΡΙΟΔΟΛΟΓΗΣΗ', 'initial': 'ΑΡΧΙΚΗ', 'final': 'ΤΕΛΙΚΗ',
        'period': 'Περίοδος', 'phase': 'Φάση',
        'period_start': 'Αρχική περίοδος', 'phase_start': 'Αρχική φάση',
        'period_end': 'Τελική περίοδος', 'phase_end': 'Τελική φάση',
        'extended_dating': 'Εκτεταμένη χρονολόγηση', 'extended_dating_head': 'ΕΚΤΕΤΑΜΕΝΗ ΧΡΟΝΟΛΟΓΗΣΗ',
        'materials': 'Χρησιμοποιούμενα υλικά',
        'elements': 'Δομικά στοιχεία', 'element_line': 'Τύπος στοιχείου: %s, ποσότητα: %s',
        'relations': 'Σχέσεις δομής',
        'relation_line': 'Τύπος σχέσης: %s, θέση: %s, κωδ.: %s, αρ.: %s',
        'measurements': 'Διαστάσεις', 'measure_line': 'Τύπος μέτρησης: %s = %s %s',
        'elevations': 'ΥΨΟΜΕΤΡΑ', 'elev_min': 'Ελάχ. υψόμετρο', 'elev_max': 'Μέγ. υψόμετρο',
        'site_date': 'Θέση: %s, Ημερομηνία: %s',
        'sheet_file': 'Deltio_Domis.pdf', 'list_file': 'Katalogos_Domon.pdf',
    },
}


def _esc(value):
    """Record value as Paragraph text: '' when missing (None / 'None'),
    markup characters escaped."""
    return '' if value is None or str(value) == 'None' else _xml_escape(str(value))


def _escaped_values(method):
    """Run a sheet/list method of the older layouts with the record values
    ready for Paragraph markup: escaped, None / 'None' -> ''. The literal
    lists (materials, elements, relations, measures) stay valid literals:
    escape() leaves the quotes alone. (15 Dec 2026: values with & < > broke
    or vanished from these sheets.)"""
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        saved = dict(self.__dict__)
        for key, value in saved.items():
            if value is None or (isinstance(value, str) and value == 'None'):
                self.__dict__[key] = ''
            elif isinstance(value, str):
                self.__dict__[key] = _xml_escape(value)
        try:
            return method(self, *args, **kwargs)
        finally:
            self.__dict__.clear()
            self.__dict__.update(saved)
    return wrapper


def _lines(data, fmt, pick):
    """<br/>-joined lines of a [[...], ...] field, *pick* choosing the row items."""
    try:
        rows = ast.literal_eval(data) if data and str(data) != 'None' else []
    except (ValueError, SyntaxError):
        return ''
    out = []
    for row in rows or []:
        try:
            out.append(fmt % tuple(_esc(row[i]) for i in pick))
        except (IndexError, TypeError):
            pass
    return '<br/>'.join(out)


class NumberedCanvas_STRUTTURAindex(canvas.Canvas):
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
        lang = getattr(self, 'pdf_lang', None)    # the sheet's language (lang_canvas)
        lang = str(lang)[:2].lower() if lang else None
        self.setFont(label_font(lang, "Cambria"), 5)
        self.drawRightString(270 * mm, 10 * mm,
                             page_label(self._pageNumber, page_count, lang))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_STRUTTURAsheet(canvas.Canvas):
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
        lang = getattr(self, 'pdf_lang', None)    # the sheet's language (lang_canvas)
        lang = str(lang)[:2].lower() if lang else None
        self.setFont(label_font(lang, "Cambria"), 5)
        self.drawRightString(200 * mm, 20 * mm,
                             page_label(self._pageNumber, page_count, lang))  # scheda us verticale 200mm x 20 mm


class Struttura_index_pdf_sheet(object):
    def __init__(self, data):
        self.sigla_struttura = data[1]
        self.numero_struttura = data[2]
        self.categoria_struttura = data[3]
        self.tipologia_struttura = data[4]
        self.definizione_struttura = data[5]
        self.periodo_iniziale = data[8]
        self.fase_iniziale = data[9]
        self.periodo_finale = data[10]
        self.fase_finale = data[11]
        self.datazione_estesa = data[12]

    @_escaped_values
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        # self.unzip_rapporti_stratigrafici()

        sigla = Paragraph("<b>Sigla</b><br/>" + str(self.sigla_struttura), styNormal)

        nr_struttura = Paragraph("<b>N° struttura</b><br/>" + str(self.numero_struttura), styNormal)

        categoria_struttura = Paragraph("<b>Categoria</b><br/>" + str(self.categoria_struttura), styNormal)

        tipologia_struttura = Paragraph("<b>Tipologia</b><br/>" + str(self.tipologia_struttura), styNormal)

        definizione_struttura = Paragraph("<b>Definizione</b><br/>" + str(self.definizione_struttura), styNormal)

        periodo_iniziale = Paragraph("<b>Periodo iniziale</b><br/>" + str(self.periodo_iniziale), styNormal)

        fase_iniziale = Paragraph("<b>Fase iniziale</b><br/>" + str(self.fase_iniziale), styNormal)

        periodo_finale = Paragraph("<b>Periodo finale</b><br/>" + str(self.periodo_finale), styNormal)

        fase_finale = Paragraph("<b>Fase finale</b><br/>" + str(self.fase_finale), styNormal)

        datazione_estesa = Paragraph("<b>Datazione estesa</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla,
                nr_struttura,
                categoria_struttura,
                tipologia_struttura,
                definizione_struttura,
                periodo_iniziale,
                fase_iniziale,
                periodo_finale,
                fase_finale,
                datazione_estesa
                ]

        return data
    
    @_escaped_values
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        sigla = Paragraph("<b>Code</b><br/>" + str(self.sigla_struttura), styNormal)

        nr_struttura = Paragraph("<b>N° Struktur</b><br/>" + str(self.numero_struttura), styNormal)

        categoria_struttura = Paragraph("<b>Kategorie</b><br/>" + str(self.categoria_struttura), styNormal)

        tipologia_struttura = Paragraph("<b>Typologie</b><br/>" + str(self.tipologia_struttura), styNormal)

        definizione_struttura = Paragraph("<b>Definition</b><br/>" + str(self.definizione_struttura), styNormal)

        periodo_iniziale = Paragraph("<b>Anfangszeitraum</b><br/>" + str(self.periodo_iniziale), styNormal)

        fase_iniziale = Paragraph("<b>Anfangsphase</b><br/>" + str(self.fase_iniziale), styNormal)

        periodo_finale = Paragraph("<b>Letzte zeitraum</b><br/>" + str(self.periodo_finale), styNormal)

        fase_finale = Paragraph("<b>Letzte phase</b><br/>" + str(self.fase_finale), styNormal)

        datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla,
                nr_struttura,
                categoria_struttura,
                tipologia_struttura,
                definizione_struttura,
                periodo_iniziale,
                fase_iniziale,
                periodo_finale,
                fase_finale,
                datazione_estesa
                ]

        return data
    @_escaped_values
    def getTable_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        sigla = Paragraph("<b>Code</b><br/>" + str(self.sigla_struttura), styNormal)

        nr_struttura = Paragraph("<b>Structure Nr.</b><br/>" + str(self.numero_struttura), styNormal)

        categoria_struttura = Paragraph("<b>Categories</b><br/>" + str(self.categoria_struttura), styNormal)

        tipologia_struttura = Paragraph("<b>Typology</b><br/>" + str(self.tipologia_struttura), styNormal)

        definizione_struttura = Paragraph("<b>Definition</b><br/>" + str(self.definizione_struttura), styNormal)

        periodo_iniziale = Paragraph("<b>Starting Period</b><br/>" + str(self.periodo_iniziale), styNormal)

        fase_iniziale = Paragraph("<b>Staring Phase</b><br/>" + str(self.fase_iniziale), styNormal)

        periodo_finale = Paragraph("<b>Final Period</b><br/>" + str(self.periodo_finale), styNormal)

        fase_finale = Paragraph("<b>Final Phase</b><br/>" + str(self.fase_finale), styNormal)

        datazione_estesa = Paragraph("<b>Litteral Datetion</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla,
                nr_struttura,
                categoria_struttura,
                tipologia_struttura,
                definizione_struttura,
                periodo_iniziale,
                fase_iniziale,
                periodo_finale,
                fase_finale,
                datazione_estesa
                ]

        return data

    @_escaped_values
    def getTable_fr(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        sigla = Paragraph("<b>Code</b><br/>" + str(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>N° structure</b><br/>" + str(self.numero_struttura), styNormal)
        categoria_struttura = Paragraph("<b>Catégorie</b><br/>" + str(self.categoria_struttura), styNormal)
        tipologia_struttura = Paragraph("<b>Typologie</b><br/>" + str(self.tipologia_struttura), styNormal)
        definizione_struttura = Paragraph("<b>Définition</b><br/>" + str(self.definizione_struttura), styNormal)
        periodo_iniziale = Paragraph("<b>Période initiale</b><br/>" + str(self.periodo_iniziale), styNormal)
        fase_iniziale = Paragraph("<b>Phase initiale</b><br/>" + str(self.fase_iniziale), styNormal)
        periodo_finale = Paragraph("<b>Période finale</b><br/>" + str(self.periodo_finale), styNormal)
        fase_finale = Paragraph("<b>Phase finale</b><br/>" + str(self.fase_finale), styNormal)
        datazione_estesa = Paragraph("<b>Datation étendue</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla, nr_struttura, categoria_struttura, tipologia_struttura, definizione_struttura,
                periodo_iniziale, fase_iniziale, periodo_finale, fase_finale, datazione_estesa]
        return data

    @_escaped_values
    def getTable_es(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        sigla = Paragraph("<b>Código</b><br/>" + str(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>N° estructura</b><br/>" + str(self.numero_struttura), styNormal)
        categoria_struttura = Paragraph("<b>Categoría</b><br/>" + str(self.categoria_struttura), styNormal)
        tipologia_struttura = Paragraph("<b>Tipología</b><br/>" + str(self.tipologia_struttura), styNormal)
        definizione_struttura = Paragraph("<b>Definición</b><br/>" + str(self.definizione_struttura), styNormal)
        periodo_iniziale = Paragraph("<b>Período inicial</b><br/>" + str(self.periodo_iniziale), styNormal)
        fase_iniziale = Paragraph("<b>Fase inicial</b><br/>" + str(self.fase_iniziale), styNormal)
        periodo_finale = Paragraph("<b>Período final</b><br/>" + str(self.periodo_finale), styNormal)
        fase_finale = Paragraph("<b>Fase final</b><br/>" + str(self.fase_finale), styNormal)
        datazione_estesa = Paragraph("<b>Datación extendida</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla, nr_struttura, categoria_struttura, tipologia_struttura, definizione_struttura,
                periodo_iniziale, fase_iniziale, periodo_finale, fase_finale, datazione_estesa]
        return data

    def getTable_ar(self):
        """Arabic list row, right to left (English when Arabic cannot be drawn)."""
        if not arabic_ready():
            return self._getTable_ar_english()
        styleSheet = getSampleStyleSheet()
        sty = ar_style(styleSheet['Normal'])
        sty.fontSize = 7
        L = AR_STRUCT
        widths = (60, 60, 80, 80, 80, 50, 50, 50, 50, 100)      # as the other lists
        cells = [('code', self.sigla_struttura), ('nr', self.numero_struttura),
                 ('category', self.categoria_struttura), ('typology', self.tipologia_struttura),
                 ('definition', self.definizione_struttura), ('period_start', self.periodo_iniziale),
                 ('phase_start', self.fase_iniziale), ('period_end', self.periodo_finale),
                 ('phase_end', self.fase_finale), ('extended_dating', self.datazione_estesa)]
        row = [_ar_cell(L[key], value, sty, w - 12) for (key, value), w in zip(cells, widths)]
        return row[::-1]

    @_escaped_values
    def _getTable_ar_english(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        sigla = Paragraph("<b>Code</b><br/>" + str(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>Structure Nr.</b><br/>" + str(self.numero_struttura), styNormal)
        categoria_struttura = Paragraph("<b>Category</b><br/>" + str(self.categoria_struttura), styNormal)
        tipologia_struttura = Paragraph("<b>Typology</b><br/>" + str(self.tipologia_struttura), styNormal)
        definizione_struttura = Paragraph("<b>Definition</b><br/>" + str(self.definizione_struttura), styNormal)
        periodo_iniziale = Paragraph("<b>Starting Period</b><br/>" + str(self.periodo_iniziale), styNormal)
        fase_iniziale = Paragraph("<b>Starting Phase</b><br/>" + str(self.fase_iniziale), styNormal)
        periodo_finale = Paragraph("<b>Final Period</b><br/>" + str(self.periodo_finale), styNormal)
        fase_finale = Paragraph("<b>Final Phase</b><br/>" + str(self.fase_finale), styNormal)
        datazione_estesa = Paragraph("<b>Extended Dating</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla, nr_struttura, categoria_struttura, tipologia_struttura, definizione_struttura,
                periodo_iniziale, fase_iniziale, periodo_finale, fase_finale, datazione_estesa]
        return data

    @_escaped_values
    def getTable_ca(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        sigla = Paragraph("<b>Codi</b><br/>" + str(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>N° estructura</b><br/>" + str(self.numero_struttura), styNormal)
        categoria_struttura = Paragraph("<b>Categoria</b><br/>" + str(self.categoria_struttura), styNormal)
        tipologia_struttura = Paragraph("<b>Tipologia</b><br/>" + str(self.tipologia_struttura), styNormal)
        definizione_struttura = Paragraph("<b>Definició</b><br/>" + str(self.definizione_struttura), styNormal)
        periodo_iniziale = Paragraph("<b>Període inicial</b><br/>" + str(self.periodo_iniziale), styNormal)
        fase_iniziale = Paragraph("<b>Fase inicial</b><br/>" + str(self.fase_iniziale), styNormal)
        periodo_finale = Paragraph("<b>Període final</b><br/>" + str(self.periodo_finale), styNormal)
        fase_finale = Paragraph("<b>Fase final</b><br/>" + str(self.fase_finale), styNormal)
        datazione_estesa = Paragraph("<b>Datació estesa</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla, nr_struttura, categoria_struttura, tipologia_struttura, definizione_struttura,
                periodo_iniziale, fase_iniziale, periodo_finale, fase_finale, datazione_estesa]
        return data

    @_escaped_values
    def getTable_pl(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        sigla = Paragraph("<b>Kod</b><br/>" + str(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>Nr struktury</b><br/>" + str(self.numero_struttura), styNormal)
        categoria_struttura = Paragraph("<b>Kategoria</b><br/>" + str(self.categoria_struttura), styNormal)
        tipologia_struttura = Paragraph("<b>Typologia</b><br/>" + str(self.tipologia_struttura), styNormal)
        definizione_struttura = Paragraph("<b>Definicja</b><br/>" + str(self.definizione_struttura), styNormal)
        periodo_iniziale = Paragraph("<b>Okres początkowy</b><br/>" + str(self.periodo_iniziale), styNormal)
        fase_iniziale = Paragraph("<b>Faza początkowa</b><br/>" + str(self.fase_iniziale), styNormal)
        periodo_finale = Paragraph("<b>Okres końcowy</b><br/>" + str(self.periodo_finale), styNormal)
        fase_finale = Paragraph("<b>Faza końcowa</b><br/>" + str(self.fase_finale), styNormal)
        datazione_estesa = Paragraph("<b>Datowanie rozszerzone</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [sigla, nr_struttura, categoria_struttura, tipologia_struttura, definizione_struttura,
                periodo_iniziale, fase_iniziale, periodo_finale, fase_finale, datazione_estesa]
        return data

    def getTable_labels(self, L):
        """Row of the structure list with the labels of *L* (STRUCT_LABELS)."""
        styNormal = ParagraphStyle('struct_list_labels', parent=getSampleStyleSheet()['Normal'],
                                   spaceBefore=20, spaceAfter=20, alignment=0, fontSize=7,
                                   fontName='Cambria')

        def cell(key, value):
            return Paragraph("<b>%s</b><br/>%s" % (L[key], _esc(value)), styNormal)

        return [cell('code', self.sigla_struttura), cell('nr', self.numero_struttura),
                cell('category', self.categoria_struttura), cell('typology', self.tipologia_struttura),
                cell('definition', self.definizione_struttura),
                cell('period_start', self.periodo_iniziale), cell('phase_start', self.fase_iniziale),
                cell('period_end', self.periodo_finale), cell('phase_end', self.fase_finale),
                cell('extended_dating', self.datazione_estesa)]

    def getTable_ro(self):
        return self.getTable_labels(STRUCT_LABELS['ro'])

    def getTable_pt(self):
        return self.getTable_labels(STRUCT_LABELS['pt'])

    def getTable_el(self):
        return self.getTable_labels(STRUCT_LABELS['el'])

    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class single_Struttura_pdf_sheet(object):
    # rapporti stratigrafici

    materiali_print = ''
    elementi_strutturali_print = ''
    rapporti_struttura_print = ''
    misure_struttura_print = ''

    def __init__(self, data):
        self.sito = data[0]
        self.sigla_struttura = data[1]
        self.numero_struttura = data[2]
        self.categoria_struttura = data[3]
        self.tipologia_struttura = data[4]
        self.definizione_struttura = data[5]
        self.descrizione = data[6]
        self.interpretazione = data[7]
        self.periodo_iniziale = data[8]
        self.fase_iniziale = data[9]
        self.periodo_finale = data[10]
        self.fase_finale = data[11]
        self.datazione_estesa = data[12]
        self.materiali_impiegati = data[13]
        self.elementi_strutturali = data[14]
        self.rapporti_struttura = data[15]
        self.misure_struttura = data[16]
        self.quota_min = data[17]
        self.quota_max = data[18]

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    @_escaped_values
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
        intestazione = Paragraph("<b>SCHEDA STRUTTURA<br/></b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)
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

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Sito</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph(
            "<b>Sigla/N.</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Categoria</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Tipologia</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definizione</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Descrizione</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretazione</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

            # 4 row
        periodizzazione = Paragraph("<b>PERIODIZZAZIONE</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>INIZIALE</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Periodo</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Periodo</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Fase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINALE</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Periodo</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Periodo</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Fase</b><br/>" + self.fase_finale, styNormal)

            # 6 row
        datazione_estesa = Paragraph("<b>DATAZIONE ESTESA</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass

        materiali_impiegati = Paragraph("<b>Materiali impiegati</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Tipologia elemento: %s, quantità: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Tipologia elemento: %s, quantità: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass

        elementi_strutturali = Paragraph("<b>Elementi strutturali</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Tipo rapporto: %s, sito: %s, sigla: %s, n.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Tipo rapporto: %s, sito: %s, sigla: %s, n.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass

        rapporti_struttura = Paragraph("<b>Rapporti struttura</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Tipo di misura: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Tipo di misura: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass

        misure_struttura = Paragraph("<b>Misurazioni</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>QUOTE</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Quota min</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Quota max</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],  # 1 row ok
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],  # 2 row ok
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],  # 3 row ok
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],  # 4 row
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            # 5 row
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],  # 19 row ok
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']  # 20 row ok
        ]

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # dati identificativi
            ('SPAN', (8, 1), (9, 1)),  # dati identificativi

            # 2 row
            ('SPAN', (0, 2), (3, 2)),  # Definizione - interpretazone
            ('SPAN', (4, 2), (7, 2)),  # definizione - intepretazione
            ('SPAN', (8, 2), (9, 2)),  # definizione - intepretazione

            # 3 row
            ('SPAN', (0, 3), (4, 3)),  # conservazione - consistenza - colore
            ('SPAN', (5, 3), (9, 3)),  # conservazione - consistenza - colore

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # inclusi - campioni - formazione

            # 5 row
            ('SPAN', (0, 5), (1, 5)),  # iniziale
            ('SPAN', (2, 5), (3, 5)),  # periodo inizlae
            ('SPAN', (5, 5), (6, 5)),  # fase iniziale
            ('SPAN', (7, 5), (8, 5)),  # finale
            ('VALIGN', (0, 5), (0, 5), 'TOP'),
            ('VALIGN', (5, 5), (5, 5), 'TOP'),

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # Attivita - Struttura - Quota min - Quota max

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # Attivita - Struttura - Quota min - Quota max

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # Attivita - Struttura - Quota min - Quota max

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 11), (9, 11)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 12), (3, 12)),  # conservazione - consistenza - colore
            ('SPAN', (4, 12), (9, 12)),  # conservazione - consistenza - colore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t

    @_escaped_values
    def create_sheet_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT

        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified

        # format labels

        # 0 row
        intestazione = Paragraph("<b>FORMULA STRUKTUR<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)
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

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Ausgrabungsstätte</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph(
            "<b>Code/Nr.</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Categorie</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Typologie</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definition</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Beschreibung</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Deutung</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

            # 4 row
        periodizzazione = Paragraph("<b>PERIODISIERUNG</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>BEGINNEND</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Zeitraum</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Zeitraum</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Phase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>ENDE</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Zeitraum</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Zeitraum</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Phase</b><br/>" + self.fase_finale, styNormal)

            # 6 row
        datazione_estesa = Paragraph("<b>ERWEITERTE DATIERUNG</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass

        materiali_impiegati = Paragraph("<b>Verwendete Materialien</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("<br/>Funktionsart: %s, Menge: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Funktionsart: %s, Menge: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass

        elementi_strutturali = Paragraph("<b>Strukturelle Eigenschaften</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("<br/>Relatie type: %s, Ausgrabungsstätte: %s, code: %s, nr.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Relatie type: %s, Ausgrabungsstätte: %s, code: %s, nr.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass

        rapporti_struttura = Paragraph("<b>Relatie struktur</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("<br/>Messart: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Messart: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass

        misure_struttura = Paragraph("<b>Messungen</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>HÖHE</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Höhe min</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Höhe max</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],  # 1 row ok
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],  # 2 row ok
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],  # 3 row ok
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],  # 4 row
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            # 5 row
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],  # 19 row ok
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']  # 20 row ok
        ]

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # dati identificativi
            ('SPAN', (8, 1), (9, 1)),  # dati identificativi

            # 2 row
            ('SPAN', (0, 2), (3, 2)),  # Definizione - interpretazone
            ('SPAN', (4, 2), (7, 2)),  # definizione - intepretazione
            ('SPAN', (8, 2), (9, 2)),  # definizione - intepretazione

            # 3 row
            ('SPAN', (0, 3), (4, 3)),  # conservazione - consistenza - colore
            ('SPAN', (5, 3), (9, 3)),  # conservazione - consistenza - colore

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # inclusi - campioni - formazione

            # 5 row
            ('SPAN', (0, 5), (1, 5)),  # iniziale
            ('SPAN', (2, 5), (3, 5)),  # periodo inizlae
            ('SPAN', (5, 5), (6, 5)),  # fase iniziale
            ('SPAN', (7, 5), (8, 5)),  # finale
            ('VALIGN', (0, 5), (0, 5), 'TOP'),
            ('VALIGN', (5, 5), (5, 5), 'TOP'),

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # Attivita - Struttura - Quota min - Quota max

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # Attivita - Struttura - Quota min - Quota max

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # Attivita - Struttura - Quota min - Quota max

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 11), (9, 11)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 12), (3, 12)),  # conservazione - consistenza - colore
            ('SPAN', (4, 12), (9, 12)),  # conservazione - consistenza - colore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
    @_escaped_values
    def create_sheet_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT

        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified

        # format labels

        # 0 row
        intestazione = Paragraph("<b>STRUCTURE FORM<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)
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

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Site</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph(
            "<b>Code/Nr.</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Categories</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Typology</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definition</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Description</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretation</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

            # 4 row
        periodizzazione = Paragraph("<b>PERIODIZATION</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>STARTING</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Period</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Period</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Phase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINAL</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Period</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Period</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Phase</b><br/>" + self.fase_finale, styNormal)

            # 6 row
        datazione_estesa = Paragraph("<b>LETTERAL DATETION</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass

        materiali_impiegati = Paragraph("<b>Used material</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("<br/>Element typology: %s, Quantity: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Element typology: %s, Quantity: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass

        elementi_strutturali = Paragraph("<b>Structural elements</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("<br/>Relation type: %s, site: %s, code: %s, nr.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Relation type: %s, site: %s, code: %s, nr.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass

        rapporti_struttura = Paragraph("<b>Structure Relationship</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("<br/>Measure type: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Measure type: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass

        misure_struttura = Paragraph("<b>Measurement</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>ELEVATION</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Elev. min</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Elev. max</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],  # 1 row ok
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],  # 2 row ok
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],  # 3 row ok
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],  # 4 row
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            # 5 row
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],  # 19 row ok
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']  # 20 row ok
        ]

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # dati identificativi
            ('SPAN', (8, 1), (9, 1)),  # dati identificativi

            # 2 row
            ('SPAN', (0, 2), (3, 2)),  # Definizione - interpretazone
            ('SPAN', (4, 2), (7, 2)),  # definizione - intepretazione
            ('SPAN', (8, 2), (9, 2)),  # definizione - intepretazione

            # 3 row
            ('SPAN', (0, 3), (4, 3)),  # conservazione - consistenza - colore
            ('SPAN', (5, 3), (9, 3)),  # conservazione - consistenza - colore

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # inclusi - campioni - formazione

            # 5 row
            ('SPAN', (0, 5), (1, 5)),  # iniziale
            ('SPAN', (2, 5), (3, 5)),  # periodo inizlae
            ('SPAN', (5, 5), (6, 5)),  # fase iniziale
            ('SPAN', (7, 5), (8, 5)),  # finale
            ('VALIGN', (0, 5), (0, 5), 'TOP'),
            ('VALIGN', (5, 5), (5, 5), 'TOP'),

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # Attivita - Struttura - Quota min - Quota max

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # Attivita - Struttura - Quota min - Quota max

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # Attivita - Struttura - Quota min - Quota max

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 11), (9, 11)),  # Attivita - Struttura - Quota min - Quota max

            # 10 row
            ('SPAN', (0, 12), (3, 12)),  # conservazione - consistenza - colore
            ('SPAN', (4, 12), (9, 12)),  # conservazione - consistenza - colore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t

    @_escaped_values
    def create_sheet_fr(self):
        """French version of Struttura sheet"""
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

        # 0 row
        intestazione = Paragraph("<b>FICHE STRUCTURE<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Site</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph("<b>Code/N°</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Catégorie</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Typologie</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Définition</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Description</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interprétation</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

        # 4 row
        periodizzazione = Paragraph("<b>PÉRIODISATION</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>INITIALE</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Période</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Période</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Phase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINALE</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Période</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Période</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Phase</b><br/>" + self.fase_finale, styNormal)

        # 6 row
        datazione_estesa = Paragraph("<b>DATATION ÉTENDUE</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass
        materiali_impiegati = Paragraph("<b>Matériaux utilisés</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Type d'élément: %s, quantité: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Type d'élément: %s, quantité: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
        elementi_strutturali = Paragraph("<b>Éléments structurels</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Type de rapport: %s, site: %s, code: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Type de rapport: %s, site: %s, code: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
        rapporti_struttura = Paragraph("<b>Rapports structure</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Type de mesure: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Type de mesure: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
        misure_struttura = Paragraph("<b>Mesures</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>ALTITUDES</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Alt. min</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Alt. max</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)
        return t

    @_escaped_values
    def create_sheet_es(self):
        """Spanish version of Struttura sheet"""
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

        # 0 row
        intestazione = Paragraph("<b>FICHA ESTRUCTURA<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Sitio</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph("<b>Código/N°</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Categoría</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Tipología</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definición</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Descripción</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretación</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

        # 4 row
        periodizzazione = Paragraph("<b>PERIODIZACIÓN</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>INICIAL</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Período</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Período</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Fase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINAL</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Período</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Período</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Fase</b><br/>" + self.fase_finale, styNormal)

        # 6 row
        datazione_estesa = Paragraph("<b>DATACIÓN EXTENDIDA</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass
        materiali_impiegati = Paragraph("<b>Materiales utilizados</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Tipo de elemento: %s, cantidad: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Tipo de elemento: %s, cantidad: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
        elementi_strutturali = Paragraph("<b>Elementos estructurales</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Tipo de relación: %s, sitio: %s, código: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Tipo de relación: %s, sitio: %s, código: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
        rapporti_struttura = Paragraph("<b>Relaciones estructura</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Tipo de medida: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Tipo de medida: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
        misure_struttura = Paragraph("<b>Mediciones</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>COTAS</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Cota mín</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Cota máx</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)
        return t

    def create_sheet_ar(self):
        """Arabic structure sheet: same grid as the others, Arabic labels,
        text right-aligned and shaped (English when Arabic cannot be drawn)."""
        if not arabic_ready():
            return self._create_sheet_ar_english()
        L = AR_STRUCT
        styleSheet = getSampleStyleSheet()
        styNormal = ar_style(styleSheet['Normal'])
        styNormal.fontSize = 7
        styNormal.leading = 9
        styDescrizione = ar_style(styleSheet['Normal'], name='Normal_ar_desc')
        styDescrizione.fontSize = 7
        styDescrizione.leading = 9
        styHead = ar_style(styleSheet['Normal'], name='Normal_ar_head', align_right=False)
        styHead.fontSize = 9
        styHead.leading = 12
        styHead.alignment = 1

        def cell(label, value, span, style=styNormal):
            return _ar_cell(label, value, style, span * 50 - 12)     # colWidths=50, padding 6+6

        intestazione = Paragraph(ar_markup('<b>%s</b>' % L['title']) + '<br/><b>%s</b>' % self.datestrfdate(),
                                 styHead)
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        if not bool(lo_path_str):
            logo_path = '{}{}{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder', os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        code = '%s%s' % (_ar_value(self.sigla_struttura), _ar_value(self.numero_struttura))
        sito = cell(L['site'], self.sito, 8)
        sigla_struttura = cell(L['code_nr'], code, 2)
        categoria = cell(L['category'], self.categoria_struttura, 4)
        tipologia = cell(L['typology'], self.tipologia_struttura, 4)
        definizione = cell(L['definition'], self.definizione_struttura, 2)
        descrizione = cell(L['description'], self.descrizione, 5, styDescrizione)
        interpretazione = cell(L['interpretation'], self.interpretazione, 5, styDescrizione)
        periodizzazione = cell(L['periodization'], '', 10)
        iniziale = cell(L['initial'], '', 2)
        periodo_iniziale = cell(L['period'], self.periodo_iniziale, 2)
        fase_iniziale = cell(L['phase'], self.fase_iniziale, 1)
        finale = cell(L['final'], '', 2)
        periodo_finale = cell(L['period'], self.periodo_finale, 2)
        fase_finale = cell(L['phase'], self.fase_finale, 1)
        datazione_estesa = cell(L['extended_dating'], self.datazione_estesa, 10)
        materiali_impiegati = cell(L['materials'], _ar_list(self.materiali_impiegati, lambda i: str(i[0])), 10)
        elementi_strutturali = cell(L['elements'], _ar_list(
            self.elementi_strutturali, lambda i: L['element_line'] % (i[0], i[1])), 10)
        rapporti_struttura = cell(L['relations'], _ar_list(
            self.rapporti_struttura, lambda i: L['relation_line'] % (i[0], i[1], i[2], i[3])), 10)
        misure_struttura = cell(L['measurements'], _ar_list(
            self.misure_struttura, lambda i: L['measure_line'] % (i[0], i[2], i[1])), 10)
        quote_struttura = cell(L['elevations'], '', 10)
        quota_min = cell(L['elev_min'], self.quota_min, 4)
        quota_max = cell(L['elev_max'], self.quota_max, 6)

        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('VALIGN', (0, 0), (6, 0), 'MIDDLE'),
        ]
        return Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

    @_escaped_values
    def _create_sheet_ar_english(self):
        """Arabic UI without Arabic support: the sheet with English labels."""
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

        # 0 row
        intestazione = Paragraph("<b>STRUCTURE FORM<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Site</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph("<b>Code/Nr.</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Category</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Typology</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definition</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Description</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretation</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

        # 4 row
        periodizzazione = Paragraph("<b>PERIODIZATION</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>STARTING</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Period</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Period</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Phase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINAL</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Period</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Period</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Phase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Phase</b><br/>" + self.fase_finale, styNormal)

        # 6 row
        datazione_estesa = Paragraph("<b>EXTENDED DATING</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass
        materiali_impiegati = Paragraph("<b>Used materials</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Element type: %s, quantity: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Element type: %s, quantity: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
        elementi_strutturali = Paragraph("<b>Structural elements</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Relation type: %s, site: %s, code: %s, nr.: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Relation type: %s, site: %s, code: %s, nr.: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
        rapporti_struttura = Paragraph("<b>Structure relationships</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Measure type: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Measure type: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
        misure_struttura = Paragraph("<b>Measurements</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>ELEVATIONS</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Elev. min</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Elev. max</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)
        return t

    @_escaped_values
    def create_sheet_ca(self):
        """Catalan version of Struttura sheet"""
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

        # 0 row
        intestazione = Paragraph("<b>FITXA ESTRUCTURA<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Jaciment</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph("<b>Codi/N°</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Categoria</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Tipologia</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definició</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Descripció</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretació</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

        # 4 row
        periodizzazione = Paragraph("<b>PERIODITZACIÓ</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>INICIAL</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Període</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Període</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Fase</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>FINAL</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Període</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Període</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Fase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Fase</b><br/>" + self.fase_finale, styNormal)

        # 6 row
        datazione_estesa = Paragraph("<b>DATACIÓ ESTESA</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass
        materiali_impiegati = Paragraph("<b>Materials emprats</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Tipus d'element: %s, quantitat: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Tipus d'element: %s, quantitat: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
        elementi_strutturali = Paragraph("<b>Elements estructurals</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Tipus de relació: %s, jaciment: %s, codi: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Tipus de relació: %s, jaciment: %s, codi: %s, n°: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
        rapporti_struttura = Paragraph("<b>Relacions estructura</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Tipus de mesura: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Tipus de mesura: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
        misure_struttura = Paragraph("<b>Mesures</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>COTES</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Cota mín</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Cota màx</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)
        return t

    @_escaped_values
    def create_sheet_pl(self):
        """Polish version of Struttura sheet"""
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

        # 0 row
        intestazione = Paragraph("<b>KARTA STRUKTURY<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Stanowisko</b><br/>" + str(self.sito), styNormal)
        sigla_struttura = Paragraph("<b>Kod/Nr</b><br/> %s%s" % (str(self.sigla_struttura), str(self.numero_struttura)), styNormal)

        # 2 row
        categoria = Paragraph("<b>Kategoria</b><br/>" + self.categoria_struttura, styNormal)
        tipologia = Paragraph("<b>Typologia</b><br/>" + self.tipologia_struttura, styNormal)
        definizione = Paragraph("<b>Definicja</b><br/>" + self.definizione_struttura, styNormal)

        # 3 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Opis</b><br/>" + str(self.descrizione), styDescrizione)
        except:
            pass

        interpretazione = ''
        try:
            interpretazione = Paragraph("<b>Interpretacja</b><br/>" + str(self.interpretazione), styDescrizione)
        except:
            pass

        # 4 row
        periodizzazione = Paragraph("<b>PERIODYZACJA</b><br/>", styNormal)

        # 5 row
        iniziale = Paragraph("<b>POCZĄTEK</b>", styNormal)
        if self.periodo_iniziale == "None":
            periodo_iniziale = Paragraph("<b>Okres</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Okres</b><br/>" + self.periodo_iniziale, styNormal)
        if self.fase_iniziale == "None":
            fase_iniziale = Paragraph("<b>Faza</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Faza</b><br/>" + self.fase_iniziale, styNormal)

        finale = Paragraph("<b>KONIEC</b>", styNormal)

        if self.periodo_finale == "None":
            periodo_finale = Paragraph("<b>Okres</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Okres</b><br/>" + self.periodo_finale, styNormal)
        if self.fase_finale == "None":
            fase_finale = Paragraph("<b>Faza</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Faza</b><br/>" + self.fase_finale, styNormal)

        # 6 row
        datazione_estesa = Paragraph("<b>DATOWANIE ROZSZERZONE</b><br/>" + self.datazione_estesa, styNormal)

        # 7 row
        materiali_impiegati = ''
        if self.materiali_impiegati and eval(self.materiali_impiegati):
            for i in (eval(self.materiali_impiegati) if self.materiali_impiegati else []):
                if materiali_impiegati == '':
                    try:
                        materiali_impiegati += ("%s") % (str(i[0]))
                    except:
                        pass
                else:
                    try:
                        materiali_impiegati += (", %s") % (str(i[0]))
                    except:
                        pass
        materiali_impiegati = Paragraph("<b>Użyte materiały</b><br/>" + materiali_impiegati, styNormal)

        # 8 row
        elementi_strutturali = ''
        if self.elementi_strutturali and eval(self.elementi_strutturali):
            for i in (eval(self.elementi_strutturali) if self.elementi_strutturali else []):
                if elementi_strutturali == '':
                    try:
                        elementi_strutturali += ("Rodzaj elementu: %s, ilość: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        elementi_strutturali += ("<br/>Rodzaj elementu: %s, ilość: %s") % (str(i[0]), str(i[1]))
                    except:
                        pass
        elementi_strutturali = Paragraph("<b>Elementy konstrukcyjne</b><br/>" + elementi_strutturali, styNormal)

        # 9 row
        rapporti_struttura = ''
        if self.rapporti_struttura and eval(self.rapporti_struttura):
            for i in (eval(self.rapporti_struttura) if self.rapporti_struttura else []):
                if rapporti_struttura == '':
                    try:
                        rapporti_struttura += ("Rodzaj relacji: %s, stanowisko: %s, kod: %s, nr: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
                else:
                    try:
                        rapporti_struttura += ("<br/>Rodzaj relacji: %s, stanowisko: %s, kod: %s, nr: %s") % (str(i[0]), str(i[1]), str(i[2]), str(i[3]))
                    except:
                        pass
        rapporti_struttura = Paragraph("<b>Relacje struktury</b><br/>" + rapporti_struttura, styNormal)

        # 10 row
        misure_struttura = ''
        if self.misure_struttura and eval(self.misure_struttura):
            for i in (eval(self.misure_struttura) if self.misure_struttura else []):
                if misure_struttura == '':
                    try:
                        misure_struttura += ("Rodzaj pomiaru: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
                else:
                    try:
                        misure_struttura += ("<br/>Rodzaj pomiaru: %s = %s %s") % (str(i[0]), str(i[2]), str(i[1]))
                    except:
                        pass
        misure_struttura = Paragraph("<b>Wymiary</b><br/>" + misure_struttura, styNormal)

        # 19 row
        quote_struttura = Paragraph("<b>RZĘDNE</b><br/>", styNormal)

        # 20 row
        quota_min = Paragraph("<b>Rzędna min.</b><br/>" + str(self.quota_min), styNormal)
        quota_max = Paragraph("<b>Rzędna maks.</b><br/>" + str(self.quota_max), styNormal)

        # schema
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)
        return t


    def create_sheet_labels(self, L):
        """The structure sheet (Polish layout) with the labels of *L*
        (STRUCT_LABELS); record values escaped."""
        base = getSampleStyleSheet()['Normal']
        styNormal = ParagraphStyle('struct_sheet_labels', parent=base, spaceBefore=20, spaceAfter=20,
                                   alignment=0, fontSize=7, fontName='Cambria')
        styDescrizione = ParagraphStyle('struct_sheet_labels_desc', parent=styNormal, alignment=4)

        def cell(label, value='', style=styNormal):
            return Paragraph("<b>%s</b><br/>%s" % (label, value), style)

        # 0 row
        intestazione = Paragraph("<b>%s<br/>%s</b>" % (L['title'], self.datestrfdate()), styNormal)
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        if not bool(lo_path_str):
            logo_path = '{}{}{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder', os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        sito = cell(L['site'], _esc(self.sito))
        sigla_struttura = cell(L['code_nr'], " %s%s" % (_esc(self.sigla_struttura), _esc(self.numero_struttura)))
        categoria = cell(L['category'], _esc(self.categoria_struttura))
        tipologia = cell(L['typology'], _esc(self.tipologia_struttura))
        definizione = cell(L['definition'], _esc(self.definizione_struttura))
        descrizione = cell(L['description'], _esc(self.descrizione), styDescrizione)
        interpretazione = cell(L['interpretation'], _esc(self.interpretazione), styDescrizione)

        periodizzazione = cell(L['periodization'])
        iniziale = Paragraph("<b>%s</b>" % L['initial'], styNormal)
        periodo_iniziale = cell(L['period'], _esc(self.periodo_iniziale))
        fase_iniziale = cell(L['phase'], _esc(self.fase_iniziale))
        finale = Paragraph("<b>%s</b>" % L['final'], styNormal)
        periodo_finale = cell(L['period'], _esc(self.periodo_finale))
        fase_finale = cell(L['phase'], _esc(self.fase_finale))
        datazione_estesa = cell(L['extended_dating_head'], _esc(self.datazione_estesa))

        materiali_impiegati = cell(L['materials'], _lines(self.materiali_impiegati, '%s', (0,)).replace('<br/>', ', '))
        elementi_strutturali = cell(L['elements'], _lines(self.elementi_strutturali, L['element_line'], (0, 1)))
        rapporti_struttura = cell(L['relations'], _lines(self.rapporti_struttura, L['relation_line'], (0, 1, 2, 3)))
        misure_struttura = cell(L['measurements'], _lines(self.misure_struttura, L['measure_line'], (0, 2, 1)))

        quote_struttura = cell(L['elevations'])
        quota_min = cell(L['elev_min'], _esc(self.quota_min))
        quota_max = cell(L['elev_max'], _esc(self.quota_max))

        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', sigla_struttura, '09'],
            [categoria, '01', '02', '03', tipologia, '05', '06', '07', definizione, '09'],
            [descrizione, '01', '02', '03', '04', interpretazione, '06', '07', '08', '09'],
            [periodizzazione, '02', '03', '04', '05', '06', '06', '07', '08', '09'],
            [iniziale, '01', periodo_iniziale, '03', fase_iniziale, finale, '06', periodo_finale, '08', fase_finale],
            [datazione_estesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rapporti_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [materiali_impiegati, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [misure_struttura, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_struttura, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min, '01', '02', '03', quota_max, '06', '07', '08', '09']
        ]
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (9, 1)),
            ('SPAN', (0, 2), (3, 2)), ('SPAN', (4, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (4, 3)), ('SPAN', (5, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('SPAN', (0, 5), (1, 5)), ('SPAN', (2, 5), (3, 5)), ('SPAN', (5, 5), (6, 5)), ('SPAN', (7, 5), (8, 5)),
            ('VALIGN', (0, 5), (0, 5), 'TOP'), ('VALIGN', (5, 5), (5, 5), 'TOP'),
            ('SPAN', (0, 6), (9, 6)), ('SPAN', (0, 7), (9, 7)), ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (9, 9)), ('SPAN', (0, 10), (9, 10)), ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (3, 12)), ('SPAN', (4, 12), (9, 12)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]
        return Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

    def create_sheet_ro(self):
        return self.create_sheet_labels(STRUCT_LABELS['ro'])

    def create_sheet_pt(self):
        return self.create_sheet_labels(STRUCT_LABELS['pt'])

    def create_sheet_el(self):
        return self.create_sheet_labels(STRUCT_LABELS['el'])

class generate_struttura_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Struttura_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Struttura.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'it'))
        f.close()

    def build_index_Struttura(self, records, sito):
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
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>ELENCO STRUTTURE</b><br/><b>Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Strutture.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'it'))

        f.close()
    def build_Struttura_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Fromular_strukture.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'de'))
        f.close()

    def build_index_Struttura_de(self, records, sito):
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
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>LISTE STRUKTUR</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'liste_struktur.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'de'))

        f.close()
    def build_Struttura_sheets_en(self, records):
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_en())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Structure_form.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'en'))
        f.close()

    def build_Struttura_sheets_fr(self, records):
        """French version"""
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_fr())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Fiche_Structure.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'fr'))
        f.close()

    def build_Struttura_sheets_es(self, records):
        """Spanish version"""
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_es())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Ficha_Estructura.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'es'))
        f.close()

    def build_Struttura_sheets_ar(self, records):
        """Arabic version"""
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_ar())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Bitaqa_Buniya.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'ar'))
        f.close()

    def build_Struttura_sheets_ca(self, records):
        """Catalan version"""
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_ca())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Fitxa_Estructura.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'ca'))
        f.close()

    def build_Struttura_sheets_pl(self, records):
        """Polish version"""
        elements = []
        for i in range(len(records)):
            single_struttura_sheet = single_Struttura_pdf_sheet(records[i])
            elements.append(single_struttura_sheet.create_sheet_pl())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Karta_Struktury.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, 'pl'))
        f.close()

    def build_index_Struttura_en(self, records, sito):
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
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'

        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>STRUCTURE LIST</b><br/><b>Site: %s,  Date: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_en())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'structure_list.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'en'))

        f.close()

    def build_index_Struttura_fr(self, records, sito):
        """French version of structure index"""
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str

        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>LISTE DES STRUCTURES</b><br/><b>Site: %s, Date: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_fr())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'liste_structures.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'fr'))

        f.close()

    def build_index_Struttura_es(self, records, sito):
        """Spanish version of structure index"""
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str

        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>LISTA DE ESTRUCTURAS</b><br/><b>Sitio: %s, Fecha: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_es())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'lista_estructuras.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'es'))

        f.close()

    def build_index_Struttura_ar(self, records, sito):
        """Arabic structure list: Arabic labels, columns right to left
        (English when Arabic cannot be drawn)."""
        if not arabic_ready():
            return self._build_index_Struttura_ar_english(records, sito)
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        if not bool(lo_path_str):
            logo_path = '{}{}{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder', os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT"

        styH1 = ar_style(getSampleStyleSheet()['Heading3'])
        title = ar_markup('<b>%s</b><br/><b>%s</b>' % (
            AR_STRUCT['list_title'], AR_STRUCT['site_date'] % (_ar_value(sito), self.datestrfdate())))
        lst = [logo, Paragraph(title, styH1)]

        table_data = []
        exp_index = None
        for record in records:
            exp_index = Struttura_index_pdf_sheet(record)
            table_data.append(exp_index.getTable_ar())
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100][::-1]
        table_data_formatted = Table(table_data, colWidths, style=exp_index.makeStyles() if exp_index else None)
        table_data_formatted.hAlign = "RIGHT"
        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'structure_list_ar.pdf')
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
            doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'ar'))

    def _build_index_Struttura_ar_english(self, records, sito):
        """Arabic UI without Arabic support: the list with English labels."""
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str

        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>STRUCTURE LIST</b><br/><b>Site: %s, Date: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_ar())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'structure_list_ar.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'en'))

        f.close()

    def build_index_Struttura_ca(self, records, sito):
        """Catalan version of structure index"""
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str

        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>LLISTA D'ESTRUCTURES</b><br/><b>Jaciment: %s, Data: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_ca())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'llista_estructures.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'ca'))

        f.close()

    def build_index_Struttura_pl(self, records, sito):
        """Polish version of structure index"""
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str

        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styH1 = styleSheet['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(Paragraph("<b>WYKAZ STRUKTUR</b><br/><b>Stanowisko: %s, Data: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Struttura_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_pl())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'wykaz_struktur.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, 'pl'))

        f.close()

    def _build_sheets_labels(self, records, lang):
        """Structure sheets in *lang* (a STRUCT_LABELS language)."""
        L = STRUCT_LABELS[lang]
        elements = []
        for record in records:
            elements.append(single_Struttura_pdf_sheet(record).create_sheet_labels(L))
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, L['sheet_file'])
        with open(filename, "wb") as f:
            SimpleDocTemplate(f).build(elements, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAsheet, lang))
        return filename

    def _build_index_labels(self, records, sito, lang):
        """Structure list in *lang* (a STRUCT_LABELS language)."""
        L = STRUCT_LABELS[lang]
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        if not bool(lo_path_str):
            logo_path = '{}{}{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder', os.sep, 'logo.jpg')
        else:
            logo_path = lo_path_str
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styH1 = ParagraphStyle('struct_list_title', parent=getSampleStyleSheet()['Heading3'], fontName='Cambria')
        title = "<b>%s</b><br/><b>%s</b>" % (L['list_title'], L['site_date'] % (_esc(sito), self.datestrfdate()))
        lst = [logo, Paragraph(title, styH1)]

        table_data = []
        exp_index = None
        for record in records:
            exp_index = Struttura_index_pdf_sheet(record)
            table_data.append(exp_index.getTable_labels(L))
        colWidths = [60, 60, 80, 80, 80, 50, 50, 50, 50, 100]
        table = Table(table_data, colWidths, style=exp_index.makeStyles() if exp_index else None)
        table.hAlign = "LEFT"
        lst.append(table)

        filename = '{}{}{}'.format(self.PDF_path, os.sep, L['list_file'])
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
            doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_STRUTTURAindex, lang))
        return filename

    def build_Struttura_sheets_ro(self, records):
        return self._build_sheets_labels(records, 'ro')

    def build_Struttura_sheets_pt(self, records):
        return self._build_sheets_labels(records, 'pt')

    def build_Struttura_sheets_el(self, records):
        return self._build_sheets_labels(records, 'el')

    def build_index_Struttura_ro(self, records, sito):
        return self._build_index_labels(records, sito, 'ro')

    def build_index_Struttura_pt(self, records, sito):
        return self._build_index_labels(records, sito, 'pt')

    def build_index_Struttura_el(self, records, sito):
        return self._build_index_labels(records, sito, 'el')

    # One entry point per export, for every UI language (14 Dec 2026):
    # the form used to export the structure list for it/en/pl only.
    _LANG_SUFFIX = {'it': '', 'de': '_de', 'en': '_en', 'fr': '_fr', 'es': '_es',
                    'ar': '_ar', 'ca': '_ca', 'pl': '_pl', 'ro': '_ro', 'pt': '_pt', 'el': '_el'}

    def _suffix(self, lang):
        return self._LANG_SUFFIX.get(str(lang or 'en')[:2].lower(), '_en')

    def build_Struttura_sheets_lang(self, records, lang):
        """The structure sheets in *lang* (English for a language without its own)."""
        return getattr(self, 'build_Struttura_sheets' + self._suffix(lang))(records)

    def build_index_Struttura_lang(self, records, sito, lang):
        """The structure list in *lang* (English for a language without its own)."""
        return getattr(self, 'build_index_Struttura' + self._suffix(lang))(records, sito)
