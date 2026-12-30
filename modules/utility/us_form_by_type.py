# -*- coding: utf-8 -*-
"""Which parts of the US form are shown for each unit type.

A layer has no building technique and a wall has one length, the USM one;
a document or an extractor has no measures at all. The form hides what does
not concern the unit at hand, with three rules:

* nothing is ever cleared: hiding is only about what is on screen;
* what holds a value stays visible, so a value in the wrong place is seen
  (and saved, and corrected) instead of silently travelling along;
* while searching, or with a type nobody knows, everything is visible.
"""
from __future__ import annotations

from qgis.PyQt.QtWidgets import QComboBox, QLineEdit, QTableWidget, QTextEdit

from modules.utility.pyarchinit_i18n_stratigraphic import (
    get_unit_type_items, is_us_type, is_usm_type)

#: Nodes of the Extended Matrix that are not something found in the ground.
PARADATA_TYPES = frozenset({'DOC', 'Extractor', 'Combinar', 'property', 'CON'})

PHYSICAL_TAB = 'tab_3'
MEASURES_TAB = 'tab_7'
USM_TABS = ('tab_6', 'tab_9', 'tab_8')
#: Every tab this module may hide; the others are not its business.
MANAGED_TABS = (PHYSICAL_TAB, MEASURES_TAB) + USM_TABS

#: Same measure as «Lunghezza USM»: on a wall only that one is asked for.
US_LENGTH = ('label_87', 'lineEdit_lunghezza_max')

#: The tabs in the order of TAB_TITLES; the map preview has no .ui name.
TAB_ORDER = ('tab', 'tab_2', 'tab_12', 'tab_13', 'tab_3', 'tab_4', 'tab_7',
             'tab_5', 'tab_6', 'tab_9', 'tab_8', 'tab_11', 'tab_10', 'mapPreview')

TAB_TITLES = {
    'it': ("Dati descrittivi", "Periodizzazione", "Rapporti Stratigrafici",
           "Rapporti Stratigrafici per EM", "Dati Fisici", "Dati schedatura", "Misure",
           "Documentazione", "Tecnica Edilizia USM", "Leganti USM",
           "Altre caratteristiche USM", "Media", "Aiuto", "Anteprima mappa"),
    'en': ("Descriptive Data", "Periodization", "Stratigraphic Relations",
           "Stratigraphic Relations EM", "Physical Data", "Recording Data", "Measurements",
           "Documentation", "WSU Building Technique", "WSU Binders",
           "Other WSU Characteristics", "Media", "Help", "Map preview"),
    'de': ("Beschreibende Daten", "Periodisierung", "Stratigraphische Beziehungen",
           "Stratigraphische Beziehungen EM", "Physikalische Daten", "Aufnahmedaten",
           "Messungen", "Dokumentation", "MSE Bautechnik", "MSE Bindemittel",
           "Andere MSE Eigenschaften", "Medien", "Hilfe", "Kartenvorschau"),
    'es': ("Datos descriptivos", "Periodización", "Relaciones estratigráficas",
           "Relaciones estratigráficas EM", "Datos físicos", "Datos de ficha", "Medidas",
           "Documentación", "Técnica constructiva UEM", "Ligantes UEM",
           "Otras características UEM", "Medios", "Ayuda", "Vista previa del mapa"),
    'fr': ("Données descriptives", "Périodisation", "Relations stratigraphiques",
           "Relations stratigraphiques EM", "Données physiques", "Données de fiche",
           "Mesures", "Documentation", "Technique de construction USM", "Liants USM",
           "Autres caractéristiques USM", "Médias", "Aide", "Aperçu de la carte"),
    'ar': ("بيانات وصفية", "التأريخ الزمني", "العلاقات الطبقية", "العلاقات الطبقية EM",
           "البيانات الفيزيائية", "بيانات البطاقة", "القياسات", "التوثيق",
           "تقنية البناء WSU", "المواد الرابطة WSU", "خصائص أخرى WSU", "الوسائط",
           "مساعدة", "معاينة الخريطة"),
    'ca': ("Dades descriptives", "Periodització", "Relacions estratigràfiques",
           "Relacions estratigràfiques EM", "Dades físiques", "Dades de fitxa", "Mesures",
           "Documentació", "Tècnica constructiva UEM", "Lligants UEM",
           "Altres característiques UEM", "Mèdia", "Ajuda", "Vista prèvia del mapa"),
    'ro': ("Date descriptive", "Periodizare", "Relații stratigrafice",
           "Relații stratigrafice EM", "Date fizice", "Date de înregistrare", "Măsurători",
           "Documentație", "Tehnica de construcție USZ", "Lianți USZ",
           "Alte caracteristici USZ", "Media", "Ajutor", "Previzualizare hartă"),
    'pt': ("Dados descritivos", "Periodização", "Relações estratigráficas",
           "Relações estratigráficas EM", "Dados físicos", "Dados de registo", "Medições",
           "Documentação", "Técnica construtiva UEM", "Ligantes UEM",
           "Outras características UEM", "Média", "Ajuda", "Pré-visualização do mapa"),
    'el': ("Περιγραφικά δεδομένα", "Περιοδολόγηση", "Στρωματογραφικές σχέσεις",
           "Στρωματογραφικές σχέσεις EM", "Φυσικά δεδομένα", "Δεδομένα καταγραφής",
           "Μετρήσεις", "Τεκμηρίωση", "Οικοδομική τεχνική ΤΣΜ", "Συνδετικά υλικά ΤΣΜ",
           "Άλλα χαρακτηριστικά ΤΣΜ", "Πολυμέσα", "Βοήθεια", "Προεπισκόπηση χάρτη"),
    'pl': ("Dane opisowe", "Periodyzacja", "Relacje stratygraficzne",
           "Relacje stratygraficzne EM", "Dane fizyczne", "Dane rejestracji", "Pomiary",
           "Dokumentacja", "Technika budowlana JSM", "Spoiwa JSM", "Inne cechy JSM",
           "Media", "Pomoc", "Podgląd mapy"),
}


def translate_tabs(form, lang):
    """Give the tabs of *form* their titles in *lang* (English if unknown)."""
    tabs = form.tabWidget
    for name, title in zip(TAB_ORDER, TAB_TITLES.get(lang, TAB_TITLES['en'])):
        page = getattr(form, name, None)
        index = tabs.indexOf(page) if page is not None else -1
        if index >= 0:
            tabs.setTabText(index, title)


def kind_of_unit(unit_type):
    """'us', 'usm', 'paradata', or None for an empty or unknown type."""
    code = str(unit_type or '').strip()
    if is_usm_type(code):
        return 'usm'
    if code in PARADATA_TYPES:
        return 'paradata'
    if is_us_type(code) or code in get_unit_type_items('it'):
        return 'us'
    return None


def tabs_to_hide(kind):
    if kind == 'us':
        return USM_TABS
    if kind == 'paradata':
        return MANAGED_TABS
    return ()


def _filled(text):
    return str(text or '').strip() not in ('', 'None')


def has_values(widget):
    """True when any field inside *widget* holds something."""
    for field in widget.findChildren(QLineEdit):
        if _filled(field.text()):
            return True
    for field in widget.findChildren(QComboBox):
        if _filled(field.currentText()):
            return True
    for field in widget.findChildren(QTextEdit):
        if _filled(field.toPlainText()):
            return True
    for table in widget.findChildren(QTableWidget):
        for row in range(table.rowCount()):
            for column in range(table.columnCount()):
                item = table.item(row, column)
                if item is not None and _filled(item.text()):
                    return True
    return False


def show_for_unit_type(form, unit_type, searching=False):
    """Show in *form* only what concerns *unit_type*."""
    tabs = form.tabWidget
    if not hasattr(tabs, 'setTabVisible'):       # Qt < 5.15
        return
    kind = None if searching else kind_of_unit(unit_type)

    hidden = [name for name in tabs_to_hide(kind)
              if not has_values(getattr(form, name))]
    # Leave a tab before it disappears, or Qt opens whichever comes next.
    if tabs.currentWidget() in [getattr(form, name) for name in hidden]:
        landing = MEASURES_TAB if kind == 'us' else 'tab'
        tabs.setCurrentWidget(getattr(form, landing))
    for name in MANAGED_TABS:
        index = tabs.indexOf(getattr(form, name))
        if index >= 0:
            tabs.setTabVisible(index, name not in hidden)

    show_length = kind != 'usm' or _filled(form.lineEdit_lunghezza_max.text())
    for name in US_LENGTH:
        getattr(form, name).setVisible(show_length)
