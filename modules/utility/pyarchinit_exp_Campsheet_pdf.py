
#! /usr/bin/env python
# -*- coding: utf-8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
                             stored in Postgres
    ------------------------------------------------------------------------
    begin                : 2007-12-01
    copyright            : (C) 2008 by Luca Mandolesi; Enzo Cocca <enzo.ccc@gmail.com>
    email                : pyarchinit at gmail.com
 ***************************************************************************/

/***************************************************************************/
*                                                                           *
*   This program is free software; you can redistribute it and/or modify   *
*   it under the terms of the GNU General Public License as published by    *
*   the Free Software Foundation; either version 2 of the License, or      *
*   (at your option) any later version.                                     *
*                                                                          *
/***************************************************************************/
"""

from datetime import date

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
from xml.sax.saxutils import escape as _xml_escape
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for


def _val_for(lang):
    """How a value goes into the markup: str() as always; in Arabic
    escaped and without 'None' (the Arabic Paragraph reads markup)."""
    return _ar_val if is_arabic(lang) else str


def _ar_val(value):
    return '' if value is None or str(value) == 'None' else _xml_escape(str(value))


def _esc(value):
    """Valore del DB pronto per un Paragraph: None -> '', «<» e «&» non spariscono."""
    return '' if value is None else _xml_escape(str(value))


def _esc_box(value):
    """Numero di cassa: la scheda Campioni lo manda già in grassetto
    («<b>3</b>»); si tiene il grassetto e si protegge il resto."""
    text = '' if value is None else str(value)
    if text.startswith('<b>') and text.endswith('</b>'):
        return '<b>' + _xml_escape(text[3:-4]) + '</b>'
    return _xml_escape(text)


# Labels of the English layouts, shared by Polish (14 Dec 2026): the sheet,
# the two lists and the box labels of the samples have one layout for both
# languages and read their text from here. Before, Polish fell back to the
# English PDFs. The English text is kept word for word ("Invatary N."
# included) so English exports do not change.
CAMP_LABELS = {
    'en': {
        'sheet_title': 'Sample Form', 'site': 'Site', 'sample_type': 'Sample Type',
        'sample_no': 'Sample N.', 'area': 'Area', 'su': 'SU', 'inv_no': 'Invatary N.',
        'description': 'Description', 'place': 'Place of conservation', 'box_no': 'Box N.',
        'index_title': '<b>SAMPLE LIST</b><br/><b>Site: %s,  Data: %s</b>',
        'index_inv': 'N° Inv. Material',
        'boxes_title': '<b>LIST BOX SAMPLES</b><br/><b>Site: %s,  Data: %s</b>',
        'boxes_no': 'N.', 'boxes_inv': 'Inv. N° /Sample Type', 'boxes_su': 'SU(Structure)',
        'label_box': 'Box N.', 'label_site': 'Site: ',
        'label_inv': 'List Inv. N./ Sample Type', 'label_su': 'List SU/(Structure)',
        'file_sheet': 'Sample_form.pdf', 'file_index': 'list_samples.pdf',
        'file_boxes': 'list_box_samples.pdf', 'file_labels': 'labels_box_samples.pdf',
    },
    'pl': {
        'sheet_title': 'Karta próbki', 'site': 'Stanowisko', 'sample_type': 'Rodzaj próbki',
        'sample_no': 'Nr próbki', 'area': 'Obszar', 'su': 'JS', 'inv_no': 'Nr inwentarza zabytku',
        'description': 'Opis', 'place': 'Miejsce przechowywania', 'box_no': 'Nr skrzynki',
        'index_title': '<b>WYKAZ PRÓBEK</b><br/><b>Stanowisko: %s,  Data: %s</b>',
        'index_inv': 'Nr inw. zabytku',
        'boxes_title': '<b>WYKAZ SKRZYNEK Z PRÓBKAMI</b><br/><b>Stanowisko: %s,  Data: %s</b>',
        'boxes_no': 'Nr', 'boxes_inv': 'Nr inw./Rodzaj próbki', 'boxes_su': 'JS(struktura)',
        'label_box': 'Skrzynka nr ', 'label_site': 'Stanowisko: ',
        'label_inv': 'Wykaz nr inw./rodzaj próbki', 'label_su': 'Wykaz JS/(struktura)',
        'file_sheet': 'Karta_probki.pdf', 'file_index': 'Wykaz_probek.pdf',
        'file_boxes': 'Wykaz_skrzynek_probek.pdf', 'file_labels': 'Etykiety_skrzynek_probek.pdf',
    },
    # Arabic (15 Dec 2026): right to left in DejaVu Sans; English when
    # Arabic cannot be drawn (label_lang).
    'ar': {
        'sheet_title': 'بطاقة العينة', 'site': 'الموقع', 'sample_type': 'نوع العينة',
        'sample_no': 'رقم العينة', 'area': 'المنطقة', 'su': 'الوحدة الطبقية', 'inv_no': 'رقم جرد المواد',
        'description': 'الوصف', 'place': 'مكان الحفظ', 'box_no': 'رقم الصندوق',
        'index_title': '<b>قائمة العينات</b><br/><b>الموقع: %s، التاريخ: %s</b>',
        'index_inv': 'رقم جرد المواد',
        'boxes_title': '<b>قائمة صناديق العينات</b><br/><b>الموقع: %s، التاريخ: %s</b>',
        'boxes_no': 'رقم', 'boxes_inv': 'رقم الجرد / نوع العينة', 'boxes_su': 'الوحدة الطبقية / الهيكل',
        'label_box': 'صندوق رقم ', 'label_site': 'الموقع: ',
        'label_inv': 'قائمة أرقام الجرد / أنواع العينات', 'label_su': 'قائمة الوحدات الطبقية / الهياكل',
        'file_sheet': 'Bitaqat_al_Ayyina.pdf', 'file_index': 'Qaimat_al_Ayyinat.pdf',
        'file_boxes': 'Qaimat_Sanadiq_al_Ayyinat.pdf', 'file_labels': 'Mulsaqat_Sanadiq_al_Ayyinat.pdf',
    },
    # French, Spanish, Catalan, Romanian, Portuguese, Greek (15 Dec 2026):
    # before, the English PDFs. Unit codes as in pyarchinit_i18n_stratigraphic.
    'fr': {
        'sheet_title': 'Fiche échantillon', 'site': 'Site', 'sample_type': "Type d'échantillon",
        'sample_no': "N° d'échantillon", 'area': 'Zone', 'su': 'US', 'inv_no': 'N° inv. mobilier',
        'description': 'Description', 'place': 'Lieu de conservation', 'box_no': 'N° caisse',
        'index_title': '<b>LISTE DES ÉCHANTILLONS</b><br/><b>Site : %s,  Date : %s</b>',
        'index_inv': 'N° inv. mobilier',
        'boxes_title': "<b>LISTE DES CAISSES D'ÉCHANTILLONS</b><br/><b>Site : %s,  Date : %s</b>",
        'boxes_no': 'N°', 'boxes_inv': "N° inv. / type d'échantillon", 'boxes_su': 'US (structure)',
        'label_box': 'Caisse n° ', 'label_site': 'Site : ',
        'label_inv': "Liste n° inv. / type d'échantillon", 'label_su': 'Liste US / (structure)',
        'file_sheet': 'Fiche_echantillon.pdf', 'file_index': 'Liste_echantillons.pdf',
        'file_boxes': 'Liste_caisses_echantillons.pdf', 'file_labels': 'Etiquettes_caisses_echantillons.pdf',
    },
    'es': {
        'sheet_title': 'Ficha de muestra', 'site': 'Sitio', 'sample_type': 'Tipo de muestra',
        'sample_no': 'N.º de muestra', 'area': 'Área', 'su': 'UE', 'inv_no': 'N.º inv. material',
        'description': 'Descripción', 'place': 'Lugar de conservación', 'box_no': 'N.º caja',
        'index_title': '<b>LISTA DE MUESTRAS</b><br/><b>Sitio: %s,  Fecha: %s</b>',
        'index_inv': 'N.º inv. material',
        'boxes_title': '<b>LISTA DE CAJAS DE MUESTRAS</b><br/><b>Sitio: %s,  Fecha: %s</b>',
        'boxes_no': 'N.º', 'boxes_inv': 'N.º inv. / tipo de muestra', 'boxes_su': 'UE (estructura)',
        'label_box': 'Caja n.º ', 'label_site': 'Sitio: ',
        'label_inv': 'Lista n.º inv. / tipo de muestra', 'label_su': 'Lista UE / (estructura)',
        'file_sheet': 'Ficha_muestra.pdf', 'file_index': 'Lista_muestras.pdf',
        'file_boxes': 'Lista_cajas_muestras.pdf', 'file_labels': 'Etiquetas_cajas_muestras.pdf',
    },
    'ca': {
        'sheet_title': 'Fitxa de mostra', 'site': 'Jaciment', 'sample_type': 'Tipus de mostra',
        'sample_no': 'Núm. de mostra', 'area': 'Àrea', 'su': 'UE', 'inv_no': 'Núm. inv. material',
        'description': 'Descripció', 'place': 'Lloc de conservació', 'box_no': 'Núm. caixa',
        'index_title': '<b>LLISTA DE MOSTRES</b><br/><b>Jaciment: %s,  Data: %s</b>',
        'index_inv': 'Núm. inv. material',
        'boxes_title': '<b>LLISTA DE CAIXES DE MOSTRES</b><br/><b>Jaciment: %s,  Data: %s</b>',
        'boxes_no': 'Núm.', 'boxes_inv': 'Núm. inv. / tipus de mostra', 'boxes_su': 'UE (estructura)',
        'label_box': 'Caixa núm. ', 'label_site': 'Jaciment: ',
        'label_inv': 'Llista núm. inv. / tipus de mostra', 'label_su': 'Llista UE / (estructura)',
        'file_sheet': 'Fitxa_mostra.pdf', 'file_index': 'Llista_mostres.pdf',
        'file_boxes': 'Llista_caixes_mostres.pdf', 'file_labels': 'Etiquetes_caixes_mostres.pdf',
    },
    'ro': {
        'sheet_title': 'Fișa eșantionului', 'site': 'Sit', 'sample_type': 'Tip eșantion',
        'sample_no': 'Nr. eșantion', 'area': 'Zonă', 'su': 'US', 'inv_no': 'Nr. inv. material',
        'description': 'Descriere', 'place': 'Loc de conservare', 'box_no': 'Nr. cutie',
        'index_title': '<b>LISTA EȘANTIOANELOR</b><br/><b>Sit: %s,  Data: %s</b>',
        'index_inv': 'Nr. inv. material',
        'boxes_title': '<b>LISTA CUTIILOR CU EȘANTIOANE</b><br/><b>Sit: %s,  Data: %s</b>',
        'boxes_no': 'Nr.', 'boxes_inv': 'Nr. inv. / tip eșantion', 'boxes_su': 'US (structură)',
        'label_box': 'Cutia nr. ', 'label_site': 'Sit: ',
        'label_inv': 'Lista nr. inv. / tip eșantion', 'label_su': 'Lista US / (structură)',
        'file_sheet': 'Fisa_esantion.pdf', 'file_index': 'Lista_esantioane.pdf',
        'file_boxes': 'Lista_cutii_esantioane.pdf', 'file_labels': 'Etichete_cutii_esantioane.pdf',
    },
    'pt': {
        'sheet_title': 'Ficha de amostra', 'site': 'Sítio', 'sample_type': 'Tipo de amostra',
        'sample_no': 'N.º de amostra', 'area': 'Área', 'su': 'UE', 'inv_no': 'N.º inv. material',
        'description': 'Descrição', 'place': 'Local de conservação', 'box_no': 'N.º caixa',
        'index_title': '<b>LISTA DE AMOSTRAS</b><br/><b>Sítio: %s,  Data: %s</b>',
        'index_inv': 'N.º inv. material',
        'boxes_title': '<b>LISTA DE CAIXAS DE AMOSTRAS</b><br/><b>Sítio: %s,  Data: %s</b>',
        'boxes_no': 'N.º', 'boxes_inv': 'N.º inv. / tipo de amostra', 'boxes_su': 'UE (estrutura)',
        'label_box': 'Caixa n.º ', 'label_site': 'Sítio: ',
        'label_inv': 'Lista n.º inv. / tipo de amostra', 'label_su': 'Lista UE / (estrutura)',
        'file_sheet': 'Ficha_amostra.pdf', 'file_index': 'Lista_amostras.pdf',
        'file_boxes': 'Lista_caixas_amostras.pdf', 'file_labels': 'Etiquetas_caixas_amostras.pdf',
    },
    'el': {
        'sheet_title': 'Δελτίο δείγματος', 'site': 'Θέση', 'sample_type': 'Τύπος δείγματος',
        'sample_no': 'Αρ. δείγματος', 'area': 'Περιοχή', 'su': 'ΣΜ', 'inv_no': 'Αρ. ευρετηρίου υλικού',
        'description': 'Περιγραφή', 'place': 'Τόπος φύλαξης', 'box_no': 'Αρ. κιβωτίου',
        'index_title': '<b>ΚΑΤΑΛΟΓΟΣ ΔΕΙΓΜΑΤΩΝ</b><br/><b>Θέση: %s,  Ημερομηνία: %s</b>',
        'index_inv': 'Αρ. ευρετ. υλικού',
        'boxes_title': '<b>ΚΑΤΑΛΟΓΟΣ ΚΙΒΩΤΙΩΝ ΔΕΙΓΜΑΤΩΝ</b><br/><b>Θέση: %s,  Ημερομηνία: %s</b>',
        'boxes_no': 'Αρ.', 'boxes_inv': 'Αρ. ευρετ. / τύπος δείγματος', 'boxes_su': 'ΣΜ (κατασκευή)',
        'label_box': 'Κιβώτιο αρ. ', 'label_site': 'Θέση: ',
        'label_inv': 'Κατάλογος αρ. ευρετ. / τύπων δείγματος', 'label_su': 'Κατάλογος ΣΜ / (κατασκευή)',
        'file_sheet': 'Deltio_deigmatos.pdf', 'file_index': 'Katalogos_deigmaton.pdf',
        'file_boxes': 'Katalogos_kivotion_deigmaton.pdf', 'file_labels': 'Etiketes_kivotion_deigmaton.pdf',
    },
}


class NumberedCanvas_Campionisheet(canvas.Canvas):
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


class NumberedCanvas_Campioniindex(canvas.Canvas):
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


class single_Campioni_pdf_sheet(object):
    def __init__(self, data):
        self.sito = data[0]  # 1 - Sito
        self.numero_campione = data[1]  # 2 - Numero campione
        self.tipo_campione = data[2]  # 3 - Tipo campione
        self.descrizione = data[3]  # 4 - Descrizione
        self.area = data[4]  # 5 - Area
        self.us = data[5]  # 6 - us
        self.numero_inventario = data[6]  # 7 - numero inventario materiale
        self.luogo_conservazione = data[7]  # 8 - luogo_conservazione
        self.nr_cassa = data[8]  # 9 - nr cassa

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
        intestazione = Paragraph("<b>SCHEDA CAMPIONI<br/></b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        #logo_path = lo_path_str#'{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Sito</b><br/>" + str(self.sito), styNormal)
        tipo_campione = Paragraph("<b>Tipo campione</b><br/>" + str(self.tipo_campione), styNormal)
        nr_campione = Paragraph("<b>N° campione</b><br/>" + str(self.numero_campione), styNormal)

        # 2 row
        area = Paragraph("<b>Area</b><br/>" + str(self.area), styNormal)
        us = Paragraph("<b>US</b><br/>" + str(self.us), styNormal)
        nr_inventario = Paragraph("<b>N° inventario</b><br/>" + str(self.numero_inventario), styNormal)

        # 4 row
        descrizione = Paragraph("<b>Descrizione</b><br/>" + str(self.descrizione), styDescrizione)

        # 4 row
        luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione), styNormal)
        nr_cassa = Paragraph("<b>N° cassa</b><br/>" + str(self.nr_cassa), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', nr_campione, '09'],  # 1 row ok
            [tipo_campione, '01', '02', '03', '04', '05', '06', '07', '08' '09'],  # 2 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 3 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [nr_cassa, '01', '02', '03', '04', '05', luogo_conservazione, '07', '08', '09']  # 5 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # dnr campione

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # sito
            ('HALIGN', (0, 2), (9, 2), 'CENTER'),

            # 3 row
            ('SPAN', (0, 3), (2, 3)),  # area
            ('SPAN', (3, 3), (5, 3)),  # us
            ('SPAN', (6, 3), (9, 3)),  # inventario
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # descrizione

            # 5 row
            ('SPAN', (0, 5), (5, 5)),  # elementi_reperto
            ('SPAN', (6, 5), (9, 5)),  # elementi_reperto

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
        intestazione = Paragraph("<b>FORMULAR PROBEN<br/>" + str(self.datestrfdate()) + "</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        #logo_path = lo_path_str#'{}{}{}'.format(home_DB_path, os.sep, 'logo_de.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = Paragraph("<b>Ausgrabungsstätte</b><br/>" + str(self.sito), styNormal)
        tipo_campione = Paragraph("<b>Probentyp</b><br/>" + str(self.tipo_campione), styNormal)
        nr_campione = Paragraph("<b>N° Proben</b><br/>" + str(self.numero_campione), styNormal)

        # 2 row
        area = Paragraph("<b>Areal</b><br/>" + str(self.area), styNormal)
        us = Paragraph("<b>SE</b><br/>" + str(self.us), styNormal)
        nr_inventario = Paragraph("<b>N° Inventar</b><br/>" + str(self.numero_inventario), styNormal)

        # 4 row
        descrizione = Paragraph("<b>Beschreibung</b><br/>" + str(self.descrizione), styDescrizione)

        # 4 row
        luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>" + str(self.luogo_conservazione), styNormal)
        nr_cassa = Paragraph("<b>N° Box</b><br/>" + str(self.nr_cassa), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', nr_campione, '09'],  # 1 row ok
            [tipo_campione, '01', '02', '03', '04', '05', '06', '07', '08' '09'],  # 2 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 3 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [nr_cassa, '01', '02', '03', '04', '05', luogo_conservazione, '07', '08', '09']  # 5 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # dnr campione

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # sito
            ('HALIGN', (0, 2), (9, 2), 'CENTER'),

            # 3 row
            ('SPAN', (0, 3), (2, 3)),  # area
            ('SPAN', (3, 3), (5, 3)),  # us
            ('SPAN', (6, 3), (9, 3)),  # inventario
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # descrizione

            # 5 row
            ('SPAN', (0, 5), (5, 5)),  # elementi_reperto
            ('SPAN', (6, 5), (9, 5)),  # elementi_reperto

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

    def _create_sheet_lang(self, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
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
        intestazione = P("<b>" + T['sheet_title'] + "<br/>" + V(self.datestrfdate()) + "</b>", styNormal)

        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        #logo_path = lo_path_str#'{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        # 1 row
        sito = P("<b>" + T['site'] + "</b><br/>" + V(self.sito), styNormal)
        tipo_campione = P("<b>" + T['sample_type'] + "</b><br/>" + V(self.tipo_campione), styNormal)
        nr_campione = P("<b>" + T['sample_no'] + "</b><br/>" + V(self.numero_campione), styNormal)

        # 2 row
        area = P("<b>" + T['area'] + "</b><br/>" + V(self.area), styNormal)
        us = P("<b>" + T['su'] + "</b><br/>" + V(self.us), styNormal)
        nr_inventario = P("<b>" + T['inv_no'] + "</b><br/>" + V(self.numero_inventario), styNormal)

        # 4 row
        descrizione = P("<b>" + T['description'] + "</b><br/>" + V(self.descrizione), styDescrizione)

        # 4 row
        luogo_conservazione = P("<b>" + T['place'] + "</b><br/>" + V(self.luogo_conservazione), styNormal)
        nr_cassa = P("<b>" + T['box_no'] + "</b><br/>" + V(self.nr_cassa), styNormal)

        # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [intestazione, '01', '02', '03', '04', '05', '06', logo, '08', '09'],  # 0 row ok
            [sito, '01', '02', '03', '04', '05', '06', '07', nr_campione, '09'],  # 1 row ok
            [tipo_campione, '01', '02', '03', '04', '05', '06', '07', '08' '09'],  # 2 row ok
            [area, '01', '02', us, '04', '05', nr_inventario, '07', '08', '09'],  # 3 row ok
            [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09'],  # 4 row ok
            [nr_cassa, '01', '02', '03', '04', '05', luogo_conservazione, '07', '08', '09']  # 5 row ok
        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            # 0 row
            ('SPAN', (0, 0), (6, 0)),  # intestazione
            ('SPAN', (7, 0), (9, 0)),  # intestazione

            # 1 row
            ('SPAN', (0, 1), (7, 1)),  # sito
            ('SPAN', (8, 1), (9, 1)),  # dnr campione

            # 2 row
            ('SPAN', (0, 2), (9, 2)),  # sito
            ('HALIGN', (0, 2), (9, 2), 'CENTER'),

            # 3 row
            ('SPAN', (0, 3), (2, 3)),  # area
            ('SPAN', (3, 3), (5, 3)),  # us
            ('SPAN', (6, 3), (9, 3)),  # inventario
            ('VALIGN', (0, 3), (9, 3), 'TOP'),

            # 3 row
            ('SPAN', (0, 4), (9, 4)),  # descrizione

            # 5 row
            ('SPAN', (0, 5), (5, 5)),  # elementi_reperto
            ('SPAN', (6, 5), (9, 5)),  # elementi_reperto

            ('VALIGN', (0, 0), (-1, -1), 'TOP')

        ]

        t = Table(cell_schema, colWidths=50, rowHeights=None, style=table_style)

        return t
class Box_labels_Campioni_pdf_sheet(object):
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

    def create_sheet(self):
        styleSheet = getSampleStyleSheet()

        styleSheet.add(ParagraphStyle(name='Cassa Label'))
        styleSheet.add(ParagraphStyle(name='Sito Label'))

        styCassaLabel = styleSheet['Cassa Label']
        styCassaLabel.spaceBefore = 0
        styCassaLabel.spaceAfter = 0
        styCassaLabel.alignment = 2  # RIGHT
        styCassaLabel.leading = 25
        styCassaLabel.fontSize = 30

        styCassaLabel.fontName = 'Cambria'
        stySitoLabel = styleSheet['Sito Label']
        stySitoLabel.spaceBefore = 0
        stySitoLabel.spaceAfter = 0
        stySitoLabel.alignment = 0  # LEFT
        stySitoLabel.leading = 25
        stySitoLabel.fontSize = 18
        stySitoLabel.fontStyle = 'bold'
        stySitoLabel.fontName = 'Cambria'
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 10
        styNormal.spaceAfter = 10
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 14
        styNormal.leading = 15
        styNormal.fontName = 'Cambria'
        # format labels
        
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        #logo_path = lo_path_str# '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        num_cassa = Paragraph("<b>N° Cassa </b>" + str(self.cassa), styCassaLabel)
        sito = Paragraph("<b>Sito: </b>" + str(self.sito), stySitoLabel)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = Paragraph("<b>Elenco n. inv. / Tipo campione</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = Paragraph("<b>Elenco n. inv. / Tipo campione</b><br/>" + str(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>Elenco US/(struttura)</b>", styNormal)
        else:
            elenco_us = Paragraph("<b>Elenco US/(struttura)</b><br/>" + str(self.elenco_us), styNormal)

            # luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),styNormal)

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [logo, '01', '02', '03', '04', '05', num_cassa, '07', '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_us, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_inv_tip_rep, '01', '02', '03', '04', '05', '06', '07', '08', '09']

        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0, colors.white),  # ,0.0,colors.black
            # 0 row
            ('SPAN', (0, 0), (5, 0)),  # elenco US
            ('SPAN', (6, 0), (9, 0)),  # elenco US
            ('HALIGN', (0, 0), (9, 0), 'LEFT'),
            ('VALIGN', (6, 0), (9, 0), 'TOP'),
            ('HALIGN', (6, 0), (9, 0), 'RIGHT'),

            ('SPAN', (0, 1), (9, 1)),  # elenco US
            ('HALIGN', (0, 1), (9, 1), 'LEFT'),

            ('SPAN', (0, 2), (9, 2)),  # intestazione
            ('VALIGN', (0, 2), (9, 2), 'TOP'),
            # 1 row
            ('SPAN', (0, 3), (9, 3)),  # elenco US
            ('VALIGN', (0, 3), (9, 3), 'TOP')

        ]

        colWidths = None
        rowHeights = None
        # colWidths=[80,80,80, 80,80, 80,80,80,80, 80]
        t = Table(cell_schema, colWidths, rowHeights, style=table_style)

        return t
    def create_sheet_de(self):
        styleSheet = getSampleStyleSheet()

        styleSheet.add(ParagraphStyle(name='Cassa Label'))
        styleSheet.add(ParagraphStyle(name='Sito Label'))

        styCassaLabel = styleSheet['Cassa Label']
        styCassaLabel.spaceBefore = 0
        styCassaLabel.spaceAfter = 0
        styCassaLabel.alignment = 2  # RIGHT
        styCassaLabel.leading = 25
        styCassaLabel.fontSize = 30

        styCassaLabel.fontName = 'Cambria'
        stySitoLabel = styleSheet['Sito Label']
        stySitoLabel.spaceBefore = 0
        stySitoLabel.spaceAfter = 0
        stySitoLabel.alignment = 0  # LEFT
        stySitoLabel.leading = 25
        stySitoLabel.fontSize = 18
        stySitoLabel.fontStyle = 'bold'
        stySitoLabel.fontName = 'Cambria'
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 10
        styNormal.spaceAfter = 10
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 14
        styNormal.leading = 15
        styNormal.fontName = 'Cambria'

        # format labels
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        #logo_path = lo_path_str# '{}{}{}'.format(home_DB_path, os.sep, 'logo_de.jpg')
        logo = Image(logo_path)

        ##      if test_image.drawWidth < 800:

        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch

        num_cassa = Paragraph("<b>Box N.</b>" + str(self.cassa), styCassaLabel)
        sito = Paragraph("<b>Ausgrabungsstätte: </b>" + str(self.sito), stySitoLabel)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = Paragraph("<b>Listen N° Inv. / Probentyp</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = Paragraph("<b>Listen N° Inv. / Probentyp</b><br/>" + str(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>Listen SE/(Struktur)</b>", styNormal)
        else:
            elenco_us = Paragraph("<b>Listen SE/(Struktur)</b><br/>" + str(self.elenco_us), styNormal)

            # luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),styNormal)

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [logo, '01', '02', '03', '04', '05', num_cassa, '07', '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_us, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_inv_tip_rep, '01', '02', '03', '04', '05', '06', '07', '08', '09']

        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0, colors.white),  # ,0.0,colors.black
            # 0 row
            ('SPAN', (0, 0), (5, 0)),  # elenco US
            ('SPAN', (6, 0), (9, 0)),  # elenco US
            ('HALIGN', (0, 0), (9, 0), 'LEFT'),
            ('VALIGN', (6, 0), (9, 0), 'TOP'),
            ('HALIGN', (6, 0), (9, 0), 'RIGHT'),

            ('SPAN', (0, 1), (9, 1)),  # elenco US
            ('HALIGN', (0, 1), (9, 1), 'LEFT'),

            ('SPAN', (0, 2), (9, 2)),  # intestazione
            ('VALIGN', (0, 2), (9, 2), 'TOP'),
            # 1 row
            ('SPAN', (0, 3), (9, 3)),  # elenco US
            ('VALIGN', (0, 3), (9, 3), 'TOP')

        ]

        colWidths = None
        rowHeights = None
        # colWidths=[80,80,80, 80,80, 80,80,80,80, 80]
        t = Table(cell_schema, colWidths, rowHeights, style=table_style)

        return t
    def create_sheet_en(self):
        return self._create_sheet_lang('en')

    def create_sheet_pl(self):
        return self._create_sheet_lang('pl')

    def create_sheet_ar(self):
        return self._create_sheet_lang('ar')

    def _create_sheet_lang(self, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()

        styleSheet.add(ParagraphStyle(name='Cassa Label'))
        styleSheet.add(ParagraphStyle(name='Sito Label'))

        styCassaLabel = styleSheet['Cassa Label']
        styCassaLabel.spaceBefore = 0
        styCassaLabel.spaceAfter = 0
        styCassaLabel.alignment = 2  # RIGHT
        styCassaLabel.leading = 25
        styCassaLabel.fontSize = 30

        styCassaLabel.fontName = 'Cambria'
        stySitoLabel = styleSheet['Sito Label']
        stySitoLabel.spaceBefore = 0
        stySitoLabel.spaceAfter = 0
        stySitoLabel.alignment = 0  # LEFT
        stySitoLabel.leading = 25
        stySitoLabel.fontSize = 18
        stySitoLabel.fontStyle = 'bold'
        stySitoLabel.fontName = 'Cambria'
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 10
        styNormal.spaceAfter = 10
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 14
        styNormal.leading = 15
        styNormal.fontName = 'Cambria'

        # format labels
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

        num_cassa = P("<b>" + T['label_box'] + "</b>" + (_esc_box(self.cassa) if is_arabic(lang) else str(self.cassa)), styCassaLabel)
        sito = P("<b>" + T['label_site'] + "</b>" + V(self.sito), stySitoLabel)

        if self.elenco_inv_tip_rep == None:
            elenco_inv_tip_rep = P("<b>" + T['label_inv'] + "</b><br/>", styNormal)
        else:
            elenco_inv_tip_rep = P("<b>" + T['label_inv'] + "</b><br/>" + V(self.elenco_inv_tip_rep),
                                           styNormal)

        if self.elenco_us == None:
            elenco_us = P("<b>" + T['label_su'] + "</b>", styNormal)
        else:
            elenco_us = P("<b>" + T['label_su'] + "</b><br/>" + V(self.elenco_us), styNormal)

            # luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),styNormal)

            # schema
        cell_schema = [  # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
            [logo, '01', '02', '03', '04', '05', num_cassa, '07', '08', '09'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_us, '01', '02', '03', '04', '05', '06', '07', '08', '09'],
            [elenco_inv_tip_rep, '01', '02', '03', '04', '05', '06', '07', '08', '09']

        ]

        # table style
        table_style = [

            ('GRID', (0, 0), (-1, -1), 0, colors.white),  # ,0.0,colors.black
            # 0 row
            ('SPAN', (0, 0), (5, 0)),  # elenco US
            ('SPAN', (6, 0), (9, 0)),  # elenco US
            ('HALIGN', (0, 0), (9, 0), 'LEFT'),
            ('VALIGN', (6, 0), (9, 0), 'TOP'),
            ('HALIGN', (6, 0), (9, 0), 'RIGHT'),

            ('SPAN', (0, 1), (9, 1)),  # elenco US
            ('HALIGN', (0, 1), (9, 1), 'LEFT'),

            ('SPAN', (0, 2), (9, 2)),  # intestazione
            ('VALIGN', (0, 2), (9, 2), 'TOP'),
            # 1 row
            ('SPAN', (0, 3), (9, 3)),  # elenco US
            ('VALIGN', (0, 3), (9, 3), 'TOP')

        ]

        colWidths = None
        rowHeights = None
        # colWidths=[80,80,80, 80,80, 80,80,80,80, 80]
        t = Table(cell_schema, colWidths, rowHeights, style=table_style)

        return t
class CASSE_index_pdf_sheet(object):
    def __init__(self, data):
        self.cassa = data[0]  # 1 - Cassa
        self.elenco_inv_tip_camp = data[1]  # 2-  elenco US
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

        num_cassa = Paragraph("<b>N.</b><br/>" + _esc_box(self.cassa), styNormal)

        if self.elenco_inv_tip_camp == None:
            elenco_inv_tip_camp = Paragraph('<b>N° inv./Tipo campione</b><br/>', styNormal)
        else:
            elenco_inv_tip_camp = Paragraph("<b>N° inv./Tipo campione</b><br/>" + _esc(self.elenco_inv_tip_camp),
                                            styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>US(struttura)</b><br/>", styNormal)
        else:
            elenco_us = Paragraph("<b>US(struttura)</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_camp,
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

        num_cassa = Paragraph("<b>N.</b><br/>" + _esc_box(self.cassa), styNormal)

        if self.elenco_inv_tip_camp == None:
            elenco_inv_tip_camp = Paragraph("<b>N° Inv./Probentyp</b><br/>", styNormal)
        else:
            elenco_inv_tip_camp = Paragraph("<b>N° Inv./Probentyp</b><br/>" + _esc(self.elenco_inv_tip_camp),
                                            styNormal)

        if self.elenco_us == None:
            elenco_us = Paragraph("<b>SE(Struktur)</b><br/>", styNormal)
        else:
            elenco_us = Paragraph("<b>SE(Struktur)</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_camp,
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
        T = CAMP_LABELS[lang]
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

        num_cassa = P("<b>" + T['boxes_no'] + "</b><br/>" + _esc_box(self.cassa), styNormal)

        if self.elenco_inv_tip_camp == None:
            elenco_inv_tip_camp = P("<b>" + T['boxes_inv'] + "</b><br/>", styNormal)
        else:
            elenco_inv_tip_camp = P("<b>" + T['boxes_inv'] + "</b><br/>" + _esc(self.elenco_inv_tip_camp),
                                            styNormal)

        if self.elenco_us == None:
            elenco_us = P("<b>" + T['boxes_su'] + "</b><br/>", styNormal)
        else:
            elenco_us = P("<b>" + T['boxes_su'] + "</b><br/>" + _esc(self.elenco_us), styNormal)

        luogo_conservazione = P("<b>" + T['place'] + "</b><br/>" + _esc(self.luogo_conservazione), styNormal)

        data = [num_cassa,
                elenco_inv_tip_camp,
                elenco_us,
                luogo_conservazione]

        return data 
    def makeStyles(self):
        styles = TableStyle(
            [('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')])  # finale

        return styles


class Campioni_index_pdf_sheet(object):
    def __init__(self, data):
        self.sito = data[0]  # 1 - sito
        self.numero_campione = data[1]  # 2- numero campione
        self.tipo_campione = data[2]  # 3 - Tipo campione
        self.descrizione = data[3]  # 4 - descrizione
        self.area = data[4]  # 5 - area
        self.us = data[5]  # 6 - us
        self.numero_inventario_materiale = data[6]  # 7 - numero inventario materiale
        self.luogo_conservazione = data[7]  # 8 - conservazione
        self.nr_cassa = data[8]  # 9 - nr_cassa

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # self.unzip_rapporti_stratigrafici()

        num_campione = Paragraph("<b>N° Camp.</b><br/>" + str(self.numero_campione), styNormal)

        if self.tipo_campione == None:
            tipo_campione = Paragraph("<b>Tipo campione</b><br/>", styNormal)
        else:
            tipo_campione = Paragraph("<b>Tipo campione</b><br/>" + str(self.tipo_campione), styNormal)

        if str(self.area) == "None":
            area = Paragraph("<b>Area</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Area</b><br/>" + str(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>US</b><br/>", styNormal)
        else:
            us = Paragraph("<b>US</b><br/>" + str(self.us), styNormal)

        if self.numero_inventario_materiale == None:
            numero_inventario_materiale = Paragraph("<b>N° inv. materiale</b><br/>", styNormal)
        else:
            numero_inventario_materiale = Paragraph(
                "<b>N° inv. materiale</b><br/>" + str(self.numero_inventario_materiale), styNormal)

        if self.luogo_conservazione == None:
            luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>", styNormal)
        else:
            luogo_conservazione = Paragraph("<b>Luogo di conservazione</b><br/>" + str(self.luogo_conservazione),
                                            styNormal)

        if self.nr_cassa == None:
            nr_cassa = Paragraph("<b>N° cassa</b><br/>", styNormal)
        else:
            nr_cassa = Paragraph("<b>N° cassa</b><br/>" + str(self.nr_cassa), styNormal)

        data = [num_campione,
                tipo_campione,
                area,
                us,
                numero_inventario_materiale,
                luogo_conservazione,
                nr_cassa]

        return data
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # self.unzip_rapporti_stratigrafici()

        num_campione = Paragraph("<b>N° Proben</b><br/>" + str(self.numero_campione), styNormal)

        if self.tipo_campione == None:
            tipo_campione = Paragraph("<b>Probentyp</b><br/>", styNormal)
        else:
            tipo_campione = Paragraph("<b>Probentyp</b><br/>" + str(self.tipo_campione), styNormal)

        if str(self.area) == "None":
            area = Paragraph("<b>Areal</b><br/>", styNormal)
        else:
            area = Paragraph("<b>Areal</b><br/>" + str(self.area), styNormal)

        if str(self.us) == "None":
            us = Paragraph("<b>SE</b><br/>", styNormal)
        else:
            us = Paragraph("<b>SE</b><br/>" + str(self.us), styNormal)

        if self.numero_inventario_materiale == None:
            numero_inventario_materiale = Paragraph("<b>N° Inv. Material</b><br/>", styNormal)
        else:
            numero_inventario_materiale = Paragraph(
                "<b>N° Inv. Material</b><br/>" + str(self.numero_inventario_materiale), styNormal)

        if self.luogo_conservazione == None:
            luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>", styNormal)
        else:
            luogo_conservazione = Paragraph("<b>Ort der Erhaltung</b><br/>" + str(self.luogo_conservazione),
                                            styNormal)

        if self.nr_cassa == None:
            nr_cassa = Paragraph("<b>N° Box</b><br/>", styNormal)
        else:
            nr_cassa = Paragraph("<b>N° Box</b><br/>" + str(self.nr_cassa), styNormal)

        data = [num_campione,
                tipo_campione,
                area,
                us,
                numero_inventario_materiale,
                luogo_conservazione,
                nr_cassa]

        return data
    def getTable_en(self):
        return self._getTable_lang('en')

    def getTable_pl(self):
        return self._getTable_lang('pl')

    def getTable_ar(self):
        return self._getTable_lang('ar')

    def _getTable_lang(self, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
        P = paragraph_for(lang)
        V = _val_for(lang)
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'

        # self.unzip_rapporti_stratigrafici()

        num_campione = P("<b>" + T['sample_no'] + "</b><br/>" + V(self.numero_campione), styNormal)

        if self.tipo_campione == None:
            tipo_campione = P("<b>" + T['sample_type'] + "</b><br/>", styNormal)
        else:
            tipo_campione = P("<b>" + T['sample_type'] + "</b><br/>" + V(self.tipo_campione), styNormal)

        if str(self.area) == "None":
            area = P("<b>" + T['area'] + "</b><br/>", styNormal)
        else:
            area = P("<b>" + T['area'] + "</b><br/>" + V(self.area), styNormal)

        if str(self.us) == "None":
            us = P("<b>" + T['su'] + "</b><br/>", styNormal)
        else:
            us = P("<b>" + T['su'] + "</b><br/>" + V(self.us), styNormal)

        if self.numero_inventario_materiale == None:
            numero_inventario_materiale = P("<b>" + T['index_inv'] + "</b><br/>", styNormal)
        else:
            numero_inventario_materiale = P(
                "<b>" + T['index_inv'] + "</b><br/>" + V(self.numero_inventario_materiale), styNormal)

        if self.luogo_conservazione == None:
            luogo_conservazione = P("<b>" + T['place'] + "</b><br/>", styNormal)
        else:
            luogo_conservazione = P("<b>" + T['place'] + "</b><br/>" + V(self.luogo_conservazione),
                                            styNormal)

        if self.nr_cassa == None:
            nr_cassa = P("<b>" + T['box_no'] + "</b><br/>", styNormal)
        else:
            nr_cassa = P("<b>" + T['box_no'] + "</b><br/>" + V(self.nr_cassa), styNormal)

        data = [num_campione,
                tipo_campione,
                area,
                us,
                numero_inventario_materiale,
                luogo_conservazione,
                nr_cassa]

        return data 
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class generate_campioni_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_Champ_sheets(self, records):
        elements = []
        for i in range(len(records)):
            single_Campioni_sheet = single_Campioni_pdf_sheet(records[i])
            elements.append(single_Campioni_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Scheda Campioni.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Campionisheet, 'it'))
        f.close()
    def build_Champ_sheets_de(self, records):
        elements = []
        for i in range(len(records)):
            single_Campioni_sheet = single_Campioni_pdf_sheet(records[i])
            elements.append(single_Campioni_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Formular_proben.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Campionisheet, 'de'))
        f.close()
    def build_Champ_sheets_en(self, records):
        self._build_Champ_sheets_lang(records, 'en')

    def build_Champ_sheets_pl(self, records):
        self._build_Champ_sheets_lang(records, 'pl')

    def build_Champ_sheets_ar(self, records):
        self._build_Champ_sheets_lang(records, 'ar')

    def build_Champ_sheets_fr(self, records):
        self._build_Champ_sheets_lang(records, 'fr')

    def build_Champ_sheets_es(self, records):
        self._build_Champ_sheets_lang(records, 'es')

    def build_Champ_sheets_ca(self, records):
        self._build_Champ_sheets_lang(records, 'ca')

    def build_Champ_sheets_ro(self, records):
        self._build_Champ_sheets_lang(records, 'ro')

    def build_Champ_sheets_pt(self, records):
        self._build_Champ_sheets_lang(records, 'pt')

    def build_Champ_sheets_el(self, records):
        self._build_Champ_sheets_lang(records, 'el')

    def _build_Champ_sheets_lang(self, records, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
        elements = []
        for i in range(len(records)):
            single_Campioni_sheet = single_Campioni_pdf_sheet(records[i])
            elements.append(single_Campioni_sheet._create_sheet_lang(lang))
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_sheet'])
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Campionisheet, lang))
        f.close()   
    def build_Champ_sheets_blank(self, lang):
        """Blank sample sheet to fill in by hand (15 Dec 2026): the sheet of
        ``lang`` with every field empty, no date; the description takes the
        free height, every other field at least one handwritten line.
        Written as «<sheet>_<blank>.pdf»; returns the path."""
        from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, blank_record, write_blank_pdf
        from .pdf_lang_builder import pdf_lang
        lang = pdf_lang(lang)
        sheet = single_Campioni_pdf_sheet(blank_record(9))
        sheet.datestrfdate = lambda: ''
        if lang == 'it':
            table, name = sheet.create_sheet(), 'Scheda Campioni.pdf'
        elif lang == 'de':
            table, name = sheet.create_sheet_de(), 'Formular_proben.pdf'
        else:
            lang = label_lang(lang)
            table, name = sheet._create_sheet_lang(lang), CAMP_LABELS[lang]['file_sheet']
        page = FillFrame([table], [Grow(rows=(4,), floor=HAND_LINE + 14.5)])
        return write_blank_pdf(self.PDF_path, name, lang, [page],
                               lang_canvas(NumberedCanvas_Campionisheet, lang))

    def build_index_Campioni(self, records, sito):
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
        lst.append(Paragraph("<b>ELENCO CAMPIONI</b><br/><b>Scavo: %s</b>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Campioni_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [60, 150, 60, 60, 60, 250, 60]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Campioni.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Campioniindex, 'it'))

        f.close()
    def build_index_Campioni_de(self, records, sito):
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
        lst.append(Paragraph("<b>LISTEN PROBEN</b><br/><b>Ausgrabungsstätte: %s,  DatUM: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = Campioni_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [60, 150, 60, 60, 60, 250, 60]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'listen_proben.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Campioniindex, 'de'))

        f.close()
    def build_index_Campioni_en(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'en')

    def build_index_Campioni_pl(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'pl')

    def build_index_Campioni_ar(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'ar')

    def build_index_Campioni_fr(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'fr')

    def build_index_Campioni_es(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'es')

    def build_index_Campioni_ca(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'ca')

    def build_index_Campioni_ro(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'ro')

    def build_index_Campioni_pt(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'pt')

    def build_index_Campioni_el(self, records, sito):
        self._build_index_Campioni_lang(records, sito, 'el')

    def _build_index_Campioni_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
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
            exp_index = Campioni_index_pdf_sheet(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        colWidths = [60, 150, 60, 60, 60, 250, 60]
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        lst.append(table_data_formatted)
        # lst.append(Spacer(0,2))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_index'])
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_Campioniindex, lang))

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

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()
        lst = [logo]
        lst.append(Paragraph("<b>ELENCO CASSE CAMPIONI</b><br/><b>Scavo: %s</b>" % (sito), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [45, 335, 240, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        # table_data_formatted.setStyle(styles)

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Elenco Casse Campioni.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        # doc.build(lst, canvasmaker=NumberedCanvas_Sindex)
        doc.build(lst)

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
        lst.append(Paragraph("<b>LISTEN BOX PROBEN</b><br/><b>Ausgrabungsstätte: %s,  Datum: %s</b>" % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [45, 335, 240, 100]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        # table_data_formatted.setStyle(styles)

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'liste_box_proben.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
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
        T = CAMP_LABELS[lang]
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
        lst = [logo]
        lst.append(P(T['boxes_title'] % (sito, data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = CASSE_index_pdf_sheet(records[i])
            table_data.append(exp_index._getTable_lang(lang))

        styles = exp_index.makeStyles()
        colWidths = [45, 335, 240, 100]
        if is_arabic(lang):            # the first column on the right
            table_data, colWidths = mirror_rows(table_data, colWidths)

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if is_arabic(lang) else "LEFT"

        # table_data_formatted.setStyle(styles)

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 0))

        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_boxes'])
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=15, bottomMargin=40,
                                leftMargin=30, rightMargin=30)
        # doc.build(lst, canvasmaker=NumberedCanvas_Sindex)
        doc.build(lst)

        f.close()   
    def build_box_labels_Campioni(self, records, sito):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = Box_labels_Campioni_pdf_sheet(records[i], sito)
            elements.append(single_finds_sheet.create_sheet())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'Etichette Casse Campioni.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0.0, topMargin=20, bottomMargin=20,
                                leftMargin=20, rightMargin=20)
        doc.build(elements)
        f.close()
    def build_box_labels_Campioni_de(self, records, sito):
        elements = []
        for i in range(len(records)):
            single_finds_sheet = Box_labels_Campioni_pdf_sheet(records[i], sito)
            elements.append(single_finds_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'labels_box_proben.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0.0, topMargin=20, bottomMargin=20,
                                leftMargin=20, rightMargin=20)
        doc.build(elements)
        f.close()
    def build_box_labels_Campioni_en(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'en')

    def build_box_labels_Campioni_pl(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'pl')

    def build_box_labels_Campioni_ar(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'ar')

    def build_box_labels_Campioni_fr(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'fr')

    def build_box_labels_Campioni_es(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'es')

    def build_box_labels_Campioni_ca(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'ca')

    def build_box_labels_Campioni_ro(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'ro')

    def build_box_labels_Campioni_pt(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'pt')

    def build_box_labels_Campioni_el(self, records, sito):
        self._build_box_labels_Campioni_lang(records, sito, 'el')

    def _build_box_labels_Campioni_lang(self, records, sito, lang):
        lang = label_lang(lang)
        T = CAMP_LABELS[lang]
        elements = []
        for i in range(len(records)):
            single_finds_sheet = Box_labels_Campioni_pdf_sheet(records[i], sito)
            elements.append(single_finds_sheet._create_sheet_lang(lang))
            elements.append(PageBreak())
        filename = '{}{}{}'.format(self.PDF_path, os.sep, T['file_labels'])
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0.0, topMargin=20, bottomMargin=20,
                                leftMargin=20, rightMargin=20)
        doc.build(elements)
        f.close()   


