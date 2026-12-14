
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
from datetime import date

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
from qgis.core import QgsSettings
from .pyarchinit_OS_utility import *
from ..db.pyarchinit_utility import Utility
from ..db.pyarchinit_conn_strings import Connection

class NumberedCanvas_TOMBAsheet(canvas.Canvas):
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
                             "Pag. %d di %d" % (self._pageNumber, page_count))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_TOMBAindex(canvas.Canvas):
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
                             "Pag. %d di %d" % (self._pageNumber, page_count))  # scheda us verticale 200mm x 20 mm


class Tomba_index_pdf_sheet(object):
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    
    def __init__(self, data):
        self.nr_scheda_taf = data[1]
        self.sigla_struttura = data[2]
        self.nr_struttura = data[3]
        self.nr_individuo = data[4]
        self.rito = data[5]
        self.tipo_contenitore_resti = data[13]
        self.deposizione = data[14]
        self.sepoltura = data[15]
        self.materiali = data[17]
        # self.completo_si_no = data[24]
        # self.disturbato_si_no = data[25]
        # self.in_connessione_si_no = data[26]
        self.periodo_iniziale = data[19]
        self.fase_iniziale = data[20]
        self.periodo_finale = data[21]
        self.fase_finale = data[22]
        self.datazione_estesa = data[23]
    
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        

        num_scheda = Paragraph("<b>N° scheda</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_struttura = Paragraph("<b>Sigla struttura</b><br/>" + str(self.sigla_struttura)+'-'+ str(self.nr_struttura), styNormal)

        #numero_struttura = Paragraph("<b>N° Struttura</b><br/>" + str(self.nr_struttura), styNormal)

        numero_individuo = Paragraph("<b>N° individuo</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Rito</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Rito</b><br/>" + str(self.rito), styNormal)

        if self.tipo_contenitore_resti == None:
            tipo_contenitore_resti = Paragraph("<b>Tipo contenitore resti</b><br/>", styNormal)
        else:
            tipo_contenitore_resti = Paragraph("<b>Tipo contenitore resti</b><br/>" + str(self.tipo_contenitore_resti),
                                               styNormal)

        if self.deposizione == None:
            deposizione = Paragraph("<b>Tipo deposizione</b><br/>", styNormal)
        else:
            deposizione = Paragraph("<b>Tipo deposizione</b><br/>" + str(self.deposizione), styNormal)

        if self.sepoltura == None:
            sepoltura = Paragraph("<b>Tipo sepoltura</b><br/>", styNormal)
        else:
            sepoltura = Paragraph("<b>Tipo sepoltura</b><br/>" + str(self.sepoltura), styNormal)
        
        materiali = ''
        if self.materiali and eval(self.materiali):
            for i in (eval(self.materiali) if self.materiali else []):  # gigi
                if materiali == '':
                    try:
                        materiali += ("N° ind: %s- Rif RA: %s - Materiale: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
                else:
                    try:
                        materiali += ("N° ind: %s- Rif RA: %s - Materiale: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
        
        materiali = Paragraph("<b> Individuo e corredo</b><br/>" + str(materiali), styNormal)

        
        if self.periodo_iniziale == None:
            periodo_iniziale = Paragraph("<b>Periodo iniziale</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Periodo iniziale</b><br/>" + self.periodo_iniziale, styNormal)

        if self.fase_iniziale == None:
            fase_iniziale = Paragraph("<b>Fase inziale</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Fase iniziale</b><br/>" + self.fase_iniziale, styNormal)

        if self.periodo_finale == None:
            periodo_finale = Paragraph("<b>Periodo finale</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Periodo finale</b><br/>" + self.periodo_finale, styNormal)

        if self.fase_finale == None:
            fase_finale = Paragraph("<b>Fase finale</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Fase finale</b><br/>" + self.fase_finale, styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Datazione</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Datazione</b><br/>" + self.datazione_estesa, styNormal)

        data = [num_scheda,
                sigla_struttura,
                rito,
                sepoltura,
                deposizione,
                datazione_estesa,
                materiali]

        return data
    
    def getTable_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        

        num_scheda = Paragraph("<b>N° Form</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_struttura = Paragraph("<b>Structure code</b><br/>" + str(self.sigla_struttura)+'-'+ str(self.nr_struttura), styNormal)

        #numero_struttura = Paragraph("<b>N° Struttura</b><br/>" + str(self.nr_struttura), styNormal)

        numero_individuo = Paragraph("<b>N° Ind</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Rite</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Rite</b><br/>" + str(self.rito), styNormal)

        if self.tipo_contenitore_resti == None:
            tipo_contenitore_resti = Paragraph("<b>Container type</b><br/>", styNormal)
        else:
            tipo_contenitore_resti = Paragraph("<b>Container type</b><br/>" + str(self.tipo_contenitore_resti),
                                               styNormal)

        if self.deposizione == None:
            deposizione = Paragraph("<b>Deposition type</b><br/>", styNormal)
        else:
            deposizione = Paragraph("<b>Deposition type</b><br/>" + str(self.deposizione), styNormal)

        if self.sepoltura == None:
            sepoltura = Paragraph("<b>Grave type</b><br/>", styNormal)
        else:
            sepoltura = Paragraph("<b>Grave type</b><br/>" + str(self.sepoltura), styNormal)
        
        materiali = ''
        if self.materiali and eval(self.materiali):
            for i in (eval(self.materiali) if self.materiali else []):  # gigi
                if materiali == '':
                    try:
                        materiali += ("N° Ind: %s- Rif AA: %s - Material: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
                else:
                    try:
                        materiali += ("N° Ind: %s- Rif AA: %s - Material: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
        
        materiali = Paragraph("<b> Ind and Equipment</b><br/>" + str(materiali), styNormal)

        
        if self.periodo_iniziale == None:
            periodo_iniziale = Paragraph("<b>Start period</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Start period</b><br/>" + self.periodo_iniziale, styNormal)

        if self.fase_iniziale == None:
            fase_iniziale = Paragraph("<b>Start Phase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Start Phase</b><br/>" + self.fase_iniziale, styNormal)

        if self.periodo_finale == None:
            periodo_finale = Paragraph("<b>Final Period</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Final Period</b><br/>" + self.periodo_finale, styNormal)

        if self.fase_finale == None:
            fase_finale = Paragraph("<b>Final Phase</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Final Phase</b><br/>" + self.fase_finale, styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Dating</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Dating</b><br/>" + self.datazione_estesa, styNormal)

        data = [num_scheda,
                sigla_struttura,
                rito,
                sepoltura,
                deposizione,
                datazione_estesa,
                materiali]

        return data
    
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        

        num_scheda = Paragraph("<b>Kartennummer</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_struttura = Paragraph("<b>Struktur-Code</b><br/>" + str(self.sigla_struttura)+'-'+ str(self.nr_struttura), styNormal)

        #numero_struttura = Paragraph("<b>N° Struttura</b><br/>" + str(self.nr_struttura), styNormal)

        numero_individuo = Paragraph("<b>N° Individuell</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Ritus</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Ritus</b><br/>" + str(self.rito), styNormal)

        if self.tipo_contenitore_resti == None:
            tipo_contenitore_resti = Paragraph("<b>Container typ</b><br/>", styNormal)
        else:
            tipo_contenitore_resti = Paragraph("<b>Container typ</b><br/>" + str(self.tipo_contenitore_resti),
                                               styNormal)

        if self.deposizione == None:
            deposizione = Paragraph("<b>Typ Deposition</b><br/>", styNormal)
        else:
            deposizione = Paragraph("<b>Typ Deposition</b><br/>" + str(self.deposizione), styNormal)

        if self.sepoltura == None:
            sepoltura = Paragraph("<b>Bestattungsart</b><br/>", styNormal)
        else:
            sepoltura = Paragraph("<b>Bestattungsart</b><br/>" + str(self.sepoltura), styNormal)
        
        materiali = ''
        if self.materiali and eval(self.materiali):
            for i in (eval(self.materiali) if self.materiali else []):  # gigi
                if materiali == '':
                    try:
                        materiali += ("N° Ind: %s- Rif EA: %s - Material: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
                else:
                    try:
                        materiali += ("N° Ind: %s- Rif EA: %s - Material: %s<br/>") % (
                        str(i[1]), str(i[0]), str(i[2]))
                    except Exception as e:
                        str(e)
        
        materiali = Paragraph("<b> Individuell und Bausatz</b><br/>" + str(materiali), styNormal)

        
        if self.periodo_iniziale == None:
            periodo_iniziale = Paragraph("<b>Anfangszeit</b><br/>", styNormal)
        else:
            periodo_iniziale = Paragraph("<b>Anfangszeit</b><br/>" + self.periodo_iniziale, styNormal)

        if self.fase_iniziale == None:
            fase_iniziale = Paragraph("<b>Anfangsphase</b><br/>", styNormal)
        else:
            fase_iniziale = Paragraph("<b>Anfangsphase</b><br/>" + self.fase_iniziale, styNormal)

        if self.periodo_finale == None:
            periodo_finale = Paragraph("<b>Letzter Zeitraum</b><br/>", styNormal)
        else:
            periodo_finale = Paragraph("<b>Letzter Zeitraum</b><br/>" + self.periodo_finale, styNormal)

        if self.fase_finale == None:
            fase_finale = Paragraph("<b>Letzte Etappe</b><br/>", styNormal)
        else:
            fase_finale = Paragraph("<b>Letzte Etappe</b><br/>" + self.fase_finale, styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Datum</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Datum</b><br/>" + self.datazione_estesa, styNormal)

        data = [num_scheda,
                sigla_struttura,
                rito,
                sepoltura,
                deposizione,
                datazione_estesa,
                materiali]

        return data
    
    
    
    
    
    
    # def getTable_de(self):
        # styleSheet = getSampleStyleSheet()
        # styNormal = styleSheet['Normal']
        # styNormal.spaceBefore = 20
        # styNormal.spaceAfter = 20
        # styNormal.alignment = 0  # LEFT
        # styNormal.fontSize = 7

        
        # num_scheda = Paragraph("<b>N° Feld</b><br/>" + str(self.nr_scheda_taf), styNormal)

        # sigla_struttura = Paragraph("<b>Strukturcode</b><br/>" + str(self.sigla_struttura), styNormal)

        # numero_struttura = Paragraph("<b>Nr struktur</b><br/>" + str(self.nr_struttura), styNormal)

        # numero_individuo = Paragraph("<b>Nr Individuel</b><br/>" + str(self.nr_individuo), styNormal)

        # if self.rito == None:
            # rito = Paragraph("<b>Ritus</b><br/>", styNormal)
        # else:
            # rito = Paragraph("<b>Ritus</b><br/>" + str(self.rito), styNormal)

        # if self.tipo_contenitore_resti == None:
            # tipo_contenitore_resti = Paragraph("<b>Funeralbehältnisses</b><br/>", styNormal)
        # else:
            # tipo_contenitore_resti = Paragraph("<b>Funeralbehältnisses</b><br/>" + str(self.tipo_contenitore_resti),
                                               # styNormal)

        # if self.orientamento_asse == None:
            # orientamento_asse = Paragraph("<b>Orientierung Achse</b><br/>", styNormal)
        # else:
            # orientamento_asse = Paragraph("<b>Orientierung Achse</b><br/>" + str(self.orientamento_asse), styNormal)

        # if self.orientamento_azimut == None:
            # orientamento_azimut = Paragraph("<b>Azimut</b><br/>", styNormal)
        # else:
            # orientamento_azimut = Paragraph("<b>Azimut</b><br/>" + str(self.orientamento_azimut), styNormal)

        # if self.corredo_presenza == None:
            # corredo_presenza = Paragraph("<b>Grabbeigabe</b><br/>", styNormal)
        # else:
            # corredo_presenza = Paragraph("<b>Grabbeigabe</b><br/>" + self.corredo_presenza, styNormal)

        # if self.completo_si_no == None:
            # completo_si_no = Paragraph("<b>Voll</b><br/>", styNormal)
        # else:
            # completo_si_no = Paragraph("<b>Voll</b><br/>" + self.completo_si_no, styNormal)

        # if self.disturbato_si_no == None:
            # disturbato_si_no = Paragraph("<b>Gestört</b><br/>", styNormal)
        # else:
            # disturbato_si_no = Paragraph("<b>Gestört</b><br/>" + self.disturbato_si_no, styNormal)

        # if self.in_connessione_si_no == None:
            # connessione_si_no = Paragraph("<b>In Verbindung</b><br/>", styNormal)
        # else:
            # connessione_si_no = Paragraph("<b>In Verbindung</b><br/>" + self.in_connessione_si_no, styNormal)

        # if self.periodo_iniziale == None:
            # periodo_iniziale = Paragraph("<b>Anfangszeitraum</b><br/>", styNormal)
        # else:
            # periodo_iniziale = Paragraph("<b>Anfangszeitraum</b><br/>" + self.periodo_iniziale, styNormal)

        # if self.fase_iniziale == None:
            # fase_iniziale = Paragraph("<b>Anfangsphase</b><br/>", styNormal)
        # else:
            # fase_iniziale = Paragraph("<b>Anfangsphase</b><br/>" + self.fase_iniziale, styNormal)

        # if self.periodo_finale == None:
            # periodo_finale = Paragraph("<b>Letzte zeitraum</b><br/>", styNormal)
        # else:
            # periodo_finale = Paragraph("<b>Letzte zeitraum</b><br/>" + self.periodo_finale, styNormal)

        # if self.fase_finale == None:
            # fase_finale = Paragraph("<b>Letzte phase</b><br/>", styNormal)
        # else:
            # fase_finale = Paragraph("<b>Letzte phase</b><br/>" + self.fase_finale, styNormal)

        # if self.datazione_estesa == None:
            # datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>", styNormal)
        # else:
            # datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>" + self.datazione_estesa, styNormal)

        # data = [num_scheda,
                # sigla_struttura,
                # #numero_struttura,
                # numero_individuo,
                # rito,
                # corredo_presenza,
                # completo_si_no,
                # periodo_iniziale,
                # fase_iniziale,
                # periodo_finale,
                # fase_finale]

        # return data
    # def getTable_en(self):
        # styleSheet = getSampleStyleSheet()
        # styNormal = styleSheet['Normal']
        # styNormal.spaceBefore = 20
        # styNormal.spaceAfter = 20
        # styNormal.alignment = 0  # LEFT
        # styNormal.fontSize = 7

        # # self.unzip_rapporti_stratigrafici()

        # num_scheda = Paragraph("<b>Field Nr.</b><br/>" + str(self.nr_scheda_taf), styNormal)

        # sigla_struttura = Paragraph("<b>Structure code</b><br/>" + str(self.sigla_struttura), styNormal)

        # numero_struttura = Paragraph("<b>Structure Nr.</b><br/>" + str(self.nr_struttura), styNormal)

        # numero_individuo = Paragraph("<b>Individual Nr.</b><br/>" + str(self.nr_individuo), styNormal)

        # if self.rito == None:
            # rito = Paragraph("<b>Rite</b><br/>", styNormal)
        # else:
            # rito = Paragraph("<b>Rite</b><br/>" + str(self.rito), styNormal)

        # if self.tipo_contenitore_resti == None:
            # tipo_contenitore_resti = Paragraph("<b>Container type</b><br/>", styNormal)
        # else:
            # tipo_contenitore_resti = Paragraph("<b>Container type</b><br/>" + str(self.tipo_contenitore_resti),
                                               # styNormal)

        # if self.orientamento_asse == None:
            # orientamento_asse = Paragraph("<b>Axes orientation</b><br/>", styNormal)
        # else:
            # orientamento_asse = Paragraph("<b>Axes orientation</b><br/>" + str(self.orientamento_asse), styNormal)

        # if self.orientamento_azimut == None:
            # orientamento_azimut = Paragraph("<b>Azimut</b><br/>", styNormal)
        # else:
            # orientamento_azimut = Paragraph("<b>Azimut</b><br/>" + str(self.orientamento_azimut), styNormal)

        # if self.corredo_presenza == None:
            # corredo_presenza = Paragraph("<b>Trousseau</b><br/>", styNormal)
        # else:
            # corredo_presenza = Paragraph("<b>Trousseau</b><br/>" + self.corredo_presenza, styNormal)

        # if self.completo_si_no == None:
            # completo_si_no = Paragraph("<b>Complete</b><br/>", styNormal)
        # else:
            # completo_si_no = Paragraph("<b>Complete</b><br/>" + self.completo_si_no, styNormal)

        # if self.disturbato_si_no == None:
            # disturbato_si_no = Paragraph("<b>Hampered</b><br/>", styNormal)
        # else:
            # disturbato_si_no = Paragraph("<b>Hampered</b><br/>" + self.disturbato_si_no, styNormal)

        # if self.in_connessione_si_no == None:
            # connessione_si_no = Paragraph("<b>In connection</b><br/>", styNormal)
        # else:
            # connessione_si_no = Paragraph("<b>In connection</b><br/>" + self.in_connessione_si_no, styNormal)

        # if self.periodo_iniziale == None:
            # periodo_iniziale = Paragraph("<b>Start period</b><br/>", styNormal)
        # else:
            # periodo_iniziale = Paragraph("<b>Start period</b><br/>" + self.periodo_iniziale, styNormal)

        # if self.fase_iniziale == None:
            # fase_iniziale = Paragraph("<b>Start phase</b><br/>", styNormal)
        # else:
            # fase_iniziale = Paragraph("<b>Start phase</b><br/>" + self.fase_iniziale, styNormal)

        # if self.periodo_finale == None:
            # periodo_finale = Paragraph("<b>Final period</b><br/>", styNormal)
        # else:
            # periodo_finale = Paragraph("<b>Final period</b><br/>" + self.periodo_finale, styNormal)

        # if self.fase_finale == None:
            # fase_finale = Paragraph("<b>Final phase</b><br/>", styNormal)
        # else:
            # fase_finale = Paragraph("<b>Final phase</b><br/>" + self.fase_finale, styNormal)

        # if self.datazione_estesa == None:
            # datazione_estesa = Paragraph("<b>Litteral datation</b><br/>", styNormal)
        # else:
            # datazione_estesa = Paragraph("<b>Litteral datation</b><br/>" + self.datazione_estesa, styNormal)

        # data = [num_scheda,
                # sigla_struttura,
                # numero_struttura,
                # numero_individuo,
                # rito,
                # corredo_tipo,
                # datazaione_estesa]

        # return data
    
    
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class Tomba_index_II_pdf_sheet(object):
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    PU = Utility()
    # this model includes str.n., area/sett, descrizione, rito
    # corredo,orient., UUSS/UUSSMM, quotemax, misure, datazione

    us_ind_print = ''
    us_str_print = ''
    us_ind_list = ''
    us_str_list = ''

    def __init__(self, data):
        self.nr_scheda_taf = data[1]
        self.sigla_struttura = data[2]
        self.nr_struttura = data[3]
        self.nr_individuo = data[4]
        self.rito = data[5]
        self.corredo_presenza = data[16]
        self.orientamento_asse = data[14]
        self.orientamento_azimut = data[15]

        try:
            self.us_ind_list = data[28]
            self.us_str_list = data[29]
        except:
            pass

        self.quota_min_strutt = data[26]
        self.quota_max_strutt = data[27]
        self.misure_tomba = data[24]
        self.datazione_estesa = data[23]

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        # self.unzip_rapporti_stratigrafici()

        num_scheda = Paragraph("<b>N° scheda</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_num_struttura = Paragraph("<b>Sigla str.</b><br/>" + str(self.sigla_struttura) +'-'+ str(self.nr_struttura),
                                        styNormal)

        numero_individuo = Paragraph("<b>N° ind</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Rito</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Rito</b><br/>" + str(self.rito), styNormal)

        if self.corredo_presenza == None:
            corredo_presenza = Paragraph("<b>Corredo</b><br/>", styNormal)
        else:
            corredo_presenza = Paragraph("<b>Corredo</b><br/>" + str(self.corredo_presenza), styNormal)

        if self.orientamento_asse == None:
            orientamento_asse = Paragraph("<b>Asse</b><br/>", styNormal)
        else:
            orientamento_asse = Paragraph("<b>Asse</b><br/>" + str(self.orientamento_asse), styNormal)

        if str(self.orientamento_azimut) == "None":
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>", styNormal)
        else:
            orientamento_azimut_conv = self.PU.conversione_numeri(self.orientamento_azimut)
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>" + orientamento_azimut_conv + "°", styNormal)

        if self.us_ind_list:
            us_ind_temp = ""
            for us_ind in self.us_ind_list:
                if us_ind_temp == '':
                    us_ind_temp = '%s/%s' % (us_ind[1], us_ind[2])
                else:
                    us_ind_temp += ',<br/>' + '%s/%s' % (us_ind[1], us_ind[2])

            self.us_ind_print = Paragraph("<b>US ind.<br/>(Area/US)</b><br/>" + str(us_ind_temp) + "<br/>", styNormal)
        else:
            self.us_ind_print = Paragraph("<b>US ind.<br/>(Area/US)</b><br/>", styNormal)

        if self.us_str_list:
            us_str_temp = ""
            for us_str in self.us_str_list:
                if us_str_temp == '':
                    us_str_temp = 'Area: %s - US: %s' % (us_str[1], us_str[2])
                else:
                    us_str_temp += ',<br/>' + 'Area: %s - US: %s' % (us_str[1], us_str[2])

            self.us_str_print = Paragraph("<b>Riferimento US strutture</b><br/>" + str(us_str_temp) + "<br/>", styNormal)
        else:
            self.us_str_print = Paragraph("<b>Riferimento US strutture</b><br/>", styNormal)

        quota_min_max = Paragraph("<b>Quota Min-max:</b><br/>" + self.quota_min_strutt + "-" + self.quota_max_strutt,
                                  styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Datazione</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Datazione</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [num_scheda,
                sigla_num_struttura,
                numero_individuo,
                self.us_str_print,
                quota_min_max,
                datazione_estesa]

        return data
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        num_scheda = Paragraph("<b>N° Feld</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_num_struttura = Paragraph("<b>Strukturcode</b><br/>" + str(self.sigla_struttura) + str(self.nr_struttura),
                                        styNormal)

        numero_individuo = Paragraph("<b>Nr Individuel</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Ritus</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Ritus</b><br/>" + str(self.rito), styNormal)

        if self.corredo_presenza == None:
            corredo_presenza = Paragraph("<b>Grabbeigabe</b><br/>", styNormal)
        else:
            corredo_presenza = Paragraph("<b>Grabbeigabe</b><br/>" + str(self.corredo_presenza), styNormal)

        if self.orientamento_asse == None:
            orientamento_asse = Paragraph("<b>Achse</b><br/>", styNormal)
        else:
            orientamento_asse = Paragraph("<b>Achse</b><br/>" + str(self.orientamento_asse), styNormal)

        if str(self.orientamento_azimut) == "None":
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>", styNormal)
        else:
            orientamento_azimut_conv = self.PU.conversione_numeri(self.orientamento_azimut)
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>" + orientamento_azimut_conv + "°", styNormal)

        if self.us_ind_list:
            us_ind_temp = ""
            for us_ind in self.us_ind_list:
                if us_ind_temp == '':
                    us_ind_temp = '%s/%s' % (us_ind[1], us_ind[2])
                else:
                    us_ind_temp += ',<br/>' + '%s/%s' % (us_ind[1], us_ind[2])

            self.us_ind_print = Paragraph("<b>SE Ind.<br/>(Areal/SE)</b><br/>" + str(us_ind_temp) + "<br/>", styNormal)
        else:
            self.us_ind_print = Paragraph("<b>SE Ind.<br/>(Areal/SE)</b><br/>", styNormal)

        if self.us_str_list:
            us_str_temp = ""
            for us_str in self.us_str_list:
                if us_str_temp == '':
                    us_str_temp = '%s/%s' % (us_str[1], us_str[2])
                else:
                    us_str_temp += ',<br/>' + '%s/%s' % (us_str[1], us_str[2])

            self.us_str_print = Paragraph("<b>SE Str<br/>(Areal/SE)</b><br/>" + str(us_str_temp) + "<br/>", styNormal)
        else:
            self.us_str_print = Paragraph("<b>SE Str<br/>(Areal/SE)</b><br/>", styNormal)

        quota_min_max = Paragraph("<b>Höhe Min-max:</b><br/>" + self.quota_min_strutt + "-" + self.quota_max_strutt,
                                  styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Erweiterte Datierung</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [num_scheda,
                sigla_num_struttura,
                numero_individuo,
                rito,
                corredo_presenza,
                orientamento_asse,
                orientamento_azimut,
                self.us_ind_print,
                self.us_str_print,
                quota_min_max,
                datazione_estesa]

        return data
    
    def getTable_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7

        # self.unzip_rapporti_stratigrafici()

        num_scheda = Paragraph("<b>Field Nr.</b><br/>" + str(self.nr_scheda_taf), styNormal)

        sigla_num_struttura = Paragraph("<b>Structure code</b><br/>" + str(self.sigla_struttura) + str(self.nr_struttura),
                                        styNormal)

        numero_individuo = Paragraph("<b>Individual Nr.</b><br/>" + str(self.nr_individuo), styNormal)

        if self.rito == None:
            rito = Paragraph("<b>Rite</b><br/>", styNormal)
        else:
            rito = Paragraph("<b>Rite</b><br/>" + str(self.rito), styNormal)

        if self.corredo_presenza == None:
            corredo_presenza = Paragraph("<b>Trousseau</b><br/>", styNormal)
        else:
            corredo_presenza = Paragraph("<b>Trousseau</b><br/>" + str(self.corredo_presenza), styNormal)

        if self.orientamento_asse == None:
            orientamento_asse = Paragraph("<b>Axes</b><br/>", styNormal)
        else:
            orientamento_asse = Paragraph("<b>Axes</b><br/>" + str(self.orientamento_asse), styNormal)

        if str(self.orientamento_azimut) == "None":
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>", styNormal)
        else:
            orientamento_azimut_conv = self.PU.conversione_numeri(self.orientamento_azimut)
            orientamento_azimut = Paragraph("<b>Azimut</b><br/>" + orientamento_azimut_conv + "°", styNormal)

        if self.us_ind_list:
            us_ind_temp = ""
            for us_ind in self.us_ind_list:
                if us_ind_temp == '':
                    us_ind_temp = '%s/%s' % (us_ind[1], us_ind[2])
                else:
                    us_ind_temp += ',<br/>' + '%s/%s' % (us_ind[1], us_ind[2])

            self.us_ind_print = Paragraph("<b>SU Ind.<br/>(Area/SU)</b><br/>" + str(us_ind_temp) + "<br/>", styNormal)
        else:
            self.us_ind_print = Paragraph("<b>US Ind.<br/>(Area/US)</b><br/>", styNormal)

        if self.us_str_list:
            us_str_temp = ""
            for us_str in self.us_str_list:
                if us_str_temp == '':
                    us_str_temp = '%s/%s' % (us_str[1], us_str[2])
                else:
                    us_str_temp += ',<br/>' + '%s/%s' % (us_str[1], us_str[2])

            self.us_str_print = Paragraph("<b>SU Str<br/>(Area/SU)</b><br/>" + str(us_str_temp) + "<br/>", styNormal)
        else:
            self.us_str_print = Paragraph("<b>SU Str<br/>(Area/US)</b><br/>", styNormal)

        quota_min_max = Paragraph("<b>Elev. Min-max:</b><br/>" + self.quota_min_strutt + "-" + self.quota_max_strutt,
                                  styNormal)

        if self.datazione_estesa == None:
            datazione_estesa = Paragraph("<b>Letteral datation</b><br/>", styNormal)
        else:
            datazione_estesa = Paragraph("<b>Letteral datation</b><br/>" + str(self.datazione_estesa), styNormal)

        data = [num_scheda,
                sigla_num_struttura,
                numero_individuo,
                rito,
                corredo_presenza,
                orientamento_asse,
                orientamento_azimut,
                self.us_ind_print,
                self.us_str_print,
                quota_min_max,
                datazione_estesa]

        return data
    
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class single_Tomba_pdf_sheet(object):
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    PU = Utility()

    # rapporti stratigrafici

    def __init__(self, data):
        self.sito = data[0]
        self.nr_scheda_taf = data[1]
        self.sigla_struttura = data[2]
        self.nr_struttura = data[3]
        self.nr_individuo = data[4]
        self.rito = data[5]
        self.descrizione_taf = data[6]
        self.interpretazione_taf = data[7]
        self.segnacoli = data[8]
        self.canale_libatorio_si_no = data[9]
        self.oggetti_rinvenuti_esterno = data[10]
        self.stato_di_conservazione = data[11]
        self.copertura_tipo = data[12]
        self.tipo_contenitore_resti = data[13]
        self.deposizione = data[14]
        self.sepoltura = data[15]
        self.corredo_presenza = data[16]
        self.corredo_tipo = data[17]
        self.corredo_descrizione = data[18]
        
        self.periodo_iniziale = data[19]
        self.fase_iniziale = data[20]
        self.periodo_finale = data[21]
        self.fase_finale = data[22]
        self.datazione_estesa = data[23]
        self.quota_min_ind = data[24]
        self.quota_max_ind = data[25]
        self.quota_min_strutt = data[26]
        self.quota_max_strutt = data[27]

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    # Labels of the tomb sheet, one layout for every language (14 Dec 2026).
    # The old German/English layouts (and fr/es/ar/ca/pl, which used the
    # English one) read twelve fields that moved to the Individui form
    # (orientamento_asse, posizione_cranio, lunghezza_scheletro …) and
    # crashed with AttributeError. Arabic keeps the English labels: Cambria
    # has no Arabic glyphs.
    LABELS = {
        'it': ("SCHEDA TOMBA", "Sito", "Sigla struttura", "N° individuo", "N° scheda",
               "PERIODIZZAZIONE DEL RITO DI SEPOLTURA", "Periodo iniziale", "Fase iniziale",
               "Periodo finale", "Fase finale", "Datazione", "ELEMENTI STRUTTURALI",
               "Tipo Tomba", "Tipo copertura", "Segnacoli", "Canale libatorio",
               "DATI DEPOSIZIONALI", "Tipo rituale", "Tipo deposizione", "Tipo sepoltura",
               "Stato di conservazione", "Descrizione", "Interpretazione", "CORREDO",
               "Presenza", "Descrizione", "Elementi corredo",
               "N° reperto %s, N° individuo %s, Materiale: %s, Posizione del corredo: %s, Posizione nel corredo: %s",
               "QUOTE STRUTTURA", "Quota min struttura", "Quota max struttura"),
        'en': ("TOMB FORM", "Site", "Structure code", "Individual no.", "Form no.",
               "PERIODIZATION OF THE BURIAL RITE", "Initial period", "Initial phase",
               "Final period", "Final phase", "Dating", "STRUCTURAL ELEMENTS",
               "Tomb type", "Cover type", "Grave markers", "Libation channel",
               "DEPOSITIONAL DATA", "Ritual type", "Deposition type", "Burial type",
               "State of preservation", "Description", "Interpretation", "GRAVE GOODS",
               "Presence", "Description", "Grave goods items",
               "Find no. %s, Individual no. %s, Material: %s, Position of the grave goods: %s, Position within the grave goods: %s",
               "STRUCTURE ELEVATIONS", "Min. structure elevation", "Max. structure elevation"),
        'de': ("GRABFORMULAR", "Fundort", "Strukturkürzel", "Individuum Nr.", "Formular Nr.",
               "PERIODISIERUNG DES BESTATTUNGSRITUS", "Anfangsperiode", "Anfangsphase",
               "Endperiode", "Endphase", "Datierung", "BAULICHE ELEMENTE",
               "Grabtyp", "Abdeckungstyp", "Grabmarkierungen", "Libationskanal",
               "DEPOSITIONSDATEN", "Ritustyp", "Niederlegungsart", "Bestattungsart",
               "Erhaltungszustand", "Beschreibung", "Interpretation", "BEIGABEN",
               "Vorhanden", "Beschreibung", "Beigabenelemente",
               "Fund Nr. %s, Individuum Nr. %s, Material: %s, Lage der Beigaben: %s, Lage innerhalb der Beigaben: %s",
               "HÖHEN DER STRUKTUR", "Min. Höhe Struktur", "Max. Höhe Struktur"),
        'fr': ("FICHE TOMBE", "Site", "Sigle structure", "N° individu", "N° fiche",
               "PÉRIODISATION DU RITE FUNÉRAIRE", "Période initiale", "Phase initiale",
               "Période finale", "Phase finale", "Datation", "ÉLÉMENTS STRUCTURELS",
               "Type de tombe", "Type de couverture", "Signalisations", "Canal à libations",
               "DONNÉES DE DÉPOSITION", "Type de rite", "Type de dépôt", "Type de sépulture",
               "État de conservation", "Description", "Interprétation", "MOBILIER FUNÉRAIRE",
               "Présence", "Description", "Éléments du mobilier",
               "Objet n° %s, individu n° %s, matériau : %s, position du mobilier : %s, position dans le mobilier : %s",
               "ALTITUDES DE LA STRUCTURE", "Altitude min. structure", "Altitude max. structure"),
        'es': ("FICHA TUMBA", "Sitio", "Sigla estructura", "N.º individuo", "N.º ficha",
               "PERIODIZACIÓN DEL RITO FUNERARIO", "Período inicial", "Fase inicial",
               "Período final", "Fase final", "Datación", "ELEMENTOS ESTRUCTURALES",
               "Tipo de tumba", "Tipo de cubierta", "Señalizaciones", "Canal de libación",
               "DATOS DEPOSICIONALES", "Tipo de rito", "Tipo de deposición", "Tipo de sepultura",
               "Estado de conservación", "Descripción", "Interpretación", "AJUAR",
               "Presencia", "Descripción", "Elementos del ajuar",
               "Hallazgo n.º %s, individuo n.º %s, material: %s, posición del ajuar: %s, posición en el ajuar: %s",
               "COTAS DE LA ESTRUCTURA", "Cota mín. estructura", "Cota máx. estructura"),
        'ca': ("FITXA TOMBA", "Jaciment", "Sigla estructura", "Núm. individu", "Núm. fitxa",
               "PERIODITZACIÓ DEL RITU FUNERARI", "Període inicial", "Fase inicial",
               "Període final", "Fase final", "Datació", "ELEMENTS ESTRUCTURALS",
               "Tipus de tomba", "Tipus de coberta", "Senyalitzacions", "Canal de libació",
               "DADES DEPOSICIONALS", "Tipus de ritu", "Tipus de deposició", "Tipus de sepultura",
               "Estat de conservació", "Descripció", "Interpretació", "AIXOVAR",
               "Presència", "Descripció", "Elements de l'aixovar",
               "Troballa núm. %s, individu núm. %s, material: %s, posició de l'aixovar: %s, posició dins l'aixovar: %s",
               "COTES DE L'ESTRUCTURA", "Cota mín. estructura", "Cota màx. estructura"),
        'pl': ("KARTA GROBU", "Stanowisko", "Oznaczenie struktury", "Nr osobnika", "Nr karty",
               "PERIODYZACJA OBRZĄDKU POGRZEBOWEGO", "Okres początkowy", "Faza początkowa",
               "Okres końcowy", "Faza końcowa", "Datowanie", "ELEMENTY KONSTRUKCYJNE",
               "Typ grobu", "Typ przykrycia", "Oznakowanie grobu", "Kanał libacyjny",
               "DANE DEPOZYCYJNE", "Typ obrządku", "Typ depozycji", "Typ pochówku",
               "Stan zachowania", "Opis", "Interpretacja", "WYPOSAŻENIE GROBOWE",
               "Obecność", "Opis", "Elementy wyposażenia",
               "Zabytek nr %s, osobnik nr %s, materiał: %s, położenie wyposażenia: %s, położenie w wyposażeniu: %s",
               "RZĘDNE STRUKTURY", "Rzędna min. struktury", "Rzędna maks. struktury"),
    }
    _LABEL_KEYS = ("title", "site", "structure", "individual", "sheet_no",
                   "periodization", "start_period", "start_phase", "end_period",
                   "end_phase", "dating", "structural", "tomb_type", "cover_type",
                   "markers", "libation", "depositional", "rite", "deposition",
                   "burial", "preservation", "description", "interpretation",
                   "grave_goods", "presence", "gg_description", "gg_elements",
                   "gg_item", "levels", "min_level", "max_level")

    @staticmethod
    def _text(value):
        """A record value for a Paragraph: '' for None/'None', XML-escaped."""
        if value is None or str(value) == "None":
            return ""
        return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

    def create_sheet(self, lang='it'):
        lab = dict(zip(self._LABEL_KEYS, self.LABELS.get(lang, self.LABELS['en'])))
        v = self._text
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
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.alignment = 1  # CENTER
        styTitoloComponenti.fontSize = 7
        styTitoloComponenti.fontName = 'Cambria'

        def field(key, value, style=styNormal):
            return Paragraph("<b>%s</b><br/>%s" % (lab[key], value), style)

        def heading(key):
            return Paragraph("<b>%s</b><br/>" % lab[key], styTitoloComponenti)

        # 0 row
        intestazione = Paragraph("<b>%s<br/></b>" % lab['title'], styNormal)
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
        logo.drawHeight = 2.0 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.0 * inch

        # 1-2 rows
        sito = field('site', v(self.sito))
        sigla_struttura = field('structure', v(self.sigla_struttura) + '-' + v(self.nr_struttura))
        nr_individuo = field('individual', v(self.nr_individuo))
        nr_scheda = field('sheet_no', v(self.nr_scheda_taf))

        # periodization
        periodizzazione = heading('periodization')
        periodo_iniziale = field('start_period', v(self.periodo_iniziale))
        fase_iniziale = field('start_phase', v(self.fase_iniziale))
        periodo_finale = field('end_period', v(self.periodo_finale))
        fase_finale = field('end_phase', v(self.fase_finale))
        datazione_estesa = field('dating', v(self.datazione_estesa))

        # structural elements
        elementi_strutturali = heading('structural')
        tipo_contenitore_resti = field('tomb_type', v(self.tipo_contenitore_resti))
        tipo_copertura = field('cover_type', v(self.copertura_tipo))
        segnacoli = field('markers', v(self.segnacoli))
        canale_libatorio = field('libation', v(self.canale_libatorio_si_no))

        # depositional data
        dati_deposizionali = heading('depositional')
        rito = field('rite', v(self.rito))
        deposizione = field('deposition', v(self.deposizione))
        sepoltura = field('burial', v(self.sepoltura))
        stato_conservazione = field('preservation', v(self.stato_di_conservazione))
        descrizione = field('description', v(self.descrizione_taf), styDescrizione)
        interpretazione = field('interpretation', v(self.interpretazione_taf), styDescrizione)

        # grave goods
        corredo = heading('grave_goods')
        corredo_presente = field('presence', v(self.corredo_presenza), styDescrizione)
        corredo_descrizione = field('gg_description', v(self.corredo_descrizione), styDescrizione)
        corredo_tipo = ''
        try:
            elementi = ast.literal_eval(self.corredo_tipo) if self.corredo_tipo else []
        except (ValueError, SyntaxError):
            elementi = []
        for i in elementi if isinstance(elementi, (list, tuple)) else []:
            try:
                corredo_tipo += (lab['gg_item'] + "<br/> ") % tuple(v(x) for x in list(i)[:5])
            except (TypeError, IndexError):
                pass
        corredo_tipo_txt = field('gg_elements', corredo_tipo)

        # structure elevations
        quote_tomba = heading('levels')
        quota_min_strutt = field('min_level', v(self.quota_min_strutt))
        quota_max_strutt = field('max_level', v(self.quota_max_strutt))

        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', logo, '07', '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [sigla_struttura, '01', '02', '03', '04', nr_individuo, '06', '07', nr_scheda, '09'],
            [periodizzazione, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [periodo_iniziale, '01', '02', fase_iniziale, '04', periodo_finale, '06', fase_finale, '08', '09'],
            [datazione_estesa, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [elementi_strutturali, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [tipo_contenitore_resti, '01', '02', tipo_copertura, '04', segnacoli, '06', canale_libatorio, '08'],
            [dati_deposizionali, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [rito, '01', '02', deposizione, '04', sepoltura, '06', stato_conservazione, '08', '09'],
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [corredo, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [corredo_presente, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [corredo_descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [corredo_tipo_txt, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [quote_tomba, '01', '02', '03', '04', '07', '06', '07', '08', '09'],
            [quota_min_strutt, '01', '02', '03', '04', quota_max_strutt, '06', '07', '08', '09'],
        ]

        table_style = [
            ('GRID', (0, 0), (-1, -1), 0.2, colors.black),
            ('SPAN', (0, 0), (5, 0)), ('SPAN', (6, 0), (9, 0)),
            ('SPAN', (0, 1), (9, 1)),
            ('SPAN', (0, 2), (4, 2)), ('SPAN', (5, 2), (7, 2)), ('SPAN', (8, 2), (9, 2)),
            ('SPAN', (0, 3), (9, 3)),
            ('SPAN', (0, 4), (2, 4)), ('SPAN', (3, 4), (4, 4)), ('SPAN', (5, 4), (6, 4)), ('SPAN', (7, 4), (9, 4)),
            ('SPAN', (0, 5), (9, 5)),
            ('SPAN', (0, 6), (9, 6)),
            ('SPAN', (0, 7), (2, 7)), ('SPAN', (3, 7), (4, 7)), ('SPAN', (5, 7), (6, 7)), ('SPAN', (7, 7), (9, 7)),
            ('SPAN', (0, 8), (9, 8)),
            ('SPAN', (0, 9), (2, 9)), ('SPAN', (3, 9), (4, 9)), ('SPAN', (5, 9), (6, 9)), ('SPAN', (7, 9), (9, 9)),
            ('SPAN', (0, 10), (9, 10)),
            ('SPAN', (0, 11), (9, 11)),
            ('SPAN', (0, 12), (9, 12)),
            ('SPAN', (0, 13), (9, 13)),
            ('SPAN', (0, 14), (9, 14)),
            ('SPAN', (0, 15), (9, 15)),
            ('SPAN', (0, 16), (9, 16)),
            ('SPAN', (0, 17), (4, 17)), ('SPAN', (5, 17), (9, 17)),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]
        return Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

    def create_sheet_de(self):
        return self.create_sheet('de')

    def create_sheet_en(self):
        return self.create_sheet('en')

    def create_sheet_fr(self):
        return self.create_sheet('fr')

    def create_sheet_es(self):
        return self.create_sheet('es')

    def create_sheet_ar(self):
        return self.create_sheet('ar')   # English labels (no Arabic glyphs in Cambria)

    def create_sheet_ca(self):
        return self.create_sheet('ca')

    def create_sheet_pl(self):
        return self.create_sheet('pl')


class generate_tomba_pdf(object):
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Tomba_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Tomba.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()
    def build_Tomba_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Formular_taphonomie.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()
    def build_Tomba_sheets_en(self, records):
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_en())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Taphonomic_form.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_Tomba_sheets_fr(self, records):
        """French version"""
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_fr())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Fiche_Taphonomie.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_Tomba_sheets_es(self, records):
        """Spanish version"""
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_es())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Ficha_Tafonomia.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_Tomba_sheets_ar(self, records):
        """Arabic version"""
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_ar())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Bitaqa_Tafonomia.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_Tomba_sheets_ca(self, records):
        """Catalan version"""
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_ca())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Fitxa_Tafonomia.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_Tomba_sheets_pl(self, records):
        """Polish version"""
        elements = []
        for i in range(len(records)):
            single_tomba_sheet = single_Tomba_pdf_sheet(records[i])
            elements.append(single_tomba_sheet.create_sheet_pl())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Karta_Tafonomia.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=NumberedCanvas_TOMBAsheet)
        f.close()

    def build_index_Tomba(self, records, sito):

        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        
        if self.L=='de':
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo_de.jpg')
        else:
            conn = Connection()
            lo_path = conn.logo_path()
            lo_path_str = lo_path['logo']
            home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
            if not bool(lo_path_str):
                logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
            else:
                logo_path=lo_path_str
        
        logo = Image(logo_path)
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "LEFT"

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.fontSize = 6
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        ###################### ELENCO SCHEDE TAFONOMICHE ###########

        lst = []
        lst.append(logo)
        if self.L=='it':
        
            lst.append(Paragraph("<b>ELENCO TOMBE</b><br/><b>Scavo: %s<br/></b><br/>" % (sito), styH1))
        elif self.L=='de':
        
            lst.append(Paragraph("<b>LISTE FORMULAR TAPHOMIE</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (sito, data), styH1))
            
        else:
        
            lst.append(Paragraph("<b>LIST TAPHONOMIC FORM</b><br/><b>Site: %s,  Date: %s</b>" % (sito, data), styH1)) 
        
        table_data = []
        
        if self.L=='it':
            for i in range(len(records)):
                exp_index = Tomba_index_pdf_sheet(records[i])
                table_data.append(exp_index.getTable())
        elif self.L=='de':
            for i in range(len(records)):
                exp_index = Tomba_index_pdf_sheet(records[i])
                table_data.append(exp_index.getTable_de())
        else:
            for i in range(len(records)):
                exp_index = Tomba_index_pdf_sheet(records[i])
                table_data.append(exp_index.getTable_en())      
                
        styles = exp_index.makeStyles()
        colWidths = [80,  80, 100, 100, 100, 100,  200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0,2))

        if self.L=='it':
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Tomba.pdf')
        elif self.L=='de':
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Listen_thaphonomie.pdf')
        else:
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'List_taphonomic.pdf')    
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0,topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(lst, canvasmaker=NumberedCanvas_TOMBAindex)

        f.close()

        ###################### ELENCO SCHEDE STRUTTURE TAFONOMICHE ###########

        lst = []
        lst.append(logo)

        if self.L=='it':
        
            lst.append(Paragraph("<b>ELENCO RIFERIMENTI STRATIGRAFICI TOMBA</b><br/><b>Scavo: %s<br/></b><br/>" % (sito), styH1))
        elif self.L=='de':
        
            lst.append(Paragraph("<b>LISTEN FORMULAR TAPHONOMIE</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (sito, data), styH1))
            
        else:
        
            lst.append(Paragraph("<b>LIST TAPHONOMIC FORM</b><br/><b>Site: %s,  Date: %s</b>" % (sito, data), styH1))   

        table_data = []
        if self.L=='it':
            for i in range(len(records)):
                exp_index = Tomba_index_II_pdf_sheet(records[i])
                table_data.append(exp_index.getTable())
        elif self.L=='de':
            for i in range(len(records)):
                exp_index = Tomba_index_II_pdf_sheet(records[i])
                table_data.append(exp_index.getTable_de())
                
        else:
            for i in range(len(records)):
                exp_index = Tomba_index_II_pdf_sheet(records[i])
                table_data.append(exp_index.getTable_en())

                
        styles = exp_index.makeStyles()
        colWidths = [100, 100, 100, 150, 100, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))
        if self.L=='it':
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco riferimenti stratigrafici tomba.pdf')
        elif self.L=='it':
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'listen_thaphonomie_struktur.pdf')
        else:
            filename = '{}{}{}'.format(self.PDF_path, os.sep, 'List taphonomic structure.pdf')  
        
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0,topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(lst, canvasmaker=NumberedCanvas_TOMBAindex)

        f.close()

