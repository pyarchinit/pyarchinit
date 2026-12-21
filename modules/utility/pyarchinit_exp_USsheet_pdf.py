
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

import ast as _ast
import datetime
from datetime import date
from numpy import *
import io
from html import escape

from .pdf_page_label import page_label, lang_canvas, label_font
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT, AR_FONT_BOLD
from reportlab.lib import colors
from reportlab.lib.pagesizes import (A4,A3)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm 
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image
from reportlab.platypus.flowables import Flowable
from reportlab.platypus.paragraph import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
# Registered font family
pdfmetrics.registerFont(TTFont('Cambria', 'Cambria.ttc'))
pdfmetrics.registerFont(TTFont('CambriaBd', 'cambriab.ttf'))
pdfmetrics.registerFont(TTFont('CambriaI', 'cambriai.ttf'))
pdfmetrics.registerFont(TTFont('CambriaZ', 'cambriaz.ttf'))
# #Registered fontfamily
registerFontFamily('Cambria',normal='Cambria')


from qgis.PyQt.QtWidgets import QMessageBox
from ..db.pyarchinit_conn_strings import Connection
from .pyarchinit_OS_utility import *
from PIL import Image as giggino
from reportlab.lib.utils import ImageReader


# ---------------------------------------------------------------------------
# Rapporti stratigrafici: cap inline + allegato (fix 2026-08)
#
# The ICCD sheet is a single ReportLab Table whose relation block (rows
# 13-22) is locked together by row-spans, so ReportLab can never split it
# across pages. A record with hundreds of relations (real case: 545
# "Tagliato da") made the block taller than the page and the export died
# with ``LayoutError: Flowable ... too large on page``; the US index list
# failed the same way (one 3282-pt row). ``Table(splitInRow=1)`` was tried
# and rejected: it emits one line per page (45 pages for one sheet).
# Relation strings are therefore capped inline and the complete lists are
# printed in an annex table appended after the sheet, which splits by row.
# ---------------------------------------------------------------------------

#: Max targets printed inline in one relation cell of the ICCD sheet.
MAX_INLINE_RAPPORTI = 80
#: Same cap for the US index list (narrow 45-58 pt columns).
MAX_INLINE_RAPPORTI_INDEX = 40
#: Targets per annex table row (rows are ReportLab's split unit).
ANNEX_TARGETS_PER_ROW = 60
#: Suffix used by the index list (language-neutral).
_MORE_INDEX = '… (+{n})'

_RAPPORTI_ATTRS = ('si_lega_a', 'uguale_a', 'copre', 'coperto_da', 'riempie',
                   'riempito_da', 'taglia', 'tagliato_da', 'si_appoggia_a',
                   'gli_si_appoggia')

_RAPPORTI_I18N = {
    'it': {
        'more': '… (+{n}, vedi allegato)',
        'title': 'ALLEGATO – RAPPORTI STRATIGRAFICI US {us} (elenco completo)',
        'cont': '(segue)',
        'labels': ('SI LEGA A', 'UGUALE A', 'COPRE', 'COPERTO DA', 'RIEMPIE',
                   'RIEMPITO DA', 'TAGLIA', 'TAGLIATO DA', 'SI APPOGGIA A',
                   'GLI SI APPOGGIA'),
    },
    'en': {
        'more': '… (+{n}, see annex)',
        'title': 'ANNEX – STRATIGRAPHIC RELATIONSHIPS SU {us} (complete list)',
        'cont': '(cont.)',
        'labels': ('CONNECTED TO', 'SAME AS', 'COVERS', 'COVERED BY', 'FILLS',
                   'FILLED BY', 'CUTS', 'CUT BY', 'ABUTS', 'SUPPORTS'),
    },
    'de': {
        'more': '… (+{n}, siehe Anhang)',
        'title': 'ANHANG – STRATIGRAPHISCHE BEZIEHUNGEN SE {us} (vollständige Liste)',
        'cont': '(Forts.)',
        'labels': ('BINDET AN', 'ENTSPRICHT', 'LIEGT ÜBER', 'LIEGT UNTER',
                   'VERFÜLLT', 'WIRD VERFÜLLT DURCH', 'SCHNEIDET',
                   'WIRD GESCHNITTEN', 'STÜTZT SICH AUF', 'WIRD GESTÜTZT VON'),
    },
    # fr, es, ca, ro, pt, el (15 Dec 2026): the labels are the relation
    # names of RELATIONSHIPS[lang], the same as on the sheet; they are
    # filled in from _SU_SHEET_SIX below.
    'fr': {
        'more': '… (+{n}, voir annexe)',
        'title': 'ANNEXE – RELATIONS STRATIGRAPHIQUES US {us} (liste complète)',
        'cont': '(suite)',
    },
    'es': {
        'more': '… (+{n}, ver anexo)',
        'title': 'ANEXO – RELACIONES ESTRATIGRÁFICAS UE {us} (lista completa)',
        'cont': '(sigue)',
    },
    'ca': {
        'more': '… (+{n}, vegeu l’annex)',
        'title': 'ANNEX – RELACIONS ESTRATIGRÀFIQUES UE {us} (llista completa)',
        'cont': '(continua)',
    },
    'ro': {
        'more': '… (+{n}, vezi anexa)',
        'title': 'ANEXĂ – RELAȚII STRATIGRAFICE US {us} (listă completă)',
        'cont': '(continuare)',
    },
    'pt': {
        'more': '… (+{n}, ver anexo)',
        'title': 'ANEXO – RELAÇÕES ESTRATIGRÁFICAS UE {us} (lista completa)',
        'cont': '(continuação)',
    },
    'el': {
        'more': '… (+{n}, βλ. παράρτημα)',
        'title': 'ΠΑΡΑΡΤΗΜΑ – ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΕΣ ΣΧΕΣΕΙΣ ΣΜ {us} (πλήρης κατάλογος)',
        'cont': '(συνέχεια)',
    },
    'pl': {
        'more': '… (+{n}, zob. załącznik)',
        'title': 'ZAŁĄCZNIK – RELACJE STRATYGRAFICZNE JS {us} (pełny wykaz)',
        'cont': '(cd.)',
        'labels': ('WIĄŻE SIĘ Z', 'RÓWNY', 'PRZYKRYWA', 'PRZYKRYTY PRZEZ',
                   'WYPEŁNIA', 'WYPEŁNIONY PRZEZ', 'PRZECINA', 'PRZECIĘTY PRZEZ',
                   'OPIERA SIĘ O', 'JEST OPARTY PRZEZ'),
    },
    # Arabic (15 Dec 2026): relation names of RELATIONSHIPS['ar'] in
    # pyarchinit_i18n_stratigraphic. Used only when arabic_ready().
    'ar': {
        # no brackets: the bidi step does not mirror them, «(x)» came out «)x(»
        'more': '… +{n}، انظر الملحق',
        'title': 'ملحق – العلاقات الطبقية للوحدة الطبقية {us} – القائمة الكاملة',
        'cont': '– تابع',
        'labels': ('يرتبط ب', 'مساوي ل', 'يغطي', 'مغطى من', 'يملأ',
                   'ممتلئ من', 'يقطع', 'مقطوع من', 'يستند إلى', 'يستند عليه'),
    },
}


# ---------------------------------------------------------------------------
# Labels of the English ICCD-style SU sheet, per language (14 Dec 2026).
# ``_create_sheet_iccd_en`` draws one layout and takes every visible word from
# here: keys are the English labels, so 'en' is the identity. Polish used the
# English sheet before. Relation names follow RELATIONSHIPS['pl'] of
# pyarchinit_i18n_stratigraphic, the other words the Polish UI (pl_PL.ts).
# ---------------------------------------------------------------------------
_SU_SHEET_PL = {
    # header
    "RESPONSIBLE INSTITUTION": "INSTYTUCJA ODPOWIEDZIALNA",
    "SUPERINTENDENCE RESPONSIBLE FOR PROTECTION": "WŁAŚCIWY URZĄD OCHRONY ZABYTKÓW",
    "NUMBER/SU CODE": "NUMER/KOD JS",
    "NUMBER/IDENTIFICATION CODE OF THE STRATIGRAPHIC ASSAY/BUILDING/STRUCTURE/FUNERARY DEPOSITION OF REFERENCE":
        "NUMER/KOD IDENTYFIKACYJNY ODNOŚNEGO SONDAŻU STRATYGRAFICZNEGO/BUDYNKU/STRUKTURY/POCHÓWKU",
    "LOCATION": "STANOWISKO",
    "AREA/BUILDING/STRUCTURE": "OBSZAR/BUDYNEK/STRUKTURA",
    "TEST PIT": "SONDAŻ",
    "PLACE": "POMIESZCZENIE",
    "PLACE POSITION": "POŁOŻENIE",
    "SECTOR": "SEKTOR",
    "SQUARE": "AR",
    "ELEVATION": "RZĘDNE",
    "min: ": "min: ",
    "max: ": "maks: ",
    "NAT.": "NAT.",
    "ART.": "ANTR.",
    # documentation
    "MAPS": "PLANY",
    "SECTION": "PRZEKROJE",
    "ELEVATION (drawing)": "WIDOKI",
    "PHOTO": "ZDJĘCIA",
    "Yes": "Tak",
    "ARTEFACT TABLE REFERENCES": "ODNIESIENIA DO TABEL ZABYTKÓW",
    # definition
    "DEFINITION AND POSITION": "DEFINICJA I POŁOŻENIE",
    "Stratigraphic definition: ": "Definicja stratygraficzna: ",
    "Interpretative definition: ": "Definicja interpretacyjna: ",
    "DISTINCTION CRITERIA": "KRYTERIA WYRÓŻNIENIA",
    "FORMING MODE": "SPOSÓB POWSTANIA",
    "COMPONENTS": "SKŁADNIKI",
    "ORGANIC": "ORGANICZNE",
    "INORGANICS": "NIEORGANICZNE",
    "CONSISTENCY": "KONSYSTENCJA",
    "COLOR": "KOLOR",
    "MEASURES": "WYMIARY",
    "Len. ": "Dł. ",
    "Width ": "Szer. ",
    "Thick. ": "Miąższ. ",
    "Elev. ": "Wys. ",
    "STATE OF PRESERVATION": "STAN ZACHOWANIA",
    "PRESERVATION STATE": "STAN ZACHOWANIA",
    "DESCRIPTION": "OPIS",
    # stratigraphic relations
    "CONNECTED TO": "WIĄŻE SIĘ Z",
    "SAME AS": "RÓWNY",
    "COVERS": "PRZYKRYWA",
    "COVERED BY": "PRZYKRYTY PRZEZ",
    "FILLS": "WYPEŁNIA",
    "FILLED BY": "WYPEŁNIONY PRZEZ",
    "CUTS": "PRZECINA",
    "CUTTED BY": "PRZECIĘTY PRZEZ",
    "ABUTS": "OPIERA SIĘ O",
    "SUPPORT": "JEST OPARTY PRZEZ",
    "SEQUENCE STRATIGRAPHIC": "SEKWENCJA STRATYGRAFICZNA",
    "BACK TO": "PÓŹNIEJSZA OD",
    "EARLIER TO": "WCZEŚNIEJSZA OD",
    # interpretation, dating
    "NOTE": "OBSERWACJE",
    "INTERPRETATION": "INTERPRETACJA",
    "DATING ELEMENTS": "ELEMENTY DATUJĄCE",
    "DATING": "DATOWANIE",
    "PERIOD OR PHASE": "OKRES LUB FAZA",
    "Starting period: ": "Okres początkowy: ",
    "Starting phase: ": "Faza początkowa: ",
    "Final Period: ": "Okres końcowy: ",
    "Final phase: ": "Faza końcowa: ",
    "ACTIVITIES": "DZIAŁANIA",
    "ARTEFACT QUANTITY": "ILOŚĆ ZABYTKÓW",
    "SAMPLE": "PRÓBKI",
    "FLOTTATION": "FLOTACJA",
    "SIEVING": "PRZESIEWANIE",
    # responsibility
    "STRATIGRAPHIC RELIABILITY": "WIARYGODNOŚĆ STRATYGRAFICZNA",
    "SCIENTIFIC HEAD OF INVESTIGATIONS": "KIEROWNIK NAUKOWY BADAŃ",
    "FIELD DIRECTOR": "OSOBA ODPOWIEDZIALNA ZA WYPEŁNIENIE W TERENIE",
    "RESPONSIBLE FOR REVISION": "OSOBA ODPOWIEDZIALNA ZA OPRACOWANIE",
    "DATE FIELDWORK": "DATA POMIARU",
    "PROCESSING DATE": "DATA OPRACOWANIA",
    # masonry (JSM)
    "TYPE OF MASONRY": "TYP MURU",
    "CONSTRUCTION TECHNIQUE": "TECHNIKA BUDOWY",
    "CROSS-SECTION": "PRZEKRÓJ MURU",
    "MODULE": "MODUŁ",
    "ANALYSED SURFACE": "ANALIZOWANA POWIERZCHNIA",
    "ARTEFACT SOURCE": "POCHODZENIE MATERIAŁÓW",
    "PRIMARY USE": "PIERWOTNE UŻYCIE",
    "REUSE": "WTÓRNE UŻYCIE",
    "ORIENTATION": "ORIENTACJA",
    "LATERIZI": "CEGŁA",
    "MATERIALS": "MATERIAŁY",
    "PROCESSING": "OBRÓBKA",
    "SHAPE": "KSZTAŁT",
    "MIXTURE": "MASA",
    "INSTALLATION": "SPOSÓB UŁOŻENIA",
    "LITHICS ELEMENTS": "KAMIEŃ",
    "CUT": "CIĘCIE",
    "TYPE": "RODZAJ",
    "INERTI": "WYPEŁNIACZE",
    "THICKNESS": "GRUBOŚĆ",
    "REFINEMENT": "WYKOŃCZENIE",
    "LEGANTE": "SPOIWO",
    "LEGANTE NOTE": "UWAGI DO SPOIWA",
    "MATERIALS NOTE": "UWAGI DO MATERIAŁÓW",
    "MALTA SAMPLE": "PRÓBKI ZAPRAWY",
    "LATERIZI SAMPLE": "PRÓBKI CEGŁY",
    "LITHICHS SAMLE": "PRÓBKI KAMIENIA",
}
# Arabic labels (15 Dec 2026; the Arabic sheet printed the English ones).
# Relation names follow RELATIONSHIPS['ar'] of pyarchinit_i18n_stratigraphic,
# the other words the Arabic UI (ar_LB.ts, tabs/US_USM.py). Drawn only when
# arabic_ready(): shaped, right to left, in DejaVu Sans (pdf_arabic).
_SU_SHEET_AR = {
    # header
    "RESPONSIBLE INSTITUTION": "الجهة المسؤولة",
    "SUPERINTENDENCE RESPONSIBLE FOR PROTECTION": "الهيئة المختصة بحماية الآثار",
    "NUMBER/SU CODE": "رقم/رمز الوحدة الطبقية",
    "NUMBER/IDENTIFICATION CODE OF THE STRATIGRAPHIC ASSAY/BUILDING/STRUCTURE/FUNERARY DEPOSITION OF REFERENCE":
        # two lines: a wrapped Arabic run would put its end on the first line
        "رقم/رمز تعريف المجس الطبقي/المبنى/<br/>المنشأة/الدفن المرجعي",
    "LOCATION": "الموقع",
    "AREA/BUILDING/STRUCTURE": "المنطقة/المبنى/المنشأة",
    "TEST PIT": "المجس",
    "PLACE": "الغرفة",
    "PLACE POSITION": "الموضع",
    "SECTOR": "القطاع",
    "SQUARE": "المربع",
    "ELEVATION": "المناسيب",
    "min: ": "الأدنى: ",
    "max: ": "الأقصى: ",
    "NAT.": "طبيعي",
    "ART.": "اصطناعي",
    # documentation
    "MAPS": "المساقط",
    "SECTION": "المقاطع",
    "ELEVATION (drawing)": "الواجهات",
    "PHOTO": "الصور",
    "Yes": "نعم",
    "ARTEFACT TABLE REFERENCES": "مراجع جداول اللقى",
    # definition
    "DEFINITION AND POSITION": "التعريف والموضع",
    "Stratigraphic definition: ": "التعريف الطبقي: ",
    "Interpretative definition: ": "التعريف التفسيري: ",
    "DISTINCTION CRITERIA": "معايير التمييز",
    "FORMING MODE": "طريقة التكون",
    "COMPONENTS": "المكونات",
    "ORGANIC": "عضوية",
    "INORGANICS": "غير عضوية",
    "CONSISTENCY": "التماسك",
    "COLOR": "اللون",
    "MEASURES": "القياسات",
    "Len. ": "الطول ",
    "Width ": "العرض ",
    "Thick. ": "السماكة ",
    "Elev. ": "الارتفاع ",
    "STATE OF PRESERVATION": "حالة الحفظ",
    "PRESERVATION STATE": "حالة الحفظ",
    "DESCRIPTION": "الوصف",
    # stratigraphic relations
    "CONNECTED TO": "يرتبط ب",
    "SAME AS": "مساوي ل",
    "COVERS": "يغطي",
    "COVERED BY": "مغطى من",
    "FILLS": "يملأ",
    "FILLED BY": "ممتلئ من",
    "CUTS": "يقطع",
    "CUTTED BY": "مقطوع من",
    "ABUTS": "يستند إلى",
    "SUPPORT": "يستند عليه",
    "SEQUENCE STRATIGRAPHIC": "التسلسل الطبقي",
    "BACK TO": "لاحق لـ",
    "EARLIER TO": "سابق لـ",
    # interpretation, dating
    "NOTE": "ملاحظات",
    "INTERPRETATION": "التفسير",
    "DATING ELEMENTS": "عناصر التأريخ",
    "DATING": "التأريخ",
    "PERIOD OR PHASE": "الفترة أو المرحلة",
    "Starting period: ": "الفترة الأولى: ",
    "Starting phase: ": "المرحلة الأولى: ",
    "Final Period: ": "الفترة النهائية: ",
    "Final phase: ": "المرحلة النهائية: ",
    "ACTIVITIES": "الأنشطة",
    "ARTEFACT QUANTITY": "كمية اللقى",
    "SAMPLE": "العينات",
    "FLOTTATION": "التعويم",
    "SIEVING": "الغربلة",
    # responsibility
    "STRATIGRAPHIC RELIABILITY": "الموثوقية الطبقية",
    "SCIENTIFIC HEAD OF INVESTIGATIONS": "المسؤول العلمي عن الأبحاث",
    "FIELD DIRECTOR": "المسؤول عن التسجيل الميداني",
    "RESPONSIBLE FOR REVISION": "المسؤول عن المراجعة",
    "DATE FIELDWORK": "تاريخ الرفع الميداني",
    "PROCESSING DATE": "تاريخ المراجعة",
    # masonry (WSU)
    "TYPE OF MASONRY": "نوع البناء",
    "CONSTRUCTION TECHNIQUE": "تقنية البناء",
    "CROSS-SECTION": "مقطع الجدار",
    "MODULE": "الوحدة القياسية",
    "ANALYSED SURFACE": "السطح المدروس",
    "ARTEFACT SOURCE": "مصدر المواد",
    "PRIMARY USE": "الاستخدام الأصلي",
    "REUSE": "إعادة الاستخدام",
    "ORIENTATION": "الاتجاه",
    "LATERIZI": "الآجر",
    "MATERIALS": "المواد",
    "PROCESSING": "المعالجة",
    "SHAPE": "الشكل",
    "MIXTURE": "العجينة",
    "INSTALLATION": "طريقة الوضع",
    "LITHICS ELEMENTS": "الحجارة",
    "CUT": "القطع",
    "TYPE": "النوع",
    "INERTI": "الركام",
    "THICKNESS": "السماكة",
    "REFINEMENT": "التشطيب",
    "LEGANTE": "المادة الرابطة",
    "LEGANTE NOTE": "ملاحظات المادة الرابطة",
    "MATERIALS NOTE": "ملاحظات المواد",
    "MALTA SAMPLE": "عينات الملاط",
    "LATERIZI SAMPLE": "عينات الآجر",
    "LITHICHS SAMLE": "عينات الحجارة",
}
# French, Spanish, Catalan, Romanian, Portuguese and Greek labels (15 Dec
# 2026; these six languages printed the English sheet). One row per English
# key: (fr, es, ca, ro, pt, el). Unit codes are those of UNIT_TYPE_ABBREV
# (US, UE, UE, US, UE, ΣΜ), relation names those of RELATIONSHIPS in
# pyarchinit_i18n_stratigraphic, in capitals (Greek capitals without accents);
# the other words follow the UI (.ts files, tab LANG dicts, tutorials).
# Drawn in Cambria, which has ș ț ă â î ã õ ç and Greek.
_SIX_LANGS = ('fr', 'es', 'ca', 'ro', 'pt', 'el')
_SU_SHEET_SIX = {
    # header
    "RESPONSIBLE INSTITUTION": (
        "ORGANISME RESPONSABLE", "ENTIDAD RESPONSABLE", "ENTITAT RESPONSABLE",
        "INSTITUȚIA RESPONSABILĂ", "ENTIDADE RESPONSÁVEL", "ΥΠΕΥΘΥΝΟΣ ΦΟΡΕΑΣ"),
    "SUPERINTENDENCE RESPONSIBLE FOR PROTECTION": (
        "SERVICE COMPÉTENT POUR LA PROTECTION DU PATRIMOINE", "ORGANISMO COMPETENTE EN LA TUTELA DEL PATRIMONIO",
        "ORGANISME COMPETENT EN LA PROTECCIÓ DEL PATRIMONI", "AUTORITATEA COMPETENTĂ PENTRU PROTECȚIA PATRIMONIULUI",
        "ENTIDADE COMPETENTE PELA SALVAGUARDA DO PATRIMÓNIO", "ΑΡΜΟΔΙΑ ΕΦΟΡΕΙΑ ΑΡΧΑΙΟΤΗΤΩΝ"),
    "NUMBER/SU CODE": (
        "NUMÉRO/CODE US", "NÚMERO/CÓDIGO UE", "NÚMERO/CODI UE", "NUMĂR/COD US", "NÚMERO/CÓDIGO UE",
        "ΑΡΙΘΜΟΣ/ΚΩΔΙΚΟΣ ΣΜ"),
    "NUMBER/IDENTIFICATION CODE OF THE STRATIGRAPHIC ASSAY/BUILDING/STRUCTURE/FUNERARY DEPOSITION OF REFERENCE": (
        "NUMÉRO/CODE D’IDENTIFICATION DU SONDAGE STRATIGRAPHIQUE/ÉDIFICE/STRUCTURE/DÉPÔT FUNÉRAIRE DE RÉFÉRENCE",
        "NÚMERO/CÓDIGO DE IDENTIFICACIÓN DEL SONDEO ESTRATIGRÁFICO/EDIFICIO/ESTRUCTURA/DEPOSICIÓN FUNERARIA "
        "DE REFERENCIA",
        "NÚMERO/CODI D’IDENTIFICACIÓ DEL SONDEIG ESTRATIGRÀFIC/EDIFICI/ESTRUCTURA/DEPOSICIÓ FUNERÀRIA DE REFERÈNCIA",
        "NUMĂR/COD DE IDENTIFICARE AL SONDAJULUI STRATIGRAFIC/CLĂDIRII/STRUCTURII/DEPUNERII FUNERARE DE REFERINȚĂ",
        "NÚMERO/CÓDIGO DE IDENTIFICAÇÃO DA SONDAGEM ESTRATIGRÁFICA/EDIFÍCIO/ESTRUTURA/DEPOSIÇÃO FUNERÁRIA "
        "DE REFERÊNCIA",
        "ΑΡΙΘΜΟΣ/ΚΩΔΙΚΟΣ ΤΑΥΤΟΠΟΙΗΣΗΣ ΤΗΣ ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΗΣ ΤΟΜΗΣ/ΚΤΙΡΙΟΥ/ΚΑΤΑΣΚΕΥΗΣ/ΤΑΦΗΣ ΑΝΑΦΟΡΑΣ"),
    "LOCATION": ("SITE", "SITIO", "JACIMENT", "SIT", "SÍTIO", "ΘΕΣΗ"),
    "AREA/BUILDING/STRUCTURE": (
        "ZONE/ÉDIFICE/STRUCTURE", "ÁREA/EDIFICIO/ESTRUCTURA", "ÀREA/EDIFICI/ESTRUCTURA", "ZONĂ/CLĂDIRE/STRUCTURĂ",
        "ÁREA/EDIFÍCIO/ESTRUTURA", "ΠΕΡΙΟΧΗ/ΚΤΙΡΙΟ/ΚΑΤΑΣΚΕΥΗ"),
    "TEST PIT": ("SONDAGE", "SONDEO", "SONDEIG", "SONDAJ", "SONDAGEM", "ΤΟΜΗ"),
    "PLACE": ("PIÈCE", "ESTANCIA", "ESTANÇA", "ÎNCĂPERE", "COMPARTIMENTO", "ΧΩΡΟΣ"),
    "PLACE POSITION": ("POSITION", "POSICIÓN", "POSICIÓ", "POZIȚIE", "POSIÇÃO", "ΤΟΠΟΘΕΤΗΣΗ"),
    "SECTOR": ("SECTEUR", "SECTOR", "SECTOR", "SECTOR", "SETOR", "ΤΟΜΕΑΣ"),
    "SQUARE": ("CARRÉ", "CUADRÍCULA", "QUADRAT", "CAROU", "QUADRÍCULA", "ΤΕΤΡΑΓΩΝΟ"),
    "ELEVATION": ("ALTITUDES", "COTAS", "COTES", "COTE", "COTAS", "ΥΨΟΜΕΤΡΑ"),
    "min: ": ("min : ", "mín.: ", "mín.: ", "min.: ", "mín.: ", "ελάχ.: "),
    "max: ": ("max : ", "máx.: ", "màx.: ", "max.: ", "máx.: ", "μέγ.: "),
    "NAT.": ("NAT.", "NAT.", "NAT.", "NAT.", "NAT.", "ΦΥΣ."),
    "ART.": ("ART.", "ART.", "ART.", "ART.", "ART.", "ΤΕΧΝ."),
    # documentation
    "MAPS": ("PLANS", "PLANTAS", "PLANTES", "PLANURI", "PLANTAS", "ΚΑΤΟΨΗ"),  # «ΚΑΤΟΨΕΙΣ» is wider than the cell
    "SECTION": ("COUPES", "SECCIONES", "SECCIONS", "SECȚIUNI", "CORTES", "ΤΟΜΕΣ"),
    "ELEVATION (drawing)": ("ÉLÉVATIONS", "ALZADOS", "ALÇATS", "ELEVAȚII", "ALÇADOS", "ΟΨΕΙΣ"),
    "PHOTO": ("PHOTOS", "FOTOS", "FOTOS", "FOTOGRAFII", "FOTOGRAFIAS", "ΦΩΤΟΓΡΑΦΙΕΣ"),
    "Yes": ("Oui", "Sí", "Sí", "Da", "Sim", "Ναι"),
    "ARTEFACT TABLE REFERENCES": (
        "RÉFÉRENCES AUX TABLEAUX DU MOBILIER", "REFERENCIAS A LAS TABLAS DE MATERIALES",
        "REFERÈNCIES A LES TAULES DE MATERIALS", "REFERINȚE LA TABELELE DE MATERIALE",
        "REFERÊNCIAS ÀS TABELAS DE MATERIAIS", "ΠΑΡΑΠΟΜΠΕΣ ΣΤΟΥΣ ΠΙΝΑΚΕΣ ΕΥΡΗΜΑΤΩΝ"),
    # definition
    "DEFINITION AND POSITION": (
        "DÉFINITION ET POSITION", "DEFINICIÓN Y POSICIÓN", "DEFINICIÓ I POSICIÓ", "DEFINIȚIE ȘI POZIȚIE",
        "DEFINIÇÃO E POSIÇÃO", "ΟΡΙΣΜΟΣ ΚΑΙ ΘΕΣΗ"),
    "Stratigraphic definition: ": (
        "Définition stratigraphique : ", "Definición estratigráfica: ", "Definició estratigràfica: ",
        "Definiție stratigrafică: ", "Definição estratigráfica: ", "Στρωματογραφικός ορισμός: "),
    "Interpretative definition: ": (
        "Définition interprétative : ", "Definición interpretativa: ", "Definició interpretativa: ",
        "Definiție interpretativă: ", "Definição interpretativa: ", "Ερμηνευτικός ορισμός: "),
    "DISTINCTION CRITERIA": (
        "CRITÈRES DE DISTINCTION", "CRITERIOS DE DISTINCIÓN", "CRITERIS DE DISTINCIÓ", "CRITERII DE DISTINCȚIE",
        "CRITÉRIOS DE DISTINÇÃO", "ΚΡΙΤΗΡΙΑ ΔΙΑΚΡΙΣΗΣ"),
    "FORMING MODE": (
        "MODE DE FORMATION", "MODO DE FORMACIÓN", "MODE DE FORMACIÓ", "MOD DE FORMARE", "MODO DE FORMAÇÃO",
        "ΤΡΟΠΟΣ ΣΧΗΜΑΤΙΣΜΟΥ"),
    "COMPONENTS": ("COMPOSANTS", "COMPONENTES", "COMPONENTS", "COMPONENTE", "COMPONENTES", "ΣΥΣΤΑΤΙΚΑ"),
    "ORGANIC": ("ORGANIQUES", "ORGÁNICOS", "ORGÀNICS", "ORGANICE", "ORGÂNICOS", "ΟΡΓΑΝΙΚΑ"),
    "INORGANICS": ("INORGANIQUES", "INORGÁNICOS", "INORGÀNICS", "ANORGANICE", "INORGÂNICOS", "ΑΝΟΡΓΑΝΑ"),
    "CONSISTENCY": ("CONSISTANCE", "CONSISTENCIA", "CONSISTÈNCIA", "CONSISTENȚĂ", "CONSISTÊNCIA", "ΣΥΝΟΧΗ"),
    "COLOR": ("COULEUR", "COLOR", "COLOR", "CULOARE", "COR", "ΧΡΩΜΑ"),
    "MEASURES": ("DIMENSIONS", "MEDIDAS", "MESURES", "DIMENSIUNI", "DIMENSÕES", "ΔΙΑΣΤΑΣΕΙΣ"),
    "Len. ": ("Long. ", "Long. ", "Long. ", "Lung. ", "Comp. ", "Μήκ. "),
    "Width ": ("Larg. ", "Anch. ", "Ampl. ", "Lăț. ", "Larg. ", "Πλάτ. "),
    "Thick. ": ("Épais. ", "Esp. ", "Gruix ", "Gros. ", "Esp. ", "Πάχ. "),
    "Elev. ": ("Haut. ", "Alt. ", "Alç. ", "Înălț. ", "Alt. ", "Ύψ. "),
    "STATE OF PRESERVATION": (
        "ÉTAT DE CONSERVATION", "ESTADO DE CONSERVACIÓN", "ESTAT DE CONSERVACIÓ", "STARE DE CONSERVARE",
        "ESTADO DE CONSERVAÇÃO", "ΚΑΤΑΣΤΑΣΗ ΔΙΑΤΗΡΗΣΗΣ"),
    "PRESERVATION STATE": (
        "ÉTAT DE CONSERVATION", "ESTADO DE CONSERVACIÓN", "ESTAT DE CONSERVACIÓ", "STARE DE CONSERVARE",
        "ESTADO DE CONSERVAÇÃO", "ΚΑΤΑΣΤΑΣΗ ΔΙΑΤΗΡΗΣΗΣ"),
    "DESCRIPTION": ("DESCRIPTION", "DESCRIPCIÓN", "DESCRIPCIÓ", "DESCRIERE", "DESCRIÇÃO", "ΠΕΡΙΓΡΑΦΗ"),
    # stratigraphic relations (RELATIONSHIPS[lang] 1, 0, 2…9 in capitals)
    "CONNECTED TO": ("SE LIE À", "SE LIGA A", "ES LLIGA A", "SE LEAGĂ DE", "LIGA-SE A", "ΣΥΝΔΕΕΤΑΙ ΜΕ"),
    "SAME AS": ("ÉGAL À", "IGUAL A", "IGUAL A", "EGAL CU", "IGUAL A", "ΙΣΟ ΜΕ"),
    "COVERS": ("COUVRE", "CUBRE", "COBREIX", "ACOPERĂ", "COBRE", "ΚΑΛΥΠΤΕΙ"),
    "COVERED BY": ("COUVERT PAR", "CUBIERTO POR", "COBERT PER", "ACOPERIT DE", "COBERTO POR", "ΚΑΛΥΠΤΕΤΑΙ ΑΠΟ"),
    "FILLS": ("REMPLIT", "RELLENA", "OMPLE", "UMPLE", "PREENCHE", "ΓΕΜΙΖΕΙ"),
    "FILLED BY": ("REMPLI PAR", "RELLENADO POR", "OMPLERT PER", "UMPLUT DE", "PREENCHIDO POR", "ΓΕΜΙΖΕΤΑΙ ΑΠΟ"),
    "CUTS": ("COUPE", "CORTA", "TALLA", "TAIE", "CORTA", "ΤΕΜΝΕΙ"),
    "CUTTED BY": ("COUPÉ PAR", "CORTADO POR", "TALLAT PER", "TĂIAT DE", "CORTADO POR", "ΤΕΜΝΕΤΑΙ ΑΠΟ"),
    "ABUTS": ("S’APPUIE SUR", "SE APOYA EN", "ES RECOLZA EN", "SE SPRIJINĂ PE", "APOIA-SE EM", "ΕΦΑΠΤΕΤΑΙ"),
    "SUPPORT": ("LUI S’APPUIE", "SE LE APOYA", "SE LI RECOLZA", "I SE SPRIJINĂ", "APOIADO POR", "ΥΠΟΣΤΗΡΙΖΕΙ"),
    "SEQUENCE STRATIGRAPHIC": (
        "SÉQUENCE STRATIGRAPHIQUE", "SECUENCIA ESTRATIGRÁFICA", "SEQÜÈNCIA ESTRATIGRÀFICA", "SECVENȚA STRATIGRAFICĂ",
        "SEQUÊNCIA ESTRATIGRÁFICA", "ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΗ ΑΚΟΛΟΥΘΙΑ"),
    "BACK TO": ("POSTÉRIEURE À", "POSTERIOR A", "POSTERIOR A", "POSTERIOARĂ FAȚĂ DE", "POSTERIOR A",
                "ΜΕΤΑΓΕΝΕΣΤΕΡΗ ΑΠΟ"),
    "EARLIER TO": ("ANTÉRIEURE À", "ANTERIOR A", "ANTERIOR A", "ANTERIOARĂ FAȚĂ DE", "ANTERIOR A",
                   "ΠΡΟΓΕΝΕΣΤΕΡΗ ΑΠΟ"),
    # interpretation, dating
    "NOTE": ("OBSERVATIONS", "OBSERVACIONES", "OBSERVACIONS", "OBSERVAȚII", "OBSERVAÇÕES", "ΠΑΡΑΤΗΡΗΣΕΙΣ"),
    "INTERPRETATION": ("INTERPRÉTATION", "INTERPRETACIÓN", "INTERPRETACIÓ", "INTERPRETARE", "INTERPRETAÇÃO",
                       "ΕΡΜΗΝΕΙΑ"),
    "DATING ELEMENTS": (
        "ÉLÉMENTS DE DATATION", "ELEMENTOS DE DATACIÓN", "ELEMENTS DE DATACIÓ", "ELEMENTE DE DATARE",
        "ELEMENTOS DE DATAÇÃO", "ΣΤΟΙΧΕΙΑ ΧΡΟΝΟΛΟΓΗΣΗΣ"),
    "DATING": ("DATATION", "DATACIÓN", "DATACIÓ", "DATARE", "DATAÇÃO", "ΧΡΟΝΟΛΟΓΗΣΗ"),
    "PERIOD OR PHASE": ("PÉRIODE OU PHASE", "PERIODO O FASE", "PERÍODE O FASE", "PERIOADĂ SAU FAZĂ",
                        "PERÍODO OU FASE", "ΠΕΡΙΟΔΟΣ Ή ΦΑΣΗ"),
    "Starting period: ": ("Période initiale : ", "Periodo inicial: ", "Període inicial: ", "Perioada inițială: ",
                          "Período inicial: ", "Αρχική περίοδος: "),
    "Starting phase: ": ("Phase initiale : ", "Fase inicial: ", "Fase inicial: ", "Faza inițială: ",
                         "Fase inicial: ", "Αρχική φάση: "),
    "Final Period: ": ("Période finale : ", "Periodo final: ", "Període final: ", "Perioada finală: ",
                       "Período final: ", "Τελική περίοδος: "),
    "Final phase: ": ("Phase finale : ", "Fase final: ", "Fase final: ", "Faza finală: ", "Fase final: ",
                      "Τελική φάση: "),
    "ACTIVITIES": ("ACTIVITÉ", "ACTIVIDAD", "ACTIVITAT", "ACTIVITATE", "ATIVIDADE", "ΔΡΑΣΤΗΡΙΟΤΗΤΑ"),
    "ARTEFACT QUANTITY": ("QUANTITÉ DE MOBILIER", "CANTIDAD DE MATERIALES", "QUANTITAT DE MATERIALS",
                          "CANTITATE DE MATERIALE", "QUANTIDADE DE MATERIAIS", "ΠΟΣΟΤΗΤΑ ΕΥΡΗΜΑΤΩΝ"),
    "SAMPLE": ("ÉCHANTILLONS", "MUESTRAS", "MOSTRES", "PROBE", "AMOSTRAS", "ΔΕΙΓΜΑΤΑ"),
    "FLOTTATION": ("FLOTTATION", "FLOTACIÓN", "FLOTACIÓ", "FLOTAȚIE", "FLUTUAÇÃO", "ΕΠΙΠΛΕΥΣΗ"),
    "SIEVING": ("TAMISAGE", "TAMIZADO", "TAMISATGE", "CERNERE", "CRIVAGEM", "ΚΟΣΚΙΝΙΣΜΑ"),
    # responsibility
    "STRATIGRAPHIC RELIABILITY": (
        "FIABILITÉ STRATIGRAPHIQUE", "FIABILIDAD ESTRATIGRÁFICA", "FIABILITAT ESTRATIGRÀFICA",
        "FIABILITATE STRATIGRAFICĂ", "FIABILIDADE ESTRATIGRÁFICA", "ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΗ ΑΞΙΟΠΙΣΤΙΑ"),
    "SCIENTIFIC HEAD OF INVESTIGATIONS": (
        "RESPONSABLE SCIENTIFIQUE DES RECHERCHES", "DIRECTOR CIENTÍFICO DE LA INVESTIGACIÓN",
        "DIRECTOR CIENTÍFIC DE LA RECERCA", "RESPONSABIL ȘTIINȚIFIC AL CERCETĂRILOR",
        "RESPONSÁVEL CIENTÍFICO DOS TRABALHOS", "ΕΠΙΣΤΗΜΟΝΙΚΟΣ ΥΠΕΥΘΥΝΟΣ ΕΡΕΥΝΑΣ"),
    "FIELD DIRECTOR": (
        "RESPONSABLE DE L’ENREGISTREMENT SUR LE TERRAIN", "RESPONSABLE DEL REGISTRO DE CAMPO",
        "RESPONSABLE DEL REGISTRE DE CAMP", "RESPONSABIL DE ÎNREGISTRAREA PE TEREN",
        "RESPONSÁVEL PELO REGISTO DE CAMPO", "ΥΠΕΥΘΥΝΟΣ ΚΑΤΑΓΡΑΦΗΣ ΣΤΟ ΠΕΔΙΟ"),
    "RESPONSIBLE FOR REVISION": (
        "RESPONSABLE DE LA RÉVISION", "RESPONSABLE DE LA REELABORACIÓN", "RESPONSABLE DE LA REELABORACIÓ",
        "RESPONSABIL DE REVIZUIRE", "RESPONSÁVEL PELA REVISÃO", "ΥΠΕΥΘΥΝΟΣ ΑΝΑΘΕΩΡΗΣΗΣ"),
    "DATE FIELDWORK": ("DATE DU RELEVÉ", "FECHA DEL REGISTRO", "DATA DEL REGISTRE", "DATA ÎNREGISTRĂRII",
                       "DATA DO REGISTO", "ΗΜΕΡΟΜΗΝΙΑ ΚΑΤΑΓΡΑΦΗΣ"),
    "PROCESSING DATE": ("DATE DE RÉÉLABORATION", "FECHA DE REELABORACIÓN", "DATA DE REELABORACIÓ",
                        "DATA REVIZUIRII", "DATA DE REVISÃO", "ΗΜΕΡΟΜΗΝΙΑ ΑΝΑΘΕΩΡΗΣΗΣ"),
    # masonry (USM, UEM, USZ, ΤΣΜ)
    "TYPE OF MASONRY": ("TYPE DE MAÇONNERIE", "TIPO DE FÁBRICA", "TIPUS DE FÀBRICA", "TIP DE ZIDĂRIE",
                        "TIPO DE ALVENARIA", "ΤΥΠΟΣ ΤΟΙΧΟΠΟΙΙΑΣ"),
    "CONSTRUCTION TECHNIQUE": ("TECHNIQUE DE CONSTRUCTION", "TÉCNICA CONSTRUCTIVA", "TÈCNICA CONSTRUCTIVA",
                               "TEHNICĂ DE CONSTRUCȚIE", "TÉCNICA CONSTRUTIVA", "ΚΑΤΑΣΚΕΥΑΣΤΙΚΗ ΤΕΧΝΙΚΗ"),
    "CROSS-SECTION": ("SECTION DU MUR", "SECCIÓN MURARIA", "SECCIÓ MURÀRIA", "SECȚIUNEA ZIDULUI", "SECÇÃO DO MURO",
                      "ΤΟΜΗ ΤΟΙΧΟΥ"),
    "MODULE": ("MODULE", "MÓDULO", "MÒDUL", "MODUL", "MÓDULO", "ΔΟΜΙΚΟ ΜΕΤΡΟ"),
    "ANALYSED SURFACE": ("SURFACE ANALYSÉE", "SUPERFICIE ANALIZADA", "SUPERFÍCIE ANALITZADA", "SUPRAFAȚĂ ANALIZATĂ",
                         "SUPERFÍCIE ANALISADA", "ΕΞΕΤΑΖΟΜΕΝΗ ΕΠΙΦΑΝΕΙΑ"),
    "ARTEFACT SOURCE": ("PROVENANCE DES MATÉRIAUX", "PROCEDENCIA DE LOS MATERIALES", "PROCEDÈNCIA DELS MATERIALS",
                        "PROVENIENȚA MATERIALELOR", "PROVENIÊNCIA DOS MATERIAIS", "ΠΡΟΕΛΕΥΣΗ ΥΛΙΚΩΝ"),
    "PRIMARY USE": ("USAGE PRIMAIRE", "USO PRIMARIO", "ÚS PRIMARI", "UTILIZARE PRIMARĂ", "USO PRIMÁRIO",
                    "ΑΡΧΙΚΗ ΧΡΗΣΗ"),
    "REUSE": ("REMPLOI", "REUTILIZACIÓN", "REUTILITZACIÓ", "REUTILIZARE", "REUTILIZAÇÃO", "ΕΠΑΝΑΧΡΗΣΗ"),
    "ORIENTATION": ("ORIENTATION", "ORIENTACIÓN", "ORIENTACIÓ", "ORIENTARE", "ORIENTAÇÃO", "ΠΡΟΣΑΝΑΤΟΛΙΣΜΟΣ"),
    "LATERIZI": ("TERRES CUITES", "LADRILLOS", "MAONS", "CĂRĂMIZI", "TIJOLOS", "ΠΛΙΝΘΟΙ"),
    "MATERIALS": ("MATÉRIAUX", "MATERIALES", "MATERIALS", "MATERIALE", "MATERIAIS", "ΥΛΙΚΑ"),
    "PROCESSING": ("FAÇONNAGE", "ELABORACIÓN", "ELABORACIÓ", "PRELUCRARE", "FABRICO", "ΚΑΤΕΡΓΑΣΙΑ"),
    "SHAPE": ("FORME", "FORMA", "FORMA", "FORMĂ", "FORMA", "ΣΧΗΜΑ"),
    "MIXTURE": ("PÂTE", "PASTA", "PASTA", "PASTĂ", "PASTA", "ΠΗΛΟΣ"),
    "INSTALLATION": ("MISE EN ŒUVRE", "PUESTA EN OBRA", "POSADA EN OBRA", "PUNERE ÎN OPERĂ", "ASSENTAMENTO",
                     "ΤΡΟΠΟΣ ΤΟΠΟΘΕΤΗΣΗΣ"),
    "LITHICS ELEMENTS": ("ÉLÉMENTS LITHIQUES", "ELEMENTOS LÍTICOS", "ELEMENTS LÍTICS", "ELEMENTE LITICE",
                         "ELEMENTOS LÍTICOS", "ΛΙΘΙΝΑ ΣΤΟΙΧΕΙΑ"),
    "CUT": ("TAILLE", "TALLA", "TALLA", "CIOPLIRE", "TALHE", "ΛΑΞΕΥΣΗ"),
    "TYPE": ("TYPE", "TIPO", "TIPUS", "TIP", "TIPO", "ΤΥΠΟΣ"),
    "INERTI": ("AGRÉGATS", "ÁRIDOS", "ÀRIDS", "AGREGATE", "AGREGADOS", "ΑΔΡΑΝΗ"),
    "THICKNESS": ("ÉPAISSEUR", "ESPESOR", "GRUIX", "GROSIME", "ESPESSURA", "ΠΑΧΟΣ"),
    "REFINEMENT": ("FINITION", "ACABADO", "ACABAT", "FINISAJ", "ACABAMENTO", "ΤΕΛΙΚΗ ΕΠΕΞΕΡΓΑΣΙΑ"),
    "LEGANTE": ("LIANT", "AGLUTINANTE", "AGLUTINANT", "LIANT", "LIGANTE", "ΣΥΝΔΕΤΙΚΟ ΥΛΙΚΟ"),
    "LEGANTE NOTE": ("NOTES SUR LE LIANT", "NOTAS SOBRE EL AGLUTINANTE", "NOTES SOBRE L’AGLUTINANT",
                     "NOTE DESPRE LIANT", "NOTAS SOBRE O LIGANTE", "ΣΗΜΕΙΩΣΕΙΣ ΓΙΑ ΤΟ ΣΥΝΔΕΤΙΚΟ ΥΛΙΚΟ"),
    "MATERIALS NOTE": ("NOTES SUR LES MATÉRIAUX", "NOTAS SOBRE LOS MATERIALES", "NOTES SOBRE ELS MATERIALS",
                       "NOTE DESPRE MATERIALE", "NOTAS SOBRE OS MATERIAIS", "ΣΗΜΕΙΩΣΕΙΣ ΓΙΑ ΤΑ ΥΛΙΚΑ"),
    "MALTA SAMPLE": ("ÉCHANTILLONS DE MORTIER", "MUESTRAS DE MORTERO", "MOSTRES DE MORTER", "PROBE DE MORTAR",
                     "AMOSTRAS DE ARGAMASSA", "ΔΕΙΓΜΑΤΑ ΚΟΝΙΑΜΑΤΟΣ"),
    "LATERIZI SAMPLE": ("ÉCHANTILLONS DE TERRE CUITE", "MUESTRAS DE LADRILLO", "MOSTRES DE MAÓ",
                        "PROBE DE CĂRĂMIDĂ", "AMOSTRAS DE TIJOLO", "ΔΕΙΓΜΑΤΑ ΠΛΙΝΘΩΝ"),
    "LITHICHS SAMLE": ("ÉCHANTILLONS DE PIERRE", "MUESTRAS DE PIEDRA", "MOSTRES DE PEDRA", "PROBE DE PIATRĂ",
                       "AMOSTRAS DE PEDRA", "ΔΕΙΓΜΑΤΑ ΛΙΘΩΝ"),
}
#: 'en' prints the keys themselves (two keys differ from what they print).
_SU_SHEET_LABELS = {
    'en': dict({k: k for k in _SU_SHEET_PL}, **{"ELEVATION (drawing)": "ELEVATION"}),
    'pl': _SU_SHEET_PL,
    'ar': _SU_SHEET_AR,
}
_SU_SHEET_LABELS.update({lang: {key: row[i] for key, row in _SU_SHEET_SIX.items()}
                         for i, lang in enumerate(_SIX_LANGS)})
#: the sheet's relation keys in the order of _RAPPORTI_ATTRS
_RAPPORTI_SHEET_KEYS = ('CONNECTED TO', 'SAME AS', 'COVERS', 'COVERED BY', 'FILLS', 'FILLED BY',
                        'CUTS', 'CUTTED BY', 'ABUTS', 'SUPPORT')
for _lang in _SIX_LANGS:
    _RAPPORTI_I18N[_lang]['labels'] = tuple(_SU_SHEET_LABELS[_lang][k] for k in _RAPPORTI_SHEET_KEYS)
del _lang


def _is_ar(lang):
    """True for Arabic when it can really be drawn (libraries + font);
    without them Arabic gets the English labels, as before 15 Dec 2026."""
    return str(lang or '')[:2].lower() == 'ar' and arabic_ready()


def _label_lang(lang):
    """Two-letter key of the label tables; 'ar' falls back to 'en'."""
    lang = str(lang or 'en')[:2].lower()
    return 'en' if lang == 'ar' and not arabic_ready() else lang


def _su_sheet_labels(lang):
    return _SU_SHEET_LABELS.get(_label_lang(lang), _SU_SHEET_LABELS['en'])


def _paragraph_maker(arabic):
    """``Paragraph`` itself, or for Arabic a Paragraph whose markup is put
    in visual order (``ar_markup``) with the style's Arabic copy (font with
    Arabic letters; left/justified text becomes right-aligned)."""
    if not arabic:
        return Paragraph
    styles = {}

    def make(markup, style):
        s = styles.get(id(style))
        if s is None:
            s = styles[id(style)] = ar_style(style, align_right=style.alignment in (0, 4))
        return Paragraph(ar_markup(markup), s)
    return make


def _ar_cell(label, value, style, width):
    """Arabic list cell «<b>label</b><br/>value»: label (bold) and value
    are broken into lines of the column's text *width* before they are put
    in visual order, so a two-word label or a long value reads top to
    bottom. ``None``/'None' → empty value."""
    value = '' if value is None or str(value) == 'None' else value
    size = style.fontSize
    return Paragraph('<b>%s</b><br/>%s' % (ar_text(label, width=width, size=size, font=AR_FONT_BOLD),
                                           ar_text(value, width=width, size=size)), style)


def _ar_long_cell(label_markup, value, style, width):
    """An Arabic label + long free-text value: the value is broken into
    lines of *width* first (``ar_text``) so it reads top to bottom."""
    s = ar_style(style, align_right=True)
    return Paragraph(ar_markup(label_markup) + '<br/>' + ar_text(value, width=width, size=s.fontSize), s)


class _RotatedLabel(Flowable):
    """A label drawn bottom to top, for the narrow vertical cells of the
    Arabic sheet (letters one per line, as the Latin sheets do, would not
    join)."""

    def __init__(self, text, font=AR_FONT, size=7):
        Flowable.__init__(self)
        from .pdf_arabic import ar_string
        self.text = ar_string(text)
        self.font, self.size = font, size

    def wrap(self, available_width, available_height):
        self._aw = available_width
        return available_width, pdfmetrics.stringWidth(self.text, self.font, self.size) + 2

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFont(self.font, self.size)
        c.translate(self._aw / 2.0 + self.size / 3.0, 1)
        c.rotate(90)
        c.drawString(0, 0, self.text)
        c.restoreState()


def _vertical(text):
    """'AB CD' → 'A<br/>B<br/><br/>C<br/>D' (one letter per line, a blank
    line between words) for the narrow vertical label cells."""
    return '<br/>'.join('' if c == ' ' else c for c in text)


#: Masonry unit codes of the 11 languages (USM, WSU, MSE, UEM, USZ, ΤΣΜ, JSM).
#: Every other unit type (US, SU, SE, UE, JS, ΣΜ, USVs, DOC…) gets the
#: stratigraphic layout. Before (14 Dec 2026) each layout was drawn only for
#: its own two codes, so an English user with Italian 'US' records, or any
#: USVs/DOC record, got a page with the logo and no sheet.
_MASONRY_UNIT_TYPES = frozenset(('USM', 'WSU', 'MSE', 'UEM', 'USZ', '\u03a4\u03a3\u039c', 'JSM',
                                 '\u03a4\u039a\u0395'))  # ΤΚΕ: earlier Greek label, still accepted


def _is_masonry(unit_type):
    return str(unit_type).strip() in _MASONRY_UNIT_TYPES


def _esc(value):
    """A record value as Paragraph text: ``None`` → '', ``< > &`` escaped.

    ReportLab reads Paragraph text as markup, so «strato <limo> & sabbia»
    lost its «<limo>» and an unbalanced «a<b» made the whole PDF fail
    (15 Dec 2026). Our own ``<b>…</b><br/>`` labels stay outside."""
    return '' if value is None else escape(str(value), quote=False)


def _parse_rapporti(value):
    """A list column (relations, documentation…) as a list; 'None', '' or
    broken text → []."""
    if not value or str(value).strip() in ('None', '[]', ''):
        return []
    try:
        parsed = _ast.literal_eval(str(value))
    except (ValueError, SyntaxError):
        return []
    return parsed if isinstance(parsed, (list, tuple)) else []


#: every list column of the record (documentazione, inclusi, campioni…):
#: a NULL column arrives as 'None' and used to crash the sheet.
_parse_list = _parse_rapporti


def _rapporti_i18n(lang):
    return _RAPPORTI_I18N.get(_label_lang(lang), _RAPPORTI_I18N['en'])


def _split_rapporti_targets(value):
    """``'2, 5, 9'`` → ``['2', '5', '9']`` (the join used by ``unzip_rapporti_stratigrafici``)."""
    return [t for t in str(value or '').split(', ') if t.strip()]


def _cap_rapporti(obj, limit, more_fmt):
    """Cap every relation string on *obj* to *limit* targets.

    The untouched lists are stored in ``obj._rapporti_full`` on the first
    call, so calling twice is harmless. Returns ``{attr: [all targets]}``
    for the relation types that exceeded the cap (also kept as
    ``obj.rapporti_overflow`` for the annex).
    """
    full = getattr(obj, '_rapporti_full', None)
    if full is None:
        full = {attr: _split_rapporti_targets(getattr(obj, attr, ''))
                for attr in _RAPPORTI_ATTRS}
        obj._rapporti_full = full
    overflow = {}
    for attr, targets in full.items():
        if len(targets) > limit:
            overflow[attr] = targets
            setattr(obj, attr, ', '.join(targets[:limit]) + ' '
                    + more_fmt.format(n=len(targets) - limit))
    obj.rapporti_overflow = overflow
    return overflow


class NumberedCanvas_USsheet(canvas.Canvas):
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
        self.drawRightString(200 * mm, 8 * mm,
                             page_label(self._pageNumber, page_count, lang))  # scheda us verticale 200mm x 20 mm


class NumberedCanvas_USindex(canvas.Canvas):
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


class single_US_pdf_sheet(object):
    # rapporti stratigrafici
    si_lega_a = ''
    uguale_a = ''
    copre = ''
    coperto_da = ''
    riempie = ''
    riempito_da = ''
    taglia = ''
    tagliato_da = ''
    si_appoggia_a = ''
    gli_si_appoggia = ''

    documentazione_print = ''

    piante_iccd = ""   #sistema per campi scheda iccd italia
    sezioni_iccd = ""  #sistema per campi scheda iccd italia
    prospetti_iccd = ""  #sistema per campi scheda iccd italia
    foto_iccd = ""  #sistema per campi scheda iccd italia

    #Aggiunta campi USM
    inclusi_print = ''

    inclusi__usm_print = ''

    @staticmethod
    def escape_html(text):
        """Escape HTML characters in text for safe use in Paragraphs."""
        if text is None:
            return ""
        return escape(str(text), quote=False)

    def __init__(self, data):
        self.sito = data[0]
        self.area = data[1]
        self.us = data[2]
        self.d_stratigrafica = data[3]
        self.d_interpretativa = data[4]
        self.descrizione = data[5]
        self.interpretazione = data[6]
        self.periodo_iniziale = data[7]
        self.fase_iniziale = data[8]
        self.periodo_finale = data[9]
        self.fase_finale = data[10]
        self.scavato = data[11]
        self.attivita = data[12]
        self.anno_scavo = data[13]
        self.metodo_di_scavo = data[14]
        self.inclusi = data[15]
        self.campioni = data[16]
        self.rapporti = data[17]
        self.data_schedatura = data[18]
        self.schedatore = data[19]
        self.formazione = data[20]
        self.stato_di_conservazione = data[21]
        self.colore = data[22]
        self.consistenza = data[23]
        self.struttura = data[24]
        self.quota_min = data[25]
        self.quota_max = data[26]
        self.piante = data[27]
        self.documentazione = data[28]
        #campi USM
        self.unita_tipo = data[29]
        self.settore = data[30]
        self.quad_par = data[31]
        self.ambient = data[32]
        self.saggio = data[33]
        self.elem_datanti = data[34]
        self.funz_statica = data[35]
        self.lavorazione = data[36]
        self.spess_giunti = data[37]
        self.letti_posa = data[38]
        self.alt_mod = data[39]
        self.un_ed_riass = data[40]
        self.reimp = data[41]
        self.posa_opera = data[42]
        self.quota_min_usm = data[43]
        self.quota_max_usm = data[44]
        self.cons_legante = data[45]
        self.col_legante = data[46]
        self.aggreg_legante = data[47]
        self.con_text_mat = data[48]
        self.col_materiale = data[49]
        self.inclusi_materiali_usm = data[50]
        #campi aggiunti per Archeo 3.0 e allineamento ICCD
        self.n_catalogo_generale =  data[51]
        self.n_catalogo_interno =  data[52]
        self.n_catalogo_internazionale =  data[53]
        self.soprintendenza =  data[54]
        self.quota_relativa =  data[55]
        self.quota_abs =  data[56]
        self.ref_tm =  data[57]
        self.ref_ra =  data[58]
        self.ref_n =  data[59]
        self.posizione =  data[60]
        self.criteri_distinzione =  data[61]
        self.modo_formazione =  data[62]
        self.componenti_organici =  data[63]
        self.componenti_inorganici =  data[64]
        self.lunghezza_max =  data[65]
        self.altezza_max =  data[66]
        self.altezza_min =  data[67]
        self.profondita_max =  data[68]
        self.profondita_min =  data[69]
        self.larghezza_media =  data[70]
        self.quota_max_abs =  data[71]
        self.quota_max_rel =  data[72]
        self.quota_min_abs =  data[73]
        self.quota_min_rel =  data[74]
        self.osservazioni =  data[75]
        self.datazione =  data[76]
        self.flottazione =  data[77]
        self.setacciatura =  data[78]
        self.affidabilita =  data[79]
        self.direttore_us =  data[80]
        self.responsabile_us =  data[81]
        self.cod_ente_schedatore =  data[82]
        self.data_rilevazione =  data[83]
        self.data_rielaborazione =  data[84]
        self.lunghezza_usm =  data[85]
        self.altezza_usm = data[86]
        self.spessore_usm = data[87]
        self.tecnica_muraria_usm = data[88]
        self.modulo_usm = data[89]
        self.campioni_malta_usm = data[90]
        # Nella scheda US le due caselle stanno sotto le etichette scambiate
        # (dal 2018): sotto «Campioni pietra» c'è la colonna
        # campioni_mattone_usm, sotto «Campioni mattone» campioni_pietra_usm.
        # Chi compila scrive quello che dice l'etichetta, quindi il dato vero
        # è quello dell'etichetta: il PDF stampa così, i dati non si toccano
        # (decisione del 2026-12-21, compatibile con le versioni vecchie).
        self.campioni_mattone_usm = data[92]   # colonna campioni_pietra_usm
        self.campioni_pietra_usm = data[91]    # colonna campioni_mattone_usm
        self.provenienza_materiali_usm = data[93]
        self.criteri_distinzione_usm = data[94]
        self.uso_primario_usm = data[95]
        self.tipologia_opera= data[96]
        self.sezione_muraria= data[97]
        self.superficie_analizzata= data[98]
        self.orientamento= data[99]
        self.materiali_lat= data[100]
        self.lavorazione_lat= data[101]
        self.consistenza_lat= data[102]
        self.forma_lat= data[103]
        self.colore_lat= data[104]
        self.impasto_lat= data[105]
        self.forma_p= data[106]
        self.colore_p= data[107]
        self.taglio_p= data[108]
        self.posa_opera_p= data[109]
        self.inerti_usm= data[110]
        self.tipo_legante_usm= data[111]
        self.rifinitura_usm= data[112]
        self.materiale_p= data[113]
        self.consistenza_p= data[114]
    def unzip_componenti(self):
        org = _parse_list(self.componenti_organici)
        inorg = _parse_list(self.componenti_inorganici)
        organici = ''
        inorganici = ''
        if len(org)>0:
            for item in org:
                organici += ""+str(item)[2:len(str(item))-2]+", " #trasforma item da ['Stringa'] a Stringa
            organici = organici[0:len(organici)-2] #tolgo la virgola in più

        if len(inorg) > 0:
            for item in inorg:
                inorganici += "" + str(item)[2:len(str(item)) - 2] + ", "  # trasforma item da ['Stringa'] a Stringa
            inorganici = inorganici[0:len(inorganici) - 2]  # tolgo la virgola in più

         #   if len(org) > 1:
         #       i=1
         #       while i < len(org):
         #           organici += ", "+org[i]
         #           i=i+1

        return organici, inorganici

    def unzip_rapporti_stratigrafici(self):
        from .pyarchinit_i18n_stratigraphic import (
            CONNECTED_GROUP, SAME_AS_GROUP, COVERS_GROUP, COVERED_BY_GROUP,
            FILLS_GROUP, FILLED_BY_GROUP, CUTS_GROUP, CUT_BY_GROUP,
            ABUTS_GROUP, SUPPORTS_GROUP,
        )
        rapporti = _parse_rapporti(self.rapporti)
        _GROUP_MAP = [
            (CONNECTED_GROUP, 'si_lega_a'),
            (SAME_AS_GROUP, 'uguale_a'),
            (COVERS_GROUP, 'copre'),
            (COVERED_BY_GROUP, 'coperto_da'),
            (FILLS_GROUP, 'riempie'),
            (FILLED_BY_GROUP, 'riempito_da'),
            (CUTS_GROUP, 'taglia'),
            (CUT_BY_GROUP, 'tagliato_da'),
            (ABUTS_GROUP, 'si_appoggia_a'),
            (SUPPORTS_GROUP, 'gli_si_appoggia'),
        ]
        # Build a lowercase lookup for case-insensitive matching
        _lower_map = {}
        for group, attr in _GROUP_MAP:
            for term in group:
                _lower_map[term.lower()] = (group, attr)
        for rapporto in rapporti:
            if isinstance(rapporto, (list, tuple)) and len(rapporto) >= 2:
                term = rapporto[0]
                val = str(rapporto[1])
                entry = _lower_map.get(term.lower() if term else '')
                if entry:
                    _, attr = entry
                    cur = getattr(self, attr)
                    if cur == '':
                        setattr(self, attr, val)
                    else:
                        setattr(self, attr, cur + ', ' + val)

    def unzip_rapporti_stratigrafici_de(self):
        """Delegate to unified unzip_rapporti_stratigrafici (handles all languages)."""
        self.unzip_rapporti_stratigrafici()

    def unzip_rapporti_stratigrafici_en(self):
        """Delegate to unified unzip_rapporti_stratigrafici (handles all languages)."""
        self.unzip_rapporti_stratigrafici()

    def cap_rapporti_for_sheet(self, lang='it', limit=MAX_INLINE_RAPPORTI):
        """Cap the inline relation strings so the ICCD relation block
        always fits on one page (see the module notes on the 2026-08 fix).
        Must run after ``unzip_rapporti_stratigrafici``."""
        return _cap_rapporti(self, limit, _rapporti_i18n(lang)['more'])

    def create_rapporti_annex(self, lang='it', per_row=ANNEX_TARGETS_PER_ROW):
        """Flowables listing in full every relation type that was capped
        inline by :meth:`cap_rapporti_for_sheet`; ``[]`` when nothing was.

        One Table row per *per_row* targets, so ReportLab can split the
        annex across pages (``splitByRow``) whatever the record size.
        """
        overflow = getattr(self, 'rapporti_overflow', None) or {}
        if not overflow:
            return []
        i18n = _rapporti_i18n(lang)
        arabic = _is_ar(lang)
        P = _paragraph_maker(arabic)
        sty = ParagraphStyle('rapporti_annex', fontName='Cambria',
                             fontSize=7, leading=9)
        sty_title = ParagraphStyle('rapporti_annex_title', parent=sty,
                                   fontSize=8, leading=10)
        labels = dict(zip(_RAPPORTI_ATTRS, i18n['labels']))
        rows = []
        for attr in _RAPPORTI_ATTRS:
            targets = overflow.get(attr)
            if not targets:
                continue
            for k in range(0, len(targets), per_row):
                label = labels[attr] if k == 0 else '%s %s' % (labels[attr], i18n['cont'])
                rows.append([
                    P('<b>%s</b>' % self.escape_html(label), sty),
                    P(self.escape_html(', '.join(targets[k:k + per_row])), sty),
                ])
        col_widths = (110, 405)
        if arabic:                          # right to left: the label column on the right
            rows = [row[::-1] for row in rows]
            col_widths = col_widths[::-1]
        table = Table(rows, colWidths=col_widths, style=[
            ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ])
        title = P('<b>%s</b>' % self.escape_html(
            i18n['title'].format(us=self.us)), sty_title)
        return [Spacer(0, 10), title, Spacer(0, 4), table]

    def unzip_documentazione(self):  #nuova gestione documentazione per ICCD TEST PUSH

        if self.documentazione == '':
            pass
        else:
            self.documentazione_list = _parse_list(self.documentazione)

            for string_doc in self.documentazione_list:

                if len((string_doc)) == 1:

                    if string_doc[0] == 'ICCD-Piante':
                        self.piante_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Prospetti':
                        self.prospetti_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Sezioni':
                        self.sezioni_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Foto':
                        self.foto_iccd = 'Si'


                if len((string_doc)) == 2 and string_doc[1] == '':

                    if string_doc[0] == 'ICCD-Piante':
                        self.piante_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Prospetti':
                        self.prospetti_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Sezioni':
                        self.sezioni_iccd = 'Si'
                    if string_doc[0] == 'ICCD-Foto':
                        self.foto_iccd = 'Si'

                if len((string_doc)) == 2:
                    #esportazione piante ICCD - Se inserito solo il valore ICCD-Piante il sistema inserisce Si
                    if string_doc[0] == 'ICCD-Piante':
                        if string_doc[1] != '':
                            if self.piante_iccd == '':
                                self.piante_iccd = str(string_doc[1])
                            else:
                                self.piante_iccd += ", " + str(string_doc[1])

                    #esportazione prospetti ICCD - Se inserito solo il valore ICCD-Prospetti il sistema inserisce Si
                    if string_doc[0] == 'ICCD-Prospetti':
                        if string_doc[1] != '':
                            if self.prospetti_iccd == '':
                                self.prospetti_iccd = str(string_doc[1])
                            else:
                                self.prospetti_iccd += ", " + str(string_doc[1])


                    #esportazione sezioni ICCD - Se inserito solo il valore ICCD-Sezioni il sistema inserisce Si
                    if string_doc[0] == 'ICCD-Sezioni':
                        if string_doc[1] != '':
                            if self.sezioni_iccd == '':
                                self.sezioni_iccd = str(string_doc[1])
                            else:
                                self.sezioni_iccd += ", " + str(string_doc[1])

                    #esportazione foto ICCD - Se inserito solo il valore ICCD-Foto il sistema inserisce Si
                    if string_doc[0] == 'ICCD-Foto':
                        if string_doc[1] != '':
                            if self.foto_iccd == '':
                                self.foto_iccd = str(string_doc[1])
                            else:
                                self.foto_iccd += ", " + str(string_doc[1])

    
    def unzip_documentazione_en(self, yes='Yes'):  #nuova gestione documentazione per ICCD TEST PUSH
        """Maps/Sections/Elevations/Photo of the documentation list; a type
        without a reference prints *yes* ('Tak' on the Polish sheet)."""

        if self.documentazione == '':
            pass
        else:
            self.documentazione_list = _parse_list(self.documentazione)

            for string_doc in self.documentazione_list:

                if len((string_doc)) == 1:

                    if string_doc[0] == 'Maps':
                        self.piante_iccd = yes
                    if string_doc[0] == 'Elevations':
                        self.prospetti_iccd = yes
                    if string_doc[0] == 'Sections':
                        self.sezioni_iccd = yes
                    if string_doc[0] == 'Photo':
                        self.foto_iccd = yes


                if len((string_doc)) == 2 and string_doc[1] == '':

                    if string_doc[0] == 'Maps':
                        self.piante_iccd = yes
                    if string_doc[0] == 'Elevations':
                        self.prospetti_iccd = yes
                    if string_doc[0] == 'Sections':
                        self.sezioni_iccd = yes
                    if string_doc[0] == 'Photo':
                        self.foto_iccd = yes

                if len((string_doc)) == 2:
                    #esportazione piante ICCD - Se inserito solo il valore ICCD-Piante il sistema inserisce Si
                    if string_doc[0] == 'Maps':
                        if string_doc[1] != '':
                            if self.piante_iccd == '':
                                self.piante_iccd = str(string_doc[1])
                            else:
                                self.piante_iccd += ", " + str(string_doc[1])

                    #esportazione prospetti ICCD - Se inserito solo il valore ICCD-Prospetti il sistema inserisce Si
                    if string_doc[0] == 'Elevations':
                        if string_doc[1] != '':
                            if self.prospetti_iccd == '':
                                self.prospetti_iccd = str(string_doc[1])
                            else:
                                self.prospetti_iccd += ", " + str(string_doc[1])


                    #esportazione sezioni ICCD - Se inserito solo il valore ICCD-Sezioni il sistema inserisce Si
                    if string_doc[0] == 'Sections':
                        if string_doc[1] != '':
                            if self.sezioni_iccd == '':
                                self.sezioni_iccd = str(string_doc[1])
                            else:
                                self.sezioni_iccd += ", " + str(string_doc[1])

                    #esportazione foto ICCD - Se inserito solo il valore ICCD-Foto il sistema inserisce Si
                    if string_doc[0] == 'Photo':
                        if string_doc[1] != '':
                            if self.foto_iccd == '':
                                self.foto_iccd = str(string_doc[1])
                            else:
                                self.foto_iccd += ", " + str(string_doc[1])
    
    
    
    def unzip_documentazione_de(self):  #nuova gestione documentazione per ICCD TEST PUSH

        if self.documentazione == '':
            pass
        else:
            self.documentazione_list = _parse_list(self.documentazione)

            for string_doc in self.documentazione_list:

                if len((string_doc)) == 1:

                    if string_doc[0] == 'Pflanzen':
                        self.piante_iccd = 'Ja'
                    if string_doc[0] == 'Prospekte':
                        self.prospetti_iccd = 'Ja'
                    if string_doc[0] == 'Sektionen':
                        self.sezioni_iccd = 'Ja'
                    if string_doc[0] == 'Foto':
                        self.foto_iccd = 'Ja'


                if len((string_doc)) == 2 and string_doc[1] == '':

                    if string_doc[0] == 'Pflanzen':
                        self.piante_iccd = 'Ja'
                    if string_doc[0] == 'Prospekte':
                        self.prospetti_iccd = 'Ja'
                    if string_doc[0] == 'Sektionen':
                        self.sezioni_iccd = 'Ja'
                    if string_doc[0] == 'Foto':
                        self.foto_iccd = 'Ja'

                if len((string_doc)) == 2:
                    #esportazione piante ICCD - Se inserito solo il valore ICCD-Piante il sistema inserisce Si
                    if string_doc[0] == 'Pflanzen':
                        if string_doc[1] != '':
                            if self.piante_iccd == '':
                                self.piante_iccd = str(string_doc[1])
                            else:
                                self.piante_iccd += ", " + str(string_doc[1])

                    #esportazione prospetti ICCD - Se inserito solo il valore ICCD-Prospetti il sistema inserisce Si
                    if string_doc[0] == 'Prospekte':
                        if string_doc[1] != '':
                            if self.prospetti_iccd == '':
                                self.prospetti_iccd = str(string_doc[1])
                            else:
                                self.prospetti_iccd += ", " + str(string_doc[1])


                    #esportazione sezioni ICCD - Se inserito solo il valore ICCD-Sezioni il sistema inserisce Si
                    if string_doc[0] == 'Sektionen':
                        if string_doc[1] != '':
                            if self.sezioni_iccd == '':
                                self.sezioni_iccd = str(string_doc[1])
                            else:
                                self.sezioni_iccd += ", " + str(string_doc[1])

                    #esportazione foto ICCD - Se inserito solo il valore ICCD-Foto il sistema inserisce Si
                    if string_doc[0] == 'Foto':
                        if string_doc[1] != '':
                            if self.foto_iccd == '':
                                self.foto_iccd = str(string_doc[1])
                            else:
                                self.foto_iccd += ", " + str(string_doc[1])
    
    
    #Aggiunta campi USM
    #Aggiunta campi USM
    def unzip_inclusi(self):
        if self.inclusi == '':
            pass
        else:
            self.inclusi_print = ""
            for string_inclusi in (_parse_list(self.inclusi)):
                if len(string_inclusi) == 2:
                    self.inclusi_print += str(string_inclusi[0]) + ": " + str(string_inclusi[1]) + "<br/>"
                if len(string_inclusi) == 1:
                    self.inclusi_print += str(string_inclusi[0]) + "<br/>"

    def unzip_inclusi_usm(self):
        if self.inclusi_usm == '':
            pass
        else:
            self.inclusi_usm_print = ""
            for string_inclusi_usm in (_parse_list(self.inclusi_materiali_usm)):
                if len(string_inclusi_usm) == 2:
                    self.inclusi_usm_print += str(string_inclusi_usm[0]) + ": " + str(string_inclusi_usm[1]) + "<br/>"
                if len(string_inclusi_usm) == 1:
                    self.inclusi_usm_print += str(string_inclusi_usm[0]) + "<br/>"

    
    def unzip_inerti_usm(self):
       
        inorg = _parse_list(self.aggreg_legante)
        
        inorganici = ''
        

        if len(inorg) > 0:
            for item in inorg:
                inorganici += "" + str(item)[2:len(str(item)) - 2] + ", "  # trasforma item da ['Stringa'] a Stringa
            inorganici = inorganici[0:len(inorganici) - 2]  # tolgo la virgola in più

         #   if len(org) > 1:
         #       i=1
         #       while i < len(org):
         #           organici += ", "+org[i]
         #           i=i+1

        return inorganici
    
    
    def unzip_colore_usm(self):
        inorg = _parse_list(self.col_legante)
        
        inorganici = ''
        

        if len(inorg) > 0:
            for item in inorg:
                inorganici += "" + str(item)[2:len(str(item)) - 2] + ", "  # trasforma item da ['Stringa'] a Stringa
            inorganici = inorganici[0:len(inorganici) - 2]  # tolgo la virgola in più

         #   if len(org) > 1:
         #       i=1
         #       while i < len(org):
         #           organici += ", "+org[i]
         #           i=i+1

        return inorganici
    
    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def create_sheet_archeo3_usm_fields_2(self): #scheda us in stile ICCD Italiano
        self.unzip_rapporti_stratigrafici()
        self.cap_rapporti_for_sheet('it')
        self.unzip_documentazione()
        self.unzip_colore_usm()
        self.unzip_inerti_usm()
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        styNormal.alignment = 0  # LEFT

        styleSheet = getSampleStyleSheet()
        styNormal2 = styleSheet['Normal']
        styNormal2.spaceBefore = 20
        styNormal2.spaceAfter = 20
        styNormal2.fontSize = 7
        styNormal2.fontName='Cambria'
        styNormal2.alignment = 0  # LEFT
        
        
        styleSheet = getSampleStyleSheet()
        styL = styleSheet['Normal']
        styL.spaceBefore = 20
        styL.spaceAfter = 20
        styL.fontSize = 2
        styL.fontName='Cambria'
        styL.alignment = 1
        
        
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 7
        styDescrizione.fontName='Cambria'
        styDescrizione.alignment = 4  # Justified

        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.fontName='Cambria'
        styUnitaTipo.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti. rowHeights=0.5
        styTitoloComponenti.fontSize = 7
        styTitoloComponenti.fontName='Cambria'
        styTitoloComponenti.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styVerticale = styleSheet['Normal']
        styVerticale.spaceBefore = 10
        styVerticale.spaceAfter = 20
        styVerticale.fontSize = 7
        styVerticale.fontName='Cambria'
        styVerticale.alignment = 1  # CENTER
        styVerticale.leading=8

        #format labels

        #0-1 row Unita tipo, logo, n. catalogo generale, n. catalogo internazionale
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        logo.drawHeight = 2 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2 * inch
        logo.hAlign = 'CENTER'
        lst = []
        lst2=[]
        lst.append(logo)
        if not _is_masonry(self.unita_tipo):
            unita_tipo = Paragraph(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = Paragraph("<b>ENTE RESPONSABILE</b><br/>" + self.escape_html(self.cod_ente_schedatore), styNormal2)
            #label_catalogo_internazionale = Paragraph("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = Paragraph(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = Paragraph(str(self.n_catalogo_internazionale), styNormal)
            sop =  Paragraph("<b>SOPRINTENDENZA MIBACT COMPETENTE PER TUTELA</b><br/>" + self.escape_html(str(self.soprintendenza)), styNormal2)
            #2-3 row

            sito = Paragraph("<b>LOCALITÀ</b><br/>" + self.escape_html(str(self.sito)), styNormal)
            #anno_di_scavo = Paragraph("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = Paragraph("<b>AREA/EDIFICIO/STRUTTURA</b><br/>" + self.escape_html(str(self.area)) + '/' + self.escape_html(str(self.struttura)), styNormal)
            
            else:
                area = Paragraph("<b>AREA/EDIFICIO/STRUTTURA</b><br/>" + self.escape_html(str(self.area)), styNormal)
            
            saggio = Paragraph("<b>SAGGIO</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = Paragraph("<b>AMBIENTE</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = Paragraph("<b>POS. NELL'AMBIENTE</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = Paragraph("<b>SETTORE/I</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = Paragraph("<b>QUADRATO/I</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = Paragraph("<b>QUOTE</b><br/>min: " + self.escape_html(self.quota_min) + "<br/>max: " + self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = Paragraph("<b>NUMERO/CODICE IDENTIFICATIVO DELL’UNITÀ STRATIGRAFICA</b><br/>"+ self.escape_html(self.us), styNormal2)
            label_sas = Paragraph("<b>NUMERO/CODICE IDENTIFICATIVO DEL SAGGIO STRATIGRAFICO/DELL’EDIFICIO/DELLA STRUTTURA/DELLA DEPOSIZIONE FUNERARIA DI RIFERIMENTO</b><br/>", styNormal2)
            
            if self.formazione and 'naturale' in self.formazione.lower():
                label_NAT = Paragraph("<i>NAT.</i><br/>X", styNormal)
                label_ART = Paragraph("<i>ART.</i>", styNormal)
            elif self.formazione:
                label_NAT = Paragraph("<i>NAT.</i>", styNormal)
                label_ART = Paragraph("<i>ART.</i><br/>X", styNormal)
            else:
                label_NAT = Paragraph("<i>NAT.</i>", styNormal)
                label_ART = Paragraph("<i>ART.</i>", styNormal)


            piante = Paragraph("<b>PIANTE</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = Paragraph("<b>SEZIONI</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = Paragraph("<b>PROSPETTI</b><br/>" + self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = Paragraph("<b>FOTOGRAFIE</b><br/>" + self.escape_html(self.foto_iccd), styNormal)            #manca valore

            tabelle_materiali = Paragraph("<b>RIFERIMENTI TABELLE MATERIALI<br/><br/>RA</b>:" + self.escape_html(self.ref_ra), styNormal)  #manca valore

            #5 row

            d_stratigrafica = Paragraph("<b>DEFINIZIONE E POSIZIONE</b><br/>Definizione stratigrafica: " + self.escape_html(self.d_stratigrafica) + "<br/>Definizione interpretativa: " + self.escape_html(self.d_interpretativa), styNormal)

            #6 row

            criteri_distinzione = Paragraph("<b>CRITERI DI DISTINZIONE</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            modo_formazione = Paragraph("<b>MODO FORMAZIONE</b><br/>" + self.escape_html(self.modo_formazione), styNormal)

            #8-9 row


            organici, inorganici= self.unzip_componenti()
            inclusi = ''
            for i in (_parse_list(self.inclusi)):
                if inclusi == '':
                    try:
                        inclusi += str(i[0])
                    except:
                        pass
                else:
                    try:
                        inclusi += ', ' + str(i[0])
                    except:
                        pass

            label_componenti = Paragraph("<b>COMPONENTI<br/></b>",styVerticale)

            label_inorganici = Paragraph("<i>INORGANICI</i>",styTitoloComponenti) #inorganici
            label_organici = Paragraph("<i>ORGANICI</i>", styTitoloComponenti) #organici
            #label_artificiali = Paragraph("<i>INORGANICI</i>", styTitoloComponenti) #inclusi

            comp_organici = Paragraph(self.escape_html(organici), styNormal) #organici
            comp_inorganici = Paragraph(self.escape_html(inorganici), styNormal)  #geologici
            #inclusi = Paragraph(inclusi, styNormal)  #artificiali

            #10 row

            consistenza = Paragraph("<b>CONSISTENZA</b><br/>" + self.escape_html(self.consistenza), styNormal)
            colore = Paragraph("<b>COLORE</b><br/>" + self.escape_html(self.colore), styNormal)
            #misure = ''                 # manca valore
            if bool(self.lunghezza_max) and bool(self.larghezza_media) and bool(self.altezza_max):
                misure = Paragraph("<b>MISURE</b><br/>" + 'Lun. ' + self.escape_html(self.lunghezza_max) + ' x ' + 'Larg. ' + self.escape_html(self.larghezza_media) + ' x ' + 'Sp. ' + self.escape_html(self.altezza_max) + 'm', styNormal)
            elif bool(self.lunghezza_max) and bool(self.larghezza_media) and not bool(self.altezza_max):
                misure = Paragraph("<b>MISURE</b><br/>" + 'Lun. ' + self.escape_html(self.lunghezza_max) + ' x ' + 'Larg. ' + self.escape_html(self.larghezza_media) + 'm', styNormal)
            
            else:
                misure = Paragraph("<b>MISURE</b><br/>", styNormal)
            #11 row

            stato_conservazione = Paragraph("<b>STATO DI CONSERVAZIONE</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)

            #12 row

            descrizione = Paragraph("<b>DESCRIZIONE</b><br/>" + self.escape_html(self.descrizione), styDescrizione)

            #13-22 row

            si_lega_a = Paragraph("<b>SI LEGA A</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = Paragraph("<b>UGUALE A</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = Paragraph("<b>COPRE</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = Paragraph("<b>COPERTO DA</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = Paragraph("<b>RIEMPIE</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = Paragraph("<b>RIEMPITO DA</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = Paragraph("<b>TAGLIA</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = Paragraph("<b>TAGLIATO DA</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = Paragraph("<b>SI APPOGGIA A</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = Paragraph("<b>GLI SI APPOGGIA</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = Paragraph("<b>S<br/>E<br/>Q<br/>U<br/>E<br/>N<br/>Z<br/>A<br/><br/>S<br/>T<br/>R<br/>A<br/>T<br/>I<br/>G<br/>R<br/>A<br/>F<br/>I<br/>C<br/>A</b>", styVerticale)

            posteriore_a = Paragraph("<b>POSTERIORE A</b><br/>" + self.escape_html(self.copre) + "<br/>" + self.escape_html(self.riempie) + "<br/>" + self.escape_html(self.taglia) + "<br/>" + self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = Paragraph("<b>ANTERIORE A</b><br/>" + self.escape_html(self.coperto_da) + "<br/>" + self.escape_html(self.riempito_da) + "<br/>" + self.escape_html(self.tagliato_da) + "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            #23 row

            osservazioni = Paragraph("<b>OSSERVAZIONI</b><br/>" + self.escape_html(self.osservazioni), styDescrizione)

            #24 row

            interpretazione = Paragraph("<b>INTERPRETAZIONE</b><br/>" + self.escape_html(self.interpretazione), styDescrizione)

            #25 row

            elementi_datanti = Paragraph("<b>ELEMENTI DATANTI</b><br/>" + self.escape_html(self.elem_datanti), styDescrizione)

            #26 row

            datazione_ipotesi = Paragraph("<b>DATAZIONE</b><br/>" + self.escape_html(str(self.datazione)), styNormal)
            periodo_o_fase = Paragraph("<b>PERIODO O FASE</b><br/>Periodo iniziale: " + self.escape_html(self.periodo_iniziale) + "<br/>Fase iniziale: " + self.escape_html(self.fase_iniziale) + "<br/>Periodo finale: " + self.escape_html(self.periodo_finale) + "<br/>Fase finale: " + self.escape_html(self.fase_finale), styNormal)

            #27 row

            dati_quantitativi = Paragraph("<b>DATI QUANTITATIVI DEI REPERTI</b><br/>" + self.escape_html(inclusi), styNormal)

            #28 row

            campioni_list = _parse_list(self.campioni)
            campioni = ''
            for i in (_parse_list(self.campioni)):
                if campioni == '':
                    try:
                        campioni += str(i[0])
                    except:
                        pass
                else:
                    try:
                        campioni += ', ' + str(i[0])
                    except:
                        pass
            campioni = Paragraph("<b>CAMPIONATURE</b><br/>" + self.escape_html(campioni), styNormal)
            flottazione = Paragraph("<b>FLOTTAZIONE</b><br/>" + self.escape_html(self.flottazione), styNormal)
            setacciatura = Paragraph("<b>SETACCIATURA</b><br/>" + self.escape_html(self.setacciatura), styNormal)

            #28 row

            affidabilita = Paragraph("<b>AFFIDABILITÀ STRATIGRAFICA</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = Paragraph("<b>RESPONSABILE SCIENTIFICO DELLE INDAGINI</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = Paragraph("<b>RESPONSABILE COMPILAZIONE SUL CAMPO</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = Paragraph("<b>RESPONSABILE RIELABORAZIONE</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = Paragraph("<b>DATA RILEVAMENTO SUL CAMPO</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = Paragraph("<b>DATA RIELABORAZIONE</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = Paragraph("<b>ATTIVITÀ</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  Paragraph("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema
            cell_schema = [
                
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '05' , '06', settore, '08', quadrato, '10', quote, '12', '13', label_NAT, '15', label_ART, '17'],
                [piante, '01', prospetti, '03', sezioni, '05', '06',foto, '08', '09', '10', tabelle_materiali, '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [modo_formazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [ label_organici, '01','02', '03', '04', '05', '06', '07', '08', label_inorganici, '10', '11','12' , '13', '14', '15', '16', '17'],
                [label_componenti, comp_organici, '02', '03', '04', '05', '06', '07', '08', comp_inorganici, '10', '11', '12', '13', '14', '15', '16', '17'],
                [consistenza, '01', '02', '03', '04', '05', colore, '07', '08', '09', '10', '11', misure, '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [dati_quantitativi, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni, '01', '02', '03', '04', '05', flottazione, '07', '08', '09', '10', '11', setacciatura, '13', '14', '15', '16', '17'],
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
               
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (13, 4)),  # definizione
                ('SPAN', (14, 4), (15, 4)),  # definizione
                ('SPAN', (16, 4), (17, 4)),  # definizione        
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (1, 5)),  # definizione
                ('SPAN', (2,5), (3, 5)),  # definizione
                ('SPAN', (4, 5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 6 row
                ('SPAN', (0, 6), (17, 6)),  # modo di formazione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),

                # 7 row
                ('SPAN', (0, 7), (17, 7)),  # label componenti
                ('VALIGN', (0, 7), (17, 7), 'TOP'),

                # 8 row
                ('SPAN', (0, 8), (17, 8)),  # consistenza
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 9-10 row
                
                ('SPAN', (0, 9), (8, 9)),  # consistenza
                ('SPAN', (9, 9), (17, 9)),  # consistenza
                ('SPAN', (0, 10), (0, 10)),  # consistenza
                ('SPAN', (1, 10), (8, 10)),  # consistenza
                ('SPAN', (9, 10), (17, 10)),  # consistenza
                ('VALIGN', (0, 9), (17, 10), 'TOP'),
                
                
                
                
                # 11 row
                ('SPAN', (0, 11), (5, 11)),  # stato di conservazione
                ('SPAN', (6, 11), (11, 11)),  # stato di conservazione
                ('SPAN', (12, 11), (17, 11)),  # stato di conservazione
                ('VALIGN', (0, 11), (17, 11), 'TOP'),

                # 12 row
                ('SPAN', (0, 12), (17, 12)),  # descrizione
                ('VALIGN', (0, 12), (17, 12), 'TOP'),

                # 13-22 row
                ('SPAN', (0, 13), (5, 14)),    # uguale a
                ('SPAN', (0, 15), (5, 16)),    # gli si appoggia
                ('SPAN', (0, 17), (5, 18)),    # coperto da
                ('SPAN', (0, 19), (5, 20)),    # tagliato da
                ('SPAN', (0, 21), (5, 22)),    # riempito da
                ('SPAN', (6, 13), (11, 14)),   # si lega a
                ('SPAN', (6, 15), (11, 16)),   # si appoggia a
                ('SPAN', (6, 17), (11, 18)),   # copre
                ('SPAN', (6, 19), (11, 20)),   # taglia
                ('SPAN', (6, 21), (11, 22)),   # riempie
                ('SPAN', (12, 13), (12, 22)),  # label sequenza stratigrafica
                ('SPAN', (13, 13), (17, 17)),  # posteriore a
                ('SPAN', (13, 18), (17, 22)),  # uguale a
                ('VALIGN', (0, 13), (17, 22), 'TOP'),

                # 23 row
                ('SPAN', (0, 23), (17, 23)),  # DESCRIZIONE
                ('VALIGN', (0, 23), (17, 23), 'TOP'),

                # 24 row
                ('SPAN', (0, 24), (17, 24)),  # OSSERVAZIONI
                ('VALIGN', (0, 24), (17, 24), 'TOP'),

                # 25 row

                ('SPAN', (0, 25), (17, 25)),  # INTERPRETAZIONI
                ('VALIGN', (0, 25), (17, 25), 'TOP'),

                #26 row

                ('SPAN', (0, 26), (5, 26)),  # datazione
                ('SPAN', (6, 26), (11, 26)),  # periodo o fase
                ('SPAN', (12, 26), (17, 26)),  # ATTIVITA
                ('VALIGN', (0, 26), (17, 26), 'TOP'),

                # #27 row

                ('SPAN', (0, 27), (17, 27)),  # elementi datanti
                ('VALIGN', (0, 27), (17, 27), 'TOP'),

                ('SPAN', (0, 28), (17, 28)),  # elementi datanti
                ('VALIGN', (0, 28), (17, 28), 'TOP'),
                
                #28 row
                ('SPAN', (0, 29), (5, 29)),  # campionature
                ('SPAN', (6, 29), (11, 29)),  # flottazione
                ('SPAN', (12, 29), (17, 29)),  # setacciatura
                ('VALIGN', (0, 29), (17, 29), 'TOP'),

                #29 row
                ('SPAN', (0, 30), (17, 30)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 30), (17, 30), 'TOP'),

                ('SPAN', (0, 31), (17, 31)),  # affidabilita stratigrafica
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                
                ('SPAN', (0, 32), (8, 32)),  # affidabilita stratigrafica
                ('SPAN', (9, 32), (17, 32)),  # affidabilita stratigrafica
                ('VALIGN', (0, 32), (17, 32), 'TOP'),
                
                ('SPAN', (0, 33), (8, 33)),  # affidabilita stratigrafica
                ('SPAN', (9, 33), (17, 33)),  # affidabilita stratigrafica
                ('VALIGN', (0, 33), (17, 33), 'TOP'),               
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None
            
            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
            lst.append(logo)
            
            return t
        else:
            unita_tipo = Paragraph(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = Paragraph("<b>ENTE RESPONSABILE</b><br/>" + self.escape_html(str(self.cod_ente_schedatore)), styNormal)
            #label_catalogo_internazionale = Paragraph("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = Paragraph(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = Paragraph(str(self.n_catalogo_internazionale), styNormal)
            sop =  Paragraph("<b>SOPRINTENDENZA MIBACT COMPETENTE PER TUTELA</b><br/>" + self.escape_html(str(self.soprintendenza)), styNormal)
            #2-3 row

            sito = Paragraph("<b>LOCALITÀ</b><br/>" + self.escape_html(str(self.sito)), styNormal)
            #anno_di_scavo = Paragraph("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = Paragraph("<b>AREA/EDIFICIO/STRUTTURA</b><br/>" + self.escape_html(str(self.area)) + '/' + self.escape_html(str(self.struttura)), styNormal)
            
            else:
                area = Paragraph("<b>AREA/EDIFICIO/STRUTTURA</b><br/>" + self.escape_html(str(self.area)), styNormal)
            
            saggio = Paragraph("<b>SAGGIO</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = Paragraph("<b>AMBIENTE</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = Paragraph("<b>POS. NELL'AMBIENTE</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = Paragraph("<b>SETTORE/I</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = Paragraph("<b>QUADRATO/I</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = Paragraph("<b>QUOTE</b><br/>min: " + self.escape_html(self.quota_min) + "<br/>max: " + self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = Paragraph("<b>NUMERO/CODICE IDENTIFICATIVO DELL’UNITÀ STRATIGRAFICA</b><br/>"+ self.escape_html(self.us), styNormal)
            label_sas = Paragraph("<b>NUMERO/CODICE IDENTIFICATIVO DEL SAGGIO STRATIGRAFICO/DELL’EDIFICIO/DELLA STRUTTURA/DELLA DEPOSIZIONE FUNERARIA DI RIFERIMENTO</b><br/>", styNormal)
            
           

            piante = Paragraph("<b>PIANTE</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = Paragraph("<b>SEZIONI</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = Paragraph("<b>PROSPETTI</b><br/>" + self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = Paragraph("<b>FOTOGRAFIE</b><br/>" + self.escape_html(self.foto_iccd), styNormal)            #manca valore

           

            t_muraria = Paragraph("<b>TIPOLOGIA DELL'OPERA</b><br/>" + self.escape_html(str(self.tipologia_opera)), styNormal)
            t_costruttiva = Paragraph("<b>TECNICA COSTRUTTIVA</b><br/>" + self.escape_html(str(self.tecnica_muraria_usm)), styNormal)
            sezione_muraria = Paragraph("<b>SEZIONE MURARIA</b><br/>" + self.escape_html(str(self.sezione_muraria)), styNormal)
            
            modulo = Paragraph("<b>MODULO</b><br/>" + self.escape_html(str(self.modulo_usm)), styNormal)
            
            
            if bool(self.lunghezza_usm) and bool(self.altezza_usm):
                misure = Paragraph("<b>MISURE</b><br/>" + 'Lun. ' + self.escape_html(self.lunghezza_usm) + ' x ' + 'Alt. ' + self.escape_html(self.altezza_usm) + 'm', styNormal)
            elif bool(self.lunghezza_usm) and  not bool(self.altezza_usm):
                misure = Paragraph("<b>MISURE</b><br/>" + 'Lun. ' + self.escape_html(self.lunghezza_usm) + 'm', styNormal)
            elif bool(self.altezza_usm) and  not bool(self.lunghezza_usm):
                misure = Paragraph("<b>MISURE</b><br/>" + 'Alt. ' + self.escape_html(self.altezza_usm) + 'm', styNormal)
            else:
                misure = Paragraph("<b>MISURE</b><br/>", styNormal)

            superficie_analizzata = Paragraph("<b>SUPERFICIE ANALIZZATA</b><br/>" + self.escape_html(str(self.superficie_analizzata)), styNormal)
            
            d_stratigrafica = Paragraph("<b>DEFINIZIONE E POSIZIONE</b><br/>" + self.escape_html(self.d_stratigrafica) + "<br/>" + self.escape_html(self.d_interpretativa), styNormal)
            

            #6 row

            criteri_distinzione = Paragraph("<b>CRITERI DI DISTINZIONE</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            provenienza_materiali = Paragraph("<b>PROVENIENZA MATERIALI</b><br/>" + self.escape_html(self.provenienza_materiali_usm), styNormal2)
            
            uso_primario = Paragraph("<b>USO PRIMARIO</b><br/>" + self.escape_html(self.uso_primario_usm), styNormal2)
            
            reimpiego = Paragraph("<b>REIMPIEGO</b><br/>" + self.escape_html(self.reimp), styNormal2)

            orientamento = Paragraph("<b>ORIENTAMENTO</b><br/>" + self.escape_html(self.orientamento), styNormal)
            
            #8-9 row
            stato_conservazione = Paragraph("<b>STATO DI CONSERVAZIONE</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)
            
            
           
            label_laterizi = Paragraph("<b>LATERIZI<br/></b>", styVerticale)
            materiali = Paragraph("<b>MATERIALI</b><br/>", styNormal2)
            lavorazione = Paragraph("<b>LAVORAZIONE</b><br/>",  styNormal2)
            consistenza = Paragraph("<b>CONSISTENZA</b><br/>", styNormal2)
            forma = Paragraph("<b>FORMA</b><br/>", styNormal2)
            colore = Paragraph("<b>COLORE</b><br/>", styNormal2)
            impasto = Paragraph("<b>IMPASTO</b><br/>", styNormal2)
            posa_opera= Paragraph("<b>POSA IN OPERA</b><br/>", styNormal2)
            
            
            materiali_1 = Paragraph(self.escape_html(self.materiali_lat), styNormal)
            lavorazione_1 = Paragraph(self.escape_html(self.lavorazione_lat), styNormal)
            consistenza_1 = Paragraph(self.escape_html(self.consistenza_lat), styNormal)
            forma_1 = Paragraph(self.escape_html(self.forma_lat), styNormal)
            colore_1 = Paragraph(self.escape_html(self.colore_lat), styNormal)
            impasto_1 = Paragraph(self.escape_html(self.impasto_lat), styNormal)
            posa_opera_1 = Paragraph(self.escape_html(self.posa_opera), styNormal)
            #taglio_l = Paragraph(self.taglio_p,styNormal)
            label_pietra = Paragraph("<b>ELEMENTI<br/>LITICI</b>", styVerticale)
            p_1 = Paragraph(self.escape_html(self.materiale_p), styNormal)
            p_2 = Paragraph(self.escape_html(self.lavorazione), styNormal)
            p_3 = Paragraph(self.escape_html(self.consistenza_p), styNormal)
            p_4 = Paragraph(self.escape_html(self.forma_p), styNormal)
            p_5 = Paragraph(self.escape_html(self.colore_p), styNormal)
            taglio = Paragraph("<b>TAGLIO</b><br/>" + self.escape_html(self.taglio_p), styNormal)
            p_7 = Paragraph(self.escape_html(self.posa_opera_p), styNormal)
            
            #12 row
            n=Paragraph('',styNormal)
            
            tipo = Paragraph("<b>TIPO</b><br/>", styNormal)
            consistenza_l = Paragraph("<b>CONSISTENZA</b><br/>",  styNormal)
            colore_l = Paragraph("<b>COLORE</b><br/>", styNormal)
            inerti = Paragraph("<b>INERTI</b><br/>", styNormal)
            spessore = Paragraph("<b>SPESSORE</b><br/>", styNormal)
            rifinitura = Paragraph("<b>RIFINITURA</b><br/>", styNormal)
            
            label_legante= Paragraph("<b>LEGANTE<br/></b>", styVerticale)
            tipo_1 = Paragraph(self.escape_html(self.tipo_legante_usm), styNormal)
            consistenza_2 = Paragraph(self.escape_html(self.cons_legante), styNormal)
            colore_aaa =self.unzip_colore_usm()
            inerti_aaa =self.unzip_inerti_usm()
            colore_3 = Paragraph(self.escape_html(colore_aaa), styNormal)
            inerti_4 = Paragraph(self.escape_html(inerti_aaa), styNormal)
            spessore_5 = Paragraph(self.escape_html(self.spessore_usm), styNormal)
            rifinitura_6 = Paragraph(self.escape_html(self.rifinitura_usm), styNormal)
            
            note_legante = Paragraph("<b>NOTE SPECIFICHE DEL LEGANTE</b><br/>" , styDescrizione)
            note_materiali = Paragraph("<b>NOTE SPECIFICHE SUI MATERIALI</b><br/><br/><br/><br/><br/><br/>" , styDescrizione)
            

            #13-22 row

            si_lega_a = Paragraph("<b>SI LEGA A</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = Paragraph("<b>UGUALE A</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = Paragraph("<b>COPRE</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = Paragraph("<b>COPERTO DA</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = Paragraph("<b>RIEMPIE</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = Paragraph("<b>RIEMPITO DA</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = Paragraph("<b>TAGLIA</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = Paragraph("<b>TAGLIATO DA</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = Paragraph("<b>SI APPOGGIA A</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = Paragraph("<b>GLI SI APPOGGIA</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = Paragraph("<b>S<br/>E<br/>Q<br/>U<br/>E<br/>N<br/>Z<br/>A<br/><br/>S<br/>T<br/>R<br/>A<br/>T<br/>I<br/>G<br/>R<br/>A<br/>F<br/>I<br/>C<br/>A</b>", styVerticale)

            posteriore_a = Paragraph("<b>POSTERIORE A</b><br/>" + self.escape_html(self.copre) + "<br/>" + self.escape_html(self.riempie) + "<br/>" + self.escape_html(self.taglia) + "<br/>" + self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = Paragraph("<b>ANTERIORE A</b><br/>" + self.escape_html(self.coperto_da) + "<br/>" + self.escape_html(self.riempito_da) + "<br/>" + self.escape_html(self.tagliato_da) + "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            descrizione = Paragraph("<b>DESCRIZIONE</b><br/>" + self.escape_html(self.descrizione), styDescrizione)

            osservazioni = Paragraph("<b>OSSERVAZIONI</b><br/>" + self.escape_html(self.osservazioni), styDescrizione)

            #24 row

            interpretazione = Paragraph("<b>INTERPRETAZIONE</b><br/>" + self.escape_html(self.interpretazione), styDescrizione)

            campioni_malta = Paragraph("<b>CAMPIONATURE MALTA</b><br/>" + self.escape_html(str(self.campioni_malta_usm)), styNormal)
            campioni_mattone = Paragraph("<b>CAMPIONATURE LATERIZI</b><br/>" + self.escape_html(str(self.campioni_mattone_usm)), styNormal)
            campioni_pietra = Paragraph("<b>CAMPIONATURE ELEMENTI LITICI</b><br/>" + self.escape_html(str(self.campioni_pietra_usm)), styNormal)

            elementi_datanti = Paragraph("<b>ELEMENTI DATANTI</b><br/>" + self.escape_html(self.elem_datanti), styDescrizione)

            #26 row

            datazione_ipotesi = Paragraph("<b>DATAZIONE</b><br/>" + self.escape_html(str(self.datazione)), styNormal)
            periodo_o_fase = Paragraph("<b>PERIODO O FASE</b><br/>Periodo iniziale: " + self.escape_html(self.periodo_iniziale) + "<br/>Fase iniziale: " + self.escape_html(self.fase_iniziale) + "<br/>Periodo finale: " + self.escape_html(self.periodo_finale) + "<br/>Fase finale: " + self.escape_html(self.fase_finale), styNormal)

            affidabilita = Paragraph("<b>AFFIDABILITÀ STRATIGRAFICA</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = Paragraph("<b>RESPONSABILE SCIENTIFICO DELLE INDAGINI</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = Paragraph("<b>RESPONSABILE COMPILAZIONE SUL CAMPO</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = Paragraph("<b>RESPONSABILE RIELABORAZIONE</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = Paragraph("<b>DATA RILEVAMENTO SUL CAMPO</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = Paragraph("<b>DATA RIELABORAZIONE</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = Paragraph("<b>ATTIVITÀ</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  Paragraph("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema

            # schema
            cell_schema = [
                # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '04' , '06', settore, '08', quadrato, '10', quote, '12', '13', '14', '15', '16', '17'],
                [piante, '01','02' , '03', prospetti, '05', '06',sezioni, '08', '09', '10', foto, '12', '13', '14', '15', '16', '17'],
                [t_muraria, '01', '02', '03', '04', '05', '06', t_costruttiva, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [sezione_muraria, '01', '02', '03', '04', '05', '06', modulo, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [misure, '01', '02', '03', '04', '05', '06', superficie_analizzata, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                
                
                [provenienza_materiali, '01', '02', '03', '04', '05', '06', orientamento, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [uso_primario, '01', '02', '03', reimpiego, '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [materiali, '01', '02', lavorazione, '04',  consistenza,'06', '07', forma, '09', colore,'11',  impasto, '13', '14', posa_opera, '16', '17'],
                [label_laterizi,materiali_1, '02', lavorazione_1, '04',  consistenza_1,'06', '07', forma_1, '09', colore_1, '11', impasto_1, '13', '14', posa_opera_1, '16', '17'],
                [label_pietra, p_1, '02', p_2, '04',  p_3,'06', '07', p_4, '09', p_5, '11', taglio, '13', '14', p_7, '16', '17'],
                
                [note_materiali, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [n, tipo, '02', '03', consistenza_l,'05' , '06',inerti, '08','09' , colore_l, '11', spessore, '13', '14', rifinitura, '16', '17'],
                [label_legante, tipo_1, '02', '03', consistenza_2, '05', '06', inerti_4, '08', '09', colore_3, '11', spessore_5, '13', '14', rifinitura_6, '16', '17'],
                [note_legante, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				
				[uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
				[descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				[osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni_pietra, '01', '02', '03', '04', '05', campioni_mattone, '07', '08', '09', '10', '11', campioni_malta, '13', '14', '15', '16', '17'],
                
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (17, 4)),  # definizione
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (3, 5)),  # definizione
                ('SPAN', (4,5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 5 row
                ('SPAN', (0, 6), (6, 6)),  # definizione
                ('SPAN', (7,6), (17, 6)),  # definizione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 7), (6, 7)),  # definizione
                ('SPAN', (7,7), (17, 7)),  # definizione
                ('VALIGN', (0, 7), (17, 7), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 8), (6, 8)),  # definizione
                ('SPAN', (7,8), (17, 8)),  # definizione
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 6 row
                ('SPAN', (0, 9), (17, 9)),  # modo di formazione
                ('VALIGN', (0, 9), (17, 9), 'TOP'),

                # 7 row
                ('SPAN', (0, 10), (17, 10)),  # label componenti
                ('VALIGN', (0, 10), (17, 10), 'TOP'),

                ('SPAN', (0, 11), (6, 11)),  # label componenti
                ('SPAN', (7, 11), (17, 12)),  # label geologici
                ('SPAN', (0, 12), (3, 12)),  # label organici
                ('SPAN', (4, 12), (6, 12)),  # label artificiali
                ('VALIGN', (0, 11), (17, 12), 'TOP'),
                
                # 7 row
                ('SPAN', (0, 13), (17, 13)),  # label componenti
                ('VALIGN', (0, 13), (17, 13), 'TOP'),
                
                # 10 row
                ('SPAN', (0, 14), (2, 14)),  # label componenti
                ('SPAN', (3, 14), (4, 14)),  # label geologici
                ('SPAN', (5, 14), (7, 14)),  # label organici
                ('SPAN', (8, 14), (9, 14)),  # label artificiali
                ('SPAN', (10, 14), (11, 14)),  #  geologici
                ('SPAN', (12, 14), (14, 14)),  #  organici
                ('SPAN', (15, 14), (17, 14)),  #  artificiali
                ('VALIGN', (0, 14), (17, 14), 'TOP'),

                # 11-12 row
                ('SPAN', (0, 15), (0, 15)),  # label componenti
				('SPAN', (1, 15), (2, 15)),  # label componenti
                ('SPAN', (3, 15), (4, 15)),  # label geologici
                ('SPAN', (5, 15), (7, 15)),  # label organici
                ('SPAN', (8, 15), (9, 15)),  # label artificiali
                ('SPAN', (10, 15), (11, 15)),  #  geologici
                ('SPAN', (12, 15), (14, 15)),  #  organici
                ('SPAN', (15, 15), (17, 15)),  #  artificiali
                ('VALIGN', (0, 15), (17, 15), 'TOP'),

                # 13-14 row
                ('SPAN', (0, 16), (0, 16)),  # label componenti
				('SPAN', (1, 16), (2, 16)),  # label componenti
                ('SPAN', (3, 16), (4, 16)),  # label geologici
                ('SPAN', (5, 16), (7, 16)),  # label organici
                ('SPAN', (8, 16), (9, 16)),  # label artificiali
                ('SPAN', (10, 16), (11, 16)),  #  geologici
                ('SPAN', (12, 16), (14, 16)),  #  organici
                ('SPAN', (15, 16), (17, 16)),  #  artificiali
                ('VALIGN', (0, 16), (17, 16), 'TOP'),
                
                # 17-21 row
                ('SPAN', (0, 17), (17, 17)),  # descrizione
                ('VALIGN', (0, 17), (17, 17), 'TOP'),
                
                # 15 row
                ('SPAN', (0, 18), (0, 18)),  # label componenti
				('SPAN', (1, 18), (3, 18)),  # label componenti
                ('SPAN', (4, 18), (6, 18)),  # label geologici
                ('SPAN', (7, 18), (9, 18)),  # label organici
                ('SPAN', (10, 18), (11, 18)),  # label artificiali
                ('SPAN', (12, 18), (14, 18)),  #  geologici
                ('SPAN', (15, 18), (17, 18)),  #  organici
                ('VALIGN', (0, 18), (17, 18), 'TOP'),
				
				# 16 row
                ('SPAN', (0, 19), (0, 19)),  # label componenti
				('SPAN', (1, 19), (3, 19)),  # label componenti
                ('SPAN', (4, 19), (6, 19)),  # label geologici
                ('SPAN', (7, 19), (9, 19)),  # label organici
                ('SPAN', (10, 19), (11, 19)),  # label artificiali
                ('SPAN', (12, 19), (14, 19)),  #  geologici
                ('SPAN', (15, 19), (17, 19)),  #  organici
                ('VALIGN', (0, 19), (17, 19), 'TOP'),
				
				
				# 17-21 row
                ('SPAN', (0, 20), (17, 20)),  # descrizione
                ('VALIGN', (0, 20), (17, 20), 'TOP'),

                # 22-31 row
                ('SPAN', (0, 21), (5, 22)),    # uguale a
                ('SPAN', (0, 23), (5, 24)),    # gli si appoggia
                ('SPAN', (0, 25), (5, 26)),    # coperto da
                ('SPAN', (0, 27), (5, 28)),    # tagliato da
                ('SPAN', (0, 29), (5, 30)),    # riempito da
                ('SPAN', (6, 21), (11, 22)),   # si lega a
                ('SPAN', (6, 23), (11, 24)),   # si appoggia a
                ('SPAN', (6, 25), (11, 26)),   # copre
                ('SPAN', (6, 27), (11, 28)),   # taglia
                ('SPAN', (6, 29), (11, 30)),   # riempie
                ('SPAN', (12, 21), (12, 30)),  # label sequenza stratigrafica
                ('SPAN', (13, 21), (17, 25)),  # posteriore a
                ('SPAN', (13, 26), (17, 30)),  # uguale a
                ('VALIGN', (0, 21), (17, 30), 'TOP'),



                ('SPAN', (0, 31), (17, 31)),  # descrizione
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                # 32-34 row
                ('SPAN', (0, 32), (17, 32)),  # osservazioni
                ('VALIGN', (0, 32), (17, 32), 'TOP'),

                # 35-37 row
                ('SPAN', (0, 33), (17, 33)),  # interpretazione
                ('VALIGN', (0, 33), (17, 33), 'TOP'),

                # # 41-42 row
                
                # #29 row
                ('SPAN', (0, 34), (5, 34)),  # affidabilita stratigrafica
                ('SPAN', (6, 34), (11, 34)),  # direttore
                ('SPAN', (12, 34), (17, 34)),  # responsabile
                ('VALIGN', (0, 34), (17, 34), 'TOP'),
                
                
                ('SPAN', (0, 35), (17, 35)),  # elementi datanti
                ('VALIGN', (0, 35), (17, 35), 'TOP'),

                # #35 row
                # #29 row
                ('SPAN', (0, 36), (5, 36)),  # affidabilita stratigrafica
                ('SPAN', (6, 36), (11, 36)),  # direttore
                ('SPAN', (12, 36), (17, 36)),  # responsabile
                ('VALIGN', (0, 36), (17, 36), 'TOP'),
                #29 row
                ('SPAN', (0, 37), (17, 37)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 37), (17, 37), 'TOP'),

                ('SPAN', (0, 38), (17, 38)),  # affidabilita stratigrafica
                ('VALIGN', (0, 38), (17, 38), 'TOP'),
                
                ('SPAN', (0, 39), (8, 39)),  # affidabilita stratigrafica
                ('SPAN', (9, 39), (17, 39)),  # affidabilita stratigrafica
                ('VALIGN', (0, 39), (17, 39), 'TOP'),
                
                ('SPAN', (0, 40), (8, 40)),  # affidabilita stratigrafica
                ('SPAN', (9, 40), (17, 40)),  # affidabilita stratigrafica
                ('VALIGN', (0, 40), (17, 40), 'TOP'),        

                
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None

            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)

            return t
        
        
    def create_sheet_en(self): #scheda us in stile ICCD Italiano
        return self._create_sheet_iccd_en('en')

    def _create_sheet_iccd_en(self, lang):
        """The English ICCD-style SU sheet; *lang* picks its labels
        (``_SU_SHEET_LABELS``: en, pl, ar, fr, es, ca, ro, pt, el). Same
        layout for every language.

        Arabic (when ``arabic_ready()``): every cell in visual order, in
        DejaVu Sans, right-aligned; long free texts wrapped before they are
        reordered, vertical labels rotated. Otherwise English labels."""
        lang = _label_lang(lang)
        T = _su_sheet_labels(lang)
        arabic = _is_ar(lang)
        P = _paragraph_maker(arabic)

        def LONG(label, value):
            """Description, notes…: a full-width cell (≈500 pt of text)."""
            if arabic:
                return _ar_long_cell("<b>" + label + "</b>", '' if value is None else value, styDescrizione, 495)
            return P("<b>" + label + "</b><br/>" + self.escape_html(value), styDescrizione)

        def VERTICAL(label, markup, style):
            if arabic:
                return _RotatedLabel(label)
            if '<br/>' not in markup:
                # each word on its own lines, a blank line between words:
                # left to ReportLab, a two-word label in the 15 pt column
                # overprints the last letter of a word with the first of the
                # next («LITHICS ELEMENTS», «ΛΙΘΙΝΑ ΣΤΟΙΧΕΙΑ»)
                markup = "<b>" + "<br/><br/>".join(label.split()) + "</b>"
            return P(markup, style)
        self.unzip_rapporti_stratigrafici_en()
        self.cap_rapporti_for_sheet(lang)
        self.unzip_documentazione_en(yes=T['Yes'])

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        styNormal.alignment = 0  # LEFT

        styleSheet = getSampleStyleSheet()
        styNormal2 = styleSheet['Normal']
        styNormal2.spaceBefore = 20
        styNormal2.spaceAfter = 20
        styNormal2.fontSize = 7
        styNormal2.fontName='Cambria'
        styNormal2.alignment = 0  # LEFT
        
        
        styleSheet = getSampleStyleSheet()
        styL = styleSheet['Normal']
        styL.spaceBefore = 20
        styL.spaceAfter = 20
        styL.fontSize = 2
        styL.fontName='Cambria'
        styL.alignment = 1
        
        
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 7
        styDescrizione.fontName='Cambria'
        styDescrizione.alignment = 4  # Justified

        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.fontName='Cambria'
        styUnitaTipo.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti. rowHeights=0.5
        styTitoloComponenti.fontSize = 7
        styTitoloComponenti.fontName='Cambria'
        styTitoloComponenti.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styVerticale = styleSheet['Normal']
        styVerticale.spaceBefore = 20
        styVerticale.spaceAfter = 20
        styVerticale.fontSize = 7
        styVerticale.fontName='Cambria'
        styVerticale.alignment = 1  # CENTER
        styVerticale.leading=8

        #format labels

        #0-1 row Unita tipo, logo, n. catalogo generale, n. catalogo internazionale
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        logo.drawHeight = 2 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2 * inch
        logo.hAlign = 'CENTER'
        lst = []
        lst2=[]
        lst.append(logo)
        if not _is_masonry(self.unita_tipo):
            unita_tipo = P(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = P("<b>" + T["RESPONSIBLE INSTITUTION"] + "</b><br/>" + self.escape_html(str(self.cod_ente_schedatore)), styNormal)
            #label_catalogo_internazionale = P("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = P(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = P(str(self.n_catalogo_internazionale), styNormal)
            sop =  P("<b>" + T["SUPERINTENDENCE RESPONSIBLE FOR PROTECTION"] + "</b><br/>" + self.escape_html(str(self.soprintendenza)), styNormal)
            #2-3 row

            sito = P("<b>" + T["LOCATION"] + "</b><br/>" + self.escape_html(str(self.sito)), styNormal)
            #anno_di_scavo = P("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = P("<b>" + T["AREA/BUILDING/STRUCTURE"] + "</b><br/>" + self.escape_html(self.area)+'/'+self.escape_html(self.struttura),styNormal)
            
            else:
                area = P("<b>" + T["AREA/BUILDING/STRUCTURE"] + "</b><br/>" + self.escape_html(self.area),styNormal)
            
            saggio = P("<b>" + T["TEST PIT"] + "</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = P("<b>" + T["PLACE"] + "</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = P("<b>" + T["PLACE POSITION"] + "</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = P("<b>" + T["SECTOR"] + "</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = P("<b>" + T["SQUARE"] + "</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = P("<b>" + T["ELEVATION"] + "</b><br/>" + T["min: "] + self.escape_html(self.quota_min) + "<br/>" + T["max: "]+self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = P("<b>" + T["NUMBER/SU CODE"] + "</b><br/>"+ self.escape_html(self.us), styNormal)
            label_sas = P("<b>" + T["NUMBER/IDENTIFICATION CODE OF THE STRATIGRAPHIC ASSAY/BUILDING/STRUCTURE/FUNERARY DEPOSITION OF REFERENCE"] + "</b><br/>", styNormal)
            
            if self.formazione and 'natural' in self.formazione.lower():
                label_NAT = P("<i>" + T["NAT."] + "</i><br/>X", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i>",  styNormal) 
            elif self.formazione:
                label_NAT = P("<i>" + T["NAT."] + "</i>", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i><br/>X", styNormal)
            else:    
                label_NAT = P("<i>" + T["NAT."] + "</i><br/>", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i>",  styNormal) 
            

            piante = P("<b>" + T["MAPS"] + "</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = P("<b>" + T["SECTION"] + "</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = P("<b>" + T["ELEVATION (drawing)"] + "</b><br/>"+ self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = P("<b>" + T["PHOTO"] + "</b><br/>"+ self.escape_html(self.foto_iccd), styNormal)            #manca valore

            tabelle_materiali = P("<b>" + T["ARTEFACT TABLE REFERENCES"] + "<br/><br/>RA</b>:"+ self.escape_html(self.ref_ra), styNormal)  #manca valore

            #5 row

            d_stratigrafica = P("<b>" + T["DEFINITION AND POSITION"] + "</b><br/>" + T["Stratigraphic definition: "] + self.escape_html(self.d_stratigrafica)+"<br/>" + T["Interpretative definition: "]+self.escape_html(self.d_interpretativa), styNormal)

            #6 row

            criteri_distinzione = P("<b>" + T["DISTINCTION CRITERIA"] + "</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            modo_formazione = P("<b>" + T["FORMING MODE"] + "</b><br/>" + self.escape_html(self.modo_formazione), styNormal)

            #8-9 row


            organici, inorganici= self.unzip_componenti()
            inclusi = ''
            for i in (_parse_list(self.inclusi)):
                if inclusi == '':
                    try:
                        inclusi += str(i[0])
                    except:
                        pass
                else:
                    try:
                        inclusi += ', ' + str(i[0])
                    except:
                        pass

            label_componenti = VERTICAL(T["COMPONENTS"], "<b>" + T["COMPONENTS"] + "</b>",styVerticale)

            label_inorganici = P("<i>" + T["INORGANICS"] + "</i>",styTitoloComponenti) #inorganici
            label_organici = P("<i>" + T["ORGANIC"] + "</i>", styTitoloComponenti) #organici
            #label_artificiali = P("<i>INORGANICI</i>", styTitoloComponenti) #inclusi

            comp_organici = P(self.escape_html(organici), styNormal) #organici
            comp_inorganici = P(self.escape_html(inorganici), styNormal)  #geologici
            #inclusi = P(inclusi, styNormal)  #artificiali

            #10 row

            consistenza = P("<b>" + T["CONSISTENCY"] + "</b><br/>" + self.escape_html(self.consistenza), styNormal)
            colore = P("<b>" + T["COLOR"] + "</b><br/>" + self.escape_html(self.colore), styNormal)
            #misure = ''                 # manca valore
            if bool(self.lunghezza_max) and bool(self.larghezza_media) and bool(self.altezza_max):
                misure = P("<b>" + T["MEASURES"] + "</b><br/>" + T['Len. ']+ self.escape_html(self.lunghezza_max) + ' x '+ T['Width '] + self.escape_html(self.larghezza_media) + ' x '+ T['Thick. '] + self.escape_html(self.altezza_max) + 'm', styNormal)
            elif bool(self.lunghezza_max) and bool(self.larghezza_media) and not bool(self.altezza_max):
                misure = P("<b>" + T["MEASURES"] + "</b><br/>" + T['Len. '] + self.escape_html(self.lunghezza_max) + ' x '+ T['Width ']+ self.escape_html(self.larghezza_media) + 'm', styNormal)
            
            else:
                misure = P("<b>" + T["MEASURES"] + "</b><br/>", styNormal)
            #11 row

            stato_conservazione = P("<b>" + T["STATE OF PRESERVATION"] + "</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)

            #12 row

            descrizione = LONG(T["DESCRIPTION"], self.descrizione)

            #13-22 row

            si_lega_a = P("<b>" + T["CONNECTED TO"] + "</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = P("<b>" + T["SAME AS"] + "</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = P("<b>" + T["COVERS"] + "</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = P("<b>" + T["COVERED BY"] + "</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = P("<b>" + T["FILLS"] + "</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = P("<b>" + T["FILLED BY"] + "</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = P("<b>" + T["CUTS"] + "</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = P("<b>" + T["CUTTED BY"] + "</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = P("<b>" + T["ABUTS"] + "</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = P("<b>" + T["SUPPORT"] + "</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = VERTICAL(T["SEQUENCE STRATIGRAPHIC"], "<b>" + _vertical(T["SEQUENCE STRATIGRAPHIC"]) + "</b>", styVerticale)

            posteriore_a = P("<b>" + T["BACK TO"] + "</b><br/>" + self.escape_html(self.copre) +"<br/>" + self.escape_html(self.riempie) +"<br/>"+  self.escape_html(self.taglia)+ "<br/>" +   self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = P("<b>" + T["EARLIER TO"] + "</b><br/>"+ self.escape_html(self.coperto_da) +"<br/>"+  self.escape_html(self.riempito_da) +"<br/>"+ self.escape_html(self.tagliato_da) +  "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            #23 row

            osservazioni = LONG(T["NOTE"], self.osservazioni)

            #24 row

            interpretazione = LONG(T["INTERPRETATION"], self.interpretazione)

            #25 row

            elementi_datanti = LONG(T["DATING ELEMENTS"], self.elem_datanti)

            #26 row

            datazione_ipotesi = P("<b>" + T["DATING"] + "</b><br/>" + self.escape_html(self.datazione), styNormal)
            periodo_o_fase = P("<b>" + T["PERIOD OR PHASE"] + "</b><br/>" + T["Starting period: "]+self.escape_html(self.periodo_iniziale)+"<br/>" + T["Starting phase: "]+self.escape_html(self.fase_iniziale)+"<br/>" + T["Final Period: "]+self.escape_html(self.periodo_finale)+"<br/>" + T["Final phase: "]+self.escape_html(self.fase_finale), styNormal)

            #27 row

            dati_quantitativi = P("<b>" + T["ARTEFACT QUANTITY"] + "</b><br/>" + self.escape_html(inclusi), styNormal)

            #28 row

            campioni_list = _parse_list(self.campioni)
            campioni = ''
            for i in (_parse_list(self.campioni)):
                if campioni == '':
                    try:
                        campioni += str(i[0])
                    except:
                        pass
                else:
                    try:
                        campioni += ', ' + str(i[0])
                    except:
                        pass
            campioni = P("<b>" + T["SAMPLE"] + "</b><br/>" + self.escape_html(campioni), styNormal)
            flottazione = P("<b>" + T["FLOTTATION"] + "</b><br/>" + self.escape_html(self.flottazione), styNormal)
            setacciatura = P("<b>" + T["SIEVING"] + "</b><br/>" + self.escape_html(self.setacciatura), styNormal)

            #28 row

            affidabilita = P("<b>" + T["STRATIGRAPHIC RELIABILITY"] + "</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = P("<b>" + T["SCIENTIFIC HEAD OF INVESTIGATIONS"] + "</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = P("<b>" + T["FIELD DIRECTOR"] + "</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = P("<b>" + T["RESPONSIBLE FOR REVISION"] + "</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = P("<b>" + T["DATE FIELDWORK"] + "</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = P("<b>" + T["PROCESSING DATE"] + "</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = P("<b>" + T["ACTIVITIES"] + "</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  P("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema
            cell_schema = [
                
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '04' , '06', settore, '08', quadrato, '10', quote, '12', '13', label_NAT, '15', label_ART, '17'],
                [piante, '01', prospetti, '03', sezioni, '05', '06',foto, '08', '09', '10', tabelle_materiali, '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [modo_formazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [ label_organici, '01','02', '03', '04', '05', '06', '07', '08', label_inorganici, '10', '11','12' , '13', '14', '15', '16', '17'],
                [label_componenti, comp_organici, '02', '03', '04', '05', '06', '07', '08', comp_inorganici, '10', '11', '12', '13', '14', '15', '16', '17'],
                [consistenza, '01', '02', '03', '04', '05', colore, '07', '08', '09', '10', '11', misure, '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [dati_quantitativi, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni, '01', '02', '03', '04', '05', flottazione, '07', '08', '09', '10', '11', setacciatura, '13', '14', '15', '16', '17'],
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
               
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (13, 4)),  # definizione
                ('SPAN', (14, 4), (15, 4)),  # definizione
                ('SPAN', (16, 4), (17, 4)),  # definizione        
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (1, 5)),  # definizione
                ('SPAN', (2,5), (3, 5)),  # definizione
                ('SPAN', (4, 5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 6 row
                ('SPAN', (0, 6), (17, 6)),  # modo di formazione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),

                # 7 row
                ('SPAN', (0, 7), (17, 7)),  # label componenti
                ('VALIGN', (0, 7), (17, 7), 'TOP'),

                # 8 row
                ('SPAN', (0, 8), (17, 8)),  # consistenza
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 9-10 row
                
                ('SPAN', (0, 9), (8, 9)),  # consistenza
                ('SPAN', (9, 9), (17, 9)),  # consistenza
                ('SPAN', (0, 10), (0, 10)),  # consistenza
                ('SPAN', (1, 10), (8, 10)),  # consistenza
                ('SPAN', (9, 10), (17, 10)),  # consistenza
                ('VALIGN', (0, 9), (17, 10), 'TOP'),
                
                
                
                
                # 11 row
                ('SPAN', (0, 11), (5, 11)),  # stato di conservazione
                ('SPAN', (6, 11), (11, 11)),  # stato di conservazione
                ('SPAN', (12, 11), (17, 11)),  # stato di conservazione
                ('VALIGN', (0, 11), (17, 11), 'TOP'),

                # 12 row
                ('SPAN', (0, 12), (17, 12)),  # descrizione
                ('VALIGN', (0, 12), (17, 12), 'TOP'),

                # 13-22 row
                ('SPAN', (0, 13), (5, 14)),    # uguale a
                ('SPAN', (0, 15), (5, 16)),    # gli si appoggia
                ('SPAN', (0, 17), (5, 18)),    # coperto da
                ('SPAN', (0, 19), (5, 20)),    # tagliato da
                ('SPAN', (0, 21), (5, 22)),    # riempito da
                ('SPAN', (6, 13), (11, 14)),   # si lega a
                ('SPAN', (6, 15), (11, 16)),   # si appoggia a
                ('SPAN', (6, 17), (11, 18)),   # copre
                ('SPAN', (6, 19), (11, 20)),   # taglia
                ('SPAN', (6, 21), (11, 22)),   # riempie
                ('SPAN', (12, 13), (12, 22)),  # label sequenza stratigrafica
                ('SPAN', (13, 13), (17, 17)),  # posteriore a
                ('SPAN', (13, 18), (17, 22)),  # uguale a
                ('VALIGN', (0, 13), (17, 22), 'TOP'),

                # 23 row
                ('SPAN', (0, 23), (17, 23)),  # DESCRIZIONE
                ('VALIGN', (0, 23), (17, 23), 'TOP'),

                # 24 row
                ('SPAN', (0, 24), (17, 24)),  # OSSERVAZIONI
                ('VALIGN', (0, 24), (17, 24), 'TOP'),

                # 25 row

                ('SPAN', (0, 25), (17, 25)),  # INTERPRETAZIONI
                ('VALIGN', (0, 25), (17, 25), 'TOP'),

                #26 row

                ('SPAN', (0, 26), (5, 26)),  # datazione
                ('SPAN', (6, 26), (11, 26)),  # periodo o fase
                ('SPAN', (12, 26), (17, 26)),  # ATTIVITA
                ('VALIGN', (0, 26), (17, 26), 'TOP'),

                # #27 row

                ('SPAN', (0, 27), (17, 27)),  # elementi datanti
                ('VALIGN', (0, 27), (17, 27), 'TOP'),

                ('SPAN', (0, 28), (17, 28)),  # elementi datanti
                ('VALIGN', (0, 28), (17, 28), 'TOP'),
                
                #28 row
                ('SPAN', (0, 29), (5, 29)),  # campionature
                ('SPAN', (6, 29), (11, 29)),  # flottazione
                ('SPAN', (12, 29), (17, 29)),  # setacciatura
                ('VALIGN', (0, 29), (17, 29), 'TOP'),

                #29 row
                ('SPAN', (0, 30), (17, 30)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 30), (17, 30), 'TOP'),

                ('SPAN', (0, 31), (17, 31)),  # affidabilita stratigrafica
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                
                ('SPAN', (0, 32), (8, 32)),  # affidabilita stratigrafica
                ('SPAN', (9, 32), (17, 32)),  # affidabilita stratigrafica
                ('VALIGN', (0, 32), (17, 32), 'TOP'),
                
                ('SPAN', (0, 33), (8, 33)),  # affidabilita stratigrafica
                ('SPAN', (9, 33), (17, 33)),  # affidabilita stratigrafica
                ('VALIGN', (0, 33), (17, 33), 'TOP'),               
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None
            
            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
            lst.append(logo)
            
            return t
        else:
            unita_tipo = P(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = P("<b>" + T["RESPONSIBLE INSTITUTION"] + "</b><br/>" + self.escape_html(str(self.cod_ente_schedatore)), styNormal)
            #label_catalogo_internazionale = P("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = P(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = P(str(self.n_catalogo_internazionale), styNormal)
            sop =  P("<b>" + T["SUPERINTENDENCE RESPONSIBLE FOR PROTECTION"] + "</b><br/>" + self.escape_html(str(self.soprintendenza)), styNormal)
            #2-3 row

            sito = P("<b>" + T["LOCATION"] + "</b><br/>" + self.escape_html(str(self.sito)), styNormal)
            #anno_di_scavo = P("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = P("<b>" + T["AREA/BUILDING/STRUCTURE"] + "</b><br/>" + self.escape_html(self.area)+'/'+self.escape_html(self.struttura),styNormal)
            
            else:
                area = P("<b>" + T["AREA/BUILDING/STRUCTURE"] + "</b><br/>" + self.escape_html(self.area),styNormal)
            
            saggio = P("<b>" + T["TEST PIT"] + "</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = P("<b>" + T["PLACE"] + "</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = P("<b>" + T["PLACE POSITION"] + "</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = P("<b>" + T["SECTOR"] + "</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = P("<b>" + T["SQUARE"] + "</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = P("<b>" + T["ELEVATION"] + "</b><br/>" + T["min: "] + self.escape_html(self.quota_min) + "<br/>" + T["max: "]+self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = P("<b>" + T["NUMBER/SU CODE"] + "</b><br/>"+ self.escape_html(self.us), styNormal)
            label_sas = P("<b>" + T["NUMBER/IDENTIFICATION CODE OF THE STRATIGRAPHIC ASSAY/BUILDING/STRUCTURE/FUNERARY DEPOSITION OF REFERENCE"] + "</b><br/>", styNormal)
            
            if self.formazione and 'natural' in self.formazione.lower():
                label_NAT = P("<i>" + T["NAT."] + "</i><br/>X", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i>",  styNormal) 
            elif self.formazione:
                label_NAT = P("<i>" + T["NAT."] + "</i>", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i><br/>X", styNormal)
            else:    
                label_NAT = P("<i>" + T["NAT."] + "</i><br/>", styNormal)
                label_ART = P("<i>" + T["ART."] + "</i>",  styNormal) 
            

            piante = P("<b>" + T["MAPS"] + "</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = P("<b>" + T["SECTION"] + "</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = P("<b>" + T["ELEVATION (drawing)"] + "</b><br/>"+ self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = P("<b>" + T["PHOTO"] + "</b><br/>"+ self.escape_html(self.foto_iccd), styNormal) 

           

            t_muraria = P("<b>" + T["TYPE OF MASONRY"] + "</b><br/>"+ self.escape_html(self.tipologia_opera), styNormal)
            t_costruttiva = P("<b>" + T["CONSTRUCTION TECHNIQUE"] + "</b><br/>"+ self.escape_html(self.tecnica_muraria_usm), styNormal)
            sezione_muraria = P("<b>" + T["CROSS-SECTION"] + "</b><br/>"+ self.escape_html(self.sezione_muraria), styNormal)
            
            modulo = P("<b>" + T["MODULE"] + "</b><br/>"+ self.escape_html(self.modulo_usm), styNormal)
            
            
            if bool(self.lunghezza_usm) and bool(self.altezza_usm):
                misure = P("<b>" + T["MEASURES"] + "</b><br/>" + T['Len. ']+ self.escape_html(self.lunghezza_usm) + ' x '+ T['Elev. '] + self.escape_html(self.altezza_usm) + 'm', styNormal)
            elif bool(self.lunghezza_usm) and  not bool(self.altezza_usm):
                misure = P("<b>" + T["MEASURES"] + "</b><br/>" + T['Len. '] + self.escape_html(self.lunghezza_usm) + 'm', styNormal)
            elif bool(self.altezza_usm) and  not bool(self.lunghezza_usm):
                misure = P("<b>" + T["MEASURES"] + "</b><br/>" + T['Elev. '] + self.escape_html(self.altezza_usm) + 'm', styNormal)
            else:
                misure = P("<b>" + T["MEASURES"] + "</b><br/>", styNormal)
            superficie_analizzata = P("<b>" + T["ANALYSED SURFACE"] + "</b><br/>"+ self.escape_html(self.superficie_analizzata), styNormal)
            
            d_stratigrafica = P("<b>" + T["DEFINITION AND POSITION"] + "</b><br/>" + self.escape_html(self.d_stratigrafica)+"<br/>"+self.escape_html(self.d_interpretativa), styNormal)
            

            #6 row

            criteri_distinzione = P("<b>" + T["DISTINCTION CRITERIA"] + "</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            provenienza_materiali = P("<b>" + T["ARTEFACT SOURCE"] + "</b><br/>"+self.escape_html(self.provenienza_materiali_usm),styNormal2)
            
            uso_primario = P("<b>" + T["PRIMARY USE"] + "</b><br/>" + self.escape_html(self.uso_primario_usm),styNormal2)
            
            reimpiego = P("<b>" + T["REUSE"] + "</b><br/>"+self.escape_html(self.reimp), styNormal2)

            orientamento = P("<b>" + T["ORIENTATION"] + "</b><br/>"+self.escape_html(self.orientamento), styNormal)
            
            #8-9 row
            stato_conservazione = P("<b>" + T["PRESERVATION STATE"] + "</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)
            
            
           
            label_laterizi = VERTICAL(T["LATERIZI"], "<b>" + T["LATERIZI"] + "</b>", styVerticale)
            materiali = P("<b>" + T["MATERIALS"] + "</b><br/>", styNormal)
            lavorazione = P("<b>" + T["PROCESSING"] + "</b><br/>",  styNormal)
            consistenza = P("<b>" + T["CONSISTENCY"] + "</b><br/>", styNormal)
            forma = P("<b>" + T["SHAPE"] + "</b><br/>", styNormal)
            colore = P("<b>" + T["COLOR"] + "</b><br/>", styNormal)
            impasto = P("<b>" + T["MIXTURE"] + "</b><br/>", styNormal)
            posa_opera= P("<b>" + T["INSTALLATION"] + "</b><br/>", styNormal)
            
            
            materiali_1 = P(self.escape_html(self.materiali_lat), styNormal)
            lavorazione_1 = P(self.escape_html(self.lavorazione_lat), styNormal)
            consistenza_1 = P(self.escape_html(self.consistenza_lat), styNormal)
            forma_1 = P(self.escape_html(self.forma_lat), styNormal)
            colore_1 = P(self.escape_html(self.colore_lat), styNormal)
            impasto_1 = P(self.escape_html(self.impasto_lat), styNormal)
            posa_opera_1 = P(self.escape_html(self.posa_opera), styNormal)
            #taglio_l = P(self.taglio_p,styNormal)
            label_pietra = VERTICAL(T["LITHICS ELEMENTS"], "<b>" + T["LITHICS ELEMENTS"] + "</b>", styVerticale)
            p_1 = P(self.escape_html(self.materiale_p), styNormal)
            p_2 = P(self.escape_html(self.lavorazione), styNormal)
            p_3 = P(self.escape_html(self.consistenza_p), styNormal)
            p_4 = P(self.escape_html(self.forma_p), styNormal)
            p_5 = P(self.escape_html(self.colore_p), styNormal)
            taglio= P("<b>" + T["CUT"] + "</b><br/>"+ self.escape_html(self.taglio_p), styNormal)
            p_7 = P(self.escape_html(self.posa_opera_p), styNormal)
            
            #12 row
            n=P('',styNormal)
            
            tipo = P("<b>" + T["TYPE"] + "</b><br/>", styNormal)
            consistenza_l = P("<b>" + T["CONSISTENCY"] + "</b><br/>",  styNormal)
            colore_l = P("<b>" + T["COLOR"] + "</b><br/>", styNormal)
            inerti = P("<b>" + T["INERTI"] + "</b><br/>", styNormal)
            spessore = P("<b>" + T["THICKNESS"] + "</b><br/>", styNormal)
            rifinitura = P("<b>" + T["REFINEMENT"] + "</b><br/>", styNormal)
            
            label_legante= VERTICAL(T["LEGANTE"], "<b>" + T["LEGANTE"] + "</b>", styVerticale)
            tipo_1 = P(self.escape_html(self.tipo_legante_usm), styNormal)
            consistenza_2 = P(self.escape_html(self.cons_legante), styNormal)
            colore_3 =P(self.escape_html(self.col_legante),styNormal)
            inerti_4 =P(self.escape_html(self.aggreg_legante),styNormal)
            spessore_5 = P(self.escape_html(self.spessore_usm), styNormal)
            rifinitura_6 = P(self.escape_html(self.rifinitura_usm), styNormal)
            
            note_legante = P("<b>" + T["LEGANTE NOTE"] + "</b><br/>" , styDescrizione)
            note_materiali = P("<b>" + T["MATERIALS NOTE"] + "</b><br/>" , styDescrizione)
            

            #13-22 row

            si_lega_a = P("<b>" + T["CONNECTED TO"] + "</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = P("<b>" + T["SAME AS"] + "</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = P("<b>" + T["COVERS"] + "</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = P("<b>" + T["COVERED BY"] + "</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = P("<b>" + T["FILLS"] + "</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = P("<b>" + T["FILLED BY"] + "</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = P("<b>" + T["CUTS"] + "</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = P("<b>" + T["CUTTED BY"] + "</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = P("<b>" + T["ABUTS"] + "</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = P("<b>" + T["SUPPORT"] + "</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = VERTICAL(T["SEQUENCE STRATIGRAPHIC"], "<b>" + _vertical(T["SEQUENCE STRATIGRAPHIC"]) + "</b>", styVerticale)

            posteriore_a = P("<b>" + T["BACK TO"] + "</b><br/>" + self.escape_html(self.copre) +"<br/>" + self.escape_html(self.riempie) +"<br/>"+  self.escape_html(self.taglia)+ "<br/>" +   self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = P("<b>" + T["EARLIER TO"] + "</b><br/>"+ self.escape_html(self.coperto_da) +"<br/>"+  self.escape_html(self.riempito_da) +"<br/>"+ self.escape_html(self.tagliato_da) +  "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            descrizione = LONG(T["DESCRIPTION"], self.descrizione)

            osservazioni = LONG(T["NOTE"], self.osservazioni)

            #24 row

            interpretazione = LONG(T["INTERPRETATION"], self.interpretazione)

            campioni_malta = P("<b>" + T["MALTA SAMPLE"] + "</b><br/>"+ self.escape_html(self.campioni_malta_usm), styNormal)
            campioni_mattone = P("<b>" + T["LATERIZI SAMPLE"] + "</b><br/>"+ self.escape_html(self.campioni_mattone_usm), styNormal)
            campioni_pietra = P("<b>" + T["LITHICHS SAMLE"] + "</b><br/>"+ self.escape_html(self.campioni_pietra_usm), styNormal)

            elementi_datanti = LONG(T["DATING ELEMENTS"], self.elem_datanti)

            #26 row

            datazione_ipotesi = P("<b>" + T["DATING"] + "</b><br/>" + self.escape_html(self.datazione), styNormal)
            periodo_o_fase = P("<b>" + T["PERIOD OR PHASE"] + "</b><br/>" + T["Starting period: "]+self.escape_html(self.periodo_iniziale)+"<br/>" + T["Starting phase: "]+self.escape_html(self.fase_iniziale)+"<br/>" + T["Final Period: "]+self.escape_html(self.periodo_finale)+"<br/>" + T["Final phase: "]+self.escape_html(self.fase_finale), styNormal)

            affidabilita = P("<b>" + T["STRATIGRAPHIC RELIABILITY"] + "</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = P("<b>" + T["SCIENTIFIC HEAD OF INVESTIGATIONS"] + "</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = P("<b>" + T["FIELD DIRECTOR"] + "</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = P("<b>" + T["RESPONSIBLE FOR REVISION"] + "</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = P("<b>" + T["DATE FIELDWORK"] + "</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = P("<b>" + T["PROCESSING DATE"] + "</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = P("<b>" + T["ACTIVITIES"] + "</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  P("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema

            # schema
            cell_schema = [
                # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '04' , '06', settore, '08', quadrato, '10', quote, '12', '13', '14', '15', '16', '17'],
                [piante, '01','02' , '03', prospetti, '05', '06',sezioni, '08', '09', '10', foto, '12', '13', '14', '15', '16', '17'],
                [t_muraria, '01', '02', '03', '04', '05', '06', t_costruttiva, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [sezione_muraria, '01', '02', '03', '04', '05', '06', modulo, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [misure, '01', '02', '03', '04', '05', '06', superficie_analizzata, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                
                
                [provenienza_materiali, '01', '02', '03', '04', '05', '06', orientamento, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [uso_primario, '01', '02', '03', reimpiego, '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [materiali, '01', '02', lavorazione, '04',  consistenza,'06', '07', forma, '09', colore,'11',  impasto, '13', '14', posa_opera, '16', '17'],
                [label_laterizi,materiali_1, '02', lavorazione_1, '04',  consistenza_1,'06', '07', forma_1, '09', colore_1, '11', impasto_1, '13', '14', posa_opera_1, '16', '17'],
                [label_pietra, p_1, '02', p_2, '04',  p_3,'06', '07', p_4, '09', p_5, '11', taglio, '13', '14', p_7, '16', '17'],
                
                [note_materiali, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [n, tipo, '02', '03', consistenza_l,'05' , '06',inerti, '08','09' , colore_l, '11', spessore, '13', '14', rifinitura, '16', '17'],
                [label_legante, tipo_1, '02', '03', consistenza_2, '05', '06', inerti_4, '08', '09', colore_3, '11', spessore_5, '13', '14', rifinitura_6, '16', '17'],
                [note_legante, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				
				[uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
				[descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				[osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni_pietra, '01', '02', '03', '04', '05', campioni_mattone, '07', '08', '09', '10', '11', campioni_malta, '13', '14', '15', '16', '17'],
                
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (17, 4)),  # definizione
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (3, 5)),  # definizione
                ('SPAN', (4,5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 5 row
                ('SPAN', (0, 6), (6, 6)),  # definizione
                ('SPAN', (7,6), (17, 6)),  # definizione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 7), (6, 7)),  # definizione
                ('SPAN', (7,7), (17, 7)),  # definizione
                ('VALIGN', (0, 7), (17, 7), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 8), (6, 8)),  # definizione
                ('SPAN', (7,8), (17, 8)),  # definizione
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 6 row
                ('SPAN', (0, 9), (17, 9)),  # modo di formazione
                ('VALIGN', (0, 9), (17, 9), 'TOP'),

                # 7 row
                ('SPAN', (0, 10), (17, 10)),  # label componenti
                ('VALIGN', (0, 10), (17, 10), 'TOP'),

                ('SPAN', (0, 11), (6, 11)),  # label componenti
                ('SPAN', (7, 11), (17, 12)),  # label geologici
                ('SPAN', (0, 12), (3, 12)),  # label organici
                ('SPAN', (4, 12), (6, 12)),  # label artificiali
                ('VALIGN', (0, 11), (17, 12), 'TOP'),
                
                # 7 row
                ('SPAN', (0, 13), (17, 13)),  # label componenti
                ('VALIGN', (0, 13), (17, 13), 'TOP'),
                
                # 10 row
                ('SPAN', (0, 14), (2, 14)),  # label componenti
                ('SPAN', (3, 14), (4, 14)),  # label geologici
                ('SPAN', (5, 14), (7, 14)),  # label organici
                ('SPAN', (8, 14), (9, 14)),  # label artificiali
                ('SPAN', (10, 14), (11, 14)),  #  geologici
                ('SPAN', (12, 14), (14, 14)),  #  organici
                ('SPAN', (15, 14), (17, 14)),  #  artificiali
                ('VALIGN', (0, 14), (17, 14), 'TOP'),

                # 11-12 row
                ('SPAN', (0, 15), (0, 15)),  # label componenti
				('SPAN', (1, 15), (2, 15)),  # label componenti
                ('SPAN', (3, 15), (4, 15)),  # label geologici
                ('SPAN', (5, 15), (7, 15)),  # label organici
                ('SPAN', (8, 15), (9, 15)),  # label artificiali
                ('SPAN', (10, 15), (11, 15)),  #  geologici
                ('SPAN', (12, 15), (14, 15)),  #  organici
                ('SPAN', (15, 15), (17, 15)),  #  artificiali
                ('VALIGN', (0, 15), (17, 15), 'TOP'),

                # 13-14 row
                ('SPAN', (0, 16), (0, 16)),  # label componenti
				('SPAN', (1, 16), (2, 16)),  # label componenti
                ('SPAN', (3, 16), (4, 16)),  # label geologici
                ('SPAN', (5, 16), (7, 16)),  # label organici
                ('SPAN', (8, 16), (9, 16)),  # label artificiali
                ('SPAN', (10, 16), (11, 16)),  #  geologici
                ('SPAN', (12, 16), (14, 16)),  #  organici
                ('SPAN', (15, 16), (17, 16)),  #  artificiali
                ('VALIGN', (0, 16), (17, 16), 'TOP'),
                
                # 17-21 row
                ('SPAN', (0, 17), (17, 17)),  # descrizione
                ('VALIGN', (0, 17), (17, 17), 'TOP'),
                
                # 15 row
                ('SPAN', (0, 18), (0, 18)),  # label componenti
				('SPAN', (1, 18), (3, 18)),  # label componenti
                ('SPAN', (4, 18), (6, 18)),  # label geologici
                ('SPAN', (7, 18), (9, 18)),  # label organici
                ('SPAN', (10, 18), (11, 18)),  # label artificiali
                ('SPAN', (12, 18), (14, 18)),  #  geologici
                ('SPAN', (15, 18), (17, 18)),  #  organici
                ('VALIGN', (0, 18), (17, 18), 'TOP'),
				
				# 16 row
                ('SPAN', (0, 19), (0, 19)),  # label componenti
				('SPAN', (1, 19), (3, 19)),  # label componenti
                ('SPAN', (4, 19), (6, 19)),  # label geologici
                ('SPAN', (7, 19), (9, 19)),  # label organici
                ('SPAN', (10, 19), (11, 19)),  # label artificiali
                ('SPAN', (12, 19), (14, 19)),  #  geologici
                ('SPAN', (15, 19), (17, 19)),  #  organici
                ('VALIGN', (0, 19), (17, 19), 'TOP'),
				
				
				# 17-21 row
                ('SPAN', (0, 20), (17, 20)),  # descrizione
                ('VALIGN', (0, 20), (17, 20), 'TOP'),

                # 22-31 row
                ('SPAN', (0, 21), (5, 22)),    # uguale a
                ('SPAN', (0, 23), (5, 24)),    # gli si appoggia
                ('SPAN', (0, 25), (5, 26)),    # coperto da
                ('SPAN', (0, 27), (5, 28)),    # tagliato da
                ('SPAN', (0, 29), (5, 30)),    # riempito da
                ('SPAN', (6, 21), (11, 22)),   # si lega a
                ('SPAN', (6, 23), (11, 24)),   # si appoggia a
                ('SPAN', (6, 25), (11, 26)),   # copre
                ('SPAN', (6, 27), (11, 28)),   # taglia
                ('SPAN', (6, 29), (11, 30)),   # riempie
                ('SPAN', (12, 21), (12, 30)),  # label sequenza stratigrafica
                ('SPAN', (13, 21), (17, 25)),  # posteriore a
                ('SPAN', (13, 26), (17, 30)),  # uguale a
                ('VALIGN', (0, 21), (17, 30), 'TOP'),



                ('SPAN', (0, 31), (17, 31)),  # descrizione
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                # 32-34 row
                ('SPAN', (0, 32), (17, 32)),  # osservazioni
                ('VALIGN', (0, 32), (17, 32), 'TOP'),

                # 35-37 row
                ('SPAN', (0, 33), (17, 33)),  # interpretazione
                ('VALIGN', (0, 33), (17, 33), 'TOP'),

                # # 41-42 row
                
                # #29 row
                ('SPAN', (0, 34), (5, 34)),  # affidabilita stratigrafica
                ('SPAN', (6, 34), (11, 34)),  # direttore
                ('SPAN', (12, 34), (17, 34)),  # responsabile
                ('VALIGN', (0, 34), (17, 34), 'TOP'),
                
                
                ('SPAN', (0, 35), (17, 35)),  # elementi datanti
                ('VALIGN', (0, 35), (17, 35), 'TOP'),

                # #35 row
                # #29 row
                ('SPAN', (0, 36), (5, 36)),  # affidabilita stratigrafica
                ('SPAN', (6, 36), (11, 36)),  # direttore
                ('SPAN', (12, 36), (17, 36)),  # responsabile
                ('VALIGN', (0, 36), (17, 36), 'TOP'),
                #29 row
                ('SPAN', (0, 37), (17, 37)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 37), (17, 37), 'TOP'),

                ('SPAN', (0, 38), (17, 38)),  # affidabilita stratigrafica
                ('VALIGN', (0, 38), (17, 38), 'TOP'),
                
                ('SPAN', (0, 39), (8, 39)),  # affidabilita stratigrafica
                ('SPAN', (9, 39), (17, 39)),  # affidabilita stratigrafica
                ('VALIGN', (0, 39), (17, 39), 'TOP'),
                
                ('SPAN', (0, 40), (8, 40)),  # affidabilita stratigrafica
                ('SPAN', (9, 40), (17, 40)),  # affidabilita stratigrafica
                ('VALIGN', (0, 40), (17, 40), 'TOP'),        

                
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None

            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)

            return t    
    
    def create_sheet_de(self): #scheda us in stile ICCD Italiano
        self.unzip_rapporti_stratigrafici_de()
        self.cap_rapporti_for_sheet('de')
        self.unzip_documentazione_de()

        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 7
        styNormal.fontName='Cambria'
        styNormal.alignment = 0  # LEFT

        styleSheet = getSampleStyleSheet()
        styNormal2 = styleSheet['Normal']
        styNormal2.spaceBefore = 20
        styNormal2.spaceAfter = 20
        styNormal2.fontSize = 7
        styNormal2.fontName='Cambria'
        styNormal2.alignment = 0  # LEFT
        
        
        styleSheet = getSampleStyleSheet()
        styL = styleSheet['Normal']
        styL.spaceBefore = 20
        styL.spaceAfter = 20
        styL.fontSize = 2
        styL.fontName='Cambria'
        styL.alignment = 1
        
        
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 7
        styDescrizione.fontName='Cambria'
        styDescrizione.alignment = 4  # Justified

        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.fontName='Cambria'
        styUnitaTipo.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti. rowHeights=0.5
        styTitoloComponenti.fontSize = 7
        styTitoloComponenti.fontName='Cambria'
        styTitoloComponenti.alignment = 1  # CENTER

        styleSheet = getSampleStyleSheet()
        styVerticale = styleSheet['Normal']
        styVerticale.spaceBefore = 20
        styVerticale.spaceAfter = 20
        styVerticale.fontSize = 7
        styVerticale.fontName='Cambria'
        styVerticale.alignment = 1  # CENTER
        styVerticale.leading=8

        #format labels

        #0-1 row Unita tipo, logo, n. catalogo generale, n. catalogo internazionale
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)

        logo.drawHeight = 2 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2 * inch
        logo.hAlign = 'CENTER'
        lst = []
        lst2=[]
        lst.append(logo)
        if not _is_masonry(self.unita_tipo):
            unita_tipo = Paragraph(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = Paragraph("<b>CambriaNTWORTLICHE STELLE</b><br/>"+self.escape_html(self.cod_ente_schedatore), styNormal)
            #label_catalogo_internazionale = Paragraph("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = Paragraph(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = Paragraph(str(self.n_catalogo_internazionale), styNormal)
            sop =  Paragraph("<b>ZUSTÄNDIGE AUFSICHTSBEHÖRDE FÜR DEN SCHUTZ</b><br/>" +self.escape_html(self.soprintendenza), styNormal)
            #2-3 row

            sito = Paragraph("<b>LOKALITÄT</b><br/>" + self.escape_html(self.sito), styNormal)
            #anno_di_scavo = Paragraph("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = Paragraph("<b>FLÄCHE/GEBÄUDE/STRUKTUR</b><br/>" + self.escape_html(self.area)+'/'+self.escape_html(self.struttura),styNormal)
            
            else:
                area = Paragraph("<b>FLÄCHE/GEBÄUDE/STRUKTUR</b><br/>" + self.escape_html(self.area),styNormal)
            
            saggio = Paragraph("<b>AUFSATZ</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = Paragraph("<b>UMWELT</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = Paragraph("<b>POSITION IM UMFELD</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = Paragraph("<b>SECTOR</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = Paragraph("<b>PLATZ</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = Paragraph("<b>ELEVATION</b><br/>min: " + self.escape_html(self.quota_min) + "<br/>max: "+self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = Paragraph("<b>NUMMER/IDENTIFIKATIONSCODE DER STRATIGRAPHISCHEN EINHEIT</b><br/>"+ self.escape_html(self.us), styNormal)
            label_sas = Paragraph("<b>NUMMER/IDENTIFIZIERUNGSCODE DES STRATIGRAPHISCHEN AUFSATZES/GEBÄUDES/DER STRUKTUR/DER FUNERÄREN ABLAGERUNG DER REFERENZ</b><br/>", styNormal)
            
            if self.formazione and 'natürlich' in self.formazione.lower():
                label_NAT = Paragraph("<i>NAT.</i><br/>X", styNormal)
                label_ART = Paragraph("<i>KÜN.</i>", styNormal)
            elif self.formazione:
                label_NAT = Paragraph("<i>NAT.</i>", styNormal)
                label_ART = Paragraph("<i>KÜN.</i><br/>X", styNormal)
            else:    
                label_NAT = Paragraph("<i>NAT.</i><br/>", styNormal)
                label_ART = Paragraph("<i>KÜN.</i>",  styNormal) 
            

            piante = Paragraph("<b>PFLAZEN</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = Paragraph("<b>SEKTIONEN</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = Paragraph("<b>PROSPEKTE</b><br/>"+ self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = Paragraph("<b>FOTO</b><br/>"+ self.escape_html(self.foto_iccd), styNormal)            #manca valore

            tabelle_materiali = Paragraph("<b>REFERENZEN MATERIALTABELLEN<br/><br/>RA</b>:"+ self.escape_html(self.ref_ra), styNormal)  #manca valore

            #5 row

            d_stratigrafica = Paragraph("<b>DEFINITION UND POSITION</b><br/>Stratigraphische Definition: " + self.escape_html(self.d_stratigrafica)+"<br/>Interpretierende Definition: "+self.escape_html(self.d_interpretativa), styNormal)

            #6 row

            criteri_distinzione = Paragraph("<b>UNTERSCHEIDUNGSKRITERIEN</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            modo_formazione = Paragraph("<b>AUSBILDUNGSMODUS</b><br/>" + self.escape_html(self.modo_formazione), styNormal)

            #8-9 row


            organici, inorganici= self.unzip_componenti()
            inclusi = ''
            for i in (_parse_list(self.inclusi)):
                if inclusi == '':
                    try:
                        inclusi += str(i[0])
                    except:
                        pass
                else:
                    try:
                        inclusi += ', ' + str(i[0])
                    except:
                        pass

            label_componenti = Paragraph("<b>KOMPONENTEN</b>",styVerticale)

            label_inorganici = Paragraph("<i>INORGANIK</i>",styTitoloComponenti) #inorganici
            label_organici = Paragraph("<i>ORGANIK</i>", styTitoloComponenti) #organici
            #label_artificiali = Paragraph("<i>INORGANICI</i>", styTitoloComponenti) #inclusi

            comp_organici = Paragraph(self.escape_html(organici), styNormal) #organici
            comp_inorganici = Paragraph(self.escape_html(inorganici), styNormal)  #geologici
            #inclusi = Paragraph(inclusi, styNormal)  #artificiali

            #10 row

            consistenza = Paragraph("<b>KONSISTENZ</b><br/>" + self.escape_html(self.consistenza), styNormal)
            colore = Paragraph("<b>FARBE</b><br/>" + self.escape_html(self.colore), styNormal)
            #misure = ''                 # manca valore
            if bool(self.lunghezza_max) and bool(self.larghezza_media) and bool(self.altezza_max):
                misure = Paragraph("<b>MASSNAHMEN</b><br/>" + 'Länge '+ self.escape_html(self.lunghezza_max) + ' x '+ 'Breite ' + self.escape_html(self.larghezza_media) + ' x '+ 'Dicke ' + self.escape_html(self.altezza_max) + 'm', styNormal)
            elif bool(self.lunghezza_max) and bool(self.larghezza_media) and not bool(self.altezza_max):
                misure = Paragraph("<b>MASSNAHMEN</b><br/>" + 'Länge ' + self.escape_html(self.lunghezza_max) + ' x '+ 'Breite '+ self.escape_html(self.larghezza_media) + 'm', styNormal)
            
            else:
                misure = Paragraph("<b>MASSNAHMEN</b><br/>", styNormal)



            #11 row

            stato_conservazione = Paragraph("<b>ERHALTUNGSZUSTAND</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)

            #12 row

            descrizione = Paragraph("<b>BESCHREIBUNG</b><br/>" + self.escape_html(self.descrizione), styDescrizione)

            #13-22 row

            si_lega_a = Paragraph("<b>BINDET AN</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = Paragraph("<b>ENTSPRICHT</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = Paragraph("<b>LIEGT ÜBER</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = Paragraph("<b>LIEGT UNTER</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = Paragraph("<b>VERFÜLLT</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = Paragraph("<b>WIRD VERFÜLLT DURCH</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = Paragraph("<b>SCHNEIDET</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = Paragraph("<b>WIRD GESCHNITTEN</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = Paragraph("<b>STÜTZT SICH AUF</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = Paragraph("<b>WIRD GESTÜZT VON</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = Paragraph("<b>S<br/>T<br/>R<br/>A<br/>T<br/>I<br/>G<br/>R<br/>A<br/>F<br/>I<br/>S<br/>C<br/>H<br/>E<br/><br/> F<br/>O<br/>L<br/>G<br/>E</b>", styVerticale)

            posteriore_a = Paragraph("<b>REAR</b><br/>" + self.escape_html(self.copre) +"<br/>" + self.escape_html(self.riempie) +"<br/>"+  self.escape_html(self.taglia)+ "<br/>" +   self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = Paragraph("<b>FRONT</b><br/>"+ self.escape_html(self.coperto_da) +"<br/>"+  self.escape_html(self.riempito_da) +"<br/>"+ self.escape_html(self.tagliato_da) +  "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            #23 row

            osservazioni = Paragraph("<b>BEOBACHTUNGEN</b><br/>" + self.escape_html(self.osservazioni), styDescrizione)

            #24 row

            interpretazione = Paragraph("<b>INTERPRETATION</b><br/>" + self.escape_html(self.interpretazione), styDescrizione)

            #25 row

            elementi_datanti = Paragraph("<b>ELEMENTEN DATEN</b><br/>" + self.escape_html(self.elem_datanti), styDescrizione)

            #26 row

            datazione_ipotesi = Paragraph("<b>DATEN</b><br/>" + self.escape_html(self.datazione), styNormal)
            periodo_o_fase = Paragraph("<b>PERIODE ODER PHASE</b><br/>Anfangszeit: "+self.escape_html(self.periodo_iniziale)+"<br/>Anfangsphase: "+self.escape_html(self.fase_iniziale)+"<br/>Letzte Periode: "+self.escape_html(self.periodo_finale)+"<br/>Endphase: "+self.escape_html(self.fase_finale), styNormal)

            #27 row

            dati_quantitativi = Paragraph("<b>QUANTITATIVE DATEN DER BEFUNDE</b><br/>" + self.escape_html(inclusi), styNormal)

            #28 row

            campioni_list = _parse_list(self.campioni)
            campioni = ''
            for i in (_parse_list(self.campioni)):
                if campioni == '':
                    try:
                        campioni += str(i[0])
                    except:
                        pass
                else:
                    try:
                        campioni += ', ' + str(i[0])
                    except:
                        pass
            campioni = Paragraph("<b>BEISPIEL</b><br/>" + self.escape_html(campioni), styNormal)
            flottazione = Paragraph("<b>FLOTATION</b><br/>" + self.escape_html(self.flottazione), styNormal)
            setacciatura = Paragraph("<b>SEPARATION</b><br/>" + self.escape_html(self.setacciatura), styNormal)

            #28 row

            affidabilita = Paragraph("<b>STRATIGRAPHISCHE SICHERHEIT</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = Paragraph("<b>WISSENSCHAFTLICHER LEITER DER UNTERSUCHUNGEN</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = Paragraph("<b>CambriaNTWORTLICH FÜR DIE ZUSAMMENSTELLUNG IM FELD</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = Paragraph("<b>CambriaNTWORTLICH FÜR DIE NACHARBEIT</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = Paragraph("<b>DATUM FELDARBEIT</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = Paragraph("<b>ÜBERARBEITUNGSDATUM</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = Paragraph("<b>AKTIVITÄTEN</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  Paragraph("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema
            cell_schema = [
                
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '04' , '06', settore, '08', quadrato, '10', quote, '12', '13', label_NAT, '15', label_ART, '17'],
                [piante, '01', prospetti, '03', sezioni, '05', '06',foto, '08', '09', '10', tabelle_materiali, '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [modo_formazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [ label_organici, '01','02', '03', '04', '05', '06', '07', '08', label_inorganici, '10', '11','12' , '13', '14', '15', '16', '17'],
                [label_componenti, comp_organici, '02', '03', '04', '05', '06', '07', '08', comp_inorganici, '10', '11', '12', '13', '14', '15', '16', '17'],
                [consistenza, '01', '02', '03', '04', '05', colore, '07', '08', '09', '10', '11', misure, '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [dati_quantitativi, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni, '01', '02', '03', '04', '05', flottazione, '07', '08', '09', '10', '11', setacciatura, '13', '14', '15', '16', '17'],
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
               
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (13, 4)),  # definizione
                ('SPAN', (14, 4), (15, 4)),  # definizione
                ('SPAN', (16, 4), (17, 4)),  # definizione        
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (1, 5)),  # definizione
                ('SPAN', (2,5), (3, 5)),  # definizione
                ('SPAN', (4, 5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 6 row
                ('SPAN', (0, 6), (17, 6)),  # modo di formazione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),

                # 7 row
                ('SPAN', (0, 7), (17, 7)),  # label componenti
                ('VALIGN', (0, 7), (17, 7), 'TOP'),

                # 8 row
                ('SPAN', (0, 8), (17, 8)),  # consistenza
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 9-10 row
                
                ('SPAN', (0, 9), (8, 9)),  # consistenza
                ('SPAN', (9, 9), (17, 9)),  # consistenza
                ('SPAN', (0, 10), (0, 10)),  # consistenza
                ('SPAN', (1, 10), (8, 10)),  # consistenza
                ('SPAN', (9, 10), (17, 10)),  # consistenza
                ('VALIGN', (0, 9), (17, 10), 'TOP'),
                
                
                
                
                # 11 row
                ('SPAN', (0, 11), (5, 11)),  # stato di conservazione
                ('SPAN', (6, 11), (11, 11)),  # stato di conservazione
                ('SPAN', (12, 11), (17, 11)),  # stato di conservazione
                ('VALIGN', (0, 11), (17, 11), 'TOP'),

                # 12 row
                ('SPAN', (0, 12), (17, 12)),  # descrizione
                ('VALIGN', (0, 12), (17, 12), 'TOP'),

                # 13-22 row
                ('SPAN', (0, 13), (5, 14)),    # uguale a
                ('SPAN', (0, 15), (5, 16)),    # gli si appoggia
                ('SPAN', (0, 17), (5, 18)),    # coperto da
                ('SPAN', (0, 19), (5, 20)),    # tagliato da
                ('SPAN', (0, 21), (5, 22)),    # riempito da
                ('SPAN', (6, 13), (11, 14)),   # si lega a
                ('SPAN', (6, 15), (11, 16)),   # si appoggia a
                ('SPAN', (6, 17), (11, 18)),   # copre
                ('SPAN', (6, 19), (11, 20)),   # taglia
                ('SPAN', (6, 21), (11, 22)),   # riempie
                ('SPAN', (12, 13), (12, 22)),  # label sequenza stratigrafica
                ('SPAN', (13, 13), (17, 17)),  # posteriore a
                ('SPAN', (13, 18), (17, 22)),  # uguale a
                ('VALIGN', (0, 13), (17, 22), 'TOP'),

                # 23 row
                ('SPAN', (0, 23), (17, 23)),  # DESCRIZIONE
                ('VALIGN', (0, 23), (17, 23), 'TOP'),

                # 24 row
                ('SPAN', (0, 24), (17, 24)),  # OSSERVAZIONI
                ('VALIGN', (0, 24), (17, 24), 'TOP'),

                # 25 row

                ('SPAN', (0, 25), (17, 25)),  # INTERPRETAZIONI
                ('VALIGN', (0, 25), (17, 25), 'TOP'),

                #26 row

                ('SPAN', (0, 26), (5, 26)),  # datazione
                ('SPAN', (6, 26), (11, 26)),  # periodo o fase
                ('SPAN', (12, 26), (17, 26)),  # ATTIVITA
                ('VALIGN', (0, 26), (17, 26), 'TOP'),

                # #27 row

                ('SPAN', (0, 27), (17, 27)),  # elementi datanti
                ('VALIGN', (0, 27), (17, 27), 'TOP'),

                ('SPAN', (0, 28), (17, 28)),  # elementi datanti
                ('VALIGN', (0, 28), (17, 28), 'TOP'),
                
                #28 row
                ('SPAN', (0, 29), (5, 29)),  # campionature
                ('SPAN', (6, 29), (11, 29)),  # flottazione
                ('SPAN', (12, 29), (17, 29)),  # setacciatura
                ('VALIGN', (0, 29), (17, 29), 'TOP'),

                #29 row
                ('SPAN', (0, 30), (17, 30)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 30), (17, 30), 'TOP'),

                ('SPAN', (0, 31), (17, 31)),  # affidabilita stratigrafica
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                
                ('SPAN', (0, 32), (8, 32)),  # affidabilita stratigrafica
                ('SPAN', (9, 32), (17, 32)),  # affidabilita stratigrafica
                ('VALIGN', (0, 32), (17, 32), 'TOP'),
                
                ('SPAN', (0, 33), (8, 33)),  # affidabilita stratigrafica
                ('SPAN', (9, 33), (17, 33)),  # affidabilita stratigrafica
                ('VALIGN', (0, 33), (17, 33), 'TOP'),               
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None
            
            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
            lst.append(logo)
            
            return t
        else:
            unita_tipo = Paragraph(self.escape_html(self.unita_tipo), styUnitaTipo)
            label_ente_responsabile = Paragraph("<b>CambriaNTWORTLICHE STELLE</b><br/>"+self.escape_html(self.cod_ente_schedatore), styNormal)
            #label_catalogo_internazionale = Paragraph("<b>N° CATALOGO INTERNAZIONALE</b>", styNormal)
            ente_responsabile = Paragraph(self.escape_html(self.n_catalogo_generale), styNormal)
            #catalogo_internazionale = Paragraph(str(self.n_catalogo_internazionale), styNormal)
            sop =  Paragraph("<b>ZUSTÄNDIGE AUFSICHTSBEHÖRDE FÜR DEN SCHUTZ</b><br/>" +self.escape_html(self.soprintendenza), styNormal)
            #2-3 row

            sito = Paragraph("<b>LOKALITÄT</b><br/>" + self.escape_html(self.sito), styNormal)
            #anno_di_scavo = Paragraph("<b>ANNO</b><br/>" + self.anno_scavo, styNormal)
            if self.struttura!='':
            
                area = Paragraph("<b>FLÄCHE/GEBÄUDE/STRUKTUR</b><br/>" + self.escape_html(self.area)+'/'+self.escape_html(self.struttura),styNormal)
            
            else:
                area = Paragraph("<b>FLÄCHE/GEBÄUDE/STRUKTUR</b><br/>" + self.escape_html(self.area),styNormal)
            
            saggio = Paragraph("<b>AUFSATZ</b><br/>" + self.escape_html(self.saggio), styNormal)
            ambiente = Paragraph("<b>UMWELT</b><br/>" + self.escape_html(self.ambient), styNormal)
            posizione = Paragraph("<b>POSITION IM UMFELD</b><br/>" + self.escape_html(self.posizione), styNormal)
            settore = Paragraph("<b>SECTOR</b><br/>" + self.escape_html(self.settore), styNormal)
            quadrato = Paragraph("<b>PLATZ</b><br/>" + self.escape_html(self.quad_par), styNormal)
            quote = Paragraph("<b>ELEVATION</b><br/>min: " + self.escape_html(self.quota_min) + "<br/>max: "+self.escape_html(self.quota_max), styNormal)
            label_unita_stratigrafica = Paragraph("<b>NUMMER/IDENTIFIKATIONSCODE DER STRATIGRAPHISCHEN EINHEIT</b><br/>"+ self.escape_html(self.us), styNormal)
            label_sas = Paragraph("<b>NUMMER/IDENTIFIZIERUNGSCODE DES STRATIGRAPHISCHEN AUFSATZES/GEBÄUDES/DER STRUKTUR/DER FUNERÄREN ABLAGERUNG DER REFERENZ</b><br/>", styNormal)
            
           

            piante = Paragraph("<b>PFLAZEN</b><br/>" + self.escape_html(self.piante_iccd), styNormal)
            sezioni = Paragraph("<b>SEKTIONEN</b><br/>" + self.escape_html(self.sezioni_iccd), styNormal)
            prospetti = Paragraph("<b>PROSPEKTE</b><br/>"+ self.escape_html(self.prospetti_iccd), styNormal)                    #manca valore
            foto = Paragraph("<b>FOTO</b><br/>"+ self.escape_html(self.foto_iccd), styNormal)            #manca valore

           

            t_muraria = Paragraph("<b>TYPOLOGIE DER ARBEIT</b><br/>"+ self.escape_html(self.tipologia_opera), styNormal)
            t_costruttiva = Paragraph("<b>KONSTRUKTIONSTECHNIK</b><br/>"+ self.escape_html(self.tecnica_muraria_usm), styNormal)
            sezione_muraria = Paragraph("<b>MAUERWERKSABSCHNITT</b><br/>"+ self.escape_html(self.sezione_muraria), styNormal)
            
            modulo = Paragraph("<b>MODUL</b><br/>"+ self.escape_html(self.modulo_usm), styNormal)
            
            
            if bool(self.lunghezza_usm) and bool(self.altezza_usm):
                misure = Paragraph("<b>MASSNAHMEN</b><br/>" + 'Länge '+ self.escape_html(self.lunghezza_usm) + ' x '+ 'Breite ' + self.escape_html(self.altezza_usm) + 'm', styNormal)
            elif bool(self.lunghezza_usm) and  not bool(self.altezza_usm):
                misure = Paragraph("<b>MASSNAHMEN</b><br/>" + 'Länge ' + self.escape_html(self.lunghezza_usm) + 'm', styNormal)
            elif bool(self.altezza_usm) and  not bool(self.lunghezza_usm):
                misure = Paragraph("<b>MASSNAHMEN</b><br/>" + 'Breite ' + self.escape_html(self.altezza_usm) + 'm', styNormal)
            else:
                misure = Paragraph("<b>MASSNAHMEN</b><br/>", styNormal)

            superficie_analizzata = Paragraph("<b>ANALYSIERTE OBERFLÄCHE</b><br/>"+ self.escape_html(self.superficie_analizzata), styNormal)
            
            d_stratigrafica = Paragraph("<b>DEFINITION UND POSITION</b><br/>" + self.escape_html(self.d_stratigrafica)+"<br/>"+self.escape_html(self.d_interpretativa), styNormal)
            

            #6 row

            criteri_distinzione = Paragraph("<b>UNTERSCHEIDUNGSKRITERIEN</b><br/>" + self.escape_html(self.criteri_distinzione), styNormal)

            #7 row

            provenienza_materiali = Paragraph("<b>HERKUNFT DER MATERIALIEN</b><br/>"+self.escape_html(self.provenienza_materiali_usm),styNormal2)
            
            uso_primario = Paragraph("<b>PRIMÄRER GEBRAUCH</b><br/>" + self.escape_html(self.uso_primario_usm),styNormal2)
            
            reimpiego = Paragraph("<b>WIEDERVERWENDEN</b><br/>"+self.escape_html(self.reimp), styNormal2)

            orientamento = Paragraph("<b>ORIENTIERUNG</b><br/>"+self.escape_html(self.orientamento), styNormal)
            
            #8-9 row
            stato_conservazione = Paragraph("<b>ERHALTUNGSZUSTAND</b><br/>" + self.escape_html(self.stato_di_conservazione), styNormal)

            
           
            label_laterizi = Paragraph("<b>LATERIZI</b>", styVerticale)
            materiali = Paragraph("<b>MATERIALIEN</b><br/>", styNormal)
            lavorazione = Paragraph("<b>CambriaRBEITUNG</b><br/>",  styNormal)
            consistenza = Paragraph("<b>KONSISTENZ</b><br/>", styNormal)
            forma = Paragraph("<b>FORM</b><br/>", styNormal)
            colore = Paragraph("<b>FARBE</b><br/>", styNormal)
            impasto = Paragraph("<b>PAST</b><br/>", styNormal)
            posa_opera= Paragraph("<b>INSTALLIERUNG</b><br/>", styNormal)
            
            
            materiali_1 = Paragraph(self.escape_html(self.materiali_lat), styNormal)
            lavorazione_1 = Paragraph(self.escape_html(self.lavorazione_lat), styNormal)
            consistenza_1 = Paragraph(self.escape_html(self.consistenza_lat), styNormal)
            forma_1 = Paragraph(self.escape_html(self.forma_lat), styNormal)
            colore_1 = Paragraph(self.escape_html(self.colore_lat), styNormal)
            impasto_1 = Paragraph(self.escape_html(self.impasto_lat), styNormal)
            posa_opera_1 = Paragraph(self.escape_html(self.posa_opera), styNormal)
            #taglio_l = Paragraph(self.taglio_p,styNormal)
            label_pietra = Paragraph("<b>LITHIK</b>", styVerticale)
            p_1 = Paragraph(self.escape_html(self.materiale_p), styNormal)
            p_2 = Paragraph(self.escape_html(self.lavorazione), styNormal)
            p_3 = Paragraph(self.escape_html(self.consistenza_p), styNormal)
            p_4 = Paragraph(self.escape_html(self.forma_p), styNormal)
            p_5 = Paragraph(self.escape_html(self.colore_p), styNormal)
            taglio= Paragraph("<b>SCHNITT</b><br/>"+ self.escape_html(self.taglio_p), styNormal)
            p_7 = Paragraph(self.escape_html(self.posa_opera_p), styNormal)
            
            #12 row
            n=Paragraph('',styNormal)
            
            tipo = Paragraph("<b>TYP</b><br/>", styNormal)
            consistenza_l = Paragraph("<b>CKONSISTENZ</b><br/>",  styNormal)
            colore_l = Paragraph("<b>FARBE</b><br/>", styNormal)
            inerti = Paragraph("<b>INERTS</b><br/>", styNormal)
            spessore = Paragraph("<b>DICHTE</b><br/>", styNormal)
            rifinitura = Paragraph("<b>ENDE</b><br/>", styNormal)
            
            label_legante= Paragraph("<b>HINWEISE</b>", styVerticale)
            tipo_1 = Paragraph(self.escape_html(self.tipo_legante_usm), styNormal)
            consistenza_2 = Paragraph(self.escape_html(self.cons_legante), styNormal)
            colore_3 =Paragraph(self.escape_html(self.col_legante),styNormal)
            inerti_4 =Paragraph(self.escape_html(self.aggreg_legante),styNormal)
            spessore_5 = Paragraph(self.escape_html(self.spessore_usm), styNormal)
            rifinitura_6 = Paragraph(self.escape_html(self.rifinitura_usm), styNormal)
            
            note_legante = Paragraph("<b>BINDERSPEZIFISCHE HINWEISE</b><br/>" , styDescrizione)
            note_materiali = Paragraph("<b>BESONDERE HINWEISE ZU WERKSTOFFEN</b><br/>" , styDescrizione)
            

            #13-22 row

            si_lega_a = Paragraph("<b>BINDET AN</b><br/>" + self.escape_html(self.si_lega_a), styNormal)
            uguale_a = Paragraph("<b>ENTSPRICHT</b><br/>" + self.escape_html(self.uguale_a), styNormal)
            copre = Paragraph("<b>LIEGT ÜBER</b><br/>" + self.escape_html(self.copre), styNormal)
            coperto_da = Paragraph("<b>LIEGT UNTER</b><br/>" + self.escape_html(self.coperto_da), styNormal)
            riempie = Paragraph("<b>VERFÜLLT</b><br/>" + self.escape_html(self.riempie), styNormal)
            riempito_da = Paragraph("<b>WIRD VERFÜLLT DURCH</b><br/>" + self.escape_html(self.riempito_da), styNormal)
            taglia = Paragraph("<b>SCHNEIDET</b><br/>" + self.escape_html(self.taglia), styNormal)
            tagliato_da = Paragraph("<b>WIRD GESCHNITTEN</b><br/>" + self.escape_html(self.tagliato_da), styNormal)
            si_appoggia_a = Paragraph("<b>STÜTZT SICH AUF</b><br/>" + self.escape_html(self.si_appoggia_a), styNormal)
            gli_si_appoggia = Paragraph("<b>WIRD GESTÜZT VON</b><br/>" + self.escape_html(self.gli_si_appoggia), styNormal)

            label_sequenza_stratigrafica = Paragraph("<b>S<br/>T<br/>R<br/>A<br/>T<br/>I<br/>G<br/>R<br/>A<br/>F<br/>I<br/>S<br/>C<br/>H<br/>E<br/><br/> F<br/>O<br/>L<br/>G<br/>E</b>", styVerticale)

            posteriore_a = Paragraph("<b>REAR</b><br/>" + self.escape_html(self.copre) +"<br/>" + self.escape_html(self.riempie) +"<br/>"+  self.escape_html(self.taglia)+ "<br/>" +   self.escape_html(self.si_appoggia_a), styNormal)               # manca valore
            anteriore_a = Paragraph("<b>FRONT</b><br/>"+ self.escape_html(self.coperto_da) +"<br/>"+  self.escape_html(self.riempito_da) +"<br/>"+ self.escape_html(self.tagliato_da) +  "<br/>" + self.escape_html(self.gli_si_appoggia), styNormal)                 # manca valore

            descrizione = Paragraph("<b>DESCRIPTION</b><br/>" + self.escape_html(self.descrizione), styDescrizione)

            osservazioni = Paragraph("<b>BEOBACHTUNGEN</b><br/>" + self.escape_html(self.osservazioni), styDescrizione)

            #24 row

            interpretazione = Paragraph("<b>INTERPRETATION</b><br/>" + self.escape_html(self.interpretazione), styDescrizione)

            campioni_malta = Paragraph("<b>MEISTER MALTA</b><br/>"+ self.escape_html(self.campioni_malta_usm), styNormal)
            campioni_mattone = Paragraph("<b>MEISTER LATERIZI</b><br/>"+ self.escape_html(self.campioni_mattone_usm), styNormal)
            campioni_pietra = Paragraph("<b>MEISTER LITHIK</b><br/>"+ self.escape_html(self.campioni_pietra_usm), styNormal)

            elementi_datanti = Paragraph("<b>ELEMENTEN DATEN</b><br/>" + self.escape_html(self.elem_datanti), styDescrizione)

            #26 row

            datazione_ipotesi = Paragraph("<b>DATEN</b><br/>" + self.escape_html(self.datazione), styNormal)
            periodo_o_fase = Paragraph("<b>PERIODE ODER PHASE</b><br/>Anfangszeit: "+self.escape_html(self.periodo_iniziale)+"<br/>Anfangsphase: "+self.escape_html(self.fase_iniziale)+"<br/>Letzte Periode: "+self.escape_html(self.periodo_finale)+"<br/>Endphase: "+self.escape_html(self.fase_finale), styNormal)

            affidabilita = Paragraph("<b>STRATIGRAPHISCHE SICHERHEIT</b><br/>" + self.escape_html(self.affidabilita), styNormal)
            direttore = Paragraph("<b>WISSENSCHAFTLICHER LEITER DER UNTERSUCHUNGEN</b><br/>" + self.escape_html(self.direttore_us), styNormal)
            responsabile2 = Paragraph("<b>CambriaNTWORTLICH FÜR DIE ZUSAMMENSTELLUNG IM FELD</b><br/>" + self.escape_html(self.schedatore), styNormal)
            responsabile = Paragraph("<b>CambriaNTWORTLICH FÜR DIE NACHARBEIT</b><br/>" + self.escape_html(self.responsabile_us), styNormal)
            data_rilievo = Paragraph("<b>DATUM FELDARBEIT</b><br/>" + self.escape_html(self.data_rilevazione), styNormal)
            data_rielaborazione = Paragraph("<b>ÜBERARBEITUNGSDATUM</b><br/>" + self.escape_html(self.data_rielaborazione), styNormal)
            attivita = Paragraph("<b>AKTIVITÄTEN</b><br/>" + self.escape_html(self.attivita), styNormal)
            licenza =  Paragraph("<b>MIBACT- ICCD_licenza CC BY-SA 4.0_Creative Commons Attribution-ShareAlike 4.0 International</b>",styL)
            # schema

            # schema
            cell_schema = [
                # 00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                [unita_tipo, '01' , label_ente_responsabile, '03', '04', '05', '06', '07' , '08', '09', '10', label_unita_stratigrafica, '12', '13', '14', '15', '16', '17'],
                ['00', '01', sop, '03', '04' , '05', '06','07' , '08','09', '10', label_sas, '12', '13', '14', '15', '16', '17'],
                [sito, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [area, '01', '02', '03', '04', '05' , '06', '07', '08', '09', '10', saggio, '12', '13', '14', '15', '16', '17'],
                [ambiente, '01', '02', '03', posizione, '04' , '06', settore, '08', quadrato, '10', quote, '12', '13', '14', '15', '16', '17'],
                [piante, '01','02' , '03', prospetti, '05', '06',sezioni, '08', '09', '10', foto, '12', '13', '14', '15', '16', '17'],
                [t_muraria, '01', '02', '03', '04', '05', '06', t_costruttiva, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [sezione_muraria, '01', '02', '03', '04', '05', '06', modulo, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [misure, '01', '02', '03', '04', '05', '06', superficie_analizzata, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [d_stratigrafica, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [criteri_distinzione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                
                
                [provenienza_materiali, '01', '02', '03', '04', '05', '06', orientamento, '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [uso_primario, '01', '02', '03', reimpiego, '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [stato_conservazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [materiali, '01', '02', lavorazione, '04',  consistenza,'06', '07', forma, '09', colore,'11',  impasto, '13', '14', posa_opera, '16', '17'],
                [label_laterizi,materiali_1, '02', lavorazione_1, '04',  consistenza_1,'06', '07', forma_1, '09', colore_1, '11', impasto_1, '13', '14', posa_opera_1, '16', '17'],
                [label_pietra, p_1, '02', p_2, '04',  p_3,'06', '07', p_4, '09', p_5, '11', taglio, '13', '14', p_7, '16', '17'],
                
                [note_materiali, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [n, tipo, '02', '03', consistenza_l,'05' , '06',inerti, '08','09' , colore_l, '11', spessore, '13', '14', rifinitura, '16', '17'],
                [label_legante, tipo_1, '02', '03', consistenza_2, '05', '06', inerti_4, '08', '09', colore_3, '11', spessore_5, '13', '14', rifinitura_6, '16', '17'],
                [note_legante, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				
				[uguale_a, '01', '02', '03', '04', '05', si_lega_a, '07', '08', '09', '10', '11', label_sequenza_stratigrafica, posteriore_a, '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [gli_si_appoggia, '01', '02', '03', '04', '05', si_appoggia_a, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [coperto_da, '01', '02', '03', '04', '05', copre, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', anteriore_a , '14', '15', '16', '17'],
                [tagliato_da, '01', '02', '03', '04', '05', taglia, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [riempito_da, '01', '02', '03', '04', '05', riempie, '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
				[descrizione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
				[osservazioni, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [interpretazione, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                
                [datazione_ipotesi, '01', '02', '03', '04', '05', periodo_o_fase, '07', '08', '09', '10', '11', attivita, '13', '14', '15', '16', '17'],
                [elementi_datanti, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [campioni_pietra, '01', '02', '03', '04', '05', campioni_mattone, '07', '08', '09', '10', '11', campioni_malta, '13', '14', '15', '16', '17'],
                
                [affidabilita, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [direttore, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rilievo, '01', '02', '03', '04', '05', '06', '07', '08', responsabile, '10', '11', '12', '13', '14', '15', '16', '17'],
                [data_rielaborazione, '01', '02', '03', '04', '05', '06', '07', '08', responsabile2, '10', '11', '12', '13', '14', '15', '16', '17'],
                ]

            # table style
            table_style = [
                ('GRID', (0, 0), (-1, -1), 0.3, colors.black),
                # 0 row
                ('SPAN', (0, 0), (1, 1)),  # unita tipo
                ('VALIGN', (0, 0), (1, 1), 'MIDDLE'),

                ('SPAN', (2, 0), (10, 0)),  # label n. catalogo generale
                ('SPAN', (11, 0), (17, 0)),  # label n. catalogo internazionale
                ('VALIGN', (2, 0), (12,1), 'TOP'),

                # 1 row
                ('SPAN', (2, 1), (10, 1)),  # n. catalogo generale
                ('SPAN', (11, 1), (17, 1)),  # catalogo internazionale
                ('VALIGN', (2, 0), (17, 1), 'TOP'),

                # 2 row
                ('SPAN', (0, 2), (17, 2)),  # sito
                
                ('VALIGN', (0, 2), (17, 2), 'TOP'),

                # 3 row
                ('SPAN', (0, 3), (10, 3)),  # piante
                ('SPAN', (11, 3), (17, 3)),  # sezioni
                ('VALIGN', (0, 3), (17, 3), 'TOP'),

                # 4 row
                ('SPAN', (0, 4), (3, 4)),  # definizione
                ('SPAN', (4, 4), (6, 4)),  # definizione
                ('SPAN', (7, 4), (8, 4)),  # definizione
                ('SPAN', (9, 4), (10, 4)),  # definizione
                ('SPAN', (11, 4), (17, 4)),  # definizione
                ('VALIGN', (0, 4), (17, 4), 'TOP'),

                # 5 row
                ('SPAN', (0, 5), (3, 5)),  # definizione
                ('SPAN', (4,5), (6, 5)),  # definizione
                ('SPAN', (7, 5), (10, 5)),  # definizione
                ('SPAN', (11, 5), (17, 5)),  # definizione
                ('VALIGN', (0, 5), (17, 5), 'TOP'),

                # 5 row
                ('SPAN', (0, 6), (6, 6)),  # definizione
                ('SPAN', (7,6), (17, 6)),  # definizione
                ('VALIGN', (0, 6), (17, 6), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 7), (6, 7)),  # definizione
                ('SPAN', (7,7), (17, 7)),  # definizione
                ('VALIGN', (0, 7), (17, 7), 'TOP'),
                
                # 5 row
                ('SPAN', (0, 8), (6, 8)),  # definizione
                ('SPAN', (7,8), (17, 8)),  # definizione
                ('VALIGN', (0, 8), (17, 8), 'TOP'),
                
                # 6 row
                ('SPAN', (0, 9), (17, 9)),  # modo di formazione
                ('VALIGN', (0, 9), (17, 9), 'TOP'),

                # 7 row
                ('SPAN', (0, 10), (17, 10)),  # label componenti
                ('VALIGN', (0, 10), (17, 10), 'TOP'),

                ('SPAN', (0, 11), (6, 11)),  # label componenti
                ('SPAN', (7, 11), (17, 12)),  # label geologici
                ('SPAN', (0, 12), (3, 12)),  # label organici
                ('SPAN', (4, 12), (6, 12)),  # label artificiali
                ('VALIGN', (0, 11), (17, 12), 'TOP'),
                
                # 7 row
                ('SPAN', (0, 13), (17, 13)),  # label componenti
                ('VALIGN', (0, 13), (17, 13), 'TOP'),
                
                # 10 row
                ('SPAN', (0, 14), (2, 14)),  # label componenti
                ('SPAN', (3, 14), (4, 14)),  # label geologici
                ('SPAN', (5, 14), (7, 14)),  # label organici
                ('SPAN', (8, 14), (9, 14)),  # label artificiali
                ('SPAN', (10, 14), (11, 14)),  #  geologici
                ('SPAN', (12, 14), (14, 14)),  #  organici
                ('SPAN', (15, 14), (17, 14)),  #  artificiali
                ('VALIGN', (0, 14), (17, 14), 'TOP'),

                # 11-12 row
                ('SPAN', (0, 15), (0, 15)),  # label componenti
				('SPAN', (1, 15), (2, 15)),  # label componenti
                ('SPAN', (3, 15), (4, 15)),  # label geologici
                ('SPAN', (5, 15), (7, 15)),  # label organici
                ('SPAN', (8, 15), (9, 15)),  # label artificiali
                ('SPAN', (10, 15), (11, 15)),  #  geologici
                ('SPAN', (12, 15), (14, 15)),  #  organici
                ('SPAN', (15, 15), (17, 15)),  #  artificiali
                ('VALIGN', (0, 15), (17, 15), 'TOP'),

                # 13-14 row
                ('SPAN', (0, 16), (0, 16)),  # label componenti
				('SPAN', (1, 16), (2, 16)),  # label componenti
                ('SPAN', (3, 16), (4, 16)),  # label geologici
                ('SPAN', (5, 16), (7, 16)),  # label organici
                ('SPAN', (8, 16), (9, 16)),  # label artificiali
                ('SPAN', (10, 16), (11, 16)),  #  geologici
                ('SPAN', (12, 16), (14, 16)),  #  organici
                ('SPAN', (15, 16), (17, 16)),  #  artificiali
                ('VALIGN', (0, 16), (17, 16), 'TOP'),
                
                # 17-21 row
                ('SPAN', (0, 17), (17, 17)),  # descrizione
                ('VALIGN', (0, 17), (17, 17), 'TOP'),
                
                # 15 row
                ('SPAN', (0, 18), (0, 18)),  # label componenti
				('SPAN', (1, 18), (3, 18)),  # label componenti
                ('SPAN', (4, 18), (6, 18)),  # label geologici
                ('SPAN', (7, 18), (9, 18)),  # label organici
                ('SPAN', (10, 18), (11, 18)),  # label artificiali
                ('SPAN', (12, 18), (14, 18)),  #  geologici
                ('SPAN', (15, 18), (17, 18)),  #  organici
                ('VALIGN', (0, 18), (17, 18), 'TOP'),
				
				# 16 row
                ('SPAN', (0, 19), (0, 19)),  # label componenti
				('SPAN', (1, 19), (3, 19)),  # label componenti
                ('SPAN', (4, 19), (6, 19)),  # label geologici
                ('SPAN', (7, 19), (9, 19)),  # label organici
                ('SPAN', (10, 19), (11, 19)),  # label artificiali
                ('SPAN', (12, 19), (14, 19)),  #  geologici
                ('SPAN', (15, 19), (17, 19)),  #  organici
                ('VALIGN', (0, 19), (17, 19), 'TOP'),
				
				
				# 17-21 row
                ('SPAN', (0, 20), (17, 20)),  # descrizione
                ('VALIGN', (0, 20), (17, 20), 'TOP'),

                # 22-31 row
                ('SPAN', (0, 21), (5, 22)),    # uguale a
                ('SPAN', (0, 23), (5, 24)),    # gli si appoggia
                ('SPAN', (0, 25), (5, 26)),    # coperto da
                ('SPAN', (0, 27), (5, 28)),    # tagliato da
                ('SPAN', (0, 29), (5, 30)),    # riempito da
                ('SPAN', (6, 21), (11, 22)),   # si lega a
                ('SPAN', (6, 23), (11, 24)),   # si appoggia a
                ('SPAN', (6, 25), (11, 26)),   # copre
                ('SPAN', (6, 27), (11, 28)),   # taglia
                ('SPAN', (6, 29), (11, 30)),   # riempie
                ('SPAN', (12, 21), (12, 30)),  # label sequenza stratigrafica
                ('SPAN', (13, 21), (17, 25)),  # posteriore a
                ('SPAN', (13, 26), (17, 30)),  # uguale a
                ('VALIGN', (0, 21), (17, 30), 'TOP'),



                ('SPAN', (0, 31), (17, 31)),  # descrizione
                ('VALIGN', (0, 31), (17, 31), 'TOP'),
                # 32-34 row
                ('SPAN', (0, 32), (17, 32)),  # osservazioni
                ('VALIGN', (0, 32), (17, 32), 'TOP'),

                # 35-37 row
                ('SPAN', (0, 33), (17, 33)),  # interpretazione
                ('VALIGN', (0, 33), (17, 33), 'TOP'),

                # # 41-42 row
                
                # #29 row
                ('SPAN', (0, 34), (5, 34)),  # affidabilita stratigrafica
                ('SPAN', (6, 34), (11, 34)),  # direttore
                ('SPAN', (12, 34), (17, 34)),  # responsabile
                ('VALIGN', (0, 34), (17, 34), 'TOP'),
                
                
                ('SPAN', (0, 35), (17, 35)),  # elementi datanti
                ('VALIGN', (0, 35), (17, 35), 'TOP'),

                # #35 row
                # #29 row
                ('SPAN', (0, 36), (5, 36)),  # affidabilita stratigrafica
                ('SPAN', (6, 36), (11, 36)),  # direttore
                ('SPAN', (12, 36), (17, 36)),  # responsabile
                ('VALIGN', (0, 36), (17, 36), 'TOP'),
                #29 row
                ('SPAN', (0, 37), (17, 37)),  # affidabilita stratigrafica
                
                ('VALIGN', (0, 37), (17, 37), 'TOP'),

                ('SPAN', (0, 38), (17, 38)),  # affidabilita stratigrafica
                ('VALIGN', (0, 38), (17, 38), 'TOP'),
                
                ('SPAN', (0, 39), (8, 39)),  # affidabilita stratigrafica
                ('SPAN', (9, 39), (17, 39)),  # affidabilita stratigrafica
                ('VALIGN', (0, 39), (17, 39), 'TOP'),
                
                ('SPAN', (0, 40), (8, 40)),  # affidabilita stratigrafica
                ('SPAN', (9, 40), (17, 40)),  # affidabilita stratigrafica
                ('VALIGN', (0, 40), (17, 40), 'TOP'),        

                
            ]

            colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,20,30,30,30,30,30)
            rowHeights = None

            t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)

            return t

    # French, Spanish, Catalan, Romanian, Portuguese and Greek sheets (15 Dec
    # 2026; they printed the English labels): the English layout with the
    # labels of _SU_SHEET_SIX, in Cambria.
    def create_sheet_fr(self):
        return self._create_sheet_iccd_en('fr')

    def create_sheet_es(self):
        return self._create_sheet_iccd_en('es')

    def create_sheet_ar(self):
        """Arabic SU sheet: the English layout with Arabic labels
        (``_SU_SHEET_AR``), shaped and right to left (15 Dec 2026; it
        printed the English labels before). Without the Arabic libraries
        or font (``arabic_ready()`` False) it is the English sheet."""
        return self._create_sheet_iccd_en('ar')

    def create_sheet_ca(self):
        return self._create_sheet_iccd_en('ca')

    def create_sheet_ro(self):
        return self._create_sheet_iccd_en('ro')

    def create_sheet_pt(self):
        return self._create_sheet_iccd_en('pt')

    def create_sheet_el(self):
        return self._create_sheet_iccd_en('el')

    def create_sheet_pl(self):
        """Polish SU sheet: the English layout with Polish labels
        (``_SU_SHEET_PL``; before 14 Dec 2026 it printed the English ones).

        Every layout picks the stratigraphic or masonry variant from the
        unit type (``_is_masonry``), so 'JS'/'JSM' are drawn as they are.
        """
        return self._create_sheet_iccd_en('pl')


class US_index_pdf_sheet(object):
    si_lega_a = ''
    uguale_a = ''
    copre = ''
    coperto_da = ''
    riempie = ''
    riempito_da = ''
    taglia = ''
    tagliato_da = ''
    si_appoggia_a = ''
    gli_si_appoggia = ''

    def __init__(self, data):
        self.sito = data[0]
        self.area = data[1]
        self.us = data[2]
        self.d_stratigrafica = data[3]
        self.rapporti = data[17]

    def unzip_rapporti_stratigrafici(self):
        from .pyarchinit_i18n_stratigraphic import (
            CONNECTED_GROUP, SAME_AS_GROUP, COVERS_GROUP, COVERED_BY_GROUP,
            FILLS_GROUP, FILLED_BY_GROUP, CUTS_GROUP, CUT_BY_GROUP,
            ABUTS_GROUP, SUPPORTS_GROUP,
        )
        rapporti = _parse_rapporti(self.rapporti)
        _GROUP_MAP = [
            (CONNECTED_GROUP, 'si_lega_a'),
            (SAME_AS_GROUP, 'uguale_a'),
            (COVERS_GROUP, 'copre'),
            (COVERED_BY_GROUP, 'coperto_da'),
            (FILLS_GROUP, 'riempie'),
            (FILLED_BY_GROUP, 'riempito_da'),
            (CUTS_GROUP, 'taglia'),
            (CUT_BY_GROUP, 'tagliato_da'),
            (ABUTS_GROUP, 'si_appoggia_a'),
            (SUPPORTS_GROUP, 'gli_si_appoggia'),
        ]
        # Build a lowercase lookup for case-insensitive matching
        _lower_map = {}
        for group, attr in _GROUP_MAP:
            for term in group:
                _lower_map[term.lower()] = (group, attr)
        for rapporto in rapporti:
            if isinstance(rapporto, (list, tuple)) and len(rapporto) >= 2:
                term = rapporto[0]
                val = str(rapporto[1])
                entry = _lower_map.get(term.lower() if term else '')
                if entry:
                    _, attr = entry
                    cur = getattr(self, attr)
                    if cur == '':
                        setattr(self, attr, val)
                    else:
                        setattr(self, attr, cur + ', ' + val)

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 10
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'
        self.unzip_rapporti_stratigrafici()
        _cap_rapporti(self, MAX_INLINE_RAPPORTI_INDEX, _MORE_INDEX)

        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)
        d_stratigrafica = Paragraph("<b>Definizione stratigrafica</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        copre = Paragraph("<b>Copre</b><br/>" + _esc(self.copre), styNormal)
        coperto_da = Paragraph("<b>Coperto da</b><br/>" + _esc(self.coperto_da), styNormal)
        taglia = Paragraph("<b>Taglia</b><br/>" + _esc(self.taglia), styNormal)
        tagliato_da = Paragraph("<b>Tagliato da</b><br/>" + _esc(self.tagliato_da), styNormal)
        riempie = Paragraph("<b>Riempie</b><br/>" + _esc(self.riempie), styNormal)
        riempito_da = Paragraph("<b>Riempito da</b><br/>" + _esc(self.riempito_da), styNormal)
        si_appoggia_a = Paragraph("<b>Si appoggia a</b><br/>" + _esc(self.si_appoggia_a), styNormal)
        gli_si_appoggia = Paragraph("<b>Gli si appoggia</b><br/>" + _esc(self.gli_si_appoggia), styNormal)
        uguale_a = Paragraph("<b>Uguale a</b><br/>" + _esc(self.uguale_a), styNormal)
        si_lega_a = Paragraph("<b>Si lega a</b><br/>" + _esc(self.si_lega_a), styNormal)

        data = [area,
                us,
                d_stratigrafica,
                copre,
                coperto_da,
                taglia,
                tagliato_da,
                riempie,
                riempito_da,
                si_appoggia_a,
                gli_si_appoggia,
                uguale_a,
                si_lega_a]

        """
        for i in range(20):
            data.append([area = Paragraph("<b>Area</b><br/>" + str(area),styNormal),
                        us = Paragraph("<b>US</b><br/>" + str(us),styNormal),
                        copre = Paragraph("<b>Copre</b><br/>" + str(copre),styNormal),
                        coperto_da = Paragraph("<b>Coperto da</b><br/>" + str(coperto_da),styNormal),
                        taglia = Paragraph("<b>Taglia</b><br/>" + str(taglia),styNormal),
                        tagliato_da = Paragraph("<b>Tagliato da</b><br/>" + str(tagliato_da),styNormal),
                        riempie = Paragraph("<b>Riempie</b><br/>" + str(riempie),styNormal),
                        riempito_da = Paragraph("<b>Riempito da</b><br/>" + str(riempito_da),styNormal),
                        si_appoggia_a = Paragraph("<b>Si appoggia a</b><br/>" + str(si_appoggia_a),styNormal),
                        gli_si_appoggia = Paragraph("<b>Gli si appoggia</b><br/>" + str(gli_si_appoggi),styNormal),
                        uguale_a = Paragraph("<b>Uguale a</b><br/>" + str(uguale_a),styNormal),
                        si_lega_a = Paragraph("<b>Si lega a</b><br/>" + str(si_lega_a),styNormal)])
        """
        # t = Table(data,  colWidths=55.5)

        return data
    
    
    def unzip_rapporti_stratigrafici_en(self):
        """Delegate to unified unzip_rapporti_stratigrafici (handles all languages)."""
        self.unzip_rapporti_stratigrafici()

    #: column labels of the English SU list and of the Polish one, which
    #: uses the same layout (14 Dec 2026; Polish printed English before).
    _TABLE_LABELS = {
        'en': ("Area", "SU", "SU Definition", "Covers", "Covered by", "Cuts", "Cutted by",
               "Fills", "Filled by", "Abuts", "Support", "Same as", "Connected to"),
        'pl': ("Obszar", "JS", "Definicja JS", "Przykrywa", "Przykryty przez", "Przecina",
               "Przecięty przez", "Wypełnia", "Wypełniony przez", "Opiera się o",
               "Jest oparty przez", "Równy", "Wiąże się z"),
        'ar': ("المنطقة", "الوحدة الطبقية", "التعريف الطبقي", "يغطي", "مغطى من", "يقطع",
               "مقطوع من", "يملأ", "ممتلئ من", "يستند إلى", "يستند عليه", "مساوي ل", "يرتبط ب"),
        # 15 Dec 2026 (English before): relation names of RELATIONSHIPS[lang]
        'fr': ("Zone", "US", "Définition US", "Couvre", "Couvert par", "Coupe", "Coupé par",
               "Remplit", "Rempli par", "S’appuie sur", "Lui s’appuie", "Égal à", "Se lie à"),
        'es': ("Área", "UE", "Definición UE", "Cubre", "Cubierto por", "Corta", "Cortado por",
               "Rellena", "Rellenado por", "Se apoya en", "Se le apoya", "Igual a", "Se liga a"),
        'ca': ("Àrea", "UE", "Definició UE", "Cobreix", "Cobert per", "Talla", "Tallat per",
               "Omple", "Omplert per", "Es recolza en", "Se li recolza", "Igual a", "Es lliga a"),
        'ro': ("Zonă", "US", "Definiție US", "Acoperă", "Acoperit de", "Taie", "Tăiat de",
               "Umple", "Umplut de", "Se sprijină pe", "I se sprijină", "Egal cu", "Se leagă de"),
        'pt': ("Área", "UE", "Definição UE", "Cobre", "Coberto por", "Corta", "Cortado por",
               "Preenche", "Preenchido por", "Apoia-se em", "Apoiado por", "Igual a", "Liga-se a"),
        'el': ("Περιοχή", "ΣΜ", "Ορισμός ΣΜ", "Καλύπτει", "Καλύπτεται από", "Τέμνει", "Τέμνεται από",
               "Γεμίζει", "Γεμίζεται από", "Εφάπτεται", "Υποστηρίζει", "Ίσο με", "Συνδέεται με"),
    }
    #: column widths of the list (Arabic: wider area/SU columns for the
    #: Arabic labels, the definition column pays for them; the same for
    #: «Περιοχή», and for the Greek relation names a little wider columns)
    COL_WIDTHS = {'en': [28, 28, 120, 45, 58, 45, 58, 55, 64, 64, 52, 52, 52],
                  'pl': [33, 28, 115, 45, 58, 45, 58, 55, 64, 64, 52, 52, 52],
                  'ar': [42, 40, 100, 45, 58, 45, 58, 55, 64, 64, 52, 52, 52],
                  'el': [40, 28, 100, 50, 62, 45, 62, 50, 62, 54, 56, 48, 64]}

    def getTable_pl(self):
        return self.getTable_en('pl')

    def getTable_ar(self):
        """Arabic columns (15 Dec 2026), right to left: the first column
        (area) is the last cell. English when Arabic cannot be drawn."""
        return self.getTable_en('ar')

    # fr, es, ca, ro, pt, el (15 Dec 2026; English before)
    def getTable_fr(self):
        return self.getTable_en('fr')

    def getTable_es(self):
        return self.getTable_en('es')

    def getTable_ca(self):
        return self.getTable_en('ca')

    def getTable_ro(self):
        return self.getTable_en('ro')

    def getTable_pt(self):
        return self.getTable_en('pt')

    def getTable_el(self):
        return self.getTable_en('el')

    def getTable_en(self, lang='en'):
        lang = _label_lang(lang)
        if _is_ar(lang):
            return self._table_ar()
        (l_area, l_us, l_def, l_copre, l_coperto, l_taglia, l_tagliato, l_riempie,
         l_riempito, l_appoggia, l_gli_appoggia, l_uguale, l_lega) = self._TABLE_LABELS[lang]
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        self.unzip_rapporti_stratigrafici_en()
        _cap_rapporti(self, MAX_INLINE_RAPPORTI_INDEX, _MORE_INDEX)

        area = Paragraph("<b>%s</b><br/>" % l_area + _esc(self.area), styNormal)
        us = Paragraph("<b>%s</b><br/>" % l_us + _esc(self.us), styNormal)
        d_stratigrafica = Paragraph("<b>%s</b><br/>" % l_def + _esc(self.d_stratigrafica), styNormal)
        copre = Paragraph("<b>%s</b><br/>" % l_copre + _esc(self.copre), styNormal)
        coperto_da = Paragraph("<b>%s</b><br/>" % l_coperto + _esc(self.coperto_da), styNormal)
        taglia = Paragraph("<b>%s</b><br/>" % l_taglia + _esc(self.taglia), styNormal)
        tagliato_da = Paragraph("<b>%s</b><br/>" % l_tagliato + _esc(self.tagliato_da), styNormal)
        riempie = Paragraph("<b>%s</b><br/>" % l_riempie + _esc(self.riempie), styNormal)
        riempito_da = Paragraph("<b>%s</b><br/>" % l_riempito + _esc(self.riempito_da), styNormal)
        si_appoggia_a = Paragraph("<b>%s</b><br/>" % l_appoggia + _esc(self.si_appoggia_a), styNormal)
        gli_si_appoggia = Paragraph("<b>%s</b><br/>" % l_gli_appoggia + _esc(self.gli_si_appoggia), styNormal)
        uguale_a = Paragraph("<b>%s</b><br/>" % l_uguale + _esc(self.uguale_a), styNormal)
        si_lega_a = Paragraph("<b>%s</b><br/>" % l_lega + _esc(self.si_lega_a), styNormal)

        data = [area,
                us,
                d_stratigrafica,
                copre,
                coperto_da,
                taglia,
                tagliato_da,
                riempie,
                riempito_da,
                si_appoggia_a,
                gli_si_appoggia,
                uguale_a,
                si_lega_a]

        """
        for i in range(20):
            data.append([area = Paragraph("<b>Area</b><br/>" + str(area),styNormal),
                        us = Paragraph("<b>US</b><br/>" + str(us),styNormal),
                        copre = Paragraph("<b>Copre</b><br/>" + str(copre),styNormal),
                        coperto_da = Paragraph("<b>Coperto da</b><br/>" + str(coperto_da),styNormal),
                        taglia = Paragraph("<b>Taglia</b><br/>" + str(taglia),styNormal),
                        tagliato_da = Paragraph("<b>Tagliato da</b><br/>" + str(tagliato_da),styNormal),
                        riempie = Paragraph("<b>Riempie</b><br/>" + str(riempie),styNormal),
                        riempito_da = Paragraph("<b>Riempito da</b><br/>" + str(riempito_da),styNormal),
                        si_appoggia_a = Paragraph("<b>Si appoggia a</b><br/>" + str(si_appoggia_a),styNormal),
                        gli_si_appoggia = Paragraph("<b>Gli si appoggia</b><br/>" + str(gli_si_appoggi),styNormal),
                        uguale_a = Paragraph("<b>Uguale a</b><br/>" + str(uguale_a),styNormal),
                        si_lega_a = Paragraph("<b>Si lega a</b><br/>" + str(si_lega_a),styNormal)])
        """
        # t = Table(data,  colWidths=55.5)

        return data
    
    def _table_ar(self):
        """The row of the Arabic list, cells from right to left."""
        style = ar_style(ParagraphStyle('us_index_ar', fontName='Cambria', fontSize=7,
                                        spaceBefore=20, spaceAfter=20))
        self.unzip_rapporti_stratigrafici_en()
        _cap_rapporti(self, MAX_INLINE_RAPPORTI_INDEX, _MORE_INDEX)
        values = (self.area, self.us, self.d_stratigrafica, self.copre, self.coperto_da, self.taglia,
                  self.tagliato_da, self.riempie, self.riempito_da, self.si_appoggia_a,
                  self.gli_si_appoggia, self.uguale_a, self.si_lega_a)
        row = [_ar_cell(label, value, style, width - 12)
               for label, value, width in zip(self._TABLE_LABELS['ar'], values, self.COL_WIDTHS['ar'])]
        return row[::-1]

    def unzip_rapporti_stratigrafici_de(self):
        """Delegate to unified unzip_rapporti_stratigrafici (handles all languages)."""
        self.unzip_rapporti_stratigrafici()

    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        self.unzip_rapporti_stratigrafici_de()
        _cap_rapporti(self, MAX_INLINE_RAPPORTI_INDEX, _MORE_INDEX)

        area = Paragraph("<b>Bereich</b><br/>" + _esc(self.area), styNormal)
        us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)
        d_stratigrafica = Paragraph("<b>Stratigrafische Definitie</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        copre = Paragraph("<b>Liegt über</b><br/>" + _esc(self.copre), styNormal)
        coperto_da = Paragraph("<b>Liegt unter</b><br/>" + _esc(self.coperto_da), styNormal)
        taglia = Paragraph("<b>Schneidet</b><br/>" + _esc(self.taglia), styNormal)
        tagliato_da = Paragraph("<b>Wird geschnitten</b><br/>" + _esc(self.tagliato_da), styNormal)
        riempie = Paragraph("<b>Verfüllt</b><br/>" + _esc(self.riempie), styNormal)
        riempito_da = Paragraph("<b>Wird verfüllt durch</b><br/>" + _esc(self.riempito_da), styNormal)
        si_appoggia_a = Paragraph("<b>Stützt sich auf</b><br/>" + _esc(self.si_appoggia_a), styNormal)
        gli_si_appoggia = Paragraph("<b>Wird gestüzt von</b><br/>" + _esc(self.gli_si_appoggia), styNormal)
        uguale_a = Paragraph("<b>Entspricht</b><br/>" + _esc(self.uguale_a), styNormal)
        si_lega_a = Paragraph("<b>Bindet an</b><br/>" + _esc(self.si_lega_a), styNormal)

        data = [area,
                us,
                d_stratigrafica,
                copre,
                coperto_da,
                taglia,
                tagliato_da,
                riempie,
                riempito_da,
                si_appoggia_a,
                gli_si_appoggia,
                uguale_a,
                si_lega_a]

        """
        for i in range(20):
            data.append([area = Paragraph("<b>Area</b><br/>" + str(area),styNormal),
                        us = Paragraph("<b>US</b><br/>" + str(us),styNormal),
                        copre = Paragraph("<b>Copre</b><br/>" + str(copre),styNormal),
                        coperto_da = Paragraph("<b>Coperto da</b><br/>" + str(coperto_da),styNormal),
                        taglia = Paragraph("<b>Taglia</b><br/>" + str(taglia),styNormal),
                        tagliato_da = Paragraph("<b>Tagliato da</b><br/>" + str(tagliato_da),styNormal),
                        riempie = Paragraph("<b>Riempie</b><br/>" + str(riempie),styNormal),
                        riempito_da = Paragraph("<b>Riempito da</b><br/>" + str(riempito_da),styNormal),
                        si_appoggia_a = Paragraph("<b>Si appoggia a</b><br/>" + str(si_appoggia_a),styNormal),
                        gli_si_appoggia = Paragraph("<b>Gli si appoggia</b><br/>" + str(gli_si_appoggi),styNormal),
                        uguale_a = Paragraph("<b>Uguale a</b><br/>" + str(uguale_a),styNormal),
                        si_lega_a = Paragraph("<b>Si lega a</b><br/>" + str(si_lega_a),styNormal)])
        """
        # t = Table(data,  colWidths=55.5)

        return data 
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles

#: column labels of the photo lists (photo ID, area, description) in the
#: six languages that share the English layout (15 Dec 2026; ro/pt/el
#: printed English, the fr/es/ca list without thumbnails took the unit code
#: from a comparison with 'US'/'UE' only, so an Italian 'US' record was
#: «UEM» in Spanish and Catalan).
_PHOTO_LABELS = {
    'fr': ("ID Photo", "Zone", "Description"),
    'es': ("ID Foto", "Área", "Descripción"),
    'ca': ("ID Foto", "Àrea", "Descripció"),
    'ro': ("ID fotografie", "Zonă", "Descriere"),
    'pt': ("ID fotografia", "Área", "Descrição"),
    'el': ("Αρ. φωτογραφίας", "Περιοχή", "Περιγραφή"),
}


def _unit_code(lang, unit_type):
    """The language's SU or masonry SU code (UNIT_TYPE_ABBREV) for a record
    of any language's unit type: 'USM', 'WSU', 'JSM'… → UEM in Spanish."""
    from .pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
    us, usm = UNIT_TYPE_ABBREV.get(lang, UNIT_TYPE_ABBREV['en'])
    return usm if _is_masonry(unit_type) else us


def _photo_cells(photo, lang, thumbnail):
    """[ID, (thumbnail,) unit, area, description] of one photo-list row in
    *lang* (a key of _PHOTO_LABELS), Cambria 7 pt."""
    sty = getSampleStyleSheet()['Normal']
    sty.spaceBefore = 20
    sty.spaceAfter = 20
    sty.alignment = 0  # LEFT
    sty.fontSize = 7
    sty.fontName = 'Cambria'  # Helvetica has no ș ț and no Greek
    l_id, l_area, l_desc = _PHOTO_LABELS[lang]

    def cell(label, value):
        text = '' if value is None or str(value) == 'None' else _esc(value)
        return Paragraph("<b>%s</b><br/>" % label + text, sty)
    row = [cell(l_id, photo.foto)]
    if thumbnail:
        row.append(photo._thumbnail(sty))
    return row + [cell(_unit_code(lang, photo.unita_tipo), photo.us), cell(l_area, photo.area),
                  cell(l_desc, photo.d_stratigrafica)]


class FOTO_index_pdf_sheet(object):
    

    def __init__(self, data):
        
        self.sito= data[0]
        self.foto = data[5]
        self.thumbnail = data[6]
        self.us = data[2]
        self.area = data[1]
        self.d_stratigrafica= data[4]
        self.unita_tipo =data[3]

    def _thumbnail(self, style):
        """The photo, or a dash when the thumbnail file is missing (before,
        one missing file made the whole photo list fail with OSError)."""
        try:
            logo = Image(self.thumbnail)
            logo.drawHeight = 1 * inch * logo.drawHeight / logo.drawWidth
            logo.drawWidth = 1 * inch
            logo.hAlign = "CENTER"
            return logo
        except Exception:                       # noqa: BLE001 — missing/unreadable file
            return Paragraph("-", style)

    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        
        
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'US':
            us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>USM</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>Foto ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Descrizione</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>US-USM presenti</b><br/>", styNormal)
        
        thumbnail = self._thumbnail(styNormal)
        data = [
                foto,
                thumbnail,
                us,
                area,
                d_stratigrafica
                ]

        return data
    
    def getTable_en(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'SU':
            us = Paragraph("<b>SU</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>WSU</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Description</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>SU-WSU in list</b><br/>", styNormal)
        
        thumbnail = self._thumbnail(styNormal)
        data = [
                foto,
                thumbnail,
                us,
                area,
                d_stratigrafica
                ]

        return data
    
    def getTable_de(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'SE':
            us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>MSE</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>Foto ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Beschreibung</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>SE-MSE in Liste</b><br/>", styNormal)
        
        thumbnail = self._thumbnail(styNormal)
        data = [
                foto,
                thumbnail,
                us,
                area,
                d_stratigrafica
                ]

        return data

    def getTable_pl(self):
        """Columns of the Polish photo list with thumbnails (the English
        layout; JS or JSM from the unit type)."""
        styNormal = getSampleStyleSheet()['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ę ł ń ś ź ż
        code = 'JSM' if _is_masonry(self.unita_tipo) else 'JS'
        us = Paragraph("<b>%s</b><br/>" % code + escape(str(self.us), quote=False), styNormal)
        foto = Paragraph("<b>ID zdjęcia</b><br/>" + escape(str(self.foto), quote=False), styNormal)
        area = Paragraph("<b>Obsz.</b><br/>" + escape(str(self.area), quote=False), styNormal)
        d_stratigrafica = Paragraph("<b>Opis</b><br/>" + escape(str(self.d_stratigrafica), quote=False), styNormal)
        return [foto, self._thumbnail(styNormal), us, area, d_stratigrafica]

    #: Arabic list, right to left: description, area, SU, photo, ID
    COL_WIDTHS_AR = [188, 42, 30, 105, 100]

    def getTable_ar(self):
        """Columns of the Arabic photo list with thumbnails (15 Dec 2026),
        right to left; SU or WSU from the unit type. English without
        Arabic support."""
        if not arabic_ready():
            return self.getTable_en()
        style = ar_style(ParagraphStyle('foto_index_ar', fontName='Cambria', fontSize=7,
                                        spaceBefore=20, spaceAfter=20))
        code = 'WSU' if _is_masonry(self.unita_tipo) else 'SU'
        desc = self.d_stratigrafica

        def cell(label, value, width):
            return _ar_cell(label, value, style, width - 12)
        widths = self.COL_WIDTHS_AR
        return [cell("الوصف", desc, widths[0]), cell("المنطقة", self.area, widths[1]),
                cell(code, self.us, widths[2]), self._thumbnail(style), cell("رقم الصورة", self.foto, widths[4])]

    #: column widths with thumbnails; Greek: «Περιοχή» needs a wider area
    COL_WIDTHS = {'el': [100, 105, 30, 40, 190]}

    # fr, es, ca, ro, pt, el (15 Dec 2026; English before)
    def getTable_fr(self):
        return _photo_cells(self, 'fr', True)

    def getTable_es(self):
        return _photo_cells(self, 'es', True)

    def getTable_ca(self):
        return _photo_cells(self, 'ca', True)

    def getTable_ro(self):
        return _photo_cells(self, 'ro', True)

    def getTable_pt(self):
        return _photo_cells(self, 'pt', True)

    def getTable_el(self):
        return _photo_cells(self, 'el', True)
    
    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles
class FOTO_index_pdf_sheet_2(object):
    

    def __init__(self, data):
        
        self.sito= data[0]
        self.foto = data[5]
        #self.thumbnail = data[6]
        self.us = data[2]
        self.area = data[1]
        self.d_stratigrafica= data[4]
        self.unita_tipo =data[3]
    def getTable(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'
        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'US':
            us = Paragraph("<b>US</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>USM</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>Foto ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Descrizione</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>US-USM presenti</b><br/>", styNormal)
        
        # logo= Image(self.thumbnail)
        # logo.drawHeight = 1 * inch * logo.drawHeight / logo.drawWidth
        # logo.drawWidth = 1 * inch
        # logo.hAlign = "CENTER"
        
        #thumbnail= logo
        data = [
                foto,
                #thumbnail,
                us,
                area,
                d_stratigrafica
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

        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'SU':
            us = Paragraph("<b>SU</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>WSU</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Description</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>SU-WSU in list</b><br/>", styNormal)
        
        # logo= Image(self.thumbnail)
        # logo.drawHeight = 1 * inch * logo.drawHeight / logo.drawWidth
        # logo.drawWidth = 1 * inch
        # logo.hAlign = "CENTER"
        
        #thumbnail= logo
        data = [
                foto,
                #thumbnail,
                us,
                area,
                d_stratigrafica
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

        

        conn = Connection()
    
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Area</b><br/>" + _esc(self.area), styNormal)
        if self.unita_tipo == 'SE':
            us = Paragraph("<b>SE</b><br/>" + _esc(self.us), styNormal)
        else:
            us = Paragraph("<b>MSE</b><br/>" + _esc(self.us), styNormal)
        foto = Paragraph("<b>Foto ID</b><br/>" + _esc(self.foto), styNormal)
        d_stratigrafica = Paragraph("<b>Beschreibung</b><br/>" + _esc(self.d_stratigrafica), styNormal)
        us_presenti = Paragraph("<b>SE-MSE in Liste</b><br/>", styNormal)
        
        # logo= Image(self.thumbnail)
        # logo.drawHeight = 1 * inch * logo.drawHeight / logo.drawWidth
        # logo.drawWidth = 1 * inch
        # logo.hAlign = "CENTER"
        
        #thumbnail= logo
        data = [
                foto,
                #thumbnail,
                us,
                area,
                d_stratigrafica
                ]

        return data

    # fr, es, ca (their own columns since 14 Dec 2026), ro, pt, el (15 Dec
    # 2026): one table of labels, the unit code from the unit type.
    def getTable_fr(self):
        return _photo_cells(self, 'fr', False)

    def getTable_es(self):
        return _photo_cells(self, 'es', False)

    #: Arabic list, right to left: description, area, SU, photo ID
    COL_WIDTHS_AR = [200, 50, 50, 100]

    def getTable_ar(self):
        """Columns of the Arabic photo list without thumbnails (15 Dec
        2026: before, Cambria drew the Arabic labels as boxes), right to
        left; SU or WSU from the unit type. English without Arabic support."""
        if not arabic_ready():
            return self.getTable_en()
        style = ar_style(ParagraphStyle('foto_index_2_ar', fontName='Cambria', fontSize=7,
                                        spaceBefore=20, spaceAfter=20))
        code = 'WSU' if _is_masonry(self.unita_tipo) else 'SU'
        desc = self.d_stratigrafica

        def cell(label, value, width):
            return _ar_cell(label, value, style, width - 12)
        widths = self.COL_WIDTHS_AR
        return [cell("الوصف", desc, widths[0]), cell("المنطقة", self.area, widths[1]),
                cell(code, self.us, widths[2]), cell("رقم الصورة", self.foto, widths[3])]

    def getTable_ca(self):
        return _photo_cells(self, 'ca', False)

    def getTable_ro(self):
        return _photo_cells(self, 'ro', False)

    def getTable_pt(self):
        return _photo_cells(self, 'pt', False)

    def getTable_el(self):
        return _photo_cells(self, 'el', False)

    def getTable_pl(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 7
        styNormal.fontName = 'Cambria'  # Helvetica has no ą ć ę ł ń ś ź ż

        conn = Connection()
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']
        area = Paragraph("<b>Obszar</b><br/>" + escape(str(self.area), quote=False), styNormal)
        # JS or JSM from the unit type: USM, JSM… (only 'USM' before)
        code = 'JSM' if _is_masonry(self.unita_tipo) else 'JS'
        us = Paragraph("<b>%s</b><br/>" % code + escape(str(self.us), quote=False), styNormal)
        foto = Paragraph("<b>ID zdjęcia</b><br/>" + escape(str(self.foto), quote=False), styNormal)
        d_stratigrafica = Paragraph("<b>Opis</b><br/>" + escape(str(self.d_stratigrafica), quote=False), styNormal)

        data = [foto, us, area, d_stratigrafica]
        return data

    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles

class generate_US_pdf(object):
    HOME = os.environ['PYARCHINIT_HOME']

    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    #: records the last sheet export left out, one dict per record
    #: (unit, us, area, error). Read by the SU form, which then says the
    #: export is incomplete (15 Dec 2026: before, a TypeError opened a box
    #: with the whole record, the records after it were dropped and the
    #: form still said «export finished»).
    skipped_records = ()

    def _skip_record(self, record, error):
        def col(i):
            try:
                value = record[i]
            except (IndexError, TypeError, KeyError):
                return ''
            return '' if value is None or str(value) == 'None' else str(value)
        self.skipped_records.append({'unit': col(29), 'us': col(2), 'area': col(1),
                                     'error': '%s: %s' % (type(error).__name__, error)})

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def build_US_sheets(self, records):
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo_2.png')
        logo = Image(logo_path)
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"
        
        elements_us_iccd = []
        self.skipped_records = []

        for i in range(len(records)):
            try:
                single_us_sheet = single_US_pdf_sheet(records[i])
                page = [logo, Spacer(4, 6), single_us_sheet.create_sheet_archeo3_usm_fields_2()]
                page.extend(single_us_sheet.create_rapporti_annex('it'))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(records[i], e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())



        #terza versione scheda US SENZA CAMPI US formato Ministeriale ICCD


        dt = datetime.datetime.now()





        #usICCD
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Scheda USICCD.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm),  topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'it'))

        f.close()

    
    def build_US_sheets_en(self, records):
        home = os.environ['PYARCHINIT_HOME']

        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo_2.png')
        logo = Image(logo_path)
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"
        
        elements_us_iccd = []
        self.skipped_records = []
        for i in range(len(records)):
            try:
                single_us_sheet = single_US_pdf_sheet(records[i])
                page = [logo, Spacer(4, 6), single_us_sheet.create_sheet_en()]
                page.extend(single_us_sheet.create_rapporti_annex('en'))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(records[i], e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())
            
            
            #terza versione scheda US SENZA CAMPI US formato Ministeriale ICCD
            
            
        dt = datetime.datetime.now()
        
        
        
        #us
        # filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        # self.PDF_path, os.sep, 'scheda_US', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        # f = open(filename, "wb")

        # doc = SimpleDocTemplate(f, pagesize=A4)
        # doc.build(elements_us_pyarchinit, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'en'))

        # f.close()

        # #ususm
        # filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        # self.PDF_path, os.sep, 'scheda_USUSM', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        # f = open(filename, "wb")

        # doc = SimpleDocTemplate(f, pagesize=A4)
        # doc.build(elements_ususm_pyarchinit, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'en'))

        # f.close()

        #usICCD
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Form SU', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm),  topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'en'))

        f.close()
    
    
    
    def build_US_sheets_de(self, records):
        home = os.environ['PYARCHINIT_HOME']

        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        if not bool(lo_path_str):
            logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        else:
            logo_path=lo_path_str
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo_2.png')
        logo = Image(logo_path)
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"
        
        elements_us_iccd = []
        self.skipped_records = []
        for i in range(len(records)):
            try:
                single_us_sheet = single_US_pdf_sheet(records[i])
                page = [logo, Spacer(4, 6), single_us_sheet.create_sheet_de()]
                page.extend(single_us_sheet.create_rapporti_annex('de'))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(records[i], e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())
            
            
            #terza versione scheda US SENZA CAMPI US formato Ministeriale ICCD
            
            
        dt = datetime.datetime.now()
        
        
        
        #us
        # filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        # self.PDF_path, os.sep, 'scheda_US', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        # f = open(filename, "wb")

        # doc = SimpleDocTemplate(f, pagesize=A4)
        # doc.build(elements_us_pyarchinit, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))

        # f.close()

        # #ususm
        # filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        # self.PDF_path, os.sep, 'scheda_USUSM', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        # f = open(filename, "wb")

        # doc = SimpleDocTemplate(f, pagesize=A4)
        # doc.build(elements_ususm_pyarchinit, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))

        # f.close()

        #usICCD
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Form SE', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm),  topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))

        f.close()

    #: file names of the SU sheets in the six languages that share the
    #: English layout (ASCII, as 'Karta_JS' for Polish)
    _SHEET_FILE = {'fr': 'Fiche_US', 'es': 'Ficha_UE', 'ca': 'Fitxa_UE', 'ro': 'Fisa_US',
                   'pt': 'Ficha_UE', 'el': 'Deltio_SM'}

    def _build_US_sheets_iccd(self, records, lang):
        """SU sheets in fr/es/ca/ro/pt/el (15 Dec 2026): the English layout
        with the language's labels, its relations annex and file name."""
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"

        elements_us_iccd = []
        self.skipped_records = []
        for record in records:
            try:
                single_us_sheet = single_US_pdf_sheet(record)
                page = [logo, Spacer(4, 6), getattr(single_us_sheet, 'create_sheet_' + lang)()]
                page.extend(single_us_sheet.create_rapporti_annex(lang))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(record, e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
            self.PDF_path, os.sep, self._SHEET_FILE[lang], dt.day, dt.month, dt.year, dt.hour, dt.minute,
            dt.second, ".pdf")
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm), topMargin=10, bottomMargin=20,
                                    leftMargin=10, rightMargin=10)
            doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, lang))

    def build_US_sheets_fr(self, records):
        return self._build_US_sheets_iccd(records, 'fr')

    def build_US_sheets_es(self, records):
        return self._build_US_sheets_iccd(records, 'es')

    def build_US_sheets_ar(self, records):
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
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"

        elements_us_iccd = []
        self.skipped_records = []
        for i in range(len(records)):
            try:
                single_us_sheet = single_US_pdf_sheet(records[i])
                page = [logo, Spacer(4, 6), single_us_sheet.create_sheet_ar()]
                page.extend(single_us_sheet.create_rapporti_annex('ar'))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(records[i], e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
            self.PDF_path, os.sep, 'Bitaqa_US', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm), topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'ar'))

        f.close()

    def build_US_sheets_ca(self, records):
        return self._build_US_sheets_iccd(records, 'ca')

    def build_US_sheets_ro(self, records):
        return self._build_US_sheets_iccd(records, 'ro')

    def build_US_sheets_pt(self, records):
        return self._build_US_sheets_iccd(records, 'pt')

    def build_US_sheets_el(self, records):
        return self._build_US_sheets_iccd(records, 'el')

    def build_US_sheets_pl(self, records):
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
        logo.drawHeight = 2.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 2.5 * inch
        logo.hAlign = "CENTER"

        elements_us_iccd = []
        self.skipped_records = []
        for i in range(len(records)):
            try:
                single_us_sheet = single_US_pdf_sheet(records[i])
                page = [logo, Spacer(4, 6), single_us_sheet.create_sheet_pl()]
                page.extend(single_us_sheet.create_rapporti_annex('pl'))
            except Exception as e:  # noqa: BLE001 — reported by the form, see _skip_record
                self._skip_record(records[i], e)
                continue
            elements_us_iccd.extend(page)
            elements_us_iccd.append(PageBreak())

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
            self.PDF_path, os.sep, 'Karta_JS', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(21 * cm, 29 * cm), topMargin=10, bottomMargin=20,
                                leftMargin=10, rightMargin=10)
        doc.build(elements_us_iccd, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'pl'))

        f.close()

    def build_index_US(self, records, sito):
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
        styNormal.fontName='Cambria'
        styBackground = ParagraphStyle('background', parent=styNormal, backColor=colors.pink)
        styH1 = styleSheet['Heading3']
        styH1.fontName='Cambria'
        data = self.datestrfdate()

        lst = []
        lst.append(logo)
        lst.append(
            Paragraph("<b>ELENCO UNITA' STRATIGRAFICHE</b><br/><b>Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = US_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [30, 28, 118, 45, 58, 45, 58, 55, 64, 64, 52, 52, 52]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco US.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(A3), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USindex, 'it'))

        f.close()
        
    def build_index_Foto(self, records, sito):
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
        lst.append(
            Paragraph("<b>ELENCO FOTO STRATIGRAFICHE</b><br/><b> Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [100, 105, 30, 30, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco Foto.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'it'))

        f.close()
    def build_index_Foto_2(self, records, sito):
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
        lst.append(
            Paragraph("<b>ELENCO FOTO STRATIGRAFICHE</b><br/><b> Scavo: %s</b>" % (_esc(sito)), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        colWidths = [100, 50, 50, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s') % (
        self.PDF_path, os.sep, 'Elenco Foto.pdf')
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'it'))

        f.close()
        
    def build_index_US_de(self, records, sito):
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
        lst.append(
            Paragraph("<b>LISTE DER STRATIGRAPHISCHEN EINHEITEN</b><br/><b>Ausgrabung: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = US_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [28, 28, 120, 45, 58, 45, 58, 55, 64, 64, 52, 52, 52]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'LISTE SE', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(A3), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USindex, 'de'))

        f.close()
        
    def build_index_Foto_de(self, records, sito):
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
        lst.append(
            Paragraph("<b>LISTE DER STRATIGRAPHISCHEN FOTOS</b><br/><b> Ausgrabung: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [100, 105, 30, 30, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Liste foto', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))

        f.close()
    def build_index_Foto_2_de(self, records, sito):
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
        lst.append(
            Paragraph("<b>LISTE DER STRATIGRAPHISCHEN FOTOS</b><br/><b> Ausgrabung: %s,  Datum: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable_de())

        styles = exp_index.makeStyles()
        colWidths = [100, 50, 50, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'Liste foto', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))

        f.close()
    
    
    
    #: heading and file name of the SU list / photo list with thumbnails,
    #: English layout (Polish added 14 Dec 2026, it printed English before)
    _INDEX_US_TEXT = {
        'en': ("<b>LIST OF STRATIGRAPHIC UNITS</b><br/><b>Site: %s,  Date: %s</b>", 'List SU'),
        'pl': ("<b>WYKAZ JEDNOSTEK STRATYGRAFICZNYCH</b><br/><b>Stanowisko: %s, Data: %s</b>", 'Wykaz_JS'),
        'ar': ("<b>قائمة الوحدات الطبقية</b><br/><b>الموقع: %s، التاريخ: %s</b>", 'List_SU_ar'),
        # 15 Dec 2026 (English before)
        'fr': ("<b>LISTE DES UNITÉS STRATIGRAPHIQUES</b><br/><b>Site: %s, Date: %s</b>", 'Liste_US'),
        'es': ("<b>LISTA DE UNIDADES ESTRATIGRÁFICAS</b><br/><b>Sitio: %s, Fecha: %s</b>", 'Lista_UE'),
        'ca': ("<b>LLISTA D’UNITATS ESTRATIGRÀFIQUES</b><br/><b>Jaciment: %s, Data: %s</b>", 'Llista_UE'),
        'ro': ("<b>LISTA UNITĂȚILOR STRATIGRAFICE</b><br/><b>Sit: %s, Data: %s</b>", 'Lista_US'),
        'pt': ("<b>LISTA DE UNIDADES ESTRATIGRÁFICAS</b><br/><b>Sítio: %s, Data: %s</b>", 'Lista_UE'),
        'el': ("<b>ΚΑΤΑΛΟΓΟΣ ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΩΝ ΜΟΝΑΔΩΝ</b><br/><b>Θέση: %s, Ημερομηνία: %s</b>", 'Katalogos_SM'),
    }
    _INDEX_FOTO_TEXT = {
        'en': ("<b>LIST OF STRATIGRAPHIC PHOTOS</b><br/><b> Site: %s,  Date: %s</b>", 'List Photo'),
        'pl': ("<b>WYKAZ ZDJĘĆ STRATYGRAFICZNYCH</b><br/><b>Stanowisko: %s, Data: %s</b>",
               'Wykaz_zdjec_z_miniaturami'),
        'ar': ("<b>قائمة الصور الطبقية</b><br/><b>الموقع: %s، التاريخ: %s</b>",
               'List_photos_with_thumbnails_ar'),
        'fr': ("<b>LISTE DES PHOTOS STRATIGRAPHIQUES</b><br/><b>Site: %s, Date: %s</b>",
               'Liste_photos_miniatures'),
        'es': ("<b>LISTA DE FOTOS ESTRATIGRÁFICAS</b><br/><b>Sitio: %s, Fecha: %s</b>", 'Lista_fotos_miniaturas'),
        'ca': ("<b>LLISTA DE FOTOS ESTRATIGRÀFIQUES</b><br/><b>Jaciment: %s, Data: %s</b>",
               'Llista_fotos_miniatures'),
        'ro': ("<b>LISTA FOTOGRAFIILOR STRATIGRAFICE</b><br/><b>Sit: %s, Data: %s</b>",
               'Lista_fotografii_miniaturi'),
        'pt': ("<b>LISTA DE FOTOGRAFIAS ESTRATIGRÁFICAS</b><br/><b>Sítio: %s, Data: %s</b>",
               'Lista_fotografias_miniaturas'),
        'el': ("<b>ΚΑΤΑΛΟΓΟΣ ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΩΝ ΦΩΤΟΓΡΑΦΙΩΝ</b><br/><b>Θέση: %s, Ημερομηνία: %s</b>",
               'Katalogos_fotografion_mikrografies'),
    }

    def build_index_US_pl(self, records, sito):
        return self.build_index_US_en(records, sito, 'pl')

    def build_index_Foto_pl(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'pl')

    # fr, es, ca, ro, pt, el (15 Dec 2026): the English layout with their labels
    def build_index_US_fr(self, records, sito):
        return self.build_index_US_en(records, sito, 'fr')

    def build_index_US_es(self, records, sito):
        return self.build_index_US_en(records, sito, 'es')

    def build_index_US_ca(self, records, sito):
        return self.build_index_US_en(records, sito, 'ca')

    def build_index_US_ro(self, records, sito):
        return self.build_index_US_en(records, sito, 'ro')

    def build_index_US_pt(self, records, sito):
        return self.build_index_US_en(records, sito, 'pt')

    def build_index_US_el(self, records, sito):
        return self.build_index_US_en(records, sito, 'el')

    def build_index_Foto_fr(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'fr')

    def build_index_Foto_es(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'es')

    def build_index_Foto_ca(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'ca')

    def build_index_Foto_ro(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'ro')

    def build_index_Foto_pt(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'pt')

    def build_index_Foto_el(self, records, sito):
        return self.build_index_Foto_en(records, sito, 'el')

    def build_index_US_ar(self, records, sito):
        """Arabic SU list, right to left (English without Arabic support)."""
        return self.build_index_US_en(records, sito, 'ar')

    def build_index_Foto_ar(self, records, sito):
        """Arabic photo list with thumbnails (English without Arabic support)."""
        return self.build_index_Foto_en(records, sito, 'ar')

    def build_index_US_en(self, records, sito, lang='en'):
        lang = _label_lang(lang)
        arabic = _is_ar(lang)
        heading, file_stem = self._INDEX_US_TEXT[lang]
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

        if arabic:                          # right to left: logo, heading, table on the right
            logo.hAlign = "RIGHT"
            styH1 = ar_style(styH1)
        lst = []
        lst.append(logo)
        lst.append(_paragraph_maker(arabic)(heading % (escape(str(sito), quote=False), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = US_index_pdf_sheet(records[i])
            table_data.append(exp_index.getTable_en(lang))

        styles = exp_index.makeStyles()
        # «Obszar» needs 5 pt more than «Area»; Arabic: first column on the right
        colWidths = US_index_pdf_sheet.COL_WIDTHS.get(lang, US_index_pdf_sheet.COL_WIDTHS['en'])
        if arabic:
            colWidths = colWidths[::-1]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if arabic else "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, file_stem, dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=(A3), showBoundary=0)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USindex, lang))

        f.close()
        
    def build_index_Foto_en(self, records, sito, lang='en'):
        lang = _label_lang(lang)
        arabic = _is_ar(lang)
        heading, file_stem = self._INDEX_FOTO_TEXT[lang]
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

        if arabic:                          # right to left: logo, heading, table on the right
            logo.hAlign = "RIGHT"
            styH1 = ar_style(styH1)
        lst = []
        lst.append(logo)
        lst.append(_paragraph_maker(arabic)(heading % (escape(str(sito), quote=False), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet(records[i])
            table_data.append(getattr(exp_index, 'getTable_' + lang)())

        styles = exp_index.makeStyles()
        colWidths = FOTO_index_pdf_sheet.COL_WIDTHS_AR if arabic else \
            FOTO_index_pdf_sheet.COL_WIDTHS.get(lang, [100, 105, 30, 30, 200])

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "RIGHT" if arabic else "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, file_stem, dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, lang))

        f.close()
    def build_index_Foto_2_en(self, records, sito):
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
        lst.append(
            Paragraph("<b>LIST OF STRATIGRAPHIC PHOTOS</b><br/><b> Site: %s,  Date: %s</b>" % (_esc(sito), data), styH1))

        table_data = []
        for i in range(len(records)):
            exp_index = FOTO_index_pdf_sheet_2(records[i])
            table_data.append(exp_index.getTable_en())

        styles = exp_index.makeStyles()
        colWidths = [100, 50, 50, 200]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
        self.PDF_path, os.sep, 'List Photo', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        f = open(filename, "wb")

        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'en'))

        f.close()

    # ------------------------------------------------------------------
    # One entry point per export, for every UI language (14 Dec 2026).
    # Before, the US form exported nothing for ro/pt/el, the lists of
    # fr/es/ar/ca/pl came out in Italian and their photo lists were never
    # written. Languages without their own layout get the English one.
    # ------------------------------------------------------------------
    _SHEET_SUFFIX = {'it': '', 'en': '_en', 'de': '_de', 'fr': '_fr', 'es': '_es',
                     'ar': '_ar', 'ca': '_ca', 'pl': '_pl', 'ro': '_ro', 'pt': '_pt', 'el': '_el'}
    _LIST_SUFFIX = {'it': '', 'en': '_en', 'de': '_de', 'pl': '_pl', 'ar': '_ar', 'fr': '_fr', 'es': '_es',
                    'ca': '_ca', 'ro': '_ro', 'pt': '_pt', 'el': '_el'}

    @staticmethod
    def _lang(lang):
        return str(lang or 'en')[:2].lower()

    def build_US_sheets_lang(self, records, lang):
        """The SU sheets in *lang* (English layout where there is none)."""
        suffix = self._SHEET_SUFFIX.get(self._lang(lang), '_en')
        return getattr(self, 'build_US_sheets' + suffix)(records)

    #: free-text fields of the SU sheet and their share of a blank page:
    #: definitions, description, interpretation, observations, inclusions,
    #: samples, relations, criteria, formation, components, dating elements,
    #: state of preservation, masonry notes (15 Dec 2026)
    BLANK_FREE_TEXT = {3: 0.5, 4: 0.5, 5: 4, 6: 3, 75: 3, 15: 1, 16: 0.5, 17: 0.2, 61: 1, 62: 1,
                       63: 1, 64: 1, 34: 1, 21: 0.5, 50: 1, 93: 1, 94: 1, 95: 1}
    #: ASCII tags of the two blank files (ΣΜ / ΤΣΜ are not ASCII)
    _BLANK_TAG = {'ΣΜ': 'SM', 'ΤΣΜ': 'TSM'}

    def build_US_blank_sheets_lang(self, lang):
        """Two blank SU sheets in *lang*, to fill in by hand: the
        stratigraphic and the masonry one (15 Dec 2026). Same layout and
        labels as :meth:`build_US_sheets_lang`, no value, the boxes stretched
        to fill every page; the unit code (US/USM, SU/WSU…) heads the sheet.
        Returns the paths written (``*_vuota.pdf``, ``*_blank.pdf``…)."""
        from .pdf_blank_export import empty_record, export_blank
        from . import pyarchinit_i18n_stratigraphic as strat
        code = self._lang(lang)
        # the relation and documentation boxes are picked by the entry's
        # type: one entry of every type, so the probe finds every box
        groups = (strat.CONNECTED_GROUP, strat.SAME_AS_GROUP, strat.COVERS_GROUP, strat.COVERED_BY_GROUP,
                  strat.FILLS_GROUP, strat.FILLED_BY_GROUP, strat.CUTS_GROUP, strat.CUT_BY_GROUP,
                  strat.ABUTS_GROUP, strat.SUPPORTS_GROUP)
        probes = {17: str([[list(g)[0], 'QZ17QZ'] for g in groups]),
                  28: str([[d, 'QZ28QZ'] for d in ('ICCD-Piante', 'ICCD-Prospetti', 'ICCD-Sezioni', 'ICCD-Foto',
                                                    'Maps', 'Sections', 'Elevations', 'Photo', 'Pflanzen',
                                                    'Sektionen', 'Prospekte', 'Foto')])}
        # the masonry sheet's two note boxes have no field behind them
        T = _su_sheet_labels(lang)
        make = _paragraph_maker(_is_ar(lang))
        sty = getSampleStyleSheet()['Normal']
        notes = {make('<b>%s</b>' % label, sty).getPlainText(): 1.5
                 for label in ("NOTE SPECIFICHE DEL LEGANTE", "NOTE SPECIFICHE SUI MATERIALI",
                               "BINDERSPEZIFISCHE HINWEISE", "BESONDERE HINWEISE ZU WERKSTOFFEN",
                               T["LEGANTE NOTE"], T["MATERIALS NOTE"])}
        paths = []
        for unit in strat.UNIT_TYPE_ABBREV.get(code, strat.UNIT_TYPE_ABBREV['en']):
            paths += export_blank(self, lambda records: self.build_US_sheets_lang(records, lang),
                                  empty_record(115, {29: unit}), lang, free_text=self.BLANK_FREE_TEXT,
                                  skip={29}, tag=self._BLANK_TAG.get(unit, unit), probes=probes, notes=notes)
        return paths

    def build_index_US_lang(self, records, sito, lang):
        """The SU list in *lang* (English for a language without labels)."""
        suffix = self._LIST_SUFFIX.get(self._lang(lang), '_en')
        return getattr(self, 'build_index_US' + suffix)(records, sito)

    def build_index_Foto_lang(self, records, sito, lang):
        """The photo list with thumbnails in *lang* (English for a language without labels)."""
        suffix = self._LIST_SUFFIX.get(self._lang(lang), '_en')
        return getattr(self, 'build_index_Foto' + suffix)(records, sito)

    #: title, site label, file name of the photo list without thumbnails
    #: for the languages whose columns FOTO_index_pdf_sheet_2 already has.
    _FOTO_2_LOCALIZED = {
        'fr': ("LISTE DES PHOTOS STRATIGRAPHIQUES", "Site", "Date", "Liste_photos"),
        'es': ("LISTA DE FOTOS ESTRATIGRÁFICAS", "Sitio", "Fecha", "Lista_fotos"),
        'ca': ("LLISTA DE FOTOS ESTRATIGRÀFIQUES", "Jaciment", "Data", "Llista_fotos"),
        'pl': ("WYKAZ ZDJĘĆ STRATYGRAFICZNYCH", "Stanowisko", "Data", "Wykaz_zdjec"),
        'ro': ("LISTA FOTOGRAFIILOR STRATIGRAFICE", "Sit", "Data", "Lista_fotografii"),
        'pt': ("LISTA DE FOTOGRAFIAS ESTRATIGRÁFICAS", "Sítio", "Data", "Lista_fotografias"),
        'el': ("ΚΑΤΑΛΟΓΟΣ ΣΤΡΩΜΑΤΟΓΡΑΦΙΚΩΝ ΦΩΤΟΓΡΑΦΙΩΝ", "Θέση", "Ημερομηνία", "Katalogos_fotografion"),
    }

    def build_index_Foto_2_lang(self, records, sito, lang):
        """The photo list without thumbnails in *lang*: it/en/de as before,
        fr/es/ca/ro/pt/el/pl with their own columns, Arabic right to left when it can
        be drawn (``build_index_Foto_2_ar``), English for the others."""
        lang = self._lang(lang)
        if lang == 'ar':
            return self.build_index_Foto_2_ar(records, sito)
        if lang in ('it', 'en', 'de'):
            return getattr(self, 'build_index_Foto_2' + self._LIST_SUFFIX[lang])(records, sito)
        if lang not in self._FOTO_2_LOCALIZED:
            return self.build_index_Foto_2_en(records, sito)
        title, site_label, date_label, file_stem = self._FOTO_2_LOCALIZED[lang]
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"

        styH1 = getSampleStyleSheet()['Heading3']
        styH1.fontName = 'Cambria'
        lst = [logo, Paragraph("<b>%s</b><br/><b>%s: %s, %s: %s</b>" % (
            title, site_label, escape(str(sito), quote=False), date_label, self.datestrfdate()), styH1)]
        table_data = [getattr(FOTO_index_pdf_sheet_2(r), 'getTable_' + lang)() for r in records]
        table = Table(table_data, [100, 50, 50, 200], style=FOTO_index_pdf_sheet_2(records[0]).makeStyles())
        table.hAlign = "LEFT"
        lst += [table, Spacer(0, 2)]

        dt = datetime.datetime.now()
        filename = '%s%s%s_%s_%s_%s_%s_%s_%s.pdf' % (
            self.PDF_path, os.sep, file_stem, dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second)
        with open(filename, "wb") as f:
            SimpleDocTemplate(f, pagesize=A4).build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, lang))

    def build_index_Foto_2_ar(self, records, sito):
        """Arabic photo list without thumbnails, right to left (15 Dec
        2026). English (``build_index_Foto_2_en``) without Arabic support."""
        if not arabic_ready():
            return self.build_index_Foto_2_en(records, sito)
        home = os.environ['PYARCHINIT_HOME']
        lo_path_str = Connection().logo_path()['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = lo_path_str if lo_path_str else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')
        logo = Image(logo_path)
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "RIGHT"

        styH1 = getSampleStyleSheet()['Heading3']
        styH1.fontName = 'Cambria'
        heading = "<b>قائمة الصور الطبقية</b><br/><b>الموقع: %s، التاريخ: %s</b>" % (
            escape(str(sito), quote=False), self.datestrfdate())
        lst = [logo, Paragraph(ar_markup(heading), ar_style(styH1))]
        table_data = [FOTO_index_pdf_sheet_2(r).getTable_ar() for r in records]
        table = Table(table_data, FOTO_index_pdf_sheet_2.COL_WIDTHS_AR,
                      style=FOTO_index_pdf_sheet_2(records[0]).makeStyles())
        table.hAlign = "RIGHT"
        lst += [table, Spacer(0, 2)]

        dt = datetime.datetime.now()
        filename = '%s%s%s_%s_%s_%s_%s_%s_%s.pdf' % (
            self.PDF_path, os.sep, 'List_photos_ar', dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second)
        with open(filename, "wb") as f:
            SimpleDocTemplate(f, pagesize=A4).build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'ar'))
