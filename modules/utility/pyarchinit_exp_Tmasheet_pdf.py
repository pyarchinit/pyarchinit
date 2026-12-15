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
from xml.sax.saxutils import escape as _xml_escape
from qgis.PyQt.QtWidgets import QDialog, QMessageBox
from .pdf_page_label import page_label, lang_canvas, label_font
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

# TMA sheet in fr/es/ca/ro/pt/el and en/de/pl (15 Dec 2026): until then these
# languages got the Italian sheet. Same ICCD «Tabella Materiali» structure and sections,
# every word translated (keys: the Italian words of the layout). The record
# values are not translated, except the layout's own defaults (storage
# «Magazzino», «scavo archeologico»), listed in _TMA_SHEET_DEFAULTS.
TMA_SHEET_LABELS = {
    'fr': {
        'SCHEDA TMA': 'FICHE TMA (TABLEAU DU MOBILIER ARCHÉOLOGIQUE)',
        '[Immagine non disponibile]': '[Image non disponible]',
        '1. INFORMAZIONI DI BASE': '1. INFORMATIONS DE BASE',
        'Località': 'Localité', 'Area': 'Zone', 'US': 'US',
        'Numero Cassetta': 'Numéro de caisse', 'Inventariati': 'Inventoriés',
        'Materiale componente': 'Matériau constitutif', 'Fascia cronologica': 'Fourchette chronologique',
        '2. LOCALIZZAZIONE': '2. LOCALISATION',
        'Tipologia': 'Type', 'Denominazione': 'Dénomination', 'Vecchia collocazione': 'Ancien emplacement',
        'Magazzino': 'Dépôt', 'Magazzino 1': 'Dépôt 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODE DE DÉCOUVERTE',
        'Tipo di reperimento': 'Type de découverte', 'scavo archeologico': 'fouille archéologique',
        'Denominazione dello scavo': 'Nom de la fouille', 'Settore': 'Secteur', 'Saggio': 'Sondage',
        'Vano/Locus': 'Pièce/Locus', 'Data': 'Date',
        '4. DATI ANALITICI': '4. DONNÉES ANALYTIQUES',
        'Indicazioni sugli oggetti': 'Indications sur les objets',
        'Indicazione oggetti': 'Indications sur les objets',
        '5. FONTI E DOCUMENTI': '5. SOURCES ET DOCUMENTS',
        'Doc. fotografica_tipo': 'Doc. photographique : type',
        'Doc. fotografica_codice': 'Doc. photographique : code',
        'Doc. grafica_tipo': 'Doc. graphique : type',
        'Doc. grafica_codice': 'Doc. graphique : code',
        'Doc. grafica_autore': 'Doc. graphique : auteur',
        '6. COMPILAZIONE': '6. RÉDACTION',
        'Data compilazione': 'Date de rédaction', 'Nome compilatore': 'Nom du rédacteur',
        '7. MATERIALE': '7. MOBILIER',
        'Nessun materiale registrato': 'Aucun mobilier enregistré', 'Non specificato': 'Non spécifié',
        'Definizione': 'Définition', 'Classe': 'Classe', 'Prec. tipologica': 'Précision typologique',
        'Cronologia': 'Chronologie', 'Quantità': 'Quantité', 'Peso': 'Poids',
    },
    'es': {
        'SCHEDA TMA': 'FICHA TMA (TABLA DE MATERIALES ARQUEOLÓGICOS)',
        '[Immagine non disponibile]': '[Imagen no disponible]',
        '1. INFORMAZIONI DI BASE': '1. INFORMACIÓN BÁSICA',
        'Località': 'Localidad', 'Area': 'Área', 'US': 'UE',
        'Numero Cassetta': 'Número de caja', 'Inventariati': 'Inventariados',
        'Materiale componente': 'Material componente', 'Fascia cronologica': 'Franja cronológica',
        '2. LOCALIZZAZIONE': '2. UBICACIÓN',
        'Tipologia': 'Tipo', 'Denominazione': 'Denominación', 'Vecchia collocazione': 'Ubicación anterior',
        'Magazzino': 'Almacén', 'Magazzino 1': 'Almacén 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODO DE HALLAZGO',
        'Tipo di reperimento': 'Tipo de hallazgo', 'scavo archeologico': 'excavación arqueológica',
        'Denominazione dello scavo': 'Nombre de la excavación', 'Settore': 'Sector', 'Saggio': 'Sondeo',
        'Vano/Locus': 'Estancia/Locus', 'Data': 'Fecha',
        '4. DATI ANALITICI': '4. DATOS ANALÍTICOS',
        'Indicazioni sugli oggetti': 'Indicaciones sobre los objetos',
        'Indicazione oggetti': 'Indicaciones sobre los objetos',
        '5. FONTI E DOCUMENTI': '5. FUENTES Y DOCUMENTOS',
        'Doc. fotografica_tipo': 'Doc. fotográfica: tipo',
        'Doc. fotografica_codice': 'Doc. fotográfica: código',
        'Doc. grafica_tipo': 'Doc. gráfica: tipo',
        'Doc. grafica_codice': 'Doc. gráfica: código',
        'Doc. grafica_autore': 'Doc. gráfica: autor',
        '6. COMPILAZIONE': '6. CUMPLIMENTACIÓN',
        'Data compilazione': 'Fecha de cumplimentación', 'Nome compilatore': 'Nombre del redactor',
        '7. MATERIALE': '7. MATERIALES',
        'Nessun materiale registrato': 'Ningún material registrado', 'Non specificato': 'No especificado',
        'Definizione': 'Definición', 'Classe': 'Clase', 'Prec. tipologica': 'Precisión tipológica',
        'Cronologia': 'Cronología', 'Quantità': 'Cantidad', 'Peso': 'Peso',
    },
    'ca': {
        'SCHEDA TMA': 'FITXA TMA (TAULA DE MATERIALS ARQUEOLÒGICS)',
        '[Immagine non disponibile]': '[Imatge no disponible]',
        '1. INFORMAZIONI DI BASE': '1. INFORMACIÓ BÀSICA',
        'Località': 'Localitat', 'Area': 'Àrea', 'US': 'UE',
        'Numero Cassetta': 'Número de caixa', 'Inventariati': 'Inventariats',
        'Materiale componente': 'Material component', 'Fascia cronologica': 'Franja cronològica',
        '2. LOCALIZZAZIONE': '2. UBICACIÓ',
        'Tipologia': 'Tipus', 'Denominazione': 'Denominació', 'Vecchia collocazione': 'Ubicació anterior',
        'Magazzino': 'Magatzem', 'Magazzino 1': 'Magatzem 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODALITAT DE TROBALLA',
        'Tipo di reperimento': 'Tipus de troballa', 'scavo archeologico': 'excavació arqueològica',
        'Denominazione dello scavo': "Nom de l'excavació", 'Settore': 'Sector', 'Saggio': 'Sondatge',
        'Vano/Locus': 'Estança/Locus', 'Data': 'Data',
        '4. DATI ANALITICI': '4. DADES ANALÍTIQUES',
        'Indicazioni sugli oggetti': 'Indicacions sobre els objectes',
        'Indicazione oggetti': 'Indicacions sobre els objectes',
        '5. FONTI E DOCUMENTI': '5. FONTS I DOCUMENTS',
        'Doc. fotografica_tipo': 'Doc. fotogràfica: tipus',
        'Doc. fotografica_codice': 'Doc. fotogràfica: codi',
        'Doc. grafica_tipo': 'Doc. gràfica: tipus',
        'Doc. grafica_codice': 'Doc. gràfica: codi',
        'Doc. grafica_autore': 'Doc. gràfica: autor',
        '6. COMPILAZIONE': '6. REDACCIÓ',
        'Data compilazione': 'Data de redacció', 'Nome compilatore': 'Nom del redactor',
        '7. MATERIALE': '7. MATERIALS',
        'Nessun materiale registrato': 'Cap material registrat', 'Non specificato': 'No especificat',
        'Definizione': 'Definició', 'Classe': 'Classe', 'Prec. tipologica': 'Precisió tipològica',
        'Cronologia': 'Cronologia', 'Quantità': 'Quantitat', 'Peso': 'Pes',
    },
    'ro': {
        'SCHEDA TMA': 'FIȘĂ TMA (TABEL DE MATERIALE ARHEOLOGICE)',
        '[Immagine non disponibile]': '[Imagine indisponibilă]',
        '1. INFORMAZIONI DI BASE': '1. INFORMAȚII DE BAZĂ',
        'Località': 'Localitate', 'Area': 'Zonă', 'US': 'US',
        'Numero Cassetta': 'Număr cutie', 'Inventariati': 'Inventariate',
        'Materiale componente': 'Material component', 'Fascia cronologica': 'Interval cronologic',
        '2. LOCALIZZAZIONE': '2. LOCALIZARE',
        'Tipologia': 'Tip', 'Denominazione': 'Denumire', 'Vecchia collocazione': 'Amplasare anterioară',
        'Magazzino': 'Depozit', 'Magazzino 1': 'Depozit 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODUL DE DESCOPERIRE',
        'Tipo di reperimento': 'Tip de descoperire', 'scavo archeologico': 'săpătură arheologică',
        'Denominazione dello scavo': 'Denumirea săpăturii', 'Settore': 'Sector', 'Saggio': 'Sondaj',
        'Vano/Locus': 'Încăpere/Locus', 'Data': 'Data',
        '4. DATI ANALITICI': '4. DATE ANALITICE',
        'Indicazioni sugli oggetti': 'Indicații privind obiectele',
        'Indicazione oggetti': 'Indicații privind obiectele',
        '5. FONTI E DOCUMENTI': '5. SURSE ȘI DOCUMENTE',
        'Doc. fotografica_tipo': 'Doc. fotografică: tip',
        'Doc. fotografica_codice': 'Doc. fotografică: cod',
        'Doc. grafica_tipo': 'Doc. grafică: tip',
        'Doc. grafica_codice': 'Doc. grafică: cod',
        'Doc. grafica_autore': 'Doc. grafică: autor',
        '6. COMPILAZIONE': '6. COMPLETARE',
        'Data compilazione': 'Data completării', 'Nome compilatore': 'Numele autorului fișei',
        '7. MATERIALE': '7. MATERIAL',
        'Nessun materiale registrato': 'Niciun material înregistrat', 'Non specificato': 'Nespecificat',
        'Definizione': 'Definiție', 'Classe': 'Clasă', 'Prec. tipologica': 'Precizare tipologică',
        'Cronologia': 'Cronologie', 'Quantità': 'Cantitate', 'Peso': 'Greutate',
    },
    'pt': {
        'SCHEDA TMA': 'FICHA TMA (TABELA DE MATERIAIS ARQUEOLÓGICOS)',
        '[Immagine non disponibile]': '[Imagem não disponível]',
        '1. INFORMAZIONI DI BASE': '1. INFORMAÇÕES DE BASE',
        'Località': 'Localidade', 'Area': 'Área', 'US': 'UE',
        'Numero Cassetta': 'Número da caixa', 'Inventariati': 'Inventariados',
        'Materiale componente': 'Material componente', 'Fascia cronologica': 'Intervalo cronológico',
        '2. LOCALIZZAZIONE': '2. LOCALIZAÇÃO',
        'Tipologia': 'Tipo', 'Denominazione': 'Denominação', 'Vecchia collocazione': 'Localização anterior',
        'Magazzino': 'Depósito', 'Magazzino 1': 'Depósito 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODO DE ACHADO',
        'Tipo di reperimento': 'Tipo de achado', 'scavo archeologico': 'escavação arqueológica',
        'Denominazione dello scavo': 'Nome da escavação', 'Settore': 'Setor', 'Saggio': 'Sondagem',
        'Vano/Locus': 'Compartimento/Locus', 'Data': 'Data',
        '4. DATI ANALITICI': '4. DADOS ANALÍTICOS',
        'Indicazioni sugli oggetti': 'Indicações sobre os objetos',
        'Indicazione oggetti': 'Indicações sobre os objetos',
        '5. FONTI E DOCUMENTI': '5. FONTES E DOCUMENTOS',
        'Doc. fotografica_tipo': 'Doc. fotográfica: tipo',
        'Doc. fotografica_codice': 'Doc. fotográfica: código',
        'Doc. grafica_tipo': 'Doc. gráfica: tipo',
        'Doc. grafica_codice': 'Doc. gráfica: código',
        'Doc. grafica_autore': 'Doc. gráfica: autor',
        '6. COMPILAZIONE': '6. PREENCHIMENTO',
        'Data compilazione': 'Data de preenchimento', 'Nome compilatore': 'Nome do autor da ficha',
        '7. MATERIALE': '7. MATERIAL',
        'Nessun materiale registrato': 'Nenhum material registado', 'Non specificato': 'Não especificado',
        'Definizione': 'Definição', 'Classe': 'Classe', 'Prec. tipologica': 'Precisão tipológica',
        'Cronologia': 'Cronologia', 'Quantità': 'Quantidade', 'Peso': 'Peso',
    },
    'el': {
        'SCHEDA TMA': 'ΔΕΛΤΙΟ TMA (ΠΙΝΑΚΑΣ ΑΡΧΑΙΟΛΟΓΙΚΟΥ ΥΛΙΚΟΥ)',
        '[Immagine non disponibile]': '[Μη διαθέσιμη εικόνα]',
        '1. INFORMAZIONI DI BASE': '1. ΒΑΣΙΚΕΣ ΠΛΗΡΟΦΟΡΙΕΣ',
        'Località': 'Τοποθεσία', 'Area': 'Περιοχή', 'US': 'ΣΜ',
        'Numero Cassetta': 'Αριθμός κιβωτίου', 'Inventariati': 'Καταγεγραμμένα',
        'Materiale componente': 'Συστατικό υλικό', 'Fascia cronologica': 'Χρονολογικό εύρος',
        '2. LOCALIZZAZIONE': '2. ΘΕΣΗ ΦΥΛΑΞΗΣ',
        'Tipologia': 'Τύπος', 'Denominazione': 'Ονομασία', 'Vecchia collocazione': 'Προηγούμενη θέση',
        'Magazzino': 'Αποθήκη', 'Magazzino 1': 'Αποθήκη 1',
        "3. MODALITA' DI REPERIMENTO": '3. ΤΡΟΠΟΣ ΕΥΡΕΣΗΣ',
        'Tipo di reperimento': 'Τύπος εύρεσης', 'scavo archeologico': 'αρχαιολογική ανασκαφή',
        'Denominazione dello scavo': 'Ονομασία ανασκαφής', 'Settore': 'Τομέας', 'Saggio': 'Τομή',
        'Vano/Locus': 'Χώρος/Locus', 'Data': 'Ημερομηνία',
        '4. DATI ANALITICI': '4. ΑΝΑΛΥΤΙΚΑ ΣΤΟΙΧΕΙΑ',
        'Indicazioni sugli oggetti': 'Στοιχεία για τα αντικείμενα',
        'Indicazione oggetti': 'Στοιχεία για τα αντικείμενα',
        '5. FONTI E DOCUMENTI': '5. ΠΗΓΕΣ ΚΑΙ ΕΓΓΡΑΦΑ',
        'Doc. fotografica_tipo': 'Φωτογρ. τεκμηρίωση: τύπος',
        'Doc. fotografica_codice': 'Φωτογρ. τεκμηρίωση: κωδικός',
        'Doc. grafica_tipo': 'Σχεδ. τεκμηρίωση: τύπος',
        'Doc. grafica_codice': 'Σχεδ. τεκμηρίωση: κωδικός',
        'Doc. grafica_autore': 'Σχεδ. τεκμηρίωση: σχεδιαστής',
        '6. COMPILAZIONE': '6. ΣΥΝΤΑΞΗ',
        'Data compilazione': 'Ημερομηνία σύνταξης', 'Nome compilatore': 'Όνομα συντάκτη',
        '7. MATERIALE': '7. ΥΛΙΚΟ',
        'Nessun materiale registrato': 'Δεν έχει καταγραφεί υλικό', 'Non specificato': 'Μη καθορισμένο',
        'Definizione': 'Ορισμός', 'Classe': 'Κλάση', 'Prec. tipologica': 'Τυπολογική εξειδίκευση',
        'Cronologia': 'Χρονολόγηση', 'Quantità': 'Ποσότητα', 'Peso': 'Βάρος',
    },
    # en/de/pl (15 Dec 2026): until then these three got the Italian words
    'en': {
        'SCHEDA TMA': 'TMA SHEET (ARCHAEOLOGICAL MATERIAL TABLE)',
        '[Immagine non disponibile]': '[Image not available]',
        '1. INFORMAZIONI DI BASE': '1. BASIC INFORMATION',
        'Località': 'Locality', 'Area': 'Area', 'US': 'SU',
        'Numero Cassetta': 'Box number', 'Inventariati': 'Inventoried',
        'Materiale componente': 'Component material', 'Fascia cronologica': 'Chronological range',
        '2. LOCALIZZAZIONE': '2. LOCATION',
        'Tipologia': 'Type', 'Denominazione': 'Name', 'Vecchia collocazione': 'Former location',
        'Magazzino': 'Storeroom', 'Magazzino 1': 'Storeroom 1',
        "3. MODALITA' DI REPERIMENTO": '3. MODE OF RECOVERY',
        'Tipo di reperimento': 'Type of recovery', 'scavo archeologico': 'archaeological excavation',
        'Denominazione dello scavo': 'Excavation name', 'Settore': 'Sector', 'Saggio': 'Trench',
        'Vano/Locus': 'Room/Locus', 'Data': 'Date',
        '4. DATI ANALITICI': '4. ANALYTICAL DATA',
        'Indicazioni sugli oggetti': 'Notes on the objects',
        'Indicazione oggetti': 'Notes on the objects',
        '5. FONTI E DOCUMENTI': '5. SOURCES AND DOCUMENTS',
        'Doc. fotografica_tipo': 'Photographic doc.: type',
        'Doc. fotografica_codice': 'Photographic doc.: code',
        'Doc. grafica_tipo': 'Graphic doc.: type',
        'Doc. grafica_codice': 'Graphic doc.: code',
        'Doc. grafica_autore': 'Graphic doc.: author',
        '6. COMPILAZIONE': '6. RECORDING',
        'Data compilazione': 'Recording date', 'Nome compilatore': 'Recorded by',
        '7. MATERIALE': '7. MATERIAL',
        'Nessun materiale registrato': 'No material recorded', 'Non specificato': 'Not specified',
        'Definizione': 'Definition', 'Classe': 'Class', 'Prec. tipologica': 'Typological detail',
        'Cronologia': 'Chronology', 'Quantità': 'Quantity', 'Peso': 'Weight',
    },
    'de': {
        'SCHEDA TMA': 'TMA-FORMULAR (TABELLE ARCHÄOLOGISCHER MATERIALIEN)',
        '[Immagine non disponibile]': '[Bild nicht verfügbar]',
        '1. INFORMAZIONI DI BASE': '1. GRUNDDATEN',
        'Località': 'Ort', 'Area': 'Areal', 'US': 'SE',
        'Numero Cassetta': 'Kistennummer', 'Inventariati': 'Inventarisiert',
        'Materiale componente': 'Materialbestandteil', 'Fascia cronologica': 'Zeitstellung',
        '2. LOCALIZZAZIONE': '2. STANDORT',
        'Tipologia': 'Typ', 'Denominazione': 'Bezeichnung', 'Vecchia collocazione': 'Früherer Standort',
        'Magazzino': 'Magazin', 'Magazzino 1': 'Magazin 1',
        "3. MODALITA' DI REPERIMENTO": '3. AUFFINDUNGSART',
        'Tipo di reperimento': 'Art der Auffindung', 'scavo archeologico': 'archäologische Ausgrabung',
        'Denominazione dello scavo': 'Name der Grabung', 'Settore': 'Sektor', 'Saggio': 'Schnitt',
        'Vano/Locus': 'Raum/Locus', 'Data': 'Datum',
        '4. DATI ANALITICI': '4. ANALYTISCHE DATEN',
        'Indicazioni sugli oggetti': 'Angaben zu den Objekten',
        'Indicazione oggetti': 'Angaben zu den Objekten',
        '5. FONTI E DOCUMENTI': '5. QUELLEN UND DOKUMENTE',
        'Doc. fotografica_tipo': 'Fotodokumentation: Typ',
        'Doc. fotografica_codice': 'Fotodokumentation: Code',
        'Doc. grafica_tipo': 'Zeichnerische Dok.: Typ',
        'Doc. grafica_codice': 'Zeichnerische Dok.: Code',
        'Doc. grafica_autore': 'Zeichnerische Dok.: Autor',
        '6. COMPILAZIONE': '6. ERFASSUNG',
        'Data compilazione': 'Erfassungsdatum', 'Nome compilatore': 'Erfasst von',
        '7. MATERIALE': '7. MATERIAL',
        'Nessun materiale registrato': 'Kein Material erfasst', 'Non specificato': 'Nicht angegeben',
        'Definizione': 'Bestimmung', 'Classe': 'Klasse', 'Prec. tipologica': 'Typologische Präzisierung',
        'Cronologia': 'Zeitstellung', 'Quantità': 'Anzahl', 'Peso': 'Gewicht',
    },
    'pl': {
        'SCHEDA TMA': 'KARTA TMA (TABELA MATERIAŁÓW ARCHEOLOGICZNYCH)',
        '[Immagine non disponibile]': '[Obraz niedostępny]',
        '1. INFORMAZIONI DI BASE': '1. INFORMACJE PODSTAWOWE',
        'Località': 'Miejscowość', 'Area': 'Obszar', 'US': 'JS',
        'Numero Cassetta': 'Numer skrzynki', 'Inventariati': 'Zinwentaryzowane',
        'Materiale componente': 'Materiał składowy', 'Fascia cronologica': 'Przedział chronologiczny',
        '2. LOCALIZZAZIONE': '2. LOKALIZACJA',
        'Tipologia': 'Typ', 'Denominazione': 'Nazwa', 'Vecchia collocazione': 'Poprzednie miejsce',
        'Magazzino': 'Magazyn', 'Magazzino 1': 'Magazyn 1',
        "3. MODALITA' DI REPERIMENTO": '3. SPOSÓB POZYSKANIA',
        'Tipo di reperimento': 'Rodzaj pozyskania', 'scavo archeologico': 'wykopaliska archeologiczne',
        'Denominazione dello scavo': 'Nazwa wykopalisk', 'Settore': 'Sektor', 'Saggio': 'Wykop',
        'Vano/Locus': 'Pomieszczenie/Locus', 'Data': 'Data',
        '4. DATI ANALITICI': '4. DANE ANALITYCZNE',
        'Indicazioni sugli oggetti': 'Uwagi o zabytkach',
        'Indicazione oggetti': 'Uwagi o zabytkach',
        '5. FONTI E DOCUMENTI': '5. ŹRÓDŁA I DOKUMENTY',
        'Doc. fotografica_tipo': 'Dok. fotograficzna: typ',
        'Doc. fotografica_codice': 'Dok. fotograficzna: kod',
        'Doc. grafica_tipo': 'Dok. rysunkowa: typ',
        'Doc. grafica_codice': 'Dok. rysunkowa: kod',
        'Doc. grafica_autore': 'Dok. rysunkowa: autor',
        '6. COMPILAZIONE': '6. OPRACOWANIE',
        'Data compilazione': 'Data opracowania', 'Nome compilatore': 'Opracował(a)',
        '7. MATERIALE': '7. MATERIAŁ',
        'Nessun materiale registrato': 'Nie zarejestrowano materiału', 'Non specificato': 'Nie określono',
        'Definizione': 'Określenie', 'Classe': 'Klasa', 'Prec. tipologica': 'Uściślenie typologiczne',
        'Cronologia': 'Chronologia', 'Quantità': 'Liczba', 'Peso': 'Waga',
    },
}
# record-value defaults of the layout, translated with the labels
_TMA_SHEET_DEFAULTS = ('Magazzino', 'Magazzino 1', 'scavo archeologico')
# file name of the sheet: (prefix, word for «cassetta»), ASCII
TMA_SHEET_FILES = {'fr': ('Fiche_TMA', 'caisse'), 'es': ('Ficha_TMA', 'caja'), 'ca': ('Fitxa_TMA', 'caixa'),
                   'ro': ('Fisa_TMA', 'cutia'), 'pt': ('Ficha_TMA', 'caixa'), 'el': ('Deltio_TMA', 'kivotio'),
                   'en': ('TMA_Sheet', 'box'), 'de': ('TMA_Formular', 'Kiste'), 'pl': ('Karta_TMA', 'skrzynka')}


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
        self.setFont(label_font(getattr(self, "pdf_lang", None), "Helvetica"), 8)
        self.drawCentredString(A4[0]/2, 20 * mm,
                             page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None)))


class generate_tma_pdf:
    HOME = os.environ['PYARCHINIT_HOME']
    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")
    blank = False    # True: the sheet to fill in by hand (build_tma_blank_pdf)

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
        self._labels = None   # TMA_SHEET_LABELS[lang], set by _set_lang (fr/es/ca/ro/pt/el)
        self.pdf_lang = None  # language of the page numbers, set by single_TMA_pdf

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
        
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_TMAsheet, self.pdf_lang))

    def create_sheet_it(self):
        """Italian version - same as default create_sheet"""
        return self.create_sheet()

    def create_sheet_de(self):
        """German TMA sheet: the Italian ICCD layout with German words."""
        self._set_lang('de')
        return self.create_sheet()

    def create_sheet_en(self):
        """English TMA sheet: the Italian ICCD layout with English words."""
        self._set_lang('en')
        return self.create_sheet()

    def _set_lang(self, lang):
        """Words and file name of the sheet in *lang* (one of TMA_SHEET_LABELS)."""
        self._labels = TMA_SHEET_LABELS[lang]
        prefix, box = TMA_SHEET_FILES[lang]
        self.file_name = "%s_%s_%s_%s.pdf" % (prefix, self.record.sito, box, self.record.cassetta)
        self.file_path = os.path.join(self.PDF_path, self.file_name)

    def create_sheet_fr(self):
        """French TMA sheet: the Italian ICCD layout with French words."""
        self._set_lang('fr')
        return self.create_sheet()

    def create_sheet_es(self):
        """Spanish TMA sheet: the Italian ICCD layout with Spanish words."""
        self._set_lang('es')
        return self.create_sheet()

    def create_sheet_ar(self):
        """Arabic TMA sheet: the Italian ICCD layout with Arabic words, right
        to left (the Italian sheet when Arabic cannot be drawn)."""
        self._ar = arabic_ready()
        return self.create_sheet()

    def create_sheet_ca(self):
        """Catalan TMA sheet: the Italian ICCD layout with Catalan words."""
        self._set_lang('ca')
        return self.create_sheet()

    def create_sheet_ro(self):
        """Romanian TMA sheet: the Italian ICCD layout with Romanian words."""
        self._set_lang('ro')
        return self.create_sheet()

    def create_sheet_pt(self):
        """Portuguese TMA sheet: the Italian ICCD layout with Portuguese words."""
        self._set_lang('pt')
        return self.create_sheet()

    def create_sheet_el(self):
        """Greek TMA sheet: the Italian ICCD layout with Greek words."""
        self._set_lang('el')
        return self.create_sheet()

    def create_sheet_pl(self):
        """Polish TMA sheet: the Italian ICCD layout with Polish words.

        Drawn in Cambria: the Helvetica of the Italian layout has no glyphs
        for ą ć ę ł ń ś ź ż.
        """
        self._set_lang('pl')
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
        """*text* of the Italian layout, in the sheet's language (Arabic, or
        one of TMA_SHEET_LABELS); unchanged for the Italian layout."""
        if self._ar:
            return TMA_SHEET_AR.get(text, text)
        if self._labels:
            return self._labels.get(text, text)
        return text

    def _p(self, text, style='Normal_small', width=85 * mm - 12):
        """A value paragraph (plain text, escaped here); Arabic values
        wrapped at *width* points."""
        if self._ar:
            return Paragraph(ar_text(text, width, self.styles[style].fontSize), self.styles[style])
        return Paragraph(_xml_escape('' if text is None else str(text)), self.styles[style])

    def _head(self, text):
        """White title of a section on the navy band."""
        if self._ar:
            return Paragraph("<font color='white'><b>%s</b></font>" % ar_text(self._t(text)), self.styles['Normal'])
        return Paragraph("<font color='white'><b>%s</b></font>" % self._t(text), self.styles['Normal'])

    def _details(self, rows):
        """Label/value table of a section; right to left for Arabic."""
        if self._ar:
            out = []
            for label, value in rows:
                if not isinstance(value, Paragraph):
                    value = self._p(self._t(value), 'Normal')
                out.append([value, Paragraph(ar_text(self._t(label), 85 * mm - 12, 10), self.styles['Bold'])])
            rows = out
        elif self._labels:
            rows = [[self._t(label),
                     self._t(value) if isinstance(value, str) and value in _TMA_SHEET_DEFAULTS else value]
                    for label, value in rows]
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
            title_data = [[Paragraph("<b>%s</b>" % self._t("SCHEDA TMA"), self.styles['Bold_large'])]]
        if self.blank:      # blank sheet: the title only, no picture placeholder
            table = Table(title_data, colWidths=[170*mm])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12), ('BOX', (0, 0), (-1, -1), 1, colors.black)]))
            return table
        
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
            ["Tipologia", str(self.record.ldct) if self.record.ldct else ("" if self.blank else "Magazzino")],
            ["Denominazione", str(self.record.ldcn) if self.record.ldcn else ("" if self.blank else "Magazzino 1")],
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
        
        if self.blank:      # blank sheet: the column heads and empty rows
            elements.append(self._blank_materials_table())
            return elements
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
                def_header_data = [[Paragraph(f"<b>{self._t('Definizione')}: {_xml_escape(str(definition))}</b>",
                                              self.styles['Normal'])]]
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
            elif self._labels:                             # wrapped, in Cambria
                head_style = ParagraphStyle('TMA_mat_head', parent=self.styles['Bold'], fontSize=8, leading=9)
                material_headers = [Paragraph(h, head_style) for h in material_headers]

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
        
    #: empty rows of the blank sheet's materials table (they then grow to
    #: fill the page; 15 rows of 0.8 cm fit under sections 5 and 6)
    BLANK_MATERIAL_ROWS = 15

    def _blank_materials_table(self):
        """The materials table of the blank sheet: the column heads of
        _create_section_ma and BLANK_MATERIAL_ROWS empty rows."""
        heads = [self._t(h) for h in ('Classe', 'Prec. tipologica', 'Definizione', 'Cronologia', 'Quantità', 'Peso')]
        widths = [30*mm, 35*mm, 35*mm, 30*mm, 20*mm, 20*mm]
        if self._ar:
            heads = [Paragraph("<b>%s</b>" % ar_text(h, w - 6, 8, font=AR_FONT_BOLD), self.styles['Bold'])
                     for h, w in zip(heads, widths)][::-1]
            widths = widths[::-1]
        else:
            head_style = ParagraphStyle('TMA_mat_head_blank', parent=self.styles['Bold'], fontSize=8, leading=9)
            heads = [Paragraph(h, head_style) for h in heads]
        table = Table([heads] + [[''] * 6 for _ in range(self.BLANK_MATERIAL_ROWS)], colWidths=widths)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#CCCCCC")),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ('RIGHTPADDING', (0, 0), (-1, -1), 3),
        ]))
        return table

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
    from .pdf_lang_builder import pdf_builder, pdf_lang
    tma_pdf = generate_tma_pdf(data)
    tma_pdf.pdf_lang = pdf_lang(lang)
    pdf_builder(tma_pdf, 'create_sheet', lang)()
    return tma_pdf.file_path


class _BlankTMARecord(object):
    """A TMA record with every field empty (blank sheet)."""

    def __getattr__(self, key):
        if key.startswith('__'):
            raise AttributeError(key)
        return ''


def build_tma_blank_pdf(lang='it'):
    """The TMA sheet of ``lang`` to fill in by hand (15 Dec 2026): the ICCD
    layout of single_TMA_pdf with no values, no defaults («Magazzino»), no
    date, no picture, on two full pages: sections 1-4 (the object notes
    taking the free height), then sections 5-6 and the materials table
    with empty rows down to the bottom. Every field is at least one
    handwritten line tall. Written as «<sheet>_<blank>.pdf»; returns the
    path."""
    from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, write_blank_pdf
    from .pdf_lang_builder import pdf_lang
    lang = pdf_lang(lang)
    tma = generate_tma_pdf([_BlankTMARecord(), [], ''])
    tma.blank = True
    tma.pdf_lang = lang
    tma.datestrfdate = lambda: ''
    name = 'Scheda_TMA.pdf'
    if lang == 'ar':
        tma._ar = arabic_ready()
    elif lang != 'it':
        if lang not in TMA_SHEET_FILES:
            lang = 'en'
        tma._set_lang(lang)
        name = TMA_SHEET_FILES[lang][0] + '.pdf'
    tma._use_unicode_font()
    if tma._ar:
        tma._use_arabic_font()

    def parts(section):
        """A section's band and detail table as two flowables (the detail
        table can then grow)."""
        cells = getattr(section, '_cellvalues', None)
        if cells and len(cells) == 2 and all(isinstance(r[0], Table) for r in cells):
            return [cells[0][0], cells[1][0]]
        return [section]

    def page(sections, grows):
        flow, grow = [], []
        for k, (section, g) in enumerate(zip(sections, grows)):
            if k:
                flow.append(Spacer(1, 6))
                grow.append(None)
            if isinstance(section, list):            # materials: band + table
                items = section
            else:
                items = parts(section)
            flow += items
            grow += [None] * (len(items) - 1) + [g]
        return FillFrame(flow, grow)

    line = HAND_LINE
    first = page([tma._create_header(), tma._create_section_cd(), tma._create_section_og(),
                  tma._create_section_lc(), tma._create_section_la()],
                 [None,
                  Grow(rows=(4, 5), floor=line, floor_rows='all', share=1),
                  Grow(rows=(2,), floor=line, floor_rows='all', share=1),
                  Grow(rows=(), floor=line, floor_rows='all', share=0),
                  Grow(rows=(0,), floor=line, floor_rows='all', share=4)])
    second = page([tma._create_section_re(), tma._create_section_dt(), tma._create_section_ma()],
                  [Grow(rows=(), floor=line, floor_rows='all', share=0),
                   Grow(rows=(), floor=line, floor_rows='all', share=0),
                   Grow(rows=range(1, 1 + tma.BLANK_MATERIAL_ROWS), floor=line,
                        floor_rows=range(1, 1 + tma.BLANK_MATERIAL_ROWS), share=1)])
    return write_blank_pdf(tma.PDF_path, name, tma.pdf_lang, [first, second],
                           lang_canvas(NumberedCanvas_TMAsheet, tma.pdf_lang), pagesize=A4,
                           topMargin=20*mm, bottomMargin=30*mm, leftMargin=20*mm, rightMargin=20*mm)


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
    # fr/es/ca/ro/pt/el (15 Dec 2026): until then they printed the English list
    'fr': {'title': 'LISTE DES TABLEAUX DU MOBILIER ARCHÉOLOGIQUE (TMA)', 'date': 'Date',
           'filters': 'Filtres appliqués', 'material': 'Matériau', 'category': 'Catégorie',
           'headers': ['Localité', 'Zone', 'US', 'Caisse', 'Chronologie', 'Matériau',
                       'Catégorie', 'Classe', 'Définition', 'Quantité', 'Poids'],
           'file': 'Liste_TMA'},
    'es': {'title': 'LISTA DE TABLAS DE MATERIALES ARQUEOLÓGICOS (TMA)', 'date': 'Fecha',
           'filters': 'Filtros aplicados', 'material': 'Material', 'category': 'Categoría',
           'headers': ['Localidad', 'Área', 'UE', 'Caja', 'Cronología', 'Material',
                       'Categoría', 'Clase', 'Definición', 'Cantidad', 'Peso'],
           'file': 'Lista_TMA'},
    'ca': {'title': 'LLISTA DE TAULES DE MATERIALS ARQUEOLÒGICS (TMA)', 'date': 'Data',
           'filters': 'Filtres aplicats', 'material': 'Material', 'category': 'Categoria',
           'headers': ['Localitat', 'Àrea', 'UE', 'Caixa', 'Cronologia', 'Material',
                       'Categoria', 'Classe', 'Definició', 'Quantitat', 'Pes'],
           'file': 'Llista_TMA'},
    'ro': {'title': 'LISTA TABELELOR DE MATERIALE ARHEOLOGICE (TMA)', 'date': 'Data',
           'filters': 'Filtre aplicate', 'material': 'Material', 'category': 'Categorie',
           'headers': ['Localitate', 'Zonă', 'US', 'Cutie', 'Cronologie', 'Material',
                       'Categorie', 'Clasă', 'Definiție', 'Cantitate', 'Greutate'],
           'file': 'Lista_TMA'},
    'pt': {'title': 'LISTA DE TABELAS DE MATERIAIS ARQUEOLÓGICOS (TMA)', 'date': 'Data',
           'filters': 'Filtros aplicados', 'material': 'Material', 'category': 'Categoria',
           'headers': ['Localidade', 'Área', 'UE', 'Caixa', 'Cronologia', 'Material',
                       'Categoria', 'Classe', 'Definição', 'Quantidade', 'Peso'],
           'file': 'Lista_TMA'},
    'el': {'title': 'ΚΑΤΑΛΟΓΟΣ ΠΙΝΑΚΩΝ ΑΡΧΑΙΟΛΟΓΙΚΟΥ ΥΛΙΚΟΥ (TMA)', 'date': 'Ημερομηνία',
           'filters': 'Εφαρμοσμένα φίλτρα', 'material': 'Υλικό', 'category': 'Κατηγορία',
           'headers': ['Τοποθεσία', 'Περιοχή', 'ΣΜ', 'Κιβώτιο', 'Χρονολόγηση', 'Υλικό',
                       'Κατηγορία', 'Κλάση', 'Ορισμός', 'Πλήθος', 'Βάρος'],
           'file': 'Katalogos_TMA'},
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
