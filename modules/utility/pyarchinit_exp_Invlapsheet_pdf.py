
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

from .pdf_page_label import page_label, lang_canvas, label_font

# bibliografia is stored as a Python literal ("[['Autore', ...]]"). A plain
# text or the 'None' of an empty field made eval() raise (SyntaxError, or
# len(None)) and the whole sheet export failed: here eval returns [] then.
import builtins as _builtins


def _safe_eval(expr, *args, **kwargs):
    if not expr:
        return []
    try:
        value = _builtins.eval(expr, *args, **kwargs)
    except Exception:
        return []
    return value if isinstance(value, (list, tuple)) else []


eval = _safe_eval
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
from xml.sax.saxutils import escape as _xml_escape
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for


def _val_for(lang):
    """How a value goes into the markup: str() as always; in Arabic
    escaped and without 'None' (the Arabic Paragraph reads markup)."""
    return _ar_val if is_arabic(lang) else str


def _ar_val(value):
    return '' if value is None or str(value) == 'None' else _xml_escape(str(value))


# Labels of the English layout, shared by Polish (14 Dec 2026) and Arabic
# (15 Dec 2026). Before,
# Polish fell back to the English sheet. The English text is kept word for
# word (its swapped "Weight"/"Lenght" for length/width included) so English
# exports do not change; Polish has the right ones.
INVLAP_LABELS = {
    'en': {
        'sheet_title': 'STONE FORM', 'site': 'Context', 'sheet_no': 'N° Form', 'place': 'Place',
        'material': 'Material', 'object': 'Object', 'typology': 'Typology',
        'bed_lower': 'D (bed pose)', 'bed_upper': 'D (waiting bed)', 'torus': 'Toro',
        'thickness': 'Thikness', 'length': 'Weight', 'width': 'Lenght', 'h': 'h',
        'working': 'Lavorazione e stato di conservazione', 'comparisons': 'Comparision',
        'chronology': 'Chronology', 'compiler': 'Filler', 'description': 'Description',
        'bibliography': 'Bibliography',
        'biblio_item': '<b>Autor:</b> %s, Year: %s, Title: %s, Pag.: %s, Fig.: %s',
        'file_sheet': 'Stone_form.pdf',
    },
    'pl': {
        'sheet_title': 'KARTA ZABYTKÓW KAMIENNYCH', 'site': 'Kontekst/pochodzenie',
        'sheet_no': 'Karta nr', 'place': 'Umiejscowienie', 'material': 'Materiał',
        'object': 'Obiekt', 'typology': 'Typologia', 'bed_lower': 'D (łoże dolne)',
        'bed_upper': 'D (łoże górne)', 'torus': 'Wałek (torus)', 'thickness': 'Grubość',
        'length': 'Długość', 'width': 'Szerokość', 'h': 'h',
        'working': 'Obróbka i stan zachowania', 'comparisons': 'Analogie',
        'chronology': 'Chronologia', 'compiler': 'Autor karty', 'description': 'Opis',
        'bibliography': 'Bibliografia',
        'biblio_item': '<b>Autor:</b> %s, Rok: %s, Tytuł: %s, Str.: %s, Ryc.: %s',
        'file_sheet': 'Karta_zabytkow_kamiennych.pdf',
    },
    # Arabic (15 Dec 2026): right to left in DejaVu Sans; English when
    # Arabic cannot be drawn (label_lang).
    'ar': {
        'sheet_title': 'بطاقة القطع الحجرية', 'site': 'السياق',
        'sheet_no': 'رقم البطاقة', 'place': 'الموضع', 'material': 'المادة',
        'object': 'القطعة', 'typology': 'التصنيف', 'bed_lower': 'D فراش الوضع',
        'bed_upper': 'D فراش الانتظار', 'torus': 'الطوق', 'thickness': 'السماكة',
        'length': 'الطول', 'width': 'العرض', 'h': 'الارتفاع',
        'working': 'المعالجة وحالة الحفظ', 'comparisons': 'المقارنات',
        'chronology': 'التسلسل الزمني', 'compiler': 'محرر البطاقة', 'description': 'الوصف',
        'bibliography': 'المراجع',
        'biblio_item': '<b>المؤلف:</b> %s، السنة: %s، العنوان: %s، الصفحة: %s، الشكل: %s',
        'file_sheet': 'Bitaqat_al_Qita_al_Hajariyya.pdf',
    },
    # French, Spanish, Catalan, Romanian, Portuguese, Greek (15 Dec 2026):
    # before, the English sheet; length and width the right way round.
    'fr': {
        'sheet_title': 'FICHE LAPIDAIRE', 'site': 'Contexte', 'sheet_no': 'N° fiche', 'place': 'Emplacement',
        'material': 'Matériau', 'object': 'Objet', 'typology': 'Typologie',
        'bed_lower': 'D (lit de pose)', 'bed_upper': "D (lit d'attente)", 'torus': 'Tore',
        'thickness': 'Épaisseur', 'length': 'Longueur', 'width': 'Largeur', 'h': 'h',
        'working': 'Façonnage et état de conservation', 'comparisons': 'Comparaisons',
        'chronology': 'Chronologie', 'compiler': 'Rédacteur', 'description': 'Description',
        'bibliography': 'Bibliographie',
        'biblio_item': '<b>Auteur :</b> %s, Année : %s, Titre : %s, P. : %s, Fig. : %s',
        'file_sheet': 'Fiche_lapidaire.pdf',
    },
    'es': {
        'sheet_title': 'FICHA DE MATERIAL LAPÍDEO', 'site': 'Contexto', 'sheet_no': 'N.º ficha',
        'place': 'Ubicación', 'material': 'Material', 'object': 'Objeto', 'typology': 'Tipología',
        'bed_lower': 'D (lecho de asiento)', 'bed_upper': 'D (lecho de espera)', 'torus': 'Toro',
        'thickness': 'Espesor', 'length': 'Longitud', 'width': 'Anchura', 'h': 'h',
        'working': 'Labra y estado de conservación', 'comparisons': 'Paralelos',
        'chronology': 'Cronología', 'compiler': 'Autor de la ficha', 'description': 'Descripción',
        'bibliography': 'Bibliografía',
        'biblio_item': '<b>Autor:</b> %s, Año: %s, Título: %s, Pág.: %s, Fig.: %s',
        'file_sheet': 'Ficha_material_lapideo.pdf',
    },
    'ca': {
        'sheet_title': 'FITXA DE MATERIAL LAPIDI', 'site': 'Context', 'sheet_no': 'Núm. fitxa',
        'place': 'Ubicació', 'material': 'Material', 'object': 'Objecte', 'typology': 'Tipologia',
        'bed_lower': 'D (llit de posada)', 'bed_upper': "D (llit d'espera)", 'torus': 'Tor',
        'thickness': 'Gruix', 'length': 'Longitud', 'width': 'Amplada', 'h': 'h',
        'working': 'Treball i estat de conservació', 'comparisons': 'Paral·lels',
        'chronology': 'Cronologia', 'compiler': 'Autor de la fitxa', 'description': 'Descripció',
        'bibliography': 'Bibliografia',
        'biblio_item': '<b>Autor:</b> %s, Any: %s, Títol: %s, Pàg.: %s, Fig.: %s',
        'file_sheet': 'Fitxa_material_lapidi.pdf',
    },
    'ro': {
        'sheet_title': 'FIȘA PIESEI LAPIDARE', 'site': 'Context', 'sheet_no': 'Nr. fișă',
        'place': 'Localizare', 'material': 'Material', 'object': 'Obiect', 'typology': 'Tipologie',
        'bed_lower': 'D (pat de așezare)', 'bed_upper': 'D (pat de așteptare)', 'torus': 'Tor',
        'thickness': 'Grosime', 'length': 'Lungime', 'width': 'Lățime', 'h': 'h',
        'working': 'Prelucrare și stare de conservare', 'comparisons': 'Analogii',
        'chronology': 'Cronologie', 'compiler': 'Autorul fișei', 'description': 'Descriere',
        'bibliography': 'Bibliografie',
        'biblio_item': '<b>Autor:</b> %s, An: %s, Titlu: %s, Pag.: %s, Fig.: %s',
        'file_sheet': 'Fisa_piese_lapidare.pdf',
    },
    'pt': {
        'sheet_title': 'FICHA DE MATERIAL PÉTREO', 'site': 'Contexto', 'sheet_no': 'N.º ficha',
        'place': 'Localização', 'material': 'Material', 'object': 'Objeto', 'typology': 'Tipologia',
        'bed_lower': 'D (leito de assentamento)', 'bed_upper': 'D (leito de espera)', 'torus': 'Toro',
        'thickness': 'Espessura', 'length': 'Comprimento', 'width': 'Largura', 'h': 'h',
        'working': 'Talhe e estado de conservação', 'comparisons': 'Paralelos',
        'chronology': 'Cronologia', 'compiler': 'Autor da ficha', 'description': 'Descrição',
        'bibliography': 'Bibliografia',
        'biblio_item': '<b>Autor:</b> %s, Ano: %s, Título: %s, Pág.: %s, Fig.: %s',
        'file_sheet': 'Ficha_material_petreo.pdf',
    },
    'el': {
        'sheet_title': 'ΔΕΛΤΙΟ ΛΙΘΙΝΟΥ ΕΥΡΗΜΑΤΟΣ', 'site': 'Συνάφεια', 'sheet_no': 'Αρ. δελτίου',
        'place': 'Τοποθεσία', 'material': 'Υλικό', 'object': 'Αντικείμενο', 'typology': 'Τυπολογία',
        'bed_lower': 'D (επιφάνεια έδρασης)', 'bed_upper': 'D (επιφάνεια αναμονής)', 'torus': 'Τόρος',
        'thickness': 'Πάχος', 'length': 'Μήκος', 'width': 'Πλάτος', 'h': 'h',
        'working': 'Κατεργασία και κατάσταση διατήρησης', 'comparisons': 'Παράλληλα',
        'chronology': 'Χρονολόγηση', 'compiler': 'Συντάκτης', 'description': 'Περιγραφή',
        'bibliography': 'Βιβλιογραφία',
        'biblio_item': '<b>Συγγραφέας:</b> %s, Έτος: %s, Τίτλος: %s, Σελ.: %s, Εικ.: %s',
        'file_sheet': 'Deltio_lithinon_evrimaton.pdf',
    },
}
from .pyarchinit_OS_utility import *


class NumberedCanvas_Invlapsheet(canvas.Canvas):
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


class single_Invlap_pdf_sheet:
    def __init__(self, data):
        self.id_invlap = data[0]
        self.sito = data[1]
        self.scheda_numero = data[2]
        self.collocazione = data[3]
        self.oggetto = data[4]
        self.tipologia = data[5]
        self.materiale = data[6]
        self.d_letto_posa = data[7]
        self.d_letto_attesa = data[8]
        self.toro = data[9]
        self.spessore = data[10]
        self.larghezza = data[11]
        self.lunghezza = data[12]
        self.h = data[13]
        self.descrizione = data[14]
        self.lavorazione_e_stato_di_conservazione = data[15]
        self.confronti = data[16]
        self.cronologia = data[17]
        self.bibliografia = data[18]
        self.compilatore = data[19]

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
        styNormal.fontName = 'Cambria'

        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = Paragraph("<b>SCHEDA REPERTI LAPIDEI<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        # no custom logo set: the default one (Image('') used to crash)
        logo_path = lo_path_str or '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        alma = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        alma.drawHeight = 1.5 * inch * alma.drawHeight / alma.drawWidth
        alma.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Contesto/Provenienza</b><br/>" + str(self.sito), styNormal)
        scheda_numero = Paragraph("<b>Scheda Numero</b><br/>" + str(self.scheda_numero), styNormal)

        # 2 row
        collocazione = Paragraph("<b>Collocazione</b><br/>" + str(self.collocazione), styNormal)

        # 3 row
        materiale = Paragraph("<b>Materiale</b><br/>" + self.materiale, styNormal)

        # 4 row
        oggetto = Paragraph("<b>Oggetto</b><br/>" + str(self.oggetto), styNormal)

        # 5 row
        tipologia = Paragraph("<b>Tipologia</b><br/>" + self.tipologia, styNormal)

        # 6 row
        d_letto_posa = Paragraph("<b>D (letto posa)</b><br/>" + self.d_letto_posa, styNormal)

        # 7 row
        d_letto_attesa = Paragraph("<b>D (letto attesa)</b><br/>" + self.d_letto_attesa, styNormal)

        # 8 row
        toro = Paragraph("<b>Toro</b><br/>" + self.toro, styNormal)

        # 9 row
        spessore = Paragraph("<b>Spessore</b><br/>" + self.spessore, styNormal)

        # 10 row
        lunghezza = Paragraph("<b>Lunghezza</b><br/>" + self.lunghezza, styNormal)

        # 11 row
        larghezza = Paragraph("<b>Larghezza</b><br/>" + self.larghezza, styNormal)

        # 12 row
        h = Paragraph("<b>h</b><br/>" + self.h, styNormal)

        # 13row
        lavorazione_e_stato_di_conservazione = Paragraph(
            "<b>Lavorazione e stato di conservazione</b><br/>" + self.lavorazione_e_stato_di_conservazione, styNormal)

        # 14 row
        confronti = Paragraph("<b>Confronti</b><br/>" + self.confronti, styNormal)

        # 15 row
        cronologia = Paragraph("<b>Cronologia</b><br/>" + self.cronologia, styNormal)

        # 16 row
        compilatore = Paragraph("<b>Autore scheda</b><br/>" + self.compilatore, styNormal)

        # 17 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Descrizione</b><br/>" + self.descrizione, styDescrizione)
        except:
            pass

            # 18 row
        bibliografia = ''
        if len(eval(self.bibliografia) if self.bibliografia else []) > 0:
            for i in (eval(self.bibliografia) if self.bibliografia else []):  # gigi
                if bibliografia == '':
                    try:
                        bibliografia += ("<b>Autore:</b> %s, Anno: %s, Titolo: %s, Pag.: %s, Fig.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]), str(i[4]))
                    except:
                        pass
                else:
                    try:
                        bibliografia += ("<br/><b>Autore:</b> %s, Anno: %s, Titolo: %s, Pag.: %s, Fig.: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]), str(i[4]))
                    except:
                        pass

        bibliografia = Paragraph("<b>Bibliografia</b><br/>" + bibliografia, styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [alma, '01', '02', '03', '04', '05', '06', intestazione, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', scheda_numero, '09'],  # 1 row ok
            [collocazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [materiale, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 3 row ok
            [oggetto, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [tipologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [d_letto_posa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row ok
            [d_letto_attesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row ok
            [toro, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row ok
            [spessore, '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row ok
            [larghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row ok
            [lunghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 11 row ok
            [h, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 12 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 13 row ok
            [lavorazione_e_stato_di_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            # 14 row ok
            [confronti, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 15 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 16 row ok
            [bibliografia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 17 row ok
            [compilatore, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 18 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # logo

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # scheda numero

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # collocazione
            #                   ('VALIGN',(0,2),(9,2),'TOP'),

            # 3 row
            ('SPAN', (0, 3), (9, 3)),  # materiale

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # oggetto

            # 5row
            ('SPAN', (0, 5), (9, 5)),  # tipologia

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # d_letto_posa

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # d_letto_attesa

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # toro

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # spessore

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # larghezza

            # 11 row
            ('SPAN', (0, 11), (9, 11)),  # lunghezza

            # 12row
            ('SPAN', (0, 12), (9, 12)),  # h

            # 13 row
            ('SPAN', (0, 13), (9, 13)),  # descrizione

            # 14 row
            ('SPAN', (0, 14), (9, 14)),  # lavorazione

            # 15 row
            ('SPAN', (0, 15), (9, 15)),  # confronti

            # 16 row
            ('SPAN', (0, 16), (9, 16)),  # cronologia

            # 17 row
            ('SPAN', (0, 17), (9, 17)),  # bibliografia

            # 18 row
            ('SPAN', (0, 18), (9, 18)),  # autore scheda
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
        styNormal.fontName = 'Cambria'

        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontName = 'Cambria'

        # format labels

        # 0 row
        intestazione = Paragraph("<b>STEINARTEFAKTFORMULAR<br/>" + str(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        # no custom logo set: the default one (Image('') used to crash)
        logo_path = lo_path_str or '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        alma = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        alma.drawHeight = 1.5 * inch * alma.drawHeight / alma.drawWidth
        alma.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Kontext-Herkunft</b><br/>" + str(self.sito), styNormal)
        scheda_numero = Paragraph("<b>N° Feld</b><br/>" + str(self.scheda_numero), styNormal)

        # 2 row
        collocazione = Paragraph("<b>Lage</b><br/>" + str(self.collocazione), styNormal)

        # 3 row
        materiale = Paragraph("<b>Material</b><br/>" + self.materiale, styNormal)

        # 4 row
        oggetto = Paragraph("<b>Thema</b><br/>" + str(self.oggetto), styNormal)

        # 5 row
        tipologia = Paragraph("<b>Typologie</b><br/>" + self.tipologia, styNormal)

        # 6 row
        d_letto_posa = Paragraph("<b>D (bett)</b><br/>" + self.d_letto_posa, styNormal)

        # 7 row
        d_letto_attesa = Paragraph("<b>D (Wartebett)</b><br/>" + self.d_letto_attesa, styNormal)

        # 8 row
        toro = Paragraph("<b>Wulst</b><br/>" + self.toro, styNormal)

        # 9 row
        spessore = Paragraph("<b>Dicke</b><br/>" + self.spessore, styNormal)

        # 10 row
        lunghezza = Paragraph("<b>Breite</b><br/>" + self.lunghezza, styNormal)

        # 11 row
        larghezza = Paragraph("<b>Länge</b><br/>" + self.larghezza, styNormal)

        # 12 row
        h = Paragraph("<b>h</b><br/>" + self.h, styNormal)

        # 13row
        lavorazione_e_stato_di_conservazione = Paragraph(
            "<b>Verarbeitung und Erhaltungszustand</b><br/>" + self.lavorazione_e_stato_di_conservazione, styNormal)

        # 14 row
        confronti = Paragraph("<b>Vergleiche</b><br/>" + self.confronti, styNormal)

        # 15 row
        cronologia = Paragraph("<b>Chronologie</b><br/>" + self.cronologia, styNormal)

        # 16 row
        compilatore = Paragraph("<b>Verfasser</b><br/>" + self.compilatore, styNormal)

        # 17 row
        descrizione = ''
        try:
            descrizione = Paragraph("<b>Beschreibung</b><br/>" + self.descrizione, styDescrizione)
        except:
            pass

            # 18 row
        bibliografia = ''
        if len(eval(self.bibliografia) if self.bibliografia else []) > 0:
            for i in (eval(self.bibliografia) if self.bibliografia else []):  # gigi
                if bibliografia == '':
                    try:
                        bibliografia += ("<b>Verfasser:</b> %s, Jahr: %s, Titel: %s, Seite: %s, Bild: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]), str(i[4]))
                    except:
                        pass
                else:
                    try:
                        bibliografia += ("<br/><b>Verfasser:</b> %s, Jahr: %s, Titel: %s, Seite: %s, Bild: %s") % (
                        str(i[0]), str(i[1]), str(i[2]), str(i[3]), str(i[4]))
                    except:
                        pass

        bibliografia = Paragraph("<b>Bibliographie</b><br/>" + bibliografia, styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [alma, '01', '02', '03', '04', '05', '06', intestazione, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', scheda_numero, '09'],  # 1 row ok
            [collocazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [materiale, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 3 row ok
            [oggetto, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [tipologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [d_letto_posa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row ok
            [d_letto_attesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row ok
            [toro, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row ok
            [spessore, '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row ok
            [larghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row ok
            [lunghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 11 row ok
            [h, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 12 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 13 row ok
            [lavorazione_e_stato_di_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            # 14 row ok
            [confronti, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 15 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 16 row ok
            [bibliografia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 17 row ok
            [compilatore, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 18 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # logo

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # scheda numero

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # collocazione
            #                   ('VALIGN',(0,2),(9,2),'TOP'),

            # 3 row
            ('SPAN', (0, 3), (9, 3)),  # materiale

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # oggetto

            # 5row
            ('SPAN', (0, 5), (9, 5)),  # tipologia

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # d_letto_posa

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # d_letto_attesa

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # toro

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # spessore

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # larghezza

            # 11 row
            ('SPAN', (0, 11), (9, 11)),  # lunghezza

            # 12row
            ('SPAN', (0, 12), (9, 12)),  # h

            # 13 row
            ('SPAN', (0, 13), (9, 13)),  # descrizione

            # 14 row
            ('SPAN', (0, 14), (9, 14)),  # lavorazione

            # 15 row
            ('SPAN', (0, 15), (9, 15)),  # confronti

            # 16 row
            ('SPAN', (0, 16), (9, 16)),  # cronologia

            # 17 row
            ('SPAN', (0, 17), (9, 17)),  # bibliografia

            # 18 row
            ('SPAN', (0, 18), (9, 18)),  # autore scheda
            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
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
        T = INVLAP_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        W = _ar_val if is_arabic(lang) else (lambda v: v)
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
        intestazione = P("<b>" + T['sheet_title'] + "<br/>" + V(self.datestrfdate()) + "</b>", styNormal)
        # intestazione2 = Paragraph("<b>pyArchInit</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        # no custom logo set: the default one (Image('') used to crash)
        logo_path = lo_path_str or '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        alma = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        alma.drawHeight = 1.5 * inch * alma.drawHeight / alma.drawWidth
        alma.drawWidth = 1.5 * inch

        # 1 row
        sito = P("<b>" + T['site'] + "</b><br/>" + V(self.sito), styNormal)
        scheda_numero = P("<b>" + T['sheet_no'] + "</b><br/>" + V(self.scheda_numero), styNormal)

        # 2 row
        collocazione = P("<b>" + T['place'] + "</b><br/>" + V(self.collocazione), styNormal)

        # 3 row
        materiale = P("<b>" + T['material'] + "</b><br/>" + W(self.materiale), styNormal)

        # 4 row
        oggetto = P("<b>" + T['object'] + "</b><br/>" + V(self.oggetto), styNormal)

        # 5 row
        tipologia = P("<b>" + T['typology'] + "</b><br/>" + W(self.tipologia), styNormal)

        # 6 row
        d_letto_posa = P("<b>" + T['bed_lower'] + "</b><br/>" + W(self.d_letto_posa), styNormal)

        # 7 row
        d_letto_attesa = P("<b>" + T['bed_upper'] + "</b><br/>" + W(self.d_letto_attesa), styNormal)

        # 8 row
        toro = P("<b>" + T['torus'] + "</b><br/>" + W(self.toro), styNormal)

        # 9 row
        spessore = P("<b>" + T['thickness'] + "</b><br/>" + W(self.spessore), styNormal)

        # 10 row
        lunghezza = P("<b>" + T['length'] + "</b><br/>" + W(self.lunghezza), styNormal)

        # 11 row
        larghezza = P("<b>" + T['width'] + "</b><br/>" + W(self.larghezza), styNormal)

        # 12 row
        h = P("<b>" + T['h'] + "</b><br/>" + W(self.h), styNormal)

        # 13row
        lavorazione_e_stato_di_conservazione = P(
            "<b>" + T['working'] + "</b><br/>" + W(self.lavorazione_e_stato_di_conservazione), styNormal)

        # 14 row
        confronti = P("<b>" + T['comparisons'] + "</b><br/>" + W(self.confronti), styNormal)

        # 15 row
        cronologia = P("<b>" + T['chronology'] + "</b><br/>" + W(self.cronologia), styNormal)

        # 16 row
        compilatore = P("<b>" + T['compiler'] + "</b><br/>" + W(self.compilatore), styNormal)

        # 17 row
        descrizione = ''
        try:
            descrizione = P("<b>" + T['description'] + "</b><br/>" + W(self.descrizione), styDescrizione)
        except:
            pass

            # 18 row
        bibliografia = ''
        if len(eval(self.bibliografia) if self.bibliografia else []) > 0:
            for i in (eval(self.bibliografia) if self.bibliografia else []):  # gigi
                if bibliografia == '':
                    try:
                        bibliografia += (T['biblio_item']) % (
                        V(i[0]), V(i[1]), V(i[2]), V(i[3]), V(i[4]))
                    except:
                        pass
                else:
                    try:
                        bibliografia += ('<br/>' + T['biblio_item']) % (
                        V(i[0]), V(i[1]), V(i[2]), V(i[3]), V(i[4]))
                    except:
                        pass

        bibliografia = P("<b>" + T['bibliography'] + "</b><br/>" + bibliografia, styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [alma, '01', '02', '03', '04', '05', '06', intestazione, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', scheda_numero, '09'],  # 1 row ok
            [collocazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 2 row ok
            [materiale, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 3 row ok
            [oggetto, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [tipologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 5 row ok
            [d_letto_posa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 6 row ok
            [d_letto_attesa, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 7 row ok
            [toro, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 8 row ok
            [spessore, '02', '03', '04', '05', '06', '07', '08', '09'],  # 9 row ok
            [larghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 10 row ok
            [lunghezza, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 11 row ok
            [h, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 12 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 13 row ok
            [lavorazione_e_stato_di_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            # 14 row ok
            [confronti, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 15 row ok
            [cronologia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 16 row ok
            [bibliografia, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 17 row ok
            [compilatore, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 18 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # logo

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # scheda numero

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # collocazione
            #                   ('VALIGN',(0,2),(9,2),'TOP'),

            # 3 row
            ('SPAN', (0, 3), (9, 3)),  # materiale

            # 4 row
            ('SPAN', (0, 4), (9, 4)),  # oggetto

            # 5row
            ('SPAN', (0, 5), (9, 5)),  # tipologia

            # 6 row
            ('SPAN', (0, 6), (9, 6)),  # d_letto_posa

            # 7 row
            ('SPAN', (0, 7), (9, 7)),  # d_letto_attesa

            # 8 row
            ('SPAN', (0, 8), (9, 8)),  # toro

            # 9 row
            ('SPAN', (0, 9), (9, 9)),  # spessore

            # 10 row
            ('SPAN', (0, 10), (9, 10)),  # larghezza

            # 11 row
            ('SPAN', (0, 11), (9, 11)),  # lunghezza

            # 12row
            ('SPAN', (0, 12), (9, 12)),  # h

            # 13 row
            ('SPAN', (0, 13), (9, 13)),  # descrizione

            # 14 row
            ('SPAN', (0, 14), (9, 14)),  # lavorazione

            # 15 row
            ('SPAN', (0, 15), (9, 15)),  # confronti

            # 16 row
            ('SPAN', (0, 16), (9, 16)),  # cronologia

            # 17 row
            ('SPAN', (0, 17), (9, 17)),  # bibliografia

            # 18 row
            ('SPAN', (0, 18), (9, 18)),  # autore scheda
            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
class generate_reperti_pdf:
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Invlap_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_invlap_sheet = single_Invlap_pdf_sheet(records[i])
            elements.append(single_invlap_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'scheda_reperti_lapidei.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Invlapsheet, 'it'))
        f.close()

    def build_Invlap_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_invlap_sheet = single_Invlap_pdf_sheet(records[i])
            elements.append(single_invlap_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Stoneformular.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Invlapsheet, 'de'))
        f.close()
    def build_Invlap_sheets_en(self, records):
        self._build_Invlap_sheets_lang(records, 'en')

    def build_Invlap_sheets_pl(self, records):
        self._build_Invlap_sheets_lang(records, 'pl')

    def build_Invlap_sheets_ar(self, records):
        self._build_Invlap_sheets_lang(records, 'ar')

    def build_Invlap_sheets_fr(self, records):
        self._build_Invlap_sheets_lang(records, 'fr')

    def build_Invlap_sheets_es(self, records):
        self._build_Invlap_sheets_lang(records, 'es')

    def build_Invlap_sheets_ca(self, records):
        self._build_Invlap_sheets_lang(records, 'ca')

    def build_Invlap_sheets_ro(self, records):
        self._build_Invlap_sheets_lang(records, 'ro')

    def build_Invlap_sheets_pt(self, records):
        self._build_Invlap_sheets_lang(records, 'pt')

    def build_Invlap_sheets_el(self, records):
        self._build_Invlap_sheets_lang(records, 'el')

    def build_Invlap_sheets_blank(self, lang):
        """Blank stone-find sheet to fill in by hand (15 Dec 2026): the sheet
        of ``lang`` with every field empty, no date, on two full pages (19
        fields with room for a handwritten line do not fit on one): page 1
        identification and measurements, page 2 — under the title row again —
        description, working and state of preservation, comparisons, dating,
        bibliography and author. Written as «<sheet>_<blank>.pdf»; returns
        the path."""
        from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, blank_record, take_rows, write_blank_pdf
        from .pdf_lang_builder import pdf_lang
        lang = pdf_lang(lang)
        sheet = single_Invlap_pdf_sheet(blank_record(20))
        sheet.datestrfdate = lambda: ''
        if lang == 'it':
            table, name = sheet.create_sheet(), 'scheda_reperti_lapidei.pdf'
        elif lang == 'de':
            table, name = sheet.create_sheet_de(), 'Stoneformular.pdf'
        else:
            lang = label_lang(lang)
            table, name = sheet._create_sheet_lang(lang), INVLAP_LABELS[lang]['file_sheet']
        floor = HAND_LINE + 18          # 10 pt labels
        first = take_rows(table, range(0, 13))
        second = take_rows(table, [0] + list(range(13, 19)))
        pages = [FillFrame([first], [Grow(rows=(1, 2, 3, 4, 5), weights=(1, 1, 1, 1, 1), floor=floor)]),
                 FillFrame([second], [Grow(rows=(1, 2, 3, 4, 5), weights=(5, 2.5, 2, 1, 2), floor=floor)])]
        return write_blank_pdf(self.PDF_path, name, lang, pages,
                               lang_canvas(NumberedCanvas_Invlapsheet, lang))

    def _build_Invlap_sheets_lang(self, records, lang):
        lang = label_lang(lang)
        T = INVLAP_LABELS[lang]
        elements = []
        for i in range(len(records)):
            single_invlap_sheet = single_Invlap_pdf_sheet(records[i])
            elements.append(single_invlap_sheet._create_sheet_lang(lang))
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_sheet'])
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Invlapsheet, lang))
        f.close()   

