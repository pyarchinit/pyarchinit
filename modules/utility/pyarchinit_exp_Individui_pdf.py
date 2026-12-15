
#! /usr/bin/env python
# -*- coding: utf-8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
                             -------------------
    begin                : 2007-12-01
    copyright            : (C) 2008 by Luca Mandolesi; Enzo Cocca <enzo.ccc@gmail.com>
    email                : mandoluca at gmail.com
 ***************************************************************************/

/***************************************************************************
 *                                                                                                                 *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

from datetime import date
from html import escape

from .pdf_page_label import page_label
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


class NumberedCanvas_Individuisheet(canvas.Canvas):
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
                             page_label(self._pageNumber, page_count))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_Individuiindex(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def define_position(self, pos):
        self.page_position(pos)

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        # add page info to each page (page x of y)
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont("Cambria", 5)
        self.drawRightString(270 * mm, 10 * mm,
                             page_label(self._pageNumber, page_count))  # scheda us verticale 200mm x 20 mm


class Individui_index_pdf_sheet(object):
    def __init__(self, data):
        self.area = data[1]
        self.us = data[2]
        self.nr_individuo = data[3]
        self.sesso = data[6]
        self.eta_min = data[7]
        self.eta_max = data[8]
        self.classi_eta = data[9]
        self.sigla_struttura=data[11]
        self.nr_struttura=data[12]
        

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        # self.unzip_rapporti_stratigrafici()

        individuo = Paragraph("<b>N° individuo</b><br/>" + _esc(self.nr_individuo), styNormal)
        sigla = Paragraph("<b>Struttura</b><br/>" + _esc(self.sigla_struttura) +'-'+ _esc(self.nr_struttura), styNormal)
        
        if self.area == None:
            area = Paragraph("<b>Area</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>US</b><br/>", styNormal)
        else:
            us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)

        if self.eta_min == "None":
            eta_min = Paragraph("<b>Età min.</b><br/>", styNormal)
        else:
            eta_min = Paragraph("<b>Età min.</b><br/>" + _esc(self.eta_min), styNormal)

        if self.eta_max == "None":
            eta_max = Paragraph("<b>Età max.</b><br/>", styNormal)
        else:
            eta_max = Paragraph("<b>Età max.</b><br/>" + _esc(self.eta_max), styNormal)

        if self.classi_eta == None:
            classi_eta = Paragraph("<b>Classi età</b><br/>", styNormal)
        else:
            classi_eta = Paragraph("<b>Classi età</b><br/>" + _esc(self.classi_eta), styNormal)

        data = [individuo,
                sigla,
                area,
                us,
                eta_min,
                eta_max,
                classi_eta]

        return data
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        # self.unzip_rapporti_stratigrafici()

        individuo = Paragraph("<b>Nr Individuel</b><br/>" + _esc(self.nr_individuo), styNormal)

        if self.area == None:
            area = Paragraph("<b>Areal</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Areal</b><br/>" + _esc(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>SE</b><br/>", styNormal)
        else:
            us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)

        if self.eta_min == "None":
            eta_min = Paragraph("<b>Schätzung des Todesalters  min</b><br/>", styNormal)
        else:
            eta_min = Paragraph("<b>Schätzung des Todesalters  min</b><br/>" + _esc(self.eta_min), styNormal)

        if self.eta_max == "None":
            eta_max = Paragraph("<b>Schätzung des Todesalters  max</b><br/>", styNormal)
        else:
            eta_max = Paragraph("<b>Schätzung des Todesalters  max</b><br/>" + _esc(self.eta_max), styNormal)

        if self.classi_eta == None:
            classi_eta = Paragraph("<b>Altersklassen</b><br/>", styNormal)
        else:
            classi_eta = Paragraph("<b>Altersklassen</b><br/>" + _esc(self.classi_eta), styNormal)

        data = [individuo,
                area,
                us,
                eta_min,
                eta_max,
                classi_eta]

        return data
    #: column labels of the English list and of the Polish one (same layout)
    TABLE_LABELS = {
        'en': {"individual": "Individal Nr.", "area": "Area", "su": "SU", "age_min": "Age min.",
               "age_max": "Age max.", "age_class": "Class Age"},
        'pl': {"individual": "Nr osobnika", "area": "Obszar", "su": "JS", "age_min": "Wiek min.",
               "age_max": "Wiek maks.", "age_class": "Klasa wieku"},
    }

    def getTable_pl(self):
        return self.getTable_en('pl')

    def getTable_en(self, lang='en'):
        L = self.TABLE_LABELS[lang]
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        # self.unzip_rapporti_stratigrafici()

        individuo = Paragraph("<b>%s</b><br/>" % L["individual"] + _esc(self.nr_individuo), styNormal)

        if self.area == None:
            area = Paragraph("<b>%s</b><br/>" % L["area"], styNormal)
        else:
            area = Paragraph("<b>%s</b><br/>" % L["area"] + _esc(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>%s</b><br/>" % L["su"], styNormal)
        else:
            us = Paragraph("<b>%s</b><br/>" % L["su"] + _esc(self.us), styNormal)

        if self.eta_min == "None":
            eta_min = Paragraph("<b>%s</b><br/>" % L["age_min"], styNormal)
        else:
            eta_min = Paragraph("<b>%s</b><br/>" % L["age_min"] + _esc(self.eta_min), styNormal)

        if self.eta_max == "None":
            eta_max = Paragraph("<b>%s</b><br/>" % L["age_max"], styNormal)
        else:
            eta_max = Paragraph("<b>%s</b><br/>" % L["age_max"] + _esc(self.eta_max), styNormal)

        if self.classi_eta == None:
            classi_eta = Paragraph("<b>%s</b><br/>" % L["age_class"], styNormal)
        else:
            classi_eta = Paragraph("<b>%s</b><br/>" % L["age_class"] + _esc(self.classi_eta), styNormal)

        data = [individuo,
                area,
                us,
                eta_min,
                eta_max,
                classi_eta]

        return data 
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class single_Individui_pdf_sheet(object):
    def __init__(self, data):
        self.sito = data[0]
        self.area = data[1]
        self.us = data[2]
        self.nr_individuo = data[3]
        self.data_schedatura = data[4]
        self.schedatore = data[5]
        self.sesso = data[6]
        self.eta_min = data[7]
        self.eta_max = data[8]
        self.classi_eta = data[9]
        self.osservazioni = data[10]
        self.sigla_struttura = data[11]
        self.nr_struttura = data[12]
        self.completo = data[13]
        self.disturbato = data[14]
        self.connessione = data[15]
        self.lunghezza_scheletro = data[16]
        self.posizione_scheletro = data[17]
        self.posizione_cranio = data[18]
        self.posizione_arti_sup = data[19]
        self.posizione_arti_inf = data[20]
        self.orientamento_asse = data[21]
        self.orientamento_azimut = data[22]
        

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
        styNormal.fontName='Cambria'
        styNormal.fontSize= 7
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontName='Cambria'
        styDescrizione.fontSize=7
        """
        #format labels
        self.id_scheda_ind = data[0]
        self.sito = data[1]
        self.area = data[2]
        self.us = data[3]
        self.nr_individuo = data[4]
        self.data_schedatura = data[5]
        self.schedatore = data[6]
        self.sesso = data[7]
        self.eta_min = data[8]
        self.eta_max =  data[9]
        self.classi_eta = data[10]
        self.osservazioni = data[11]
        """
        # 0 row
        intestazione = Paragraph("<b>SCHEDA INDIVIDUI</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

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
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)
        nr_inventario = Paragraph("<b>N° Individuo</b><br/>" + _esc(self.nr_individuo), styNormal)

        # 2 row
        sesso = Paragraph("<b>Sesso</b><br/>" + _esc(self.sesso), styNormal)

        if str(self.eta_min) == "None":
            eta_min = Paragraph("<b>Eta' minima</b><br/>", styNormal)
        else:
            eta_min = Paragraph("<b>Eta' minima</b><br/>" + _esc(self.eta_min), styNormal)

        if str(self.eta_max) == "None":
            eta_max = Paragraph("<b>Eta' massima</b><br/>", styNormal)
        else:
            eta_max = Paragraph("<b>Eta' massima</b><br/>" + _esc(self.eta_max), styNormal)
        if str(self.orientamento_azimut) == "None" or None:
            orientamento_azimut = Paragraph("<b>Orientamento azimut</b><br/>", styNormal)
        else:
            orientamento_azimut = Paragraph("<b>Orientamento azimut</b><br/>" + _esc(self.orientamento_azimut), styNormal)
        if str(self.lunghezza_scheletro) == "None" or None:
            lunghezza_scheletro = Paragraph("<b>Lunghezza scheletro</b><br/>", styNormal)
        else:
            lunghezza_scheletro = Paragraph("<b>Lunghezza scheletro</b><br/>" + _esc(self.lunghezza_scheletro), styNormal)
        
        
        
        classi_eta_string = _esc(self.classi_eta)
        # classi_eta = Paragraph(classi_eta_string, styNormal)
        classi_eta = Paragraph("<b>Classi di eta'</b><br/>" + classi_eta_string, styNormal)

        # 4 row
        osservazioni = ''
        try:
            osservazioni = Paragraph("<b>Osservazioni</b><br/>" + _esc(self.osservazioni), styDescrizione)
        except:
            pass

            # 12 row
        data_schedatura = Paragraph("<b>Data schedatura</b><br/>" + _esc(self.data_schedatura), styNormal)
        schedatore = Paragraph("<b>Schedatore</b><br/>" + _esc(self.schedatore), styNormal)
        sigla_struttura = Paragraph("<b>Sigla struttura</b><br/>" + _esc(self.sigla_struttura), styNormal)
        nr_struttura = Paragraph("<b>N° Struttura</b><br/>" + _esc(self.nr_struttura), styNormal)
        completo = Paragraph("<b>Completo</b><br/>" + _esc(self.completo), styNormal)
        disturbato = Paragraph("<b>Disturbato</b><br/>" + _esc(self.disturbato), styNormal)
        connessione = Paragraph("<b>In connessione</b><br/>" + _esc(self.connessione), styNormal)
        lunghezza_scheletro = Paragraph("<b>Lunghezza scheletro</b><br/>" + _esc(self.lunghezza_scheletro), styNormal)
        posizione_scheletro = Paragraph("<b>Posizione scheletro</b><br/>" + _esc(self.posizione_scheletro), styNormal)
        posizione_cranio = Paragraph("<b>Posizione cranio</b><br/>" + _esc(self.posizione_cranio), styNormal)
        posizione_arti_sup = Paragraph("<b>Posizione arti superiori</b><br/>" + _esc(self.posizione_arti_sup), styNormal)
        posizione_arti_inf = Paragraph("<b>Posizione arti inferiori</b><br/>" + _esc(self.posizione_arti_inf), styNormal)
        orientamento_asse = Paragraph("<b>Orientamento asse</b><br/>" + _esc(self.orientamento_asse), styNormal)
        orientamento_azimut = Paragraph("<b>Orientamento azimut</b><br/>" + _esc(self.orientamento_azimut), styNormal)
        
        
        
        
        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 1 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 2row ok
            [sesso, '01', '02', eta_min, '04', '05', eta_max, '07', '08', '09'],  # 3row ok
            [classi_eta, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            
            [sigla_struttura, '01', '02', '03', nr_struttura, '05', '06', '07', '08', '09'],  # 4 row ok
            [completo, '01', '02', disturbato, '04', '05', connessione, '07', lunghezza_scheletro, '09'],  # 4 row ok
            [posizione_scheletro, '01', '02', '03', '04', posizione_cranio, '06', '07', '08', '09'],  # 4 row ok
            [posizione_arti_sup, '01', '02', '03', '04', posizione_arti_inf, '06', '07', '08', '09'],  
            [orientamento_asse, '01', '02', '03', '04', orientamento_azimut, '06', '07', '08', '09'],  
            
            [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [data_schedatura, '01', '02', '03', '04', '05', schedatore, '07', '08', '09']  # 5 row ok
            # ['https://sites.google.com/site/pyarchinit/', '01', '02', '03', '04','05', '06', '07','08', '09'] #6 row
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione2

            # 1 row
            ('SPAN', (0, 1), (9, 1)),  # sito

            # 2 row
            ('SPAN', (0, 2), (2, 2)),  # area
            ('SPAN', (3, 2), (5, 2)),  # us
            ('SPAN', (6, 2), (9, 2)),  # nr_inventario

            # 2 row
            ('SPAN', (0, 3), (2, 3)),  # sesso
            ('SPAN', (3, 3), (5, 3)),  # eta_min
            ('SPAN', (6, 3), (9, 3)),  # eta_max
            
            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # classi_eta
            #
            ('SPAN', (0, 5), (3, 5)),  # data_schedatura
            ('SPAN', (4, 5), (9, 5)),  # schedatore

            # 2 row
            ('SPAN', (0, 6), (2, 6)),  # sesso
            ('SPAN', (3, 6), (5, 6)),  # eta_min
            ('SPAN', (6, 6), (7, 6)),  # eta_max
            ('SPAN', (8, 6), (9, 6)),  # eta_max
            
            #
            ('SPAN', (0, 7), (4, 7)),  # data_schedatura
            ('SPAN', (5, 7), (9, 7)),  # schedatore
            
             #
            ('SPAN', (0, 8), (4, 8)),  # data_schedatura
            ('SPAN', (5, 8), (9, 8)),  # schedatore
            
             #
            ('SPAN', (0, 9), (4, 9)),  # data_schedatura
            ('SPAN', (5, 9), (9, 9)),  # schedatore
            
            # 4 row
            ('SPAN', (0, 10), (9, 10)),  # osservazioni

            # 5 row
            ('SPAN', (0, 11), (5, 11)),  # data_schedatura
            ('SPAN', (6, 11), (9, 11)),  # schedatore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t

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

        """
        #format labels
        self.id_scheda_ind = data[0]
        self.sito = data[1]
        self.area = data[2]
        self.us = data[3]
        self.nr_individuo = data[4]
        self.data_schedatura = data[5]
        self.schedatore = data[6]
        self.sesso = data[7]
        self.eta_min = data[8]
        self.eta_max =  data[9]
        self.classi_eta = data[10]
        self.osservazioni = data[11]
        """
        # 0 row
        intestazione = Paragraph("<b>FORMULAR INDIVIDUEL<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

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
        sito = Paragraph("<b>Ausgrabungsstätte</b><br/>" + _esc(self.sito), styNormal)
        area = Paragraph("<b>Areal</b><br/>" + _esc(self.area), styNormal)
        us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)
        nr_inventario = Paragraph("<b>N° Individuel</b><br/>" + _esc(self.nr_individuo), styNormal)

        # 2 row
        sesso = Paragraph("<b>Sesso</b><br/>" + _esc(self.sesso), styNormal)

        if str(self.eta_min) == "None":
            eta_min = Paragraph("<b>Schätzung des Todesalters  min</b><br/>", styNormal)
        else:
            eta_min = Paragraph("<b>Schätzung des Todesalters  min</b><br/>" + _esc(self.eta_min), styNormal)

        if str(self.eta_max) == "None":
            eta_max = Paragraph("<b>Schätzung des Todesalters  max</b><br/>", styNormal)
        else:
            eta_max = Paragraph("<b>Schätzung des Todesalters max</b><br/>" + _esc(self.eta_max), styNormal)

            # 3 row
        classi_eta_string = _esc(self.classi_eta)
        # classi_eta = Paragraph(classi_eta_string, styNormal)
        classi_eta = Paragraph("<b>Altersklassen</b><br/>" + classi_eta_string, styNormal)

        # 4 row
        osservazioni = ''
        try:
            osservazioni = Paragraph("<b>Beobachtungen</b><br/>" + _esc(self.osservazioni), styDescrizione)
        except:
            pass

            # 12 row
        data_schedatura = Paragraph("<b>Datum</b><br/>" + _esc(self.data_schedatura), styNormal)
        schedatore = Paragraph("<b>Physikalische Daten</b><br/>" + _esc(self.schedatore), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 1 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 2row ok
            [sesso, '01', '02', eta_min, '04', '05', eta_max, '07', '08', '09'],  # 3row ok
            [classi_eta, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [data_schedatura, '01', '02', '03', '04', '05', schedatore, '07', '08', '09']  # 5 row ok
            # ['https://sites.google.com/site/pyarchinit/', '01', '02', '03', '04','05', '06', '07','08', '09'] #6 row
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione2

            # 1 row
            ('SPAN', (0, 1), (9, 1)),  # sito

            # 2 row
            ('SPAN', (0, 2), (2, 2)),  # area
            ('SPAN', (3, 2), (5, 2)),  # us
            ('SPAN', (6, 2), (9, 2)),  # nr_inventario

            # 2 row
            ('SPAN', (0, 3), (2, 3)),  # sesso
            ('SPAN', (3, 3), (5, 3)),  # eta_min
            ('SPAN', (6, 3), (9, 3)),  # eta_max
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # classi_eta

            # 4 row
            ('SPAN', (0, 5), (9, 5)),  # osservazioni

            # 5 row
            ('SPAN', (0, 6), (5, 6)),  # data_schedatura
            ('SPAN', (6, 6), (9, 6)),  # schedatore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
    #: labels of the English individual sheet and of the Polish one, which
    #: uses the same layout (14 Dec 2026; Polish printed English before)
    SHEET_LABELS = {
        'en': {"title": "INDIVIDUAL FORM", "site": "Site", "area": "Area", "su": "SU",
               "individual": "Individual Nr.", "sex": "Sex", "age_min": "Age min",
               "age_max": "Age max", "age_class": "Age class", "notes": "Notes",
               "date": "Date", "filler": "Filler"},
        'pl': {"title": "KARTA OSOBNIKA", "site": "Stanowisko", "area": "Obszar", "su": "JS",
               "individual": "Nr osobnika", "sex": "Płeć", "age_min": "Wiek min.",
               "age_max": "Wiek maks.", "age_class": "Klasa wieku", "notes": "Uwagi",
               "date": "Data", "filler": "Autor karty"},
    }

    def create_sheet_pl(self):
        return self.create_sheet_en('pl')

    def create_sheet_en(self, lang='en'):
        L = self.SHEET_LABELS[lang]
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

        """
        #format labels
        self.id_scheda_ind = data[0]
        self.sito = data[1]
        self.area = data[2]
        self.us = data[3]
        self.nr_individuo = data[4]
        self.data_schedatura = data[5]
        self.schedatore = data[6]
        self.sesso = data[7]
        self.eta_min = data[8]
        self.eta_max =  data[9]
        self.classi_eta = data[10]
        self.osservazioni = data[11]
        """
        # 0 row
        intestazione = Paragraph("<b>" + L["title"] + "<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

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
        sito = Paragraph("<b>%s</b><br/>" % L["site"] + _esc(self.sito), styNormal)
        area = Paragraph("<b>%s</b><br/>" % L["area"] + _esc(self.area), styNormal)
        us = Paragraph("<b>%s</b><br/>" % L["su"] + _esc(self.us), styNormal)
        nr_inventario = Paragraph("<b>%s</b><br/>" % L["individual"] + _esc(self.nr_individuo), styNormal)

        # 2 row
        sesso = Paragraph("<b>%s</b><br/>" % L["sex"] + _esc(self.sesso), styNormal)

        if str(self.eta_min) == "None":
            eta_min = Paragraph("<b>%s</b><br/>" % L["age_min"], styNormal)
        else:
            eta_min = Paragraph("<b>%s</b><br/>" % L["age_min"] + _esc(self.eta_min), styNormal)

        if str(self.eta_max) == "None":
            eta_max = Paragraph("<b>%s</b><br/>" % L["age_max"], styNormal)
        else:
            eta_max = Paragraph("<b>%s</b><br/>" % L["age_max"] + _esc(self.eta_max), styNormal)

            # 3 row
        classi_eta_string = _esc(self.classi_eta)
        # classi_eta = Paragraph(classi_eta_string, styNormal)
        classi_eta = Paragraph("<b>%s</b><br/>" % L["age_class"] + classi_eta_string, styNormal)

        # 4 row
        osservazioni = ''
        try:
            osservazioni = Paragraph("<b>%s</b><br/>" % L["notes"] + _esc(self.osservazioni), styDescrizione)
        except:
            pass

            # 12 row
        data_schedatura = Paragraph("<b>%s</b><br/>" % L["date"] + _esc(self.data_schedatura), styNormal)
        schedatore = Paragraph("<b>%s</b><br/>" % L["filler"] + _esc(self.schedatore), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 1 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 2row ok
            [sesso, '01', '02', eta_min, '04', '05', eta_max, '07', '08', '09'],  # 3row ok
            [classi_eta, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [data_schedatura, '01', '02', '03', '04', '05', schedatore, '07', '08', '09']  # 5 row ok
            # ['https://sites.google.com/site/pyarchinit/', '01', '02', '03', '04','05', '06', '07','08', '09'] #6 row
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione2

            # 1 row
            ('SPAN', (0, 1), (9, 1)),  # sito

            # 2 row
            ('SPAN', (0, 2), (2, 2)),  # area
            ('SPAN', (3, 2), (5, 2)),  # us
            ('SPAN', (6, 2), (9, 2)),  # nr_inventario

            # 2 row
            ('SPAN', (0, 3), (2, 3)),  # sesso
            ('SPAN', (3, 3), (5, 3)),  # eta_min
            ('SPAN', (6, 3), (9, 3)),  # eta_max
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # classi_eta

            # 4 row
            ('SPAN', (0, 5), (9, 5)),  # osservazioni

            # 5 row
            ('SPAN', (0, 6), (5, 6)),  # data_schedatura
            ('SPAN', (6, 6), (9, 6)),  # schedatore

            ('VALIGN', (0, 0), (-1, -1), 'TOP')
        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t    
class generate_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Individui_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_individui_sheet = single_Individui_pdf_sheet(records[i])
            elements.append(single_individui_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Individui.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_Individuisheet)
        f.close()
    def build_Individui_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_individui_sheet = single_Individui_pdf_sheet(records[i])
            elements.append(single_individui_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Formular_individuel.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_Individuisheet)
        f.close()
    def build_Individui_sheets_pl(self, records):
        return self.build_Individui_sheets_en(records, 'pl')

    def build_Individui_sheets_en(self, records, lang='en'):
        elements = []
        for i in range(len(records)):
            single_individui_sheet = single_Individui_pdf_sheet(records[i])
            elements.append(single_individui_sheet.create_sheet_en(lang))
            elements.append(PageBreak())
        name = {'en': 'Individual_form.pdf', 'pl': 'Karta_osobnika.pdf'}[lang]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, name)
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_Individuisheet)
        f.close()

    def build_index_individui(self, records, sito):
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
        lst.append(Paragraph("<b>ELENCO INDIVIDUI</b><br/><b>Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Individui_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [100, 60, 60, 60, 60, 60,60]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Individui.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=NumberedCanvas_Individuiindex)

        f.close()
    def build_index_individui_de(self, records, sito):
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
        lst.append(Paragraph("<b>LISTE INDIVIDUEL</b><br/><b>Ausgrabungsstätte: %s, Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Individui_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 60, 60, 60, 250]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'liste_individuel.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=NumberedCanvas_Individuiindex)

        f.close()
    #: heading and file name of the English list and of the Polish one
    _INDEX_TEXT = {
        'en': ("<b>INDIVIDUAL LIST</b><br/><b>Site: %s, Date: %s</b>", 'individual_list.pdf'),
        'pl': ("<b>WYKAZ OSOBNIKÓW</b><br/><b>Stanowisko: %s, Data: %s</b>", 'Wykaz_osobnikow.pdf'),
    }

    def build_index_individui_pl(self, records, sito):
        return self.build_index_individui_en(records, sito, 'pl')

    def build_index_individui_en(self, records, sito, lang='en'):
        heading, file_name = self._INDEX_TEXT[lang]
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
        lst.append(Paragraph(heading % (escape(str(sito), quote=False), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Individui_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_en(lang))

        styles = exp_index.makeStyles()
        colWidths = [60, 60, 60, 60, 60, 250]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, file_name)
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=NumberedCanvas_Individuiindex)

        f.close()

    # One entry point per export, for every UI language (14 Dec 2026):
    # before, only Italian worked (en/de called the SU export with the
    # wrong records, the others did nothing). it/de/en layouts, Polish
    # labels on the English one; English for the other languages.
    _LANG_SUFFIX = {'it': '', 'de': '_de', 'en': '_en', 'pl': '_pl'}

    def _suffix(self, lang):
        return self._LANG_SUFFIX.get(str(lang or 'en')[:2].lower(), '_en')

    def build_Individui_sheets_lang(self, records, lang):
        return getattr(self, 'build_Individui_sheets' + self._suffix(lang))(records)

    def build_index_individui_lang(self, records, sito, lang):
        return getattr(self, 'build_index_individui' + self._suffix(lang))(records, sito)
