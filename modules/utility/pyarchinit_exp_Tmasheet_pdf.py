#!/usr/bin/env python3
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
import datetime
from datetime import date
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from .pdf_page_label import page_label
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import (Table, PageBreak, SimpleDocTemplate, Spacer, 
                                TableStyle, Image, Frame, PageTemplate, BaseDocTemplate,
                                KeepTogether)
from reportlab.platypus.paragraph import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont

# Registered font family
try:
    pdfmetrics.registerFont(TTFont('Cambria', 'Cambria.ttc'))
    pdfmetrics.registerFont(TTFont('cambriab', 'cambriab.ttf'))
    pdfmetrics.registerFont(TTFont('VeraIt', 'VeraIt.ttf'))
    pdfmetrics.registerFont(TTFont('VeraBI', 'VeraBI.ttf'))
    registerFontFamily('Cambria', normal='Cambria')
except:
    pass

from ..db.pyarchinit_conn_strings import Connection
from .pyarchinit_OS_utility import *
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, ar_string, AR_FONT, AR_FONT_BOLD
from reportlab.pdfbase.pdfmetrics import stringWidth


# Arabic TMA sheet (15 Dec 2026): the Arabic UI used to get the Italian
# sheet. With arabic_ready() every word of the sheet is translated here and
# drawn by pdf_arabic; the record values are shaped too.
TMA_SHEET_AR = {
    'SCHEDA TMA': 'بطاقة جدول المواد الأثرية (TMA)',
    '[Immagine non disponibile]': '[الصورة غير متوفرة]',
    '1. INFORMAZIONI DI BASE': '1. المعلومات الأساسية',
    'Località': 'المحلة', 'Area': 'المنطقة', 'US': 'الوحدة الطبقية',
    'Numero Cassetta': 'رقم الصندوق', 'Inventariati': 'المسجَّلة في الجرد',
    'Materiale componente': 'المادة المكوِّنة', 'Fascia cronologica': 'النطاق الزمني',
    '2. LOCALIZZAZIONE': '2. مكان الحفظ',
    'Tipologia': 'النوع', 'Denominazione': 'التسمية', 'Vecchia collocazione': 'مكان الحفظ السابق',
    'Magazzino': 'مستودع', 'Magazzino 1': 'مستودع 1',
    "3. MODALITA' DI REPERIMENTO": '3. ظروف العثور',
    'Tipo di reperimento': 'نوع العثور', 'scavo archeologico': 'تنقيب أثري',
    'Denominazione dello scavo': 'اسم التنقيب', 'Settore': 'القطاع', 'Saggio': 'المجس',
    'Vano/Locus': 'الحجرة/الموضع', 'Data': 'التاريخ',
    '4. DATI ANALITICI': '4. البيانات التحليلية',
    'Indicazioni sugli oggetti': 'بيانات عن القطع', 'Indicazione oggetti': 'بيانات عن القطع',
    '5. FONTI E DOCUMENTI': '5. المصادر والوثائق',
    'Doc. fotografica_tipo': 'التوثيق الفوتوغرافي: النوع',
    'Doc. fotografica_codice': 'التوثيق الفوتوغرافي: الرمز',
    'Doc. grafica_tipo': 'التوثيق الخطي: النوع',
    'Doc. grafica_codice': 'التوثيق الخطي: الرمز',
    'Doc. grafica_autore': 'التوثيق الخطي: المُعِدّ',
    '6. COMPILAZIONE': '6. الإعداد',
    'Data compilazione': 'تاريخ الإعداد', 'Nome compilatore': 'اسم المُعِدّ',
    '7. MATERIALE': '7. المواد',
    'Nessun materiale registrato': 'لا توجد مواد مسجلة', 'Non specificato': 'غير محدد',
    'Definizione': 'التعريف', 'Classe': 'الصنف', 'Prec. tipologica': 'التحديد النمطي',
    'Cronologia': 'التأريخ', 'Quantità': 'الكمية', 'Peso': 'الوزن',
}


class NumberedCanvas_TMAsheet(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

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
        self.setFont("Helvetica", 8)
        self.drawCentredString(A4[0]/2, 20 * mm,
                             page_label(self._pageNumber, page_count))


class generate_tma_pdf:
    HOME = os.environ['PYARCHINIT_HOME']
    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def __init__(self, data):
        self.record = data[0]  # TMA record
        self.materials = data[1] if len(data) > 1 else []  # List of materials
        self.thumbnail = data[2] if len(data) > 2 else ''  # Thumbnail path
        self.file_name = "Scheda_TMA_" + str(self.record.sito) + "_cassetta_" + str(self.record.cassetta) + ".pdf"
        self.file_path = os.path.join(self.PDF_path, self.file_name)
        
        # Create standard styles
        self.styles = getSampleStyleSheet()
        self.styles.add(ParagraphStyle(name='Center', alignment=1))  # Center align
        self.styles.add(ParagraphStyle(name='Normal_small', parent=self.styles['Normal'], fontSize=8))
        self.styles.add(ParagraphStyle(name='Bold', parent=self.styles['Normal'], fontName='Helvetica-Bold'))
        self.styles.add(ParagraphStyle(name='Bold_large', parent=self.styles['Normal'], fontName='Helvetica-Bold', fontSize=14))
        
        # Table styles
        self.table_style = TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
        ])
        
        self.table_style_blue_header = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#000080")),  # Navy blue
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
        ])
        self._ar = False      # set by create_sheet_ar when Arabic can be drawn

    def datestrfdate(self):
        """Convert date for display"""
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def create_sheet(self):
        """Main method to create the PDF"""
        # Cambria for every language: record values may hold Polish,
        # Romanian or Greek letters that Helvetica cannot draw.
        self._use_unicode_font()
        if self._ar:
            self._use_arabic_font()
        elements = []
        
        # Add header with photo if available
        elements.append(self._create_header())
        elements.append(Spacer(1, 12))
        
        # Section 1 - INFORMAZIONI DI BASE
        elements.append(self._create_section_cd())
        elements.append(Spacer(1, 12))
        
        # Section 2 - LOCALIZZAZIONE
        elements.append(self._create_section_og())
        elements.append(Spacer(1, 12))
        
        # Section 3 - MODALITA' DI REPERIMENTO
        elements.append(self._create_section_lc())
        elements.append(Spacer(1, 12))
        
        # Section 4 - DATI ANALITICI
        elements.append(self._create_section_la())
        elements.append(Spacer(1, 12))
        
        # Section 5 - FONTI E DOCUMENTI
        elements.append(self._create_section_re())
        elements.append(Spacer(1, 12))
        
        # Section 6 - COMPILAZIONE
        elements.append(self._create_section_dt())
        
        # Add page break before materials
        elements.append(PageBreak())
        
        # Section 7 - MATERIALE
        ma_elements = self._create_section_ma()
        if isinstance(ma_elements, list):
            elements.extend(ma_elements)
        else:
            elements.append(ma_elements)
        
        # Build PDF
        doc = SimpleDocTemplate(self.file_path, pagesize=A4,
                                topMargin=20*mm, bottomMargin=30*mm,
                                leftMargin=20*mm, rightMargin=20*mm)
        
        doc.build(elements, canvasmaker=NumberedCanvas_TMAsheet)

    def create_sheet_it(self):
        """Italian version - same as default create_sheet"""
        return self.create_sheet()

    def create_sheet_de(self):
        """German version of TMA sheet - uses Italian structure.
        TODO: Add proper German translations for all labels.
        """
        return self.create_sheet()

    def create_sheet_en(self):
        """English version of TMA sheet - uses Italian structure.
        TODO: Add proper English translations for all labels.
        """
        return self.create_sheet()

    def create_sheet_fr(self):
        """French version of TMA sheet - uses Italian structure.
        TODO: Add proper French translations for all labels.
        """
        return self.create_sheet()

    def create_sheet_es(self):
        """Spanish version of TMA sheet - uses Italian structure.
        TODO: Add proper Spanish translations for all labels.
        """
        return self.create_sheet()

    def create_sheet_ar(self):
        """Arabic TMA sheet: the Italian ICCD layout with Arabic words, right
        to left (the Italian sheet when Arabic cannot be drawn)."""
        self._ar = arabic_ready()
        return self.create_sheet()

    def create_sheet_ca(self):
        """Catalan version of TMA sheet - uses Italian structure.
        TODO: Add proper Catalan translations for all labels.
        """
        return self.create_sheet()

    def create_sheet_pl(self):
        """Polish version of TMA sheet - uses Italian structure.
        TODO: Add proper Polish translations for all labels.

        The record values are drawn in Cambria: the Helvetica of the
        Italian layout has no glyphs for ą ć ę ł ń ś ź ż.
        """
        self._use_unicode_font()
        return self.create_sheet()

    def _use_unicode_font(self):
        """Draw this sheet's paragraph and table styles in Cambria, when registered."""
        registered = pdfmetrics.getRegisteredFontNames()
        if 'Cambria' not in registered:
            return
        bold = 'cambriab' if 'cambriab' in registered else 'Cambria'
        for name in ('Normal', 'Normal_small', 'Center'):
            self.styles[name].fontName = 'Cambria'
        for name in ('Bold', 'Bold_large'):
            self.styles[name].fontName = bold
        # plain-string cells (several record values) take the table font
        self.table_style.add('FONTNAME', (0, 0), (-1, -1), 'Cambria')
        self.table_style_blue_header.add('FONTNAME', (0, 0), (-1, -1), 'Cambria')
        self.table_style_blue_header.add('FONTNAME', (0, 0), (-1, 0), bold)

    def _use_arabic_font(self):
        """Arabic styles: DejaVu (pdf_arabic), right-aligned."""
        for name in ('Normal', 'Normal_small', 'Bold', 'Bold_large'):
            self.styles.byName[name] = ar_style(self.styles[name], name=name + '_ar')
        self.styles['Bold'].fontName = AR_FONT_BOLD
        self.styles['Bold_large'].fontName = AR_FONT_BOLD
        self.styles['Bold_large'].leading = 18
        self.styles.byName['Center'] = ar_style(self.styles['Center'], name='Center_ar', align_right=False)

    def _t(self, text):
        """*text* of the Italian layout, in Arabic for the Arabic sheet."""
        return TMA_SHEET_AR.get(text, text) if self._ar else text

    def _p(self, text, style='Normal_small', width=85 * mm - 12):
        """A value paragraph; Arabic values wrapped at *width* points."""
        if self._ar:
            return Paragraph(ar_text(text, width, self.styles[style].fontSize), self.styles[style])
        return Paragraph(text, self.styles[style])

    def _head(self, text):
        """White title of a section on the navy band."""
        if self._ar:
            return Paragraph("<font color='white'><b>%s</b></font>" % ar_text(self._t(text)), self.styles['Normal'])
        return Paragraph("<font color='white'><b>%s</b></font>" % text, self.styles['Normal'])

    def _details(self, rows):
        """Label/value table of a section; right to left for Arabic."""
        if self._ar:
            out = []
            for label, value in rows:
                if not isinstance(value, Paragraph):
                    value = self._p(self._t(value), 'Normal')
                out.append([value, Paragraph(ar_text(self._t(label), 85 * mm - 12, 10), self.styles['Bold'])])
            rows = out
        table = Table(rows, colWidths=[85*mm, 85*mm])
        table.setStyle(self.table_style)
        return table

    def _create_header(self):
        """Create header with title and optional image"""
        elements = []
        
        # Title row
        if self._ar:
            title_data = [[Paragraph(ar_markup("<b>%s</b>" % self._t("SCHEDA TMA")), self.styles['Bold_large'])]]
        else:
            title_data = [[Paragraph("<b>SCHEDA TMA</b>", self.styles['Bold_large'])]]
        
        # Use thumbnail path if provided (following Inv_Materiali logic)
        if self.thumbnail and os.path.exists(self.thumbnail):
            try:
                img = Image(self.thumbnail)
                img.drawHeight = 2.5 * inch * img.drawHeight / img.drawWidth
                img.drawWidth = 2.5 * inch
                img.hAlign = "CENTER"
                title_data.append([img])
                image_found = True
            except Exception as e:
                print(f"Error loading thumbnail: {e}")
                title_data.append([Paragraph(ar_markup(self._t("[Immagine non disponibile]")), self.styles['Normal'])])
        else:
            # If no thumbnail provided, show placeholder
            title_data.append([Paragraph(ar_markup(self._t("[Immagine non disponibile]")), self.styles['Normal'])])
            
            # Try to find images by naming convention
            image_found = False
            media_path = os.path.join(self.HOME, "pyarchinit_db_folder", "media", "media_thumb")
            if os.path.exists(media_path):
                # Look for images with TMA naming pattern
                for file in os.listdir(media_path):
                    if file.startswith(f"TMA_{self.record.sito}_cassetta_{self.record.cassetta}_") and \
                       file.lower().endswith(('.jpg', '.jpeg', '.png')):
                        img_path = os.path.join(media_path, file)
                        try:
                            img = Image(img_path, width=160*mm, height=100*mm, kind='proportional')
                            title_data.append([img])
                            image_found = True
                            break
                        except:
                            pass
        
        # If still no image and FTAN is available, try that
        if 'image_found' not in locals():
            image_found = False
        if not image_found and hasattr(self.record, 'ftan') and self.record.ftan:
            media_path = os.path.join(self.HOME, "pyarchinit_db_folder", "media", "media_thumb")
            img_name = f"{self.record.ftan}.jpg"
            img_path = os.path.join(media_path, img_name)
            if os.path.exists(img_path):
                try:
                    img = Image(img_path, width=160*mm, height=100*mm, kind='proportional')
                    title_data.append([img])
                    image_found = True
                except:
                    pass
        
        # Add placeholder if no image found
        if not image_found:
            title_data.append([Paragraph(ar_markup(self._t("[Immagine non disponibile]")), self.styles['Normal'])])
        
        table = Table(title_data, colWidths=[170*mm])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTSIZE', (0, 0), (0, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        return table
        
    def _create_section_cd(self):
        """Create CD section with blue header"""
        data = [
            [self._head("1. INFORMAZIONI DI BASE")],
        ]
        
        # Create the section header
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        # Detail data without codes
        detail_data = [
            ["Località", str(self.record.localita) if self.record.localita else ""],
            ["Area", str(self.record.area) if self.record.area else ""],
            ["US", str(self.record.dscu) if self.record.dscu else ""],
            ["Numero Cassetta", str(self.record.cassetta) if self.record.cassetta else ""],
            ["Inventariati", self._p(str(self.record.nsc) if self.record.nsc else "")],
            ["Materiale componente", self._p(str(self.record.ogtm) if self.record.ogtm else "")],
            ["Fascia cronologica", str(self.record.dtzg) if self.record.dtzg else ""],
        ]
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
    
        
    def _create_section_og(self):
        """Create section 2 - LOCALIZZAZIONE"""
        data = [
            [self._head("2. LOCALIZZAZIONE")],
        ]
        
        detail_data = [
            ["Tipologia", str(self.record.ldct) if self.record.ldct else "Magazzino"],
            ["Denominazione", str(self.record.ldcn) if self.record.ldcn else "Magazzino 1"],
            ["Vecchia collocazione", self._p(str(self.record.vecchia_collocazione) if self.record.vecchia_collocazione else "")],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_lc(self):
        """Create section 3 - MODALITA' DI REPERIMENTO"""
        data = [
            [self._head("3. MODALITA' DI REPERIMENTO")],
        ]
        
        detail_data = [
            ["Tipo di reperimento", "scavo archeologico"],
            ["Denominazione dello scavo", str(self.record.scan) if self.record.scan else ""],
            ["Settore", str(self.record.settore) if self.record.settore else ""],
            ["Saggio", str(self.record.saggio) if self.record.saggio else ""],
            ["Vano/Locus", str(self.record.vano_locus) if self.record.vano_locus else ""],
            ["Data", str(self.record.dscd) if self.record.dscd else ""],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_la(self):
        """Create section 4 - DATI ANALITICI"""
        data = [
            [self._head("4. DATI ANALITICI")],
        ]
        
        detail_data = [
            ["Indicazioni sugli oggetti", self._p(str(self.record.deso) if self.record.deso else "")],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_ub(self):
        """Create UB - DATI PATRIMONIALI section"""
        data = [
            [self._head("UB - DATI PATRIMONIALI")],
        ]
        
        detail_data = [
            ["CDG - Condizione giuridica", "proprietà Stato"],
            ["ACQ - Tipo acquisizione", "scavo"]
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_re(self):
        """Create section 5 - FONTI E DOCUMENTI"""
        data = [
            [self._head("5. FONTI E DOCUMENTI")],
        ]
        
        detail_data = [
            ["Doc. fotografica_tipo", str(self.record.ftap) if self.record.ftap else ""],
            ["Doc. fotografica_codice", str(self.record.ftan) if self.record.ftan else ""],
            ["Doc. grafica_tipo", str(self.record.drat) if self.record.drat else ""],
            ["Doc. grafica_codice", str(self.record.dran) if self.record.dran else ""],
            ["Doc. grafica_autore", str(self.record.draa) if self.record.draa else ""],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_dt(self):
        """Create section 6 - COMPILAZIONE"""
        data = [
            [self._head("6. COMPILAZIONE")],
        ]
        
        detail_data = [
            ["Data compilazione", self.datestrfdate()],
            ["Nome compilatore", ""],  # This field is not in the database
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_ma(self):
        """Create section 7 - MATERIALE with all materials grouped by definition"""
        elements = []
        
        # Section header
        data = [
            [self._head("7. MATERIALE")],
        ]
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        elements.append(header_table)
        
        if not self.materials:
            elements.append(Paragraph(ar_markup(self._t("Nessun materiale registrato")), self.styles['Normal']))
            return elements
        
        # Group materials by definition (madi field)
        materials_by_definition = {}
        for material in self.materials:
            definition = str(material.madi) if material.madi else self._t('Non specificato')
            if definition not in materials_by_definition:
                materials_by_definition[definition] = []
            materials_by_definition[definition].append(material)
        
        # Sort definitions alphabetically
        sorted_definitions = sorted(materials_by_definition.keys())
        
        for definition in sorted_definitions:
            # Add definition header with gray background
            if self._ar:
                def_header_data = [[Paragraph("<b>%s</b>" % ar_text("%s: %s" % (self._t('Definizione'), definition),
                                                                   170 * mm - 12, 10, font=AR_FONT_BOLD),
                                              self.styles['Normal'])]]
            else:
                def_header_data = [[Paragraph(f"<b>Definizione: {definition}</b>", self.styles['Normal'])]]
            def_header_table = Table(def_header_data, colWidths=[170*mm])
            def_header_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#E0E0E0")),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(def_header_table)
            
            # Create table for materials in this definition group
            material_headers = [self._t(h) for h in (
                'Classe', 'Prec. tipologica', 'Definizione', 'Cronologia', 'Quantità', 'Peso'
            )]
            widths = [30*mm, 35*mm, 35*mm, 30*mm, 20*mm, 20*mm]
            if self._ar:
                material_headers = [Paragraph("<b>%s</b>" % ar_text(h, w - 6, 8, font=AR_FONT_BOLD), self.styles['Bold'])
                                    for h, w in zip(material_headers, widths)]

            material_data = [material_headers]

            # Show all materials without filtering
            for material in materials_by_definition[definition]:
                # Parse weight and quantity
                qty = str(material.macq) if material.macq else ''
                weight = ''
                if material.peso:
                    try:
                        weight_val = float(material.peso)
                        weight = f"{weight_val:.2f} g" if weight_val > 0 else ''
                    except:
                        weight = str(material.peso)

                # Use Paragraphs for text wrapping
                # Correct field order: macl=Classe, macp=Prec.tipologica, macd=Definizione
                # Force string conversion and handle None values explicitly
                classe_val = str(material.macl) if material.macl is not None and material.macl != 'None' else ''
                prec_tipo_val = str(material.macp) if material.macp is not None and material.macp != 'None' else ''
                definizione_val = str(material.macd) if material.macd is not None and material.macd != 'None' else ''
                cronologia_val = str(material.cronologia_mac) if material.cronologia_mac is not None and material.cronologia_mac != 'None' else ''

                row = [
                    self._p(classe_val, width=widths[0] - 6),  # Classe
                    self._p(prec_tipo_val, width=widths[1] - 6),  # Prec. tipologica
                    self._p(definizione_val, width=widths[2] - 6),  # Definizione
                    self._p(cronologia_val, width=widths[3] - 6),  # Cronologia
                    self._p(qty, width=widths[4] - 6),  # Quantità
                    self._p(weight, width=widths[5] - 6)  # Peso
                ]
                material_data.append(row)
            if self._ar:                                   # right to left
                material_data = [r[::-1] for r in material_data]
                widths = widths[::-1]

            # Create materials table with responsive widths
            # Total width is 170mm, distribute proportionally for better text wrapping
            materials_table = Table(material_data, colWidths=widths)
            materials_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#CCCCCC")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 3),
                ('RIGHTPADDING', (0, 0), (-1, -1), 3),
                ('WORDWRAP', (0, 0), (-1, -1), True),
            ]))
            
            elements.append(materials_table)
            elements.append(Spacer(1, 8))
        
        # Add description if present
        if self.record.deso:
            elements.append(Spacer(1, 12))
            desc_data = [
                ["Indicazione oggetti", self._p(str(self.record.deso))],
            ]
            desc_table = self._details(desc_data)
            elements.append(desc_table)
        
        return elements
        
    def _create_section_do(self):
        """Section removed - handled in other sections"""
        return []
        
    def _create_section_cm(self):
        """Section removed - handled in other sections"""
        return []
        
    def _create_section_co(self):
        """Create CO - CONSERVAZIONE section"""
        data = [
            [self._head("CO - CONSERVAZIONE")],
        ]
        
        detail_data = [
            ["Stato di conservazione", "buono"],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_tu(self):
        """Create TU - CONDIZIONE GIURIDICA section"""
        data = [
            [self._head("TU - CONDIZIONE GIURIDICA E VINCOLI")],
        ]
        
        detail_data = [
            ["Indicazione generica", "proprietà Stato"],
        ]
        
        header_table = Table(data, colWidths=[170*mm])
        header_table.setStyle(self.table_style_blue_header)
        
        detail_table = self._details(detail_data)
        
        return Table([[header_table], [detail_table]], colWidths=[170*mm])
        
    def _create_section_ad(self):
        """Section removed - not needed"""
        return []


def single_TMA_pdf(data, lang='it'):
    """Function to generate a single TMA PDF

    Args:
        data: TMA data for the PDF
        lang: UI language; the layout is the Italian ICCD TMA one, the
              sheet of a language without its own falls back to English.
    """
    from .pdf_lang_builder import pdf_builder
    tma_pdf = generate_tma_pdf(data)
    pdf_builder(tma_pdf, 'create_sheet', lang)()
    return tma_pdf.file_path


# --- List of TMA records (Tma form, "print list") -------------------------
TMA_LIST_LABELS = {
    'it': {'title': 'LISTA TABELLA MATERIALI ARCHEOLOGICI (TMA)', 'date': 'Data',
           'filters': 'Filtri applicati', 'material': 'Materiale', 'category': 'Categoria',
           'headers': ['Località', 'Area', 'US', 'Cassetta', 'Fascia cronologica', 'Materiale',
                       'Categoria', 'Classe', 'Definizione', 'Quantità', 'Peso'],
           'file': 'Lista_TMA'},
    'en': {'title': 'LIST OF ARCHAEOLOGICAL MATERIAL TABLES (TMA)', 'date': 'Date',
           'filters': 'Filters', 'material': 'Material', 'category': 'Category',
           'headers': ['Locality', 'Area', 'SU', 'Box', 'Chronology', 'Material',
                       'Category', 'Class', 'Definition', 'Quantity', 'Weight'],
           'file': 'TMA_List'},
    'de': {'title': 'LISTE DER ARCHÄOLOGISCHEN MATERIALTABELLEN (TMA)', 'date': 'Datum',
           'filters': 'Filter', 'material': 'Material', 'category': 'Kategorie',
           'headers': ['Ort', 'Areal', 'SE', 'Kiste', 'Zeitstellung', 'Material',
                       'Kategorie', 'Klasse', 'Bestimmung', 'Anzahl', 'Gewicht'],
           'file': 'TMA_Liste'},
    'pl': {'title': 'WYKAZ TABEL MATERIAŁÓW ARCHEOLOGICZNYCH (TMA)', 'date': 'Data',
           'filters': 'Zastosowane filtry', 'material': 'Materiał', 'category': 'Kategoria',
           'headers': ['Miejscowość', 'Obszar', 'JS', 'Skrzynka', 'Chronologia', 'Materiał',
                       'Kategoria', 'Klasa', 'Określenie', 'Liczba', 'Waga'],
           'file': 'Wykaz_TMA'},
}
# Arabic: only when pdf_arabic can draw it (otherwise the English list).
TMA_LIST_LABELS_AR = {
    'title': 'قائمة جداول المواد الأثرية (TMA)', 'date': 'التاريخ',
    'filters': 'المرشحات المطبقة', 'material': 'المادة', 'category': 'الفئة',
    'headers': ['المحلة', 'المنطقة', 'الوحدة الطبقية', 'الصندوق', 'النطاق الزمني', 'المادة',
                'الفئة', 'الصنف', 'التعريف', 'الكمية', 'الوزن'],
    'file': 'Qaimat_TMA'}


# A list row can't be split across pages by ReportLab: one cell taller than
# the page raised LayoutError and no list came out. Such a cell is cut into
# pieces that go on continuation rows just below (the other cells empty).
_LIST_MAX_CELL_HEIGHT = 290   # fits under the title on page 1 (frame 451 pt)


def _split_tall_rows(rows, col_widths, max_height=_LIST_MAX_CELL_HEIGHT, hpad=6):
    """Return (rows, groups): groups[i] is the record index of each row, so
    the alternating backgrounds follow the records, not the pieces."""
    out, groups = [], []
    for index, row in enumerate(rows):
        pieces = {}
        for c, cell in enumerate(row):
            if not (hasattr(cell, 'wrap') and hasattr(cell, 'split')):   # Paragraph, not ''
                continue
            width = col_widths[c] - hpad
            if cell.wrap(width, 1e7)[1] <= max_height:
                continue
            parts, rest = [], cell
            while rest is not None:
                if rest.wrap(width, 1e7)[1] <= max_height:
                    parts.append(rest)
                    break
                halves = rest.split(width, max_height)
                if len(halves) < 2:          # one line taller than the limit
                    parts.append(rest)
                    break
                parts.append(halves[0])
                rest = halves[1]
            pieces[c] = parts
        n = max([len(p) for p in pieces.values()] or [1])
        for k in range(n):
            out.append([pieces[c][k] if c in pieces and k < len(pieces[c])
                        else (cell if k == 0 else '') for c, cell in enumerate(row)])
            groups.append(index)
    return out, groups


def build_tma_list_pdf(pdf_folder, data_list, lang='it', font_size=8,
                       material_filter='', category_filter=''):
    """Write the TMA list (one row per material) and return its path.

    data_list rows: [sito, area, us, cassetta, fascia cronologica, materiale,
    categoria, classe, definizione, quantita, peso]. Labels follow ``lang``
    (English for a language without its own); text is drawn in Cambria.
    """
    from xml.sax.saxutils import escape
    from reportlab.lib.pagesizes import landscape
    if str(lang or '')[:2].lower() == 'ar' and arabic_ready():
        return _build_tma_list_pdf_ar(pdf_folder, data_list, font_size, material_filter, category_filter)
    lab = TMA_LIST_LABELS.get(str(lang or 'en')[:2].lower(), TMA_LIST_LABELS['en'])
    registered = pdfmetrics.getRegisteredFontNames()
    regular = 'Cambria' if 'Cambria' in registered else 'Helvetica'
    bold = 'cambriab' if 'cambriab' in registered else 'Helvetica-Bold'

    now = datetime.datetime.now()
    filepath = os.path.join(pdf_folder, '{}_{}.pdf'.format(lab['file'], now.strftime('%Y%m%d_%H%M%S')))
    doc = SimpleDocTemplate(filepath, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TmaListTitle', parent=styles['Title'], fontName=bold)
    normal = ParagraphStyle('TmaListNormal', parent=styles['Normal'], fontName=regular)
    cell_style = ParagraphStyle('TmaListCell', parent=normal, fontSize=font_size,
                                leading=font_size * 1.2, alignment=0)

    elements = [Paragraph('<b>%s</b>' % lab['title'], title_style),
                Paragraph('%s: %s' % (lab['date'], now.strftime('%d/%m/%Y')), normal)]
    filter_info = []
    if material_filter:
        filter_info.append('%s: %s' % (lab['material'], escape(str(material_filter))))
    if category_filter:
        filter_info.append('%s: %s' % (lab['category'], escape(str(category_filter))))
    if filter_info:
        elements.append(Paragraph('%s: %s' % (lab['filters'], ', '.join(filter_info)), normal))
    elements.append(Paragraph('<br/><br/>', normal))

    # headers as paragraphs: a plain string doesn't wrap and «Fascia
    # cronologica» ran into the next column
    head_style = ParagraphStyle('TmaListHead', parent=normal, fontName=bold, fontSize=font_size,
                                leading=font_size * 1.2, alignment=1, textColor=colors.whitesmoke)
    table_data = [[Paragraph(escape(h), head_style) for h in lab['headers']]]
    for row in data_list:
        table_data.append([Paragraph(escape(str(cell)), cell_style)
                           if cell is not None and str(cell).strip() and str(cell) != 'None' else ''
                           for cell in row])

    base_widths = [50, 40, 30, 50, 70, 60, 60, 50, 80, 40, 40]
    width_factor = font_size / 8.0
    col_widths = [int(w * width_factor) for w in base_widths]
    total_width = sum(col_widths)
    if total_width > 750:
        scale_factor = 750.0 / total_width
        col_widths = [int(w * scale_factor) for w in col_widths]

    body, groups = _split_tall_rows(table_data[1:], col_widths)
    table_data = table_data[:1] + body
    table = Table(table_data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), bold),
        ('FONTSIZE', (0, 0), (-1, 0), font_size + 1),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        *[('BACKGROUND', (0, i + 1), (-1, i + 1), colors.lightgrey if g % 2 == 0 else colors.white)
          for i, g in enumerate(groups)],
    ]))
    elements.append(table)
    doc.build(elements)
    return filepath


def _build_tma_list_pdf_ar(pdf_folder, data_list, font_size=8, material_filter='', category_filter=''):
    """The TMA list in Arabic: same columns as the other languages, right to
    left, every text shaped by pdf_arabic."""
    from reportlab.lib.pagesizes import landscape
    lab = TMA_LIST_LABELS_AR
    now = datetime.datetime.now()
    filepath = os.path.join(pdf_folder, '{}_{}.pdf'.format(lab['file'], now.strftime('%Y%m%d_%H%M%S')))
    doc = SimpleDocTemplate(filepath, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    title_style = ar_style(ParagraphStyle('TmaListTitleAr', parent=styles['Title'], fontName=AR_FONT_BOLD),
                           align_right=False)
    normal = ar_style(ParagraphStyle('TmaListNormalAr', parent=styles['Normal']))
    cell_style = ParagraphStyle('TmaListCellAr', parent=normal, fontSize=font_size, leading=font_size * 1.2)
    head_style = ParagraphStyle('TmaListHeadAr', parent=cell_style, fontName=AR_FONT_BOLD, fontSize=font_size + 1,
                                leading=(font_size + 1) * 1.2, alignment=1, textColor=colors.whitesmoke)

    elements = [Paragraph(ar_markup('<b>%s</b>' % lab['title']), title_style),
                Paragraph(ar_text('%s: %s' % (lab['date'], now.strftime('%d/%m/%Y'))), normal)]
    filter_info = []
    if material_filter:
        filter_info.append('%s: %s' % (lab['material'], material_filter))
    if category_filter:
        filter_info.append('%s: %s' % (lab['category'], category_filter))
    if filter_info:
        elements.append(Paragraph(ar_text('%s: %s' % (lab['filters'], '، '.join(filter_info))), normal))
    elements.append(Paragraph('<br/><br/>', normal))

    base_widths = [50, 40, 30, 50, 70, 60, 60, 50, 80, 40, 40]
    width_factor = font_size / 8.0
    col_widths = [int(w * width_factor) for w in base_widths]
    total_width = sum(col_widths)
    if total_width > 750:
        scale_factor = 750.0 / total_width
        col_widths = [int(w * scale_factor) for w in col_widths]

    def head(text, width):
        # a narrow column gets a smaller font: an Arabic word cut in two
        # by ReportLab would come out in the wrong order
        size = float(font_size + 1)
        while size > 5 and max(stringWidth(ar_string(w), AR_FONT_BOLD, size) for w in text.split()) > width:
            size -= 0.5
        style = ParagraphStyle('TmaListHeadAr%s' % size, parent=head_style, fontSize=size, leading=size * 1.2)
        return Paragraph(ar_text(text, width, size, font=AR_FONT_BOLD), style)

    table_data = [[head(h, w - 6) for h, w in zip(lab['headers'], col_widths)][::-1]]
    for row in data_list:
        table_data.append([Paragraph(ar_text(str(cell), w - 6, font_size), cell_style)
                           if cell is not None and str(cell).strip() and str(cell) != 'None' else ''
                           for cell, w in zip(row, col_widths)][::-1])

    body, groups = _split_tall_rows(table_data[1:], col_widths[::-1])
    table_data = table_data[:1] + body
    table = Table(table_data, colWidths=col_widths[::-1], repeatRows=1)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.blue),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 4),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 3),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        *[('BACKGROUND', (0, i + 1), (-1, i + 1), colors.lightgrey if g % 2 == 0 else colors.white)
          for i, g in enumerate(groups)],
    ]))
    table.hAlign = 'RIGHT'
    elements.append(table)
    doc.build(elements)
    return filepath
