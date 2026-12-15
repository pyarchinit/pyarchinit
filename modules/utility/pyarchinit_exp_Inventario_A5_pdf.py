#!/usr/bin/env python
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
"""
import os
import ast
from datetime import date
from .pdf_page_label import page_label
from reportlab.lib.pagesizes import A5, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image, KeepTogether, Flowable
from reportlab.platypus.paragraph import Paragraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from qgis.PyQt.QtWidgets import QMessageBox
from xml.sax.saxutils import escape as _xml_escape
from .pdf_arabic import AR_FONT_BOLD, ar_string
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for

# Register fonts
try:
    pdfmetrics.registerFont(TTFont('Cambria', 'Cambria.ttc'))
    pdfmetrics.registerFont(TTFont('cambriab', 'cambriab.ttf'))
except:
    pass
# Cambria draws ą ę ł ś ż, ș ț and Greek; Helvetica does not.
_REGULAR = 'Cambria' if 'Cambria' in pdfmetrics.getRegisteredFontNames() else 'Helvetica'
_BOLD = 'cambriab' if 'cambriab' in pdfmetrics.getRegisteredFontNames() else 'Helvetica-Bold'

# Labels of the A5 inventory card; a language without its own labels gets
# the English ones. Arabic (15 Dec 2026) is drawn right to left in DejaVu
# Sans; English when Arabic cannot be drawn (label_lang).
A5_LABELS = {
    'it': {
        'date': 'DATA', 'layer': 'Strato', 'su': 'US', 'find_spot': 'o Punto riuv.',
        'room': 'Vano o area', 'elevation': 'Quota:', 'interface': 'interfaccia tra US',
        'object': 'OGGETTO:', 'measures': 'Misure:', 'description': 'Descrizione:',
        'chronology': 'Cronologia', 'ware': 'Fabbrica', 'decoration': 'DECORAZIONE:',
        'material': 'Materiale:', 'photo': 'Foto', 'drawn': 'Dis.', 'stored': 'Coll.',
        'box': 'cass.', 'no_image': 'Immagine<br/>non<br/>disponibile',
    },
    'en': {
        'date': 'DATE', 'layer': 'Layer', 'su': 'SU', 'find_spot': 'or find spot',
        'room': 'Room or area', 'elevation': 'Elevation:', 'interface': 'interface between SU',
        'object': 'OBJECT:', 'measures': 'Measures:', 'description': 'Description:',
        'chronology': 'Chronology', 'ware': 'Ware', 'decoration': 'DECORATION:',
        'material': 'Material:', 'photo': 'Photo', 'drawn': 'Drw.', 'stored': 'Stor.',
        'box': 'box', 'no_image': 'Image<br/>not<br/>available',
    },
    # German (15 Dec 2026); before, English
    'de': {
        'date': 'DATUM', 'layer': 'Schicht', 'su': 'SE', 'find_spot': 'oder Fundstelle',
        'room': 'Raum oder Areal', 'elevation': 'Höhe:', 'interface': 'Interface zwischen SE',
        'object': 'OBJEKT:', 'measures': 'Maße:', 'description': 'Beschreibung:',
        'chronology': 'Chronologie', 'ware': 'Warenart', 'decoration': 'VERZIERUNG:',
        'material': 'Material:', 'photo': 'Foto', 'drawn': 'Gez.', 'stored': 'Aufb.',
        'box': 'Kiste', 'no_image': 'Bild<br/>nicht<br/>verfügbar',
    },
    'pl': {
        'date': 'DATA', 'layer': 'Warstwa', 'su': 'JS', 'find_spot': 'lub punkt znal.',
        'room': 'Pomieszczenie lub obszar', 'elevation': 'Rzędna:', 'interface': 'granica JS',
        'object': 'PRZEDMIOT:', 'measures': 'Wymiary:', 'description': 'Opis:',
        'chronology': 'Chronologia', 'ware': 'Wytwórnia', 'decoration': 'ZDOBIENIE:',
        'material': 'Materiał:', 'photo': 'Fot.', 'drawn': 'Rys.', 'stored': 'Przech.',
        'box': 'skrz.', 'no_image': 'Brak<br/>zdjęcia',
    },
    'ar': {
        'date': 'التاريخ', 'layer': 'الطبقة', 'su': 'الوحدة الطبقية', 'find_spot': 'أو نقطة العثور',
        'room': 'الحجرة أو المنطقة', 'elevation': 'المنسوب:', 'interface': 'الحد بين الوحدات الطبقية',
        'object': 'القطعة:', 'measures': 'القياسات:', 'description': 'الوصف:',
        'chronology': 'التأريخ', 'ware': 'الصناعة', 'decoration': 'الزخرفة:',
        'material': 'المادة:', 'photo': 'صورة', 'drawn': 'رسم', 'stored': 'الحفظ',
        'box': 'صندوق', 'no_image': 'لا توجد<br/>صورة',
    },
    # French, Spanish, Catalan, Romanian, Portuguese, Greek (15 Dec 2026);
    # before, English.
    'fr': {
        'date': 'DATE', 'layer': 'Couche', 'su': 'US', 'find_spot': 'ou point de déc.',
        'room': 'Pièce ou zone', 'elevation': 'Altitude :', 'interface': 'interface entre US',
        'object': 'OBJET :', 'measures': 'Mesures :', 'description': 'Description :',
        'chronology': 'Chronologie', 'ware': 'Production', 'decoration': 'DÉCOR :',
        'material': 'Matériau :', 'photo': 'Photo', 'drawn': 'Dess.', 'stored': 'Empl.',
        'box': 'caisse', 'no_image': 'Image<br/>non<br/>disponible',
    },
    'es': {
        'date': 'FECHA', 'layer': 'Estrato', 'su': 'UE', 'find_spot': 'o punto de hallazgo',
        'room': 'Estancia o área', 'elevation': 'Cota:', 'interface': 'interfaz entre UE',
        'object': 'OBJETO:', 'measures': 'Medidas:', 'description': 'Descripción:',
        'chronology': 'Cronología', 'ware': 'Fábrica', 'decoration': 'DECORACIÓN:',
        'material': 'Material:', 'photo': 'Foto', 'drawn': 'Dib.', 'stored': 'Ubic.',
        'box': 'caja', 'no_image': 'Imagen<br/>no<br/>disponible',
    },
    'ca': {
        'date': 'DATA', 'layer': 'Estrat', 'su': 'UE', 'find_spot': 'o punt de troballa',
        'room': 'Estança o àrea', 'elevation': 'Cota:', 'interface': 'interfície entre UE',
        'object': 'OBJECTE:', 'measures': 'Mides:', 'description': 'Descripció:',
        'chronology': 'Cronologia', 'ware': 'Fàbrica', 'decoration': 'DECORACIÓ:',
        'material': 'Material:', 'photo': 'Foto', 'drawn': 'Dib.', 'stored': 'Ubic.',
        'box': 'caixa', 'no_image': 'Imatge<br/>no<br/>disponible',
    },
    'ro': {
        'date': 'DATA', 'layer': 'Strat', 'su': 'US', 'find_spot': 'sau punct de desc.',
        'room': 'Încăpere sau zonă', 'elevation': 'Cotă:', 'interface': 'interfață între US',
        'object': 'OBIECT:', 'measures': 'Dim.:', 'description': 'Descriere:',
        'chronology': 'Cronologie', 'ware': 'Categorie', 'decoration': 'DECOR:',
        'material': 'Material:', 'photo': 'Foto', 'drawn': 'Des.', 'stored': 'Depoz.',
        'box': 'cutie', 'no_image': 'Imagine<br/>indisponibilă',
    },
    'pt': {
        'date': 'DATA', 'layer': 'Camada', 'su': 'UE', 'find_spot': 'ou ponto de achado',
        'room': 'Compartimento ou área', 'elevation': 'Cota:', 'interface': 'interface entre UE',
        'object': 'OBJETO:', 'measures': 'Medidas:', 'description': 'Descrição:',
        'chronology': 'Cronologia', 'ware': 'Fabrico', 'decoration': 'DECORAÇÃO:',
        'material': 'Material:', 'photo': 'Foto', 'drawn': 'Des.', 'stored': 'Arm.',
        'box': 'caixa', 'no_image': 'Imagem<br/>não<br/>disponível',
    },
    'el': {
        'date': 'ΗΜΕΡΟΜΗΝΙΑ', 'layer': 'Στρώμα', 'su': 'ΣΜ', 'find_spot': 'ή σημείο εύρεσης',
        'room': 'Χώρος ή περιοχή', 'elevation': 'Υψόμετρο:', 'interface': 'διεπιφάνεια μεταξύ ΣΜ',
        'object': 'ΕΥΡΗΜΑ:', 'measures': 'Διαστ.:', 'description': 'Περιγραφή:',
        'chronology': 'Χρονολόγηση', 'ware': 'Κατηγορία', 'decoration': 'ΔΙΑΚΟΣΜΗΣΗ:',
        'material': 'Υλικό:', 'photo': 'Φωτ.', 'drawn': 'Σχέδ.', 'stored': 'Φύλ.',
        'box': 'κιβ.', 'no_image': 'Εικόνα<br/>μη<br/>διαθέσιμη',
    },
}


def _a5_labels(lang):
    return A5_LABELS.get(label_lang(lang), A5_LABELS['en'])

from ..db.pyarchinit_conn_strings import Connection
from ..db.pyarchinit_db_manager import Pyarchinit_db_management
from ..db.pyarchinit_utility import Utility
from .pyarchinit_OS_utility import *


class NumberedCanvas_InventarioA5(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
        self.left_title = kwargs.get('left_title', '')
        self.right_title = kwargs.get('right_title', '')

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            self.draw_headers()
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        self.setFont(_REGULAR, 8)
        self.drawRightString(21 * cm, 0.3 * cm,
                             page_label(self._pageNumber, page_count, label_lang(getattr(self, 'lang', None) or 'it')))

    def draw_headers(self):
        # Draw header titles for landscape A5 format (24x12 cm)
        if is_arabic(getattr(self, 'lang', '')):
            # right to left: the first title on the right
            self.setFont(AR_FONT_BOLD, 10)
            if self.left_title:
                self.drawRightString(21 * cm, 11.3 * cm, ar_string(self.left_title))
            if self.right_title:
                self.drawString(3 * cm, 11.3 * cm, ar_string(self.right_title))
            return
        if hasattr(self, 'left_title') and self.left_title:
            self.setFont(_BOLD, 10)
            self.drawString(3 * cm, 11.3 * cm, self.left_title)

        if hasattr(self, 'right_title') and self.right_title:
            self.setFont(_BOLD, 10)
            self.drawRightString(21 * cm, 11.3 * cm, self.right_title)


class generate_inventario_pdf_a5:
    HOME = os.environ['PYARCHINIT_HOME']
    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        oggi = date.today()
        oggi_str = oggi.strftime("%d-%m-%Y")
        return oggi_str

    def build_Inventario_a5(self, records, sito, left_title='', right_title='', lang='it'):
        elements = []
        for i in range(len(records)):
            single_inventario_sheet = single_Inventario_pdf_sheet_a5(records[i], left_title, right_title, lang)
            sheet_elements = single_inventario_sheet.create_sheet()
            elements.append(sheet_elements)
            if i < len(records) - 1:  # Don't add page break after last record
                elements.append(PageBreak())

        filename = '{}{}{}'.format(self.PDF_path, os.sep, 'scheda_Inventario_A5.pdf')
        f = open(filename, "wb")

        class CustomCanvas(NumberedCanvas_InventarioA5):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.left_title = left_title
                self.right_title = right_title
                self.lang = lang

        # Page size: 24x12 cm with content area 18x11 cm
        # This means 3cm margins on width and 0.5cm margins on height
        doc = SimpleDocTemplate(f, pagesize=(24*cm, 12*cm), showBoundary=0,
                              topMargin=0.8*cm, bottomMargin=0.2*cm,
                              leftMargin=3*cm, rightMargin=3*cm)
        doc.build(elements, canvasmaker=CustomCanvas)
        f.close()


    def build_Inventario_a5_blank(self, lang='it', left_title='', right_title=''):
        """The A5 card of ``lang`` to fill in by hand (15 Dec 2026): every
        label, no value, no date, no picture; an empty frame for the drawing
        or photo, the description taking the rest of the card. Written as
        «scheda_Inventario_A5_<blank>.pdf»; returns the path."""
        from .pdf_blank_sheet import FillFrame, Grow, blank_record, write_blank_pdf
        from .pdf_lang_builder import pdf_lang
        lang = pdf_lang(lang)
        sheet = single_Inventario_pdf_sheet_a5(blank_record(29), left_title, right_title, lang)
        box, gap, main = sheet.create_blank_sheet()
        page = FillFrame([box, gap, main], [None, None, Grow(rows=(2,))])

        class CustomCanvas(NumberedCanvas_InventarioA5):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.left_title = left_title
                self.right_title = right_title
                self.lang = lang

        return write_blank_pdf(self.PDF_path, 'scheda_Inventario_A5.pdf', lang, [page], CustomCanvas,
                               pagesize=(24*cm, 12*cm), showBoundary=0, topMargin=0.8*cm,
                               # 0.6 cm (0.2 for the filled card): the card
                               # reaches the frame's bottom, the page number
                               # (0.3 cm) stays under it
                               bottomMargin=0.6*cm, leftMargin=3*cm, rightMargin=3*cm)


class single_Inventario_pdf_sheet_a5:
    DATA = []

    def __init__(self, data, left_title='', right_title='', lang='it'):
        self.DATA = data
        self.lang = lang
        self.lab = _a5_labels(lang)
        self.left_title = left_title
        self.right_title = right_title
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
        self.forme_minime = data[18]
        self.forme_massime = data[19]
        self.totale_frammenti = data[20]
        self.corpo_ceramico = data[21]
        self.rivestimento = data[22]
        self.diametro_orlo = data[23]
        self.peso = data[24]
        self.tipo = data[25]
        self.eve_orlo = data[26]
        self.repertato = data[27]
        self.diagnostico = data[28]

    def parse_measurements(self):
        """Parse measurements from string representation of list"""
        try:
            if self.misurazioni and str(self.misurazioni) != 'None':
                # Convert string representation to actual list
                measurements = ast.literal_eval(str(self.misurazioni))
                result = []
                for m in measurements:
                    if isinstance(m, (list, tuple)) and len(m) >= 3:
                        tipo = str(m[0]) if m[0] else ''
                        valore = str(m[1]) if m[1] else ''
                        unita = str(m[2]) if m[2] else ''
                        result.append(f"{tipo}: {valore} {unita}")
                return ', '.join(result) if result else ''
        except:
            pass
        return str(self.misurazioni) if self.misurazioni and str(self.misurazioni) != 'None' else ''

    def parse_elementi(self):
        """Parse elementi reperto from string representation"""
        try:
            if self.elementi_reperto and str(self.elementi_reperto) != 'None':
                elementi = ast.literal_eval(str(self.elementi_reperto))
                result = []
                for e in elementi:
                    if isinstance(e, (list, tuple)) and len(e) >= 2:
                        elem = str(e[0]) if e[0] else ''
                        quant = str(e[1]) if e[1] else ''
                        result.append(f"{elem} ({quant})")
                return ', '.join(result) if result else ''
        except:
            pass
        return str(self.elementi_reperto) if self.elementi_reperto and str(self.elementi_reperto) != 'None' else ''

    def get_first_image(self):
        """Recupera la prima immagine associata al reperto"""
        try:
            conn = Connection()
            thumb_path = conn.thumb_path()
            thumb_resize = conn.thumb_resize()

            # Query per trovare le immagini associate
            search_dict = {
                'id_entity': int(self.numero_inventario),
                'entity_type': '"REPERTO"',
                'nome_tabella': '"inventario_materiali_table"'
            }

            DB_MANAGER = Pyarchinit_db_management(conn.conn_str())
            DB_MANAGER.connection()

            u = Utility()
            search_dict = u.remove_empty_items_fr_dict(search_dict)

            mediatoentity_res = DB_MANAGER.query_bool(search_dict, "MEDIATOENTITY")

            if mediatoentity_res:
                # Prendi solo la prima immagine
                first_media = mediatoentity_res[0]

                # Query per ottenere i dettagli del media
                search_dict_media = {'id_media': '"' + str(first_media.id_media) + '"'}
                media_data = DB_MANAGER.query_bool(search_dict_media, "MEDIA")

                if media_data:
                    thumb_resize_str = thumb_resize + os.sep
                    file_path = thumb_resize_str + str(media_data[0].path_resize)

                    if os.path.exists(file_path):
                        return file_path

        except Exception as e:
            pass

        return None

    def create_sheet(self):
        from reportlab.platypus import KeepTogether
        from reportlab.lib.utils import ImageReader
        from datetime import datetime

        # Define styles matching template exactly
        styleSheet = getSampleStyleSheet()

        # Normal style for labels (bold)
        styLabel = ParagraphStyle('label')
        styLabel.fontSize = 7
        styLabel.fontName = _BOLD
        styLabel.alignment = TA_LEFT
        styLabel.leading = 8

        # Normal style for values (regular)
        styValue = ParagraphStyle('value')
        styValue.fontSize = 7
        styValue.fontName = _REGULAR
        styValue.alignment = TA_LEFT
        styValue.wordWrap = 'CJK'
        styValue.leading = 8

        # Small style for image caption
        stySmall = ParagraphStyle('small')
        stySmall.fontSize = 6
        stySmall.fontName = _REGULAR
        stySmall.alignment = TA_LEFT
        stySmall.leading = 7

        # Data list
        data_list = []
        lab = self.lab
        # Arabic: DejaVu Sans, lines right to left, label/value pairs mirrored
        ar = is_arabic(self.lang)
        P = paragraph_for(self.lang)
        E = _xml_escape if ar else (lambda v: v)

        def M(cells, widths):
            return mirror_rows([cells], widths) if ar else ([cells], widths)

        # Format values safely
        def safe_str(val):
            if val is None or str(val) == 'None' or str(val) == '[]':
                return ''
            return str(val)

        # Create the bordered box with main data
        # Left column of the box
        left_box_data = []
        left_box_data.append([P(f"<b>N° {E(safe_str(self.numero_inventario))}</b>",
                                      ParagraphStyle('bignum', fontSize=11, fontName=_BOLD, alignment=TA_CENTER, leading=12))])

        # Right column of the box - split into multiple rows
        right_box_content = []
        right_widths = [2.5*cm, 12.5*cm]

        # DATA row - use current date for cataloging date
        data_str = datetime.now().strftime("%d/%m/%Y")
        right_box_content.append([P("<b>%s</b>" % lab['date'], styLabel), P(E(data_str), styValue)])

        # Strato row
        strato_str = f"{lab['su']} {safe_str(self.us)}" if self.us else ""
        right_box_content.append([P("<b>%s</b>" % lab['layer'], styLabel), P(E(strato_str), styValue)])
        right_box_content.append([P("<b>%s</b>" % lab['find_spot'], styLabel), P("", styValue)])

        # Vano o area
        right_box_content.append([P("<b>%s</b>" % lab['room'], styLabel), P(E(safe_str(self.area)), styValue)])

        # Quota
        quota_str = f"{lab['interface']} {safe_str(self.us)}" if self.us else ""
        right_box_content.append([P("<b>%s</b>" % lab['elevation'], styLabel), P(E(quota_str), styValue)])

        if ar:
            # the cell keeps its 6 pt paddings: mirrored, the labels must
            # not run over the line of the number box
            right_widths = [2.5*cm, 12.5*cm - 12]
            right_box_content, right_widths = mirror_rows(right_box_content, right_widths)
        right_table = Table(right_box_content, colWidths=right_widths)
        right_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ('LEFTPADDING', (0, 0), (-1, -1), 2),
            ('RIGHTPADDING', (0, 0), (-1, -1), 2),
        ]))

        # Main bordered box - adjusted for 18cm content width
        num_col = 1 if ar else 0           # the number box: on the right in Arabic
        box_table = Table(*M([left_box_data[0][0], right_table], [3*cm, 15*cm]), rowHeights=[2*cm])

        box_table.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('LINEBELOW', (num_col, 0), (num_col, 0), 1, colors.black),
            ('LINEBEFORE' if ar else 'LINEAFTER', (num_col, 0), (num_col, 0), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (num_col, 0), (num_col, 0), 'CENTER'),
        ]))

        data_list.append(box_table)
        data_list.append(Spacer(0, 0.15 * cm))

        # OGGETTO section with image on right
        oggetto_content = []

        # OGGETTO and related fields
        oggetto_line = []
        oggetto_line.append(P("<b>%s</b>" % lab['object'], styLabel))
        oggetto_line.append(P(E(safe_str(self.definizione)), styValue))
        oggetto_table = Table(*M(oggetto_line, [1.8*cm, 7.2*cm]))
        oggetto_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ]))
        oggetto_content.append(oggetto_table)

        # Misure on same line if exists
        measurements_str = self.parse_measurements_inline()
        if measurements_str:
            misure_line = []
            misure_line.append(P("<b>%s</b>" % lab['measures'], styLabel))
            misure_line.append(P(E(measurements_str), styValue))
            misure_table = Table(*M(misure_line, [1.6*cm, 7.4*cm] if ar else [1.2*cm, 7.8*cm]))
            misure_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 0),
                ('RIGHTPADDING', (0, 0), (-1, -1), 3),
            ]))
            oggetto_content.append(misure_table)

        oggetto_content.append(Spacer(0, 0.1 * cm))

        # Get or create image
        image_path = self.get_first_image()
        image_elem = None

        if image_path and os.path.exists(image_path):
            try:
                img = Image(image_path)
                # Set image size (matching template)
                img.drawHeight = 3.5 * cm
                img.drawWidth = 3.5 * cm
                img.hAlign = 'CENTER'
                image_elem = img
            except:
                image_elem = self._create_placeholder_image()
        else:
            image_elem = self._create_placeholder_image()

        # Left side with object info AND description
        left_content = []
        for item in oggetto_content:
            left_content.append([item])

        # Add Descrizione to left content
        if self.descrizione and safe_str(self.descrizione):
            left_content.append([Spacer(0, 0.15*cm)])
            desc_header = P("<b>%s</b>" % lab['description'], styLabel)
            desc_text = P(E(safe_str(self.descrizione)), styValue)
            left_content.append([desc_header])
            left_content.append([desc_text])

        # Add DECORAZIONE section to left content
        decorazione_parts = []
        if safe_str(self.datazione_reperto):
            decorazione_parts.append(f"{lab['chronology']}: {safe_str(self.datazione_reperto)}")
        if safe_str(self.stato_conservazione):
            decorazione_parts.append(f"{lab['ware']}: {safe_str(self.stato_conservazione)}")

        if decorazione_parts:
            left_content.append([Spacer(0, 0.1*cm)])
            left_content.append([P("<i>%s</i>" % lab['decoration'], styLabel)])
            for part in decorazione_parts:
                left_content.append([P(E(part), styValue)])

        left_content_table = Table(left_content, colWidths=[9*cm])
        left_content_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))

        # Right side with Materiale and image
        right_content = []
        # Materiale label and value
        materiale_table = Table(*M(
            [P("<b>%s</b>" % lab['material'], styLabel), P(E(safe_str(self.tipo_reperto)), styValue)],
            [1.8*cm, 7.2*cm]))
        materiale_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ]))
        right_content.append([materiale_table])
        right_content.append([Spacer(0, 0.1*cm)])
        right_content.append([image_elem])

        # Add proper image caption
        caption_parts = []
        # Photo name (using numero_inventario as reference)
        caption_parts.append(f"{lab['photo']}: DSC_{safe_str(self.numero_inventario).zfill(4)}")
        # Disegnatore if available
        if safe_str(self.repertato):
            caption_parts.append(f"{lab['drawn']}: {safe_str(self.repertato)}")
        # Collocazione (location and box)
        if safe_str(self.nr_cassa) or safe_str(self.luogo_conservazione):
            loc = safe_str(self.luogo_conservazione) if self.luogo_conservazione else "Mag. 5"
            box = safe_str(self.nr_cassa) if self.nr_cassa else "66"
            caption_parts.append(f"{lab['stored']}: {loc} – {lab['box']} {box}")

        if caption_parts:
            right_content.append([P('<br/>'.join(E(c) for c in caption_parts), stySmall)])

        right_content_table = Table(right_content, colWidths=[9*cm])
        right_content_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (0, 2), (0, 2), 'CENTER'),
        ]))

        main_content = Table(*M([left_content_table, right_content_table], [9*cm, 9*cm]))

        main_content.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))

        data_list.append(main_content)

        # Return elements wrapped in KeepTogether
        return KeepTogether(data_list)

    def create_blank_sheet(self):
        """The card's flowables with no values (box, gap, main table), for
        :meth:`generate_inventario_pdf_a5.build_Inventario_a5_blank`: every
        field a ruled cell at least one handwritten line (0.8 cm) tall."""
        from .pdf_blank_sheet import HAND_LINE
        lab = self.lab
        ar = is_arabic(self.lang)
        P = paragraph_for(self.lang)
        styLabel = ParagraphStyle('blank_label', fontSize=7, fontName=_BOLD, alignment=TA_LEFT, leading=8)
        styNum = ParagraphStyle('blank_num', fontSize=11, fontName=_BOLD, alignment=TA_CENTER, leading=12)

        def L(*keys):
            text = ' '.join(lab[k] for k in keys)
            return P("<b>%s</b>" % (text if text.rstrip().endswith((':', '؛')) or keys[-1] in
                                    ('date', 'find_spot', 'room') else text + ':'), styLabel)

        def rtl(rows, widths, spans):
            """Columns right to left for Arabic (spans follow)."""
            if not ar:
                return rows, widths, spans
            last = len(widths) - 1
            rows, widths = mirror_rows(rows, widths)
            spans = [(last - c1, r0, last - c0, r1) for c0, r0, c1, r1 in spans]
            return rows, widths, spans

        grid = [('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('BOX', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]
        width = 18 * cm - 12                         # the frame's width (6 pt paddings)
        rows, widths, spans = rtl([[P("<b>N°</b>", styNum), L('date')],
                                   ['', L('layer', 'find_spot')],
                                   ['', L('room')],
                                   ['', L('elevation')]], [3 * cm, width - 3 * cm], [(0, 0, 0, 3)])
        box = Table(rows, colWidths=widths, rowHeights=[HAND_LINE] * 4)
        box.setStyle(TableStyle(grid + [('SPAN', (c0, r0), (c1, r1)) for c0, r0, c1, r1 in spans]))

        half = width / 2.0
        rows, widths, spans = rtl([[L('object'), L('material')],
                                   [L('measures'), ''],
                                   [L('description'), ''],
                                   # decoration and chronology each in its own cell
                                   [P("<b><i>%s</i></b>" % lab['decoration'], styLabel), L('photo')],
                                   [L('chronology'), L('drawn')],
                                   [L('ware'), L('stored', 'box')]], [half, half], [(1, 1, 1, 2)])
        main = Table(rows, colWidths=widths, rowHeights=[HAND_LINE, HAND_LINE, None, HAND_LINE, HAND_LINE, HAND_LINE])
        main.setStyle(TableStyle(grid + [('SPAN', (c0, r0), (c1, r1)) for c0, r0, c1, r1 in spans]))
        return box, Spacer(0, 0.15 * cm), main

    def parse_measurements_inline(self):
        """Parse measurements for inline display"""
        try:
            if self.misurazioni and str(self.misurazioni) != 'None':
                # Convert string representation to actual list
                measurements = ast.literal_eval(str(self.misurazioni))
                result = []
                for m in measurements:
                    if isinstance(m, (list, tuple)) and len(m) >= 3:
                        tipo = str(m[0]) if m[0] else ''
                        valore = str(m[1]) if m[1] else ''
                        unita = str(m[2]) if m[2] else ''
                        # Format like in template: "Diam. cm 1,5; spess. max 0,6"
                        if tipo and valore:
                            formatted = f"{tipo} {unita} {valore}" if unita else f"{tipo} {valore}"
                            result.append(formatted)
                return '; '.join(result) if result else ''
        except:
            pass
        return str(self.misurazioni) if self.misurazioni and str(self.misurazioni) != 'None' else ''

    def _create_placeholder_image(self):
        """Create placeholder for missing image"""
        placeholder = Table([
            [paragraph_for(self.lang)("<i>%s</i>" % self.lab['no_image'],
                      ParagraphStyle('placeholder', fontSize=8, fontName=_REGULAR, alignment=TA_CENTER))]
        ], colWidths=[3.5*cm], rowHeights=[3.5*cm])
        placeholder.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ]))
        return placeholder