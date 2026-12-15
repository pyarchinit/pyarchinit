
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

from datetime import date
from html import escape

from .pdf_page_label import page_label, lang_canvas, label_font
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT_BOLD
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


def _esc(value):
    """A record value as Paragraph text: ``None`` → '', ``< > &`` escaped.

    ReportLab reads Paragraph text as markup, so «strato <limo> & sabbia»
    lost its «<limo>» and an unbalanced «a<b» made the whole PDF fail
    (15 Dec 2026). Our own ``<b>…</b><br/>`` labels stay outside."""
    return '' if value is None else escape(str(value), quote=False)


def _label_lang(lang):
    """'ar' only when Arabic can be drawn (libraries + font), else 'en'
    as before 15 Dec 2026."""
    lang = str(lang or 'en')[:2].lower()
    return 'en' if lang == 'ar' and not arabic_ready() else lang


def _ar_cell(label, value, style, width):
    """Arabic «<b>label</b><br/>value» cell: label (bold) and value are
    broken into lines of the cell's text *width* before they are put in
    visual order, so they read top to bottom; ``ar_text`` escapes."""
    value = '' if value is None or str(value) == 'None' else value
    size = style.fontSize
    return Paragraph('<b>%s</b><br/>%s' % (ar_text(label, width=width, size=size, font=AR_FONT_BOLD),
                                           ar_text(value, width=width, size=size)), style)


class NumberedCanvas_Periodizzazioneindex(canvas.Canvas):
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


class NumberedCanvas_Periodizzazionesheet(canvas.Canvas):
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


# Labels of the periodization sheet and list in French, Spanish, Catalan,
# Romanian, Portuguese and Greek (15 Dec 2026; they printed the English
# ones). Words of the form's messages (tabs/Periodizzazione.py: «fiches de
# périodisation», «fișe de periodizare», «δελτία περιοδολόγησης»…).
_SIX_SHEET_LABELS = {
    'fr': {"title": "FICHE DE PÉRIODISATION", "site": "Site", "period": "Période", "phase": "Phase",
           "chronology": "CHRONOLOGIE", "start": "Chronologie initiale", "final": "Chronologie finale",
           "extended": "Datation détaillée", "description": "Description"},
    'es': {"title": "FICHA DE PERIODIZACIÓN", "site": "Sitio", "period": "Periodo", "phase": "Fase",
           "chronology": "CRONOLOGÍA", "start": "Cronología inicial", "final": "Cronología final",
           "extended": "Datación extendida", "description": "Descripción"},
    'ca': {"title": "FITXA DE PERIODITZACIÓ", "site": "Jaciment", "period": "Període", "phase": "Fase",
           "chronology": "CRONOLOGIA", "start": "Cronologia inicial", "final": "Cronologia final",
           "extended": "Datació estesa", "description": "Descripció"},
    'ro': {"title": "FIȘA DE PERIODIZARE", "site": "Sit", "period": "Perioadă", "phase": "Fază",
           "chronology": "CRONOLOGIE", "start": "Cronologie inițială", "final": "Cronologie finală",
           "extended": "Datare extinsă", "description": "Descriere"},
    'pt': {"title": "FICHA DE PERIODIZAÇÃO", "site": "Sítio", "period": "Período", "phase": "Fase",
           "chronology": "CRONOLOGIA", "start": "Cronologia inicial", "final": "Cronologia final",
           "extended": "Datação extensa", "description": "Descrição"},
    'el': {"title": "ΔΕΛΤΙΟ ΠΕΡΙΟΔΟΛΟΓΗΣΗΣ", "site": "Θέση", "period": "Περίοδος", "phase": "Φάση",
           "chronology": "ΧΡΟΝΟΛΟΓΙΑ", "start": "Αρχική χρονολογία", "final": "Τελική χρονολογία",
           "extended": "Αναλυτική χρονολόγηση", "description": "Περιγραφή"},
}


class Periodizzazione_index_pdf_sheet(object):
    def __init__(self, data):
        self.periodo = data[1]  # 1 - periodo
        self.fase = data[2]  # 2 - fase
        self.cron_iniziale = data[3]  # 3 - cron_iniziale
        self.cron_finale = data[4]  # 4 - cron_finale
        self.datazione_estesa = data[5]  # 5 - datazione_estesa

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        # self.unzip_rapporti_stratigrafici()

        periodo = Paragraph("<b>Periodo</b><br/>" + _esc(self.periodo), styNormal)

        fase = Paragraph("<b>Fase</b><br/>" + _esc(self.fase), styNormal)

        if str(self.cron_iniziale) == 'None':
            cron_iniziale = Paragraph("<b>Cronologia iniziale</b><br/>" , styNormal)
        else:
            cron_iniziale = Paragraph("<b>Cronologia iniziale</b><br/>" +_esc(self.cron_iniziale), styNormal)

        if str(self.cron_finale) == 'None':
            cron_finale = Paragraph("<b>Cronologia finale</b><br/>" , styNormal)
        else:
            cron_finale = Paragraph("<b>Cronologia finale</b><br/>" + _esc(self.cron_finale), styNormal)

        datazione_estesa = Paragraph("<b>Datazione estesa</b><br/>" + _esc(self.datazione_estesa), styNormal)

        data = [periodo,
                fase,
                cron_iniziale,
                cron_finale,
                datazione_estesa
                ]

        return data
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        periodo = Paragraph("<b>Period</b><br/>" + _esc(self.periodo), styNormal)

        fase = Paragraph("<b>Phase</b><br/>" + _esc(self.fase), styNormal)

        if str(self.cron_iniziale) == "None":
            cron_iniziale = Paragraph("<b>Anfangschronologie</b><br/>", styNormal)
        else:
            cron_iniziale = Paragraph("<b>Anfangschronologie</b><br/>" + _esc(self.cron_iniziale), styNormal)

        if str(self.cron_finale) == "None":
            cron_finale = Paragraph("<b>Letzte Chronologie</b><br/>", styNormal)
        else:
            cron_finale = Paragraph("<b>Letzte Chronologie</b><br/>" + _esc(self.cron_finale), styNormal)

        datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>" + _esc(self.datazione_estesa), styNormal)

        data = [periodo,
                fase,
                cron_iniziale,
                cron_finale,
                datazione_estesa
                ]

        return data
    def getTable_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        periodo = Paragraph("<b>Period</b><br/>" + _esc(self.periodo), styNormal)

        fase = Paragraph("<b>Phase</b><br/>" + _esc(self.fase), styNormal)

        if str(self.cron_iniziale) == "None":
            cron_iniziale = Paragraph("<b>Start chronology</b><br/>", styNormal)
        else:
            cron_iniziale = Paragraph("<b>Start chronology</b><br/>" + _esc(self.cron_iniziale), styNormal)

        if str(self.cron_finale) == "None":
            cron_finale = Paragraph("<b>Final chronology</b><br/>", styNormal)
        else:
            cron_finale = Paragraph("<b>Final chronology</b><br/>" + _esc(self.cron_finale), styNormal)

        datazione_estesa = Paragraph("<b>Letteral datation</b><br/>" + _esc(self.datazione_estesa), styNormal)

        data = [periodo,
                fase,
                cron_iniziale,
                cron_finale,
                datazione_estesa
                ]

        return data 

    def getTable_pl(self):
        """Columns of the Polish list (14 Dec 2026): the English layout with
        Polish labels; the chronology is printed when there is one."""
        styNormal = getSampleStyleSheet()['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        def cell(label, value):
            text = '' if value is None or str(value) == 'None' else escape(str(value), quote=False)
            return Paragraph("<b>%s</b><br/>" % label + text, styNormal)

        return [cell("Okres", self.periodo),
                cell("Faza", self.fase),
                cell("Chronologia początkowa", self.cron_iniziale),
                cell("Chronologia końcowa", self.cron_finale),
                cell("Datowanie rozszerzone", self.datazione_estesa)]

    def _table_six(self, lang):
        """Columns of the fr/es/ca/ro/pt/el list (15 Dec 2026; English
        before): the English layout with the words of their sheet."""
        L = _SIX_SHEET_LABELS[lang]
        styNormal = getSampleStyleSheet()['Normal']
        styNormal.fontName = 'Cambria'  # Helvetica has no ș ț and no Greek
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        def cell(key, value):
            text = '' if value is None or str(value) == 'None' else _esc(value)
            return Paragraph("<b>%s</b><br/>" % L[key] + text, styNormal)

        return [cell("period", self.periodo), cell("phase", self.fase), cell("start", self.cron_iniziale),
                cell("final", self.cron_finale), cell("extended", self.datazione_estesa)]

    def getTable_fr(self):
        return self._table_six('fr')

    def getTable_es(self):
        return self._table_six('es')

    def getTable_ca(self):
        return self._table_six('ca')

    def getTable_ro(self):
        return self._table_six('ro')

    def getTable_pt(self):
        return self._table_six('pt')

    def getTable_el(self):
        return self._table_six('el')

    #: Arabic list columns (labels of SHEET_LABELS['ar']), widths of the
    #: English list; the row is right to left
    COL_WIDTHS = [60, 60, 150, 150, 300]

    def getTable_ar(self):
        """Columns of the Arabic list (15 Dec 2026), right to left: the
        period is the last cell. English without Arabic support."""
        if not arabic_ready():
            return self.getTable_en()
        L = single_Periodizzazione_pdf_sheet.SHEET_LABELS['ar']
        style = ar_style(ParagraphStyle('per_index_ar', fontName='Cambria', fontSize=7,
                                        spaceBefore=20, spaceAfter=20))
        values = (self.periodo, self.fase, self.cron_iniziale, self.cron_finale, self.datazione_estesa)
        keys = ("period", "phase", "start", "final", "extended")
        return [_ar_cell(L[k], v, style, w - 12) for k, v, w in zip(keys, values, self.COL_WIDTHS)][::-1]
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class single_Periodizzazione_pdf_sheet(object):
    def __init__(self, data):
        self.sito = data[0]
        self.periodo = data[1]
        self.fase = data[2]
        self.cron_iniziale = data[3]
        self.cron_finale = data[4]
        self.datazione_estesa = data[5]
        self.descrizione = data[6]
        # a blank sheet to fill in by hand (pdf_blank_export): no date
        self._blank = bool(getattr(data, 'blank', False))

    def datestrfdate(self):
        if self._blank:
            return ''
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
        intestazione = Paragraph("<b>SCHEDA PERIODIZZAZIONE</b>", styNormal)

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

        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)

        # 1 row
        sito = Paragraph("<b>Sito</b><br/>" + _esc(self.sito), styNormal)
        periodo = Paragraph("<b>Periodo</b><br/>" + _esc(self.periodo), styNormal)
        fase = Paragraph("<b>Fase</b><br/>" + _esc(self.fase), styNormal)

        # 2 row
        cronologia = Paragraph("<b>CRONOLOGIA</b><br/>", styNormal)

        # 3 row
        cronologia_iniziale = Paragraph("<b>Cronologia iniziale</b><br/>" + _esc(self.cron_iniziale), styNormal)
        cronologia_finale = Paragraph("<b>Cronologia finale</b><br/>" + _esc(self.cron_finale), styNormal)
        datazione_ext = Paragraph("<b>Cronologia testuale</b><br/>" + _esc(self.datazione_estesa), styNormal)

        # 4 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Descrizione</b><br/>" + _esc(self.descrizione), styDescrizione)
        except:
            pass

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', periodo, fase],  # 1 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [cronologia_iniziale, '01', cronologia_finale, '03', datazione_ext, '05', '06', '07', '08', '09'],
            # 3 row
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09']]  # 4row ok

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # Sito
            ('SPAN', (8, 1), (8, 1)),  # periodo
            ('SPAN', (9, 1), (9, 1)),  # fase

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # intestazione cronologia

            # 3 row
            ('SPAN', (0, 3), (1, 3)),  # cron iniziale
            ('SPAN', (2, 3), (3, 3)),  # cron finale
            ('SPAN', (4, 3), (9, 3)),  # datazione estesa

            # 4
            ('SPAN', (0, 4), (9, 4)),  # datazione estesa
            ('VALIGN', (0, 4), (9, 4), 'TOP'),
            # ('VALIGN',(5,3),(5,3),'TOP'),

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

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
        intestazione = Paragraph("<b>FORMULAR PERIOD<br/>" + str(self.datestrfdate()) + "</b>", styNormal)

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

        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)

        # 1 row
        sito = Paragraph("<b>Ausgrabungsstätte</b><br/>" + _esc(self.sito), styNormal)
        periodo = Paragraph("<b>Period</b><br/>" + _esc(self.periodo), styNormal)
        fase = Paragraph("<b>Phase</b><br/>" + _esc(self.fase), styNormal)

        # 2 row
        cronologia = Paragraph("<b>CHRONOLOGIE</b><br/>", styNormal)

        # 3 row
        cronologia_iniziale = Paragraph("<b>Anfangschronologie</b><br/>" + _esc(self.cron_iniziale), styNormal)
        cronologia_finale = Paragraph("<b>Letzte Chronologie</b><br/>" + _esc(self.cron_finale), styNormal)
        datazione_ext = Paragraph("<b>Erweiterte Datierung</b><br/>" + _esc(self.datazione_estesa), styNormal)

        # 4 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Beschreibung</b><br/>" + _esc(self.descrizione), styDescrizione)
        except:
            pass

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', periodo, fase],  # 1 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [cronologia_iniziale, '01', cronologia_finale, '03', datazione_ext, '05', '06', '07', '08', '09'],
            # 3 row
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09']]  # 4row ok

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # Sito
            ('SPAN', (8, 1), (8, 1)),  # periodo
            ('SPAN', (9, 1), (9, 1)),  # fase

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # intestazione cronologia

            # 3 row
            ('SPAN', (0, 3), (1, 3)),  # cron iniziale
            ('SPAN', (2, 3), (3, 3)),  # cron finale
            ('SPAN', (4, 3), (9, 3)),  # datazione estesa

            # 4
            ('SPAN', (0, 4), (9, 4)),  # datazione estesa
            ('VALIGN', (0, 4), (9, 4), 'TOP'),
            # ('VALIGN',(5,3),(5,3),'TOP'),

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
    #: labels of the English sheet and of the Polish one (same layout,
    #: 14 Dec 2026; Polish printed English before)
    SHEET_LABELS = {
        'en': {"title": "PERIODIZATION FORM", "site": "Site", "period": "Period", "phase": "Phase",
               "chronology": "CHRONOLOGY", "start": "Start chronology", "final": "Final chronology",
               "extended": "Letteral datation", "description": "Description"},
        'pl': {"title": "KARTA PERIODYZACJI", "site": "Stanowisko", "period": "Okres", "phase": "Faza",
               "chronology": "CHRONOLOGIA", "start": "Chronologia początkowa",
               "final": "Chronologia końcowa", "extended": "Datowanie rozszerzone",
               "description": "Opis"},
        'ar': {"title": "بطاقة التحقيب الزمني", "site": "الموقع", "period": "الفترة", "phase": "المرحلة",
               "chronology": "التسلسل الزمني", "start": "التسلسل الزمني الأولي",
               "final": "التسلسل الزمني النهائي", "extended": "التأريخ الموسع",
               "description": "الوصف"},
    }
    SHEET_LABELS.update(_SIX_SHEET_LABELS)

    # fr, es, ca, ro, pt, el (15 Dec 2026; English before)
    def create_sheet_fr(self):
        return self.create_sheet_en('fr')

    def create_sheet_es(self):
        return self.create_sheet_en('es')

    def create_sheet_ca(self):
        return self.create_sheet_en('ca')

    def create_sheet_ro(self):
        return self.create_sheet_en('ro')

    def create_sheet_pt(self):
        return self.create_sheet_en('pt')

    def create_sheet_el(self):
        return self.create_sheet_en('el')

    def create_sheet_pl(self):
        return self.create_sheet_en('pl')

    def create_sheet_ar(self):
        """Arabic sheet (15 Dec 2026): the English layout, text right to
        left in DejaVu Sans. English without Arabic support."""
        return self.create_sheet_en('ar')

    def create_sheet_en(self, lang='en'):
        lang = _label_lang(lang)
        L = self.SHEET_LABELS[lang]
        if lang == 'ar':
            return self._create_sheet_ar(L)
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
        intestazione = Paragraph("<b>" + L["title"] + "<br/>" + str(self.datestrfdate()) + "</b>", styNormal)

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

        # intestazione2 = Paragraph("<b>pyArchInit</b><br/>www.pyarchinit.blogspot.com", styNormal)

        # 1 row
        sito = Paragraph("<b>%s</b><br/>" % L["site"] + _esc(self.sito), styNormal)
        # period and phase are one 50 pt column each (38 pt of text): a label
        # wider than that («Perioadă», «Περίοδος») is drawn 1 pt smaller
        # instead of being broken inside the word (15 Dec 2026)
        def narrow(label):
            if max(pdfmetrics.stringWidth(w, styNormal.fontName, styNormal.fontSize) for w in label.split()) <= 38:
                return styNormal
            return ParagraphStyle('per_narrow', parent=styNormal, fontSize=styNormal.fontSize - 1,
                                  leading=styNormal.leading - 1)
        periodo = Paragraph("<b>%s</b><br/>" % L["period"] + _esc(self.periodo), narrow(L["period"]))
        fase = Paragraph("<b>%s</b><br/>" % L["phase"] + _esc(self.fase), narrow(L["phase"]))

        # 2 row
        cronologia = Paragraph("<b>%s</b><br/>" % L["chronology"], styNormal)

        # 3 row
        cronologia_iniziale = Paragraph("<b>%s</b><br/>" % L["start"] + _esc(self.cron_iniziale), styNormal)
        cronologia_finale = Paragraph("<b>%s</b><br/>" % L["final"] + _esc(self.cron_finale), styNormal)
        datazione_ext = Paragraph("<b>%s</b><br/>" % L["extended"] + _esc(self.datazione_estesa), styNormal)

        # 4 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>%s</b><br/>" % L["description"] + _esc(self.descrizione), styDescrizione)
        except:
            pass

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', periodo, fase],  # 1 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [cronologia_iniziale, '01', cronologia_finale, '03', datazione_ext, '05', '06', '07', '08', '09'],
            # 3 row
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09']]  # 4row ok

        # table style
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # Sito
            ('SPAN', (8, 1), (8, 1)),  # periodo
            ('SPAN', (9, 1), (9, 1)),  # fase

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # intestazione cronologia

            # 3 row
            ('SPAN', (0, 3), (1, 3)),  # cron iniziale
            ('SPAN', (2, 3), (3, 3)),  # cron finale
            ('SPAN', (4, 3), (9, 3)),  # datazione estesa

            # 4
            ('SPAN', (0, 4), (9, 4)),  # datazione estesa
            ('VALIGN', (0, 4), (9, 4), 'TOP'),
            # ('VALIGN',(5,3),(5,3),'TOP'),

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
    def _create_sheet_ar(self, L):
        """The English periodization sheet (same grid) with Arabic text."""
        styNormal = ar_style(ParagraphStyle('per_sheet_ar', fontName='Cambria', fontSize=10, leading=12))
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo = Image(lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg'))
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        def cell(key, value, width=None):
            return _ar_cell(L[key], value, styNormal, width)

        intestazione = Paragraph(ar_markup("<b>%s<br/>%s</b>" % (L["title"], self.datestrfdate())), styNormal)
        cronologia = Paragraph(ar_markup("<b>%s</b>" % L["chronology"]), styNormal)
        # widths: the 10 columns are 50 pt (6 pt padding each side)
        cell_schema = [
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [cell("site", self.sito, 388), '01', '02', '03', '04', '05', '06', '07',
             cell("period", self.periodo, 38), cell("phase", self.fase, 38)],
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [cell("start", self.cron_iniziale, 88), '01', cell("final", self.cron_finale, 88), '03',
             cell("extended", self.datazione_estesa, 288), '05', '06', '07', '08', '09'],
            [cell("description", self.descrizione, 488), '01', '02', '03', '04', '05', '06', '07', '08', '09']]
        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('SPAN', (0, 0), (6, 0)), ('SPAN', (7, 0), (9, 0)),
            ('SPAN', (0, 1), (7, 1)), ('SPAN', (8, 1), (8, 1)), ('SPAN', (9, 1), (9, 1)),
            ('SPAN', (0, 2), (9, 2)),
            ('SPAN', (0, 3), (1, 3)), ('SPAN', (2, 3), (3, 3)), ('SPAN', (4, 3), (9, 3)),
            ('SPAN', (0, 4), (9, 4)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]
        return Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)


class generate_Periodizzazione_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Periodizzazione_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_periodizzazione_sheet = single_Periodizzazione_pdf_sheet(records[i])
            elements.append(single_periodizzazione_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Periodizzazione.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazionesheet, 'it'))
        f.close()
    def build_Periodizzazione_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_periodizzazione_sheet = single_Periodizzazione_pdf_sheet(records[i])
            elements.append(single_periodizzazione_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'formular_period.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazionesheet, 'de'))
        f.close()
    def build_Periodizzazione_sheets_pl(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'pl')

    def build_Periodizzazione_sheets_ar(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'ar')

    def build_Periodizzazione_sheets_en(self, records, lang='en'):
        lang = _label_lang(lang)
        elements = []
        for i in range(len(records)):
            single_periodizzazione_sheet = single_Periodizzazione_pdf_sheet(records[i])
            elements.append(single_periodizzazione_sheet.create_sheet_en(lang))
            elements.append(PageBreak())
        name = {'en': 'form_Periodization.pdf', 'pl': 'Karta_periodyzacji.pdf',
                'ar': 'Periodization_form_ar.pdf', 'fr': 'Fiche_periodisation.pdf',
                'es': 'Ficha_periodizacion.pdf', 'ca': 'Fitxa_perioditzacio.pdf', 'ro': 'Fisa_periodizare.pdf',
                'pt': 'Ficha_periodizacao.pdf', 'el': 'Deltio_periodologisis.pdf'}[lang]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, name)
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazionesheet, lang))
        f.close()

    def build_index_Periodizzazione(self, records, sito):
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
        lst.append(Paragraph("<b>ELENCO PERIODIZZAZIONI</b><br/><b>Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Periodizzazione_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 150, 150, 300]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Periodizzazione.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazioneindex, 'it'))

        f.close()
    def build_index_Periodizzazione_de(self, records, sito):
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
        lst.append(Paragraph("<b>LISTE PERIOD</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Periodizzazione_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 150, 150, 300]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Liste_period.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazioneindex, 'de'))

        f.close()
    #: heading, table getter and file name of the English list and of the Polish one
    _INDEX_TEXT = {
        'en': ("<b>LIST PERIODIZATION</b><br/><b>Site: %s,  Date: %s</b>", 'getTable_en', 'list_periodization.pdf'),
        'pl': ("<b>WYKAZ PERIODYZACJI</b><br/><b>Stanowisko: %s, Data: %s</b>", 'getTable_pl',
               'Wykaz_periodyzacji.pdf'),
        'ar': ("<b>قائمة التحقيب الزمني</b><br/><b>الموقع: %s، التاريخ: %s</b>", 'getTable_ar',
               'Periodization_list_ar.pdf'),
        # 15 Dec 2026 (English before)
        'fr': ("<b>LISTE DE PÉRIODISATION</b><br/><b>Site: %s, Date: %s</b>", 'getTable_fr',
               'Liste_periodisation.pdf'),
        'es': ("<b>LISTA DE PERIODIZACIÓN</b><br/><b>Sitio: %s, Fecha: %s</b>", 'getTable_es',
               'Lista_periodizacion.pdf'),
        'ca': ("<b>LLISTA DE PERIODITZACIÓ</b><br/><b>Jaciment: %s, Data: %s</b>", 'getTable_ca',
               'Llista_perioditzacio.pdf'),
        'ro': ("<b>LISTA DE PERIODIZARE</b><br/><b>Sit: %s, Data: %s</b>", 'getTable_ro',
               'Lista_periodizare.pdf'),
        'pt': ("<b>LISTA DE PERIODIZAÇÃO</b><br/><b>Sítio: %s, Data: %s</b>", 'getTable_pt',
               'Lista_periodizacao.pdf'),
        'el': ("<b>ΚΑΤΑΛΟΓΟΣ ΠΕΡΙΟΔΟΛΟΓΗΣΗΣ</b><br/><b>Θέση: %s, Ημερομηνία: %s</b>", 'getTable_el',
               'Katalogos_periodologisis.pdf'),
    }

    def build_index_Periodizzazione_pl(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'pl')

    def build_index_Periodizzazione_ar(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'ar')

    # fr, es, ca, ro, pt, el (15 Dec 2026): the English layout with their labels
    def build_Periodizzazione_sheets_fr(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'fr')

    def build_Periodizzazione_sheets_es(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'es')

    def build_Periodizzazione_sheets_ca(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'ca')

    def build_Periodizzazione_sheets_ro(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'ro')

    def build_Periodizzazione_sheets_pt(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'pt')

    def build_Periodizzazione_sheets_el(self, records):
        return self.build_Periodizzazione_sheets_en(records, 'el')

    def build_index_Periodizzazione_fr(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'fr')

    def build_index_Periodizzazione_es(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'es')

    def build_index_Periodizzazione_ca(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'ca')

    def build_index_Periodizzazione_ro(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'ro')

    def build_index_Periodizzazione_pt(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'pt')

    def build_index_Periodizzazione_el(self, records, sito):
        return self.build_index_Periodizzazione_en(records, sito, 'el')

    def build_index_Periodizzazione_en(self, records, sito, lang='en'):
        lang = _label_lang(lang)
        arabic = lang == 'ar'
        heading, getter, file_name = self._INDEX_TEXT[lang]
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

        heading = heading % (escape(str(sito), quote=False), data)
        if arabic:                          # right to left: logo, heading, table on the right
            logo.hAlign = "RIGHT"
            styH1 = ar_style(styH1)
            heading = ar_markup(heading)
        lst = []
        lst.append(logo)
        lst.append(Paragraph(heading, styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Periodizzazione_index_pdf_sheet(records[i])
            table_data.append(getattr(exp_index, getter)())

        styles = exp_index.makeStyles()
        colWidths = list(Periodizzazione_index_pdf_sheet.COL_WIDTHS)
        if arabic:
            colWidths = colWidths[::-1]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if arabic else "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, file_name)
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Periodizzazioneindex, lang))

        f.close()

    # One entry point per export, for every UI language (14 Dec 2026):
    # it/de/en layouts, Polish labels on the English one; English for the
    # other languages.
    _LANG_SUFFIX = {'it': '', 'de': '_de', 'en': '_en', 'pl': '_pl', 'ar': '_ar', 'fr': '_fr', 'es': '_es',
                    'ca': '_ca', 'ro': '_ro', 'pt': '_pt', 'el': '_el'}

    def _suffix(self, lang):
        return self._LANG_SUFFIX.get(str(lang or 'en')[:2].lower(), '_en')

    def build_Periodizzazione_sheets_lang(self, records, lang):
        return getattr(self, 'build_Periodizzazione_sheets' + self._suffix(lang))(records)

    def build_Periodizzazione_blank_sheet_lang(self, lang):
        """A blank periodization sheet in *lang*, to fill in by hand (15 Dec
        2026): the layout of :meth:`build_Periodizzazione_sheets_lang`, no
        value and no date, the description stretched to the bottom of the
        page. Returns the paths written."""
        from .pdf_blank_export import empty_record, export_blank
        return export_blank(self, lambda records: self.build_Periodizzazione_sheets_lang(records, lang),
                            empty_record(7), lang, free_text={6: 6, 5: 1})

    def build_index_Periodizzazione_lang(self, records, sito, lang):
        return getattr(self, 'build_index_Periodizzazione' + self._suffix(lang))(records, sito)
