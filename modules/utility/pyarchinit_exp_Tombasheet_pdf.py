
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
from qgis.core import QgsSettings
from .pyarchinit_OS_utility import *
from ..db.pyarchinit_utility import Utility
from ..db.pyarchinit_conn_strings import Connection
from .pdf_arabic_paragraph import is_arabic, label_lang, mirror_rows, paragraph_for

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
        lang = getattr(self, 'pdf_lang', None)    # the sheet's language (lang_canvas)
        lang = str(lang)[:2].lower() if lang else None
        self.setFont(label_font(lang, "Cambria"), 5)
        self.drawRightString(200 * mm, 20 * mm,
                             page_label(self._pageNumber, page_count, lang))  # scheda us verticale 200mm x 20 mm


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
        lang = getattr(self, 'pdf_lang', None)    # the sheet's language (lang_canvas)
        lang = str(lang)[:2].lower() if lang else None
        self.setFont(label_font(lang, "Cambria"), 5)
        self.drawRightString(270 * mm, 10 * mm,
                             page_label(self._pageNumber, page_count, lang))  # scheda us verticale 200mm x 20 mm


# Labels of the two tomb lists, every language (14 Dec 2026). Before, the
# lists were exported in Italian only (the form called them for 'it'), and
# the English/German second list read the old orientation fields.
INDEX_KEYS = ("title1", "title2", "site", "date", "sheet_no", "structure", "individual",
              "rite", "burial", "deposition", "dating", "ind_goods", "ind_item",
              "goods", "str_refs", "str_item", "levels", "file1", "file2")
INDEX_LABELS = {
    'it': ("ELENCO TOMBE", "ELENCO RIFERIMENTI STRATIGRAFICI TOMBA", "Scavo", "Data",
           "N° scheda", "Sigla struttura", "N° individuo", "Rito", "Tipo sepoltura",
           "Tipo deposizione", "Datazione", "Individuo e corredo",
           "N° ind: %s - Rif. RA: %s - Materiale: %s", "Corredo",
           "Riferimento US strutture", "Area: %s - US: %s", "Quota min-max",
           "Elenco Tomba.pdf", "Elenco riferimenti stratigrafici tomba.pdf"),
    'en': ("LIST OF TOMBS", "LIST OF TOMB STRATIGRAPHIC REFERENCES", "Site", "Date",
           "Form no.", "Structure code", "Individual no.", "Rite", "Burial type",
           "Deposition type", "Dating", "Individual and grave goods",
           "Ind. no.: %s - Find ref.: %s - Material: %s", "Grave goods",
           "SU references of the structures", "Area: %s - SU: %s", "Min-max elevation",
           "List_tombs.pdf", "List_tomb_stratigraphic_references.pdf"),
    'de': ("LISTE DER GRÄBER", "LISTE DER STRATIGRAPHISCHEN BEZÜGE DER GRÄBER", "Fundort", "Datum",
           "Formular Nr.", "Strukturkürzel", "Individuum Nr.", "Ritus", "Bestattungsart",
           "Niederlegungsart", "Datierung", "Individuum und Beigaben",
           "Ind. Nr.: %s - Fund-Ref.: %s - Material: %s", "Beigaben",
           "SE-Bezüge der Strukturen", "Areal: %s - SE: %s", "Höhe min-max",
           "Liste_Graeber.pdf", "Liste_stratigraphische_Bezuege_Graeber.pdf"),
    'fr': ("LISTE DES TOMBES", "LISTE DES RÉFÉRENCES STRATIGRAPHIQUES DES TOMBES", "Site", "Date",
           "N° fiche", "Sigle structure", "N° individu", "Rite", "Type de sépulture",
           "Type de dépôt", "Datation", "Individu et mobilier",
           "Ind. n° : %s - Réf. objet : %s - Matériau : %s", "Mobilier",
           "Références US des structures", "Secteur : %s - US : %s", "Altitude min-max",
           "Liste_tombes.pdf", "Liste_references_stratigraphiques_tombes.pdf"),
    'es': ("LISTA DE TUMBAS", "LISTA DE REFERENCIAS ESTRATIGRÁFICAS DE TUMBAS", "Sitio", "Fecha",
           "N.º ficha", "Sigla estructura", "N.º individuo", "Rito", "Tipo de sepultura",
           "Tipo de deposición", "Datación", "Individuo y ajuar",
           "Ind. n.º: %s - Ref. hallazgo: %s - Material: %s", "Ajuar",
           "Referencias UE de las estructuras", "Área: %s - UE: %s", "Cota mín-máx",
           "Lista_tumbas.pdf", "Lista_referencias_estratigraficas_tumbas.pdf"),
    'ca': ("LLISTA DE TOMBES", "LLISTA DE REFERÈNCIES ESTRATIGRÀFIQUES DE TOMBES", "Jaciment", "Data",
           "Núm. fitxa", "Sigla estructura", "Núm. individu", "Ritu", "Tipus de sepultura",
           "Tipus de deposició", "Datació", "Individu i aixovar",
           "Ind. núm.: %s - Ref. troballa: %s - Material: %s", "Aixovar",
           "Referències UE de les estructures", "Àrea: %s - UE: %s", "Cota mín-màx",
           "Llista_tombes.pdf", "Llista_referencies_estratigrafiques_tombes.pdf"),
    'ro': ("LISTA MORMINTELOR", "LISTA REFERINȚELOR STRATIGRAFICE ALE MORMINTELOR", "Sit", "Data",
           "Nr. fișă", "Cod structură", "Nr. individ", "Rit", "Tip înmormântare",
           "Tip depunere", "Datare", "Individ și inventar funerar",
           "Ind. nr.: %s - Ref. obiect: %s - Material: %s", "Inventar funerar",
           "Referințe US ale structurilor", "Zonă: %s - US: %s", "Cotă min-max",
           "Lista_morminte.pdf", "Lista_referinte_stratigrafice_morminte.pdf"),
    'pt': ("LISTA DE SEPULTURAS", "LISTA DE REFERÊNCIAS ESTRATIGRÁFICAS DAS SEPULTURAS", "Sítio", "Data",
           "N.º ficha", "Sigla estrutura", "N.º indivíduo", "Rito", "Tipo de sepultura",
           "Tipo de deposição", "Datação", "Indivíduo e espólio",
           "Ind. n.º: %s - Ref. achado: %s - Material: %s", "Espólio",
           "Referências UE das estruturas", "Área: %s - UE: %s", "Cota mín-máx",
           "Lista_sepulturas.pdf", "Lista_referencias_estratigraficas_sepulturas.pdf"),
    'pl': ("WYKAZ GROBÓW", "WYKAZ ODNIESIEŃ STRATYGRAFICZNYCH GROBÓW", "Stanowisko", "Data",
           "Nr karty", "Oznaczenie struktury", "Nr osobnika", "Obrządek", "Typ pochówku",
           "Typ depozycji", "Datowanie", "Osobnik i wyposażenie",
           "Os. nr: %s - Odn. zabytku: %s - Materiał: %s", "Wyposażenie",
           "Odniesienia JS struktur", "Obszar: %s - JS: %s", "Rzędna min-maks",
           "Wykaz_grobow.pdf", "Wykaz_odniesien_stratygraficznych_grobow.pdf"),
    'ar': ("قائمة القبور", "قائمة المراجع الطبقية للقبور", "الموقع", "التاريخ",
           "رقم البطاقة", "رمز الهيكل", "رقم الفرد", "الطقس", "نوع الدفن",
           "نوع الإيداع", "التأريخ", "الفرد والمرفقات",
           "رقم الفرد: %s - مرجع القطعة: %s - المادة: %s", "المرفقات",
           "مراجع الوحدات الطبقية للهياكل", "المنطقة: %s - الوحدة الطبقية: %s", "المنسوب الأدنى - الأعلى",
           "Qaimat_al_Qubur.pdf", "Qaimat_al_Marajii_al_Tabaqiyya_lil_Qubur.pdf"),
    # Greek (15 Dec 2026): before, English.
    'el': ("ΚΑΤΑΛΟΓΟΣ ΤΑΦΩΝ", "ΚΑΤΑΛΟΓΟΣ ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΩΝ ΑΝΑΦΟΡΩΝ ΤΩΝ ΤΑΦΩΝ", "Θέση", "Ημερομηνία",
           "Αρ. δελτίου", "Κωδικός κατασκευής", "Αρ. ατόμου", "Τελετουργία", "Τύπος ταφής",
           "Τύπος απόθεσης", "Χρονολόγηση", "Άτομο και κτερίσματα",
           "Αρ. ατόμου: %s - Αναφ. ευρήματος: %s - Υλικό: %s", "Κτερίσματα",
           "Αναφορές ΣΜ των κατασκευών", "Τομέας: %s - ΣΜ: %s", "Υψόμετρο ελάχ.-μέγ.",
           "Katalogos_tafon.pdf", "Katalogos_stromatografikon_anaforon_tafon.pdf"),
}


def _index_labels(lang):
    # Arabic (15 Dec 2026) is drawn right to left in DejaVu Sans; English
    # when Arabic cannot be drawn (label_lang).
    return dict(zip(INDEX_KEYS, INDEX_LABELS.get(label_lang(lang), INDEX_LABELS['en'])))


def _cell(value):
    if value is None or str(value) == "None":
        return ""
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _index_style():
    styleSheet = getSampleStyleSheet()
    styNormal = styleSheet['Normal']
    styNormal.spaceBefore = 20
    styNormal.spaceAfter = 20
    styNormal.alignment = 0  # LEFT
    styNormal.fontSize = 7
    styNormal.fontName = 'Cambria'
    return styNormal


def _as_list(value):
    if isinstance(value, (list, tuple)):
        return list(value)
    try:
        parsed = ast.literal_eval(str(value)) if value else []
    except (ValueError, SyntaxError):
        return []
    return list(parsed) if isinstance(parsed, (list, tuple)) else []


class Tomba_index_pdf_sheet(object):
    """One row of the list of tombs."""
    L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]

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
        self.periodo_iniziale = data[19]
        self.fase_iniziale = data[20]
        self.periodo_finale = data[21]
        self.fase_finale = data[22]
        self.datazione_estesa = data[23]

    def getTable(self, lang='it'):
        lab = _index_labels(lang)
        sty = _index_style()
        P = paragraph_for(lang)

        def field(key, value):
            return P("<b>%s</b><br/>%s" % (lab[key], value), sty)

        materiali = ''
        for i in _as_list(self.materiali):
            try:
                materiali += (lab['ind_item'] + "<br/>") % (_cell(i[1]), _cell(i[0]), _cell(i[2]))
            except (TypeError, IndexError):
                pass
        return [field('sheet_no', _cell(self.nr_scheda_taf)),
                field('structure', _cell(self.sigla_struttura) + '-' + _cell(self.nr_struttura)),
                field('rite', _cell(self.rito)),
                field('burial', _cell(self.sepoltura)),
                field('deposition', _cell(self.deposizione)),
                field('dating', _cell(self.datazione_estesa)),
                field('ind_goods', materiali)]

    def getTable_en(self):
        return self.getTable('en')

    def getTable_de(self):
        return self.getTable('de')

    def makeStyles(self):
        return TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP')])


class Tomba_index_II_pdf_sheet(object):
    """One row of the list of the tombs' stratigraphic references."""
    L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    PU = Utility()

    def __init__(self, data):
        self.nr_scheda_taf = data[1]
        self.sigla_struttura = data[2]
        self.nr_struttura = data[3]
        self.nr_individuo = data[4]
        self.datazione_estesa = data[23]
        self.quota_min_strutt = data[26]
        self.quota_max_strutt = data[27]
        self.us_str_list = data[29] if len(data) > 29 else []

    def getTable(self, lang='it'):
        lab = _index_labels(lang)
        sty = _index_style()
        P = paragraph_for(lang)

        def field(key, value):
            return P("<b>%s</b><br/>%s" % (lab[key], value), sty)

        refs = ',<br/>'.join(lab['str_item'] % (_cell(u[1]), _cell(u[2]))
                             for u in _as_list(self.us_str_list)
                             if isinstance(u, (list, tuple)) and len(u) > 2)
        return [field('sheet_no', _cell(self.nr_scheda_taf)),
                field('structure', _cell(self.sigla_struttura) + '-' + _cell(self.nr_struttura)),
                field('individual', _cell(self.nr_individuo)),
                field('str_refs', refs),
                field('levels', _cell(self.quota_min_strutt) + ' - ' + _cell(self.quota_max_strutt)),
                field('dating', _cell(self.datazione_estesa))]

    def getTable_en(self):
        return self.getTable('en')

    def getTable_de(self):
        return self.getTable('de')

    def makeStyles(self):
        return TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP')])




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
        # a blank sheet to fill in by hand (pdf_blank_export)
        self._blank = bool(getattr(data, 'blank', False))

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    # Labels of the tomb sheet, one layout for every language (14 Dec 2026).
    # The old German/English layouts (and fr/es/ar/ca/pl, which used the
    # English one) read twelve fields that moved to the Individui form
    # (orientamento_asse, posizione_cranio, lunghezza_scheletro …) and
    # crashed with AttributeError. Arabic (15 Dec 2026) is drawn right to
    # left in DejaVu Sans; English when Arabic cannot be drawn (label_lang).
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
        'ar': ("بطاقة القبر", "الموقع", "رمز الهيكل", "رقم الفرد", "رقم البطاقة",
               "التحقيب الزمني لطقس الدفن", "الفترة الابتدائية", "المرحلة الابتدائية",
               "الفترة النهائية", "المرحلة النهائية", "التأريخ", "العناصر الإنشائية",
               "نوع القبر", "نوع الغطاء", "علامات القبر", "قناة السكب",
               "بيانات الإيداع", "نوع الطقس", "نوع الإيداع", "نوع الدفن",
               "حالة الحفظ", "الوصف", "التفسير", "المرفقات الجنائزية",
               "الوجود", "الوصف", "عناصر المرفقات",
               "رقم القطعة %s، رقم الفرد %s، المادة: %s، موضع المرفقات: %s، الموضع داخل المرفقات: %s",
               "مناسيب الهيكل", "أدنى منسوب للهيكل", "أعلى منسوب للهيكل"),
        # Romanian, Portuguese, Greek (15 Dec 2026): before, English.
        'ro': ("FIȘA MORMÂNTULUI", "Sit", "Cod structură", "Nr. individ", "Nr. fișă",
               "PERIODIZAREA RITULUI FUNERAR", "Perioadă inițială", "Fază inițială",
               "Perioadă finală", "Fază finală", "Datare", "ELEMENTE STRUCTURALE",
               "Tip mormânt", "Tip acoperire", "Marcaje funerare", "Canal pentru libații",
               "DATE DEPOZIȚIONALE", "Tip rit", "Tip depunere", "Tip înmormântare",
               "Stare de conservare", "Descriere", "Interpretare", "INVENTAR FUNERAR",
               "Prezență", "Descriere", "Elemente ale inventarului",
               "Obiect nr. %s, individ nr. %s, material: %s, poziția inventarului: %s, poziția în inventar: %s",
               "COTELE STRUCTURII", "Cotă min. structură", "Cotă max. structură"),
        'pt': ("FICHA DE SEPULTURA", "Sítio", "Sigla estrutura", "N.º indivíduo", "N.º ficha",
               "PERIODIZAÇÃO DO RITUAL FUNERÁRIO", "Período inicial", "Fase inicial",
               "Período final", "Fase final", "Datação", "ELEMENTOS ESTRUTURAIS",
               "Tipo de túmulo", "Tipo de cobertura", "Sinalizadores", "Canal de libação",
               "DADOS DEPOSICIONAIS", "Tipo de ritual", "Tipo de deposição", "Tipo de sepultura",
               "Estado de conservação", "Descrição", "Interpretação", "ESPÓLIO",
               "Presença", "Descrição", "Elementos do espólio",
               "Achado n.º %s, indivíduo n.º %s, material: %s, posição do espólio: %s, posição no espólio: %s",
               "COTAS DA ESTRUTURA", "Cota mín. estrutura", "Cota máx. estrutura"),
        'el': ("ΔΕΛΤΙΟ ΤΑΦΟΥ", "Θέση", "Κωδικός κατασκευής", "Αρ. ατόμου", "Αρ. δελτίου",
               "ΠΕΡΙΟΔΟΛΟΓΗΣΗ ΤΟΥ ΤΑΦΙΚΟΥ ΕΘΙΜΟΥ", "Αρχική περίοδος", "Αρχική φάση",
               "Τελική περίοδος", "Τελική φάση", "Χρονολόγηση", "ΚΑΤΑΣΚΕΥΑΣΤΙΚΑ ΣΤΟΙΧΕΙΑ",
               "Τύπος τάφου", "Τύπος κάλυψης", "Σήματα τάφου", "Αγωγός σπονδών",
               "ΣΤΟΙΧΕΙΑ ΑΠΟΘΕΣΗΣ", "Τύπος τελετουργίας", "Τύπος απόθεσης", "Τύπος ταφής",
               "Κατάσταση διατήρησης", "Περιγραφή", "Ερμηνεία", "ΚΤΕΡΙΣΜΑΤΑ",
               "Παρουσία", "Περιγραφή", "Στοιχεία κτερισμάτων",
               "Εύρημα αρ. %s, άτομο αρ. %s, υλικό: %s, θέση κτερισμάτων: %s, θέση μέσα στα κτερίσματα: %s",
               "ΥΨΟΜΕΤΡΑ ΚΑΤΑΣΚΕΥΗΣ", "Ελάχ. υψόμετρο κατασκευής", "Μέγ. υψόμετρο κατασκευής"),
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
        lang = label_lang(lang)
        lab = dict(zip(self._LABEL_KEYS, self.LABELS.get(lang, self.LABELS['en'])))
        P = paragraph_for(lang)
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
            return P("<b>%s</b><br/>%s" % (lab[key], value), style)

        def heading(key):
            return P("<b>%s</b><br/>" % lab[key], styTitoloComponenti)

        # 0 row
        intestazione = P("<b>%s<br/></b>" % lab['title'], styNormal)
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
        sigla_struttura = field('structure', '' if self._blank else
                                v(self.sigla_struttura) + '-' + v(self.nr_struttura))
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
        return self.create_sheet('ar')   # English labels when Arabic cannot be drawn

    def create_sheet_ca(self):
        return self.create_sheet('ca')

    def create_sheet_pl(self):
        return self.create_sheet('pl')

    def create_sheet_ro(self):
        return self.create_sheet('ro')

    def create_sheet_pt(self):
        return self.create_sheet('pt')

    def create_sheet_el(self):
        return self.create_sheet('el')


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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'it'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'de'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'en'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'fr'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'es'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'ar'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'ca'))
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
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, 'pl'))
        f.close()

    # Romanian, Portuguese, Greek (15 Dec 2026): their own labels; before,
    # the form gave them the English sheet.
    TOMBA_SHEET_FILES = {'ro': 'Fisa_mormant.pdf', 'pt': 'Ficha_sepultura.pdf', 'el': 'Deltio_tafou.pdf'}

    def build_Tomba_sheets_ro(self, records):
        self._build_Tomba_sheets_lang(records, 'ro')

    def build_Tomba_sheets_pt(self, records):
        self._build_Tomba_sheets_lang(records, 'pt')

    def build_Tomba_sheets_el(self, records):
        self._build_Tomba_sheets_lang(records, 'el')

    def build_Tomba_sheets_lang(self, records, lang):
        """The tomb sheets in *lang* (English for an unknown language)."""
        code = str(lang or 'en')[:2].lower()
        suffix = '' if code == 'it' else '_' + code
        return getattr(self, 'build_Tomba_sheets' + suffix, self.build_Tomba_sheets_en)(records)

    def build_Tomba_blank_sheet_lang(self, lang):
        """A blank tomb sheet in *lang*, to fill in by hand (15 Dec 2026):
        the layout of the sheet, no value, description, interpretation and
        grave goods stretched to the bottom of the page. Returns the paths
        written."""
        from .pdf_blank_export import empty_record, export_blank
        # the grave goods list shows items of five values
        return export_blank(self, lambda records: self.build_Tomba_sheets_lang(records, lang),
                            empty_record(28), lang,
                            free_text={6: 4, 7: 3, 18: 2, 17: 2, 10: 1, 8: 0.5, 23: 0.5},
                            probes={17: str([['QZ17QZ'] * 5])})

    def _build_Tomba_sheets_lang(self, records, lang):
        elements = []
        for record in records:
            elements += [single_Tomba_pdf_sheet(record).create_sheet(lang), PageBreak()]
        filename = '{}{}{}'.format(self.PDF_path, os.sep, self.TOMBA_SHEET_FILES[lang])
        with open(filename, "wb") as f:
            SimpleDocTemplate(f).build(elements, canvasmaker=lang_canvas(NumberedCanvas_TOMBAsheet, lang))

    def build_index_Tomba(self, records, sito, lang=None):
        """The two tomb lists (tombs; their stratigraphic references) in
        *lang*, by default the QGIS language."""
        lang = lang or self.L
        lab = _index_labels(lang)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        lo_path_str = Connection().logo_path()['logo']
        logo_path = lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')

        def new_logo():
            logo = Image(logo_path)
            logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 2.5 * inch
            logo.hAlign = "RIGHT" if ar else "LEFT"
            return logo

        styH1 = getSampleStyleSheet()['Heading3']
        styH1.fontName = 'Cambria'
        ar = is_arabic(lang)
        P = paragraph_for(lang)
        heading = "<b>%s</b><br/><b>%s: %s،  %s: %s</b>" if ar else "<b>%s</b><br/><b>%s: %s,  %s: %s</b>"
        data = self.datestrfdate()

        for title, row_class, widths, file_key in (
                ('title1', Tomba_index_pdf_sheet, [80, 80, 100, 100, 100, 100, 200], 'file1'),
                ('title2', Tomba_index_II_pdf_sheet, [100, 100, 100, 150, 100, 200], 'file2')):
            lst = [new_logo(),
                   P(heading % (lab[title], lab['site'], _cell(sito), lab['date'], data), styH1)]
            rows = [row_class(record) for record in records]
            cells = [row.getTable(lang) for row in rows]
            if ar:                  # the first column on the right
                cells, widths = mirror_rows(cells, widths)
            table = Table(cells, widths, style=row_class.makeStyles(None))
            table.hAlign = "RIGHT" if ar else "LEFT"
            lst += [table, Spacer(0, 2)]
            filename = '{}{}{}'.format(self.PDF_path, os.sep, lab[file_key])
            with open(filename, "wb") as f:
                doc = SimpleDocTemplate(f, pagesize=(29 * cm, 21 * cm), showBoundary=0, topMargin=10,
                                        bottomMargin=20, leftMargin=10, rightMargin=10)
                doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_TOMBAindex, lang))

