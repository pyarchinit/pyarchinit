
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

import os
from datetime import date

from .pyarchinit_OS_utility import *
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


# Labels of the labelled layout used by English, German and Polish.
# Until 5.25.2 the English and German exports drew the Italian sheet and
# list (create_sheet / getTable), and Polish fell back to English.
DOC_LABELS = {
    'en': {
        'sheet_title': 'DOCUMENTATION FORM', 'site': 'Site', 'name': 'Documentation name',
        'date': 'Date', 'type_long': 'Documentation type', 'type': 'Type', 'source': 'Source',
        'scale': 'Scale', 'drawer': 'Draughtsman', 'note': 'Note',
        'index_title': '<b>DOCUMENTATION LIST</b><br/><b>Site: %s,  Date: %s</b>',
        'file_sheet': 'Documentation_form.pdf', 'file_index': 'documentation_list.pdf',
    },
    'de': {
        'sheet_title': 'DOKUMENTATIONSFORMULAR', 'site': 'Ausgrabungsstätte', 'name': 'Name der Dokumentation',
        'date': 'Datum', 'type_long': 'Dokumentationstyp', 'type': 'Typ', 'source': 'Quelle',
        'scale': 'Maßstab', 'drawer': 'Zeichner', 'note': 'Anmerkungen',
        'index_title': '<b>LISTE DER DOKUMENTATION</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>',
        'file_sheet': 'Dokumentation_formular.pdf', 'file_index': 'liste_dokumentation.pdf',
    },
    'pl': {
        'sheet_title': 'KARTA DOKUMENTACJI', 'site': 'Stanowisko', 'name': 'Nazwa dokumentacji',
        'date': 'Data', 'type_long': 'Rodzaj dokumentacji', 'type': 'Rodzaj', 'source': 'Źródło',
        'scale': 'Skala', 'drawer': 'Rysownik', 'note': 'Uwagi',
        'index_title': '<b>WYKAZ DOKUMENTACJI</b><br/><b>Stanowisko: %s,  Data: %s</b>',
        'file_sheet': 'Karta_dokumentacji.pdf', 'file_index': 'Wykaz_dokumentacji.pdf',
    },
    # Arabic (15 Dec 2026): right to left in DejaVu Sans; English when
    # Arabic cannot be drawn (label_lang).
    'ar': {
        'sheet_title': 'بطاقة التوثيق', 'site': 'الموقع', 'name': 'اسم التوثيق',
        'date': 'التاريخ', 'type_long': 'نوع التوثيق', 'type': 'النوع', 'source': 'المصدر',
        'scale': 'المقياس', 'drawer': 'الرسام', 'note': 'ملاحظات',
        'index_title': '<b>قائمة التوثيق</b><br/><b>الموقع: %s، التاريخ: %s</b>',
        'file_sheet': 'Bitaqat_al_Tawthiq.pdf', 'file_index': 'Qaimat_al_Tawthiq.pdf',
    },
    # French, Spanish, Catalan, Romanian, Portuguese, Greek (15 Dec 2026):
    # before, the English sheet and list.
    'fr': {
        'sheet_title': 'FICHE DOCUMENTATION', 'site': 'Site', 'name': 'Nom de la documentation',
        'date': 'Date', 'type_long': 'Type de documentation', 'type': 'Type', 'source': 'Source',
        'scale': 'Échelle', 'drawer': 'Dessinateur', 'note': 'Notes',
        'index_title': '<b>LISTE DE LA DOCUMENTATION</b><br/><b>Site : %s,  Date : %s</b>',
        'file_sheet': 'Fiche_documentation.pdf', 'file_index': 'Liste_documentation.pdf',
    },
    'es': {
        'sheet_title': 'FICHA DE DOCUMENTACIÓN', 'site': 'Sitio', 'name': 'Nombre de la documentación',
        'date': 'Fecha', 'type_long': 'Tipo de documentación', 'type': 'Tipo', 'source': 'Fuente',
        'scale': 'Escala', 'drawer': 'Dibujante', 'note': 'Notas',
        'index_title': '<b>LISTA DE DOCUMENTACIÓN</b><br/><b>Sitio: %s,  Fecha: %s</b>',
        'file_sheet': 'Ficha_documentacion.pdf', 'file_index': 'Lista_documentacion.pdf',
    },
    'ca': {
        'sheet_title': 'FITXA DE DOCUMENTACIÓ', 'site': 'Jaciment', 'name': 'Nom de la documentació',
        'date': 'Data', 'type_long': 'Tipus de documentació', 'type': 'Tipus', 'source': 'Font',
        'scale': 'Escala', 'drawer': 'Dibuixant', 'note': 'Notes',
        'index_title': '<b>LLISTA DE DOCUMENTACIÓ</b><br/><b>Jaciment: %s,  Data: %s</b>',
        'file_sheet': 'Fitxa_documentacio.pdf', 'file_index': 'Llista_documentacio.pdf',
    },
    'ro': {
        'sheet_title': 'FIȘA DOCUMENTAȚIEI', 'site': 'Sit', 'name': 'Denumirea documentației',
        'date': 'Data', 'type_long': 'Tipul documentației', 'type': 'Tip', 'source': 'Sursă',
        'scale': 'Scară', 'drawer': 'Desenator', 'note': 'Note',
        'index_title': '<b>LISTA DOCUMENTAȚIEI</b><br/><b>Sit: %s,  Data: %s</b>',
        'file_sheet': 'Fisa_documentatie.pdf', 'file_index': 'Lista_documentatie.pdf',
    },
    'pt': {
        'sheet_title': 'FICHA DE DOCUMENTAÇÃO', 'site': 'Sítio', 'name': 'Nome da documentação',
        'date': 'Data', 'type_long': 'Tipo de documentação', 'type': 'Tipo', 'source': 'Fonte',
        'scale': 'Escala', 'drawer': 'Desenhador', 'note': 'Notas',
        'index_title': '<b>LISTA DE DOCUMENTAÇÃO</b><br/><b>Sítio: %s,  Data: %s</b>',
        'file_sheet': 'Ficha_documentacao.pdf', 'file_index': 'Lista_documentacao.pdf',
    },
    'el': {
        'sheet_title': 'ΔΕΛΤΙΟ ΤΕΚΜΗΡΙΩΣΗΣ', 'site': 'Θέση', 'name': 'Όνομα τεκμηρίωσης',
        'date': 'Ημερομηνία', 'type_long': 'Τύπος τεκμηρίωσης', 'type': 'Τύπος', 'source': 'Πηγή',
        'scale': 'Κλίμακα', 'drawer': 'Σχεδιαστής', 'note': 'Σημειώσεις',
        'index_title': '<b>ΚΑΤΑΛΟΓΟΣ ΤΕΚΜΗΡΙΩΣΗΣ</b><br/><b>Θέση: %s,  Ημερομηνία: %s</b>',
        'file_sheet': 'Deltio_tekmiriosis.pdf', 'file_index': 'Katalogos_tekmiriosis.pdf',
    },
}
from .pyarchinit_OS_utility import *
from xml.sax.saxutils import escape as _xml_escape
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for


def _esc(value):
    """Valore del DB pronto per un Paragraph: None -> '', «<» e «&» non spariscono."""
    return '' if value is None else _xml_escape(str(value))


class NumberedCanvas_Documentazionesheet(canvas.Canvas):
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


class NumberedCanvas_Documentazioneindex(canvas.Canvas):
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


'''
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
        self.setFont("Cambria", 8)
        self.drawRightString(270*mm, 10*mm, page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None))) #scheda us verticale 200mm x 20 mm

'''


class single_Documentazione_pdf_sheet:
    def __init__(self, data):
        self.sito = data[0]  # 1 - Sito
        self.nome_doc = data[1]  # 2 - Numero campione
        self.data = data[2]  # 3 - Tipo campione
        self.tipo_documentazione = data[3]  # 4 - Descrizione
        self.sorgente = data[4]  # 5 - Area
        self.scala = data[5]  # 6 - us
        self.disegnatore = data[6]  # 7 - numero inventario materiale
        self.note = data[7]  # 8 - luogo_conservazione

    #       self.nr_cassa = data[8]                                 #9 - nr cassa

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
        intestazione = Paragraph("<b>SCHEDA DOCUMENTAZIONE<br/></b>", styNormal)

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
        sito = Paragraph("<b>Sito</b><br/>" + _esc(self.sito), styNormal)
        nome_doc = Paragraph("<b>Nome documentazione</b><br/>" + _esc(self.nome_doc), styNormal)
        data = Paragraph("<b>Data</b><br/>" + _esc(self.data), styNormal)

        # 2 row
        tipo_documentazione = Paragraph("<b>Tipo documentazione</b><br/>" + _esc(self.tipo_documentazione), styNormal)
        sorgente = Paragraph("<b>Sorgente</b><br/>" + _esc(self.sorgente), styNormal)
        scala = Paragraph("<b>Scala</b><br/>" + _esc(self.scala), styNormal)

        # 4 row
        disegnatore = Paragraph("<b>Disegnatore</b><br/>" + _esc(self.disegnatore), styNormal)

        # 4 row
        note = Paragraph("<b>Note</b><br/>" + _esc(self.note), styDescrizione)
        #       nr_cassa = Paragraph("<b>N° Cassa</b><br/>" + unicode(self.nr_cassa), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 1 row ok
            [tipo_documentazione, '01', '02', nome_doc, '04', '05', '06', scala, '08', '09'],  # 2 row ok
            [note, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 3 row ok
            [data, '01', '02', '03', '04', disegnatore, '06', '07', '08', '09']  # 4 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # logo

            # 1 row
            ('SPAN', (0, 1), (9, 1)),  # sito
            #                   ('SPAN', (7,1),(9,1)),   #data

            # 2 row
            ('SPAN', (0, 2), (2, 2)),  # tipo_documentazione
            ('SPAN', (3, 2), (6, 2)),  # nome_doc
            ('SPAN', (7, 2), (9, 2)),  # scala
            #                   ('VALIGN',(0,2),(9,2),'TOP'),

            # 3 row
            ('SPAN', (0, 3), (9, 3)),  # note
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 5 row
            ('SPAN', (0, 4), (4, 4)),  # data
            ('SPAN', (5, 4), (9, 4)),  # disegnatore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t

    def create_sheet_de(self):
        return self._create_sheet_lang('de')

        
    def create_sheet_en(self):
        return self._create_sheet_lang('en')

    def create_sheet_pl(self):
        return self._create_sheet_lang('pl')

    def create_sheet_ar(self):
        return self._create_sheet_lang('ar')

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

    def _create_sheet_lang(self, lang):
        lang = label_lang(lang)
        T = DOC_LABELS[lang]
        P = paragraph_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontName = 'Cambria'

        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = P("<b>" + T['sheet_title'] + "<br/>" + str(self.datestrfdate()) + "</b>", styNormal)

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
        sito = P("<b>" + T['site'] + "</b><br/>" + _esc(self.sito), styNormal)
        nome_doc = P("<b>" + T['name'] + "</b><br/>" + _esc(self.nome_doc), styNormal)
        data = P("<b>" + T['date'] + "</b><br/>" + _esc(self.data), styNormal)

        # 2 row
        tipo_documentazione = P("<b>" + T['type_long'] + "</b><br/>" + _esc(self.tipo_documentazione), styNormal)
        sorgente = P("<b>" + T['source'] + "</b><br/>" + _esc(self.sorgente), styNormal)
        scala = P("<b>" + T['scale'] + "</b><br/>" + _esc(self.scala), styNormal)

        # 4 row
        disegnatore = P("<b>" + T['drawer'] + "</b><br/>" + _esc(self.disegnatore), styNormal)

        # 4 row
        note = P("<b>" + T['note'] + "</b><br/>" + _esc(self.note), styDescrizione)
        #       nr_cassa = Paragraph("<b>N° Cassa</b><br/>" + unicode(self.nr_cassa), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 1 row ok
            [tipo_documentazione, '01', '02', nome_doc, '04', '05', '06', scala, '08', '09'],  # 2 row ok
            [note, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 3 row ok
            [data, '01', '02', '03', '04', disegnatore, '06', '07', '08', '09']  # 4 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # logo

            # 1 row
            ('SPAN', (0, 1), (9, 1)),  # sito
            #                   ('SPAN', (7,1),(9,1)),   #data

            # 2 row
            ('SPAN', (0, 2), (2, 2)),  # tipo_documentazione
            ('SPAN', (3, 2), (6, 2)),  # nome_doc
            ('SPAN', (7, 2), (9, 2)),  # scala
            #                   ('VALIGN',(0,2),(9,2),'TOP'),

            # 3 row
            ('SPAN', (0, 3), (9, 3)),  # note
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 5 row
            ('SPAN', (0, 4), (4, 4)),  # data
            ('SPAN', (5, 4), (9, 4)),  # disegnatore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t    
'''

class Box_labels_Campioni_pdf_sheet:

    def __init__(self, data, sito):
        self.sito = sito #Sito
        self.cassa= data[0] #1 - Cassa
        self.elenco_inv_tip_rep = data[1] #2-  elenco US
        self.elenco_us = data[2] #3 - elenco Inventari
        self.luogo_conservazione = data[3]#4 - luogo conservazione

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def create_sheet(self):
        styleSheet = getSampleStyleSheet()
        
        styleSheet.add(ParagraphStyle(name='Cassa Label'))
        styleSheet.add(ParagraphStyle(name='Sito Label'))

        styCassaLabel = styleSheet['Cassa Label']
        styCassaLabel.spaceBefore = 0
        styCassaLabel.spaceAfter = 0
        styCassaLabel.alignment = 2 #RIGHT
        styCassaLabel.leading = 25
        styCassaLabel.fontSize = 30

        stySitoLabel = styleSheet['Sito Label']
        stySitoLabel.spaceBefore = 0
        stySitoLabel.spaceAfter = 0
        stySitoLabel.alignment = 0 #LEFT
        stySitoLabel.leading = 25
        stySitoLabel.fontSize = 18
        stySitoLabel.fontStyle = 'bold'

        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 10
        styNormal.spaceAfter = 10
        styNormal.alignment = 0 #LEFT
        styNormal.fontSize = 14
        styNormal.fontName = 'Cambria'
        styNormal.leading = 15


        #format labels
        if os.name == 'posix':
            home = os.environ['HOME']
        elif os.name == 'nt':
            home = os.environ['HOMEPATH']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5*inch
        

        num_cassa = Paragraph("<b>N° Cassa </b>" + str(self.cassa),styCassaLabel)
        sito = Paragraph("<b>Sito: </b>" + _esc(self.sito),stySitoLabel)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = Paragraph("<b>Elenco N° Inv. / Tipo campione</b><br/>",styNormal)
        else:
            elenco_inv_tip_rep = Paragraph("<b>Elenco N° Inv. / Tipo campione</b><br/>" + str(self.elenco_inv_tip_rep ),styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>Elenco US/(Struttura)</b>",styNormal)
        else:
            elenco_us = Paragraph("<b>Elenco US/(Struttura)</b><br/>" + str(self.elenco_us),styNormal)

        #luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),styNormal)

        #schema
        cell_schema =   [ #00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                            [logo, '01', '02', '03', '04','05', num_cassa, '07', '08', '09'],
                            [sito, '01', '02', '03', '04','05', '06', '07', '08', '09'],
                            [elenco_us, '01', '02', '03','04', '05','06', '07', '08', '09'],
                            [elenco_inv_tip_rep, '01', '02','03', '04', '05','06', '07', '08', '09']

                        ]



        #table style
        table_style=[

                    ('GRID',(0,0),(-1,-1),0,colors.white),#,0.0,colors.black
                    #0 row
                    ('SPAN', (0,0),(5,0)),  #elenco US
                    ('SPAN', (6,0),(9,0)),  #elenco US
                    ('HALIGN',(0,0),(9,0),'LEFT'),
                    ('VALIGN',(6,0),(9,0),'TOP'),
                    ('HALIGN',(6,0),(9,0),'RIGHT'),

                    ('SPAN', (0,1),(9,1)),  #elenco US
                    ('HALIGN',(0,1),(9,1),'LEFT'),

                    ('SPAN', (0,2),(9,2)),  #intestazione
                    ('VALIGN',(0,2),(9,2),'TOP'), 
                    #1 row
                    ('SPAN', (0,3),(9,3)),  #elenco US
                    ('VALIGN',(0,3),(9,3),'TOP')

                    ]


        colWidths=None
        rowHeights=None
        #colWidths=[80,80,80, 80,80, 80,80,80,80, 80]
        t=Table(cell_schema,colWidths,rowHeights, style= table_style)

        return t
'''
'''
class CASSE_index_pdf_sheet:

    def __init__(self, data):
        self.tipo_documentazione= data[0] #1 - Tipo documentazione
        self.nome_doc = data[1] #2-  Nome documentazione
        self.data = data[2] #3 - Data
        self.scala = data[3]#4 - Scala
        self.disegnatore = data[3]#4 - Disegnatore

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0 #LEFT
        styNormal.fontSize = 10
        styNormal.fontName = 'Cambria'

        #self.unzip_rapporti_stratigrafici()

        num_cassa = Paragraph("<b>Nr.</b><br/>" + str(self.cassa),styNormal)

        if self.elenco_inv_tip_camp == None:
            elenco_inv_tip_camp = Paragraph("<b>N° Inv./Tipo campione</b><br/>",styNormal)
        else:
            elenco_inv_tip_camp = Paragraph("<b>N° Inv./Tipo campione</b><br/>" + str(self.elenco_inv_tip_camp ),styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>US(Struttura)</b><br/>",styNormal)
        else:
            elenco_us = Paragraph("<b>US(Struttura)</b><br/>" + str(self.elenco_us),styNormal)

        luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),styNormal)

        data = [num_cassa,
                    elenco_inv_tip_camp,
                    elenco_us,
                    luogo_conservazione]

        return data

    def makeStyles(self):
        styles =TableStyle([('GRID',(0,0),(-1,-1),0.0,colors.black),('VALIGN', (0,0), (-1,-1), 'TOP')])  #finale

        return styles

'''


class Documentazione_index_pdf_sheet:
    def __init__(self, data):
        self.sito = data[0]  # 1 - Sito
        self.nome_doc = data[1]  # 2 - Nome documentazione
        self.data = data[2]  # 3 - Data
        self.tipo_documentazione = data[3]  # 4 - Tipo documentazione
        self.sorgente = data[4]  # 5 - Sorgente
        self.scala = data[5]  # 6 - Scala
        self.disegnatore = data[6]  # 7 - Disegnatore
        self.us = data[8]  # 8 - Note

    #       self.nr_cassa = data[8]                                 #9 - nr cassa

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        # self.unzip_rapporti_stratigrafici()

        #       num_campione = Paragraph("<b>N° Camp.</b><br/>" + str(self.numero_campione),styNormal)


        if self.tipo_documentazione == "":
            tipo_documentazione = Paragraph("<b>Tipo</b><br/>", styNormal)
        else:
            tipo_documentazione = Paragraph("<b>Tipo</b><br/>" + _esc(self.tipo_documentazione), styNormal)

        if self.nome_doc == "":
            nome_doc = Paragraph("<b>Nome documentazione</b><br/>", styNormal)
        else:
            nome_doc = Paragraph("<b>Nome documentazione</b><br/>" + _esc(self.nome_doc), styNormal)

        if self.scala == "":
            scala = Paragraph("<b>Scala</b><br/>", styNormal)
        else:
            scala = Paragraph("<b>Scala</b><br/>" + _esc(self.scala), styNormal)

        if self.sorgente == "":
            sorgente = Paragraph("<b>Sorgente</b><br/>", styNormal)
        else:
            sorgente = Paragraph("<b>Sorgente</b><br/>" + _esc(self.sorgente), styNormal)

        if self.data == "":
            data = Paragraph("<b>Data</b><br/>", styNormal)
        else:
            data = Paragraph("<b>Data</b><br/>" + _esc(self.data), styNormal)

        if self.disegnatore == "":
            disegnatore = Paragraph("<b>Disegnatore</b><br/>", styNormal)
        else:
            disegnatore = Paragraph("<b>Disegnatore</b><br/>" + _esc(self.disegnatore), styNormal)

        if self.us == "":
            us = Paragraph("<b>Note</b><br/>", styNormal)
        else:
            us = Paragraph("<b>Note</b><br/>" + _esc(self.us), styNormal)

        data = [tipo_documentazione,
                nome_doc,
                scala,
                sorgente,
                data,
                disegnatore,
                us]

        return data
    def getTable_de(self):
        return self._getTable_lang('de')

        
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def getTable_fr(self):
        return self._getTable_lang('fr')

    def getTable_es(self):
        return self._getTable_lang('es')

    def getTable_ca(self):
        return self._getTable_lang('ca')

    def getTable_ro(self):
        return self._getTable_lang('ro')

    def getTable_pt(self):
        return self._getTable_lang('pt')

    def getTable_el(self):
        return self._getTable_lang('el')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = DOC_LABELS[lang]
        P = paragraph_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # self.unzip_rapporti_stratigrafici()

        #       num_campione = Paragraph("<b>N° Camp.</b><br/>" + str(self.numero_campione),styNormal)


        if self.tipo_documentazione == "":
            tipo_documentazione = P("<b>" + T['type'] + "</b><br/>", styNormal)
        else:
            tipo_documentazione = P("<b>" + T['type'] + "</b><br/>" + _esc(self.tipo_documentazione), styNormal)

        if self.nome_doc == "":
            nome_doc = P("<b>" + T['name'] + "</b><br/>", styNormal)
        else:
            nome_doc = P("<b>" + T['name'] + "</b><br/>" + _esc(self.nome_doc), styNormal)

        if self.scala == "":
            scala = P("<b>" + T['scale'] + "</b><br/>", styNormal)
        else:
            scala = P("<b>" + T['scale'] + "</b><br/>" + _esc(self.scala), styNormal)

        if self.sorgente == "":
            sorgente = P("<b>" + T['source'] + "</b><br/>", styNormal)
        else:
            sorgente = P("<b>" + T['source'] + "</b><br/>" + _esc(self.sorgente), styNormal)

        if self.data == "":
            data = P("<b>" + T['date'] + "</b><br/>", styNormal)
        else:
            data = P("<b>" + T['date'] + "</b><br/>" + _esc(self.data), styNormal)

        if self.disegnatore == "":
            disegnatore = P("<b>" + T['drawer'] + "</b><br/>", styNormal)
        else:
            disegnatore = P("<b>" + T['drawer'] + "</b><br/>" + _esc(self.disegnatore), styNormal)

        if self.us == "":
            us = P("<b>" + T['note'] + "</b><br/>", styNormal)
        else:
            us = P("<b>" + T['note'] + "</b><br/>" + _esc(self.us), styNormal)

        data = [tipo_documentazione,
                nome_doc,
                scala,
                sorgente,
                data,
                disegnatore,
                us]

        return data 
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class generate_documentazione_pdf:
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Documentazione_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_Documentazione_sheet = single_Documentazione_pdf_sheet(records[i])
            elements.append(single_Documentazione_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Documentazione.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Documentazionesheet, 'it'))
        f.close()
    def build_Documentazione_sheets_de(self, records):
        self._build_Documentazione_sheets_lang(records, 'de', lambda sheet: sheet.create_sheet_de())

    def build_Documentazione_sheets_en(self, records):
        self._build_Documentazione_sheets_lang(records, 'en', lambda sheet: sheet.create_sheet_en())

    def build_Documentazione_sheets_pl(self, records):
        self._build_Documentazione_sheets_lang(records, 'pl', lambda sheet: sheet.create_sheet_pl())

    def build_Documentazione_sheets_ar(self, records):
        self._build_Documentazione_sheets_lang(records, 'ar', lambda sheet: sheet.create_sheet_ar())

    def build_Documentazione_sheets_fr(self, records):
        self._build_Documentazione_sheets_lang(records, 'fr', lambda sheet: sheet.create_sheet_fr())

    def build_Documentazione_sheets_es(self, records):
        self._build_Documentazione_sheets_lang(records, 'es', lambda sheet: sheet.create_sheet_es())

    def build_Documentazione_sheets_ca(self, records):
        self._build_Documentazione_sheets_lang(records, 'ca', lambda sheet: sheet.create_sheet_ca())

    def build_Documentazione_sheets_ro(self, records):
        self._build_Documentazione_sheets_lang(records, 'ro', lambda sheet: sheet.create_sheet_ro())

    def build_Documentazione_sheets_pt(self, records):
        self._build_Documentazione_sheets_lang(records, 'pt', lambda sheet: sheet.create_sheet_pt())

    def build_Documentazione_sheets_el(self, records):
        self._build_Documentazione_sheets_lang(records, 'el', lambda sheet: sheet.create_sheet_el())

    def _build_Documentazione_sheets_lang(self, records, lang, make_sheet):
        lang = label_lang(lang)
        T = DOC_LABELS[lang]
        elements = []
        for i in range(len(records)):
            single_Documentazione_sheet = single_Documentazione_pdf_sheet(records[i])
            elements.append(make_sheet(single_Documentazione_sheet))
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_sheet'])
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Documentazionesheet, lang))
        f.close()   
    def build_Documentazione_sheets_blank(self, lang):
        """Blank documentation sheet to fill in by hand (15 Dec 2026): the
        sheet of ``lang`` with every field empty, no date; the notes take the
        free height, every other field at least one handwritten line.
        Written as «<sheet>_<blank>.pdf»; returns the path."""
        from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, blank_record, write_blank_pdf
        from .pdf_lang_builder import pdf_builder, pdf_lang
        lang = pdf_lang(lang)
        sheet = single_Documentazione_pdf_sheet(blank_record(9))
        sheet.datestrfdate = lambda: ''
        if lang == 'it':
            table, name = sheet.create_sheet(), 'Scheda Documentazione.pdf'
        else:
            lang = label_lang(lang)
            table, name = pdf_builder(sheet, 'create_sheet', lang)(), DOC_LABELS[lang]['file_sheet']
        page = FillFrame([table], [Grow(rows=(3,), floor=HAND_LINE + 14.5)])
        return write_blank_pdf(self.PDF_path, name, lang, [page],
                               lang_canvas(NumberedCanvas_Documentazionesheet, lang))

    def build_index_Documentazione(self, records, sito):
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
        lst.append(Paragraph("<b>ELENCO DOCUMENTAZIONE</b><br/><b>Scavo: %s</b>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Documentazione_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [100, 100, 60, 60, 60, 150]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Documentazione.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Documentazioneindex, 'it'))

        f.close()
    def build_index_Documentazione_de(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'de', lambda row: row.getTable_de())

    def build_index_Documentazione_en(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'en', lambda row: row.getTable_en())

    def build_index_Documentazione_pl(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'pl', lambda row: row.getTable_pl())

    def build_index_Documentazione_ar(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'ar', lambda row: row.getTable_ar())

    def build_index_Documentazione_fr(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'fr', lambda row: row.getTable_fr())

    def build_index_Documentazione_es(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'es', lambda row: row.getTable_es())

    def build_index_Documentazione_ca(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'ca', lambda row: row.getTable_ca())

    def build_index_Documentazione_ro(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'ro', lambda row: row.getTable_ro())

    def build_index_Documentazione_pt(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'pt', lambda row: row.getTable_pt())

    def build_index_Documentazione_el(self, records, sito):
        self._build_index_Documentazione_lang(records, sito, 'el', lambda row: row.getTable_el())

    def _build_index_Documentazione_lang(self, records, sito, lang, make_row):
        lang = label_lang(lang)
        T = DOC_LABELS[lang]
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
        lst.append(P(T['index_title'] % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Documentazione_index_pdf_sheet(records[i])
            table_data.append(make_row(exp_index))

        styles = exp_index.makeStyles()
        colWidths = [100, 100, 60, 60, 60, 150]
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_index'])
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Documentazioneindex, lang))

        f.close()

