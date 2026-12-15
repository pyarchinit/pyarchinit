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

 PDF Export for Struttura with AR (Architettura Rupestre) layout
 Based on D'Amico model scheda AR - 3 pages fully filled
"""

import os
import ast
from datetime import date

from .pdf_page_label import page_label, lang_canvas, label_font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image, KeepTogether
from reportlab.platypus.paragraph import Paragraph
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont

# Register fonts. Cambria has the Polish, Romanian, Greek… letters that
# Helvetica lacks (ą ę ł ń ś ź ż, ș ț, α β γ); Helvetica only as a fallback.
try:
    pdfmetrics.registerFont(TTFont('Cambria', 'Cambria.ttc'))
except Exception:
    pass
try:
    pdfmetrics.registerFont(TTFont('cambriab', 'cambriab.ttf'))
except Exception:
    pass
_REGISTERED = set(pdfmetrics.getRegisteredFontNames())
FONT = 'Cambria' if 'Cambria' in _REGISTERED else 'Helvetica'
FONT_BOLD = 'cambriab' if 'cambriab' in _REGISTERED else ('Cambria' if FONT == 'Cambria' else 'Helvetica-Bold')

from ..db.pyarchinit_conn_strings import Connection
from .pyarchinit_OS_utility import *
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_style, AR_FONT, AR_FONT_BOLD
from xml.sax.saxutils import unescape as _unescape


# Labels of the AR sheet, per language.
AR_LABELS = {
    'it': {
        'title': 'SCHEDA STRUTTURA',
        'site': 'Sito', 'code': 'Sigla/N.', 'category': 'Categoria',
        'typology': 'Tipologia', 'definition': 'Definizione',
        'description': 'Descrizione', 'interpretation': 'Interpretazione',
        'period_start': 'Periodo iniz.', 'phase_start': 'Fase iniz.',
        'period_end': 'Periodo fin.', 'phase_end': 'Fase fin.',
        'extended_dating': 'Datazione estesa', 'materials': 'Materiali impiegati',
        'structural_elem': 'Elementi strutturali', 'relations': 'Rapporti struttura',
        'measurements': 'Misurazioni', 'elevation': 'Quote',
        'elev_min': 'Quota min', 'elev_max': 'Quota max',
        'compiler': 'Compilatore', 'date': 'Data compilazione',
        'conservation': 'Stato conservazione', 'topographic_rel': 'Relazione topografica',
        'entrance_facade': 'Prospetto ingresso', 'entrance_orient': 'Orient. ingresso',
        'articulation': 'Articolazione', 'n_rooms': 'N. ambienti',
        'room_orient': 'Orient. ambienti', 'planimetric_dev': 'Sviluppo planimetrico',
        'constituent_elem': 'Elementi costitutivi', 'decorative_motif': 'Motivo decorativo',
        'arch_potential': 'Potenzialità archeologica', 'artifacts': 'Manufatti',
        'dating_elements': 'Elementi datanti', 'functional_phases': 'Fasi funzionali',
        'periodization': 'PERIODIZZAZIONE', 'initial': 'INIZIALE', 'final': 'FINALE',
        'identification': 'DATI IDENTIFICATIVI', 'classification': 'CLASSIFICAZIONE',
        'spatial_data': 'DATI SPAZIALI', 'chronology': 'CRONOLOGIA',
        'components': 'COMPONENTI E MATERIALI', 'archaeological': 'DATI ARCHEOLOGICI',
    },
    'en': {
        'title': 'STRUCTURE FORM',
        'site': 'Site', 'code': 'Code/Nr.', 'category': 'Category',
        'typology': 'Typology', 'definition': 'Definition',
        'description': 'Description', 'interpretation': 'Interpretation',
        'period_start': 'Start Period', 'phase_start': 'Start Phase',
        'period_end': 'End Period', 'phase_end': 'End Phase',
        'extended_dating': 'Extended Dating', 'materials': 'Materials Used',
        'structural_elem': 'Structural Elements', 'relations': 'Structure Relations',
        'measurements': 'Measurements', 'elevation': 'Elevations',
        'elev_min': 'Min Elev.', 'elev_max': 'Max Elev.',
        'compiler': 'Compiler', 'date': 'Compilation Date',
        'conservation': 'Conservation State', 'topographic_rel': 'Topographic Relation',
        'entrance_facade': 'Entrance Facade', 'entrance_orient': 'Entrance Orient.',
        'articulation': 'Articulation', 'n_rooms': 'Nr. Rooms',
        'room_orient': 'Room Orient.', 'planimetric_dev': 'Planimetric Development',
        'constituent_elem': 'Constituent Elements', 'decorative_motif': 'Decorative Motif',
        'arch_potential': 'Archaeological Potential', 'artifacts': 'Artifacts',
        'dating_elements': 'Dating Elements', 'functional_phases': 'Functional Phases',
        'periodization': 'PERIODIZATION', 'initial': 'STARTING', 'final': 'FINAL',
        'identification': 'IDENTIFICATION DATA', 'classification': 'CLASSIFICATION',
        'spatial_data': 'SPATIAL DATA', 'chronology': 'CHRONOLOGY',
        'components': 'COMPONENTS AND MATERIALS', 'archaeological': 'ARCHAEOLOGICAL DATA',
    },
    'de': {
        'title': 'STRUKTURFORMULAR',
        'site': 'Fundort', 'code': 'Code/Nr.', 'category': 'Kategorie',
        'typology': 'Typologie', 'definition': 'Definition',
        'description': 'Beschreibung', 'interpretation': 'Interpretation',
        'period_start': 'Anfangszeit', 'phase_start': 'Anfangsphase',
        'period_end': 'Endzeit', 'phase_end': 'Endphase',
        'extended_dating': 'Erweiterte Datierung', 'materials': 'Verwendete Materialien',
        'structural_elem': 'Strukturelemente', 'relations': 'Strukturbeziehungen',
        'measurements': 'Messungen', 'elevation': 'Höhen',
        'elev_min': 'Min Höhe', 'elev_max': 'Max Höhe',
        'compiler': 'Bearbeiter', 'date': 'Bearbeitungsdatum',
        'conservation': 'Erhaltungszustand', 'topographic_rel': 'Topographische Beziehung',
        'entrance_facade': 'Eingangsfassade', 'entrance_orient': 'Eingangsausrichtung',
        'articulation': 'Gliederung', 'n_rooms': 'Anzahl Räume',
        'room_orient': 'Raumorientierung', 'planimetric_dev': 'Planimetrische Entwicklung',
        'constituent_elem': 'Bestandteile', 'decorative_motif': 'Dekoratives Motiv',
        'arch_potential': 'Archäologisches Potenzial', 'artifacts': 'Artefakte',
        'dating_elements': 'Datierende Elemente', 'functional_phases': 'Funktionsphasen',
        'periodization': 'PERIODISIERUNG', 'initial': 'ANFANG', 'final': 'ENDE',
        'identification': 'IDENTIFIKATIONSDATEN', 'classification': 'KLASSIFIKATION',
        'spatial_data': 'RÄUMLICHE DATEN', 'chronology': 'CHRONOLOGIE',
        'components': 'KOMPONENTEN UND MATERIALIEN', 'archaeological': 'ARCHÄOLOGISCHE DATEN',
    }
}

# Labels added on 14 Dec 2026: fr/es/ca/pl (before, fr/es/ca got the Italian
# sheet and pl the English one), and the bits that were Italian in every
# language (measurement header, «Quota», notes, footer, missing image).
AR_LABELS['fr'] = {
    'title': 'FICHE STRUCTURE',
    'site': 'Site', 'code': 'Sigle/N°', 'category': 'Catégorie',
    'typology': 'Typologie', 'definition': 'Définition',
    'description': 'Description', 'interpretation': 'Interprétation',
    'period_start': 'Période init.', 'phase_start': 'Phase init.',
    'period_end': 'Période fin.', 'phase_end': 'Phase fin.',
    'extended_dating': 'Datation étendue', 'materials': 'Matériaux employés',
    'structural_elem': 'Éléments structurels', 'relations': 'Rapports structure',
    'measurements': 'Mesures', 'elevation': 'Altitudes',
    'elev_min': 'Alt. min', 'elev_max': 'Alt. max',
    'compiler': 'Rédacteur', 'date': 'Date de rédaction',
    'conservation': 'État de conservation', 'topographic_rel': 'Relation topographique',
    'entrance_facade': "Façade d'entrée", 'entrance_orient': 'Orient. entrée',
    'articulation': 'Articulation', 'n_rooms': 'Nbre de pièces',
    'room_orient': 'Orient. pièces', 'planimetric_dev': 'Développement planimétrique',
    'constituent_elem': 'Éléments constitutifs', 'decorative_motif': 'Motif décoratif',
    'arch_potential': 'Potentiel archéologique', 'artifacts': 'Mobilier',
    'dating_elements': 'Éléments datants', 'functional_phases': 'Phases fonctionnelles',
    'periodization': 'PÉRIODISATION', 'initial': 'INITIALE', 'final': 'FINALE',
    'identification': "DONNÉES D'IDENTIFICATION", 'classification': 'CLASSIFICATION',
    'spatial_data': 'DONNÉES SPATIALES', 'chronology': 'CHRONOLOGIE',
    'components': 'COMPOSANTS ET MATÉRIAUX', 'archaeological': 'DONNÉES ARCHÉOLOGIQUES',
}
AR_LABELS['es'] = {
    'title': 'FICHA ESTRUCTURA',
    'site': 'Sitio', 'code': 'Sigla/N.º', 'category': 'Categoría',
    'typology': 'Tipología', 'definition': 'Definición',
    'description': 'Descripción', 'interpretation': 'Interpretación',
    'period_start': 'Período inic.', 'phase_start': 'Fase inic.',
    'period_end': 'Período fin.', 'phase_end': 'Fase fin.',
    'extended_dating': 'Datación extendida', 'materials': 'Materiales empleados',
    'structural_elem': 'Elementos estructurales', 'relations': 'Relaciones estructura',
    'measurements': 'Medidas', 'elevation': 'Cotas',
    'elev_min': 'Cota mín.', 'elev_max': 'Cota máx.',
    'compiler': 'Autor', 'date': 'Fecha de registro',
    'conservation': 'Estado de conservación', 'topographic_rel': 'Relación topográfica',
    'entrance_facade': 'Fachada de entrada', 'entrance_orient': 'Orient. entrada',
    'articulation': 'Articulación', 'n_rooms': 'N.º ambientes',
    'room_orient': 'Orient. ambientes', 'planimetric_dev': 'Desarrollo planimétrico',
    'constituent_elem': 'Elementos constitutivos', 'decorative_motif': 'Motivo decorativo',
    'arch_potential': 'Potencial arqueológico', 'artifacts': 'Artefactos',
    'dating_elements': 'Elementos datantes', 'functional_phases': 'Fases funcionales',
    'periodization': 'PERIODIZACIÓN', 'initial': 'INICIAL', 'final': 'FINAL',
    'identification': 'DATOS DE IDENTIFICACIÓN', 'classification': 'CLASIFICACIÓN',
    'spatial_data': 'DATOS ESPACIALES', 'chronology': 'CRONOLOGÍA',
    'components': 'COMPONENTES Y MATERIALES', 'archaeological': 'DATOS ARQUEOLÓGICOS',
}
AR_LABELS['ca'] = {
    'title': 'FITXA ESTRUCTURA',
    'site': 'Jaciment', 'code': 'Sigla/Núm.', 'category': 'Categoria',
    'typology': 'Tipologia', 'definition': 'Definició',
    'description': 'Descripció', 'interpretation': 'Interpretació',
    'period_start': 'Període inic.', 'phase_start': 'Fase inic.',
    'period_end': 'Període fin.', 'phase_end': 'Fase fin.',
    'extended_dating': 'Datació estesa', 'materials': 'Materials emprats',
    'structural_elem': 'Elements estructurals', 'relations': 'Relacions estructura',
    'measurements': 'Mesures', 'elevation': 'Cotes',
    'elev_min': 'Cota mín.', 'elev_max': 'Cota màx.',
    'compiler': 'Autor', 'date': 'Data de registre',
    'conservation': 'Estat de conservació', 'topographic_rel': 'Relació topogràfica',
    'entrance_facade': "Façana d'entrada", 'entrance_orient': 'Orient. entrada',
    'articulation': 'Articulació', 'n_rooms': 'Núm. ambients',
    'room_orient': 'Orient. ambients', 'planimetric_dev': 'Desenvolupament planimètric',
    'constituent_elem': 'Elements constitutius', 'decorative_motif': 'Motiu decoratiu',
    'arch_potential': 'Potencial arqueològic', 'artifacts': 'Artefactes',
    'dating_elements': 'Elements datants', 'functional_phases': 'Fases funcionals',
    'periodization': 'PERIODITZACIÓ', 'initial': 'INICIAL', 'final': 'FINAL',
    'identification': "DADES D'IDENTIFICACIÓ", 'classification': 'CLASSIFICACIÓ',
    'spatial_data': 'DADES ESPACIALS', 'chronology': 'CRONOLOGIA',
    'components': 'COMPONENTS I MATERIALS', 'archaeological': 'DADES ARQUEOLÒGIQUES',
}
AR_LABELS['pl'] = {
    'title': 'KARTA STRUKTURY',
    'site': 'Stanowisko', 'code': 'Kod/Nr', 'category': 'Kategoria',
    'typology': 'Typologia', 'definition': 'Definicja',
    'description': 'Opis', 'interpretation': 'Interpretacja',
    'period_start': 'Okres pocz.', 'phase_start': 'Faza pocz.',
    'period_end': 'Okres końc.', 'phase_end': 'Faza końc.',
    'extended_dating': 'Datowanie rozszerzone', 'materials': 'Użyte materiały',
    'structural_elem': 'Elementy konstrukcyjne', 'relations': 'Relacje struktury',
    'measurements': 'Pomiary', 'elevation': 'Wysokości',
    'elev_min': 'Wys. min.', 'elev_max': 'Wys. maks.',
    'compiler': 'Autor karty', 'date': 'Data wypełnienia',
    'conservation': 'Stan zachowania', 'topographic_rel': 'Relacja topograficzna',
    'entrance_facade': 'Fasada wejścia', 'entrance_orient': 'Orient. wejścia',
    'articulation': 'Podział', 'n_rooms': 'Liczba pomieszczeń',
    'room_orient': 'Orient. pomieszczeń', 'planimetric_dev': 'Rozwój planimetryczny',
    'constituent_elem': 'Elementy składowe', 'decorative_motif': 'Motyw dekoracyjny',
    'arch_potential': 'Potencjał archeologiczny', 'artifacts': 'Artefakty',
    'dating_elements': 'Elementy datujące', 'functional_phases': 'Fazy funkcjonalne',
    'periodization': 'PERIODYZACJA', 'initial': 'POCZĄTEK', 'final': 'KONIEC',
    'identification': 'DANE IDENTYFIKACYJNE', 'classification': 'KLASYFIKACJA',
    'spatial_data': 'DANE PRZESTRZENNE', 'chronology': 'CHRONOLOGIA',
    'components': 'KOMPONENTY I MATERIAŁY', 'archaeological': 'DANE ARCHEOLOGICZNE',
}
# Arabic (15 Dec 2026): used only when pdf_arabic can draw Arabic
# (arabic_ready()); otherwise the Arabic UI keeps the English sheet.
AR_LABELS['ar'] = {
    'title': 'بطاقة البنية',
    'site': 'الموقع', 'code': 'الرمز/الرقم', 'category': 'الفئة',
    'typology': 'النمط', 'definition': 'التعريف',
    'description': 'الوصف', 'interpretation': 'التفسير',
    'period_start': 'الفترة الابتدائية', 'phase_start': 'المرحلة الابتدائية',
    'period_end': 'الفترة النهائية', 'phase_end': 'المرحلة النهائية',
    'extended_dating': 'التأريخ الموسّع', 'materials': 'المواد المستخدمة',
    'structural_elem': 'العناصر الإنشائية', 'relations': 'علاقات البنية',
    'measurements': 'القياسات', 'elevation': 'المناسيب',
    'elev_min': 'أدنى منسوب', 'elev_max': 'أعلى منسوب',
    'compiler': 'المُعِدّ', 'date': 'تاريخ الإعداد',
    'conservation': 'حالة الحفظ', 'topographic_rel': 'العلاقة الطبوغرافية',
    'entrance_facade': 'واجهة المدخل', 'entrance_orient': 'اتجاه المدخل',
    'articulation': 'التقسيم الداخلي', 'n_rooms': 'عدد الغرف',
    'room_orient': 'اتجاه الغرف', 'planimetric_dev': 'تطور المخطط الأفقي',
    'constituent_elem': 'العناصر المكوِّنة', 'decorative_motif': 'الموضوع الزخرفي',
    'arch_potential': 'الإمكانات الأثرية', 'artifacts': 'المصنوعات الأثرية',
    'dating_elements': 'العناصر المؤرِّخة', 'functional_phases': 'المراحل الوظيفية',
    'periodization': 'التحقيب', 'initial': 'البداية', 'final': 'النهاية',
    'identification': 'بيانات التعريف', 'classification': 'التصنيف',
    'spatial_data': 'البيانات المكانية', 'chronology': 'التسلسل الزمني',
    'components': 'المكونات والمواد', 'archaeological': 'البيانات الأثرية',
}
# ro/pt/el added on 15 Dec 2026 (before, these three got the English sheet).
AR_LABELS['ro'] = {
    'title': 'FIȘĂ STRUCTURĂ',
    'site': 'Sit', 'code': 'Cod/Nr.', 'category': 'Categorie',
    'typology': 'Tipologie', 'definition': 'Definiție',
    'description': 'Descriere', 'interpretation': 'Interpretare',
    'period_start': 'Perioadă inițială', 'phase_start': 'Fază inițială',
    'period_end': 'Perioadă finală', 'phase_end': 'Fază finală',
    'extended_dating': 'Datare extinsă', 'materials': 'Materiale folosite',
    'structural_elem': 'Elemente structurale', 'relations': 'Relațiile structurii',
    'measurements': 'Măsurători', 'elevation': 'Cote',
    'elev_min': 'Cotă min.', 'elev_max': 'Cotă max.',
    'compiler': 'Autorul fișei', 'date': 'Data completării',
    'conservation': 'Stare de conservare', 'topographic_rel': 'Relație topografică',
    'entrance_facade': 'Fațada intrării', 'entrance_orient': 'Orient. intrare',
    'articulation': 'Articulare', 'n_rooms': 'Nr. încăperi',
    'room_orient': 'Orient. încăperi', 'planimetric_dev': 'Dezvoltare planimetrică',
    'constituent_elem': 'Elemente constitutive', 'decorative_motif': 'Motiv decorativ',
    'arch_potential': 'Potențial arheologic', 'artifacts': 'Artefacte',
    'dating_elements': 'Elemente de datare', 'functional_phases': 'Faze funcționale',
    'periodization': 'PERIODIZARE', 'initial': 'INIȚIALĂ', 'final': 'FINALĂ',
    'identification': 'DATE DE IDENTIFICARE', 'classification': 'CLASIFICARE',
    'spatial_data': 'DATE SPAȚIALE', 'chronology': 'CRONOLOGIE',
    'components': 'COMPONENTE ȘI MATERIALE', 'archaeological': 'DATE ARHEOLOGICE',
}
AR_LABELS['pt'] = {
    'title': 'FICHA DE ESTRUTURA',
    'site': 'Sítio', 'code': 'Sigla/N.º', 'category': 'Categoria',
    'typology': 'Tipologia', 'definition': 'Definição',
    'description': 'Descrição', 'interpretation': 'Interpretação',
    'period_start': 'Período inicial', 'phase_start': 'Fase inicial',
    'period_end': 'Período final', 'phase_end': 'Fase final',
    'extended_dating': 'Datação alargada', 'materials': 'Materiais utilizados',
    'structural_elem': 'Elementos estruturais', 'relations': 'Relações da estrutura',
    'measurements': 'Medições', 'elevation': 'Cotas',
    'elev_min': 'Cota mín.', 'elev_max': 'Cota máx.',
    'compiler': 'Autor da ficha', 'date': 'Data de preenchimento',
    'conservation': 'Estado de conservação', 'topographic_rel': 'Relação topográfica',
    'entrance_facade': 'Fachada de entrada', 'entrance_orient': 'Orient. entrada',
    'articulation': 'Articulação', 'n_rooms': 'N.º de compartimentos',
    'room_orient': 'Orient. compartimentos', 'planimetric_dev': 'Desenvolvimento planimétrico',
    'constituent_elem': 'Elementos constituintes', 'decorative_motif': 'Motivo decorativo',
    'arch_potential': 'Potencial arqueológico', 'artifacts': 'Artefactos',
    'dating_elements': 'Elementos de datação', 'functional_phases': 'Fases funcionais',
    'periodization': 'PERIODIZAÇÃO', 'initial': 'INICIAL', 'final': 'FINAL',
    'identification': 'DADOS DE IDENTIFICAÇÃO', 'classification': 'CLASSIFICAÇÃO',
    'spatial_data': 'DADOS ESPACIAIS', 'chronology': 'CRONOLOGIA',
    'components': 'COMPONENTES E MATERIAIS', 'archaeological': 'DADOS ARQUEOLÓGICOS',
}
AR_LABELS['el'] = {
    'title': 'ΔΕΛΤΙΟ ΔΟΜΗΣ',
    'site': 'Θέση', 'code': 'Κωδ./Αρ.', 'category': 'Κατηγορία',
    'typology': 'Τυπολογία', 'definition': 'Ορισμός',
    'description': 'Περιγραφή', 'interpretation': 'Ερμηνεία',
    'period_start': 'Αρχική περίοδος', 'phase_start': 'Αρχική φάση',
    'period_end': 'Τελική περίοδος', 'phase_end': 'Τελική φάση',
    'extended_dating': 'Εκτεταμένη χρονολόγηση', 'materials': 'Χρησιμοποιούμενα υλικά',
    'structural_elem': 'Δομικά στοιχεία', 'relations': 'Σχέσεις δομής',
    'measurements': 'Μετρήσεις', 'elevation': 'Υψόμετρα',
    'elev_min': 'Ελάχ. υψόμ.', 'elev_max': 'Μέγ. υψόμ.',
    'compiler': 'Συντάκτης', 'date': 'Ημερομηνία σύνταξης',
    'conservation': 'Κατάσταση διατήρησης', 'topographic_rel': 'Τοπογραφική σχέση',
    'entrance_facade': 'Πρόσοψη εισόδου', 'entrance_orient': 'Προσαν. εισόδου',
    'articulation': 'Διάρθρωση', 'n_rooms': 'Αρ. χώρων',
    'room_orient': 'Προσαν. χώρων', 'planimetric_dev': 'Ανάπτυξη κάτοψης',
    'constituent_elem': 'Συστατικά στοιχεία', 'decorative_motif': 'Διακοσμητικό μοτίβο',
    'arch_potential': 'Αρχαιολογικό δυναμικό', 'artifacts': 'Ευρήματα',
    'dating_elements': 'Χρονολογικά τεκμήρια', 'functional_phases': 'Λειτουργικές φάσεις',
    'periodization': 'ΠΕΡΙΟΔΟΛΟΓΗΣΗ', 'initial': 'ΑΡΧΙΚΗ', 'final': 'ΤΕΛΙΚΗ',
    'identification': 'ΣΤΟΙΧΕΙΑ ΤΑΥΤΟΠΟΙΗΣΗΣ', 'classification': 'ΚΑΤΑΤΑΞΗ',
    'spatial_data': 'ΧΩΡΙΚΑ ΔΕΔΟΜΕΝΑ', 'chronology': 'ΧΡΟΝΟΛΟΓΙΑ',
    'components': 'ΣΥΣΤΑΤΙΚΑ ΚΑΙ ΥΛΙΚΑ', 'archaeological': 'ΑΡΧΑΙΟΛΟΓΙΚΑ ΔΕΔΟΜΕΝΑ',
}
_AR_EXTRA = {   # m_type, m_unit, m_value, elev, notes, footer, no_image, file name
    'it': ('Tipo misura', 'Unità', 'Valore', 'Quota', 'NOTE', 'Scheda generata da PyArchInit',
           'Immagine<br/>non<br/>disponibile', 'Scheda_Struttura_AR.pdf'),
    'en': ('Measure type', 'Unit', 'Value', 'Elevation', 'NOTES', 'Form generated by PyArchInit',
           'Image<br/>not<br/>available', 'Structure_Form_AR.pdf'),
    'de': ('Messart', 'Einheit', 'Wert', 'Höhe', 'ANMERKUNGEN', 'Formular erstellt mit PyArchInit',
           'Bild<br/>nicht<br/>verfügbar', 'Strukturformular_AR.pdf'),
    'fr': ('Type de mesure', 'Unité', 'Valeur', 'Altitude', 'NOTES', 'Fiche générée par PyArchInit',
           'Image<br/>non<br/>disponible', 'Fiche_Structure_AR.pdf'),
    'es': ('Tipo de medida', 'Unidad', 'Valor', 'Cota', 'NOTAS', 'Ficha generada por PyArchInit',
           'Imagen<br/>no<br/>disponible', 'Ficha_Estructura_AR.pdf'),
    'ca': ('Tipus de mesura', 'Unitat', 'Valor', 'Cota', 'NOTES', 'Fitxa generada per PyArchInit',
           'Imatge<br/>no<br/>disponible', 'Fitxa_Estructura_AR.pdf'),
    'pl': ('Rodzaj pomiaru', 'Jednostka', 'Wartość', 'Wysokość', 'UWAGI', 'Karta wygenerowana przez PyArchInit',
           'Brak<br/>zdjęcia', 'Karta_Struktury_AR.pdf'),
    'ro': ('Tip măsurătoare', 'Unitate', 'Valoare', 'Cotă', 'NOTE', 'Fișă generată de PyArchInit',
           'Imagine<br/>indisponibilă', 'Fisa_Structura_AR.pdf'),
    'pt': ('Tipo de medida', 'Unidade', 'Valor', 'Cota', 'NOTAS', 'Ficha gerada pelo PyArchInit',
           'Imagem<br/>não<br/>disponível', 'Ficha_Estrutura_AR.pdf'),
    'el': ('Τύπος μέτρησης', 'Μονάδα', 'Τιμή', 'Υψόμετρο', 'ΣΗΜΕΙΩΣΕΙΣ', 'Δελτίο από το PyArchInit',
           'Μη<br/>διαθέσιμη<br/>εικόνα', 'Deltio_Domis_AR.pdf'),
    'ar': ('نوع القياس', 'الوحدة', 'القيمة', 'المنسوب', 'ملاحظات', 'بطاقة أنشأها PyArchInit',
           'الصورة<br/>غير<br/>متوفرة', 'Bitaqa_Buniya_AR.pdf'),
}
for _lang, _extra in _AR_EXTRA.items():
    AR_LABELS[_lang].update(zip(('m_type', 'm_unit', 'm_value', 'elev', 'notes', 'footer',
                                 'no_image', 'file'), _extra))


def _labels(lang):
    """Labels of the AR sheet in *lang* drawn in Cambria; English for a
    language without its own and for ar (the Arabic labels need pdf_arabic:
    see ``_sheet_labels``)."""
    lang = str(lang or 'en')[:2].lower()
    return AR_LABELS['en'] if lang == 'ar' else AR_LABELS.get(lang, AR_LABELS['en'])


def _sheet_lang(lang):
    """Language of the sheet really drawn for the UI language *lang*:
    'ar' only when Arabic can be drawn, else the language _labels gives."""
    lang = str(lang or 'en')[:2].lower()
    if lang == 'ar' and arabic_ready():
        return 'ar'
    L = _labels(lang)
    return next(k for k, v in AR_LABELS.items() if v is L)


def _sheet_labels(lang):
    return AR_LABELS[_sheet_lang(lang)]


def _mirror(data, widths, commands):
    """The same table drawn right to left: cells and widths reversed, column
    ranges of the style commands moved, LEFT/RIGHT swapped."""
    n = len(widths)
    swap = {'LEFT': 'RIGHT', 'RIGHT': 'LEFT', 'LEFTPADDING': 'RIGHTPADDING', 'RIGHTPADDING': 'LEFTPADDING'}
    rows = [list(row)[::-1] for row in data]
    out = []
    for cmd in commands:
        name, (c0, r0), (c1, r1) = cmd[0], cmd[1], cmd[2]
        c0, c1 = (c0 + n if c0 < 0 else c0), (c1 + n if c1 < 0 else c1)
        rest = tuple(swap.get(x, x) if isinstance(x, str) else x for x in cmd[3:])
        out.append((swap.get(name, name), (n - 1 - c1, r0), (n - 1 - c0, r1)) + rest)
        if name == 'SPAN' and c1 > c0:
            # a spanned cell shows the content of its first cell: move it there
            row = rows[r0 + len(rows) if r0 < 0 else r0]
            row[n - 1 - c1], row[n - 1 - c0] = row[n - 1 - c0], row[n - 1 - c1]
    return rows, list(widths)[::-1], out


class NumberedCanvas_Struttura_AR(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_page_number(self, page_count):
        lang = getattr(self, 'pdf_lang', None)    # the sheet's language (lang_canvas)
        lang = str(lang)[:2].lower() if lang else None
        self.setFont(label_font(lang, FONT), 8)
        # below the 0.8 cm bottom margin: at 10 mm the label sat inside the
        # frame and touched the last box of a full page (15 Dec 2026)
        self.drawRightString(200 * mm, 4 * mm,
                             page_label(self._pageNumber, page_count, lang))


class single_Struttura_AR_pdf_sheet:
    """PDF Sheet for Struttura with AR (Architettura Rupestre) layout - 3 pages"""

    def __init__(self, data):
        # Basic fields
        self.sito = data[0] if len(data) > 0 else ''
        self.sigla_struttura = data[1] if len(data) > 1 else ''
        self.numero_struttura = data[2] if len(data) > 2 else ''
        self.categoria_struttura = data[3] if len(data) > 3 else ''
        self.tipologia_struttura = data[4] if len(data) > 4 else ''
        self.definizione_struttura = data[5] if len(data) > 5 else ''
        self.descrizione = data[6] if len(data) > 6 else ''
        self.interpretazione = data[7] if len(data) > 7 else ''
        self.periodo_iniziale = data[8] if len(data) > 8 else ''
        self.fase_iniziale = data[9] if len(data) > 9 else ''
        self.periodo_finale = data[10] if len(data) > 10 else ''
        self.fase_finale = data[11] if len(data) > 11 else ''
        self.datazione_estesa = data[12] if len(data) > 12 else ''
        self.materiali_impiegati = data[13] if len(data) > 13 else '[]'
        self.elementi_strutturali = data[14] if len(data) > 14 else '[]'
        self.rapporti_struttura = data[15] if len(data) > 15 else '[]'
        self.misure_struttura = data[16] if len(data) > 16 else '[]'
        self.quota_min = data[17] if len(data) > 17 else ''
        self.quota_max = data[18] if len(data) > 18 else ''

        # Extended AR fields
        self.data_compilazione = data[19] if len(data) > 19 else ''
        self.nome_compilatore = data[20] if len(data) > 20 else ''
        self.stato_conservazione = data[21] if len(data) > 21 else '[]'
        self.quota = data[22] if len(data) > 22 else ''
        self.relazione_topografica = data[23] if len(data) > 23 else ''
        self.prospetto_ingresso = data[24] if len(data) > 24 else '[]'
        self.orientamento_ingresso = data[25] if len(data) > 25 else ''
        self.articolazione = data[26] if len(data) > 26 else ''
        self.n_ambienti = data[27] if len(data) > 27 else ''
        self.orientamento_ambienti = data[28] if len(data) > 28 else '[]'
        self.sviluppo_planimetrico = data[29] if len(data) > 29 else ''
        self.elementi_costitutivi = data[30] if len(data) > 30 else '[]'
        self.motivo_decorativo = data[31] if len(data) > 31 else ''
        self.potenzialita_archeologica = data[32] if len(data) > 32 else ''
        self.manufatti = data[33] if len(data) > 33 else '[]'
        self.elementi_datanti = data[34] if len(data) > 34 else ''
        self.fasi_funzionali = data[35] if len(data) > 35 else '[]'

        # id_struttura for image lookup
        self.id_struttura = data[36] if len(data) > 36 else None
        if self.id_struttura is None and hasattr(data, 'id_struttura'):
            self.id_struttura = data.id_struttura
        # a blank sheet to fill in by hand (pdf_blank_export)
        self._blank = bool(getattr(data, 'blank', False))

    def datestrfdate(self):
        if getattr(self, '_blank', False):
            return ''
        now = date.today()
        return now.strftime("%d-%m-%Y")

    def safe_str(self, val):
        """The value as Paragraph text: '' for None/'None'/'[]', and '&', '<',
        '>' escaped (before, «<grób>» or «< 5 cm» vanished from the sheet)."""
        if val is None or str(val) == 'None' or str(val) == '[]':
            return ''
        return str(val).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

    def _join(self, items):
        return self.safe_str(', '.join(items))

    def parse_table_data(self, data_str):
        try:
            if data_str and str(data_str) != 'None' and str(data_str) != '[]':
                return ast.literal_eval(str(data_str))
        except:
            pass
        return []

    def get_first_image(self):
        try:
            # imported here: only the image lookup needs the database layer
            from ..db.pyarchinit_db_manager import Pyarchinit_db_management
            from ..db.pyarchinit_utility import Utility
            conn = Connection()
            thumb_path = conn.thumb_path()
            thumb_resize = conn.thumb_resize()

            search_dict = {
                'entity_type': '"STRUTTURA"',
                'nome_tabella': '"struttura_table"'
            }
            if self.id_struttura:
                search_dict['id_entity'] = int(self.id_struttura)

            DB_MANAGER = Pyarchinit_db_management(conn.conn_str())
            DB_MANAGER.connection()

            u = Utility()
            search_dict = u.remove_empty_items_fr_dict(search_dict)
            mediatoentity_res = DB_MANAGER.query_bool(search_dict, "MEDIATOENTITY")

            if mediatoentity_res:
                first_media = mediatoentity_res[0]
                search_dict_media = {'id_media': '"' + str(first_media.id_media) + '"'}
                media_data = DB_MANAGER.query_bool(search_dict_media, "MEDIA")

                if media_data:
                    thumb_resize_str = thumb_resize + os.sep
                    file_path = thumb_resize_str + str(media_data[0].path_resize)
                    if os.path.exists(file_path):
                        return file_path
        except:
            pass
        return None

    def _create_placeholder_image(self, width=5*cm, height=5*cm):
        if getattr(self, '_blank', False):
            text, style = '', ParagraphStyle('placeholder', fontName=FONT, fontSize=9, alignment=TA_CENTER)
        elif getattr(self, '_lang', 'it') == 'ar':
            text = ar_markup(AR_LABELS['ar']['no_image'])
            style = ParagraphStyle('placeholder_ar', fontName=AR_FONT, fontSize=9, alignment=TA_CENTER)
        else:
            text = "<i>%s</i>" % _labels(getattr(self, '_lang', 'it'))['no_image']
            style = ParagraphStyle('placeholder', fontName=FONT, fontSize=9, alignment=TA_CENTER)
        placeholder = Table([
            [Paragraph(text, style)]
        ], colWidths=[width], rowHeights=[height])
        placeholder.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
        ]))
        return placeholder

    def create_sheet(self):
        return self._create_sheet_layout('it')

    def create_sheet_en(self):
        return self._create_sheet_layout('en')

    def create_sheet_de(self):
        return self._create_sheet_layout('de')

    def create_sheet_lang(self, lang):
        """The sheet in *lang*: it/en/de/fr/es/ca/ro/pt/el/pl, ar when Arabic
        can be drawn, English for the others."""
        return self._create_sheet_layout(_sheet_lang(lang))

    def _create_sheet_layout(self, lang='it'):
        ar = lang == 'ar' and arabic_ready()
        self._lang = 'ar' if ar else lang
        L = AR_LABELS['ar'] if ar else _labels(lang)
        # a blank sheet (pdf_blank_export) shows nothing for an empty value
        dash = '' if self._blank else '-'

        # Styles
        styTitle = ParagraphStyle('title', fontSize=14, fontName=FONT_BOLD, alignment=TA_CENTER, leading=16, spaceAfter=6)
        stySection = ParagraphStyle('section', fontSize=10, fontName=FONT_BOLD, alignment=TA_LEFT, leading=12, spaceBefore=8, spaceAfter=4, backColor=colors.Color(0.85, 0.85, 0.85))
        styLabel = ParagraphStyle('label', fontSize=7, fontName=FONT_BOLD, alignment=TA_LEFT, leading=9)
        styValue = ParagraphStyle('value', fontSize=8, fontName=FONT, alignment=TA_LEFT, wordWrap='CJK', leading=10)
        styDesc = ParagraphStyle('desc', fontSize=8, fontName=FONT, alignment=TA_JUSTIFY, wordWrap='CJK', leading=10)
        if ar:
            # Arabic: DejaVu, right-aligned, no CJK wrapping (it would split
            # the shaped words); values are wrapped by pdf_arabic.ar_text.
            styTitle = ar_style(styTitle, align_right=False)
            stySection = ar_style(stySection)
            styLabel = ar_style(styLabel)
            styValue = ar_style(styValue)
            styValue.wordWrap = None
            styDesc = ar_style(styDesc)
            styDesc.wordWrap = None

        class _Cell:
            """A label or value paragraph made once its column width is known."""
            def __init__(self, text, style, label):
                self.text, self.style, self.label = text, style, label

            def make(self, width):
                if not ar:
                    return Paragraph(("<b>%s</b>" % self.text) if self.label else self.text, self.style)
                size = self.style.fontSize
                if self.label:
                    return Paragraph("<b>%s</b>" % ar_text(self.text, width, size, font=AR_FONT_BOLD), self.style)
                return Paragraph(ar_text(_unescape(self.text), width, size), self.style)

        def lab(text):
            return _Cell(text, styLabel, True)

        def val(text, style=styValue):
            return _Cell(text, style, False)

        def section(text):
            if ar:
                return Paragraph(ar_text(text), stySection)
            return Paragraph(f"  {text}", stySection)

        def table(data, widths, commands, row_heights=None, pad=6):
            """Table of label/value cells; right to left for Arabic."""
            if ar:
                data, widths, commands = _mirror(data, widths, commands)
            spans = {}
            for cmd in commands:
                if cmd[0] == 'SPAN':
                    (c0, r0), (c1, r1) = cmd[1], cmd[2]
                    spans[(c0, r0)] = c1
            rows = []
            for r, row in enumerate(data):
                cells = []
                for c, cell in enumerate(row):
                    if isinstance(cell, _Cell):
                        width = sum(widths[c:spans.get((c, r), c) + 1]) - 2 * pad
                        cell = cell.make(width)
                    cells.append(cell)
                rows.append(cells)
            if row_heights is None:
                t = Table(rows, colWidths=widths)
            else:
                t = Table(rows, colWidths=widths, rowHeights=row_heights)
            t.setStyle(TableStyle(commands))
            return t

        elements = []

        # Get logo
        home = os.environ['PYARCHINIT_HOME']
        conn = Connection()
        lo_path = conn.logo_path()
        lo_path_str = lo_path['logo']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = lo_path_str if bool(lo_path_str) else '{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg')

        logo = None
        if os.path.exists(logo_path):
            try:
                logo = Image(logo_path)
                logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
                logo.drawWidth = 1.5 * inch
            except:
                pass

        # =================== PAGE 1 ===================
        # Header
        title = ar_markup("<b>%s</b>" % L['title']) if ar else f"<b>{L['title']}</b>"
        elements.append(table([[Paragraph(title, styTitle), logo if logo else '']], [14*cm, 4.5*cm], [
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
            ('BACKGROUND', (0, 0), (-1, -1), colors.Color(0.95, 0.95, 0.95)),
        ]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: IDENTIFICATION DATA
        elements.append(section(L['identification']))
        id_data = [
            [lab(L['site']), val(self.safe_str(self.sito)),
             lab(L['code']), val(f"{self.safe_str(self.sigla_struttura)} {self.safe_str(self.numero_struttura)}")],
            [lab(L['compiler']), val(self.safe_str(self.nome_compilatore)),
             lab(L['date']), val(self.safe_str(self.data_compilazione) or self.datestrfdate())],
        ]
        elements.append(table(id_data, [2.5*cm, 6.5*cm, 2.5*cm, 7*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
            ('BACKGROUND', (2, 0), (2, -1), colors.Color(0.92, 0.92, 0.92)),
        ], [0.8*cm, 0.8*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: CLASSIFICATION
        elements.append(section(L['classification']))
        class_data = [
            [lab(L['category']), val(self.safe_str(self.categoria_struttura)),
             lab(L['typology']), val(self.safe_str(self.tipologia_struttura))],
            [lab(L['definition']), val(self.safe_str(self.definizione_struttura)), '', ''],
        ]
        elements.append(table(class_data, [2.5*cm, 6.5*cm, 2.5*cm, 7*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('SPAN', (1, 1), (3, 1)),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
            ('BACKGROUND', (2, 0), (2, 0), colors.Color(0.92, 0.92, 0.92)),
        ], [0.8*cm, 0.8*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Image and Conservation section
        image_path = None if self._blank else self.get_first_image()
        if image_path and os.path.exists(image_path):
            try:
                img = Image(image_path)
                max_h, max_w = 6.5*cm, 6.5*cm
                ratio = min(max_w / img.drawWidth, max_h / img.drawHeight)
                img.drawHeight = img.drawHeight * ratio
                img.drawWidth = img.drawWidth * ratio
                img.hAlign = 'CENTER'
                image_elem = img
            except:
                image_elem = self._create_placeholder_image(6.5*cm, 6.5*cm)
        else:
            image_elem = self._create_placeholder_image(6.5*cm, 6.5*cm)

        # Conservation data
        stato_cons = self.parse_table_data(self.stato_conservazione)
        stato_str = self._join([f"{s[0]}: {s[1]}" for s in stato_cons if isinstance(s, (list, tuple)) and len(s) >= 2]) if stato_cons else ''

        left_info = [
            [lab(L['conservation'])],
            [val(stato_str or dash)],
            [Spacer(0, 0.2*cm)],
            [lab(L['topographic_rel'])],
            [val(self.safe_str(self.relazione_topografica) or dash)],
            [Spacer(0, 0.2*cm)],
            [lab(L['arch_potential'])],
            [val(self.safe_str(self.potenzialita_archeologica) or dash)],
        ]
        left_table = table(left_info, [12*cm], [('VALIGN', (0, 0), (-1, -1), 'TOP')])

        elements.append(table([[left_table, image_elem]], [12*cm, 6.5*cm], [
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ALIGN', (1, 0), (1, 0), 'CENTER'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(Spacer(0, 0.3*cm))

        # Section: SPATIAL DATA
        elements.append(section(L['spatial_data']))

        # Prospetto ingresso
        prosp_ing = self.parse_table_data(self.prospetto_ingresso)
        prosp_str = self._join([f"{p[0]}: {p[1]}" for p in prosp_ing if isinstance(p, (list, tuple)) and len(p) >= 2]) if prosp_ing else ''

        # Orientamento ambienti
        orient_amb = self.parse_table_data(self.orientamento_ambienti)
        orient_str = self._join([f"{o[0]}: {o[1]}" for o in orient_amb if isinstance(o, (list, tuple)) and len(o) >= 2]) if orient_amb else ''

        spatial_data = [
            [lab(L['articulation']), val(self.safe_str(self.articolazione)),
             lab(L['n_rooms']), val(self.safe_str(self.n_ambienti))],
            [lab(L['entrance_orient']), val(self.safe_str(self.orientamento_ingresso)),
             lab(L['planimetric_dev']), val(self.safe_str(self.sviluppo_planimetrico))],
            [lab(L['entrance_facade']), val(prosp_str or dash), '', ''],
            [lab(L['room_orient']), val(orient_str or dash), '', ''],
        ]
        elements.append(table(spatial_data, [2.5*cm, 6.5*cm, 2.5*cm, 7*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('SPAN', (1, 2), (3, 2)),
            ('SPAN', (1, 3), (3, 3)),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
            ('BACKGROUND', (2, 0), (2, 1), colors.Color(0.92, 0.92, 0.92)),
        ], [0.9*cm, 0.9*cm, 0.9*cm, 0.9*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Elementi costitutivi
        elem_cost = self.parse_table_data(self.elementi_costitutivi)
        elem_str = self._join([f"{e[0]} ({e[1]})" for e in elem_cost if isinstance(e, (list, tuple)) and len(e) >= 2]) if elem_cost else ''

        elements.append(table([[lab(L['constituent_elem']), val(elem_str or dash)]], [3.5*cm, 15*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (0, 0), colors.Color(0.92, 0.92, 0.92)),
        ], [1.5*cm]))

        elements.append(PageBreak())

        # =================== PAGE 2 ===================
        # Section: DESCRIPTION
        elements.append(section(L['description']))
        elements.append(table([[val(self.safe_str(self.descrizione) or dash, styDesc)]], [18.5*cm], [
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ], [9*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: INTERPRETATION
        elements.append(section(L['interpretation']))
        elements.append(table([[val(self.safe_str(self.interpretazione) or dash, styDesc)]], [18.5*cm], [
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ], [8*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: CHRONOLOGY
        elements.append(section(L['chronology']))
        per_init = self.safe_str(self.periodo_iniziale) if str(self.periodo_iniziale) != 'None' else ''
        fas_init = self.safe_str(self.fase_iniziale) if str(self.fase_iniziale) != 'None' else ''
        per_fin = self.safe_str(self.periodo_finale) if str(self.periodo_finale) != 'None' else ''
        fas_fin = self.safe_str(self.fase_finale) if str(self.fase_finale) != 'None' else ''

        period_data = [
            [lab(L['initial']),
             lab(L['period_start']), val(per_init or dash),
             lab(L['phase_start']), val(fas_init or dash)],
            [lab(L['final']),
             lab(L['period_end']), val(per_fin or dash),
             lab(L['phase_end']), val(fas_fin or dash)],
            [lab(L['extended_dating']), val(self.safe_str(self.datazione_estesa) or dash), '', '', ''],
        ]
        elements.append(table(period_data, [2.5*cm, 2.5*cm, 5*cm, 2.5*cm, 6*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('SPAN', (1, 2), (4, 2)),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
            ('BACKGROUND', (1, 0), (1, 1), colors.Color(0.95, 0.95, 0.95)),
            ('BACKGROUND', (3, 0), (3, 1), colors.Color(0.95, 0.95, 0.95)),
        ], [0.9*cm, 0.9*cm, 0.9*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: COMPONENTS AND MATERIALS
        elements.append(section(L['components']))

        mat_imp = self.parse_table_data(self.materiali_impiegati)
        mat_str = self._join([str(m[0]) if isinstance(m, (list, tuple)) else str(m) for m in mat_imp]) if mat_imp else ''

        elem_str_data = self.parse_table_data(self.elementi_strutturali)
        elem_str_str = self._join([f"{e[0]}: {e[1]}" for e in elem_str_data if isinstance(e, (list, tuple)) and len(e) >= 2]) if elem_str_data else ''

        comp_data = [
            [lab(L['materials']), val(mat_str or dash)],
            [lab(L['structural_elem']), val(elem_str_str or dash)],
            [lab(L['decorative_motif']), val(self.safe_str(self.motivo_decorativo) or dash)],
        ]
        elements.append(table(comp_data, [3.5*cm, 15*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
        ], [1.2*cm, 1.2*cm, 1.2*cm]))

        elements.append(PageBreak())

        # =================== PAGE 3 ===================
        # Section: MEASUREMENTS
        elements.append(section(L['measurements']))

        mis_data = self.parse_table_data(self.misure_struttura)
        mis_table_data = [[lab(L['m_type']), lab(L['m_unit']), lab(L['m_value'])]]
        for m in mis_data:
            if isinstance(m, (list, tuple)) and len(m) >= 3:
                mis_table_data.append([val(self.safe_str(m[0])), val(self.safe_str(m[1])), val(self.safe_str(m[2]))])
        # Add empty rows to fill space (at least 5 rows under the header)
        while len(mis_table_data) < 6:
            mis_table_data.append([val(''), val(''), val('')])
        elements.append(table(mis_table_data, [6*cm, 4*cm, 8.5*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.92, 0.92, 0.92)),
        ], [0.8*cm] * len(mis_table_data)))
        elements.append(Spacer(0, 0.4*cm))

        # Elevations
        elev_data = [
            [lab(L['elevation']),
             lab(L['elev_min']), val(self.safe_str(self.quota_min) or dash),
             lab(L['elev_max']), val(self.safe_str(self.quota_max) or dash),
             lab(L['elev']), val(self.safe_str(self.quota) or dash)]
        ]
        elements.append(table(elev_data, [2*cm, 2*cm, 4*cm, 2*cm, 4*cm, 1.5*cm, 3*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (0, 0), colors.Color(0.92, 0.92, 0.92)),
            ('BACKGROUND', (1, 0), (1, 0), colors.Color(0.95, 0.95, 0.95)),
            ('BACKGROUND', (3, 0), (3, 0), colors.Color(0.95, 0.95, 0.95)),
            ('BACKGROUND', (5, 0), (5, 0), colors.Color(0.95, 0.95, 0.95)),
        ], [0.9*cm]))
        elements.append(Spacer(0, 0.4*cm))

        # Section: ARCHAEOLOGICAL DATA
        elements.append(section(L['archaeological']))

        # Structure relations
        rapp_str = self.parse_table_data(self.rapporti_struttura)
        rapp_str_str = self._join([f"{r[0]}: {r[1]} {r[2]}{r[3]}" for r in rapp_str if isinstance(r, (list, tuple)) and len(r) >= 4]) if rapp_str else ''

        # Artifacts
        manuf = self.parse_table_data(self.manufatti)
        manuf_str = self._join([f"{m[0]} ({m[1]})" for m in manuf if isinstance(m, (list, tuple)) and len(m) >= 2]) if manuf else ''

        # Functional phases
        fasi = self.parse_table_data(self.fasi_funzionali)
        fasi_str = self._join([f"{f[0]}: {f[1]}" for f in fasi if isinstance(f, (list, tuple)) and len(f) >= 2]) if fasi else ''

        arch_data = [
            [lab(L['relations']), val(rapp_str_str or dash)],
            [lab(L['artifacts']), val(manuf_str or dash)],
            [lab(L['dating_elements']), val(self.safe_str(self.elementi_datanti) or dash)],
            [lab(L['functional_phases']), val(fasi_str or dash)],
        ]
        elements.append(table(arch_data, [3.5*cm, 15*cm], [
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('BACKGROUND', (0, 0), (0, -1), colors.Color(0.92, 0.92, 0.92)),
        ], [1.5*cm, 1.5*cm, 1.5*cm, 1.5*cm]))
        elements.append(Spacer(0, 0.5*cm))

        # Notes section to fill page
        elements.append(section(L['notes']))
        elements.append(table([[val('', styDesc)]], [18.5*cm], [
            ('BOX', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ], [5.5*cm]))
        elements.append(Spacer(0, 0.3*cm))

        # Footer note
        footer_text = L['footer'] if self._blank else f"{L['footer']} - {self.datestrfdate()}"
        if ar:
            elements.append(Paragraph(ar_text(footer_text),
                                      ParagraphStyle('footer_ar', fontName=AR_FONT, fontSize=7, alignment=TA_LEFT)))
        else:
            elements.append(Paragraph(f"<i>{footer_text}</i>", ParagraphStyle('footer', fontName=FONT, fontSize=7, alignment=TA_RIGHT)))

        return elements


class generate_struttura_AR_pdf:
    HOME = os.environ['PYARCHINIT_HOME']
    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")

    def datestrfdate(self):
        return date.today().strftime("%d-%m-%Y")

    def build_Struttura_AR_sheets_lang(self, records, lang):
        """The AR structure sheets in *lang* (it/en/de/fr/es/ca/ro/pt/el/pl; English
        for the other languages)."""
        lang = _sheet_lang(lang)
        L = AR_LABELS[lang]
        elements = []
        for i in range(len(records)):
            single_sheet = single_Struttura_AR_pdf_sheet(records[i])
            elements.extend(single_sheet.create_sheet_lang(lang))
            if i < len(records) - 1:
                elements.append(PageBreak())

        filename = '{}{}{}'.format(self.PDF_path, os.sep, L['file'])
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=A4,
                                    topMargin=0.8*cm, bottomMargin=0.8*cm,
                                    leftMargin=1*cm, rightMargin=1*cm)
            doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_Struttura_AR, lang))
        return filename

    #: free-text fields of the AR sheet and their share of a blank page
    BLANK_FREE_TEXT = {21: 1, 23: 1, 32: 1, 30: 1, 6: 4, 7: 3, 13: 1, 14: 1, 31: 1, 15: 1, 33: 1, 34: 1, 35: 1}

    def build_Struttura_AR_blank_sheet_lang(self, lang):
        """A blank structure sheet (the AR layout the Structure form prints)
        in *lang*, to fill in by hand (15 Dec 2026): no value, no «-», no
        date, no picture, every page filled to the bottom. Returns the
        paths written."""
        from .pdf_blank_export import empty_record, export_blank
        return export_blank(self, lambda records: self.build_Struttura_AR_sheets_lang(records, lang),
                            empty_record(37, {36: None}), lang, free_text=self.BLANK_FREE_TEXT, skip={36},
                            reserve=10)

    def build_Struttura_AR_sheets(self, records):
        return self.build_Struttura_AR_sheets_lang(records, 'it')

    def build_Struttura_AR_sheets_en(self, records):
        return self.build_Struttura_AR_sheets_lang(records, 'en')

    def build_Struttura_AR_sheets_de(self, records):
        return self.build_Struttura_AR_sheets_lang(records, 'de')
