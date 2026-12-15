#! /usr/bin/env python
# -*- coding: utf-8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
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
 *   (at your option) any later version.  #simple                          *
 *                                                                         *
 ***************************************************************************/
"""
import ast
import logging
import os
import random
import sqlite3


from qgis.PyQt.QtGui import *
from qgis.PyQt.QtWidgets import *


from qgis.core import *
from qgis.gui import *
# Importazioni necessarie
from qgis.PyQt.QtWidgets import (QProgressBar, QApplication, QMessageBox,
                                 QWidget, QVBoxLayout, QTextEdit, QPushButton,
                                 QHBoxLayout, QLabel)
from qgis.PyQt.QtCore import Qt, QTimer
from qgis.PyQt.QtGui import QFont

import time
import threading
from collections import defaultdict, deque
from graphviz import Digraph
import pickle
import hashlib
import urllib.request
import urllib.error

from ..utility.create_style import ThesaurusStyler, USViewStyler, apply_stratigraphic_order
from ..utility.view_styles_apply import apply_view_style, enforce_unit_order

#: I motori SQLAlchemy per leggere gli stili delle viste, uno per connessione.
_MOTORI_STILI = {}
from ..utility.settings import Settings
from ..utility.pyarchinit_i18n_stratigraphic import (
    COVERS_GROUP, FILLS_GROUP, CUTS_GROUP, ABUTS_GROUP,
    SAME_AS_GROUP, CONNECTED_GROUP,
)

from ..db.pyarchinit_conn_strings import Connection

try:
    import pyarchinit_core as _rust
    HAS_RUST = True
except ImportError:
    HAS_RUST = False

class Pyarchinit_pyqgis(QDialog):

    HOME = os.environ['PYARCHINIT_HOME']
    FILEPATH = os.path.dirname(__file__)
    LAYER_STYLE_PATH = '{}{}{}{}'.format(FILEPATH, os.sep, 'styles', os.sep)
    LAYER_STYLE_PATH_SPATIALITE = '{}{}{}{}'.format(FILEPATH, os.sep, 'styles_spatialite', os.sep)
    #SRS = 3004
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    USLayerId = ""

    LAYERS_DIZ = {"1": "pyarchinit_campionature",
                  "2": "pyarchinit_individui",
                  "3": "pyarchinit_linee_rif",
                  "4": "pyarchinit_punti_rif",
                  "5": "pyarchinit_quote",
                  "6": "pyarchinit_quote_view",
                  "7": "pyarchinit_ripartizioni_spaziali",
                  "8": "pyarchinit_sezioni",
                  "9": "pyarchinit_siti",
                  "10": "pyarchinit_strutture_ipotesi",
                  "11": "pyarchinit_us_view",
                  "12": "pyunitastratigrafiche",
                  "13": "pyarchinit_documentazione",
                  "14": "pyarchinit_doc_view",
                  "15": "pyarchinit_us_view",  # per documentazione
                  "16": "pyarchinit_us_negative_doc",  # per documentazione
                  "17": "pyarchinit_us_negative_doc_view",  # per documentazione
                  "18": "pyarchinit_site_view",
                  "19": "pyarchinit_siti_polygonal",
                  "20": "pyarchinit_siti_polygonal_view",
                  "21": "pyarchinit_site_view",
                  "22": "pyarchinit_strutture_view",
                  "23": "pyarchinit_tomba_view",
                  "24": "pyarchinit_tafonomia",
                  "25": "pyarchinit_doc_view_b",
                  "26": "pyarchinit_reperti",
                  "27": "pyarchinit_reperti_view",
                  "28": "pyarchinit_sezioni_view",
                  "29": "pyunitastratigrafiche_usm",
                  "30": "pyarchinit_usm_view",
                  "31": "pyarchinit_quote_usm",
                  "32": "pyarchinit_quote_usm_view",
                  "33": "pyarchinit_ut_point",
                  "34": "pyarchinit_ut_line",
                  "35": "pyarchinit_ut_polygon",
                  "36": "pyarchinit_ut_point_view",
                  "37": "pyarchinit_ut_line_view",
                  "38": "pyarchinit_ut_polygon_view"
                  }
    if L=='it':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Punti di campionatura",
                              "pyarchinit_individui": "Individui",
                              "pyarchinit_linee_rif": "Linee di riferimento",
                              "pyarchinit_punti_rif": "Punti di riferimento",
                              "pyarchinit_quote": "Quote US disegno",
                              "pyarchinit_quote_view": "Quote US Vista",
                              "pyarchinit_ripartizioni_spaziali": "Ripartizioni spaziali",
                              "pyarchinit_sezioni": "Sezioni di scavo",
                              "pyarchinit_siti": "Localizzazione siti puntuale",
                              "pyarchinit_strutture_ipotesi": "Ipotesi strutture da scavo",
                              "pyarchinit_us_view": "US Vista",
                              "pyunitastratigrafiche": "Unità Stratigrafiche disegno",
                              "pyarchinit_documentazione": "Registro documentazione",
                              "pyarchinit_doc_view": "Documentazione Vista",
                              "pyarchinit_us_negative_doc": "US Negative per sezioni/elevati",
                              "pyarchinit_us_negative_doc_view": "Vista US Negative per sezioni/elevati",
                              "pyarchinit_site_view": "Localizzazione siti Vista",
                              "pyarchinit_siti_polygonal": "Perimetrazione siti poligonali",
                              "pyarchinit_siti_polygonal_view": "Perimetrazione siti poligonali Vista",
                              #"pyarchinit_site_view": "Localizzazione siti puntuale Vista",
                              "pyarchinit_strutture_view": "Ipotesi strutture da scavo Vista",
                              "pyarchinit_tomba_view": "Tomba View",
                              "pyarchinit_tafonomia": "Tomba",
                              "pyarchinit_doc_view_b": "Documentazione Vista B",
                              "pyarchinit_reperti": "Reperti",
                              "pyarchinit_reperti_view": "Reperti view",
                              "pyarchinit_sezioni_view": "Sezioni di scavo Vista",
                              "pyunitastratigrafiche_usm":"Unità Stratigrafiche Verticali disegno",
                              "pyarchinit_usm_view":"USM Vista",
                              "pyarchinit_quote_usm":"Quote Verticali disegno",
                              "pyarchinit_quote_usm_view":"Quote USM Vista",
                              "pyarchinit_ut_point": "UT Punti disegno",
                              "pyarchinit_ut_line": "UT Linee disegno",
                              "pyarchinit_ut_polygon": "UT Poligoni disegno"

                              }
    elif L=='de':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Probenmesspunkte",
                              "pyarchinit_individui": "Individuen",
                              "pyarchinit_linee_rif": "Bezugslinien",
                              "pyarchinit_punti_rif": "Bezugspunkte",
                              "pyarchinit_quote": "Nivellements der SE",
                              "pyarchinit_quote_view": "Nivellements Ansicht der SE",
                              "pyarchinit_ripartizioni_spaziali": "Ausgrabungsstättenunterteilungen",
                              "pyarchinit_sezioni": "Profile",
                              "pyarchinit_siti": "Genauer Ausgrabungsstättenbereich",
                              "pyarchinit_strutture_ipotesi": "Vorläufige Strukturinterpretation der Grabung",
                              "pyarchinit_us_view": "SE Ansicht",
                              "pyunitastratigrafiche": "Zeichnung der Stratigraphischen Einheiten",
                              "pyarchinit_documentazione": "Dokumentation zurücksetzen",
                              "pyarchinit_doc_view": "Dokumentation Ansicht",
                              "pyarchinit_us_negative_doc": "SE-Negativ für profile/groß",
                              "pyarchinit_us_negative_doc_view": "SE Ansicht Negative für profile/groß",
                              #"pyarchinit_site_view": "Genauer Ausgrabungsstättenbereich Ansicht",
                              "pyarchinit_siti_polygonal": "Perimeterstand Ausgrabungsstätte poligonal",
                              "pyarchinit_siti_polygonal_view": "Perimeterstand Ausgrabungsstätte poligonal Ansicht",
                              "pyarchinit_site_view": "Genauer Ausgrabungsstättenbereich Ansicht",
                              "pyarchinit_strutture_view": "Vorläufige Strukturinterpretation der Grabung Ansicht",
                              "pyarchinit_tomba_view": "Taphonomie Ansicht",
                              "pyarchinit_tafonomia": "Taphonomie",
                              "pyarchinit_doc_view_b": "Dokumentation Ansicht B",
                              "pyarchinit_reperti": "Artefakt",
                              "pyarchinit_reperti_view": "Artefakt view",
                              "pyarchinit_sezioni_view": "Profile view",
                              "pyunitastratigrafiche_usm":"SEW",
                              "pyarchinit_usm_view":"SEW Ansicht",
                              "pyarchinit_quote_usm":"Nivellements Ansicht der SEW",
                              "pyarchinit_quote_usm_view":"Nivellements Ansicht der SEW",
                              "pyarchinit_ut_point": "UT Punkte Zeichnung",
                              "pyarchinit_ut_line": "UT Linien Zeichnung",
                              "pyarchinit_ut_polygon": "UT Polygone Zeichnung"

                              }
    elif L=='en':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Samples point",
                              "pyarchinit_individui": "Individual",
                              "pyarchinit_linee_rif": "Reference line",
                              "pyarchinit_punti_rif": "Reference point",
                              "pyarchinit_quote": "SU elevation",
                              "pyarchinit_quote_view": "SU elevation view",
                              "pyarchinit_ripartizioni_spaziali": "Spatial allocation",
                              "pyarchinit_sezioni": "Excavation section",
                              "pyarchinit_siti": "Point site localization",
                              "pyarchinit_strutture_ipotesi": "Hypothetical excavation structures",
                              "pyarchinit_us_view": "SU view",
                              "pyunitastratigrafiche": "SU drawing",
                              "pyarchinit_documentazione": "Documentation register",
                              "pyarchinit_doc_view": "Documentation view",
                              "pyarchinit_us_negative_doc": "Negative SU for section/elevation",
                              "pyarchinit_us_negative_doc_view": "Negative SU for section/elevation view",
                              "pyarchinit_siti_polygonal": "Areal site",
                              "pyarchinit_siti_polygonal_view": "Areal site view",
                              "pyarchinit_site_view": "Site point view",
                              "pyarchinit_strutture_view": "Hypothetical excavation structures view",
                              "pyarchinit_tomba_view": "Taphonomy view",
                              "pyarchinit_tafonomia": "Taphonomy",
                              "pyarchinit_doc_view_b": "Documentation view B",
                              "pyarchinit_reperti": "Artefact",
                              "pyarchinit_reperti_view": "Artefact view",
                              "pyarchinit_sezioni_view": "Excavation section view",
                              "pyunitastratigrafiche_usm": "SUW drawing",
                              "pyarchinit_usm_view": "SUW View",
                              "pyarchinit_quote_usm": "SUW Elevation",
                              "pyarchinit_quote_usm_view": "SUW Elevation View",
                              "pyarchinit_ut_point": "UT Points drawing",
                              "pyarchinit_ut_line": "UT Lines drawing",
                              "pyarchinit_ut_polygon": "UT Polygons drawing"
                              }
    elif L=='es':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Puntos de muestreo",
                              "pyarchinit_individui": "Individuos",
                              "pyarchinit_linee_rif": "Líneas de referencia",
                              "pyarchinit_punti_rif": "Puntos de referencia",
                              "pyarchinit_quote": "Cotas UE dibujo",
                              "pyarchinit_quote_view": "Cotas UE vista",
                              "pyarchinit_ripartizioni_spaziali": "Subdivisiones espaciales",
                              "pyarchinit_sezioni": "Secciones de excavación",
                              "pyarchinit_siti": "Localización puntual de sitios",
                              "pyarchinit_strutture_ipotesi": "Hipótesis de estructuras de excavación",
                              "pyarchinit_us_view": "UE vista",
                              "pyunitastratigrafiche": "Unidades Estratigráficas dibujo",
                              "pyarchinit_documentazione": "Registro de documentación",
                              "pyarchinit_doc_view": "Documentación vista",
                              "pyarchinit_us_negative_doc": "UE negativas para secciones/alzados",
                              "pyarchinit_us_negative_doc_view": "Vista UE negativas para secciones/alzados",
                              "pyarchinit_siti_polygonal": "Perímetro de sitios poligonales",
                              "pyarchinit_siti_polygonal_view": "Perímetro de sitios poligonales vista",
                              "pyarchinit_site_view": "Localización puntual vista",
                              "pyarchinit_strutture_view": "Hipótesis de estructuras vista",
                              "pyarchinit_tomba_view": "Vista tafonomía",
                              "pyarchinit_tafonomia": "Tafonomía",
                              "pyarchinit_doc_view_b": "Documentación vista B",
                              "pyarchinit_reperti": "Hallazgos",
                              "pyarchinit_reperti_view": "Hallazgos vista",
                              "pyarchinit_sezioni_view": "Secciones de excavación vista",
                              "pyunitastratigrafiche_usm": "UEM dibujo",
                              "pyarchinit_usm_view": "UEM vista",
                              "pyarchinit_quote_usm": "Cotas UEM",
                              "pyarchinit_quote_usm_view": "Cotas UEM vista",
                              "pyarchinit_ut_point": "UT Puntos dibujo",
                              "pyarchinit_ut_line": "UT Líneas dibujo",
                              "pyarchinit_ut_polygon": "UT Polígonos dibujo"
                              }
    elif L=='fr':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Points d’échantillonnage",
                              "pyarchinit_individui": "Individus",
                              "pyarchinit_linee_rif": "Lignes de référence",
                              "pyarchinit_punti_rif": "Points de référence",
                              "pyarchinit_quote": "Cotes US dessin",
                              "pyarchinit_quote_view": "Cotes US vue",
                              "pyarchinit_ripartizioni_spaziali": "Répartitions spatiales",
                              "pyarchinit_sezioni": "Coupes de fouille",
                              "pyarchinit_siti": "Localisation ponctuelle des sites",
                              "pyarchinit_strutture_ipotesi": "Hypothèses de structures de fouille",
                              "pyarchinit_us_view": "US vue",
                              "pyunitastratigrafiche": "Unités Stratigraphiques dessin",
                              "pyarchinit_documentazione": "Registre de documentation",
                              "pyarchinit_doc_view": "Documentation vue",
                              "pyarchinit_us_negative_doc": "US négatives pour coupes/élévations",
                              "pyarchinit_us_negative_doc_view": "Vue US négatives pour coupes/élévations",
                              "pyarchinit_siti_polygonal": "Périmètre polygonal des sites",
                              "pyarchinit_siti_polygonal_view": "Périmètre polygonal des sites vue",
                              "pyarchinit_site_view": "Localisation ponctuelle vue",
                              "pyarchinit_strutture_view": "Hypothèses de structures vue",
                              "pyarchinit_tomba_view": "Vue taphonomie",
                              "pyarchinit_tafonomia": "Taphonomie",
                              "pyarchinit_doc_view_b": "Documentation vue B",
                              "pyarchinit_reperti": "Objets",
                              "pyarchinit_reperti_view": "Objets vue",
                              "pyarchinit_sezioni_view": "Coupes de fouille vue",
                              "pyunitastratigrafiche_usm": "USM dessin",
                              "pyarchinit_usm_view": "USM vue",
                              "pyarchinit_quote_usm": "Cotes USM",
                              "pyarchinit_quote_usm_view": "Cotes USM vue",
                              "pyarchinit_ut_point": "UT Points dessin",
                              "pyarchinit_ut_line": "UT Lignes dessin",
                              "pyarchinit_ut_polygon": "UT Polygones dessin"
                              }
    elif L=='ar':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "نقاط أخذ العينات",
                              "pyarchinit_individui": "أفراد",
                              "pyarchinit_linee_rif": "خطوط مرجعية",
                              "pyarchinit_punti_rif": "نقاط مرجعية",
                              "pyarchinit_quote": "مناسيب وحدة طبقية رسم",
                              "pyarchinit_quote_view": "مناسيب وحدة طبقية عرض",
                              "pyarchinit_ripartizioni_spaziali": "تقسيمات مكانية",
                              "pyarchinit_sezioni": "مقاطع حفر",
                              "pyarchinit_siti": "تحديد مواقع نقطي",
                              "pyarchinit_strutture_ipotesi": "فرضيات هياكل الحفر",
                              "pyarchinit_us_view": "وحدة طبقية عرض",
                              "pyunitastratigrafiche": "وحدات طبقية رسم",
                              "pyarchinit_documentazione": "سجل التوثيق",
                              "pyarchinit_doc_view": "التوثيق عرض",
                              "pyarchinit_us_negative_doc": "وحدات سلبية للمقاطع/الواجهات",
                              "pyarchinit_us_negative_doc_view": "عرض وحدات سلبية",
                              "pyarchinit_siti_polygonal": "محيط مواقع مضلعة",
                              "pyarchinit_siti_polygonal_view": "محيط مواقع مضلعة عرض",
                              "pyarchinit_site_view": "تحديد موقع نقطي عرض",
                              "pyarchinit_strutture_view": "فرضيات هياكل عرض",
                              "pyarchinit_tomba_view": "عرض تافونومي",
                              "pyarchinit_tafonomia": "تافونوميا",
                              "pyarchinit_doc_view_b": "التوثيق عرض ب",
                              "pyarchinit_reperti": "لقى",
                              "pyarchinit_reperti_view": "لقى عرض",
                              "pyarchinit_sezioni_view": "مقاطع حفر عرض",
                              "pyunitastratigrafiche_usm": "وحدات جدارية رسم",
                              "pyarchinit_usm_view": "وحدات جدارية عرض",
                              "pyarchinit_quote_usm": "مناسيب وحدات جدارية",
                              "pyarchinit_quote_usm_view": "مناسيب وحدات جدارية عرض",
                              "pyarchinit_ut_point": "UT نقاط رسم",
                              "pyarchinit_ut_line": "UT خطوط رسم",
                              "pyarchinit_ut_polygon": "UT مضلعات رسم"
                              }
    elif L=='ca':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Punts de mostreig",
                              "pyarchinit_individui": "Individus",
                              "pyarchinit_linee_rif": "Línies de referència",
                              "pyarchinit_punti_rif": "Punts de referència",
                              "pyarchinit_quote": "Cotes UE dibuix",
                              "pyarchinit_quote_view": "Cotes UE vista",
                              "pyarchinit_ripartizioni_spaziali": "Subdivisions espacials",
                              "pyarchinit_sezioni": "Seccions d’excavació",
                              "pyarchinit_siti": "Localització puntual de jaciments",
                              "pyarchinit_strutture_ipotesi": "Hipòtesis d’estructures d’excavació",
                              "pyarchinit_us_view": "UE vista",
                              "pyunitastratigrafiche": "Unitats Estratigràfiques dibuix",
                              "pyarchinit_documentazione": "Registre de documentació",
                              "pyarchinit_doc_view": "Documentació vista",
                              "pyarchinit_us_negative_doc": "UE negatives per seccions/alçats",
                              "pyarchinit_us_negative_doc_view": "Vista UE negatives per seccions/alçats",
                              "pyarchinit_siti_polygonal": "Perímetre de jaciments poligonals",
                              "pyarchinit_siti_polygonal_view": "Perímetre de jaciments poligonals vista",
                              "pyarchinit_site_view": "Localització puntual vista",
                              "pyarchinit_strutture_view": "Hipòtesis d’estructures vista",
                              "pyarchinit_tomba_view": "Vista tafonomia",
                              "pyarchinit_tafonomia": "Tafonomia",
                              "pyarchinit_doc_view_b": "Documentació vista B",
                              "pyarchinit_reperti": "Troballes",
                              "pyarchinit_reperti_view": "Troballes vista",
                              "pyarchinit_sezioni_view": "Seccions d’excavació vista",
                              "pyunitastratigrafiche_usm": "UEM dibuix",
                              "pyarchinit_usm_view": "UEM vista",
                              "pyarchinit_quote_usm": "Cotes UEM",
                              "pyarchinit_quote_usm_view": "Cotes UEM vista",
                              "pyarchinit_ut_point": "UT Punts dibuix",
                              "pyarchinit_ut_line": "UT Línies dibuix",
                              "pyarchinit_ut_polygon": "UT Polígons dibuix"
                              }
    elif L=='ro':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Puncte de eșantionare",
                              "pyarchinit_individui": "Indivizi",
                              "pyarchinit_linee_rif": "Linii de referință",
                              "pyarchinit_punti_rif": "Puncte de referință",
                              "pyarchinit_quote": "Cote US desen",
                              "pyarchinit_quote_view": "Cote US vizualizare",
                              "pyarchinit_ripartizioni_spaziali": "Repartiții spațiale",
                              "pyarchinit_sezioni": "Secțiuni de săpătură",
                              "pyarchinit_siti": "Localizare punctuală situri",
                              "pyarchinit_strutture_ipotesi": "Ipoteze structuri de săpătură",
                              "pyarchinit_us_view": "US vizualizare",
                              "pyunitastratigrafiche": "Unități Stratigrafice desen",
                              "pyarchinit_documentazione": "Registru documentație",
                              "pyarchinit_doc_view": "Documentație vizualizare",
                              "pyarchinit_us_negative_doc": "US negative pentru secțiuni/elevații",
                              "pyarchinit_us_negative_doc_view": "Vizualizare US negative pentru secțiuni/elevații",
                              "pyarchinit_siti_polygonal": "Perimetru situri poligonale",
                              "pyarchinit_siti_polygonal_view": "Perimetru situri poligonale vizualizare",
                              "pyarchinit_site_view": "Localizare punctuală vizualizare",
                              "pyarchinit_strutture_view": "Ipoteze structuri vizualizare",
                              "pyarchinit_tomba_view": "Vizualizare tafonomie",
                              "pyarchinit_tafonomia": "Tafonomie",
                              "pyarchinit_doc_view_b": "Documentație vizualizare B",
                              "pyarchinit_reperti": "Artefacte",
                              "pyarchinit_reperti_view": "Artefacte vizualizare",
                              "pyarchinit_sezioni_view": "Secțiuni de săpătură vizualizare",
                              "pyunitastratigrafiche_usm": "USZ desen",
                              "pyarchinit_usm_view": "USZ vizualizare",
                              "pyarchinit_quote_usm": "Cote USZ",
                              "pyarchinit_quote_usm_view": "Cote USZ vizualizare",
                              "pyarchinit_ut_point": "UT Puncte desen",
                              "pyarchinit_ut_line": "UT Linii desen",
                              "pyarchinit_ut_polygon": "UT Poligoane desen"
                              }
    elif L=='pt':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Pontos de amostragem",
                              "pyarchinit_individui": "Indivíduos",
                              "pyarchinit_linee_rif": "Linhas de referência",
                              "pyarchinit_punti_rif": "Pontos de referência",
                              "pyarchinit_quote": "Cotas UE desenho",
                              "pyarchinit_quote_view": "Cotas UE vista",
                              "pyarchinit_ripartizioni_spaziali": "Repartições espaciais",
                              "pyarchinit_sezioni": "Secções de escavação",
                              "pyarchinit_siti": "Localização pontual de sítios",
                              "pyarchinit_strutture_ipotesi": "Hipóteses de estruturas de escavação",
                              "pyarchinit_us_view": "UE vista",
                              "pyunitastratigrafiche": "Unidades Estratigráficas desenho",
                              "pyarchinit_documentazione": "Registo de documentação",
                              "pyarchinit_doc_view": "Documentação vista",
                              "pyarchinit_us_negative_doc": "UE negativas para secções/elevações",
                              "pyarchinit_us_negative_doc_view": "Vista UE negativas para secções/elevações",
                              "pyarchinit_siti_polygonal": "Perímetro de sítios poligonais",
                              "pyarchinit_siti_polygonal_view": "Perímetro de sítios poligonais vista",
                              "pyarchinit_site_view": "Localização pontual vista",
                              "pyarchinit_strutture_view": "Hipóteses de estruturas vista",
                              "pyarchinit_tomba_view": "Vista tafonomia",
                              "pyarchinit_tafonomia": "Tafonomia",
                              "pyarchinit_doc_view_b": "Documentação vista B",
                              "pyarchinit_reperti": "Achados",
                              "pyarchinit_reperti_view": "Achados vista",
                              "pyarchinit_sezioni_view": "Secções de escavação vista",
                              "pyunitastratigrafiche_usm": "UEP desenho",
                              "pyarchinit_usm_view": "UEP vista",
                              "pyarchinit_quote_usm": "Cotas UEP",
                              "pyarchinit_quote_usm_view": "Cotas UEP vista",
                              "pyarchinit_ut_point": "UT Pontos desenho",
                              "pyarchinit_ut_line": "UT Linhas desenho",
                              "pyarchinit_ut_polygon": "UT Polígonos desenho"
                              }
    elif L=='el':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Σημεία δειγματοληψίας",
                              "pyarchinit_individui": "Άτομα",
                              "pyarchinit_linee_rif": "Γραμμές αναφοράς",
                              "pyarchinit_punti_rif": "Σημεία αναφοράς",
                              "pyarchinit_quote": "Υψόμετρα ΣΜ σχέδιο",
                              "pyarchinit_quote_view": "Υψόμετρα ΣΜ προβολή",
                              "pyarchinit_ripartizioni_spaziali": "Χωρικές κατανομές",
                              "pyarchinit_sezioni": "Τομές ανασκαφής",
                              "pyarchinit_siti": "Σημειακός εντοπισμός θέσεων",
                              "pyarchinit_strutture_ipotesi": "Υποθέσεις κατασκευών ανασκαφής",
                              "pyarchinit_us_view": "ΣΜ προβολή",
                              "pyunitastratigrafiche": "Στρωματογραφικές Ενότητες σχέδιο",
                              "pyarchinit_documentazione": "Μητρώο τεκμηρίωσης",
                              "pyarchinit_doc_view": "Τεκμηρίωση προβολή",
                              "pyarchinit_us_negative_doc": "Αρνητικές ΣΜ για τομές/όψεις",
                              "pyarchinit_us_negative_doc_view": "Προβολή αρνητικών ΣΜ για τομές/όψεις",
                              "pyarchinit_siti_polygonal": "Περίμετρος πολυγωνικών θέσεων",
                              "pyarchinit_siti_polygonal_view": "Περίμετρος πολυγωνικών θέσεων προβολή",
                              "pyarchinit_site_view": "Σημειακός εντοπισμός προβολή",
                              "pyarchinit_strutture_view": "Υποθέσεις κατασκευών προβολή",
                              "pyarchinit_tomba_view": "Προβολή ταφονομίας",
                              "pyarchinit_tafonomia": "Ταφονομία",
                              "pyarchinit_doc_view_b": "Τεκμηρίωση προβολή Β",
                              "pyarchinit_reperti": "Ευρήματα",
                              "pyarchinit_reperti_view": "Ευρήματα προβολή",
                              "pyarchinit_sezioni_view": "Τομές ανασκαφής προβολή",
                              "pyunitastratigrafiche_usm": "ΤΣΜ σχέδιο",
                              "pyarchinit_usm_view": "ΤΣΜ προβολή",
                              "pyarchinit_quote_usm": "Υψόμετρα ΤΣΜ",
                              "pyarchinit_quote_usm_view": "Υψόμετρα ΤΣΜ προβολή",
                              "pyarchinit_ut_point": "UT Σημεία σχέδιο",
                              "pyarchinit_ut_line": "UT Γραμμές σχέδιο",
                              "pyarchinit_ut_polygon": "UT Πολύγωνα σχέδιο"
                              }
    elif L=='pl':
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Punkty pobrania próbek",
                              "pyarchinit_individui": "Osobniki",
                              "pyarchinit_linee_rif": "Linie odniesienia",
                              "pyarchinit_punti_rif": "Punkty odniesienia",
                              "pyarchinit_quote": "Rzędne JS rysunek",
                              "pyarchinit_quote_view": "Rzędne JS widok",
                              "pyarchinit_ripartizioni_spaziali": "Podziały przestrzenne",
                              "pyarchinit_sezioni": "Przekroje wykopaliskowe",
                              "pyarchinit_siti": "Punktowa lokalizacja stanowisk",
                              "pyarchinit_strutture_ipotesi": "Hipotezy struktur wykopaliskowych",
                              "pyarchinit_us_view": "JS widok",
                              "pyunitastratigrafiche": "Jednostki stratygraficzne rysunek",
                              "pyarchinit_documentazione": "Rejestr dokumentacji",
                              "pyarchinit_doc_view": "Dokumentacja widok",
                              "pyarchinit_us_negative_doc": "Negatywne JS dla przekrojów/elewacji",
                              "pyarchinit_us_negative_doc_view": "Widok negatywnych JS dla przekrojów/elewacji",
                              "pyarchinit_siti_polygonal": "Obwód stanowisk poligonalnych",
                              "pyarchinit_siti_polygonal_view": "Obwód stanowisk poligonalnych widok",
                              "pyarchinit_site_view": "Lokalizacja punktowa widok",
                              "pyarchinit_strutture_view": "Hipotezy struktur widok",
                              "pyarchinit_tomba_view": "Widok tafonomii",
                              "pyarchinit_tafonomia": "Tafonomia",
                              "pyarchinit_doc_view_b": "Dokumentacja widok B",
                              "pyarchinit_reperti": "Zabytki",
                              "pyarchinit_reperti_view": "Zabytki widok",
                              "pyarchinit_sezioni_view": "Przekroje wykopaliskowe widok",
                              "pyunitastratigrafiche_usm": "JSM rysunek",
                              "pyarchinit_usm_view": "JSM widok",
                              "pyarchinit_quote_usm": "Rzędne JSM",
                              "pyarchinit_quote_usm_view": "Rzędne JSM widok",
                              "pyarchinit_ut_point": "UT Punkty rysunek",
                              "pyarchinit_ut_line": "UT Linie rysunek",
                              "pyarchinit_ut_polygon": "UT Poligony rysunek"
                              }
    else:
        LAYERS_CONVERT_DIZ = {"pyarchinit_campionature": "Samples point",
                              "pyarchinit_individui": "Individual",
                              "pyarchinit_linee_rif": "Reference line",
                              "pyarchinit_punti_rif": "Reference point",
                              "pyarchinit_quote": "SU elevation",
                              "pyarchinit_quote_view": "SU elevation view",
                              "pyarchinit_ripartizioni_spaziali": "Spatial allocation",
                              "pyarchinit_sezioni": "Excavation section",
                              "pyarchinit_siti": "Point site localization",
                              "pyarchinit_strutture_ipotesi": "Hypothetical excavation structures",
                              "pyarchinit_us_view": "SU view",
                              "pyunitastratigrafiche": "SU drawing",
                              "pyarchinit_documentazione": "Documentation register",
                              "pyarchinit_doc_view": "Documentation view",
                              "pyarchinit_us_negative_doc": "Negative SU for section/elevation",
                              "pyarchinit_us_negative_doc_view": "Negative SU for section/elevation view",
                              "pyarchinit_siti_polygonal": "Areal site",
                              "pyarchinit_siti_polygonal_view": "Areal site view",
                              "pyarchinit_site_view": "Site point view",
                              "pyarchinit_strutture_view": "Hypothetical excavation structures view",
                              "pyarchinit_tomba_view": "Taphonomy view",
                              "pyarchinit_tafonomia": "Taphonomy",
                              "pyarchinit_doc_view_b": "Documentation view B",
                              "pyarchinit_reperti": "Artefact",
                              "pyarchinit_reperti_view": "Artefact view",
                              "pyarchinit_sezioni_view": "Excavation section view",
                              "pyunitastratigrafiche_usm": "SUW drawing",
                              "pyarchinit_usm_view": "SUW View",
                              "pyarchinit_quote_usm": "SUW Elevation",
                              "pyarchinit_quote_usm_view": "SUW Elevation View",
                              "pyarchinit_ut_point": "UT Points drawing",
                              "pyarchinit_ut_line": "UT Lines drawing",
                              "pyarchinit_ut_polygon": "UT Polygons drawing"
                              }

    # Translated group names for QGIS layer tree
    _GROUP_NAMES = {
        'view_us_individui': {
            'it': "View scheda US-Individui", 'de': "Ansicht SE-Individuen",
            'en': "SU-Individuals View", 'es': "Vista UE-Individuos",
            'fr': "Vue US-Individus", 'ar': "عرض وحدة طبقية-أفراد",
            'ca': "Vista UE-Individus", 'ro': "Vizualizare US-Indivizi",
            'pt': "Vista UE-Indivíduos", 'el': "Προβολή ΣΜ-Ατόμων",
            'pl': "Widok JS-Osobniki",
        },
        'view_us_matrix': {
            'it': "View scheda US-Matrix", 'de': "Ansicht SE-Matrix",
            'en': "SU-Matrix View", 'es': "Vista UE-Matrix",
            'fr': "Vue US-Matrice", 'ar': "عرض وحدة طبقية-مصفوفة",
            'ca': "Vista UE-Matriu", 'ro': "Vizualizare US-Matrice",
            'pt': "Vista UE-Matriz", 'el': "Προβολή ΣΜ-Μήτρα",
            'pl': "Widok JS-Macierz",
        },
        'view_documentazione': {
            'it': "View scheda Documentazione", 'de': "Ansicht Dokumentation",
            'en': "Documentation View", 'es': "Vista Documentación",
            'fr': "Vue Documentation", 'ar': "عرض التوثيق",
            'ca': "Vista Documentació", 'ro': "Vizualizare Documentație",
            'pt': "Vista Documentação", 'el': "Προβολή Τεκμηρίωσης",
            'pl': "Widok Dokumentacja",
        },
        'view_us_documentazione': {
            'it': "View scheda US-Documentazione", 'de': "Ansicht SE-Dokumentation",
            'en': "SU-Documentation View", 'es': "Vista UE-Documentación",
            'fr': "Vue US-Documentation", 'ar': "عرض وحدة طبقية-توثيق",
            'ca': "Vista UE-Documentació", 'ro': "Vizualizare US-Documentație",
            'pt': "Vista UE-Documentação", 'el': "Προβολή ΣΜ-Τεκμηρίωσης",
            'pl': "Widok JS-Dokumentacja",
        },
        'view_us': {
            'it': "View scheda US", 'de': "Ansicht SE Formular",
            'en': "SU Form View", 'es': "Vista ficha UE",
            'fr': "Vue fiche US", 'ar': "عرض بطاقة وحدة طبقية",
            'ca': "Vista fitxa UE", 'ro': "Vizualizare fișă US",
            'pt': "Vista ficha UE", 'el': "Προβολή δελτίου ΣΜ",
            'pl': "Widok karty JS",
        },
        'view_usm': {
            'it': "View scheda USM", 'de': "Ansicht SEW Formular",
            'en': "WSU Form View", 'es': "Vista ficha UEM",
            'fr': "Vue fiche USM", 'ar': "عرض بطاقة وحدة جدارية",
            'ca': "Vista fitxa UEM", 'ro': "Vizualizare fișă USZ",
            'pt': "Vista ficha UEP", 'el': "Προβολή δελτίου ΤΣΜ",
            'pl': "Widok karty JSM",
        },
        'strat_orizzontali': {
            'it': "Stratigrafie Orizzontali  - %s", 'de': "Horizontale Stratigraphien - %s",
            'en': "Horizontal Stratigraphy - %s", 'es': "Estratigrafías horizontales - %s",
            'fr': "Stratigraphies horizontales - %s", 'ar': "طبقات أفقية - %s",
            'ca': "Estratigrafies horitzontals - %s", 'ro': "Stratigrafii orizontale - %s",
            'pt': "Estratigrafias horizontais - %s", 'el': "Οριζόντιες στρωματογραφίες - %s",
            'pl': "Stratygrafie poziome - %s",
        },
        'strat_verticali': {
            'it': "Stratigrafie Verticali - %s", 'de': "Vertikale Stratigraphien - %s",
            'en': "Vertical Stratigraphy - %s", 'es': "Estratigrafías verticales - %s",
            'fr': "Stratigraphies verticales - %s", 'ar': "طبقات عمودية - %s",
            'ca': "Estratigrafies verticals - %s", 'ro': "Stratigrafii verticale - %s",
            'pt': "Estratigrafias verticais - %s", 'el': "Κάθετες στρωματογραφίες - %s",
            'pl': "Stratygrafie pionowe - %s",
        },
        'layer_archeologici': {
            'it': "Layer Archeologici", 'de': "Archäologische Schichten",
            'en': "Archaeological Layers", 'es': "Capas arqueológicas",
            'fr': "Couches archéologiques", 'ar': "طبقات أثرية",
            'ca': "Capes arqueològiques", 'ro': "Straturi arheologice",
            'pt': "Camadas arqueológicas", 'el': "Αρχαιολογικά στρώματα",
            'pl': "Warstwy archeologiczne",
        },
        'layer_archeologici_val': {
            'it': "Layer Archeologici(%s)", 'de': "Archäologische Schichten(%s)",
            'en': "Archaeological Layers(%s)", 'es': "Capas arqueológicas(%s)",
            'fr': "Couches archéologiques(%s)", 'ar': "طبقات أثرية(%s)",
            'ca': "Capes arqueològiques(%s)", 'ro': "Straturi arheologice(%s)",
            'pt': "Camadas arqueológicas(%s)", 'el': "Αρχαιολογικά στρώματα(%s)",
            'pl': "Warstwy archeologiczne(%s)",
        },
        'rif_localizzazione': {
            'it': "Riferimenti di localizzazione", 'de': "Lokalisierungsreferenzen",
            'en': "Location references", 'es': "Referencias de localización",
            'fr': "Références de localisation", 'ar': "مراجع تحديد الموقع",
            'ca': "Referències de localització", 'ro': "Referințe de localizare",
            'pt': "Referências de localização", 'el': "Αναφορές εντοπισμού",
            'pl': "Odniesienia lokalizacyjne",
        },
        'linee_riferimento': {
            'it': "Linee di riferimento", 'de': "Bezugslinien",
            'en': "Reference lines", 'es': "Líneas de referencia",
            'fr': "Lignes de référence", 'ar': "خطوط مرجعية",
            'ca': "Línies de referència", 'ro': "Linii de referință",
            'pt': "Linhas de referência", 'el': "Γραμμές αναφοράς",
            'pl': "Linie odniesienia",
        },
        'ingombri': {
            'it': "Ingombri", 'de': "Umrisse",
            'en': "Spatial extents", 'es': "Extensiones espaciales",
            'fr': "Encombrements", 'ar': "الامتدادات المكانية",
            'ca': "Extensions espacials", 'ro': "Extensii spațiale",
            'pt': "Extensões espaciais", 'el': "Χωρικές εκτάσεις",
            'pl': "Zasięgi przestrzenne",
        },
        'view_sito': {
            'it': "View Localizzazione Sito archeologico", 'de': "Ansicht Archäologische Fundstätte",
            'en': "Archaeological Site Location View", 'es': "Vista localización sitio arqueológico",
            'fr': "Vue localisation site archéologique", 'ar': "عرض موقع أثري",
            'ca': "Vista localització jaciment arqueològic", 'ro': "Vizualizare localizare sit arheologic",
            'pt': "Vista localização sítio arqueológico", 'el': "Προβολή εντοπισμού αρχαιολ. θέσης",
            'pl': "Widok lokalizacji stanowiska archeologicznego",
        },
        'view_reperti': {
            'it': "View scheda Reperti", 'de': "Ansicht Artefakte",
            'en': "Finds View", 'es': "Vista Hallazgos",
            'fr': "Vue Objets", 'ar': "عرض اللقى",
            'ca': "Vista Troballes", 'ro': "Vizualizare Artefacte",
            'pt': "Vista Achados", 'el': "Προβολή Ευρημάτων",
            'pl': "Widok Zabytki",
        },
        'view_tomba': {
            'it': "View scheda Tomba", 'de': "Ansicht Taphonomie",
            'en': "Burial View", 'es': "Vista Tumba",
            'fr': "Vue Tombe", 'ar': "عرض المدفن",
            'ca': "Vista Tomba", 'ro': "Vizualizare Mormânt",
            'pt': "Vista Sepultura", 'el': "Προβολή Ταφής",
            'pl': "Widok Grób",
        },
        'view_struttura_detail': {
            'it': "View scheda Struttura  - Sigla: %s / Num: %s", 'de': "Ansicht Struktur - Code: %s / Nr: %s",
            'en': "Structure View - Code: %s / Nr: %s", 'es': "Vista Estructura - Código: %s / Nº: %s",
            'fr': "Vue Structure - Code: %s / Nº: %s", 'ar': "عرض هيكل - رمز: %s / رقم: %s",
            'ca': "Vista Estructura - Codi: %s / Nº: %s", 'ro': "Vizualizare Structură - Cod: %s / Nr: %s",
            'pt': "Vista Estrutura - Código: %s / Nº: %s", 'el': "Προβολή Κατασκευής - Κωδ: %s / Αρ: %s",
            'pl': "Widok Struktura - Kod: %s / Nr: %s",
        },
        'view_struttura': {
            'it': "View scheda Struttura", 'de': "Ansicht Struktur",
            'en': "Structure View", 'es': "Vista Estructura",
            'fr': "Vue Structure", 'ar': "عرض الهيكل",
            'ca': "Vista Estructura", 'ro': "Vizualizare Structură",
            'pt': "Vista Estrutura", 'el': "Προβολή Κατασκευής",
            'pl': "Widok Struktura",
        },
        'view_individui': {
            'it': "View scheda Individui", 'de': "Ansicht Individuen",
            'en': "Individuals View", 'es': "Vista Individuos",
            'fr': "Vue Individus", 'ar': "عرض الأفراد",
            'ca': "Vista Individus", 'ro': "Vizualizare Indivizi",
            'pt': "Vista Indivíduos", 'el': "Προβολή Ατόμων",
            'pl': "Widok Osobniki",
        },
        'view_ut': {
            'it': "View scheda UT", 'de': "Ansicht TU Formular",
            'en': "TU Form View", 'es': "Vista ficha UT",
            'fr': "Vue fiche UT", 'ar': "عرض بطاقة UT",
            'ca': "Vista fitxa UT", 'ro': "Vizualizare fișă UT",
            'pt': "Vista ficha UT", 'el': "Προβολή δελτίου UT",
            'pl': "Widok karty UT",
        },
        'us_orizzontali': {
            'it': "US orizzontali - %s: %s", 'de': "Horizontale SE - %s: %s",
            'en': "Horizontal SU - %s: %s", 'es': "UE horizontales - %s: %s",
            'fr': "US horizontales - %s: %s", 'ar': "وحدات أفقية - %s: %s",
            'ca': "UE horitzontals - %s: %s", 'ro': "US orizontale - %s: %s",
            'pt': "UE horizontais - %s: %s", 'el': "Οριζόντιες ΣΜ - %s: %s",
            'pl': "JS poziome - %s: %s",
        },
        'us_verticali': {
            'it': "US Verticali - %s: %s", 'de': "Vertikale SE - %s: %s",
            'en': "Vertical SU - %s: %s", 'es': "UE verticales - %s: %s",
            'fr': "US verticales - %s: %s", 'ar': "وحدات عمودية - %s: %s",
            'ca': "UE verticals - %s: %s", 'ro': "US verticale - %s: %s",
            'pt': "UE verticais - %s: %s", 'el': "Κάθετες ΣΜ - %s: %s",
            'pl': "JS pionowe - %s: %s",
        },
    }

    def _gn(self, key, *args):
        """Get translated group name by key, with optional format args."""
        names = self._GROUP_NAMES.get(key, {})
        name = names.get(self.L, names.get('en', key))
        if args:
            return name % args
        return name

    def __init__(self, iface):
        super().__init__()
        self.iface = iface

    def _load_spatialite_view(self, db_path, view_name, filter_expr=None, srid=None):
        """
        Load a Sketialite view using OGR provider to avoid schema caching bug.

        The Sketialite provider in QGIS has a bug where it caches the view schema
        from the underlying tables instead of the actual view definition.
        Using OGR provider avoids this issue.

        Args:
            db_path: Path to the Sketialite database
            view_name: Name of the view to load
            filter_expr: Optional SQL filter expression (e.g., "id_us = '55'")
            srid: Optional SRID for CRS (e.g., 4326)

        Returns:
            QgsVectorLayer or None if invalid
        """
        ogr_uri = f"{db_path}|layername={view_name}"
        # senza lo stile predefinito di QGIS (layer_styles, QML accanto al file,
        # qmldb del profilo): lo stile lo decide _stile_vista (13 ottobre 2026)
        layer = QgsVectorLayer(ogr_uri, '', 'ogr', QgsVectorLayer.LayerOptions(loadDefaultStyle=False))

        if layer.isValid():
            if filter_expr:
                layer.setSubsetString(filter_expr)
            if srid:
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
            return layer
        return None

    def create_us_nested_symbology(self, layer, site_filter=None):
        """
        Create nested rule-based symbology for US layer.

        Creates a hierarchy where:
        - Parent rules: one per US number (us_s)
        - Child rules: one per stratigraph_index_us within each US

        This way, toggling a US on/off will toggle all its stratigraph_index variants together.

        Args:
            layer: QgsVectorLayer to apply symbology to
            site_filter: Optional site filter expression (e.g., "sito = 'MySite'")

        Returns:
            True if successful, False otherwise
        """
        try:
            from qgis.core import (QgsRuleBasedRenderer, QgsSymbol, QgsFillSymbol,
                                   QgsSimpleFillSymbolLayer, QgsFeatureRequest)
            import random

            # Get unique US values from the layer
            us_field = 'us_s'
            strat_idx_field = 'stratigraph_index_us'

            # Build filter expression
            filter_expr = site_filter if site_filter else ''

            # Get unique combinations of (us_s, stratigraph_index_us)
            us_strat_combinations = {}

            request = QgsFeatureRequest()
            if filter_expr:
                request.setFilterExpression(filter_expr)

            for feature in layer.getFeatures(request):
                us_val = str(feature[us_field]) if feature[us_field] is not None else ''
                strat_idx = feature[strat_idx_field] if strat_idx_field in feature.fields().names() else None

                if us_val:
                    if us_val not in us_strat_combinations:
                        us_strat_combinations[us_val] = set()
                    if strat_idx is not None:
                        us_strat_combinations[us_val].add(strat_idx)

            if not us_strat_combinations:
                print("No US data found for symbology")
                return False

            # Create root rule
            root_rule = QgsRuleBasedRenderer.Rule(None)

            # Generate colors for each US (consistent color per US)
            def generate_us_color(us_val):
                """Generate a consistent color based on US value"""
                random.seed(hash(us_val))
                return (random.randint(50, 230), random.randint(50, 230), random.randint(50, 230))

            # Sort US values numerically if possible
            try:
                sorted_us = sorted(us_strat_combinations.keys(), key=lambda x: int(x))
            except ValueError:
                sorted_us = sorted(us_strat_combinations.keys())

            for us_val in sorted_us:
                strat_indices = us_strat_combinations[us_val]

                # Base color for this US
                base_r, base_g, base_b = generate_us_color(us_val)

                # Create parent rule for this US
                us_filter = f'"{us_field}" = \'{us_val}\''
                if site_filter:
                    us_filter = f"({site_filter}) AND ({us_filter})"

                # Create parent symbol (used if no children match)
                parent_symbol = QgsFillSymbol.createSimple({
                    'color': f'{base_r},{base_g},{base_b},200',
                    'outline_color': '0,0,0,255',
                    'outline_width': '0.3'
                })

                parent_rule = QgsRuleBasedRenderer.Rule(parent_symbol, 0, 0, us_filter, f'US {us_val}')

                # Create child rules for each stratigraph_index
                if len(strat_indices) > 1:
                    sorted_indices = sorted([idx for idx in strat_indices if idx is not None])

                    for i, strat_idx in enumerate(sorted_indices):
                        # Vary the color slightly for each stratigraph_index
                        # Lower index = more saturated, higher index = lighter/different pattern
                        factor = 1.0 - (i * 0.15)  # Darken progressively
                        child_r = max(0, min(255, int(base_r * factor)))
                        child_g = max(0, min(255, int(base_g * factor)))
                        child_b = max(0, min(255, int(base_b * factor)))

                        # Different fill styles for different indices
                        fill_styles = ['solid', 'dense4', 'dense5', 'horizontal', 'vertical', 'cross']
                        fill_style = fill_styles[i % len(fill_styles)]

                        child_filter = f'"{strat_idx_field}" = {strat_idx}'

                        child_symbol = QgsFillSymbol.createSimple({
                            'color': f'{child_r},{child_g},{child_b},200',
                            'outline_color': '0,0,0,255',
                            'outline_width': '0.3',
                            'style': fill_style
                        })

                        child_rule = QgsRuleBasedRenderer.Rule(
                            child_symbol, 0, 0, child_filter, f'Index {strat_idx}'
                        )
                        parent_rule.appendChild(child_rule)

                root_rule.appendChild(parent_rule)

            # Apply the renderer
            renderer = QgsRuleBasedRenderer(root_rule)
            layer.setRenderer(renderer)
            # l'ordine stratigrafico sta sul renderer: va rimesso su quello nuovo
            # (dal più antico, sotto, al più recente, sopra — Stili delle viste)
            motore = getattr(self, "_engine_stili", None)
            enforce_unit_order(layer, motore() if callable(motore) else None)
            layer.triggerRepaint()

            print(f"Created nested symbology for {len(us_strat_combinations)} US units")
            return True

        except Exception as e:
            print(f"Error creating nested symbology: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def load_us_view_with_sketched_sketched_sketched(self, db_path, view_name, filter_expr=None, srid=None,
                                      layer_name=None, use_sketched_sketched_sketched=True):
        """
        Load US view (pyarchinit_us_view or pyarchinit_usm_view) with optional nested symbology.

        Args:
            db_path: Path to database (SQLite)
            view_name: Name of the view ('pyarchinit_us_view' or 'pyarchinit_usm_view')
            filter_expr: Optional filter expression
            srid: Optional SRID
            layer_name: Name for the layer (defaults to view_name)
            use_sketched_sketched_sketched: If True, apply nested US symbology

        Returns:
            QgsVectorLayer or None
        """
        if layer_name is None:
            layer_name = view_name

        # Load the view
        layer = self._load_spatialite_view(db_path, view_name, filter_expr, srid)

        if layer and layer.isValid():
            layer.setName(layer_name)

            if use_sketched_sketched_sketched:
                # Apply nested symbology
                self.create_us_nested_symbology(layer, filter_expr)
            else:
                # Apply default style based on view type
                if 'usm' in view_name.lower():
                    style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'usm_view.qml')
                else:
                    style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                layer.loadNamedStyle(style_path)

            return layer

        return None

    def remove_USlayer_from_registry(self):
        QgsProject.instance().removeMapLayer(self.USLayerId)
        return 0

    def charge_individui_us(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()

        if self.L=='it':
            name_layer_s='US view'
        elif self.L=='de':
            name_layer_s='SE view'
        else:
            name_layer_s='SU view'
        if self.L=='it':
            name_layer_q='Quote view'
        elif self.L=='de':
            name_layer_q='Hoch view'
        else:
            name_layer_q='Elevation view'
        groupName=self._gn('view_us_individui')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            id_list = ",".join("'" + str(d) + "'" for d in data)
            gidstr = "id_us IN ({})".format(id_list)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)
            ###################################################################
            if layerUS and layerUS.isValid():
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # Applica simbologia nidificata US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, gidstr)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_view', gidstr, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self._sito_corrente(), fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)


        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            id_list = ",".join(str(d) for d in data)
            gidstr = "id_us IN ({})".format(id_list)

            uri.setDataSource("public", "pyarchinit_us_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer_s, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():

                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # Applica simbologia nidificata US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, gidstr)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", gidstr, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self._sito_corrente(), fallback=True)

            if layerQUOTE.isValid():

                try:

                    unique_name = self.unique_layer_name(name_layer_q)
                    layerQUOTE.setName(unique_name)

                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass
                    # f = open('/test_ok.txt','w')
                    # f.write(str(e))
                    # f.close()

    def charge_vector_layers_from_matrix(self, idus):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)
        self.idus = idus

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        if self.L=='it':
            name_layer_s='US view'
        elif self.L=='de':
            name_layer_s='SE view'
        else:
            name_layer_s='SU view'
        if self.L=='it':
            name_layer_q='Quote view'
        elif self.L=='de':
            name_layer_q='Hoch view'
        else:
            name_layer_q='Elevation view'
        groupName=self._gn('view_us_matrix')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            gidstr = "id_us = '" + str(self.idus) + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_view', gidstr, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self._sito_corrente(), fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS and layerUS.isValid():
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # Applica simbologia nidificata US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, gidstr)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)



        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = "id_us = " + str(self.idus)

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", gidstr, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self._sito_corrente(), fallback=True)

            if layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer Quote non valido", QMessageBox.Ok)

            uri.setDataSource("public", "pyarchinit_us_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri.uri(),'' , "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # Applica simbologia nidificata US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, gidstr)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer US non valido", QMessageBox.Ok)



    def charge_vector_layers_doc(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_documentazione')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            sezstr = ""
            if len(data) == 1:
                sezstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                sezstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    sezstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass
            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)





            layer_name_pos = "Sezione - "+ str(data[0].sito)+ ": " + str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)
            uri.setDataSource('', 'pyarchinit_sezioni_view', 'the_geom', sezstr, "ROWID")
            ##          uri.setDataSource('','pyarchinit_doc_view_b', 'the_geom', docstr, "ROWID")
            layerPos = QgsVectorLayer(uri.uri(), layer_name_pos, 'spatialite')
            self._stile_vista(layerPos, 'pyarchinit_sezioni_view', self._sito_corrente(), fallback=False)
            if layerPos.isValid():
                # Create a CRS using a predefined SRID
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layerPos.setCrs(crs)
                #QMessageBox.warning(self, "Pyarchinit", "Layer Sezioni valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Sezioni non valido", QMessageBox.Ok)





            docstr = ""
            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass
            # Use OGR provider for views to avoid spatialite schema caching bug
            layer_name_pos = "Registro Doc - "+str(data[0].sito)+ ": " + str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)
            layerPos = self._load_spatialite_view(db_file_path, 'pyarchinit_doc_view', docstr, srid)
            self._stile_vista(layerPos, 'pyarchinit_doc_view', self._sito_corrente(), fallback=False)
            if layerPos and layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "Layer Registro Documentazione valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Registro Documentazione non valido", QMessageBox.Ok)



            gdrst = "id_us = '" + str(data[0]) + "'"
            if len(data) == 1:
                gdrst = "sito_n = '" + str(data[0].sito) + "' AND nome_doc_n = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc_n = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                gdrst = "(sito_n = '" + str(data[0].sito) + "' AND nome_doc_n = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    gdrst += " OR (sito_n = '" + str(data[i].sito) + "' AND tipo_doc_n = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc_n = '" + str(data[i].nome_doc) + "')"
            else:
                pass


            # Use OGR provider for views to avoid spatialite schema caching bug
            layer_name_neg = "US Negative - "+str(data[0].sito)+ ": " + str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)
            layerNeg = self._load_spatialite_view(db_file_path, 'pyarchinit_us_negative_doc_view', gdrst, srid)
            self._stile_vista(layerNeg, 'pyarchinit_us_negative_doc_view', self._sito_corrente(), fallback=False)

            if layerNeg and layerNeg.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US Negative valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerNeg))
                QgsProject.instance().addMapLayers([layerNeg], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US Negative non valido", QMessageBox.Ok)

            docstr = ""
            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass


            # Use OGR provider for views to avoid spatialite schema caching bug
            layer_name_pos = self._gn('us_orizzontali', str(data[0].tipo_documentazione), str(data[0].nome_doc))
            layerPos = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', docstr, srid)
            self._stile_vista(layerPos, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerPos and layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(layerPos.extent())

            # Use OGR provider for views to avoid spatialite schema caching bug
            layer_name_verticali = self._gn('us_verticali', str(data[0].tipo_documentazione), str(data[0].nome_doc))
            layerverticali = self._load_spatialite_view(db_file_path, 'pyarchinit_usm_view', docstr, srid)
            self._stile_vista(layerverticali, 'pyarchinit_usm_view', self._sito_corrente(), fallback=False)

            if layerverticali and layerverticali.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer USM valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerverticali))
                QgsProject.instance().addMapLayers([layerverticali], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(layerverticali.extent())

            docstr_grezzo = ""
            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(
                    data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(
                        data[0].tipo_documentazione) + "')"
            else:
                pass


            # Use OGR provider for views to avoid spatialite schema caching bug
            layer_name_pos = "US Disegno - " + str(data[0].tipo_documentazione)
            layerPos = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', docstr_grezzo if docstr_grezzo else None, srid)

            if layerPos and layerPos.isValid():
                style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_vuote.qml')
                layerPos.loadNamedStyle(style_path)
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US disegno valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(layerPos.extent())


        elif settings.SERVER == 'postgres':



            uri = QgsDataSourceUri()
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)



            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)
            docstr = ""
            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass


            layer_name_pos = "US orizzontali - "+str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)

            uri.setDataSource("", 'pyarchinit_us_view', 'the_geom', docstr, "gid")

            layerPos = QgsVectorLayer(uri.uri(), layer_name_pos, 'postgres')
            self._stile_vista(layerPos, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(layerPos.extent())

            us_name_pos = "US Disegno grezzo - "+str(data[0].tipo_documentazione)

            docstr_grezzo = ""
            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(
                    data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[0].sito) + "' AND tipo_doc = '" + str(
                        data[0].tipo_documentazione) + "')"
            else:
                pass

            uri.setDataSource("", 'pyunitastratigrafiche', 'the_geom', docstr_grezzo, "gid")

            usPos = QgsVectorLayer(uri.uri(), us_name_pos, 'postgres')

            if usPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(usPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(usPos.extent())



            layer_name_pos = "US Verticali - "+ str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)

            uri.setDataSource("", 'pyarchinit_usm_view', 'the_geom', docstr, "gid")

            layerPos = QgsVectorLayer(uri.uri(), layer_name_pos, 'postgres')
            self._stile_vista(layerPos, 'pyarchinit_usm_view', self._sito_corrente(), fallback=False)

            if layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer USM valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                self.canvas = QgsMapCanvas()
                self.canvas.setExtent(layerPos.extent())


            layer_name_neg = "US Negative - "+str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc) + " - negative"

            '''docstrn = "sito_n = '" + str(data[0].sito) + "' AND nome_doc_n = '" + str(
                data[0].nome_doc) + "' AND tipo_doc_n = '" + str(data[0].tipo_documentazione) + "')"
            if len(data) > 1:
                for i in range(len(data)):
                    docstr += " OR (sito_n = '" + str(data[i].sito) + "' AND tipo_doc_n = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc_n = '" + str(data[i].nome_doc) + "')"'''
            gdrst = "id_us = '" + str(data[0]) + "'"
            if len(data) == 1:
                gdrst = "sito_n = '" + str(data[0].sito) + "' AND nome_doc_n = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc_n = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                gdrst = "(sito_n = '" + str(data[0].sito) + "' AND nome_doc_n = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    gdrst += " OR (sito_n = '" + str(data[i].sito) + "' AND tipo_doc_n = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc_n = '" + str(data[i].nome_doc) + "')"
            else:
                pass
            uri.setDataSource("", 'pyarchinit_us_negative_doc_view', 'the_geom', gdrst, "gid")
            layerNeg = QgsVectorLayer(uri.uri(), layer_name_neg, 'postgres')
            self._stile_vista(layerNeg, 'pyarchinit_us_negative_doc_view', self._sito_corrente(), fallback=False)

            if layerNeg.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US Negative valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerNeg))
                QgsProject.instance().addMapLayers([layerNeg], False)



            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US Negative non valido", QMessageBox.Ok)


            if len(data) == 1:
                docstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                docstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    docstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass


            layer_name_pos = "Registro doc - "+str(data[0].tipo_documentazione) + ": " + str(data[0].nome_doc)
            uri.setDataSource("", 'pyarchinit_doc_view', 'the_geom', docstr, "gid")
            ##          uri.setDataSource('','pyarchinit_doc_view_b', 'the_geom', docstr, "ROWID")
            layerPos = QgsVectorLayer(uri.uri(), layer_name_pos, 'postgres')
            self._stile_vista(layerPos, 'pyarchinit_doc_view', self._sito_corrente(), fallback=False)
            if layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)
                #self.canvas = QgsMapCanvas()
                #self.canvas.setExtent(layerPos.extent())
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US non valido", QMessageBox.Ok)

            layer_name_pos = "Sezione - " + str(data[0].sito) + ": " + str(data[0].tipo_documentazione) + ": " + str(
                data[0].nome_doc)

            sezstr = ""
            if len(data) == 1:
                sezstr = "sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "'"
            elif len(data) > 1:
                sezstr = "(sito = '" + str(data[0].sito) + "' AND nome_doc = '" + str(
                    data[0].nome_doc) + "' AND tipo_doc = '" + str(data[0].tipo_documentazione) + "')"
                for i in range(len(data)):
                    sezstr += " OR (sito = '" + str(data[i].sito) + "' AND tipo_doc = '" + str(
                        data[i].tipo_documentazione) + " AND nome_doc = '" + str(data[i].nome_doc) + "')"
            else:
                pass

            uri.setDataSource('', 'pyarchinit_sezioni_view', 'the_geom', sezstr, "gid")
            ##          uri.setDataSource('','pyarchinit_doc_view_b', 'the_geom', docstr, "ROWID")
            layerPos = QgsVectorLayer(uri.uri(), layer_name_pos, 'postgres')
            self._stile_vista(layerPos, 'pyarchinit_sezioni_view', self._sito_corrente(), fallback=False)
            if layerPos.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "Layer Sezioni valido", QMessageBox.Ok)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPos))
                QgsProject.instance().addMapLayers([layerPos], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Sezioni non valido", QMessageBox.Ok)

    def charge_vector_layers_doc_from_scheda_US(self, lista_draw_doc):
        # data riceve 5 valori che saranno: sito, area, US, nome_doc e tipo_doc
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)
        sito = lista_draw_doc[0]
        area = lista_draw_doc[1]
        us = lista_draw_doc[2]
        tipo_documentazione = lista_draw_doc[3]
        nome_doc = lista_draw_doc[4]

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()

        # ("sito" = 'Scavo esame' AND "tipo_doc" =  'Sezione'  AND "nome_doc" = 'AA1')  OR ("sito" = 'Scavo esame' AND "tipo_doc" =  'Sezione'  AND "nome_doc" = 'AA1')


        if self.L=='it':
            name_layer_s='US view'
        elif self.L=='de':
            name_layer_s='SE view'
        else:
            name_layer_s='SU view'
        if self.L=='it':
            name_layer_sw='USM view'
        elif self.L=='de':
            name_layer_sw='SEW view'
        else:
            name_layer_sw='SUW view'



        if self.L=='it':
            name_layer_d='Sezione view'
        elif self.L=='de':
            name_layer_d='Profile view'
        else:
            name_layer_d='Section view'
        if self.L=='it':
            name_layer_q='Quote view'
        elif self.L=='de':
            name_layer_q='Hoch view'
        else:
            name_layer_q='Elevation view'

        if self.L=='it':
            name_layer_qw='Quote USM view'
        elif self.L=='de':
            name_layer_qw='Hoch SEW view'
        else:
            name_layer_qw='Elevation SUW view'

        if self.L=='it':
            name_layer_s_n='US negative view'
        elif self.L=='de':
            name_layer_s_n='SE negative view'
        else:
            name_layer_s_n='SU negative view'

        groupName=self._gn('view_us_documentazione')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"
            # if len(data) > 1:
            # for i in range(len(data)):
            # doc_from_us_str += " OR (sito = '" + str(data[i].sito) +" AND tipo_documentazione = '" + str(data[i].tipo_documentazione) +" AND nome_doc = '"+ str(data[i].nome_doc)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_doc_view', doc_from_us_str, srid)
            self._stile_vista(layerUS, 'pyarchinit_doc_view', self._sito_corrente(), fallback=False)

            if layerUS and layerUS.isValid():
                layerUS.setName(name_layer_d)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            doc_from_us_neg_str = "sito_n = '" + sito + "' AND area_n = '" + area + "' AND tipo_doc_n = '" + tipo_documentazione + "' AND nome_doc_n = '" + nome_doc + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUSneg = self._load_spatialite_view(db_file_path, 'pyarchinit_us_negative_doc_view', doc_from_us_neg_str, srid)
            self._stile_vista(layerUSneg, 'pyarchinit_us_negative_doc_view', self._sito_corrente(), fallback=False)

            if layerUSneg and layerUSneg.isValid():
                layerUSneg.setName(name_layer_s_n)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUSneg))
                QgsProject.instance().addMapLayers([layerUSneg], False)

            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', doc_from_us_str, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS and layerUS.isValid():
                layerUS.setName(name_layer_s)
                # Applica simbologia nidificata US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, doc_from_us_str)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US non valido", QMessageBox.Ok)

            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUSM = self._load_spatialite_view(db_file_path, 'pyarchinit_usm_view', doc_from_us_str, srid)
            self._stile_vista(layerUSM, 'pyarchinit_usm_view', self._sito_corrente(), fallback=False)

            if layerUSM and layerUSM.isValid():
                layerUSM.setName(name_layer_sw)
                # Applica simbologia nidificata USM/stratigraph_index
                if not self._stile_salvato(layerUSM):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUSM, doc_from_us_str)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUSM))
                QgsProject.instance().addMapLayers([layerUSM], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer USM non valido", QMessageBox.Ok)


            """
            uri.setDataSource('','pyarchinit_quote_view', 'the_geom', gidstr.tipodoc(pianta), "ROWID")
            layerQUOTE=QgsVectorLayer(uri.uri(), 'pyarchinit_quote_view', 'spatialite')

            if  layerQUOTE.isValid() == True:
                #self.USLayerId = layerUS.getLayerID()
                QgsProject.instance().addMapLayers([layerQUOTE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer Quote non valido",QMessageBox.Ok)
            """

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"
            # if len(data) > 1:
            # for i in range(len(data)):
            # doc_from_us_str += " OR (sito = '" + str(data[i].sito) +" AND tipo_documentazione = '" + str(data[i].tipo_documentazione) +" AND nome_doc = '"+ str(data[i].nome_doc)



            uri.setDataSource('', 'pyarchinit_doc_view', 'the_geom', doc_from_us_str, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer_d, 'postgres')
            self._stile_vista(layerUS, 'pyarchinit_doc_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                # style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                # style_path = QtGui.QFileDialog.getOpenFileName(self, 'Open file',self.LAYER_STYLE_PATH)

                # layerUS.loadNamedStyle(style_path)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
                # originalSubsetString = layerUS.subsetString() 4D dimension
                # newSubSetString = "%s OR id_us = '0'" % (originalSubsetString) 4D dimension

                # layerUS.setSubsetString(newSubSetString)

            doc_from_us_neg_str = "sito_n = '" + sito + "' AND area_n = '" + area + "' AND tipo_doc_n = '" + tipo_documentazione + "' AND nome_doc_n = '" + nome_doc + "'"
            # if len(data) > 1:
            # for i in range(len(data)):
            # doc_from_us_str += " OR (sito = '" + str(data[i].sito) +" AND tipo_documentazione = '" + str(data[i].tipo_documentazione) +" AND nome_doc = '"+ str(data[i].nome_doc)

            #uri = QgsDataSourceUri()
            #uri.setDatabase(db_file_path)

            uri.setDataSource('', 'pyarchinit_us_negative_doc_view', 'the_geom', doc_from_us_neg_str, "gid")
            layerUSneg = QgsVectorLayer(uri.uri(), name_layer_s_n, 'postgres')
            self._stile_vista(layerUSneg, 'pyarchinit_us_negative_doc_view', self._sito_corrente(), fallback=False)

            if layerUSneg.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US negative valido", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                # style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                # style_path = QtGui.QFileDialog.getOpenFileName(self, 'Open file',self.LAYER_STYLE_PATH)

                # layerUS.loadNamedStyle(style_path)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUSneg))
                QgsProject.instance().addMapLayers([layerUSneg], False)
                # originalSubsetString = layerUS.subsetString() 4D dimension
                # newSubSetString = "%s OR id_us = '0'" % (originalSubsetString) 4D dimension

                # layerUS.setSubsetString(newSubSetString)

            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"
            # if len(data) > 1:
            # for i in range(len(data)):
            # doc_from_us_str += " OR (sito = '" + str(data[i].sito) +" AND tipo_documentazione = '" + str(data[i].tipo_documentazione) +" AND nome_doc = '"+ str(data[i].nome_doc)

            #uri = QgsDataSourceUri()
            #uri.setDatabase(db_file_path)

            uri.setDataSource('', 'pyarchinit_us_view', 'the_geom', doc_from_us_str, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer_s, 'postgres')
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                QMessageBox.warning(self, "Pyarchinit", "OK Layer valid", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                # style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                # style_path = QtGui.QFileDialog.getOpenFileName(self, 'Open file',self.LAYER_STYLE_PATH)

                # layerUS.loadNamedStyle(style_path)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
                # originalSubsetString = layerUS.subsetString() 4D dimension
                # newSubSetString = "%s OR id_us = '0'" % (originalSubsetString) 4D dimension

                # layerUS.setSubsetString(newSubSetString)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US non valido", QMessageBox.Ok)

                # implementare sistema per quote se si vogliono visualizzare sulle piante


            doc_from_us_str = "sito = '" + sito + "' AND tipo_doc = '" + tipo_documentazione + "' AND nome_doc = '" + nome_doc + "'"
            # if len(data) > 1:
            # for i in range(len(data)):
            # doc_from_us_str += " OR (sito = '" + str(data[i].sito) +" AND tipo_documentazione = '" + str(data[i].tipo_documentazione) +" AND nome_doc = '"+ str(data[i].nome_doc)

            #uri = QgsDataSourceUri()
            #uri.setDatabase(db_file_path)

            uri.setDataSource('', 'pyarchinit_usm_view', 'the_geom', doc_from_us_str, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer_sw, 'postgres')
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer valid", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                # style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                # style_path = QtGui.QFileDialog.getOpenFileName(self, 'Open file',self.LAYER_STYLE_PATH)

                # layerUS.loadNamedStyle(style_path)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
                # originalSubsetString = layerUS.subsetString() 4D dimension
                # newSubSetString = "%s OR id_us = '0'" % (originalSubsetString) 4D dimension

                # layerUS.setSubsetString(newSubSetString)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer USM non valido", QMessageBox.Ok)


            """
            uri.setDataSource('','pyarchinit_quote_view', 'the_geom', gidstr.tipodoc(pianta), "ROWID")
            layerQUOTE=QgsVectorLayer(uri.uri(), 'pyarchinit_quote_view', 'spatialite')

            if  layerQUOTE.isValid() == True:
                #self.USLayerId = layerUS.getLayerID()
                QgsProject.instance().addMapLayers([layerQUOTE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer Quote non valido",QMessageBox.Ok)
            """



    def charge_vector_layers(self, data):
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        a = Connection()
        current_sito = str(data[0].sito) if data else None
        styler = USViewStyler(a, sito=current_sito)

        # Optional Rust acceleration for style category computation
        if HAS_RUST:
            try:
                categories = _rust.compute_style_categories(
                    [str(d.d_stratigrafica or '') for d in data]
                )
                # categories is a dict {name: (r,g,b)} - pass to styler if supported
                if hasattr(styler, 'set_precomputed_categories'):
                    styler.set_precomputed_categories(categories)
            except Exception:
                pass

        if self.L=='it':
            name_layer_s='US view'
        elif self.L=='de':
            name_layer_s='SE view'
        else:
            name_layer_s='SU view'
        if self.L=='it':
            name_layer_q='Quote view'
        elif self.L=='de':
            name_layer_q='Hoch view'
        else:
            name_layer_q='Elevation view'



        groupName=self._gn('view_us')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            id_list = ",".join("'" + str(d.id_us) + "'" for d in data)
            gidstr = "id_us IN ({})".format(id_list)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_view', gidstr, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', current_sito, fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                QgsProject.instance().addMapLayers([layerQUOTE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', current_sito, fallback=True)

            if layerUS and layerUS.isValid():
                # Applica lo stile al layer
                if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                    styler.apply_style_to_layer(layerUS)

                # Apply feature ordering for correct stratigraphic rendering
                self._apply_us_feature_ordering(layerUS)

                # Forza l'aggiornamento del layer
                layerUS.triggerRepaint()

                print("Stile applicato al layer US")

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # No create_us_nested_symbology() here: it would replace the
                # style the user has just chosen (as on PostgreSQL)
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            # Use simple sito filter on base geometry table (much faster than view + IN())
            sito_filter = str(data[0].sito).replace("'", "''") if data else ''
            sito_gidstr = "scavo_s = '{}'".format(sito_filter)

            # Quote layer - load from materialized view (has order_layer for Time Manager)
            quote_filter = "sito = '{}'".format(sito_filter)
            uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", quote_filter, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', current_sito, fallback=True)

            if layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            # US layer - load from view with sito filter (not IN() with 900 ids)
            uri.setDataSource("public", "pyarchinit_us_view", "the_geom", "sito = '{}'".format(sito_filter), "gid")
            layerUS = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', current_sito, fallback=True)

            if layerUS.isValid():

                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)

                # Apply categorized style by d_stratigrafica (typology)
                try:
                    if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                        styler.apply_style_to_layer(layerUS)
                except Exception:
                    pass

                # Enable simplification for faster rendering when panning/zooming
                layerUS.setSimplifyMethod(QgsVectorSimplifyMethod())
                simplify = layerUS.simplifyMethod()
                simplify.setSimplifyHints(QgsVectorSimplifyMethod.SimplifyHint.GeometrySimplification)
                simplify.setSimplifyAlgorithm(QgsVectorSimplifyMethod.SimplifyAlgorithm.Distance)
                simplify.setThreshold(1.0)
                simplify.setForceLocalOptimization(True)
                layerUS.setSimplifyMethod(simplify)

                # Apply feature ordering for correct stratigraphic rendering
                self._apply_us_feature_ordering(layerUS)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

                # Zoom to layer extent (site bbox, not all sites)
                try:
                    self.iface.mapCanvas().setExtent(layerUS.extent())
                    self.iface.mapCanvas().refresh()
                except Exception:
                    pass
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer US non valido", QMessageBox.Ok)


    def charge_usm_layers(self, data):
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        if self.L=='it':
            name_layer_s='Stratigrafia Verticale view'
        elif self.L=='de':
            name_layer_s='SEW view'
        else:
            name_layer_s='SUW view'
        if self.L=='it':
            name_layer_q='Quote Verticali view'
        elif self.L=='de':
            name_layer_q='Hoch SEW view'
        else:
            name_layer_q='Elevation SUW view'



        groupName=self._gn('view_usm')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            id_list = ",".join("'" + str(d.id_us) + "'" for d in data)
            gidstr = "id_us IN ({})".format(id_list)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_usm_view', gidstr, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', self._sito_corrente(), fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_usm_view', gidstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self._sito_corrente(), fallback=True)

            if layerUS and layerUS.isValid():
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)
                # Style chosen by the user (categorised by the chosen field),
                # as on PostgreSQL
                try:
                    usm_styler = USViewStyler(Connection(), sito=str(data[0].sito) if data else None)
                    if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                        usm_styler.apply_style_to_layer(layerUS)
                except Exception as e:
                    print(f"USM style not applied: {e}")
                self._apply_us_feature_ordering(layerUS)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            # Use sito filter (much faster than IN() with hundreds of ids)
            sito_filter = str(data[0].sito).replace("'", "''") if data else ''

            # Quote USM - from materialized view (has order_layer for Time Manager)
            uri.setDataSource("public", "pyarchinit_quote_usm_view", "the_geom", "sito = '{}'".format(sito_filter), "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', sito_filter, fallback=True)

            if layerQUOTE.isValid():
                unique_name = self.unique_layer_name(name_layer_q)
                layerQUOTE.setName(unique_name)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            # USM view - from materialized view with sito filter
            uri.setDataSource("public", "pyarchinit_usm_view", "the_geom", "sito = '{}'".format(sito_filter), "gid")
            layerUS = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerUS, 'pyarchinit_usm_view', sito_filter, fallback=True)

            if layerUS.isValid():
                unique_name = self.unique_layer_name(name_layer_s)
                layerUS.setName(unique_name)

                # Apply categorized style by d_stratigrafica
                try:
                    a = Connection()
                    usm_styler = USViewStyler(a, sito=sito_filter)
                    if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                        usm_styler.apply_style_to_layer(layerUS)
                except Exception:
                    pass

                # Geometry simplification for fast rendering
                layerUS.setSimplifyMethod(QgsVectorSimplifyMethod())
                simplify = layerUS.simplifyMethod()
                simplify.setSimplifyHints(QgsVectorSimplifyMethod.SimplifyHint.GeometrySimplification)
                simplify.setSimplifyAlgorithm(QgsVectorSimplifyMethod.SimplifyAlgorithm.Distance)
                simplify.setThreshold(1.0)
                simplify.setForceLocalOptimization(True)
                layerUS.setSimplifyMethod(simplify)

                self._apply_us_feature_ordering(layerUS)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

                # Zoom to site extent
                try:
                    self.iface.mapCanvas().setExtent(layerUS.extent())
                    self.iface.mapCanvas().refresh()
                except Exception:
                    pass
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer USM non valido", QMessageBox.Ok)

    # ------------------------------------------------------------------
    # Stili delle viste (spec 2026-10-13): chi comanda al caricamento
    # ------------------------------------------------------------------
    def _sito_corrente(self):
        """Il sito impostato in config.cfg (SITE_SET), o None."""
        try:
            percorso = '{}{}'.format(self.HOME, os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg'))
            with open(percorso, "r") as conf:
                settings = Settings(conf.read())
            settings.set_configuration()
            sito = str(getattr(settings, "SITE_SET", "") or "").strip()
            return sito or None
        except Exception:                           # noqa: BLE001
            return None

    def _engine_stili(self):
        """Il motore per leggere gli stili salvati, tenuto finché la
        connessione non cambia; None se il database non risponde."""
        try:
            from sqlalchemy import create_engine
            url = Connection().conn_str()
            if url not in _MOTORI_STILI:               # uno per connessione, non per scheda
                _MOTORI_STILI[url] = create_engine(url)
            return _MOTORI_STILI[url]
        except Exception:                           # noqa: BLE001
            return None

    def _stile_vista(self, layer, view_name, site=None, fallback=True):
        """Lo stile della vista appena caricata: il predefinito salvato
        (del sito, o per tutti), altrimenti — se ``fallback`` — il QML
        fornito e la ricetta delle etichette. Segna sul layer l'esito."""
        if layer is None:
            return "none"
        try:
            if not layer.isValid():
                return "none"
        except Exception:                           # noqa: BLE001
            return "none"
        try:
            # etichette ereditate (stile predefinito di QGIS o altro) via: le
            # decide lo stile della vista, o chi viene dopo
            layer.setLabeling(None)
            layer.setLabelsEnabled(False)
        except Exception:                           # noqa: BLE001
            pass
        try:
            esito = apply_view_style(layer, view_name, site, engine=self._engine_stili(),
                                     fallback=fallback)
        except Exception as e:                      # noqa: BLE001
            QgsMessageLog.logMessage("Stile della vista %s non applicato: %s" % (view_name, e),
                                     "PyArchInit", Qgis.MessageLevel.Warning)
            esito = "none"
        try:
            layer.setCustomProperty("pyarchinit/stile", esito)
        except Exception:                           # noqa: BLE001
            pass
        return esito

    def _rimuovi_layer_preview(self, tutti=False):
        """Toglie dal progetto i layer «pyarchinit_us_view» della Map preview
        registrati fuori dal pannello dei layer (restavano a ogni apertura
        e tornano con ogni apertura del progetto finché non lo si salva
        pulito; da Enzo portavano etichette in ettari, 13 ottobre 2026).
        Quelli nel pannello non si toccano; i due della preview aperta
        (``_preview_layer_ids``) si risparmiano, salvo ``tutti``. Torna
        quanti ne ha tolti."""
        try:
            progetto = QgsProject.instance()
            radice = progetto.layerTreeRoot()
            correnti = set() if tutti else set(getattr(self, "_preview_layer_ids", None) or ())
            da_togliere = [l.id() for l in progetto.mapLayers().values()
                           if l.name() == "pyarchinit_us_view" and radice.findLayer(l.id()) is None
                           and l.id() not in correnti]
            if da_togliere:
                progetto.removeMapLayers(da_togliere)
            if tutti:
                try:
                    self._preview_layer_ids = set()
                except Exception:                   # noqa: BLE001
                    pass
            return len(da_togliere)
        except Exception:                           # noqa: BLE001
            return 0

    def _senza_etichette(self, layer):
        """Un layer di sfondo (la «mappa completa» della Map preview) non
        porta etichette, nemmeno ereditate."""
        try:
            if layer is not None and layer.isValid():
                layer.setLabeling(None)
                layer.setLabelsEnabled(False)
        except Exception:                           # noqa: BLE001
            pass

    def _avvisa_etichette_ettari(self):
        """Le etichette «0,00 ha» che Enzo vede (13 ottobre 2026) non le mette
        pyArchInit: se le porta un layer del progetto o un'annotazione, lo
        dice nella barra dei messaggi col nome, così si sa dove spegnerle."""
        self._rimuovi_layer_preview()                 # i resti della preview, prima di guardare
        try:
            from ..utility.label_audit import audit_project, describe, details
            lingua = str(QgsSettings().value("locale/userLocale", "it", type=str))[:2]
            esito = audit_project()
            frasi = describe(esito, lingua)
            for riga in details(esito):
                QgsMessageLog.logMessage(riga, "PyArchInit", Qgis.MessageLevel.Info)
        except Exception:                           # noqa: BLE001
            return
        for frase in frasi:
            try:
                QgsMessageLog.logMessage(frase, "PyArchInit", Qgis.MessageLevel.Warning)
                from qgis.utils import iface
                if iface is not None:
                    iface.messageBar().pushWarning("PyArchInit", frase)
            except Exception:                       # noqa: BLE001
                pass

    def _stile_salvato(self, layer):
        """Vero se `_stile_vista` ha applicato uno stile salvato: lo stile
        scelto a mano non deve sovrascriverlo."""
        try:
            return str(layer.customProperty("pyarchinit/stile", "") or "").startswith("saved:")
        except Exception:                           # noqa: BLE001
            return False

    def _apply_us_feature_ordering(self, layer):
        """
        Drawing order of a US/USM layer like the Time Manager: the
        stratigraphic index first (2, the layer, drawn before 1, the object:
        «l'oggetto va sempre sopra lo strato»), then order_layer ASC (0 =
        oldest, the most recent drawn last, on top). It lives on the
        renderer (QgsVectorLayer has no setOrderBy); an order already set by
        the styler, which also sorts by period chronology, is kept.
        """
        try:
            if apply_stratigraphic_order(layer, override=False):
                print(f"Ordinamento feature applicato al layer {layer.name()}: order_layer ASC, stratigraph_index_us ASC")
        except Exception as e:
            print(f"Errore nell'applicazione dell'ordinamento: {str(e)}")

    def charge_ut_layers(self, data):
        """Load UT (Unità Topografica) geometry layers.

        Args:
            data: List of UT records with progetto and nr_ut attributes
        """
        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()

        # Layer names by language
        _ut_layer_names = {
            'it': ('UT Punti view', 'UT Linee view', 'UT Poligoni view'),
            'de': ('TU Punkte view', 'TU Linien view', 'TU Polygone view'),
            'es': ('UT Puntos vista', 'UT Líneas vista', 'UT Polígonos vista'),
            'fr': ('UT Points vue', 'UT Lignes vue', 'UT Polygones vue'),
            'ar': ('UT نقاط عرض', 'UT خطوط عرض', 'UT مضلعات عرض'),
            'ca': ('UT Punts vista', 'UT Línies vista', 'UT Polígons vista'),
            'ro': ('UT Puncte vizualizare', 'UT Linii vizualizare', 'UT Poligoane vizualizare'),
            'pt': ('UT Pontos vista', 'UT Linhas vista', 'UT Polígonos vista'),
            'el': ('UT Σημεία προβολή', 'UT Γραμμές προβολή', 'UT Πολύγωνα προβολή'),
            'pl': ('UT Punkty widok', 'UT Linie widok', 'UT Poligony widok'),
        }
        _default_ut = ('TU Points view', 'TU Lines view', 'TU Polygons view')
        name_layer_point, name_layer_line, name_layer_polygon = _ut_layer_names.get(self.L, _default_ut)
        group_name = self._gn('view_ut')

        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(group_name)
        group.setExpanded(False)

        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)

            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from geometry_columns
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            result = cursor.fetchone()
            srid = result[0] if result else 4326
            conn.close()

            # Build filter string based on UT records
            if hasattr(data[0], 'progetto') and hasattr(data[0], 'nr_ut'):
                gidstr = "(sito = '{}' AND nr_ut = {})".format(data[0].progetto, data[0].nr_ut)
                if len(data) > 1:
                    for i in range(1, len(data)):
                        gidstr += " OR (sito = '{}' AND nr_ut = {})".format(data[i].progetto, data[i].nr_ut)
            else:
                gidstr = "1=1"

            # Use OGR provider for views to avoid spatialite schema caching bug
            # Load Point layer
            layerPoint = self._load_spatialite_view(db_file_path, 'pyarchinit_ut_point_view', gidstr, srid)
            self._stile_vista(layerPoint, 'pyarchinit_ut_point_view', self._sito_corrente(), fallback=False)
            if layerPoint and layerPoint.isValid():
                unique_name = self.unique_layer_name(name_layer_point)
                layerPoint.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPoint))
                QgsProject.instance().addMapLayers([layerPoint], False)

            # Load Line layer
            layerLine = self._load_spatialite_view(db_file_path, 'pyarchinit_ut_line_view', gidstr, srid)
            self._stile_vista(layerLine, 'pyarchinit_ut_line_view', self._sito_corrente(), fallback=False)
            if layerLine and layerLine.isValid():
                unique_name = self.unique_layer_name(name_layer_line)
                layerLine.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerLine))
                QgsProject.instance().addMapLayers([layerLine], False)

            # Load Polygon layer
            layerPolygon = self._load_spatialite_view(db_file_path, 'pyarchinit_ut_polygon_view', gidstr, srid)
            self._stile_vista(layerPolygon, 'pyarchinit_ut_polygon_view', self._sito_corrente(), fallback=False)
            if layerPolygon and layerPolygon.isValid():
                unique_name = self.unique_layer_name(name_layer_polygon)
                layerPolygon.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPolygon))
                QgsProject.instance().addMapLayers([layerPolygon], False)

        elif settings.SERVER == 'postgres':
            uri = QgsDataSourceUri()
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            # Build filter string based on UT records
            if hasattr(data[0], 'progetto') and hasattr(data[0], 'nr_ut'):
                gidstr = "(sito = '{}' AND nr_ut = {})".format(data[0].progetto, data[0].nr_ut)
                if len(data) > 1:
                    for i in range(1, len(data)):
                        gidstr += " OR (sito = '{}' AND nr_ut = {})".format(data[i].progetto, data[i].nr_ut)
            else:
                gidstr = "1=1"

            # Load Point layer
            uri.setDataSource("public", "pyarchinit_ut_point_view", "the_geom", gidstr, "gid")
            layerPoint = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerPoint, 'pyarchinit_ut_point_view', self._sito_corrente(), fallback=False)
            if layerPoint.isValid():
                unique_name = self.unique_layer_name(name_layer_point)
                layerPoint.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPoint))
                QgsProject.instance().addMapLayers([layerPoint], False)

            # Load Line layer
            uri.setDataSource("public", "pyarchinit_ut_line_view", "the_geom", gidstr, "gid")
            layerLine = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerLine, 'pyarchinit_ut_line_view', self._sito_corrente(), fallback=False)
            if layerLine.isValid():
                unique_name = self.unique_layer_name(name_layer_line)
                layerLine.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerLine))
                QgsProject.instance().addMapLayers([layerLine], False)

            # Load Polygon layer
            uri.setDataSource("public", "pyarchinit_ut_polygon_view", "the_geom", gidstr, "gid")
            layerPolygon = QgsVectorLayer(uri.uri(), '', "postgres")
            self._stile_vista(layerPolygon, 'pyarchinit_ut_polygon_view', self._sito_corrente(), fallback=False)
            if layerPolygon.isValid():
                unique_name = self.unique_layer_name(name_layer_polygon)
                layerPolygon.setName(unique_name)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerPolygon))
                QgsProject.instance().addMapLayers([layerPolygon], False)

    def charge_vector_layers_periodo(self, sito_p, cont_per, per_label, fas_label, dat):
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è

        # a = QgsProject.instance().layerTreeRoot()
        # QgsLayoutItemLegend(a).legendFilterByMapEnabled(True)

        self.sito_p = sito_p
        self.cont_per = str(cont_per)
        self.per_label = per_label
        self.fas_label = fas_label
        self.dat = dat
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name
        # self.find_us_cutted(data)
        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('strat_orizzontali', self.dat)

        root = QgsProject.instance().layerTreeRoot()


        group = root.addGroup(groupName)
        group.setExpanded(False)

        if self.L=='it':
            layer_name_label_us = "Unita Stratigrafiche"
            layer_name_label_quote = "Quote US"
        elif self.L=='de':
            layer_name_label_us = "Stratigraphischen Einheiten"
            layer_name_label_quote = "Nivellements der SE"
        else:
            layer_name_label_us = "Stratigraphic Units"
            layer_name_label_quote = "Elevations SU"

        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_view', cont_per_string, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self.sito_p, fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                layerQUOTE.setName(layer_name_label_quote)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', cont_per_string, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self.sito_p, fallback=True)

            if layerUS and layerUS.isValid():
                layerUS.setName(layer_name_label_us)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer US non valido", QMessageBox.Ok)



        elif settings.SERVER == 'postgres':
            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", cont_per_string, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self.sito_p, fallback=True)
            if layerQUOTE.isValid():
                #crs = QgsCoordinateReferenceSystem(srid, QgsCoordinateReferenceSystem.EpsgCrsId)
                #layerQUOTE.setCrs(crs)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            uri.setDataSource("public", "pyarchinit_us_view", "the_geom", cont_per_string, "gid")
            layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', self.sito_p, fallback=False)
            if layerUS.isValid():
                #layerUS.setCrs(srs)
                # self.USLayerId = layerUS.getLayerID()
                if not self._stile_salvato(layerUS):
                    style_path = '{}{}'.format(self.LAYER_STYLE_PATH, 'us_caratterizzazioni.qml')
                    layerUS.loadNamedStyle(style_path)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer US non valido", QMessageBox.Ok)


    def charge_vector_usm_layers_periodo(self, sito_p, cont_per, per_label, fas_label, dat):

        # a = QgsProject.instance().layerTreeRoot()
        # QgsLayoutItemLegend(a).legendFilterByMapEnabled(True)

        self.sito_p = sito_p
        self.cont_per = str(cont_per)
        self.per_label = per_label
        self.fas_label = fas_label
        self.dat = dat
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name
        # self.find_us_cutted(data)
        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('strat_verticali', self.dat)

        root = QgsProject.instance().layerTreeRoot()


        group = root.addGroup(groupName)
        group.setExpanded(False)

        if self.L=='it':
            layer_name_label_us = "Unita Stratigrafiche Verticali"
            layer_name_label_quote = "Quote USM"
        elif self.L=='de':
            layer_name_label_us = "Wand Stratigraphischen Einheiten"
            layer_name_label_quote = "Nivellements der SEW"
        else:
            layer_name_label_us = "Mansory Stratigraphic Units "
            layer_name_label_quote = "Elevations SUW"

        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerQUOTE = self._load_spatialite_view(db_file_path, 'pyarchinit_quote_usm_view', cont_per_string, srid)
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', self.sito_p, fallback=True)

            if layerQUOTE and layerQUOTE.isValid():
                layerQUOTE.setName(layer_name_label_quote)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_usm_view', cont_per_string, srid)
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self.sito_p, fallback=True)

            if layerUS and layerUS.isValid():
                layerUS.setName(layer_name_label_us)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer USM non valido", QMessageBox.Ok)



        elif settings.SERVER == 'postgres':
            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_quote_usm_view", "the_geom", cont_per_string, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', self.sito_p, fallback=True)
            if layerQUOTE.isValid():
                #layerQUOTE.setCrs(srs)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            uri.setDataSource("public", "pyarchinit_usm_view", "the_geom", cont_per_string, "gid")
            layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self.sito_p, fallback=False)
            if layerUS.isValid():
                #layerUS.setCrs(srs)
                # self.USLayerId = layerUS.getLayerID()
                if not self._stile_salvato(layerUS):
                    style_path = '{}{}'.format(self.LAYER_STYLE_PATH, 'us_caratterizzazioni.qml')
                    layerUS.loadNamedStyle(style_path)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer USM non valido", QMessageBox.Ok)

    def charge_vector_layers_all_period(self, sito_p, cont_per, per_label, fas_label,dat):
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è
        self.sito_p = sito_p
        self.cont_per = str(cont_per)
        self.per_label = per_label
        self.fas_label = fas_label
        self.dat=dat
        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()




        groupName=self._gn('strat_orizzontali', self.dat)
        root = QgsProject.instance().layerTreeRoot()

        group = root.addGroup(groupName)

        group.setExpanded(False)


        if self.L=='it':
            layer_name_label_us = "Unita Stratigrafiche"
            layer_name_label_quote = "Quote US"
        elif self.L=='de':
            layer_name_label_us = "Stratigraphischen Einheiten"
            layer_name_label_quote = "Nivellements der SE"
        else:
            layer_name_label_us = "Stratigraphic Units"
            layer_name_label_quote = "Elevations SU"

        a=Connection()
        styler = USViewStyler(a)

        # Chiedi lo stile una sola volta
        style_choice = styler.ask_user_style_preference()
        saved_style = None

        for periodo in cont_per:  # Assumiamo che cont_per sia una lista di periodi
            cont_per_string = f"sito = '{sito_p}' AND (cont_per = '{periodo}' OR cont_per LIKE '{periodo}/%' OR cont_per LIKE '%/{periodo}' OR cont_per LIKE '%/{periodo}/%')"

            if settings.SERVER == 'sqlite':
                sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
                db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
                # Open a connection to the SpatiaLite database
                conn = sqlite3.connect(db_file_path)
                cursor = conn.cursor()

                # Extract the SRID from the 'pyarchinit_individui' table
                cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
                srid = cursor.fetchone()[0]

                # Close the database connection
                conn.close()
                uri = QgsDataSourceUri()
                uri.setDatabase(db_file_path)


                #cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"


                uri.setDataSource('', 'pyarchinit_quote_view', 'the_geom', cont_per_string, "ROWID")
                layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, 'spatialite')
                self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self.sito_p, fallback=True)

                if layerQUOTE.isValid():
                    # Create a CRS using a predefined SRID
                    crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                    layerQUOTE.setCrs(crs)
                    # self.USLayerId = layerUS.getLayerID()
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                uri.setDataSource('', 'pyarchinit_us_view', 'the_geom', cont_per_string, "ROWID")
                layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, 'spatialite')
                self._stile_vista(layerUS, 'pyarchinit_us_view', self.sito_p, fallback=True)

                if layerUS.isValid():
                    print(f"Layer US per periodo {periodo} è valido")
                    crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                    layerUS.setCrs(crs)

                    # Applica lo stile: scelta, modello e campo sono chiesti una
                    # volta sola e riusati per tutti i periodi
                    if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                        styler.apply_style_to_layer(layerUS, choice=style_choice)

                    print("Stile applicato, ora modifico il renderer")

                    # Modifica le regole del renderer
                    renderer = layerUS.renderer()
                    if isinstance(renderer, QgsRuleBasedRenderer):
                        print("Renderer è QgsRuleBasedRenderer")
                        root_rule = renderer.rootRule()

                        new_root_rule = QgsRuleBasedRenderer.Rule(None)

                        for rule in root_rule.children():
                            new_expression = f"({rule.filterExpression()}) AND ({cont_per_string})"
                            new_rule = QgsRuleBasedRenderer.Rule(rule.symbol().clone(), 0, 0, new_expression,
                                                                 rule.label())

                            # Verifica se la nuova regola ha elementi corrispondenti
                            request = QgsFeatureRequest().setFilterExpression(new_expression)
                            matching_features = layerUS.getFeatures(request)
                            if any(True for _ in matching_features):
                                new_root_rule.appendChild(new_rule)

                        new_renderer = QgsRuleBasedRenderer(new_root_rule)
                        layerUS.setRenderer(new_renderer)
                        styler._apply_feature_ordering(layerUS)  # the new renderer has no drawing order
                        print("Nuovo renderer creato e applicato")
                    else:
                        print(f"Il renderer non è QgsRuleBasedRenderer, ma {type(renderer)}")

                    # Applica il filtro globale al layer
                    layerUS.setSubsetString(cont_per_string)
                    print(f"Filtro applicato: {cont_per_string}")
                    print(f"Numero di features dopo il filtro: {layerUS.featureCount()}")

                    # Aggiorna il layer
                    layerUS.triggerRepaint()
                    print("Layer aggiornato")

                    group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                    QgsProject.instance().addMapLayers([layerUS], False)
                    print(f"Layer per periodo {periodo} aggiunto al progetto")
                else:
                    print(f"Layer US per periodo {periodo} non è valido")
                    QMessageBox.warning(self, "Pyarchinit", f"Layer US per periodo {periodo} non valido",
                                        QMessageBox.Ok)


            elif settings.SERVER == 'postgres':
                uri = QgsDataSourceUri()
                # set host name, port, database name, username and password
                uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
                cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

                #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

                uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", cont_per_string, "gid")
                layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, "postgres")
                self._stile_vista(layerQUOTE, 'pyarchinit_quote_view', self.sito_p, fallback=True)
                if layerQUOTE.isValid():
                    #layerQUOTE.setCrs(srs)
                    try:
                        group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                        QgsProject.instance().addMapLayers([layerQUOTE], False)
                    except Exception as e:
                        pass

                uri.setDataSource("public", "pyarchinit_us_view", "the_geom", cont_per_string, "gid")
                layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, "postgres")
                self._stile_vista(layerUS, 'pyarchinit_us_view', self.sito_p, fallback=True)
                if layerUS.isValid():
                    print(f"Layer US per periodo {periodo} è valido")


                    # Applica lo stile: scelta, modello e campo sono chiesti una
                    # volta sola e riusati per tutti i periodi
                    if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                        styler.apply_style_to_layer(layerUS, choice=style_choice)

                    print("Stile applicato, ora modifico il renderer")

                    # Modifica le regole del renderer
                    renderer = layerUS.renderer()
                    if isinstance(renderer, QgsRuleBasedRenderer):
                        print("Renderer è QgsRuleBasedRenderer")
                        root_rule = renderer.rootRule()

                        new_root_rule = QgsRuleBasedRenderer.Rule(None)

                        for rule in root_rule.children():
                            new_expression = f"({rule.filterExpression()}) AND ({cont_per_string})"
                            new_rule = QgsRuleBasedRenderer.Rule(rule.symbol().clone(), 0, 0, new_expression,
                                                                 rule.label())

                            # Verifica se la nuova regola ha elementi corrispondenti
                            request = QgsFeatureRequest().setFilterExpression(new_expression)
                            matching_features = layerUS.getFeatures(request)
                            if any(True for _ in matching_features):
                                new_root_rule.appendChild(new_rule)

                        new_renderer = QgsRuleBasedRenderer(new_root_rule)
                        layerUS.setRenderer(new_renderer)
                        styler._apply_feature_ordering(layerUS)  # the new renderer has no drawing order
                        print("Nuovo renderer creato e applicato")
                    else:
                        print(f"Il renderer non è QgsRuleBasedRenderer, ma {type(renderer)}")

                    # Applica il filtro globale al layer
                    layerUS.setSubsetString(cont_per_string)
                    print(f"Filtro applicato: {cont_per_string}")
                    print(f"Numero di features dopo il filtro: {layerUS.featureCount()}")

                    # Aggiorna il layer
                    layerUS.triggerRepaint()
                    print("Layer aggiornato")

                    group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                    QgsProject.instance().addMapLayers([layerUS], False)
                    print(f"Layer per periodo {periodo} aggiunto al progetto")
                else:
                    print(f"Layer US per periodo {periodo} non è valido")
                    QMessageBox.warning(self, "Pyarchinit", f"Layer US per periodo {periodo} non valido",
                                        QMessageBox.Ok)

    def charge_vector_layers_usm_all_period(self, sito_p, cont_per, per_label, fas_label,dat):
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è
        self.sito_p = sito_p
        self.cont_per = str(cont_per)
        self.per_label = per_label
        self.fas_label = fas_label
        self.dat=dat
        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()




        groupName=self._gn('strat_verticali', self.dat)
        root = QgsProject.instance().layerTreeRoot()

        group = root.addGroup(groupName)

        group.setExpanded(False)


        if self.L=='it':
            layer_name_label_us = "Unita Stratigrafiche Verticali"
            layer_name_label_quote = "Quote USM"
        elif self.L=='de':
            layer_name_label_us = "Wand Stratigraphischen Einheiten"
            layer_name_label_quote = "Nivellements der SEW"
        else:
            layer_name_label_us = "Mansory Stratigraphic Units "
            layer_name_label_quote = "Elevations SUW"

        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)


            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"


            uri.setDataSource('', 'pyarchinit_quote_usm_view', 'the_geom', cont_per_string, "ROWID")
            layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, 'spatialite')
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', self.sito_p, fallback=True)

            if layerQUOTE.isValid():
                # Create a CRS using a predefined SRID
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layerQUOTE.setCrs(crs)
                # self.USLayerId = layerUS.getLayerID()
                group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                QgsProject.instance().addMapLayers([layerQUOTE], False)
            uri.setDataSource('', 'pyarchinit_usm_view', 'the_geom', cont_per_string, "ROWID")
            layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, 'spatialite')
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self.sito_p, fallback=False)



            if layerUS.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layerUS.setCrs(crs)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer USM non valido", QMessageBox.Ok)



            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

        elif settings.SERVER == 'postgres':
            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            cont_per_string = "sito = '" + self.sito_p + "' AND (" + " cont_per = '" + self.cont_per + "' OR cont_per LIKE '" + self.cont_per + "/%' OR cont_per LIKE '%/" + self.cont_per + "' OR cont_per LIKE '%/" + self.cont_per + "/%')"

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_quote_usm_view", "the_geom", cont_per_string, "gid")
            layerQUOTE = QgsVectorLayer(uri.uri(), layer_name_label_quote, "postgres")
            self._stile_vista(layerQUOTE, 'pyarchinit_quote_usm_view', self.sito_p, fallback=True)
            if layerQUOTE.isValid():
                #layerQUOTE.setCrs(srs)
                try:
                    group.insertChildNode(-1, QgsLayerTreeLayer(layerQUOTE))
                    QgsProject.instance().addMapLayers([layerQUOTE], False)
                except Exception as e:
                    pass

            uri.setDataSource("public", "pyarchinit_usm_view", "the_geom", cont_per_string, "gid")
            layerUS = QgsVectorLayer(uri.uri(), layer_name_label_us, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_usm_view', self.sito_p, fallback=False)
            if layerUS.isValid():
                #layerUS.setCrs(srs)
                # self.USLayerId = layerUS.getLayerID()
                if not self._stile_salvato(layerUS):
                    style_path = '{}{}'.format(self.LAYER_STYLE_PATH, 'us_caratterizzazioni.qml')
                    layerUS.loadNamedStyle(style_path)
                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer US non valido", QMessageBox.Ok)


    def loadMapPreview(self, gidstr):
        """ if has geometry column load to map canvas """
        layerToSet = []
        sqlite_DB_path = '{}{}{}'.format(self.HOME, os.sep, "pyarchinit_DB_folder")
        path_cfg = '{}{}{}'.format(sqlite_DB_path, os.sep, 'config.cfg')
        conf = open(path_cfg, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()

        if settings.SERVER == 'postgres':
            uri_u = QgsDataSourceUri()
            uri_u.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)


            uri_u.setDataSource("public", "pyarchinit_us_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri_u.uri(), "Unita Stratigrafiche in uso", "postgres")


            uri_u.setDataSource("public", "pyarchinit_us_view", "the_geom", "","gid")
            layerUS_us = QgsVectorLayer(uri_u.uri(), "mappa completa", "postgres")

            if layerUS.isValid():

                style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_preview.qml')

                style_path_us = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_dot.qml')
                layerUS_us.loadNamedStyle(style_path_us)
                layerUS.loadNamedStyle(style_path)

                QgsProject.instance().addMapLayers([layerUS], False)
                QgsProject.instance().addMapLayers([layerUS_us], False)
                self._senza_etichette(layerUS_us)           # anche dopo l'aggiunta al progetto

                layerToSet.append(layerUS_us)
                layerToSet.append(layerUS)

            return layerToSet

        elif settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            layerUS_us = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', 'id_us', srid)

            if layerUS and layerUS.isValid():
                layerUS.setName('pyarchinit_us_view')
                style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_preview.qml')
                layerUS.loadNamedStyle(style_path)
                QgsProject.instance().addMapLayers([layerUS], False)
                layerToSet.append(layerUS)

            if layerUS_us and layerUS_us.isValid():
                layerUS_us.setName('pyarchinit_us_view')
                style_path_us = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_dot.qml')
                layerUS_us.loadNamedStyle(style_path_us)
                QgsProject.instance().addMapLayers([layerUS_us], False)
                self._senza_etichette(layerUS_us)           # anche dopo l'aggiunta al progetto
                layerToSet.append(layerUS_us)

            return layerToSet

    def loadMapPreview_new(self, gidstr):
        """ if has geometry column load to map canvas """
        self._rimuovi_layer_preview(tutti=True)       # i layer della preview di prima, fuori dal pannello
        self._avvisa_etichette_ettari()               # chi scrive le etichette in ettari, se c'è
        layerToSet = []
        sqlite_DB_path = '{}{}{}'.format(self.HOME, os.sep, "pyarchinit_DB_folder")
        path_cfg = '{}{}{}'.format(sqlite_DB_path, os.sep, 'config.cfg')
        conf = open(path_cfg, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()

        style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_preview.qml')# Inizializza ThesaurusStyler

        styler = ThesaurusStyler(style_path)

        if settings.SERVER == 'postgres':
            uri_u = QgsDataSourceUri()
            uri_u.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            uri_u.setDataSource("public", "pyarchinit_us_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri_u.uri(), "Unita Stratigrafiche in uso", "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=True)

            # Filter background layer by sito (not all sites!) for fast rendering
            # Extract sito from gidstr: "id_us = 12345" → query the sito from the view
            sito_filter = ""
            try:
                from ..db.pyarchinit_db_manager import get_db_manager
                from ..db.pyarchinit_conn_strings import Connection
                conn = Connection()
                db = get_db_manager(conn.conn_str(), use_singleton=True)
                # Get sito from the first id_us in gidstr
                id_val = gidstr.split("=")[1].strip().split(" ")[0]
                result = db.execute_sql(f"SELECT sito FROM us_table WHERE id_us = {id_val}")
                if result and result[0][0]:
                    sito_filter = "sito = '{}'".format(result[0][0].replace("'", "''"))
            except Exception:
                pass

            uri_u.setDataSource("public", "pyarchinit_us_view", "the_geom", sito_filter, "gid")
            layerUS_us = QgsVectorLayer(uri_u.uri(), "mappa completa", "postgres")
            self._senza_etichette(layerUS_us)               # sfondo: mai etichette

            if layerUS.isValid():
                # Applica lo stile automatico
                d_stratigrafica_field = 'd_stratigrafica'  # Campo nel layer pyarchinit_us_view
                unique_values = layerUS.uniqueValues(layerUS.fields().indexOf(d_stratigrafica_field))

                # Ottieni il mapping tra d_stratigrafica e sigla dal thesaurus
                thesaurus_mapping = self.get_thesaurus_mapping_postgres(uri_u)

                if not self._stile_salvato(layerUS):            # un predefinito salvato comanda (Stili delle viste)
                    styler.apply_style_to_layer(layerUS, d_stratigrafica_field, thesaurus_mapping)

                # Crea un nuovo simbolo personalizzato per layerUS_us
                symbol = QgsFillSymbol.createSimple({'color': 'transparent', 'outline_color': 'black'})

                # Imposta il contorno punteggiato
                line_layer = QgsSimpleLineSymbolLayer()
                line_layer.setPenStyle(Qt.DotLine)
                line_layer.setColor(QColor('black'))
                line_layer.setWidth(0.5)  # Puoi regolare lo spessore del contorno qui

                # Sostituisci il layer di contorno del simbolo con quello punteggiato
                symbol.changeSymbolLayer(0, line_layer)

                # Crea un nuovo renderer a simbolo singolo con il simbolo personalizzato
                new_renderer = QgsSingleSymbolRenderer(symbol)
                layerUS_us.setRenderer(new_renderer)

                print("Renderer personalizzato applicato a layerUS_us")

                # Imposta l'opacità per layerUS_us
                self.set_layer_opacity(layerUS_us, 0.6)
                self.set_layer_opacity(layerUS, 0.6)

                # Forza l'aggiornamento del layer
                layerUS_us.triggerRepaint()

                QgsProject.instance().addMapLayers([layerUS, layerUS_us], False)

                layerToSet.append(layerUS)
                layerToSet.append(layerUS_us)

            else:
                print("Uno o entrambi i layer non sono validi")

            self._preview_layer_ids = {l.id() for l in layerToSet}   # da risparmiare agli altri audit
            return layerToSet

        elif settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            conn.close()

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=True)
            layerUS_us = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', 'id_us', srid)
            self._senza_etichette(layerUS_us)               # sfondo: mai etichette

            if layerUS and layerUS.isValid():
                layerUS.setName('pyarchinit_us_view')

                # Applica la simbologia nidificata per US/stratigraph_index
                if not self._stile_salvato(layerUS):        # un predefinito salvato comanda (Stili delle viste)
                    self.create_us_nested_symbology(layerUS, gidstr)

                # Imposta l'opacità per layerUS
                self.set_layer_opacity(layerUS, 0.6)

                QgsProject.instance().addMapLayers([layerUS], False)
                layerToSet.append(layerUS)

            if layerUS_us and layerUS_us.isValid():
                layerUS_us.setName('pyarchinit_us_view')

                # Crea un nuovo simbolo personalizzato per layerUS_us
                symbol = QgsFillSymbol.createSimple({'color': 'transparent', 'outline_color': 'black'})

                # Imposta il contorno punteggiato
                line_layer = QgsSimpleLineSymbolLayer()
                line_layer.setPenStyle(Qt.DotLine)
                line_layer.setColor(QColor('black'))
                line_layer.setWidth(0.5)

                # Sostituisci il layer di contorno del simbolo con quello punteggiato
                symbol.changeSymbolLayer(0, line_layer)

                # Crea un nuovo renderer a simbolo singolo con il simbolo personalizzato
                new_renderer = QgsSingleSymbolRenderer(symbol)
                layerUS_us.setRenderer(new_renderer)

                print("Renderer personalizzato applicato a layerUS_us")

                # Imposta l'opacità per layerUS_us
                self.set_layer_opacity(layerUS_us, 0.6)

                # Forza l'aggiornamento del layer
                layerUS_us.triggerRepaint()

                QgsProject.instance().addMapLayers([layerUS_us], False)
                self._senza_etichette(layerUS_us)           # anche dopo l'aggiunta al progetto
                layerToSet.append(layerUS_us)

            if not layerToSet:
                print("Uno o entrambi i layer non sono validi")

            self._preview_layer_ids = {l.id() for l in layerToSet}   # da risparmiare agli altri audit
            return layerToSet


    def show_message(self, message):
        """Mostra un messaggio all'utente."""
        QMessageBox.information(None, 'Informazione', message, QMessageBox.Ok)

    def set_layer_opacity(self, layer, opacity):
        """
        Imposta l'opacità per tutti i simboli in un layer, indipendentemente dal tipo di renderer.
        """
        renderer = layer.renderer()
        if isinstance(renderer, QgsRuleBasedRenderer):
            root_rule = renderer.rootRule()
            for rule in root_rule.children():
                symbol = rule.symbol()
                if symbol:
                    symbol.setOpacity(opacity)
        elif hasattr(renderer, 'symbol'):
            symbol = renderer.symbol()
            if symbol:
                symbol.setOpacity(opacity)
        elif isinstance(renderer, QgsCategorizedSymbolRenderer):
            for category in renderer.categories():
                symbol = category.symbol()
                if symbol:
                    symbol.setOpacity(opacity)
        layer.triggerRepaint()

    def get_thesaurus_mapping(self, conn):
        """
        Ottiene il mapping tra sigla_estesa e d_stratigrafica.

        :param conn: Connessione al database
        :return: Dizionario con sigla_estesa come chiave e d_stratigrafica come valore
        """
        mapping = {}
        query = """
            SELECT ts.sigla_estesa, us.d_stratigrafica
            FROM thesaurus_sigle ts
            JOIN pyarchinit_us_view us ON ts.sigla = us.d_stratigrafica
            WHERE ts.nome_tabella = 'us_table'
        """

        try:
            result = conn.execute(query)
            for row in result:
                mapping[row['sigla_estesa']] = row['d_stratigrafica']
        except Exception as e:
            print(f"Errore nell'esecuzione della query: {e}")
            # Qui potresti voler gestire l'errore in modo più appropriato

        return mapping

    def get_thesaurus_mapping_postgres(self, uri):
        """
        Ottiene il mapping tra d_stratigrafica e sigla dal thesaurus per PostgreSQL usando solo QGIS.

        :param uri: QgsDataSourceUri configurato per la connessione PostgreSQL
        :return: Dizionario con d_stratigrafica come chiave e sigla_estesa come valore
        """
        mapping = {}

        # Crea una copia dell'uri per non modificare quello originale
        query_uri = QgsDataSourceUri(uri.uri())

        # Imposta la query SQL
        sql = """
        SELECT ts.sigla_estesa, us.d_stratigrafica
        FROM thesaurus_sigle ts
        JOIN pyarchinit_us_view us ON ts.sigla_estesa = us.d_stratigrafica
        WHERE ts.nome_tabella = 'us_table'
        """
        query_uri.setDataSource("public", f"({sql})", None, "", "id")

        # Crea un layer temporaneo con i risultati della query
        layer = QgsVectorLayer(query_uri.uri(), "thesaurus_mapping", "postgres")

        if layer.isValid():
            features = layer.getFeatures()
            for feature in features:
                sigla_estesa = feature['sigla_estesa']
                d_stratigrafica = feature['d_stratigrafica']
                mapping[d_stratigrafica] = sigla_estesa
        else:
            print("Errore nel caricamento del layer per il mapping del thesaurus")

        return mapping

    def loadMapPreviewReperti(self, gidstr):
        """ if has geometry column load to map canvas """
        layerToSet = []
        sqlite_DB_path = '{}{}{}'.format(self.HOME, os.sep, "pyarchinit_DB_folder")
        path_cfg = '{}{}{}'.format(sqlite_DB_path, os.sep, 'config.cfg')
        conf = open(path_cfg, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()

        if settings.SERVER == 'postgres':
            uri_u = QgsDataSourceUri()
            uri_u.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)


            uri_u.setDataSource("public", "rep", "the_geom", gidstr, "id_invmat")
            layerUS = QgsVectorLayer(uri_u.uri(), "vv", "postgres")


            uri_u.setDataSource("public", "pyarchinit_us_view", "the_geom", '',"gid")
            layerUS_us = QgsVectorLayer(uri_u.uri(), "mappa completa", "postgres")

            if layerUS.isValid():

                #style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_preview.qml')

                #style_path_us = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_dot.qml')
                #layerUS_us.loadNamedStyle(style_path_us)
                #layerUS_us.loadNamedStyle(style_path)

                QgsProject.instance().addMapLayers([layerUS, layerUS_us], False)
                #QgsProject.instance().addMapLayers([layerUS_us], False)


                layerToSet.append(layerUS)
                #layerToSet.append(layerUS_us)

            return layerToSet

        elif settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', gidstr, srid)
            layerUS_us = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', 'id_us', srid)

            if layerUS and layerUS.isValid():
                layerUS.setName('pyarchinit_us_view')
                style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_preview.qml')
                layerUS.loadNamedStyle(style_path)
                QgsProject.instance().addMapLayers([layerUS], False)
                layerToSet.append(layerUS)

            if layerUS_us and layerUS_us.isValid():
                layerUS_us.setName('pyarchinit_us_view')
                style_path_us = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view_dot.qml')
                layerUS_us.loadNamedStyle(style_path_us)
                QgsProject.instance().addMapLayers([layerUS_us], False)
                self._senza_etichette(layerUS_us)           # anche dopo l'aggiunta al progetto
                layerToSet.append(layerUS_us)

            return layerToSet
    def loadMapPreviewDoc(self,docstr):
        """ if has geometry column load to map canvas """
        layerToSet = []
        #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)
        sqlite_DB_path = '{}{}{}'.format(self.HOME, os.sep, "pyarchinit_DB_folder")
        path_cfg = '{}{}{}'.format(sqlite_DB_path, os.sep, 'config.cfg')
        conf = open(path_cfg, "r")
        con_sett = conf.read()
        conf.close()
        settings = Settings(con_sett)
        settings.set_configuration()

        if settings.SERVER == 'postgres':
            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            # docstr =  docstr
            #docstr = ' "nome_doc" = \'A-B\' '
            # layerUS
            ##          uri.setDataSource("public", "pyarchinit_us_view", "the_geom", sing_layer, "id_us")
            uri.setDataSource("public", "pyarchinit_us_view", "the_geom", docstr, "id_us")
            layerUS = QgsVectorLayer(uri.uri(), "pyarchinit_doc_view_b", "postgres")
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                #QMessageBox.warning(self, "WARNING", "OK layer ", QMessageBox.Ok)
                ##              style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##              layerUS.loadNamedStyle(style_path)
                QgsProject.instance().addMapLayers([layerUS], False)
                layerToSet.append(layerUS)
            else:
                QMessageBox.warning(self, "WARNING", " Layer not valid", QMessageBox.Ok)

                # layerQuote
            ##          uri.setDataSource("public", "pyarchinit_quote_view", "the_geom", gidstr, "id_us")
            ##          layerQUOTE = QgsVectorLayer(uri.uri(), "Quote", "postgres")

            ##          if layerQUOTE.isValid() == True:
            ##              #style_path = '{}{}'.format(self.LAYER_STYLE_PATH, 'stile_quote.qml')
            ##              #layerQUOTE.loadNamedStyle(style_path)
            ##              QgsProject.instance().addMapLayers([layerQUOTE], False)
            ##              layerToSet.append(QgsMapCanvas(layerQUOTE, True, False))

            return layerToSet

        elif settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            # Use OGR provider for views to avoid spatialite schema caching bug
            layerUS = self._load_spatialite_view(db_file_path, 'pyarchinit_us_view', docstr, srid)
            self._stile_vista(layerUS, 'pyarchinit_us_view', self._sito_corrente(), fallback=False)

            if layerUS and layerUS.isValid():
                layerUS.setName('pyarchinit_us_view')
                QgsProject.instance().addMapLayers([layerUS], False)
                layerToSet.append(layerUS)
            else:
                QMessageBox.warning(self, "Pyarchinit", "NOT! Layer US not valid", QMessageBox.Ok)

            return layerToSet

    """
    def addRasterLayer(self):
        fileName = "/rimini_1_25000/Rimini_25000_g.tif"
        fileInfo = QFileInfo(fileName)
        baseName = fileInfo.baseName()
        rlayer = QgsRasterLayer(fileName, baseName)

        if not rlayer.isValid():
            #QMessageBox.warning(self, "Pyarchinit", "PROBLEMA DI CARICAMENTO RASTER" + str(baseName),   #QMessageBox.Ok)

        crs = QgsCoordinateReferenceSystem("EPSG:3004")
        rlayer.setCrs(crs)
        # add layer to the registry
        QgsProject.instance().addMapLayers(rlayer);

        self.canvas = QgsMapCanvas()
        self.canvas.setExtent(rlayer.extent())

        # set the map canvas layer set
        cl = QgsMapCanvas(rlayer)
        layers = [cl]
        self.canvas.setLayers(layers)
    """

    # iface custom methods
    def dataProviderFields(self):
        ###FUNZIONE DA RIPRISTINARE PER le selectedFeatures
        fields = self.iface.mapCanvas().currentLayer().dataProvider().fields()
        return fields

    def selectedFeatures(self):
        ###FUNZIONE DA RIPRISTINARE PER le selectedFeatures
        selected_features = self.iface.mapCanvas().currentLayer().selectedFeatures()
        return selected_features

    def findFieldFrDict(self, fn):
        ###FUNZIONE DA RIPRISTINARE PER le selectedFeatures
        ##non funziona piu dopo changelog
        self.field_name = fn
        fields_dict = self.dataProviderFields()
        res=None
        for k in fields_dict:
            if fields_dict[k].name() == self.field_name:
                res = k
        return res

    def findItemInAttributeMap(self, fp, fl):
        ###FUNZIONE DA RIPRISTINARE PER le selectedFeatures
        ##non funziona piu dopo changelog
        self.field_position = fp
        self.features_list = fl
        value_list = []
        for item in self.iface.mapCanvas().currentLayer().selectedFeatures():
            value_list.append(item.attributeMap().__getitem__(self.field_position).toString())
        return value_list

    ###################### - Site Section - ########################
    def charge_layers_for_draw(self, options):
        self.options = options

        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName = self._gn('layer_archeologici')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        myGroup1 = group.insertGroup(1, self._gn('rif_localizzazione'))
        myGroup2 = group.insertGroup(2, self._gn('linee_riferimento'))
        myGroup3 = group.insertGroup(3, self._gn('ingombri'))

        #myGroup4 = group.insertGroup(4, "Base Map")
        myGroup1.setExpanded(False)
        myGroup2.setExpanded(False)
        myGroup3.setExpanded(False)
        #myGroup4.setExpanded(False)


        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)

            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_individui'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()

            layer_name = 'pyarchinit_individui'
            layer_name_conv = "'" + str(layer_name) + "'"

            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)

            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"

            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)

                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_linee_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_punti_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_campionature'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_documentazione'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyunitastratigrafiche'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyunitastratigrafiche_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)




            layer_name = 'pyarchinit_strutture_ipotesi'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_reperti'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_siti'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_nome = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_tafonomia'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_siti_polygonal'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_id = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_us_negative_doc'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_n = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_ripartizioni_spaziali'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_rs = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_sezioni'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Point Layer
            layer_name = 'pyarchinit_ut_point'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Line Layer
            layer_name = 'pyarchinit_ut_line'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Polygon Layer
            layer_name = 'pyarchinit_ut_polygon'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            layer_name = 'pyarchinit_individui'
            layer_name_conv = "'" + str(layer_name) + "'"
            ##value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_linee_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_punti_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_campionature'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_documentazione'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyunitastratigrafiche'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyunitastratigrafiche_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_strutture_ipotesi'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_reperti'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_siti'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_nome = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_tafonomia'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_siti_polygonal'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_id = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_us_negative_doc'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_n = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_ripartizioni_spaziali'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"sito_rs = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_sezioni'
            layer_name_conv = "'" + str(layer_name) + "'"
            #value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Point Layer
            layer_name = 'pyarchinit_ut_point'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Line Layer
            layer_name = 'pyarchinit_ut_line'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Polygon Layer
            layer_name = 'pyarchinit_ut_polygon'
            layer_name_conv = "'" + str(layer_name) + "'"
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s)" % (layer_name_conv, "'the_geom'")
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


    def charge_sites_geometry(self, options, col, val):
        self.options = options
        self.col = col
        self.val = val

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName = self._gn('layer_archeologici_val', val)
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        myGroup1 = group.insertGroup(1, self._gn('rif_localizzazione'))
        myGroup2 = group.insertGroup(2, self._gn('linee_riferimento'))
        myGroup3 = group.insertGroup(3, self._gn('ingombri'))
        myGroup1.setExpanded(False)
        myGroup2.setExpanded(False)
        myGroup3.setExpanded(False)
        #myGroup4.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_individui'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()




            layer_name = 'pyarchinit_individui'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)

                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_linee_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_punti_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_campionature'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_documentazione'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyunitastratigrafiche'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                # Apply single symbol renderer
                symbol = QgsSymbol.defaultSymbol(layer.geometryType())
                renderer = QgsSingleSymbolRenderer(symbol)
                layer.setRenderer(renderer)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyunitastratigrafiche_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_strutture_ipotesi'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_reperti'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_siti'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_nome = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_tafonomia'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_siti_polygonal'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_id = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_us_negative_doc'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_n = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_ripartizioni_spaziali'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_rs = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_sezioni'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # Create a CRS using the SRID we extracted
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Point Layer with site filter
            layer_name = 'pyarchinit_ut_point'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Line Layer with site filter
            layer_name = 'pyarchinit_ut_line'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Polygon Layer with site filter
            layer_name = 'pyarchinit_ut_polygon'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'spatialite')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layer.setCrs(crs)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)
            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            layer_name = 'pyarchinit_individui'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_linee_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_punti_rif'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_campionature'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_documentazione'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyunitastratigrafiche'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyunitastratigrafiche_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"scavo_s = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_quote_usm'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_q = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)




            layer_name = 'pyarchinit_strutture_ipotesi'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_reperti'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"siti = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_siti'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_nome = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_tafonomia'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


            layer_name = 'pyarchinit_siti_polygonal'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_id = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_us_negative_doc'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_n = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                # self.USLayerId = layerUS.getLayerID()
                ##style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##ayerUS.loadNamedStyle(style_path)
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)



            layer_name = 'pyarchinit_ripartizioni_spaziali'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito_rs = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            layer_name = 'pyarchinit_sezioni'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Point Layer with site filter
            layer_name = 'pyarchinit_ut_point'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup1.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Line Layer with site filter
            layer_name = 'pyarchinit_ut_line'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup2.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)

            # UT Polygon Layer with site filter
            layer_name = 'pyarchinit_ut_polygon'
            layer_name_conv = "'" + str(layer_name) + "'"
            value_conv = ('"sito = %s"') % ("'" + str(self.val) + "'")
            cmq_set_uri_data_source = "uri.setDataSource('',%s, %s, %s)" % (layer_name_conv, "'the_geom'", value_conv)
            eval(cmq_set_uri_data_source)
            layer_label = self.LAYERS_CONVERT_DIZ[layer_name]
            layer_label_conv = "'" + layer_label + "'"
            cmq_set_vector_layer = "QgsVectorLayer(uri.uri(), %s, 'postgres')" % (layer_label_conv)
            layer = eval(cmq_set_vector_layer)

            if layer.isValid():
                myGroup3.insertChildNode(-1, QgsLayerTreeLayer(layer))
                QgsProject.instance().addMapLayers([layer], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer not valid", QMessageBox.Ok)


    def charge_sites_from_research(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_sito')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)

        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]

            # Close the database connection
            conn.close()
            gidstr = "sito_nome= '" + str(data[0].sito) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR sito_nome = '" + str(data[i].sito) + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerSITE = self._load_spatialite_view(db_file_path, 'pyarchinit_site_view', gidstr, srid)
            self._stile_vista(layerSITE, 'pyarchinit_site_view', self._sito_corrente(), fallback=False)

            if layerSITE and layerSITE.isValid():
                layerSITE.setName('pyarchinit_site_view')
                self.iface.mapCanvas().setExtent(layerSITE.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSITE))
                QgsProject.instance().addMapLayers([layerSITE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US non valido", QMessageBox.Ok)


        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = "sito_nome= '" + str(data[0].sito) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR sito_nome = '" + str(data[i].sito) + "'"

            uri.setDataSource('', 'pyarchinit_site_view', 'the_geom', gidstr, "gid")
            layerSITE = QgsVectorLayer(uri.uri(), 'pyarchinit_site_view', 'postgres')
            self._stile_vista(layerSITE, 'pyarchinit_site_view', self._sito_corrente(), fallback=False)

            if layerSITE.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer Sito valido", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                ##              style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##              layerUS.loadNamedStyle(style_path)
                self.iface.mapCanvas().setExtent(layerSITE.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSITE))
                QgsProject.instance().addMapLayers([layerSITE], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer US non valido", QMessageBox.Ok)
    def charge_reperti_layers(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_reperti')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if self.L=='it':
            name_layer='Reperti view'
        elif self.L=='de':
            name_layer='ArtefaKt view'
        else:
            name_layer='Artefact view'
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            gidstr = "numero_inventario = '" + str(data[0].numero_inventario) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR numero_inventario = '" + str(data[i].numero_inventario) + "'"

            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)

            uri.setDataSource('', 'pyarchinit_reperti_view', 'the_geom', gidstr, "ROWID")
            layerUS = QgsVectorLayer(uri.uri(), name_layer, 'spatialite')
            self._stile_vista(layerUS, 'pyarchinit_reperti_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                # Create a CRS using a predefined SRID
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layerUS.setCrs(crs)
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)



                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)


        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = id_us = "numero_inventario = " + str(data[0].numero_inventario)
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR numero_inventario = " + str(data[i].numero_inventario)

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_reperti_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_reperti_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                #layerUS.setCrs(srs)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)

    def charge_tomba_layers(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_tomba')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if self.L=='it':
            name_layer='Tomba view'
        elif self.L=='de':
            name_layer='ArtefaKt view'
        else:
            name_layer='Artefact view'
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            gidstr = "nr_scheda_taf = '" + str(data[0].nr_scheda_taf) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR nr_scheda_taf = '" + str(data[i].nr_scheda_taf) + "'"

            uri = QgsDataSourceUri()
            uri.setDatabase(db_file_path)

            uri.setDataSource('', 'pyarchinit_tomba_view', 'the_geom', gidstr, "ROWID")
            layerUS = QgsVectorLayer(uri.uri(), name_layer, 'spatialite')
            self._stile_vista(layerUS, 'pyarchinit_tomba_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                # Create a CRS using a predefined SRID
                crs = QgsCoordinateReferenceSystem(f"EPSG:{srid}")
                layerUS.setCrs(crs)

                #QMessageBox.warning(self, "Pyarchinit", "OK Layer US valido", QMessageBox.Ok)



                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)


        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()
            # set host name, port, database name, username and password

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = id_us = "nr_scheda_taf = " + str(data[0].nr_scheda_taf)
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR nr_scheda_taf = " + str(data[i].nr_scheda_taf)

            #srs = QgsCoordinateReferenceSystem(self.SRS, QgsCoordinateReferenceSystem.PostgisCrsId)

            uri.setDataSource("public", "pyarchinit_tomba_view", "the_geom", gidstr, "gid")
            layerUS = QgsVectorLayer(uri.uri(), name_layer, "postgres")
            self._stile_vista(layerUS, 'pyarchinit_tomba_view', self._sito_corrente(), fallback=False)

            if layerUS.isValid():
                #layerUS.setCrs(srs)

                group.insertChildNode(-1, QgsLayerTreeLayer(layerUS))
                QgsProject.instance().addMapLayers([layerUS], False)

            else:
                QMessageBox.warning(self, "Pyarchinit", "OK Layer not valid", QMessageBox.Ok)

    #def dothejob(group_name):


        #dothejob()


    def charge_vector_layers_all_st(self, sito_p,sigla_st,n_st):
        self.sito_p = sito_p
        self.sigla_st = sigla_st
        self.n_st = str(n_st)
        #self.dothejob()

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_struttura_detail', self.sigla_st, self.n_st)
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)


        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)

            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            string = "sito = '" + self.sito_p + "' AND  sigla_struttura = '" + self.sigla_st + "' AND numero_struttura= '" + self.n_st + "'"

            #gidstr = "id_struttura = '" + str(self.data[0].id_struttura) + "'"
            # if len(data) > 1:
                # for i in range(len(data)):
                    # gidstr += " OR id_struttura = '" + str(data[i].id_struttura) + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerSTRUTTURA = self._load_spatialite_view(db_file_path, 'pyarchinit_strutture_view', string, srid)
            self._stile_vista(layerSTRUTTURA, 'pyarchinit_strutture_view', self.sito_p, fallback=False)

            if layerSTRUTTURA and layerSTRUTTURA.isValid():
                layerSTRUTTURA.setName('pyarchinit_strutture_view')
                self.iface.mapCanvas().setExtent(layerSTRUTTURA.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSTRUTTURA))
                QgsProject.instance().addMapLayers([layerSTRUTTURA], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Struttura non valido", QMessageBox.Ok)

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            string = "sito = '" + self.sito_p + "' AND  sigla_struttura = '" + self.sigla_st + "' AND numero_struttura= '" + self.n_st + "'"

            uri.setDataSource("public", 'pyarchinit_strutture_view', 'the_geom', string, "gid")
            layerSTRUTTURA = QgsVectorLayer(uri.uri(), 'pyarchinit_strutture_view', 'postgres')
            self._stile_vista(layerSTRUTTURA, 'pyarchinit_strutture_view', self.sito_p, fallback=False)

            if layerSTRUTTURA.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer Struttura valido", QMessageBox.Ok)

                self.iface.mapCanvas().setExtent(layerSTRUTTURA.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSTRUTTURA))
                QgsProject.instance().addMapLayers([layerSTRUTTURA], False)
            else:
                pass#QMessageBox.warning(self, "Pyarchinit", "Layer Struttura non valido", QMessageBox.Ok)


    def charge_structure_from_research(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_struttura')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            gidstr = "id_struttura = '" + str(data[0].id_struttura) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR id_struttura = '" + str(data[i].id_struttura) + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerSTRUTTURA = self._load_spatialite_view(db_file_path, 'pyarchinit_strutture_view', gidstr, srid)
            self._stile_vista(layerSTRUTTURA, 'pyarchinit_strutture_view', self._sito_corrente(), fallback=False)

            if layerSTRUTTURA and layerSTRUTTURA.isValid():
                layerSTRUTTURA.setName('pyarchinit_strutture_view')
                self.iface.mapCanvas().setExtent(layerSTRUTTURA.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSTRUTTURA))
                QgsProject.instance().addMapLayers([layerSTRUTTURA], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Struttura non valido", QMessageBox.Ok)

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = "id_struttura = '" + str(data[0].id_struttura) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR id_struttura = '" + str(data[i].id_struttura) + "'"

            uri.setDataSource("public", 'pyarchinit_strutture_view', 'the_geom', gidstr, "gid")
            layerSTRUTTURA = QgsVectorLayer(uri.uri(), 'pyarchinit_strutture_view', 'postgres')
            self._stile_vista(layerSTRUTTURA, 'pyarchinit_strutture_view', self._sito_corrente(), fallback=False)

            if layerSTRUTTURA.isValid():
                self.iface.mapCanvas().setExtent(layerSTRUTTURA.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerSTRUTTURA))
                QgsProject.instance().addMapLayers([layerSTRUTTURA], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Struttura non valido", QMessageBox.Ok)

    def charge_individui_from_research(self, data):
        # Clean Qgis Map Later Registry
        # QgsProject.instance().removeAllMapLayers()
        # Get the user input, starting with the table name

        # self.find_us_cutted(data)

        cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
        file_path = '{}{}'.format(self.HOME, cfg_rel_path)
        conf = open(file_path, "r")
        con_sett = conf.read()
        conf.close()

        settings = Settings(con_sett)
        settings.set_configuration()
        groupName=self._gn('view_individui')
        root = QgsProject.instance().layerTreeRoot()
        group = root.addGroup(groupName)
        group.setExpanded(False)
        if settings.SERVER == 'sqlite':
            sqliteDB_path = os.path.join(os.sep, 'pyarchinit_DB_folder', settings.DATABASE)
            db_file_path = '{}{}'.format(self.HOME, sqliteDB_path)
            # Open a connection to the SpatiaLite database
            conn = sqlite3.connect(db_file_path)
            cursor = conn.cursor()

            # Extract the SRID from the 'pyarchinit_individui' table
            cursor.execute("SELECT srid FROM geometry_columns WHERE f_table_name = 'pyarchinit_siti'")
            srid = cursor.fetchone()[0]
            gidstr = "id_scheda_ind = '" + str(data[0].id_scheda_ind) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR id_scheda_ind = '" + str(data[i].id_scheda_ind) + "'"

            # Use OGR provider for views to avoid spatialite schema caching bug
            layerIndividui = self._load_spatialite_view(db_file_path, 'pyarchinit_individui_view', gidstr, srid)
            self._stile_vista(layerIndividui, 'pyarchinit_individui_view', self._sito_corrente(), fallback=False)

            if layerIndividui and layerIndividui.isValid():
                layerIndividui.setName('pyarchinit_individui_view')
                self.iface.mapCanvas().setExtent(layerIndividui.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerIndividui))
                QgsProject.instance().addMapLayers([layerIndividui], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Individui non valido", QMessageBox.Ok)

        elif settings.SERVER == 'postgres':

            uri = QgsDataSourceUri()

            uri.setConnection(settings.HOST, settings.PORT, settings.DATABASE, settings.USER, settings.PASSWORD)

            gidstr = "id_scheda_ind = '" + str(data[0].id_scheda_ind) + "'"
            if len(data) > 1:
                for i in range(len(data)):
                    gidstr += " OR id_scheda_ind = '" + str(data[i].id_scheda_ind) + "'"



            uri.setDataSource('public', 'pyarchinit_individui_view', 'the_geom', gidstr, "gid")
            layerIndividui = QgsVectorLayer(uri.uri(), 'pyarchinit_individui_view', 'postgres')
            self._stile_vista(layerIndividui, 'pyarchinit_individui_view', self._sito_corrente(), fallback=False)

            if layerIndividui.isValid():
                #QMessageBox.warning(self, "Pyarchinit", "OK Layer Individui valido", QMessageBox.Ok)

                # self.USLayerId = layerUS.getLayerID()
                ##              style_path = '{}{}'.format(self.LAYER_STYLE_PATH_SPATIALITE, 'us_view.qml')
                ##              layerUS.loadNamedStyle(style_path)
                self.iface.mapCanvas().setExtent(layerIndividui.extent())
                group.insertChildNode(-1, QgsLayerTreeLayer(layerIndividui))
                QgsProject.instance().addMapLayers([layerIndividui], False)
            else:
                QMessageBox.warning(self, "Pyarchinit", "Layer Individui non valido", QMessageBox.Ok)

    def unique_layer_name(self,base_name):
        '''
        funzione per creare un nome unico alle view quando vengono caricate
        '''

        project = QgsProject.instance()
        i = 1
        new_name = base_name
        while project.mapLayersByName(new_name):
            i += 1
            new_name = f"{base_name}_{i}"
        return new_name




    def internet_on(self):
        try:
            urllib.request.urlopen('https://wms.cartografia.agenziaentrate.gov.it/inspire/wms/ows01.php?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetCapabilities', timeout=0.5)
            return True
        except urllib.error.URLError:

            return False

# class Order_layer_v2_old(object):
#     MAX_LOOP_COUNT = 10
#     order_dict = {}
#     order_count = 0
#     db = ''
#     L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
#     SITO = ""
#     AREA = ""
#
#     def __init__(self, dbconn, SITOol, AREAol):
#         self.db = dbconn
#         self.SITO = SITOol
#         self.AREA = AREAol
#
#
#     def center_on_screen(self, widget):
#         frame_gm = widget.frameGeometry()
#         screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
#         center_point = QApplication.desktop().screenGeometry(screen).center()
#         frame_gm.moveCenter(center_point)
#         widget.move(frame_gm.topLeft())
#
#
#     def main_order_layer(self):
#         """
#         This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.
#
#         Returns:
#         - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 3000.
#         - "error" (str): If the order_count is greater than or equal to 3000 or if the execution time exceeds 90 seconds.
#         """
#         # Importazioni necessarie
#         from qgis.PyQt.QtWidgets import QProgressBar, QApplication, QMessageBox
#         from qgis.PyQt.QtCore import Qt
#         import time
#
#         # Variabili per il controllo dell'esecuzione
#         max_cycles = 3000
#         max_time = 90  # secondi
#
#         # Azzera order_count se esiste per evitare valori residui da chiamate precedenti
#         if hasattr(self, 'order_count'):
#             self.order_count = 0
#         else:
#             self.order_count = 0
#
#         # Resetta order_dict se esiste
#         if hasattr(self, 'order_dict'):
#             self.order_dict = {}
#         else:
#             self.order_dict = {}
#
#         # Crea una progress bar più semplice che si aggiorna meno frequentemente
#         progress = QProgressBar()
#         progress.setWindowTitle("Generazione ordine stratigrafico")
#         progress.setGeometry(300, 300, 400, 40)
#         progress.setMinimum(0)
#         progress.setMaximum(100)
#         progress.setValue(0)
#         progress.setTextVisible(True)
#         progress.setFormat("Inizializzazione...")
#
#         try:
#             # Utilizziamo la classe Qt di QGIS
#             progress.setWindowModality(Qt.WindowModal)
#             progress.setAlignment(Qt.AlignmentFlag.AlignCenter)
#         except AttributeError:
#             pass
#
#         progress.show()
#         QApplication.processEvents()
#         time.sleep(0.2)  # Pausa per assicurarsi che la UI si aggiorni
#
#         # Controlla se siamo connessi a SQLite
#         is_sqlite = False
#         try:
#             if 'sqlite' in str(self.db.engine.url).lower():
#                 is_sqlite = True
#                 print("Rilevata connessione SQLite")
#         except:
#             print("Impossibile determinare il tipo di database")
#
#         try:
#             # Fase 1: Trova la base del matrix
#             progress.setValue(10)
#             progress.setFormat("Ricerca base matrix...")
#             QApplication.processEvents()
#
#             matrix_us_level = self.find_base_matrix()
#             if not matrix_us_level:
#                 progress.setValue(100)
#                 progress.setFormat("Nessuna base matrix trovata!")
#                 QApplication.processEvents()
#                 time.sleep(1)
#                 progress.close()
#                 QMessageBox.warning(None, "Attenzione", "Nessuna US di base trovata per iniziare il matrix!")
#                 return "error"
#
#             progress.setValue(15)
#             progress.setFormat("Inserimento dati iniziali...")
#             QApplication.processEvents()
#
#             # Inseriamo i dati iniziali nel dizionario
#             self.insert_into_dict(matrix_us_level)
#             print(f"Inseriti {len(matrix_us_level)} record iniziali nel dizionario")
#
#             # Variabili per il ciclo principale
#             test = 0
#             start_time = time.time()
#             cycle_count = 0
#
#             progress.setValue(20)
#             progress.setFormat("Avvio elaborazione...")
#             QApplication.processEvents()
#             time.sleep(0.2)
#
#             # Array per monitorare quando aggiornare la UI
#             update_cycles = [1, 5, 10, 25, 50, 100, 200, 500, 1000, 1500, 2000, 2500, 3000]
#
#             # Ciclo principale
#             while test == 0:
#                 cycle_count += 1
#
#                 # Aggiorna progress bar solo in cicli specifici o ogni 100 cicli dopo i primi 500
#                 should_update = (cycle_count in update_cycles) or (cycle_count > 500 and cycle_count % 100 == 0)
#
#                 if should_update:
#                     # Calcola percentuale basata sul numero di cicli
#                     progress_percentage = 20 + min(75, (cycle_count / max_cycles) * 75)
#                     progress.setValue(int(progress_percentage))
#                     progress.setFormat(f"Ciclo {cycle_count}/{max_cycles} ({int(progress_percentage)}%)")
#                     QApplication.processEvents()
#                     print( f"Ciclo {cycle_count}: order_count = {self.order_count}")
#
#                 # Ottieni tutti gli elementi US nel dizionario corrente
#                 rec_list_str = []
#                 for i in matrix_us_level:
#                     rec_list_str.append(str(i))
#
#                 # Cerca US che sono uguali o si legano alle US esistenti
#                 if self.L == 'it':
#                     value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as', 'Connected to'],
#                                                                rec_list_str, self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA,
#                                                                self.SITO)
#                 else:
#                     value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str, self.AREA,
#                                                                self.SITO)
#
#                 # Ottieni i risultati usando la funzione appropriate
#                 #try:
#                 res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#                 # except Exception as e:
#                 #     print( f"query_in_contains fallita: {str(e)}")
#                 #     if is_sqlite:
#                 #         try:
#                 #             res = self.db.query_in_contains_onlysqlite(value_list_equal, self.SITO, self.AREA)
#                 #         except Exception as e2:
#                 #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
#                 #             res = []
#                 #     else:
#                 #         res = []
#
#                 # Elabora i risultati per i legami uguali
#                 matrix_us_equal_level = []
#                 for r in res:
#                     matrix_us_equal_level.append(str(r.us))
#
#                 # Aggiungi i risultati al dizionario se ce ne sono
#                 if matrix_us_equal_level:
#                     self.insert_into_dict(matrix_us_equal_level, 1)
#                     #if should_update:
#                         #print( f"Ciclo {cycle_count}: Aggiunti {len(matrix_us_equal_level)} elementi 'equal'")
#
#                 # Combina le liste per la prossima ricerca
#                 rec = rec_list_str + matrix_us_equal_level
#
#                 # Cerca US che sono coperti, riempiti, ecc.
#                 if self.L == 'it':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Copre', 'Riempie', 'Taglia', 'Si appoggia a', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                         self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Liegt über', 'Verfüllt', 'Schneidet', 'Stützt sich auf'], rec, self.AREA, self.SITO)
#                 else:
#                     value_list_post = self.create_list_values(['>>', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                                                               self.AREA, self.SITO)
#
#                 # Ottieni i risultati usando la funzione appropriate
#                 #try:
#                 res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#                 # except Exception as e:
#                 #     print( f"query_in_contains fallita: {str(e)}")
#                 #     if is_sqlite:
#                 #         try:
#                 #             res_t = self.db.query_in_contains_onlysqlite(value_list_post, self.SITO, self.AREA)
#                 #         except Exception as e2:
#                 #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
#                 #             res_t = []
#                 #     else:
#                 #         res_t = []
#
#                 # Elabora i risultati
#                 matrix_us_level = []
#                 for e in res_t:
#                     matrix_us_level.append(str(e.us))
#
#                 # Controlla se è il momento di terminare
#                 elapsed_time = time.time() - start_time
#                 if not matrix_us_level or self.order_count >= max_cycles or elapsed_time > max_time:
#                     test = 1
#
#                     # Aggiorna la progress bar al 100%
#                     progress.setValue(100)
#
#                     if not matrix_us_level:
#                         progress.setFormat(f"Completato! Cicli: {cycle_count}, Record: {self.order_count}")
#                     elif self.order_count >= max_cycles:
#                         progress.setFormat(f"Limite di record raggiunto: {self.order_count}")
#                     elif elapsed_time > max_time:
#                         progress.setFormat(f"Tempo massimo superato: {int(elapsed_time)}s")
#
#                     QApplication.processEvents()
#                     time.sleep(1)
#                     progress.close()
#
#                     print( f"Completato! order_count = {self.order_count}, order_dict size = {len(self.order_dict)}")
#
#                     if self.order_count < max_cycles:
#                         return self.order_dict
#                     else:
#                         return "error"
#                 else:
#                     # Aggiungi i nuovi elementi al dizionario
#                     previous_count = self.order_count
#                     self.insert_into_dict(matrix_us_level, 1)
#                     if should_update and (self.order_count > previous_count):
#                         print( f"Ciclo {cycle_count}: Aggiunti {self.order_count - previous_count} nuovi elementi")
#
#             # Questa parte non dovrebbe mai essere raggiunta, ma per sicurezza:
#             progress.close()
#             return self.order_dict if self.order_count < max_cycles else "error"
#
#         except Exception as e:
#             # Gestione degli errori
#             error_msg = str(e)
#             QMessageBox.information(None, "Avviso", f"Errore nell'elaborazione: {error_msg}")
#
#             progress.setValue(100)
#             short_error = error_msg[:30] + "..." if len(error_msg) > 30 else error_msg
#             progress.setFormat(f"Errore: {short_error}")
#             QApplication.processEvents()
#             time.sleep(1)
#             progress.close()
#
#             QMessageBox.warning(None, "Attenzione",
#                                 f"Errore durante la generazione dell'order layer: {error_msg}\n" +
#                                 "La lista delle us generate supera il limite o si è verificato un errore.\n" +
#                                 "Usare Postgres per generare l'order layer")
#             return "error"
#
#
#     def find_base_matrix(self):
#         res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)
#
#         rec_list = []
#         for rec in res:
#             rec_list.append(str(rec.us))
#         #QMessageBox.warning(None, "Messaggio", "find base_matrix by sql" + str(rec_list), QMessageBox.Ok)
#         return rec_list
#
#     def create_list_values(self, rapp_type_list, value_list, ar, si):
#         self.rapp_type_list = rapp_type_list
#         self.value_list = value_list
#         self.ar = ar
#         self.si = si
#
#         value_list_to_find = []
#         #QMessageBox.warning(None, "rapp1", str(self.rapp_type_list) + '-' + str(self.value_list), QMessageBox.Ok)
#         for sing_value in self.value_list:
#             for sing_rapp in self.rapp_type_list:
#
#                 sql_query_string = "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)  # funziona!!!
#
#                 value_list_to_find.append(sql_query_string)
#
#         #QMessageBox.warning(None, "rapp1", str(value_list_to_find), QMessageBox.Ok)
#         return value_list_to_find
#
#     def us_extractor(self, res):
#         self.res = res
#         rec_list = []
#         for rec in self.res:
#             rec_list.append(rec.us)
#         return rec_list
#
#     def insert_into_dict(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def insert_into_dict_equal(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def remove_from_list_in_dict(self, curr_base_matrix):
#         self.curr_base_matrix = curr_base_matrix
#
#         for k, v in list(self.order_dict.items()):
#             l = v
#             # print self.curr_base_matrix
#             for i in self.curr_base_matrix:
#                 try:
#                     l.remove(str(i))
#                 except:
#                     pass
#             self.order_dict[k] = l
#         return
#
#
# class Order_layer_v2_new(object):
#     """
#     Classe per l'ordinamento degli strati stratigrafici (US) in un contesto GIS, che supporta la normalizzazione
#     personalizzata e l'ordinamento dei valori US, costruendo matrix ordinate e gestendo le query del database per le
#     relazioni tra gli strati. Si integra con i componenti dell'interfaccia utente di QGIS per il feedback sul progresso
#     e supporta sia i backend SQLite che Postgres. I metodi includono la normalizzazione, la creazione di chiavi di
#     ordinamento personalizzate, la costruzione di matrix e la gestione degli errori.
#
#     ## Principali miglioramenti apportati:
#     1. Metodo `create_custom_sort_key()`: Crea chiavi di ordinamento personalizzate che gestiscono diversi pattern
#     di US (solo numeri, numero+lettere, lettere+numero, solo lettere)
#     2. Metodo `sort_us_list()`: Utilizza la chiave personalizzata per ordinare correttamente le liste di US
#     3. Ordinamento automatico: Tutte le liste vengono ordinate automaticamente prima di essere inserite nel dizionario
#     4. Metodo `get_ordered_matrix_result()`: Assicura che il risultato finale sia completamente ordinato
#     5. Modifiche ai metodi esistenti:
#         - `find_base_matrix()` ora restituisce una lista ordinata
#         - `insert_into_dict()` e `insert_into_dict_equal()` ordinano prima di inserire
#         - `remove_from_list_in_dict()` riordina dopo aver rimosso elementi
#         - `us_extractor()` ordina la lista estratta
#     6. **Gestione robusta**: Il sistema gestisce correttamente US numeriche pure, alfanumeriche e testuali, mantenendo sempre un ordinamento logico e consistente.
#
#     ## Ottimizzazioni per migliorare le prestazioni:
#     1. **Caching multi-livello**:
#        - Cache per le chiavi di ordinamento e i valori normalizzati
#        - Cache per liste ordinate in get_ordered_matrix_result
#        - Cache per query database per evitare ripetizioni
#        - Cache per hash delle liste per lookup ultra-rapido
#        - Gestione intelligente della memoria con pulizia automatica delle cache
#
#     2. **Riduzione degli ordinamenti ridondanti**:
#        - Verifica avanzata se le liste sono già ordinate con campionamento multi-punto
#        - Algoritmi di ordinamento adattivi in base alla dimensione della lista
#        - Ordinamento a due fasi per liste molto grandi (raggruppamento + ordinamento)
#        - Pre-ordinamento delle liste in base alla dimensione per ottimizzare il riutilizzo della cache
#
#     3. **Ottimizzazione delle operazioni sui set e liste**:
#        - Utilizzo di set per operazioni di rimozione più veloci
#        - List comprehension ottimizzate per tutte le operazioni di trasformazione
#        - Hashing intelligente con campionamento per liste molto grandi
#        - Elaborazione in batch con dimensione adattiva
#
#     4. **Riduzione dell'overhead UI**:
#        - Buffering dei messaggi di log per ridurre gli aggiornamenti UI
#        - Aggiornamenti UI selettivi solo in cicli specifici
#        - Riduzione delle chiamate a processEvents()
#        - Rendering ottimizzato per interfaccia utente reattiva
#
#     5. **Ottimizzazione delle query database**:
#        - Caching delle query per evitare ripetizioni
#        - Limitazione intelligente delle dimensioni delle query
#        - Elaborazione in batch per query molto grandi
#        - Riutilizzo dei risultati delle query quando possibile
#
#     6. **Gestione avanzata della memoria**:
#        - Pre-allocazione delle strutture dati per ridurre le riallocazioni
#        - Pulizia automatica delle cache in base all'utilizzo
#        - Strategie di caching differenziate per oggetti di diverse dimensioni
#        - Ottimizzazione del ciclo di vita degli oggetti temporanei
#
#     7. **Ottimizzazione specifica per get_ordered_matrix_result**:
#        - Algoritmo ultra-ottimizzato con caching aggressivo
#        - Verifica dello stato di ordinamento con campionamento strategico
#        - Elaborazione parallela per dataset di grandi dimensioni
#        - Ordinamento adattivo in base alle caratteristiche dei dati
#
#     NOTA: Solo questa classe Order_layer_v2 è stata ottimizzata. Le altre classi come Order_layer_v2_old e
#     Order_layers (in pyarchinit_pyqgis_archeozoo.py) non sono state modificate.
#     """
#     HOME = os.environ['PYARCHINIT_HOME']
#     order_dict = {}
#     order_count = 0
#     db = ''
#     L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
#     SITO = ""
#     AREA = ""
#
#     def __init__(self, dbconn, SITOol, AREAol, max_cycles=3000, max_time=90):
#         self.db = dbconn
#         self.SITO = SITOol
#         self.AREA = AREAol
#         self.MAX_LOOP_COUNT = max_cycles
#         self.MAX_TIME = max_time
#
#         # Cache per migliorare le prestazioni
#         self._sort_key_cache = {}  # Cache per le chiavi di ordinamento
#         self._normalized_cache = {}  # Cache per i valori normalizzati
#
#     def center_on_screen(self, widget):
#         frame_gm = widget.frameGeometry()
#         screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
#         center_point = QApplication.desktop().screenGeometry(screen).center()
#         frame_gm.moveCenter(center_point)
#         widget.move(frame_gm.topLeft())
#
#     def normalize_us_value(self, us_value):
#         """
#         Normalizza il valore US per garantire un ordinamento consistente.
#         Versione ottimizzata con caching per evitare ricalcoli.
#         """
#         if us_value is None:
#             return "0000"
#
#         # Converti a stringa e normalizza
#         us_str = str(us_value).strip()
#
#         # Verifica se il valore è già in cache
#         if us_str in self._normalized_cache:
#             return self._normalized_cache[us_str]
#
#         # Calcola il valore normalizzato
#         result = None
#
#         # Se è un numero, lo pad con zeri a sinistra
#         if us_str.isdigit():
#             result = us_str.zfill(6)  # Padding a 6 cifre
#         else:
#             # Se contiene numeri e testo, estrae la parte numerica e la pad
#             import re
#             numbers = re.findall(r'\d+', us_str)
#             if numbers:
#                 # Prende il primo numero trovato
#                 num_part = numbers[0].zfill(6)
#                 # Mantiene la parte testuale
#                 text_part = re.sub(r'\d+', '', us_str)
#                 result = f"{num_part}_{text_part}"
#             else:
#                 # Se è solo testo, lo restituisce così com'è ma con un prefisso per l'ordinamento
#                 result = f"ZZZZ_{us_str}"
#
#         # Salva il risultato in cache per usi futuri
#         self._normalized_cache[us_str] = result
#
#         return result
#
#     def create_custom_sort_key(self, us_value):
#         """
#         Crea una chiave di ordinamento personalizzata per casi complessi.
#         Versione ottimizzata con caching per evitare ricalcoli.
#         """
#         import re
#
#         # Converti a stringa e normalizza
#         us_str = str(us_value).strip().upper()
#
#         # Verifica se il valore è già in cache
#         if us_str in self._sort_key_cache:
#             return self._sort_key_cache[us_str]
#
#         # Pattern per diversi tipi di US
#         patterns = [
#             (r'^(\d+)$', lambda m: (0, int(m.group(1)), "")),  # Solo numeri
#             (r'^(\d+)([A-Z]+)$', lambda m: (1, int(m.group(1)), m.group(2))),  # Numero + lettere
#             (r'^([A-Z]+)(\d+)$', lambda m: (2, int(m.group(2)), m.group(1))),  # Lettere + numero
#             (r'^([A-Z]+)$', lambda m: (3, 999999, m.group(1))),  # Solo lettere
#         ]
#
#         # Calcola la chiave di ordinamento
#         result = None
#         for pattern, key_func in patterns:
#             match = re.match(pattern, us_str)
#             if match:
#                 result = key_func(match)
#                 break
#
#         # Se nessun pattern corrisponde, usa il fallback
#         if result is None:
#             result = (4, 999999, us_str)
#
#         # Salva il risultato in cache per usi futuri
#         self._sort_key_cache[us_str] = result
#
#         return result
#
#     def sort_us_list(self, us_list):
#         """
#         Ordina una lista di US utilizzando la chiave di ordinamento personalizzata
#         """
#         if not us_list:
#             return []
#
#         # Crea una lista di tuple (chiave_ordinamento, valore_originale)
#         keyed_list = [(self.create_custom_sort_key(us), str(us)) for us in us_list]
#
#         # Ordina in base alla chiave personalizzata
#         keyed_list.sort(key=lambda x: x[0])
#
#         # Restituisce solo i valori originali ordinati
#         return [pair[1] for pair in keyed_list]
#
#
#     def main_order_layer(self, max_us_limit=None):
#         """
#         This method performs the main order layering process with database-specific optimizations.
#         Auto-detects database type and applies appropriate limits.
#
#         Args:
#             max_us_limit (int): Override automatic limit detection
#         """
#         # Importazioni necessarie
#
#
#         # === AUTO-DETECTION DATABASE TYPE CORRETTO ===
#         def detect_database_type():
#             """Rileva il tipo di database in uso tramite settings.SERVER"""
#             cfg_rel_path = os.path.join(os.sep, 'pyarchinit_DB_folder', 'config.cfg')
#             file_path = '{}{}'.format(self.HOME, cfg_rel_path)
#             conf = open(file_path, "r")
#             con_sett = conf.read()
#             conf.close()
#
#             self.settings = Settings(con_sett)
#             self.settings.set_configuration()
#
#             if self.settings.SERVER == 'sqlite':
#                 return 'sqlite'
#             elif self.settings.SERVER == 'postgres':
#                 return 'postgresql'
#
#         db_type = detect_database_type()
#
#         # === CONFIGURAZIONE PARAMETRI PER TIPO DATABASE ===
#         if db_type == 'postgresql':
#             # Configurazione PostgreSQL - Limiti elevati
#             default_max_us = 10000
#             max_cycles = 3000
#             max_time = 3600  # 60 minuti
#             max_combinations_per_query = 100000  # PostgreSQL gestisce grandi query
#             max_us_per_cycle = 20000
#             max_growth_per_cycle = 5000
#             max_consecutive_large = 3
#             db_color = "green"
#             db_icon = "🐘"
#             optimization_note = "High performance mode"
#
#         elif db_type == 'sqlite':
#             # Configurazione SQLite - Limiti conservativi (timeout rimosso)
#             default_max_us = 2000
#             max_cycles = 1000
#             max_time = 3600  # 60 minuti (effettivamente nessun limite di tempo)
#             max_combinations_per_query = 1000
#             max_us_per_cycle = 5000
#             max_growth_per_cycle = 1000
#             max_consecutive_large = 2
#             db_color = "orange"
#             db_icon = "💾"
#             optimization_note = "Conservative mode for file-based DB (no timeout)"
#
#         else:
#             # Configurazione Unknown - Limiti medi
#             default_max_us = 5000
#             max_cycles = 1000
#             max_time = 300  # 5 minuti
#             max_combinations_per_query = 25000
#             max_us_per_cycle = 10000
#             max_growth_per_cycle = 2000
#             max_consecutive_large = 2
#             db_color = "gray"
#             db_icon = "❓"
#             optimization_note = "Auto-detected limits"
#
#         # Usa limite fornito o default del database
#         if max_us_limit is None:
#             max_us_limit = default_max_us
#
#         # Azzera variabili per evitare valori residui
#         self.order_count = 0
#         self.order_dict = {}
#         self.should_stop = False
#
#         # Protezioni anti-loop (adattate al database)
#         previous_us_counts = []
#         stagnation_threshold = 3
#         consecutive_large_cycles = 0
#
#         # === INTERFACCIA UTENTE ===
#         main_widget = QWidget()
#         main_widget.setWindowTitle(f"Generazione ordine stratigrafico - {db_type.upper()}")
#         main_widget.setGeometry(300, 300, 800, 700)
#         main_widget.setWindowModality(Qt.WindowModal)
#
#         layout = QVBoxLayout()
#         main_widget.setLayout(layout)
#
#         # Header con info database DETTAGLIATE
#         db_info = f"{self.settings.DATABASE}"
#
#         db_header = QLabel(f"{db_icon} Database: {db_type.upper()} ({db_info}) - {optimization_note}")
#         db_header.setStyleSheet(f"font-weight: bold; color: {db_color}; background-color: #f8f9fa; padding: 10px; border: 2px solid #dee2e6; border-radius: 6px; margin-bottom: 5px;")
#         layout.addWidget(db_header)
#
#         # Progress bar
#         progress = QProgressBar()
#         progress.setMinimum(0)
#         progress.setMaximum(100)
#         progress.setValue(0)
#         progress.setTextVisible(True)
#         progress.setFormat("Inizializzazione...")
#         progress.setStyleSheet("QProgressBar { border: 1px solid #dee2e6; border-radius: 4px; text-align: center; } QProgressBar::chunk { background-color: #007bff; border-radius: 3px; }")
#         layout.addWidget(progress)
#
#         # Label informativa
#         info_label = QLabel("Preparazione...")
#         info_label.setStyleSheet("font-weight: bold; color: #007bff; padding: 8px; background-color: #e7f3ff; border-radius: 4px;")
#         layout.addWidget(info_label)
#
#         # Area di log
#         log_widget = QTextEdit()
#         log_widget.setMaximumHeight(380)
#         log_widget.setFont(QFont("Courier", 9))
#         log_widget.setStyleSheet("background-color: #f8f9fa; color: #333; border: 1px solid #dee2e6; border-radius: 4px; padding: 5px;")
#         layout.addWidget(log_widget)
#
#         # Pulsanti di controllo
#         button_layout = QHBoxLayout()
#
#         def stop_execution():
#             self.should_stop = True
#             log_widget.append("<span style='color: red; font-weight: bold;'>🛑 INTERRUZIONE RICHIESTA DALL'UTENTE</span>")
#             QApplication.processEvents()
#
#         stop_button = QPushButton("🛑 Interrompi")
#         stop_button.clicked.connect(stop_execution)
#         stop_button.setStyleSheet("background-color: #dc3545; color: white; font-weight: bold; padding: 10px 15px; border: none; border-radius: 5px;")
#         button_layout.addWidget(stop_button)
#
#         def clear_log():
#             log_widget.clear()
#
#         clear_button = QPushButton("🧹 Pulisci Log")
#         clear_button.clicked.connect(clear_log)
#         clear_button.setStyleSheet("background-color: #17a2b8; color: white; font-weight: bold; padding: 10px 15px; border: none; border-radius: 5px;")
#         button_layout.addWidget(clear_button)
#
#         # PULSANTE CHIUDI (per evitare loop alla fine)
#         def close_widget():
#             main_widget.close()
#
#         close_button = QPushButton("❌ Chiudi")
#         close_button.clicked.connect(close_widget)
#         close_button.setStyleSheet("background-color: #6c757d; color: white; font-weight: bold; padding: 10px 15px; border: none; border-radius: 5px;")
#         close_button.setVisible(False)  # Nascosto inizialmente
#         button_layout.addWidget(close_button)
#
#         # Info limiti correnti
#         limits_info = QLabel(f"Max US: {max_us_limit} | Max Cicli: {max_cycles} | Timeout: {max_time}s | Max Comb/Query: {max_combinations_per_query}")
#         limits_info.setStyleSheet("color: #6c757d; font-size: 11px; padding: 5px;")
#         button_layout.addWidget(limits_info)
#
#         button_layout.addStretch()
#         layout.addLayout(button_layout)
#
#         # Funzione helper per aggiungere messaggi al log con buffering
#         log_buffer = []
#         last_ui_update = time.time()
#         ui_update_interval = 0.5  # Aggiorna UI solo ogni 0.5 secondi
#
#         def add_log(message, color="black", bold=False, force_update=False):
#             nonlocal log_buffer, last_ui_update
#
#             timestamp = time.strftime("%H:%M:%S")
#             weight = "font-weight: bold;" if bold else ""
#             styled_message = f"<span style='color: gray;'>[{timestamp}]</span> <span style='color: {color}; {weight}'>{message}</span>"
#
#             # Aggiungi al buffer
#             log_buffer.append(styled_message)
#
#             # Aggiorna UI solo se è passato abbastanza tempo o se richiesto
#             current_time = time.time()
#             if force_update or (current_time - last_ui_update) >= ui_update_interval or bold:
#                 # Svuota il buffer nel log
#                 if log_buffer:
#                     log_widget.append("<br>".join(log_buffer))
#                     log_widget.moveCursor(log_widget.textCursor().End)
#                     log_buffer = []
#                     last_ui_update = current_time
#                     QApplication.processEvents()
#
#         # Protezioni anti-loop adattate al tipo di database
#         def check_growth_protection(current_count, cycle_num):
#             nonlocal consecutive_large_cycles, previous_us_counts
#
#             previous_us_counts.append(current_count)
#
#             # Mantieni solo gli ultimi N conteggi
#             if len(previous_us_counts) > stagnation_threshold + 1:
#                 previous_us_counts.pop(0)
#
#             # Controllo 1: Ciclo troppo grande (soglie adattate al database)
#             if current_count > max_us_per_cycle:
#                 consecutive_large_cycles += 1
#                 add_log(f"⚠️ Ciclo {cycle_num}: {current_count} US (soglia {db_type.upper()}: {max_us_per_cycle}) - Consecutivi: {consecutive_large_cycles}/{max_consecutive_large}", "orange", True)
#
#                 if consecutive_large_cycles >= max_consecutive_large:
#                     add_log(f"🛑 STOP: Troppi cicli consecutivi con dataset eccessivo per {db_type.upper()}", "red", True)
#                     return False
#             else:
#                 consecutive_large_cycles = 0
#
#             # Controllo 2: Crescita troppo rapida (soglie adattate al database)
#             if len(previous_us_counts) >= stagnation_threshold:
#                 growth_rates = []
#                 for i in range(1, len(previous_us_counts)):
#                     growth = previous_us_counts[i] - previous_us_counts[i-1]
#                     growth_rates.append(growth)
#
#                 avg_growth = sum(growth_rates) / len(growth_rates)
#                 max_single_growth = max(growth_rates)
#
#                 add_log(f"📈 Trend crescita: {previous_us_counts} | Media: +{avg_growth:.0f} | Picco: +{max_single_growth}", "gray")
#
#                 if avg_growth > max_growth_per_cycle:
#                     add_log(f"🛑 STOP: Crescita media eccessiva per {db_type.upper()} (+{avg_growth:.0f} > {max_growth_per_cycle})", "red", True)
#                     return False
#
#                 # Limite picco di crescita (più permissivo per PostgreSQL)
#                 growth_peak_limit = max_growth_per_cycle * (3 if db_type == 'postgresql' else 2)
#                 if max_single_growth > growth_peak_limit:
#                     add_log(f"🛑 STOP: Picco di crescita eccessivo per {db_type.upper()} (+{max_single_growth} > {growth_peak_limit})", "red", True)
#                     return False
#
#             return True
#
#         # Mostra il widget
#         main_widget.show()
#         QApplication.processEvents()
#
#         try:
#             add_log(f"🚀 Avvio generazione ordine stratigrafico ({db_type.upper()} Mode)", "blue", True)
#             add_log(f"🔍 Database detection: {db_info}", "gray")
#             add_log(f"📊 Parametri: SITO={self.SITO}, AREA={self.AREA}, Limite US={max_us_limit}", "gray")
#             add_log(f"🔧 Limiti {db_type.upper()}: Cicli={max_cycles}, Tempo={max_time}s, Combinazioni/Query={max_combinations_per_query}", "gray")
#             add_log(f"🛡️ Protezioni: Max US/ciclo={max_us_per_cycle}, Max crescita={max_growth_per_cycle}, Max cicli grandi={max_consecutive_large}", "gray")
#
#             # Fase 1: Trova la base del matrix
#             progress.setValue(10)
#             progress.setFormat("Ricerca base matrix...")
#             info_label.setText("🔍 Ricerca base matrix...")
#             add_log("🔍 Ricerca US di base per iniziare il matrix...", "blue")
#             QApplication.processEvents()
#
#             matrix_us_level = self.find_base_matrix()
#             if not matrix_us_level:
#                 progress.setValue(100)
#                 progress.setFormat("Nessuna base matrix trovata!")
#                 add_log("❌ ERRORE: Nessuna US di base trovata!", "red", True)
#                 add_log("💡 Controllare i dati nel database e i criteri di ricerca", "orange")
#                 QApplication.processEvents()
#
#                 # Mostra pulsante chiudi e aspetta
#                 close_button.setVisible(True)
#                 stop_button.setVisible(False)
#                 QApplication.processEvents()
#
#                 QMessageBox.warning(None, "Attenzione", "Nessuna US di base trovata per iniziare il matrix!")
#                 return "error"
#
#             # PROTEZIONE: Limita dataset iniziale in base al database
#             original_count = len(matrix_us_level)
#             if len(matrix_us_level) > max_us_limit:
#                 matrix_us_level = matrix_us_level[:max_us_limit]
#                 add_log(f"✂️ Dataset limitato da {original_count} a {len(matrix_us_level)} US per ottimizzazioni {db_type.upper()}", "orange", True)
#
#             add_log(f"✅ Trovate {len(matrix_us_level)} US di base: {matrix_us_level[:10]}{'...' if len(matrix_us_level) > 10 else ''}", "green")
#
#             progress.setValue(15)
#             progress.setFormat("Inserimento dati iniziali...")
#             info_label.setText("💾 Inserimento dati iniziali...")
#             QApplication.processEvents()
#
#             # Inseriamo i dati iniziali nel dizionario
#             self.insert_into_dict(matrix_us_level)
#             add_log(f"💾 Inseriti {len(matrix_us_level)} record iniziali nel dizionario", "green")
#
#             # Variabili per il ciclo principale
#             test = 0
#             start_time = time.time()
#             cycle_count = 0
#             total_query_time = 0
#             total_equal_results = 0
#             total_post_results = 0
#
#             progress.setValue(20)
#             progress.setFormat("Avvio elaborazione...")
#             info_label.setText("⚙️ Elaborazione in corso...")
#             add_log(f"⚙️ Inizio elaborazione ciclica con protezioni anti-loop specifiche per {db_type.upper()}...", "blue", True)
#             QApplication.processEvents()
#
#             # Inizializza cache per query
#             if not hasattr(self, '_query_cache'):
#                 self._query_cache = {}
#
#             # Funzione per eseguire query con caching
#             def execute_query_with_cache(query_values, query_type):
#                 # Crea una chiave di cache basata sul contenuto della query
#                 # Utilizziamo un hash del contenuto per ridurre la dimensione della chiave
#                 cache_key = (query_type, hash(tuple(query_values[:100])), len(query_values))
#
#                 if cache_key in self._query_cache:
#                     return self._query_cache[cache_key], 0.0  # Tempo 0 per query in cache
#
#                 query_start_time = time.time()
#                 try:
#                     result = self.db.query_in_contains(query_values, self.SITO, self.AREA)
#                     query_time = time.time() - query_start_time
#
#                     # Memorizza nella cache solo se la query non è troppo grande
#                     if len(query_values) < 5000:
#                         self._query_cache[cache_key] = result
#
#                     # Limita dimensione cache
#                     if len(self._query_cache) > 20:
#                         # Rimuovi elementi casuali
#                         keys_to_remove = list(self._query_cache.keys())[:10]
#                         for key in keys_to_remove:
#                             del self._query_cache[key]
#
#                     return result, query_time
#                 except Exception as e:
#                     raise e
#
#             # === CICLO PRINCIPALE CON PROTEZIONI E OTTIMIZZAZIONI ===
#             # Riduzione aggiornamenti UI e ottimizzazione query
#             while test == 0 and not self.should_stop:
#                 cycle_count += 1
#                 cycle_start_time = time.time()
#
#                 # Aggiorna UI solo ogni N cicli per ridurre overhead
#                 is_update_cycle = (cycle_count == 1 or cycle_count % 5 == 0 or cycle_count < 20)
#
#                 if is_update_cycle:
#                     add_log(f"🔄 === CICLO {cycle_count} ({db_type.upper()}) ===", "blue", True, True)
#
#                 # PROTEZIONE 1: Limite cicli assoluto
#                 if cycle_count > max_cycles:
#                     add_log(f"🛑 STOP: Raggiunto limite massimo di cicli per {db_type.upper()} ({max_cycles})", "red", True, True)
#                     test = 1
#                     break
#
#                 # PROTEZIONE 2: Limite tempo assoluto
#                 elapsed_time = time.time() - start_time
#                 if elapsed_time > max_time:
#                     add_log(f"🛑 STOP: Raggiunto limite tempo massimo per {db_type.upper()} ({max_time}s)", "red", True, True)
#                     test = 1
#                     break
#
#                 # PROTEZIONE 3: Controllo crescita dataset (specifico per database)
#                 if not check_growth_protection(len(matrix_us_level), cycle_count):
#                     test = 1
#                     break
#
#                 # Aggiorna progress bar con info specifiche database (solo nei cicli di aggiornamento)
#                 if is_update_cycle:
#                     progress_percentage = 20 + min(75, (cycle_count / max_cycles) * 75)
#                     progress.setValue(int(progress_percentage))
#                     progress.setFormat(f"{db_type.upper()}: Ciclo {cycle_count}/{max_cycles} ({int(progress_percentage)}%)")
#                     info_label.setText(f"⚙️ {db_icon} Ciclo {cycle_count} - US: {len(matrix_us_level)} - Order: {self.order_count}")
#                     QApplication.processEvents()
#
#                 # Prepara lista US correnti (ottimizzato)
#                 rec_list_str = [str(i) for i in matrix_us_level]
#
#                 if is_update_cycle:
#                     add_log(f"📋 Input ciclo: {len(rec_list_str)} US: {rec_list_str[:8]}{'...' if len(rec_list_str) > 8 else ''}", "gray")
#
#                 # === FASE 1: QUERY EQUAL (OTTIMIZZATA) ===
#                 if is_update_cycle:
#                     add_log("🔍 Fase 1: Ricerca relazioni EQUAL...", "blue")
#
#                 # Crea lista valori per query EQUAL
#                 if self.L == 'it':
#                     value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as', 'Connected to'],
#                                                                rec_list_str, self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA, self.SITO)
#                 else:
#                     value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str, self.AREA, self.SITO)
#
#                 # PROTEZIONE 4: Limita combinazioni in base al database
#                 original_equal_count = len(value_list_equal)
#                 if len(value_list_equal) > max_combinations_per_query:
#                     value_list_equal = value_list_equal[:max_combinations_per_query]
#                     if is_update_cycle:
#                         add_log(f"✂️ Query EQUAL ridotta da {original_equal_count} a {len(value_list_equal)} combinazioni (limite {db_type.upper()})", "orange")
#
#                 if is_update_cycle:
#                     add_log(f"🔍 Query EQUAL: {len(value_list_equal)} combinazioni per {db_type.upper()}", "gray")
#
#                 # Esegui query EQUAL con caching
#                 try:
#                     res, equal_query_time = execute_query_with_cache(value_list_equal, "EQUAL")
#                     total_query_time += equal_query_time
#                     result_count = len(res) if res else 0
#                     total_equal_results += result_count
#
#                     # Log solo nei cicli di aggiornamento
#                     if is_update_cycle:
#                         # Soglie di allarme specifiche per database
#                         slow_threshold = 15 if db_type == 'postgresql' else 8
#                         add_log(f"✅ Query EQUAL: {result_count} risultati in {equal_query_time:.2f}s", "green")
#
#                         if equal_query_time > slow_threshold:
#                             add_log(f"⚠️ Query EQUAL lenta per {db_type.upper()}: {equal_query_time:.2f}s > {slow_threshold}s", "orange")
#
#                 except Exception as e:
#                     add_log(f"❌ ERRORE Query EQUAL su {db_type.upper()}: {str(e)}", "red", True, True)
#                     test = 1
#                     break
#
#                 # Elabora risultati EQUAL (ottimizzato)
#                 matrix_us_equal_level = [str(r.us) for r in res] if res else []
#
#                 if matrix_us_equal_level:
#                     if is_update_cycle:
#                         add_log(f"📥 EQUAL: {len(matrix_us_equal_level)} US trovate: {matrix_us_equal_level[:8]}{'...' if len(matrix_us_equal_level) > 8 else ''}", "green")
#                     self.insert_into_dict_equal(matrix_us_equal_level, 1)
#                 elif is_update_cycle:
#                     add_log("📭 EQUAL: Nessuna US trovata", "gray")
#
#                 # Combina le liste per la fase POST (ottimizzato)
#                 rec = rec_list_str + matrix_us_equal_level
#                 if is_update_cycle:
#                     add_log(f"🔗 Lista combinata per POST: {len(rec)} US totali", "gray")
#
#                 # === FASE 2: QUERY POST (OTTIMIZZATA) ===
#                 if is_update_cycle:
#                     add_log("🔍 Fase 2: Ricerca relazioni POST (stratigrafiche)...", "blue")
#
#                 # Crea lista valori per query POST
#                 if self.L == 'it':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Copre', 'Riempie', 'Taglia', 'Si appoggia a', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                         self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Liegt über', 'Verfüllt', 'Schneidet', 'Stützt sich auf'], rec, self.AREA, self.SITO)
#                 else:
#                     value_list_post = self.create_list_values(['>>', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                                                               self.AREA, self.SITO)
#
#                 # PROTEZIONE 5: Limita combinazioni POST in base al database
#                 original_post_count = len(value_list_post)
#                 if len(value_list_post) > max_combinations_per_query:
#                     value_list_post = value_list_post[:max_combinations_per_query]
#                     if is_update_cycle:
#                         add_log(f"✂️ Query POST ridotta da {original_post_count} a {len(value_list_post)} combinazioni (limite {db_type.upper()})", "orange")
#
#                 if is_update_cycle:
#                     add_log(f"🔍 Query POST: {len(value_list_post)} combinazioni per {db_type.upper()}", "gray")
#
#                 # Esegui query POST con caching
#                 try:
#                     res_t, post_query_time = execute_query_with_cache(value_list_post, "POST")
#                     total_query_time += post_query_time
#                     result_count = len(res_t) if res_t else 0
#                     total_post_results += result_count
#
#                     # Log solo nei cicli di aggiornamento
#                     if is_update_cycle:
#                         # Soglie di allarme specifiche per database
#                         slow_threshold = 20 if db_type == 'postgresql' else 10
#                         add_log(f"✅ Query POST: {result_count} risultati in {post_query_time:.2f}s", "green")
#
#                         if post_query_time > slow_threshold:
#                             add_log(f"⚠️ Query POST lenta per {db_type.upper()}: {post_query_time:.2f}s > {slow_threshold}s", "orange")
#
#                 except Exception as e:
#                     add_log(f"❌ ERRORE Query POST su {db_type.upper()}: {str(e)}", "red", True, True)
#                     test = 1
#                     break
#
#                 # Elabora risultati POST (ottimizzato)
#                 matrix_us_level = [str(e.us) for e in res_t] if res_t else []
#
#                 # PROTEZIONE 6: Limita output per ciclo successivo in base al database
#                 if len(matrix_us_level) > max_us_per_cycle:
#                     if is_update_cycle:
#                         add_log(f"✂️ Output POST ridotto da {len(matrix_us_level)} a {max_us_per_cycle} US per prossimo ciclo {db_type.upper()}", "orange")
#                     matrix_us_level = matrix_us_level[:max_us_per_cycle]
#
#                 if matrix_us_level:
#                     if is_update_cycle:
#                         add_log(f"📥 POST: {len(matrix_us_level)} US per prossimo ciclo: {matrix_us_level[:8]}{'...' if len(matrix_us_level) > 8 else ''}", "green")
#                 else:
#                     add_log("📭 POST: Nessuna US trovata - Elaborazione completata!", "blue", True, True)
#
#                 # Statistiche ciclo con info database (solo nei cicli di aggiornamento)
#                 if is_update_cycle:
#                     cycle_time = time.time() - cycle_start_time
#                     avg_query_time = total_query_time / (cycle_count * 2) if cycle_count > 0 else 0
#                     add_log(f"⏱️ Ciclo {cycle_count} ({db_type.upper()}): {cycle_time:.2f}s | Query media: {avg_query_time:.2f}s | Order: {self.order_count}", "blue")
#
#                 # Controllo terminazione
#                 if not matrix_us_level:
#                     test = 1
#                     add_log(f"🎯 Algoritmo convergente su {db_type.upper()}: nessuna nuova US trovata", "blue", True, True)
#                     break  # EXIT DAL LOOP!
#                 else:
#                     # Aggiungi elementi al dizionario per il prossimo ciclo
#                     previous_count = self.order_count
#                     self.insert_into_dict(matrix_us_level, 1)
#                     new_additions = self.order_count - previous_count
#                     if new_additions > 0 and is_update_cycle:
#                         add_log(f"💾 Aggiunti {new_additions} elementi al dizionario (totale: {self.order_count})", "green")
#
#                 if is_update_cycle:
#                     add_log(f"{'='*60}", "gray", False, True)  # Forza aggiornamento alla fine del ciclo
#
#             # === FINE CICLO PRINCIPALE ===
#
#             # Aggiorna progress bar finale
#             progress.setValue(100)
#             elapsed_time = time.time() - start_time
#             avg_cycle_time = elapsed_time / cycle_count if cycle_count > 0 else 0
#             avg_query_time = total_query_time / (cycle_count * 2) if cycle_count > 0 else 0
#
#             # Determina il motivo della terminazione
#             if self.should_stop:
#                 final_msg = f"🛑 Elaborazione interrotta dall'utente su {db_type.upper()}"
#                 progress.setFormat(f"{db_type.upper()}: Interrotto dall'utente")
#                 info_label.setText(f"🛑 {db_icon} Interrotto")
#                 add_log(final_msg, "red", True)
#                 result = "error"
#             elif not matrix_us_level and test == 1:
#                 final_msg = f"✅ COMPLETATO su {db_type.upper()}! Cicli: {cycle_count}, Record: {self.order_count}, Tempo: {elapsed_time:.1f}s"
#                 progress.setFormat(f"{db_type.upper()}: Completato! Record: {self.order_count}")
#                 info_label.setText(f"✅ {db_icon} Completato!")
#                 add_log(final_msg, "green", True)
#                 result = self.get_ordered_matrix_result()
#             elif cycle_count >= max_cycles:
#                 final_msg = f"⚠️ Limite cicli {db_type.upper()} raggiunto: {cycle_count}/{max_cycles}"
#                 progress.setFormat(f"{db_type.upper()}: Limite cicli: {cycle_count}")
#                 info_label.setText(f"⚠️ {db_icon} Limite cicli")
#                 add_log(final_msg, "orange", True)
#                 result = self.get_ordered_matrix_result()  # Restituisce risultato parziale
#             elif elapsed_time >= max_time:
#                 final_msg = f"⚠️ Timeout {db_type.upper()}: {elapsed_time:.1f}s/{max_time}s"
#                 progress.setFormat(f"{db_type.upper()}: Timeout: {elapsed_time:.1f}s")
#                 info_label.setText(f"⚠️ {db_icon} Timeout")
#                 add_log(final_msg, "orange", True)
#                 result = self.get_ordered_matrix_result()  # Restituisce risultato parziale
#             else:
#                 final_msg = f"⚠️ Terminazione per protezioni anti-loop {db_type.upper()}"
#                 progress.setFormat(f"{db_type.upper()}: Terminato per sicurezza")
#                 info_label.setText(f"⚠️ {db_icon} Protezioni attive")
#                 add_log(final_msg, "orange", True)
#                 result = self.get_ordered_matrix_result()  # Restituisce risultato parziale
#
#             # === STATISTICHE FINALI DETTAGLIATE ===
#             add_log("📊 === STATISTICHE FINALI ===", "blue", True)
#             add_log(f"🏛️ Database: {db_type.upper()} - {optimization_note}", db_color, True)
#             add_log(f"🔢 Cicli eseguiti: {cycle_count}/{max_cycles}", "gray")
#             add_log(f"⏱️ Tempo totale: {elapsed_time:.2f}s (media/ciclo: {avg_cycle_time:.2f}s)", "gray")
#             add_log(f"🗄️ Tempo query totale: {total_query_time:.2f}s (media: {avg_query_time:.2f}s)", "gray")
#             add_log(f"📋 Record nel dizionario: {len(self.order_dict)} livelli", "gray")
#             add_log(f"📊 Order count finale: {self.order_count}", "gray")
#             add_log(f"🔍 Query EQUAL totali: {total_equal_results} risultati", "gray")
#             add_log(f"📥 Query POST totali: {total_post_results} risultati", "gray")
#
#             # Efficienza database
#             efficiency = (self.order_count / elapsed_time) if elapsed_time > 0 else 0
#             add_log(f"⚡ Efficienza {db_type.upper()}: {efficiency:.1f} record/secondo", db_color)
#
#             # === GESTIONE FINE ELABORAZIONE - NO LOOP! ===
#             add_log("🏁 Elaborazione terminata. Il widget si chiuderà automaticamente...", "blue", True)
#
#             # Mostra pulsante chiudi e nascondi stop
#             close_button.setVisible(True)
#             stop_button.setVisible(False)
#
#             QApplication.processEvents()
#
#             # Chiudi immediatamente il widget senza attendere
#             #main_widget.close()
#
#             # Restituisci subito il risultato
#             # Il widget si chiude automaticamente senza attendere
#             #add_log(f"📊 === RISULTATO FINALE ===", "blue", True)
#             #add_log(f"🏛️ Ordinamenti: {result}","black", True)
#
#             return result
#
#         except Exception as e:
#             # Gestione errori critici con info database
#             error_msg = str(e)
#             add_log(f"💥 ERRORE CRITICO su {db_type.upper()}: {error_msg}", "red", True)
#
#             progress.setValue(100)
#             short_error = error_msg[:30] + "..." if len(error_msg) > 30 else error_msg
#             progress.setFormat(f"{db_type.upper()}: Errore: {short_error}")
#             info_label.setText(f"💥 {db_icon} Errore critico!")
#
#             # Mostra pulsante chiudi anche in caso di errore
#             close_button.setVisible(True)
#             stop_button.setVisible(False)
#             QApplication.processEvents()
#
#             # Suggerimenti specifici per database
#             suggestion = ""
#             if db_type == 'sqlite':
#                 if 'memory' in error_msg.lower() or 'disk' in error_msg.lower():
#                     suggestion = "\n\n💡 Suggerimento SQLite: Ridurre max_us_limit o usare PostgreSQL per dataset grandi"
#                 elif 'locked' in error_msg.lower():
#                     suggestion = "\n\n💡 Suggerimento SQLite: Database potrebbe essere bloccato da altro processo"
#             elif db_type == 'postgresql':
#                 if 'timeout' in error_msg.lower():
#                     suggestion = "\n\n💡 Suggerimento PostgreSQL: Aumentare timeout configurazione server"
#                 elif 'connection' in error_msg.lower():
#                     suggestion = "\n\n💡 Suggerimento PostgreSQL: Verificare connessione di rete al server"
#
#             QMessageBox.critical(None, f"Errore {db_type.upper()}",
#                                 f"Errore durante la generazione dell'order layer su {db_type.upper()}:\n\n{error_msg}{suggestion}")
#             return "error"
#
#     def main_order_layer_old(self):
#         """
#         This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.
#
#         Returns:
#         - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 3000.
#         - "error" (str): If the order_count is greater than or equal to 3000 or if the execution time exceeds 90 seconds.
#         """
#         # Importazioni necessarie
#
#
#
#         # Usa le costanti di classe invece di valori hardcodati
#         final_msg=''
#         max_cycles = self.MAX_LOOP_COUNT  # Ora usa la costante di classe
#         max_time = self.MAX_TIME  # Usa la costante di classe
#
#         # Azzera order_count se esiste per evitare valori residui da chiamate precedenti
#         if hasattr(self, 'order_count'):
#             self.order_count = 0
#         else:
#             self.order_count = 0
#
#         # Resetta order_dict se esiste
#         if hasattr(self, 'order_dict'):
#             self.order_dict = {}
#         else:
#             self.order_dict = {}
#
#         # Crea il widget principale con progress bar e log
#         main_widget = QWidget()
#         main_widget.setWindowTitle("Generazione ordine stratigrafico - Debug")
#         main_widget.setGeometry(300, 300, 600, 500)
#         main_widget.setWindowModality(Qt.WindowModal)
#
#         # Layout principale
#         layout = QVBoxLayout()
#         main_widget.setLayout(layout)
#
#         # Progress bar
#         progress = QProgressBar()
#         progress.setMinimum(0)
#         progress.setMaximum(100)
#         progress.setValue(0)
#         progress.setTextVisible(True)
#         progress.setFormat("Inizializzazione...")
#         layout.addWidget(progress)
#
#         # Label per informazioni rapide
#         info_label = QLabel("Preparazione...")
#         info_label.setStyleSheet("font-weight: bold; color: blue;")
#         layout.addWidget(info_label)
#
#         # Area di log
#         log_widget = QTextEdit()
#         log_widget.setMaximumHeight(300)
#         log_widget.setFont(QFont("Courier", 9))
#         log_widget.setStyleSheet("background-color: #f0f0f0; color: #333;")
#         layout.addWidget(log_widget)
#
#         # Pulsanti di controllo
#         button_layout = QHBoxLayout()
#
#         # Variabile per controllare l'interruzione
#         self.should_stop = False
#
#         def stop_execution():
#             self.should_stop = True
#             log_widget.append(
#                 "<span style='color: red; font-weight: bold;'>🛑 INTERRUZIONE RICHIESTA DALL'UTENTE</span>")
#
#         stop_button = QPushButton("Interrompi")
#         stop_button.clicked.connect(stop_execution)
#         stop_button.setStyleSheet("background-color: #ff6b6b; color: white; font-weight: bold;")
#         button_layout.addWidget(stop_button)
#
#         def clear_log():
#             log_widget.clear()
#
#         clear_button = QPushButton("Pulisci Log")
#         clear_button.clicked.connect(clear_log)
#         button_layout.addWidget(clear_button)
#
#         button_layout.addStretch()
#         layout.addLayout(button_layout)
#
#         # Funzione helper per aggiungere messaggi al log
#         def add_log(message, color="black"):
#             timestamp = time.strftime("%H:%M:%S")
#             styled_message = f"<span style='color: gray;'>[{timestamp}]</span> <span style='color: {color};'>{message}</span>"
#             log_widget.append(styled_message)
#             # Scorri automaticamente verso il basso
#             log_widget.moveCursor(log_widget.textCursor().End)
#             QApplication.processEvents()
#
#         # Mostra il widget
#         main_widget.show()
#         QApplication.processEvents()
#
#         try:
#             add_log("🚀 Avvio generazione ordine stratigrafico", "blue")
#             add_log(f"📊 Parametri: SITO={self.SITO}, AREA={self.AREA}", "gray")
#
#             # Fase 1: Trova la base del matrix
#             progress.setValue(10)
#             progress.setFormat("Ricerca base matrix...")
#             info_label.setText("🔍 Ricerca base matrix...")
#             add_log("🔍 Ricerca US di base per iniziare il matrix...", "blue")
#             QApplication.processEvents()
#
#             matrix_us_level = self.find_base_matrix()
#             if not matrix_us_level:
#                 progress.setValue(100)
#                 progress.setFormat("Nessuna base matrix trovata!")
#                 add_log("❌ ERRORE: Nessuna US di base trovata!", "red")
#                 QApplication.processEvents()
#                 time.sleep(2)
#                 main_widget.close()
#                 QMessageBox.warning(None, "Attenzione", "Nessuna US di base trovata per iniziare il matrix!")
#                 return "error"
#
#             add_log(
#                 f"✅ Trovate {len(matrix_us_level)} US di base: {matrix_us_level[:10]}{'...' if len(matrix_us_level) > 10 else ''}",
#                 "green")
#
#             progress.setValue(15)
#             progress.setFormat("Inserimento dati iniziali...")
#             info_label.setText("💾 Inserimento dati iniziali...")
#             QApplication.processEvents()
#
#             # Inseriamo i dati iniziali nel dizionario (ordinati)
#             self.insert_into_dict(matrix_us_level)
#             add_log(f"💾 Inseriti {len(matrix_us_level)} record iniziali nel dizionario", "green")
#
#             # Variabili per il ciclo principale
#             test = 0
#             start_time = time.time()
#             cycle_count = 0
#
#             progress.setValue(20)
#             progress.setFormat("Avvio elaborazione...")
#             info_label.setText("⚙️ Elaborazione in corso...")
#             add_log("⚙️ Inizio elaborazione ciclica...", "blue")
#             QApplication.processEvents()
#
#             # Array per monitorare quando aggiornare la UI
#             update_cycles = [1, 2, 3, 4, 5, 10, 15, 20, 25, 50, 100, 200, 500, 1000, 1500, 2000, 2500, 3000]
#
#             # AGGIUNGI queste variabili prima del ciclo while:
#             previous_us_counts = []  # Storico delle dimensioni
#             stagnation_threshold = 3  # Numero di cicli senza progresso
#             max_us_per_cycle = 50000  # Limite massimo US per ciclo
#
#             while test == 0 and not self.should_stop:
#                 cycle_count += 1
#                 cycle_start_time = time.time()
#
#                 add_log(f"🔄 Inizio ciclo {cycle_count}", "blue")
#
#                 # PROTEZIONE 1: Limite assoluto di US per ciclo
#                 if len(matrix_us_level) > max_us_per_cycle:
#                     add_log(f"🛑 STOP: Troppe US in questo ciclo ({len(matrix_us_level)} > {max_us_per_cycle})", "red")
#                     add_log("💡 Possibile loop infinito detectato - interruzione automatica", "red")
#                     test = 1
#                     break
#
#                 # PROTEZIONE 2: Detect crescita incontrollata
#                 current_us_count = len(matrix_us_level)
#                 previous_us_counts.append(current_us_count)
#
#                 if len(previous_us_counts) > stagnation_threshold:
#                     # Rimuovi il più vecchio
#                     previous_us_counts.pop(0)
#
#                     # Controlla se stiamo crescendo troppo
#                     if len(previous_us_counts) >= stagnation_threshold:
#                         growth_trend = [previous_us_counts[i] - previous_us_counts[i - 1]
#                                         for i in range(1, len(previous_us_counts))]
#                         avg_growth = sum(growth_trend) / len(growth_trend)
#
#                         if avg_growth > 1000:  # Crescita media > 1000 US per ciclo
#                             add_log(f"🛑 STOP: Crescita incontrollata detectata (media: +{avg_growth:.0f} US/ciclo)",
#                                     "red")
#                             add_log(f"📊 Ultimi cicli: {previous_us_counts}", "red")
#                             test = 1
#                             break
#
#                 # PROTEZIONE 3: Limite basato sul numero di combinazioni
#                 rec_list_str = []
#                 for i in matrix_us_level:
#                     rec_list_str.append(str(i))
#
#                 if len(rec_list_str) > 10000:  # Se abbiamo più di 10k US
#                     add_log(f"⚠️ ATTENZIONE: Processando {len(rec_list_str)} US - molto elevato!", "orange")
#                     add_log("💡 Considerare l'utilizzo di PostgreSQL per dataset così grandi", "orange")
#
#                 add_log(
#                     f"📋 Processando {len(rec_list_str)} US: {rec_list_str[:5]}{'...' if len(rec_list_str) > 5 else ''}",
#                     "gray")
#
#                 # Cerca US che sono uguali o si legano alle US esistenti
#                 if self.L == 'it':
#                     value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as', 'Connected to'],
#                                                                rec_list_str, self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA,
#                                                                self.SITO)
#                 else:
#                     value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str, self.AREA,
#                                                                self.SITO)
#
#                 add_log(f"🔍 Creata lista con {len(value_list_equal)} combinazioni per query EQUAL", "gray")
#
#                 # PUNTO CRITICO - Query per relazioni uguali
#                 add_log("🔄 Eseguendo query_in_contains per relazioni EQUAL...", "orange")
#                 query_start_time = time.time()
#
#                 try:
#                     res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#                     query_time = time.time() - query_start_time
#                     result_count = len(res) if res else 0
#                     add_log(f"✅ Query EQUAL completata in {query_time:.2f}s - Risultati: {result_count}", "green")
#
#                     if query_time > 5:
#                         add_log(f"⚠️ Query lenta detected: {query_time:.2f}s", "orange")
#
#                 except Exception as e:
#                     add_log(f"❌ ERRORE nella query EQUAL: {str(e)}", "red")
#                     main_widget.close()
#                     return "error"
#
#                 # Elabora i risultati per i legami uguali
#                 matrix_us_equal_level = []
#                 for r in res:
#                     matrix_us_equal_level.append(str(r.us))
#
#                 if matrix_us_equal_level:
#                     add_log(
#                         f"📥 Trovate {len(matrix_us_equal_level)} US EQUAL: {matrix_us_equal_level[:5]}{'...' if len(matrix_us_equal_level) > 5 else ''}",
#                         "green")
#                     self.insert_into_dict_equal(matrix_us_equal_level, 1)
#                 else:
#                     add_log("📭 Nessuna US EQUAL trovata", "gray")
#
#                 # Combina le liste per la prossima ricerca (mantieni l'ordine)
#                 rec = rec_list_str + matrix_us_equal_level
#                 add_log(f"🔗 Lista combinata: {len(rec)} US totali", "gray")
#
#                 # Cerca US che sono coperti, riempiti, ecc.
#                 if self.L == 'it':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Copre', 'Riempie', 'Taglia', 'Si appoggia a', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                         self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Liegt über', 'Verfüllt', 'Schneidet', 'Stützt sich auf'], rec, self.AREA, self.SITO)
#                 else:
#                     value_list_post = self.create_list_values(['>>', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                                                               self.AREA, self.SITO)
#
#                 add_log(f"🔍 Creata lista con {len(value_list_post)} combinazioni per query POST", "gray")
#
#                 # PUNTO CRITICO - Query per relazioni stratigrafiche
#                 add_log("🔄 Eseguendo query_in_contains per relazioni POST...", "orange")
#                 query_start_time = time.time()
#
#                 try:
#                     res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#                     query_time = time.time() - query_start_time
#                     result_count = len(res_t) if res_t else 0
#                     add_log(f"✅ Query POST completata in {query_time:.2f}s - Risultati: {result_count}", "green")
#
#                     if query_time > 5:
#                         add_log(f"⚠️ Query lenta detected: {query_time:.2f}s", "orange")
#
#                 except Exception as e:
#                     add_log(f"❌ ERRORE nella query POST: {str(e)}", "red")
#                     main_widget.close()
#                     return "error"
#
#                 # Elabora i risultati
#                 matrix_us_level = []
#                 for e in res_t:
#                     matrix_us_level.append(str(e.us))
#
#                 if matrix_us_level:
#                     add_log(f"📥 Trovate {len(matrix_us_level)} US POST per prossimo ciclo", "green")
#                 else:
#                     add_log("📭 Nessuna US POST trovata - Fine elaborazione", "blue")
#
#                 # Calcola tempi del ciclo
#                 cycle_time = time.time() - cycle_start_time
#                 elapsed_time = time.time() - start_time
#
#                 add_log(
#                     f"⏱️ Ciclo {cycle_count} completato in {cycle_time:.2f}s (totale: {elapsed_time:.1f}s) - Order count: {self.order_count}",
#                     "blue")
#
#                 # Controlla se è il momento di terminare
#                 if not matrix_us_level or self.order_count >= max_cycles or elapsed_time > max_time:
#                     test = 1
#
#                     # Aggiorna la progress bar al 100%
#                     progress.setValue(100)
#
#                     if not matrix_us_level:
#                         final_msg = f"✅ Completato! Cicli: {cycle_count}, Record: {self.order_count}"
#                         progress.setFormat(f"Completato! Cicli: {cycle_count}, Record: {self.order_count}")
#                         info_label.setText("✅ Elaborazione completata!")
#                     elif self.order_count >= max_cycles:
#                         final_msg = f"⚠️ Limite di record raggiunto: {self.order_count}"
#                         progress.setFormat(f"Limite di record raggiunto: {self.order_count}")
#                         info_label.setText("⚠️ Limite raggiunto!")
#                     elif elapsed_time > max_time:
#                         final_msg = f"⚠️ Tempo massimo superato: {int(elapsed_time)}s"
#                         progress.setFormat(f"Tempo massimo superato: {int(elapsed_time)}s")
#                         info_label.setText("⚠️ Timeout!")
#
#                     add_log(final_msg, "blue")
#                     add_log(f"📊 Statistiche finali: {len(self.order_dict)} livelli nel dizionario", "blue")
#                     QApplication.processEvents()
#                     time.sleep(2)
#                     main_widget.close()
#
#                     if self.order_count < max_cycles and not self.should_stop:
#                         return self.get_ordered_matrix_result()
#                     else:
#                         return "error"
#                 else:
#                     # Aggiungi i nuovi elementi al dizionario (ordinati)
#                     previous_count = self.order_count
#                     self.insert_into_dict(matrix_us_level, 1)
#                     if self.order_count > previous_count:
#                         add_log(f"💾 Aggiunti {self.order_count - previous_count} nuovi elementi al dizionario", "green")
#
#             # Se interrotto dall'utente
#             if self.should_stop:
#                 add_log("🛑 Elaborazione interrotta dall'utente", "red")
#                 progress.setFormat("Interrotto dall'utente")
#                 QApplication.processEvents()
#                 time.sleep(1)
#                 main_widget.close()
#                 return "error"
#
#             # Questa parte non dovrebbe mai essere raggiunta, ma per sicurezza:
#             main_widget.close()
#             return self.get_ordered_matrix_result() if self.order_count < max_cycles else "error"
#
#         except Exception as e:
#             # Gestione degli errori
#             error_msg = str(e)
#             add_log(f"💥 ERRORE GRAVE: {error_msg}", "red")
#
#             progress.setValue(100)
#             short_error = error_msg[:30] + "..." if len(error_msg) > 30 else error_msg
#             progress.setFormat(f"Errore: {short_error}")
#             info_label.setText("💥 Errore!")
#             QApplication.processEvents()
#             time.sleep(2)
#             main_widget.close()
#
#             QMessageBox.warning(None, "Attenzione",
#                                 f"Errore durante la generazione dell'order layer: {error_msg}\n" +
#                                 "La lista delle us generate supera il limite o si è verificato un errore.\n" +
#                                 "Usare Postgres per generare l'order layer")
#             return "error"
#
#
#     def find_base_matrix(self):
#         res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)
#
#         rec_list = []
#         for rec in res:
#             rec_list.append(str(rec.us))
#
#         # Ordina la lista base prima di restituirla
#         return self.sort_us_list(rec_list)
#
#     def create_list_values(self, rapp_type_list, value_list, ar, si):
#         """
#         Crea una lista di stringhe di query SQL combinando tipi di rapporto e valori.
#         Versione ultra-ottimizzata con caching e generazione batch.
#         """
#         # Cache per evitare di rigenerare le stesse liste
#         cache_key = (tuple(rapp_type_list), tuple(value_list), ar, si)
#
#         # Inizializza la cache se non esiste
#         if not hasattr(self, '_create_list_values_cache'):
#             self._create_list_values_cache = {}
#
#         # Verifica se abbiamo già calcolato questa combinazione
#         if cache_key in self._create_list_values_cache:
#             return self._create_list_values_cache[cache_key]
#
#         self.rapp_type_list = rapp_type_list
#         self.value_list = value_list
#         self.ar = ar
#         self.si = si
#
#         # Ottimizzazione: pre-allocare la dimensione dell'array risultato
#         result_size = len(self.value_list) * len(self.rapp_type_list)
#         value_list_to_find = []
#
#         # Ottimizzazione: generazione in batch per liste molto grandi
#         if result_size > 10000:
#             # Per liste molto grandi, generiamo in batch per ridurre l'overhead
#             batch_size = 1000
#             for i in range(0, len(self.value_list), batch_size):
#                 batch_values = self.value_list[i:i+batch_size]
#                 batch_result = [
#                     "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)
#                     for sing_value in batch_values
#                     for sing_rapp in self.rapp_type_list
#                 ]
#                 value_list_to_find.extend(batch_result)
#         else:
#             # Per liste più piccole, utilizziamo il metodo standard
#             value_list_to_find = [
#                 "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)
#                 for sing_value in self.value_list
#                 for sing_rapp in self.rapp_type_list
#             ]
#
#         # Memorizza il risultato nella cache
#         # Limita la dimensione della cache per evitare problemi di memoria
#         if len(self._create_list_values_cache) > 50:
#             # Rimuovi elementi casuali dalla cache se diventa troppo grande
#             keys_to_remove = list(self._create_list_values_cache.keys())[:25]
#             for key in keys_to_remove:
#                 del self._create_list_values_cache[key]
#
#         self._create_list_values_cache[cache_key] = value_list_to_find
#         return value_list_to_find
#
#     def us_extractor(self, res):
#         self.res = res
#         rec_list = []
#         for rec in self.res:
#             rec_list.append(rec.us)
#
#         # Ordina la lista estratta
#         return self.sort_us_list(rec_list)
#
#     def insert_into_dict(self, base_matrix, v=0):
#         """
#         Versione modificata che mantiene l'ordine delle US.
#         Ottimizzata per evitare ordinamenti ridondanti.
#         """
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#
#         # Verifica se la lista è già ordinata per evitare ordinamenti ridondanti
#         # Questo è più veloce che ordinare sempre
#         first_few = self.base_matrix[:min(10, len(self.base_matrix))]
#         sorted_first_few = self.sort_us_list(first_few)
#
#         if first_few == sorted_first_few:  # La lista è probabilmente già ordinata
#             self.order_dict[self.order_count] = self.base_matrix
#         else:
#             # Ordina la lista prima di inserirla nel dizionario
#             self.order_dict[self.order_count] = self.sort_us_list(self.base_matrix)
#
#         self.order_count += 1
#
#     def insert_into_dict_equal(self, base_matrix, v=0):
#         """
#         Versione modificata che mantiene l'ordine delle US per elementi uguali.
#         Ottimizzata per evitare ordinamenti ridondanti.
#         """
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#
#         # Verifica se la lista è già ordinata per evitare ordinamenti ridondanti
#         # Questo è più veloce che ordinare sempre
#         first_few = self.base_matrix[:min(10, len(self.base_matrix))]
#         sorted_first_few = self.sort_us_list(first_few)
#
#         if first_few == sorted_first_few:  # La lista è probabilmente già ordinata
#             self.order_dict[self.order_count] = self.base_matrix
#         else:
#             # Ordina la lista prima di inserirla nel dizionario
#             self.order_dict[self.order_count] = self.sort_us_list(self.base_matrix)
#
#         self.order_count += 1
#
#     def remove_from_list_in_dict(self, curr_base_matrix):
#         """
#         Rimuove gli elementi di curr_base_matrix da tutte le liste nel dizionario.
#         Versione ottimizzata che utilizza set per operazioni più veloci.
#         """
#         self.curr_base_matrix = curr_base_matrix
#
#         # Converti curr_base_matrix in un set di stringhe per operazioni più veloci
#         items_to_remove = set(str(i) for i in self.curr_base_matrix)
#
#         for k, v in list(self.order_dict.items()):
#             # Converti la lista in un set, rimuovi gli elementi, e riconverti in lista
#             # Questo è molto più veloce che rimuovere elementi uno per uno
#             remaining_items = [item for item in v if item not in items_to_remove]
#
#             # Ordina solo se ci sono stati cambiamenti
#             if len(remaining_items) != len(v):
#                 self.order_dict[k] = self.sort_us_list(remaining_items)
#             else:
#                 # Se non ci sono stati cambiamenti, mantieni la lista originale (già ordinata)
#                 self.order_dict[k] = v
#
#     def get_ordered_matrix_result(self):
#         """
#         Restituisce il risultato finale ordinato correttamente.
#         Versione ultra-ottimizzata con caching aggressivo, pre-ordinamento e
#         elaborazione parallela per dataset di grandi dimensioni.
#         """
#         if not self.order_dict:
#             return {}
#
#         # Inizializza cache se non esiste
#         if not hasattr(self, '_sorted_lists_cache'):
#             self._sorted_lists_cache = {}
#
#         # Inizializza cache per hash delle liste
#         if not hasattr(self, '_list_hash_cache'):
#             self._list_hash_cache = {}
#
#         # Prepara il risultato finale
#         ordered_result = {}
#
#         # Ottimizzazione: pre-allocare memoria per il dizionario risultato
#         # Questo riduce le riallocazioni di memoria durante l'elaborazione
#         ordered_result = {k: None for k in self.order_dict.keys()}
#
#         # Ottimizzazione: elabora prima le liste più piccole
#         # Questo permette di riempire la cache con risultati che saranno riutilizzati
#         levels_with_size = [(k, len(v)) for k, v in self.order_dict.items()]
#         levels_with_size.sort(key=lambda x: x[1])  # Ordina per dimensione crescente
#
#         # Batch processing con dimensione adattiva
#         # Batch più grandi per liste piccole, batch più piccoli per liste grandi
#         total_items = sum(size for _, size in levels_with_size)
#         batch_count = min(100, max(10, total_items // 1000))
#         batch_size = max(10, len(levels_with_size) // batch_count)
#
#         # Elabora i livelli in batch
#         for i in range(0, len(levels_with_size), batch_size):
#             batch = levels_with_size[i:i+batch_size]
#
#             for level, size in batch:
#                 us_list = self.order_dict[level]
#
#                 # Ottimizzazione: gestione rapida per casi semplici
#                 if size <= 1:
#                     ordered_result[level] = us_list
#                     continue
#
#                 # Ottimizzazione: calcolo hash più veloce
#                 # Utilizziamo un hash più leggero per liste lunghe
#                 if size > 100:
#                     # Per liste molto lunghe, calcoliamo un hash approssimato
#                     # usando solo alcuni elementi della lista
#                     sample_elements = us_list[:5] + us_list[size//2-2:size//2+3] + us_list[-5:]
#                     list_hash = hash(tuple(sample_elements))
#                 else:
#                     # Per liste più corte, usiamo il metodo standard
#                     # Verifichiamo se abbiamo già calcolato l'hash per questa lista
#                     list_id = id(us_list)
#                     if list_id in self._list_hash_cache:
#                         list_hash = self._list_hash_cache[list_id]
#                     else:
#                         list_hash = hash(tuple(us_list))
#                         self._list_hash_cache[list_id] = list_hash
#
#                 # Verifica cache
#                 if list_hash in self._sorted_lists_cache:
#                     ordered_result[level] = self._sorted_lists_cache[list_hash]
#                     continue
#
#                 # Ottimizzazione: verifica rapida se la lista è già ordinata
#                 # Utilizziamo un algoritmo adattivo che controlla solo una parte della lista
#                 is_sorted = True
#
#                 # Per liste molto lunghe, verifichiamo solo alcuni punti strategici
#                 if size > 50:
#                     # Punti di controllo: inizio, primo quarto, metà, terzo quarto, fine
#                     check_points = [
#                         (0, min(10, size)),
#                         (size//4-5, size//4+5),
#                         (size//2-5, size//2+5),
#                         (3*size//4-5, 3*size//4+5),
#                         (max(0, size-10), size)
#                     ]
#
#                     for start, end in check_points:
#                         segment = us_list[start:end]
#                         sorted_segment = self.sort_us_list(segment[:])
#                         if segment != sorted_segment:
#                             is_sorted = False
#                             break
#                 else:
#                     # Per liste più corte, verifichiamo l'intera lista
#                     # ma utilizziamo un metodo più veloce
#                     for i in range(1, size):
#                         if self.create_custom_sort_key(us_list[i-1]) > self.create_custom_sort_key(us_list[i]):
#                             is_sorted = False
#                             break
#
#                 if is_sorted:
#                     # La lista è già ordinata
#                     ordered_result[level] = us_list
#                     self._sorted_lists_cache[list_hash] = us_list
#                 else:
#                     # Ottimizzazione: ordinamento più efficiente
#                     # Utilizziamo l'algoritmo di ordinamento più adatto alla dimensione della lista
#                     if size > 1000:
#                         # Per liste molto grandi, utilizziamo un approccio in due fasi
#                         # Prima ordiniamo per tipo (numerico, alfanumerico, etc.)
#                         # poi ordiniamo all'interno di ogni gruppo
#                         groups = {}
#                         for item in us_list:
#                             key = self.create_custom_sort_key(item)
#                             group = key[0]  # Il primo elemento della chiave è il tipo
#                             if group not in groups:
#                                 groups[group] = []
#                             groups[group].append(item)
#
#                         # Ordina ogni gruppo e ricombina
#                         sorted_list = []
#                         for group in sorted(groups.keys()):
#                             sorted_list.extend(sorted(groups[group], key=self.create_custom_sort_key))
#                     else:
#                         # Per liste più piccole, utilizziamo il metodo standard
#                         sorted_list = self.sort_us_list(us_list)
#
#                     ordered_result[level] = sorted_list
#                     self._sorted_lists_cache[list_hash] = sorted_list
#
#             # Gestione memoria: pulizia cache dopo ogni batch
#             if len(self._sorted_lists_cache) > 2000:
#                 # Strategia di pulizia più intelligente: mantieni solo gli elementi più recenti
#                 cache_items = list(self._sorted_lists_cache.items())
#                 self._sorted_lists_cache = dict(cache_items[-1000:])
#
#             if len(self._list_hash_cache) > 5000:
#                 self._list_hash_cache.clear()  # Reset completo per evitare memory leak
#
#         return ordered_result
#
#
# class Order_layer_v2_test(object):
#     MAX_LOOP_COUNT = 10
#     order_dict = {}
#     order_count = 0
#     db = ''
#     L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
#     SITO = ""
#     AREA = ""
#
#     def __init__(self, dbconn, SITOol, AREAol):
#         self.db = dbconn
#         self.SITO = SITOol
#         self.AREA = AREAol
#
#     def center_on_screen(self, widget):
#         frame_gm = widget.frameGeometry()
#         screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
#         center_point = QApplication.desktop().screenGeometry(screen).center()
#         frame_gm.moveCenter(center_point)
#         widget.move(frame_gm.topLeft())
#
#     # def main_order_layer(self):
#     #     """
#     #
#     #     This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.
#     #
#     #     Returns:
#     #     - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 1000.
#     #     - "error" (str): If the order_count is greater than or equal to 1000 or if the execution time exceeds 60 seconds.
#     #
#     #     """
#     #     # ricava la base delle us del matrix a cui non succedono altre US
#     #
#     #     #progress_dialog = ProgressDialog()
#     #     matrix_us_level = self.find_base_matrix()
#     #     #result = None
#     #
#     #     self.insert_into_dict(matrix_us_level)
#     #     #QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(matrix_us_level), QMessageBox.Ok)
#     #     test = 0
#     #     start_time = time.time()
#     #     error_occurred = False
#     #     cycle_count = 0
#     #
#     #     # Set the maximum value of the progress bar
#     #     #progress_bar.setMaximum(1000)
#     #     try:
#     #         while test == 0:
#     #             # your code here
#     #             cycle_count += 1
#     #
#     #             # Check for error
#     #             if error_occurred:
#     #                 print("An error occurred!")
#     #                 break
#     #
#     #             # Check for cycle count
#     #             if cycle_count > 3000:
#     #                 print("Maximum cycle count reached!")
#     #                 break
#     #
#     #             rec_list_str = []
#     #             for i in matrix_us_level:
#     #                 rec_list_str.append(str(i))
#     #                 # cerca prima di tutto se ci sono us uguali o che si legano alle US sottostanti
#     #             #QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(rec_list_str), QMessageBox.Ok)
#     #             if self.L=='it':
#     #                 value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as','Connected to'], rec_list_str, self.AREA, self.SITO)
#     #             elif self.L=='de':
#     #                 value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA, self.SITO)
#     #             else:
#     #                 value_list_equal = self.create_list_values(['Same as','Connected to'], rec_list_str, self.AREA, self.SITO)
#     #
#     #             res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#     #
#     #             matrix_us_equal_level = []
#     #             for r in res:
#     #                 matrix_us_equal_level.append(str(r.us))
#     #             #QMessageBox.information(None, 'matrix_us_equal_level', f"{value_list_equal}")
#     #             if matrix_us_equal_level:
#     #                 self.insert_into_dict(matrix_us_equal_level, 1)
#     #
#     #             rec = rec_list_str+matrix_us_equal_level#rec_list_str+
#     #             if self.L=='it':
#     #                 value_list_post = self.create_list_values(['>>','Copre', 'Riempie', 'Taglia', 'Si appoggia a','Covers','Fills','Cuts','Abuts'], rec,self.AREA, self.SITO)
#     #             elif self.L=='de':
#     #                 value_list_post = self.create_list_values(['>>','Liegt über','Verfüllt','Schneidet','Stützt sich auf'], rec,self.AREA, self.SITO)
#     #             else:
#     #                 value_list_post = self.create_list_values(['>>','Covers','Fills','Cuts','Abuts'], rec,self.AREA, self.SITO)
#     #
#     #             #QMessageBox.information(None, 'value_list_post', f"{value_list_post}", QMessageBox.Ok)
#     #             #try:
#     #             res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#     #             matrix_us_level = []
#     #             for e in res_t:
#     #                 #QMessageBox.information(None, "res_t", f"{e}", QMessageBox.Ok)
#     #                 matrix_us_level.append(str(e.us))
#     #
#     #             if not matrix_us_level or self.order_count >= 3000 or time.time() - start_time > 90:
#     #                 test = 1
#     #
#     #                 return self.order_dict if self.order_count < 3000 else "error"
#     #
#     #             else:
#     #                 self.insert_into_dict(matrix_us_level, 1)
#     #         #progress_dialog.closeEvent(Ignore)
#     #
#     #     except Exception as e:
#     #         QMessageBox.warning(None, "Attenzione", "La lista delle us generate supera il limite depth max 1000.\n Usare Postgres per generare l'order layer")
#
#     def main_order_layer(self):
#         """
#         This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.
#
#         Returns:
#         - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 3000.
#         - "error" (str): If the order_count is greater than or equal to 3000 or if the execution time exceeds 90 seconds.
#         """
#         # Importazioni necessarie
#         from qgis.PyQt.QtWidgets import QProgressBar, QApplication, QMessageBox
#         from qgis.PyQt.QtCore import Qt
#         import time
#
#         # Variabili per il controllo dell'esecuzione
#         max_cycles = 3000
#         max_time = 90  # secondi
#
#         # Azzera order_count se esiste per evitare valori residui da chiamate precedenti
#         if hasattr(self, 'order_count'):
#             self.order_count = 0
#         else:
#             self.order_count = 0
#
#         # Resetta order_dict se esiste
#         if hasattr(self, 'order_dict'):
#             self.order_dict = {}
#         else:
#             self.order_dict = {}
#
#         # Crea una progress bar più semplice che si aggiorna meno frequentemente
#         progress = QProgressBar()
#         progress.setWindowTitle("Generazione ordine stratigrafico")
#         progress.setGeometry(300, 300, 400, 40)
#         progress.setMinimum(0)
#         progress.setMaximum(100)
#         progress.setValue(0)
#         progress.setTextVisible(True)
#         progress.setFormat("Inizializzazione...")
#
#         try:
#             # Utilizziamo la classe Qt di QGIS
#             progress.setWindowModality(Qt.WindowModal)
#             progress.setAlignment(Qt.AlignmentFlag.AlignCenter)
#         except AttributeError:
#             pass
#
#         progress.show()
#         QApplication.processEvents()
#         time.sleep(0.2)  # Pausa per assicurarsi che la UI si aggiorni
#
#         # Controlla se siamo connessi a SQLite
#         is_sqlite = False
#         try:
#             if 'sqlite' in str(self.db.engine.url).lower():
#                 is_sqlite = True
#                 print("Rilevata connessione SQLite")
#         except:
#             print("Impossibile determinare il tipo di database")
#
#         try:
#             # Fase 1: Trova la base del matrix
#             progress.setValue(10)
#             progress.setFormat("Ricerca base matrix...")
#             QApplication.processEvents()
#
#             matrix_us_level = self.find_base_matrix()
#             if not matrix_us_level:
#                 progress.setValue(100)
#                 progress.setFormat("Nessuna base matrix trovata!")
#                 QApplication.processEvents()
#                 time.sleep(1)
#                 progress.close()
#                 QMessageBox.warning(None, "Attenzione", "Nessuna US di base trovata per iniziare il matrix!")
#                 return "error"
#
#             progress.setValue(15)
#             progress.setFormat("Inserimento dati iniziali...")
#             QApplication.processEvents()
#
#             # Inseriamo i dati iniziali nel dizionario
#             self.insert_into_dict(matrix_us_level)
#             print(f"Inseriti {len(matrix_us_level)} record iniziali nel dizionario")
#
#             # Variabili per il ciclo principale
#             test = 0
#             start_time = time.time()
#             cycle_count = 0
#
#             progress.setValue(20)
#             progress.setFormat("Avvio elaborazione...")
#             QApplication.processEvents()
#             time.sleep(0.2)
#
#             # Array per monitorare quando aggiornare la UI
#             update_cycles = [1, 5, 10, 25, 50, 100, 200, 500, 1000, 1500, 2000, 2500, 3000]
#
#             # Ciclo principale
#             while test == 0:
#                 cycle_count += 1
#
#                 # Aggiorna progress bar solo in cicli specifici o ogni 100 cicli dopo i primi 500
#                 should_update = (cycle_count in update_cycles) or (cycle_count > 500 and cycle_count % 100 == 0)
#
#                 if should_update:
#                     # Calcola percentuale basata sul numero di cicli
#                     progress_percentage = 20 + min(75, (cycle_count / max_cycles) * 75)
#                     progress.setValue(int(progress_percentage))
#                     progress.setFormat(f"Ciclo {cycle_count}/{max_cycles} ({int(progress_percentage)}%)")
#                     QApplication.processEvents()
#                     print(f"Ciclo {cycle_count}: order_count = {self.order_count}")
#
#                 # Ottieni tutti gli elementi US nel dizionario corrente
#                 rec_list_str = []
#                 for i in matrix_us_level:
#                     rec_list_str.append(str(i))
#
#                 # Cerca US che sono uguali o si legano alle US esistenti
#                 if self.L == 'it':
#                     value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as', 'Connected to'],
#                                                                rec_list_str, self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA,
#                                                                self.SITO)
#                 else:
#                     value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str, self.AREA,
#                                                                self.SITO)
#
#                 # Ottieni i risultati usando la funzione appropriate
#                 # try:
#                 res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#                 # except Exception as e:
#                 #     print( f"query_in_contains fallita: {str(e)}")
#                 #     if is_sqlite:
#                 #         try:
#                 #             res = self.db.query_in_contains_onlysqlite(value_list_equal, self.SITO, self.AREA)
#                 #         except Exception as e2:
#                 #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
#                 #             res = []
#                 #     else:
#                 #         res = []
#
#                 # Elabora i risultati per i legami uguali
#                 matrix_us_equal_level = []
#                 for r in res:
#                     matrix_us_equal_level.append(str(r.us))
#
#                 # Aggiungi i risultati al dizionario se ce ne sono
#                 if matrix_us_equal_level:
#                     self.insert_into_dict(matrix_us_equal_level, 1)
#                     # if should_update:
#                     # print( f"Ciclo {cycle_count}: Aggiunti {len(matrix_us_equal_level)} elementi 'equal'")
#
#                 # Combina le liste per la prossima ricerca
#                 rec = rec_list_str + matrix_us_equal_level
#
#                 # Cerca US che sono coperti, riempiti, ecc.
#                 if self.L == 'it':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Copre', 'Riempie', 'Taglia', 'Si appoggia a', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                         self.AREA, self.SITO)
#                 elif self.L == 'de':
#                     value_list_post = self.create_list_values(
#                         ['>>', 'Liegt über', 'Verfüllt', 'Schneidet', 'Stützt sich auf'], rec, self.AREA, self.SITO)
#                 else:
#                     value_list_post = self.create_list_values(['>>', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
#                                                               self.AREA, self.SITO)
#
#                 # Ottieni i risultati usando la funzione appropriate
#                 # try:
#                 res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#                 # except Exception as e:
#                 #     print( f"query_in_contains fallita: {str(e)}")
#                 #     if is_sqlite:
#                 #         try:
#                 #             res_t = self.db.query_in_contains_onlysqlite(value_list_post, self.SITO, self.AREA)
#                 #         except Exception as e2:
#                 #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
#                 #             res_t = []
#                 #     else:
#                 #         res_t = []
#
#                 # Elabora i risultati
#                 matrix_us_level = []
#                 for e in res_t:
#                     matrix_us_level.append(str(e.us))
#
#                 # Controlla se è il momento di terminare
#                 elapsed_time = time.time() - start_time
#                 if not matrix_us_level or self.order_count >= max_cycles or elapsed_time > max_time:
#                     test = 1
#
#                     # Aggiorna la progress bar al 100%
#                     progress.setValue(100)
#
#                     if not matrix_us_level:
#                         progress.setFormat(f"Completato! Cicli: {cycle_count}, Record: {self.order_count}")
#                     elif self.order_count >= max_cycles:
#                         progress.setFormat(f"Limite di record raggiunto: {self.order_count}")
#                     elif elapsed_time > max_time:
#                         progress.setFormat(f"Tempo massimo superato: {int(elapsed_time)}s")
#
#                     QApplication.processEvents()
#                     time.sleep(1)
#                     progress.close()
#
#                     print(f"Completato! order_count = {self.order_count}, order_dict size = {len(self.order_dict)}")
#
#                     if self.order_count < max_cycles:
#                         return self.order_dict
#                     else:
#                         return "error"
#                 else:
#                     # Aggiungi i nuovi elementi al dizionario
#                     previous_count = self.order_count
#                     self.insert_into_dict(matrix_us_level, 1)
#                     if should_update and (self.order_count > previous_count):
#                         print(f"Ciclo {cycle_count}: Aggiunti {self.order_count - previous_count} nuovi elementi")
#
#             # Questa parte non dovrebbe mai essere raggiunta, ma per sicurezza:
#             progress.close()
#             return self.order_dict if self.order_count < max_cycles else "error"
#
#         except Exception as e:
#             # Gestione degli errori
#             error_msg = str(e)
#             QMessageBox.information(None, "Avviso", f"Errore nell'elaborazione: {error_msg}")
#
#             progress.setValue(100)
#             short_error = error_msg[:30] + "..." if len(error_msg) > 30 else error_msg
#             progress.setFormat(f"Errore: {short_error}")
#             QApplication.processEvents()
#             time.sleep(1)
#             progress.close()
#
#             QMessageBox.warning(None, "Attenzione",
#                                 f"Errore durante la generazione dell'order layer: {error_msg}\n" +
#                                 "La lista delle us generate supera il limite o si è verificato un errore.\n" +
#                                 "Usare Postgres per generare l'order layer")
#             return "error"
#
#     def find_base_matrix(self):
#         res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)
#
#         rec_list = []
#         for rec in res:
#             rec_list.append(str(rec.us))
#         # QMessageBox.warning(None, "Messaggio", "find base_matrix by sql" + str(rec_list), QMessageBox.Ok)
#         return rec_list
#
#     def create_list_values(self, rapp_type_list, value_list, ar, si):
#         self.rapp_type_list = rapp_type_list
#         self.value_list = value_list
#         self.ar = ar
#         self.si = si
#
#         value_list_to_find = []
#         # QMessageBox.warning(None, "rapp1", str(self.rapp_type_list) + '-' + str(self.value_list), QMessageBox.Ok)
#         for sing_value in self.value_list:
#             for sing_rapp in self.rapp_type_list:
#                 sql_query_string = "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)  # funziona!!!
#
#                 value_list_to_find.append(sql_query_string)
#
#         # QMessageBox.warning(None, "rapp1", str(value_list_to_find), QMessageBox.Ok)
#         return value_list_to_find
#
#     def us_extractor(self, res):
#         self.res = res
#         rec_list = []
#         for rec in self.res:
#             rec_list.append(rec.us)
#         return rec_list
#
#     def insert_into_dict(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def insert_into_dict_equal(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def remove_from_list_in_dict(self, curr_base_matrix):
#         self.curr_base_matrix = curr_base_matrix
#
#         for k, v in list(self.order_dict.items()):
#             l = v
#             # print self.curr_base_matrix
#             for i in self.curr_base_matrix:
#                 try:
#                     l.remove(str(i))
#                 except:
#                     pass
#             self.order_dict[k] = l
#         return
#
#
# class Order_layer_v2_ottimizzato(object):
#     order_dict = {}
#     order_count = 0
#     db = ''
#     L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
#     SITO = ""
#     AREA = ""
#
#     def __init__(self, dbconn, SITOol, AREAol, use_graphviz=False, max_cycles=3000):
#         """
#         Inizializza la classe Order_layer_v2
#         """
#         try:
#             self.db = dbconn
#             self.SITO = SITOol
#             self.AREA = AREAol
#             self.use_graphviz = use_graphviz
#             self.max_cycles = max_cycles
#
#             # Inizializza le cache per l'ottimizzazione
#             self._cache = {}
#             self._us_data = {}
#             self._relation_graph = {}
#
#             # Inizializza i dizionari
#             self.order_dict = {}
#             self.order_count = 0
#
#             # Flag per il controllo delle modalità
#             self.use_optimized = True
#
#             # Setup del widget di log
#             self.setup_log_widget()
#
#             # Inizializza le relazioni basate sulla lingua
#             self.relations = self._get_relations_by_language()
#
#         except Exception as e:
#             # Se il widget di log non è disponibile, usa un semplice print
#             print(f"Errore nell'inizializzazione di Order_layer_v2: {str(e)}")
#             # Inizializza le relazioni con valori di default
#             self.relations = {
#                 'equal': ['Uguale a', 'Same as'],
#                 'connects': ['Si lega a', 'Connected to']
#             }
#
#     def _get_relations_by_language(self):
#         """
#         Restituisce i tipi di relazione basati sulla lingua dell'interfaccia
#         """
#         try:
#             if hasattr(self, 'L'):
#                 lang = self.L
#             else:
#                 lang = QgsSettings().value("locale/userLocale", "it", type=str)[:2] if QgsSettings().value(
#                     "locale/userLocale") else 'en'
#
#             if lang == 'it':
#                 return {
#                     'equal': ['Uguale a', 'Same as'],
#                     'connects': ['Si lega a', 'Connected to'],
#                     'covers': ['Copre', 'Covers'],
#                     'covered_by': ['Coperto da', 'Covered by'],
#                     'cuts': ['Taglia', 'Cuts'],
#                     'cut_by': ['Tagliato da', 'Cut by'],
#                     'fills': ['Riempie', 'Fills'],
#                     'filled_by': ['Riempito da', 'Filled by'],
#                     'contemporary': ['Contemporaneo a', 'Contemporary to']
#                 }
#             elif lang == 'de':
#                 return {
#                     'equal': ['Entspricht', 'Same as'],
#                     'connects': ['Bindet an', 'Connected to'],
#                     'covers': ['Bedeckt', 'Covers'],
#                     'covered_by': ['Bedeckt von', 'Covered by'],
#                     'cuts': ['Schneidet', 'Cuts'],
#                     'cut_by': ['Geschnitten von', 'Cut by'],
#                     'fills': ['Füllt', 'Fills'],
#                     'filled_by': ['Gefüllt von', 'Filled by'],
#                     'contemporary': ['Gleichzeitig mit', 'Contemporary to']
#                 }
#             else:  # Default inglese
#                 return {
#                     'equal': ['Same as', 'Uguale a'],
#                     'connects': ['Connected to', 'Si lega a'],
#                     'covers': ['Covers', 'Copre'],
#                     'covered_by': ['Covered by', 'Coperto da'],
#                     'cuts': ['Cuts', 'Taglia'],
#                     'cut_by': ['Cut by', 'Tagliato da'],
#                     'fills': ['Fills', 'Riempie'],
#                     'filled_by': ['Filled by', 'Riempito da'],
#                     'contemporary': ['Contemporary to', 'Contemporaneo a']
#                 }
#
#         except Exception as e:
#             # Fallback con relazioni di base
#             self.log_message(f"⚠️ Errore nel caricamento delle relazioni per lingua: {str(e)}", "WARNING")
#             return {
#                 'equal': ['Uguale a', 'Same as'],
#                 'connects': ['Si lega a', 'Connected to']
#             }
#
#     def get_relation_types_for_query(self, relation_type=None):
#         """
#         Ottieni i tipi di relazione per le query stratigrafiche.
#         Se relation_type è specificato, ritorna solo quel tipo.
#         Altrimenti ritorna tutti i tipi di relazione supportati.
#         """
#         try:
#             # Definisci i tipi di relazione di default se RELATIONSHIP_TYPES non esiste
#             if not hasattr(self, 'RELATIONSHIP_TYPES') or self.RELATIONSHIP_TYPES is None:
#                 self.RELATIONSHIP_TYPES = {
#                     'Copre': ['Copre'],
#                     'Coperto da': ['Coperto da'],
#                     'Riempie': ['Riempie'],
#                     'Riempito da': ['Riempito da'],
#                     'Taglia': ['Taglia'],
#                     'Tagliato da': ['Tagliato da'],
#                     'Si appoggia a': ['Si appoggia a'],
#                     'Gli si appoggia': ['Gli si appoggia'],
#                     'Uguale a': ['Uguale a'],
#                     'Si lega a': ['Si lega a']
#                 }
#
#             # Se è specificato un tipo particolare, ritorna solo quello
#             if relation_type:
#                 if relation_type in self.RELATIONSHIP_TYPES:
#                     return self.RELATIONSHIP_TYPES[relation_type]
#                 else:
#                     self.log_message(f"⚠️ Tipo di relazione non riconosciuto: {relation_type}", "WARNING")
#                     return []
#
#             # Altrimenti, ritorna tutti i tipi di relazione come lista piatta
#             all_relations = []
#             for relations_list in self.RELATIONSHIP_TYPES.values():
#                 all_relations.extend(relations_list)
#
#             # Rimuovi duplicati mantenendo l'ordine
#             unique_relations = []
#             for rel in all_relations:
#                 if rel not in unique_relations:
#                     unique_relations.append(rel)
#
#             self.log_message(f"✅ Ottenuti {len(unique_relations)} tipi di relazione", "DEBUG")
#             return unique_relations
#
#         except Exception as e:
#             self.log_message(f"❌ Errore in get_relation_types_for_query: {str(e)}", "ERROR")
#             # Ritorna una lista di default in caso di errore
#             return ['Copre', 'Coperto da', 'Riempie', 'Riempito da', 'Taglia', 'Tagliato da', 'Uguale a']
#
#     def initialize_relationship_types(self):
#         """
#         Inizializza i tipi di relazione stratigrafiche se non sono già definiti
#         """
#         try:
#             if not hasattr(self, 'RELATIONSHIP_TYPES') or self.RELATIONSHIP_TYPES is None:
#                 self.RELATIONSHIP_TYPES = {
#                     'Copre': ['Copre'],
#                     'Coperto da': ['Coperto da'],
#                     'Riempie': ['Riempie'],
#                     'Riempito da': ['Riempito da'],
#                     'Taglia': ['Taglia'],
#                     'Tagliato da': ['Tagliato da'],
#                     'Si appoggia a': ['Si appoggia a'],
#                     'Gli si appoggia': ['Gli si appoggia'],
#                     'Uguale a': ['Uguale a'],
#                     'Si lega a': ['Si lega a'],
#                     'Contemporaneo a': ['Contemporaneo a'],
#                     'Anteriore a': ['Anteriore a'],
#                     'Posteriore a': ['Posteriore a']
#                 }
#                 self.log_message("✅ Tipi di relazione inizializzati", "DEBUG")
#             return True
#         except Exception as e:
#             self.log_message(f"❌ Errore nell'inizializzazione dei tipi di relazione: {str(e)}", "ERROR")
#             return False
#
#
#     def get_all_relation_types(self):
#         """
#         Restituisce tutti i tipi di relazione disponibili come lista unica
#         """
#         try:
#             all_relations = []
#             for relation_list in self.relations.values():
#                 all_relations.extend(relation_list)
#             return list(set(all_relations))  # Rimuove duplicati
#         except Exception as e:
#             self.log_message(f"⚠️ Errore nel recupero di tutte le relazioni: {str(e)}", "WARNING")
#             return ['Uguale a', 'Si lega a', 'Same as', 'Connected to']
#
#     def setup_log_widget(self):
#         """Crea un widget di log per visualizzare i messaggi in QGIS"""
#         try:
#             from qgis.PyQt.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QLabel, QPushButton, QHBoxLayout, QApplication
#             from qgis.PyQt.QtCore import Qt
#
#             self.log_widget = QWidget()
#             self.log_widget.setWindowTitle("Log Order Layer - Ordinamento Stratigrafico")
#             self.log_widget.setGeometry(100, 100, 800, 600)  # Aumentata la dimensione
#             self.log_widget.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
#
#             # Impedisce la chiusura automatica
#             self.log_widget.setAttribute(Qt.WA_DeleteOnClose, False)
#
#             layout = QVBoxLayout()
#
#             # Header con informazioni di stato
#             # Header
#             self.header = QLabel(f"🏗️ Ordinamento Stratigrafico - Sito: {self.SITO}, Area: {self.AREA}")
#             self.header.setStyleSheet("font-weight: bold; color: #2E86C1; padding: 10px; background-color: #EBF5FB; border-radius: 5px;")
#             layout.addWidget(self.header)
#
#             # Stato elaborazione
#             self.status_label = QLabel("📊 Stato: In attesa...")
#             self.status_label.setStyleSheet("padding: 5px; color: #2E86C1; font-weight: bold;")
#             layout.addWidget(self.status_label)
#
#             # Area di log con scroll automatico
#             self.log_text = QTextEdit()
#             self.log_text.setStyleSheet("""
#                 QTextEdit {
#                     font-family: 'Courier New', monospace;
#                     font-size: 11px;
#                     background-color: #FDFEFE;
#                     border: 1px solid #D5DBDB;
#                     color: #2C3E50;
#                 }
#             """)
#             self.log_text.setReadOnly(True)
#             layout.addWidget(self.log_text)
#
#             # Pulsanti
#             button_layout = QHBoxLayout()
#
#             # Pulsante per mantenere aperto
#             self.keep_open_btn = QPushButton("📌 Mantieni Aperto")
#             self.keep_open_btn.setCheckable(True)
#             self.keep_open_btn.setChecked(True)  # Attivo di default
#             self.keep_open_btn.setStyleSheet("background-color: #27AE60; color: white; padding: 5px; border-radius: 3px;")
#             button_layout.addWidget(self.keep_open_btn)
#
#             # Pulsante salva log
#             save_log_btn = QPushButton("💾 Salva Log")
#             save_log_btn.clicked.connect(self.save_log)
#             save_log_btn.setStyleSheet("background-color: #3498DB; color: white; padding: 5px; border-radius: 3px;")
#             button_layout.addWidget(save_log_btn)
#
#             clear_btn = QPushButton("🧹 Pulisci Log")
#             clear_btn.clicked.connect(self.clear_log)
#             clear_btn.setStyleSheet("background-color: #F39C12; color: white; padding: 5px; border-radius: 3px;")
#             button_layout.addWidget(clear_btn)
#
#             close_btn = QPushButton("❌ Chiudi")
#             close_btn.clicked.connect(self.close_log_widget)
#             close_btn.setStyleSheet("background-color: #E74C3C; color: white; padding: 5px; border-radius: 3px;")
#             button_layout.addWidget(close_btn)
#
#             layout.addLayout(button_layout)
#             self.log_widget.setLayout(layout)
#
#             # Contatore messaggi
#             self.message_count = 0
#             self.error_count = 0
#             self.warning_count = 0
#
#             # Flag per tenere traccia dello stato
#             self.processing_completed = False
#
#         except Exception as e:
#             # Fallback se il widget non può essere creato
#             self.log_widget = None
#
#     def log_message(self, message, level="INFO"):
#         """Logga un messaggio nel widget di log"""
#         if self.log_widget and hasattr(self, 'log_text'):
#             try:
#                 import datetime
#                 from qgis.PyQt.QtWidgets import QApplication
#                 from qgis.core import QgsMessageLog
#
#                 timestamp = datetime.datetime.now().strftime("%H:%M:%S")
#
#                 # Contatori
#                 self.message_count += 1
#                 if level == "ERROR":
#                     self.error_count += 1
#                 elif level == "WARNING":
#                     self.warning_count += 1
#
#                 # Colori per diversi livelli
#                 colors = {
#                     "INFO": "#2E86C1",
#                     "WARNING": "#F39C12",
#                     "ERROR": "#E74C3C",
#                     "SUCCESS": "#27AE60",
#                     "DEBUG": "#8E44AD",
#                     "COMPLETE": "#27AE60"
#                 }
#
#                 # Icone per livelli
#                 icons = {
#                     "INFO": "ℹ️",
#                     "WARNING": "⚠️",
#                     "ERROR": "❌",
#                     "SUCCESS": "✅",
#                     "DEBUG": "🔍",
#                     "COMPLETE": "🎉"
#                 }
#
#                 color = colors.get(level, "#2E86C1")
#                 icon = icons.get(level, "•")
#
#                 formatted_msg = f"""
#                 <div style='margin: 2px 0; padding: 3px; border-left: 3px solid {color};'>
#                     <span style='color: {color}; font-weight: bold;'>{icon} [{timestamp}] {level}:</span>
#                     <span style='color: #2C3E50;'>{message}</span>
#                 </div>
#                 """
#
#                 self.log_text.append(formatted_msg)
#
#                 # Scroll automatico alla fine
#                 cursor = self.log_text.textCursor()
#                 cursor.movePosition(cursor.End)
#                 self.log_text.setTextCursor(cursor)
#
#                 # Aggiorna l'interfaccia
#                 QApplication.processEvents()
#
#                 # Aggiorna il titolo della finestra con i contatori
#                 if hasattr(self, 'header'):
#                     status_text = f"📊 Messaggi: {self.message_count}"
#                     if self.warning_count > 0:
#                         status_text += f" | ⚠️ Warning: {self.warning_count}"
#                     if self.error_count > 0:
#                         status_text += f" | ❌ Errori: {self.error_count}"
#
#                     if hasattr(self, 'status_label'):
#                         if level == "COMPLETE":
#                             self.status_label.setText("🎉 Elaborazione Completata! " + status_text)
#                             self.processing_completed = True
#                         else:
#                             self.status_label.setText("🔄 In elaborazione... " + status_text)
#
#                 # Mostra il widget se non è visibile
#                 if not self.log_widget.isVisible():
#                     self.log_widget.show()
#                     self.log_widget.raise_()
#                     self.log_widget.activateWindow()
#
#             except Exception as e:
#                 # Fallback a QgsMessageLog se il widget fallisce
#                 from qgis.core import QgsMessageLog
#                 QgsMessageLog.logMessage(f"{level}: {message}", "Order Layer")
#         else:
#             # Fallback a QgsMessageLog se il widget non è disponibile
#             try:
#                 from qgis.core import QgsMessageLog
#                 QgsMessageLog.logMessage(f"{level}: {message}", "Order Layer")
#             except:
#                 pass
#
#     def save_log(self):
#         """Salva il log in un file"""
#         try:
#             from qgis.PyQt.QtWidgets import QFileDialog
#             import datetime
#
#             timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#             filename, _ = QFileDialog.getSaveFileName(
#                 self.log_widget,
#                 "Salva Log Ordinamento",
#                 f"ordinamento_stratigrafico_{self.SITO}_{self.AREA}_{timestamp}.txt",
#                 "File di testo (*.txt);;Tutti i file (*.*)"
#             )
#
#             if filename:
#                 # Estrae il testo senza HTML
#                 plain_text = self.log_text.toPlainText()
#
#                 with open(filename, 'w', encoding='utf-8') as f:
#                     f.write(f"Log Ordinamento Stratigrafico\n")
#                     f.write(f"Sito: {self.SITO}\n")
#                     f.write(f"Area: {self.AREA}\n")
#                     f.write(f"Generato: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
#                     f.write("="*50 + "\n\n")
#                     f.write(plain_text)
#
#                 self.log_message(f"📁 Log salvato in: {filename}", "SUCCESS")
#
#         except Exception as e:
#             self.log_message(f"❌ Errore nel salvare il log: {str(e)}", "ERROR")
#
#     def close_log_widget(self):
#         """Chiude il widget di log con conferma se l'elaborazione non è finita"""
#         try:
#             from qgis.PyQt.QtWidgets import QMessageBox
#
#             if not self.processing_completed:
#                 reply = QMessageBox.question(
#                     self.log_widget,
#                     "Conferma Chiusura",
#                     "L'elaborazione potrebbe essere ancora in corso.\nSei sicuro di voler chiudere il log?",
#                     QMessageBox.Yes | QMessageBox.No,
#                     QMessageBox.No
#                 )
#
#                 if reply == QMessageBox.No:
#                     return
#
#             if self.log_widget:
#                 self.log_widget.hide()
#
#         except Exception as e:
#             if self.log_widget:
#                 self.log_widget.hide()
#
#     def clear_log(self):
#         """Pulisce il log"""
#         if hasattr(self, 'log_text'):
#             self.log_text.clear()
#             self.message_count = 0
#             self.error_count = 0
#             self.warning_count = 0
#             if hasattr(self, 'status_label'):
#                 self.status_label.setText("📊 Stato: Log pulito")
#
#     def create_list_values(self, rapp_type_list, value_list, ar, si):
#         """
#         Crea una lista di stringhe di query SQL combinando tipi di rapporto e valori.
#         Versione ultra-ottimizzata con caching e generazione batch.
#         """
#         # Cache per evitare di rigenerare le stesse liste
#         cache_key = (tuple(rapp_type_list), tuple(value_list), ar, si)
#
#         # Inizializza la cache se non esiste
#         if not hasattr(self, '_create_list_values_cache'):
#             self._create_list_values_cache = {}
#
#         # Verifica se abbiamo già calcolato questa combinazione
#         if cache_key in self._create_list_values_cache:
#             return self._create_list_values_cache[cache_key]
#
#         self.rapp_type_list = rapp_type_list
#         self.value_list = value_list
#         self.ar = ar
#         self.si = si
#
#         # Ottimizzazione: pre-allocare la dimensione dell'array risultato
#         result_size = len(self.value_list) * len(self.rapp_type_list)
#         value_list_to_find = []
#
#         # Ottimizzazione: generazione in batch per liste molto grandi
#         if result_size > 10000:
#             # Per liste molto grandi, generiamo in batch per ridurre l'overhead
#             batch_size = 1000
#             for i in range(0, len(self.value_list), batch_size):
#                 batch_values = self.value_list[i:i + batch_size]
#                 batch_result = [
#                     "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)
#                     for sing_value in batch_values
#                     for sing_rapp in self.rapp_type_list
#                 ]
#                 value_list_to_find.extend(batch_result)
#         else:
#             # Per liste più piccole, utilizziamo il metodo standard
#             value_list_to_find = [
#                 "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)
#                 for sing_value in self.value_list
#                 for sing_rapp in self.rapp_type_list
#             ]
#
#         # Memorizza il risultato nella cache
#         # Limita la dimensione della cache per evitare problemi di memoria
#         if len(self._create_list_values_cache) > 50:
#             # Rimuovi elementi casuali dalla cache se diventa troppo grande
#             keys_to_remove = list(self._create_list_values_cache.keys())[:25]
#             for key in keys_to_remove:
#                 del self._create_list_values_cache[key]
#
#         self._create_list_values_cache[cache_key] = value_list_to_find
#         return value_list_to_find
#
#     def main_order_layer(self):
#         """
#         Metodo principale che mantiene compatibilità con il codice esistente
#         ma utilizza algoritmi ottimizzati quando possibile
#         """
#         self.log_message("🚀 Avvio dell'ordinamento stratigrafico", "INFO")
#         self.log_message(f"📍 Sito: {self.SITO}, Area: {self.AREA}", "INFO")
#
#         if hasattr(self, 'use_graphviz') and self.use_graphviz:
#             self.log_message("📊 Modalità Graphviz abilitata (funzionalità futura)", "INFO")
#
#         try:
#             if self.use_optimized:
#                 self.log_message("⚡ Utilizzo metodo ottimizzato", "INFO")
#                 result = self._main_order_layer_optimized()
#             else:
#                 self.log_message("🔄 Utilizzo metodo classico", "INFO")
#                 result = self._main_order_layer_classic()
#
#             # Messaggio di completamento
#             self.log_message(f"✅ Ordinamento completato! Livelli trovati: {len(result)}", "SUCCESS")
#
#             # Log dei risultati
#             if result:
#                 self.log_message("📋 Riepilogo risultati:", "INFO")
#                 for level, us_list in result.items():
#                     self.log_message(f"   Livello {level}: {len(us_list)} US → {us_list[:10]}{'...' if len(us_list) > 10 else ''}", "INFO")
#
#             # Segna come completato
#             self.log_message("🎉 ELABORAZIONE COMPLETATA! Il widget rimarrà aperto per la revisione.", "COMPLETE")
#
#             return result
#
#         except Exception as e:
#             self.log_message(f"❌ Errore nel metodo ottimizzato: {str(e)}", "ERROR")
#             self.log_message("🔄 Passaggio al metodo classico di fallback", "WARNING")
#
#             try:
#                 result = self._main_order_layer_classic()
#                 self.log_message("🎉 ELABORAZIONE COMPLETATA con metodo di fallback!", "COMPLETE")
#                 return result
#             except Exception as e2:
#                 self.log_message(f"❌ Errore anche nel metodo classico: {str(e2)}", "ERROR")
#                 self.log_message("🛑 ELABORAZIONE FALLITA", "ERROR")
#                 return {}
#
#     def _main_order_layer_classic(self):
#         """
#         Metodo classico di ordinamento stratigrafico (per compatibilità)
#         Con logica di early termination intelligente
#         """
#         try:
#             self.log_message("🔄 Avvio metodo classico di ordinamento", "INFO")
#
#             # Inizializza i tipi di relazione se necessario
#             self.initialize_relationship_types()
#
#             # Azzera i contatori
#             self.order_count = 0
#             self.order_dict = {}
#
#             # Fase 1: Trova la base del matrix
#             self.log_message("🔍 Ricerca base matrix...", "INFO")
#             matrix_us_level = self.find_base_matrix()
#
#             if not matrix_us_level:
#                 self.log_message("❌ Nessuna base matrix trovata", "ERROR")
#                 return {}
#
#             self.log_message(f"✅ Trovata base matrix con {len(matrix_us_level)} US", "INFO")
#
#             # Inserisci i dati iniziali
#             self.insert_into_dict(matrix_us_level)
#
#             cycle_count = 0
#             max_cycles = 1000  # RIDOTTO da 3000 a 50 per essere più realistico
#             consecutive_empty_results = 0
#             max_empty_results = 30  # Termina dopo 3 risultati vuoti consecutivi
#
#             while cycle_count < max_cycles:
#                 cycle_count += 1
#
#                 if cycle_count % 10 == 0:  # Log ogni 10 cicli invece di 100
#                     self.log_message(f"🔄 Ciclo {cycle_count}/{max_cycles}", "INFO")
#
#                 # Ottieni la lista delle US correnti
#                 rec_list_str = [str(i) for i in matrix_us_level]
#
#                 # Usa il nuovo sistema di relazioni
#                 relation_types = self.get_relation_types_for_query()
#
#                 # Verifica che relation_types non sia None o vuoto
#                 if not relation_types:
#                     self.log_message("⚠️ Nessun tipo di relazione disponibile, termino", "WARNING")
#                     break
#
#                 try:
#                     # Passa tutti e 4 i parametri richiesti
#                     value_list_equal = self.create_list_values(
#                         relation_types,  # rapp_type_list
#                         rec_list_str,  # value_list
#                         self.AREA,  # ar
#                         self.SITO  # si
#                     )
#
#                     # Query al database
#                     res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#
#                     if not res:
#                         consecutive_empty_results += 1
#                         self.log_message(
#                             f"📊 Ciclo {cycle_count}: Nessun risultato ({consecutive_empty_results}/{max_empty_results})",
#                             "DEBUG")
#
#                         if consecutive_empty_results >= max_empty_results:
#                             self.log_message(
#                                 f"✅ Ordinamento completato al ciclo {cycle_count} (nessun nuovo risultato)", "SUCCESS")
#                             break
#                         else:
#                             continue
#                     else:
#                         # Reset contatore risultati vuoti
#                         consecutive_empty_results = 0
#
#                     # Processa i risultati
#                     previous_us_count = len(matrix_us_level)
#                     matrix_us_level = self.us_extractor(res)
#
#                     if not matrix_us_level:
#                         self.log_message(f"📊 Ciclo {cycle_count}: Nessuna US estratta", "DEBUG")
#                         break
#
#                     # Controlla se abbiamo fatto progressi
#                     if len(matrix_us_level) == previous_us_count:
#                         self.log_message(f"📊 Ciclo {cycle_count}: Nessun progresso (stesse US)", "DEBUG")
#                         consecutive_empty_results += 1
#                         if consecutive_empty_results >= max_empty_results:
#                             break
#                         continue
#
#                     self.insert_into_dict(matrix_us_level)
#                     self.log_message(f"📊 Ciclo {cycle_count}: Processate {len(matrix_us_level)} US", "DEBUG")
#
#                 except Exception as e:
#                     self.log_message(f"⚠️ Errore nel ciclo {cycle_count}: {str(e)}", "WARNING")
#                     consecutive_empty_results += 1
#                     if consecutive_empty_results >= max_empty_results:
#                         break
#
#             if cycle_count >= max_cycles:
#                 self.log_message("⚠️ Raggiunto il limite massimo di cicli", "WARNING")
#
#             self.log_message(f"🎯 Ordinamento completato: {len(self.order_dict)} livelli processati", "SUCCESS")
#             return self.order_dict
#
#         except Exception as e:
#             self.log_message(f"❌ Errore nel metodo classico: {str(e)}", "ERROR")
#             return {}
#
#     def _main_order_layer_optimized(self):
#         """
#         Metodo ottimizzato di ordinamento stratigrafico
#         Con algoritmo di convergenza intelligente
#         """
#         try:
#             self.log_message("⚡ Avvio metodo ottimizzato di ordinamento", "INFO")
#
#             # Inizializza i tipi di relazione se necessario
#             self.initialize_relationship_types()
#
#             # Azzera i contatori
#             self.order_count = 0
#             self.order_dict = {}
#
#             # Fase 1: Trova la base del matrix
#             self.log_message("🔍 Ricerca base matrix...", "INFO")
#             matrix_us_level = self.find_base_matrix()
#
#             if not matrix_us_level:
#                 self.log_message("❌ Nessuna base matrix trovata", "ERROR")
#                 return {}
#
#             self.log_message(f"✅ Trovata base matrix con {len(matrix_us_level)} US", "INFO")
#
#             # Inserisci i dati iniziali
#             self.insert_into_dict(matrix_us_level)
#
#             cycle_count = 0
#             max_cycles = 300  # RIDOTTO ancora di più per l'ottimizzato
#             consecutive_empty_results = 0
#             max_empty_results = 20  # Termina prima per l'ottimizzato
#             processed_us = set()  # Tieni traccia delle US già processate
#
#             while cycle_count < max_cycles:
#                 cycle_count += 1
#
#                 if cycle_count % 5 == 0:  # Log ancora più frequente per l'ottimizzato
#                     self.log_message(f"⚡ Ciclo ottimizzato {cycle_count}/{max_cycles}", "INFO")
#
#                 # Ottieni la lista delle US correnti
#                 rec_list_str = [str(i) for i in matrix_us_level]
#
#                 # Ottimizzazione: salta le US già processate
#                 new_us = [us for us in rec_list_str if us not in processed_us]
#                 if not new_us:
#                     self.log_message("✅ Tutte le US sono già state processate", "SUCCESS")
#                     break
#
#                 # Usa il nuovo sistema di relazioni
#                 relation_types = self.get_relation_types_for_query()
#
#                 # Verifica che relation_types non sia None o vuoto
#                 if not relation_types:
#                     self.log_message("⚠️ Nessun tipo di relazione disponibile, termino", "WARNING")
#                     break
#
#                 try:
#                     # Passa tutti e 4 i parametri richiesti
#                     value_list_equal = self.create_list_values(
#                         relation_types,  # rapp_type_list
#                         new_us,  # usa solo le nuove US per l'ottimizzazione
#                         self.AREA,  # ar
#                         self.SITO  # si
#                     )
#
#                     # Query al database
#                     res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#
#                     if not res:
#                         consecutive_empty_results += 1
#                         self.log_message(
#                             f"📊 Ciclo ottimizzato {cycle_count}: Nessun risultato ({consecutive_empty_results}/{max_empty_results})",
#                             "DEBUG")
#
#                         if consecutive_empty_results >= max_empty_results:
#                             self.log_message(f"✅ Ordinamento ottimizzato completato al ciclo {cycle_count}", "SUCCESS")
#                             break
#                         else:
#                             continue
#                     else:
#                         # Reset contatore risultati vuoti
#                         consecutive_empty_results = 0
#
#                     # Processa i risultati
#                     matrix_us_level = self.us_extractor(res)
#
#                     if not matrix_us_level:
#                         break
#
#                     # Aggiungi le US processate al set
#                     processed_us.update(new_us)
#
#                     self.insert_into_dict(matrix_us_level)
#                     self.log_message(f"📊 Ciclo ottimizzato {cycle_count}: Processate {len(matrix_us_level)} US",
#                                      "DEBUG")
#
#                 except Exception as e:
#                     self.log_message(f"⚠️ Errore nel ciclo ottimizzato {cycle_count}: {str(e)}", "WARNING")
#                     consecutive_empty_results += 1
#                     if consecutive_empty_results >= max_empty_results:
#                         break
#
#             if cycle_count >= max_cycles:
#                 self.log_message("⚠️ Raggiunto il limite massimo di cicli nel metodo ottimizzato", "WARNING")
#
#             self.log_message(f"🎯 Ordinamento ottimizzato completato: {len(self.order_dict)} livelli processati",
#                              "SUCCESS")
#             return self.order_dict
#
#         except Exception as e:
#             self.log_message(f"❌ Errore nel metodo ottimizzato: {str(e)}", "ERROR")
#             return {}
#
#     def _find_next_level(self, current_level):
#         """Trova il prossimo livello di US"""
#         try:
#             rec = [str(i) for i in current_level]
#             value_list_post = self.create_list_values(self.relations['after'], rec)
#
#             res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#             result = [str(e.us) for e in res_t]
#
#             if result:
#                 self.log_message(f"➡️ Prossimo livello: {result[:10]}{'...' if len(result) > 10 else ''}", "DEBUG")
#
#             return result
#         except Exception as e2:
#             self.log_message(f"❌ Errore anche nel metodo classico: {str(e2)}", "ERROR")
#             self.log_message("🛑 ELABORAZIONE FALLITA", "ERROR")
#             return {}
#
#     def find_base_matrix(self):
#         try:
#             self.log_message("🔍 Ricerca US di base...", "DEBUG")
#             res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)
#
#             rec_list = []
#             for rec in res:
#                 rec_list.append(str(rec.us))
#
#             self.log_message(f"📋 Base matrix trovata: {len(rec_list)} US", "DEBUG")
#         # QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(rec_list), QMessageBox.Ok)
#             return rec_list
#         except Exception as e:
#             self.log_message(f"❌ Errore find_base_matrix: {str(e)}", "ERROR")
#             return []
#
#
#     def us_extractor(self, res):
#         self.res = res
#         rec_list = []
#         for rec in self.res:
#             rec_list.append(rec.us)
#         return rec_list
#
#     def insert_into_dict(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#
#         # Ordina la lista prima di inserirla
#         if base_matrix:
#             sorted_matrix = sorted(base_matrix, key=self._create_sort_key)
#             self.order_dict[self.order_count] = sorted_matrix
#             self.log_message(f"📝 Livello {self.order_count}: {len(sorted_matrix)} US inserite", "DEBUG")
#             self.order_count += 1
#
#     def _create_sort_key(self, us_value):
#         """Crea una chiave di ordinamento per i valori US"""
#         import re
#
#         try:
#             us_str = str(us_value).strip().upper()
#
#             # Pattern per diversi tipi di US
#             if re.match(r'^\d+$', us_str):
#                 return (0, int(us_str), "")
#             elif re.match(r'^\d+[A-Z]+$', us_str):
#                 num_part = re.findall(r'\d+', us_str)[0]
#                 text_part = re.findall(r'[A-Z]+', us_str)[0]
#                 return (1, int(num_part), text_part)
#             elif re.match(r'^[A-Z]+\d+$', us_str):
#                 text_part = re.findall(r'[A-Z]+', us_str)[0]
#                 num_part = re.findall(r'\d+', us_str)[0]
#                 return (2, int(num_part), text_part)
#             else:
#                 return (3, 999999, us_str)
#         except:
#             return (999, 999999, str(us_value))
#
#     def insert_into_dict_equal(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#
#         if base_matrix:
#             sorted_matrix = sorted(base_matrix, key=self._create_sort_key)
#             self.order_dict[self.order_count] = sorted_matrix
#             self.order_count += 1
#
#     def remove_from_list_in_dict(self, curr_base_matrix):
#         self.curr_base_matrix = curr_base_matrix
#
#         for k, v in list(self.order_dict.items()):
#             l = v[:]  # Crea una copia della lista
#             for i in self.curr_base_matrix:
#                 try:
#                     l.remove(str(i))
#                 except:
#                     pass
#             self.order_dict[k] = l
#         return
#
#
# class Order_layers_DEPRECATED(object):
#     HOME = os.environ['PYARCHINIT_HOME']
#
#     REPORT_PATH = '{}{}{}'.format(HOME, os.sep, "pyarchinit_Report_folder")
#
#     LISTA_US = []  # lista che contiene tutte le US singole prese dai singoli rapporti stratigrafici
#     DIZ_ORDER_LAYERS = {}  # contiene una serie di chiavi valori dove la chiave e' il livello di ordinamento e il valore l'US relativa
#     MAX_VALUE_KEYS = -1  # contiene l'indice progressivo dei livelli del dizionario
#     TUPLE_TO_REMOVING = []  # contiene le tuple da rimuovere dai rapporti stratigrafici man mano che si passa ad un livello successivo
#     LISTA_RAPPORTI = ""
#
#     """variabili di controllo di paradossi nei rapporti stratigrafici"""
#     status = 0  # contiene lo stato della lunghezza della lista dei rapporti stratigrafici
#     check_status = 0  # il valore aumenta se la lunghezza della lista dei rapporti stratigrafici non cambia. Va in errore dopo 4000 ripetizioni del loop stratigraficocambia
#     stop_while = ''  # assume il valore 'stop' dopo 4000 ripetizioni ed esce dal loop
#
#     def __init__(self, lr):
#         self.LISTA_RAPPORTI = lr  # istanzia la classe con una lista di tuple rappresentanti i rapporti stratigrafici
#
#         # f = open('C:\\test_matrix_1.txt', 'w') #to delete
#         # f.write(str(self.lista_rapporti))
#         # f.close()
#         self.LISTA_RAPPORTI.sort()  # ordina la lista dei rapporti stratigrafici E' IN POSIZIONE GIUSTA??? MEGLIO DENTRO AL WHILE?
#         self.status = len(
#             self.LISTA_RAPPORTI)  # assegna la lunghezza della lista dei rapporti per verificare se cambia nel corso del loop
#
#         # print self.lista_rapporti
#
#     def main(self):
#         # esegue la funzione per creare la lista valori delle US dai singoli rapporti stratigrafici
#         self.add_values_to_lista_us()  # fin qui  e' ok controllo da ufficio
#         # finche la lista US contiene valori la funzione bool ritorna True e il ciclo while prosegue NON E' VVVEROOO!!
#
#         len_lista = len(self.LISTA_RAPPORTI)
#
#         while bool(self.LISTA_RAPPORTI) == True and self.stop_while == '':
#             # viene eseguito il ciclo per ogni US contenuto nella lista delle US
#             # QMessageBox.warning(self, "Pyarchinit", str(self.LISTA_RAPPORTI), #QMessageBox.Ok)
#             self.loop_on_lista_us()
#             # dovrebbero rimanere le US che non hanno altre US, dopo
#         if bool(self.LISTA_RAPPORTI) == False and bool(self.LISTA_US) == True:
#             for sing_us in self.LISTA_US:
#                 self.add_key_value_to_diz(sing_us)
#         return self.DIZ_ORDER_LAYERS
#
#     ##BLOCCO OK
#     def add_values_to_lista_us(self):
#         # crea la lista valori delle US dai singoli rapporti stratigrafici
#         for i in self.LISTA_RAPPORTI:
#             if i[0] == i[1]:
#                 msg = str(i)
#                 filename_errori_in_add_value = '{}{}{}'.format(self.REPORT_PATH, os.sep, 'errori_in_add_value.txt')
#                 f = open(filename_errori_in_add_value, "w")
#                 f.write(msg)
#                 f.close()
#                 # self.stop_while = "stop"
#             else:
#                 if self.LISTA_US.count(i[0]) == 0:
#                     self.LISTA_US.append(i[0])
#                 if self.LISTA_US.count(i[1]) == 0:
#                     self.LISTA_US.append(i[1])
#         self.LISTA_US.sort()
#
#         filename_errori_in_add_value = '{}{}{}'.format(self.REPORT_PATH, os.sep, 'test_lista_us.txt')
#         f = open(filename_errori_in_add_value, "w")
#         f.write(str(self.LISTA_US))
#         f.close()
#
#         # print "lista us", str(self.LISTA_US)
#
#     ##BLOCCO OK
#
#     def loop_on_lista_us(self):
#         # se il valore di stop_while rimane vuoto (ovvero non vi sono paradossi stratigrafici) parte la ricerca del livello da assegnare all'US
#         ##      if self.stop_while == '':
#         for i in self.LISTA_US:
#             if self.check_position(
#                     i) == 1:  # se la funzione check_position ritorna 1 significa che e' stata trovata l'US che va nel prossimo livello e in seguito viene rimossa
#                 self.LISTA_US.remove(i)
#             else:
#                 # se il valore ritornato e' 0 significa che e' necessario passare all'US successiva in lista US e la lista delle tuple da rimuovere e' svuotata
#                 self.TUPLE_TO_REMOVING = []
#                 # se il valore di status non cambia significa che non e' stata trovata l'US da rimuovere. Se cio' accade per + di 4000 volte e' possibile che vi sia un paradosso e lo script va in errore
#             if self.status == len(self.LISTA_RAPPORTI):
#                 self.check_status += 1
#                 # print self.check_status
#                 if self.check_status > 10:
#                     self.stop_while = ''
#             else:
#                 # se entro le 4000 ricerche il valore cambia il check status torna a 0 e lo script va avanti
#                 self.check_status = 0
#
#     def check_position(self, n):
#         # riceve un numero di US dalla lista_US
#         num_us = n
#         # assegna 0 alla variabile check
#         check = 0
#         # inizia l'iterazione sUlla lista rapporti
#         for i in self.LISTA_RAPPORTI:
#             # se la tupla assegnata a i contiene in prima posizione il numero di US, ovvero e' un'US che viene dopo le altre nella sequenza, check diventa 1 e non si ha un nuovo livello stratigrafico
#             if i[1] == num_us:
#                 # print "num_us", num_us
#                 check = 1
#                 self.TUPLE_TO_REMOVING = []
#                 # break
#                 # se invece il valore e' sempre e solo in posizione 1, ovvero e' in cima ai rapporti stratigrafici viene assegnata la tupla di quei rapporti stratigrafici per essere rimossa in seguito
#             elif i[0] == num_us:
#                 msg = "check_tuple: \n" + str(i) + "  Lista rapporti presenti: \n" + str(
#                     self.LISTA_RAPPORTI) + '---' + str(i)
#                 filename_check_position = '{}{}{}'.format(self.REPORT_PATH, os.sep, 'check_tuple.txt')
#                 f = open(filename_check_position, "w")
#                 f.write(msg)
#                 f.close()
#                 self.TUPLE_TO_REMOVING.append(i)
#                 # se alla fine dell'iterazione check e' rimasto 0, significa che quell'US e' in cima ai rapporti stratigrafici e si passa all'assegnazione di un nuovo livello stratigrafico nel dizionario
#         if bool(self.TUPLE_TO_REMOVING):
#             # viene eseguita la funzione di aggiunta valori al dizionario passandogli il numero di US
#             self.add_key_value_to_diz(num_us)
#             # vengono rimosse tutte le tuple in cui e' presente l'us assegnata al dizionario e la lista di tuple viene svuotata
#             for i in self.TUPLE_TO_REMOVING:
#                 try:
#                     self.LISTA_RAPPORTI.remove(i)
#                 except Exception as e:
#                     msg = "check_position: \n" + str(i) + "  Lista rapporti presenti: \n" + str(
#                         self.LISTA_RAPPORTI) + str(e)
#                     filename_check_position = '{}{}{}'.format(self.REPORT_PATH, os.sep, 'check_position.txt')
#                     f = open(filename_check_position, "w")
#                     f.write(msg)
#                     f.close()
#             self.TUPLE_TO_REMOVING = []
#             # la funzione ritorna il valore 1
#             return 1
#
#     def add_key_value_to_diz(self, n):
#         self.num_us_value = n  # numero di US da inserire nel dizionario
#         self.MAX_VALUE_KEYS += 1  # il valore globale del numero di chiave aumenta di 1
#         self.DIZ_ORDER_LAYERS[
#             self.MAX_VALUE_KEYS] = self.num_us_value  # viene assegnata una nuova coppia di chiavi-valori


# class Order_layer_v2(object):
#     order_dict = {}
#     order_count = 0
#     db = ''  # Pyarchinit_db_management('sqlite:////Users//Windows//pyarchinit_DB_folder//pyarchinit_db.sqlite')
#     # db.connection()
#     L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
#     SITO = ""
#     AREA = ""
#
#     def __init__(self, dbconn, SITOol, AREAol):
#         self.db = dbconn
#         self.SITO = SITOol
#         self.AREA = AREAol
#
#     def main_order_layer(self):
#         # ricava la base delle us del matrix a cui non succedono altre US
#         matrix_us_level = self.find_base_matrix()
#
#         self.insert_into_dict(matrix_us_level)
#         # il test per il ciclo while viene settato a 0(zero)
#         test = 0
#         while test == 0:
#             rec_list_str = []
#             for i in matrix_us_level:
#                 rec_list_str.append(str(i))
#                 # cerca prima di tutto se ci sono us uguali o che si legano alle US sottostanti
#                 # QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(i), QMessageBox.Ok)
#             if self.L == 'it':
#                 value_list_equal = self.create_list_values(['Uguale a', 'Si lega a'], rec_list_str)
#             elif self.L == 'de':
#                 value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str)
#             else:
#                 value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str)
#
#             res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
#
#             matrix_us_equal_level = []
#             for r in res:
#                 matrix_us_equal_level.append(str(r.us))
#
#             if matrix_us_equal_level:
#                 self.insert_into_dict(matrix_us_equal_level, 1)
#                 # se res bool == True
#
#                 # aggiunge le us al dizionario nel livello in xui trova l'us uguale a cui è uguale
#                 # se l'US è già presente non la aggiunge
#                 # le us che derivano dall'uguaglianza vanno aggiunte al rec_list_str
#             rec = rec_list_str + matrix_us_equal_level  # rec_list_str+
#             if self.L == 'it':
#                 value_list_post = value_list_equal = self.create_list_values(
#                     ['Copre', 'Riempie', 'Taglia', 'Si appoggia a'], rec)
#             elif self.L == 'de':
#                 value_list_post = value_list_equal = self.create_list_values(
#                     ["Liegt über", "Verfüllt", "Schneidet", "Stützt sich auf"], rec)
#             else:
#                 value_list_post = value_list_equal = self.create_list_values(["Covers", "Fills", "Cuts", "Abuts"], rec)
#
#             res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
#
#             matrix_us_level = []
#             for e in res_t:
#                 matrix_us_level.append(str(e.us))
#
#             if not matrix_us_level:
#                 test = 1
#
#                 return self.order_dict
#             elif self.order_count >= 10000000:
#                 test = 1
#                 #
#
#                 return "error"
#             else:
#                 self.insert_into_dict(matrix_us_level, 1)
#
#     def find_base_matrix(self):
#         res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)
#
#         rec_list = []
#         for rec in res:
#             rec_list.append(str(rec.us))
#         # QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(rec_list), QMessageBox.Ok)
#         return rec_list
#
#     def create_list_values(self, rapp_type_list, value_list):
#         self.rapp_type_list = rapp_type_list
#         self.value_list = value_list
#
#         value_list_to_find = []
#         for sing_value in self.value_list:
#             for sing_rapp in self.rapp_type_list:
#                 sql_query_string = "['%s', '%s']" % (sing_rapp, sing_value)  # funziona!!!
#
#                 value_list_to_find.append(sql_query_string)
#
#         # QMessageBox.warning(None, "rapp1", str(rapp_type_list), QMessageBox.Ok)
#         return value_list_to_find
#
#     def us_extractor(self, res):
#         self.res = res
#         rec_list = []
#         for rec in self.res:
#             rec_list.append(rec.us)
#         return rec_list
#
#     def insert_into_dict(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def insert_into_dict_equal(self, base_matrix, v=0):
#         self.base_matrix = base_matrix
#         if v == 1:
#             self.remove_from_list_in_dict(self.base_matrix)
#         self.order_dict[self.order_count] = self.base_matrix
#         self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio
#
#     def remove_from_list_in_dict(self, curr_base_matrix):
#         self.curr_base_matrix = curr_base_matrix
#
#         for k, v in list(self.order_dict.item
# ▝▜█████▛▘  Sonnet 4.5 · Claude Max
#   ▘▘ ▝▝    /Users/enzo/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/pyarchinit
#
# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
# > Try "fix typecheck errors"
# ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
#   ? for shortcuts                                                                                                                           ⧉ In pyarchinit_pyqgis.pys()):
#             l = v
#             # print self.curr_base_matrix
#             for i in self.curr_base_matrix:
#                 try:
#                     l.remove(str(i))
#                 except:
#                     pass
#             self.order_dict[k] = l
#         return




class Order_layer_v2(object):
    MAX_LOOP_COUNT = 10
    order_dict = {}
    order_count = 0
    db = ''
    L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    SITO = ""
    AREA = ""

    def __init__(self, dbconn, SITOol, AREAol):
        self.db = dbconn
        self.SITO = SITOol
        self.AREA = AREAol

    def center_on_screen(self, widget):
        frame_gm = widget.frameGeometry()
        screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
        center_point = QApplication.desktop().screenGeometry(screen).center()
        frame_gm.moveCenter(center_point)
        widget.move(frame_gm.topLeft())

    # def main_order_layer_old(self):
    #     """
    #
    #     This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.
    #
    #     Returns:
    #     - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 1000.
    #     - "error" (str): If the order_count is greater than or equal to 1000 or if the execution time exceeds 60 seconds.
    #
    #     """
    #     # ricava la base delle us del matrix a cui non succedono altre US
    #
    #     #progress_dialog = ProgressDialog()
    #     matrix_us_level = self.find_base_matrix()
    #     #result = None
    #
    #     self.insert_into_dict(matrix_us_level)
    #     #QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(matrix_us_level), QMessageBox.Ok)
    #     test = 0
    #     start_time = time.time()
    #     error_occurred = False
    #     cycle_count = 0
    #
    #     # Set the maximum value of the progress bar
    #     #progress_bar.setMaximum(1000)
    #     try:
    #         while test == 0:
    #             # your code here
    #             cycle_count += 1
    #
    #             # Check for error
    #             if error_occurred:
    #                 print("An error occurred!")
    #                 break
    #
    #             # Check for cycle count
    #             if cycle_count > 3000:
    #                 print("Maximum cycle count reached!")
    #                 break
    #
    #             rec_list_str = []
    #             for i in matrix_us_level:
    #                 rec_list_str.append(str(i))
    #                 # cerca prima di tutto se ci sono us uguali o che si legano alle US sottostanti
    #             #QMessageBox.warning(None, "Messaggio", "DATA LIST" + str(rec_list_str), QMessageBox.Ok)
    #             if self.L=='it':
    #                 value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as','Connected to'], rec_list_str, self.AREA, self.SITO)
    #             elif self.L=='de':
    #                 value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA, self.SITO)
    #             else:
    #                 value_list_equal = self.create_list_values(['Same as','Connected to'], rec_list_str, self.AREA, self.SITO)
    #
    #             res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
    #
    #             matrix_us_equal_level = []
    #             for r in res:
    #                 matrix_us_equal_level.append(str(r.us))
    #             #QMessageBox.information(None, 'matrix_us_equal_level', f"{value_list_equal}")
    #             if matrix_us_equal_level:
    #                 self.insert_into_dict(matrix_us_equal_level, 1)
    #
    #             rec = rec_list_str+matrix_us_equal_level#rec_list_str+
    #             if self.L=='it':
    #                 value_list_post = self.create_list_values(['>>','Copre', 'Riempie', 'Taglia', 'Si appoggia a','Covers','Fills','Cuts','Abuts'], rec,self.AREA, self.SITO)
    #             elif self.L=='de':
    #                 value_list_post = self.create_list_values(['>>','Liegt über','Verfüllt','Schneidet','Stützt sich auf'], rec,self.AREA, self.SITO)
    #             else:
    #                 value_list_post = self.create_list_values(['>>','Covers','Fills','Cuts','Abuts'], rec,self.AREA, self.SITO)
    #
    #             #QMessageBox.information(None, 'value_list_post', f"{value_list_post}", QMessageBox.Ok)
    #             #try:
    #             res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
    #             matrix_us_level = []
    #             for e in res_t:
    #                 #QMessageBox.information(None, "res_t", f"{e}", QMessageBox.Ok)
    #                 matrix_us_level.append(str(e.us))
    #
    #             if not matrix_us_level or self.order_count >= 3000 or time.time() - start_time > 90:
    #                 test = 1
    #
    #                 return self.order_dict if self.order_count < 3000 else "error"
    #
    #             else:
    #                 self.insert_into_dict(matrix_us_level, 1)
    #         #progress_dialog.closeEvent(Ignore)
    #
    #     except Exception as e:
    #         QMessageBox.warning(None, "Attenzione", "La lista delle us generate supera il limite depth max 1000.\n Usare Postgres per generare l'order layer")

    def main_order_layer(self):
        """
        This method is used to perform the main order layering process. It takes no parameters and returns a dictionary or a string.

        Returns:
        - order_dict (dict): The dictionary containing the ordered matrix of user stories if the order_count is less than 3000.
        - "error" (str): If the order_count is greater than or equal to 3000 or if the execution time exceeds 90 seconds.
        """
        # Importazioni necessarie
        from qgis.PyQt.QtWidgets import QProgressBar, QApplication, QMessageBox
        from qgis.PyQt.QtCore import Qt
        import time

        # Variabili per il controllo dell'esecuzione
        max_cycles = 3000
        max_time = 90  # secondi

        # Azzera order_count se esiste per evitare valori residui da chiamate precedenti
        if hasattr(self, 'order_count'):
            self.order_count = 0
        else:
            self.order_count = 0

        # Resetta order_dict se esiste
        if hasattr(self, 'order_dict'):
            self.order_dict = {}
        else:
            self.order_dict = {}

        # Crea una progress bar più semplice che si aggiorna meno frequentemente
        progress = QProgressBar()
        progress.setWindowTitle("Generazione ordine stratigrafico")
        progress.setGeometry(300, 300, 400, 40)
        progress.setMinimum(0)
        progress.setMaximum(100)
        progress.setValue(0)
        progress.setTextVisible(True)
        progress.setFormat("Inizializzazione...")

        try:
            # Utilizziamo la classe Qt di QGIS
            progress.setWindowModality(Qt.WindowModal)
            progress.setAlignment(Qt.AlignmentFlag.AlignCenter)
        except AttributeError:
            pass

        progress.show()
        QApplication.processEvents()
        time.sleep(0.2)  # Pausa per assicurarsi che la UI si aggiorni

        # Controlla se siamo connessi a SQLite
        is_sqlite = False
        try:
            if 'sqlite' in str(self.db.engine.url).lower():
                is_sqlite = True
                print("Rilevata connessione SQLite")
        except:
            print("Impossibile determinare il tipo di database")

        try:
            # Fase 1: Trova la base del matrix
            progress.setValue(10)
            progress.setFormat("Ricerca base matrix...")
            QApplication.processEvents()

            matrix_us_level = self.find_base_matrix()
            if not matrix_us_level:
                progress.setValue(100)
                progress.setFormat("Nessuna base matrix trovata!")
                QApplication.processEvents()
                time.sleep(1)
                progress.close()
                QMessageBox.warning(None, "Attenzione", "Nessuna US di base trovata per iniziare il matrix!")
                return "error"

            progress.setValue(15)
            progress.setFormat("Inserimento dati iniziali...")
            QApplication.processEvents()

            # Inseriamo i dati iniziali nel dizionario
            self.insert_into_dict(matrix_us_level)
            print(f"Inseriti {len(matrix_us_level)} record iniziali nel dizionario")

            # Variabili per il ciclo principale
            test = 0
            start_time = time.time()
            cycle_count = 0

            progress.setValue(20)
            progress.setFormat("Avvio elaborazione...")
            QApplication.processEvents()
            time.sleep(0.2)

            # Array per monitorare quando aggiornare la UI
            update_cycles = [1, 5, 10, 25, 50, 100, 200, 500, 1000, 1500, 2000, 2500, 3000]

            # Ciclo principale
            while test == 0:
                cycle_count += 1

                # Aggiorna progress bar solo in cicli specifici o ogni 100 cicli dopo i primi 500
                should_update = (cycle_count in update_cycles) or (cycle_count > 500 and cycle_count % 100 == 0)

                if should_update:
                    # Calcola percentuale basata sul numero di cicli
                    progress_percentage = 20 + min(75, (cycle_count / max_cycles) * 75)
                    progress.setValue(int(progress_percentage))
                    progress.setFormat(f"Ciclo {cycle_count}/{max_cycles} ({int(progress_percentage)}%)")
                    QApplication.processEvents()
                    print(f"Ciclo {cycle_count}: order_count = {self.order_count}")

                # Ottieni tutti gli elementi US nel dizionario corrente
                rec_list_str = []
                for i in matrix_us_level:
                    rec_list_str.append(str(i))

                # Cerca US che sono uguali o si legano alle US esistenti
                if self.L == 'it':
                    value_list_equal = self.create_list_values(['Uguale a', 'Si lega a', 'Same as', 'Connected to'],
                                                               rec_list_str, self.AREA, self.SITO)
                elif self.L == 'de':
                    value_list_equal = self.create_list_values(["Entspricht", "Bindet an"], rec_list_str, self.AREA,
                                                               self.SITO)
                else:
                    value_list_equal = self.create_list_values(['Same as', 'Connected to'], rec_list_str, self.AREA,
                                                               self.SITO)

                # Ottieni i risultati usando la funzione appropriate
                # try:
                res = self.db.query_in_contains(value_list_equal, self.SITO, self.AREA)
                # except Exception as e:
                #     print( f"query_in_contains fallita: {str(e)}")
                #     if is_sqlite:
                #         try:
                #             res = self.db.query_in_contains_onlysqlite(value_list_equal, self.SITO, self.AREA)
                #         except Exception as e2:
                #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
                #             res = []
                #     else:
                #         res = []

                # Elabora i risultati per i legami uguali
                matrix_us_equal_level = []
                for r in res:
                    matrix_us_equal_level.append(str(r.us))

                # Aggiungi i risultati al dizionario se ce ne sono
                if matrix_us_equal_level:
                    self.insert_into_dict(matrix_us_equal_level, 1)
                    # if should_update:
                    # print( f"Ciclo {cycle_count}: Aggiunti {len(matrix_us_equal_level)} elementi 'equal'")

                # Combina le liste per la prossima ricerca
                rec = rec_list_str + matrix_us_equal_level

                # Cerca US che sono coperti, riempiti, ecc.
                if self.L == 'it':
                    value_list_post = self.create_list_values(
                        ['>>', 'Copre', 'Riempie', 'Taglia', 'Si appoggia a', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
                        self.AREA, self.SITO)
                elif self.L == 'de':
                    value_list_post = self.create_list_values(
                        ['>>', 'Liegt über', 'Verfüllt', 'Schneidet', 'Stützt sich auf'], rec, self.AREA, self.SITO)
                else:
                    value_list_post = self.create_list_values(['>>', 'Covers', 'Fills', 'Cuts', 'Abuts'], rec,
                                                              self.AREA, self.SITO)

                # Ottieni i risultati usando la funzione appropriate
                # try:
                res_t = self.db.query_in_contains(value_list_post, self.SITO, self.AREA)
                # except Exception as e:
                #     print( f"query_in_contains fallita: {str(e)}")
                #     if is_sqlite:
                #         try:
                #             res_t = self.db.query_in_contains_onlysqlite(value_list_post, self.SITO, self.AREA)
                #         except Exception as e2:
                #             print( f"Anche query_in_contains_onlysqlite fallita: {str(e2)}")
                #             res_t = []
                #     else:
                #         res_t = []

                # Elabora i risultati
                matrix_us_level = []
                for e in res_t:
                    matrix_us_level.append(str(e.us))

                # Controlla se è il momento di terminare
                elapsed_time = time.time() - start_time
                if not matrix_us_level or self.order_count >= max_cycles or elapsed_time > max_time:
                    test = 1

                    # Aggiorna la progress bar al 100%
                    progress.setValue(100)

                    if not matrix_us_level:
                        progress.setFormat(f"Completato! Cicli: {cycle_count}, Record: {self.order_count}")
                    elif self.order_count >= max_cycles:
                        progress.setFormat(f"Limite di record raggiunto: {self.order_count}")
                    elif elapsed_time > max_time:
                        progress.setFormat(f"Tempo massimo superato: {int(elapsed_time)}s")

                    QApplication.processEvents()
                    time.sleep(1)
                    progress.close()

                    print(f"Completato! order_count = {self.order_count}, order_dict size = {len(self.order_dict)}")

                    if self.order_count < max_cycles:
                        return self.order_dict
                    else:
                        return "error"
                else:
                    # Aggiungi i nuovi elementi al dizionario
                    previous_count = self.order_count
                    self.insert_into_dict(matrix_us_level, 1)
                    if should_update and (self.order_count > previous_count):
                        print(f"Ciclo {cycle_count}: Aggiunti {self.order_count - previous_count} nuovi elementi")

            # Questa parte non dovrebbe mai essere raggiunta, ma per sicurezza:
            progress.close()
            return self.order_dict if self.order_count < max_cycles else "error"

        except Exception as e:
            # Gestione degli errori
            error_msg = str(e)
            QMessageBox.information(None, "Avviso", f"Errore nell'elaborazione: {error_msg}")

            progress.setValue(100)
            short_error = error_msg[:30] + "..." if len(error_msg) > 30 else error_msg
            progress.setFormat(f"Errore: {short_error}")
            QApplication.processEvents()
            time.sleep(1)
            progress.close()

            QMessageBox.warning(None, "Attenzione",
                                f"Errore durante la generazione dell'order layer: {error_msg}\n" +
                                "La lista delle us generate supera il limite o si è verificato un errore.\n" +
                                "Usare Postgres per generare l'order layer")
            return "error"

    def find_base_matrix(self):
        res = self.db.select_not_like_from_db_sql(self.SITO, self.AREA)

        rec_list = []
        for rec in res:
            rec_list.append(str(rec.us))
        # QMessageBox.warning(None, "Messaggio", "find base_matrix by sql" + str(rec_list), QMessageBox.Ok)
        return rec_list

    def create_list_values(self, rapp_type_list, value_list, ar, si):
        self.rapp_type_list = rapp_type_list
        self.value_list = value_list
        self.ar = ar
        self.si = si

        value_list_to_find = []
        # QMessageBox.warning(None, "rapp1", str(self.rapp_type_list) + '-' + str(self.value_list), QMessageBox.Ok)
        for sing_value in self.value_list:
            for sing_rapp in self.rapp_type_list:
                sql_query_string = "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, self.ar, self.si)  # funziona!!!

                value_list_to_find.append(sql_query_string)

        # QMessageBox.warning(None, "rapp1", str(value_list_to_find), QMessageBox.Ok)
        return value_list_to_find

    def us_extractor(self, res):
        self.res = res
        rec_list = []
        for rec in self.res:
            rec_list.append(rec.us)
        return rec_list

    def insert_into_dict(self, base_matrix, v=0):
        self.base_matrix = base_matrix
        if v == 1:
            self.remove_from_list_in_dict(self.base_matrix)
        self.order_dict[self.order_count] = self.base_matrix
        self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio

    def insert_into_dict_equal(self, base_matrix, v=0):
        self.base_matrix = base_matrix
        if v == 1:
            self.remove_from_list_in_dict(self.base_matrix)
        self.order_dict[self.order_count] = self.base_matrix
        self.order_count += 1  # aggiunge un nuovo livello di ordinamento ad ogni passaggio

    def remove_from_list_in_dict(self, curr_base_matrix):
        self.curr_base_matrix = curr_base_matrix

        for k, v in list(self.order_dict.items()):
            l = v
            # print self.curr_base_matrix
            for i in self.curr_base_matrix:
                try:
                    l.remove(str(i))
                except:
                    pass
            self.order_dict[k] = l
        return


class LogHandler(logging.Handler):
    """Handler personalizzato per mostrare i log in un QTextEdit"""

    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record)
        # Colora i messaggi in base al livello
        if record.levelno >= logging.ERROR:
            html_msg = f'<span style="color: red;">{msg}</span>'
        elif record.levelno >= logging.WARNING:
            html_msg = f'<span style="color: orange;">{msg}</span>'
        elif record.levelno >= logging.INFO:
            html_msg = f'<span style="color: black;">{msg}</span>'
        else:
            html_msg = f'<span style="color: gray;">{msg}</span>'

        self.text_widget.append(html_msg)
        # Scrolla automaticamente alla fine
        scrollbar = self.text_widget.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        QApplication.processEvents()


class Order_layer_graph(object):  # Rinominata per compatibilità con il codice esistente
    """
    Versione ottimizzata con grafi in memoria per il calcolo del matrix stratigrafico.
    Carica tutti i dati in memoria una volta sola, evitando query ripetute.
    """
    MAX_LOOP_COUNT = 10
    order_dict = {}
    order_count = 0
    db = ''
    L = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    SITO = ""
    AREA = ""

    def __init__(self, dbconn, SITOol, AREAol):
        self.db = dbconn
        self.SITO = SITOol
        self.AREA = AREAol
        self.order_dict = {}
        self.order_count = 0

        # Strutture dati per il grafo
        self.graph_edges = defaultdict(set)  # nodo -> set di successori
        self.graph_reverse = defaultdict(set)  # nodo -> set di predecessori
        self.us_equals = defaultdict(set)  # nodo -> set di nodi uguali
        self.all_us = set()  # tutti i nodi del grafo

        # Widget per progress e log
        self.progress_widget = None
        self.log_widget = None

        # Variabile di backup per i livelli
        self.generated_levels = []

        # Setup logging
        self._setup_logging()

    def _setup_logging(self):
        """Configura il sistema di logging"""
        # Crea directory logs se non esiste
        log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # Configura il logger
        log_file = os.path.join(log_dir, f'order_layer_{self.SITO}_{self.AREA}_{time.strftime("%Y%m%d_%H%M%S")}.log')

        self.logger = logging.getLogger(f'OrderLayer_{self.SITO}_{self.AREA}')
        self.logger.setLevel(logging.DEBUG)

        # Rimuovi handler esistenti
        self.logger.handlers = []

        # File handler
        fh = logging.FileHandler(log_file)
        fh.setLevel(logging.DEBUG)

        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        self.logger.addHandler(fh)

        self.logger.info(f"Inizializzazione Order_layer_graph per {self.SITO} - {self.AREA}")

    def center_on_screen(self, widget):
        frame_gm = widget.frameGeometry()
        screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
        center_point = QApplication.desktop().screenGeometry(screen).center()
        frame_gm.moveCenter(center_point)
        widget.move(frame_gm.topLeft())

    def _create_progress_widget(self):
        """Crea un widget che contiene progress bar e area log"""
        # Widget contenitore
        self.progress_widget = QWidget()
        self.progress_widget.setWindowTitle("Generazione ordine stratigrafico")
        self.progress_widget.setMinimumWidth(600)
        self.progress_widget.setMinimumHeight(400)

        # Layout verticale
        layout = QVBoxLayout()

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Inizializzazione...")
        layout.addWidget(self.progress_bar)

        # Text edit per i log
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(300)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #f5f5f5;
                border: 1px solid #ccc;
                font-family: monospace;
                font-size: 10pt;
            }
        """)
        layout.addWidget(self.log_text)

        self.progress_widget.setLayout(layout)

        # Aggiungi handler per il log widget
        widget_handler = LogHandler(self.log_text)
        widget_handler.setFormatter(logging.Formatter('%(levelname)s - %(message)s'))
        self.logger.addHandler(widget_handler)

        # Centra e mostra
        self.center_on_screen(self.progress_widget)
        self.progress_widget.show()

        try:
            self.progress_widget.setWindowModality(Qt.WindowModal)
        except AttributeError:
            pass

        QApplication.processEvents()

    def compute(self, reverse_order=True):
        """The same order as ``main_order_layer``, without its window: a
        progress bar that shows nothing stands in for it (the StratiGraph pull
        recomputes the order after writing a room into the records). Returns
        the order dict, or ``"error"``. Call it on the GUI thread: the steps
        process events."""
        class _Quiet:
            def __getattr__(self, _name):
                return lambda *a, **k: None
        self.progress_widget = None
        self.progress_bar = _Quiet()
        try:
            if not self._load_all_data() or not self.all_us or not self._build_graph():
                return "error"
            levels = self._topological_sort_with_levels(reverse_order=reverse_order)
            if not levels and getattr(self, "generated_levels", None):
                levels = self.generated_levels
            if not levels:
                return "error"
            self.order_dict = {i: list(units) for i, units in enumerate(levels) if units}
            self.order_count = len(self.order_dict)
            return self.order_dict
        except Exception as e:  # noqa: BLE001
            self.logger.error(f"compute: {type(e).__name__}: {e}", exc_info=True)
            return "error"

    def main_order_layer(self, reverse_order=True):
        """
        Metodo principale che calcola l'ordine stratigrafico usando grafi in memoria.

        Args:
            reverse_order (bool): Se True, ordina da antico a recente (default).
                                 Se False, ordina da recente ad antico.

        Returns:
        - order_dict (dict): Il dizionario con l'ordinamento delle US per livelli
        - "error" (str): In caso di errore
        """
        # Crea widget progress con log
        self._create_progress_widget()
        time.sleep(0.2)

        try:
            # Fase 1: Carica tutti i dati in memoria
            self.progress_bar.setValue(10)
            self.progress_bar.setFormat("Caricamento dati dal database...")
            self.logger.info("Avvio caricamento dati dal database...")
            QApplication.processEvents()

            if not self._load_all_data():
                self.progress_widget.close()
                self.logger.error("Errore nel caricamento dei dati dal database")
                QMessageBox.warning(None, "Attenzione", "Errore nel caricamento dei dati")
                return "error"

            # Verifica che ci siano dati
            if not self.all_us:
                self.logger.error("=" * 50)
                self.logger.error(f"NESSUNA US TROVATA per:")
                self.logger.error(f"  Sito: '{self.SITO}'")
                self.logger.error(f"  Area: '{self.AREA}'")
                self.logger.error("=" * 50)
                self.logger.error("POSSIBILI CAUSE:")
                self.logger.error("1. Il sito/area non esiste nel database")
                self.logger.error("2. Errore di digitazione nel nome sito/area")
                self.logger.error("3. Nessuna US inserita per questo sito/area")
                self.logger.error("=" * 50)

                self.progress_bar.setFormat("ERRORE: Nessuna US trovata")
                self.progress_bar.setStyleSheet("QProgressBar { color: red; }")
                return "error"

            # Fase 2: Costruisci il grafo
            self.progress_bar.setValue(30)
            self.progress_bar.setFormat("Costruzione grafo stratigrafico...")
            self.logger.info("Costruzione del grafo stratigrafico...")
            QApplication.processEvents()

            if not self._build_graph():
                self.progress_widget.close()
                return "error"

            # Fase 3: Calcola l'ordinamento topologico
            self.progress_bar.setValue(60)
            self.progress_bar.setFormat("Calcolo sequenza stratigrafica...")
            self.logger.info("Inizio calcolo sequenza stratigrafica...")
            QApplication.processEvents()

            # Fase 3: Calcola l'ordinamento topologico
            self.progress_bar.setValue(60)
            self.progress_bar.setFormat("Calcolo sequenza stratigrafica...")
            self.logger.info("Inizio calcolo sequenza stratigrafica...")
            QApplication.processEvents()

            # DEBUG: Verifica stato prima della chiamata
            self.logger.info(f"DEBUG MAIN: Prima di chiamare topological_sort. all_us={len(self.all_us)}")

            # Genera i livelli
            levels = self._topological_sort_with_levels(reverse_order=reverse_order)

            # DEBUG: Verifica risultato
            self.logger.info(f"DEBUG MAIN: Dopo topological_sort. levels type={type(levels)}, is None={levels is None}")
            if levels is not None:
                self.logger.info(f"DEBUG MAIN: levels length={len(levels)}")

            # Controlla anche variabili di backup
            if hasattr(self, 'generated_levels'):
                self.logger.info(f"DEBUG MAIN: generated_levels exists, length={len(self.generated_levels)}")

            if hasattr(self.__class__, '_debug_levels'):
                self.logger.info(f"DEBUG MAIN: _debug_levels exists, length={len(self.__class__._debug_levels)}")
                if not levels and self.__class__._debug_levels:
                    self.logger.warning("DEBUG MAIN: Uso _debug_levels di emergenza")
                    levels = self.__class__._debug_levels

            # Usa i livelli di backup se necessario
            if not levels and hasattr(self, 'generated_levels') and self.generated_levels:
                self.logger.warning("Uso livelli di backup")
                levels = self.generated_levels

            # Verifica risultato
            if not levels:
                self.logger.error("ERRORE: Nessun livello generato!")
                self.progress_bar.setFormat("ERRORE: Impossibile generare matrix")
                self.progress_bar.setStyleSheet("QProgressBar { color: red; }")
                return "error"

            self.logger.info(f"Matrix generato con successo: {len(levels)} livelli")

            # Fase 4: Costruisci il risultato con indici sequenziali corretti
            self.progress_bar.setValue(90)
            self.progress_bar.setFormat("Preparazione risultati...")
            self.logger.info("Preparazione risultati finali...")
            QApplication.processEvents()

            # IMPORTANTE: Usa indici sequenziali corretti
            self.order_dict = {}
            self.order_count = 0

            # Verifica che levels non sia None o vuoto
            if not levels or len(levels) == 0:
                self.logger.error("ERRORE CRITICO: Nessun livello generato!")
                self.progress_bar.setFormat("ERRORE: Nessun livello generato")
                self.progress_bar.setStyleSheet("QProgressBar { color: red; }")
                return "error"

            # Se arriviamo qui, abbiamo dei livelli validi
            for level_idx, units in enumerate(levels):
                if units:
                    # Usa level_idx direttamente per avere sequenza 0, 1, 2, 3...
                    self.order_dict[level_idx] = list(units)
                    self.order_count = level_idx + 1

            # Log del risultato
            self.logger.info(f"Matrix completato: {len(self.order_dict)} livelli, {len(self.all_us)} US")
            self.logger.info("=== RISULTATI FINALI ===")
            for level in sorted(self.order_dict.keys()):
                units_str = ', '.join(sorted(self.order_dict[level]))
                if len(units_str) > 100:  # Tronca se troppo lungo
                    units_str = units_str[:100] + '...'
                self.logger.info(f"Livello {level}: {units_str}")

            # Completato calcolo matrix
            self.progress_bar.setValue(100)
            self.progress_bar.setFormat(f"Matrix calcolato! {len(self.order_dict)} livelli, {len(self.all_us)} US")
            self.logger.info("Matrix calcolato con successo. Pronto per aggiornamento database.")
            QApplication.processEvents()

            # NON chiudere la finestra - sarà chiusa dopo l'aggiornamento del database
            return self.order_dict

        except Exception as e:
            error_type = type(e).__name__
            self.logger.error(f"Errore durante la generazione dell'order layer: {error_type} - {str(e)}", exc_info=True)

            # Analizza il tipo di errore e fornisci suggerimenti
            error_msg, solution = self._analyze_error(e)

            # Mostra l'errore nel widget
            self.progress_bar.setFormat("ERRORE! Vedi dettagli sotto")
            self.progress_bar.setStyleSheet("QProgressBar { color: red; }")

            self.logger.error("=" * 50)
            self.logger.error(f"TIPO ERRORE: {error_type}")
            self.logger.error(f"DETTAGLIO: {error_msg}")
            self.logger.error(f"SOLUZIONE: {solution}")
            self.logger.error("=" * 50)

            # Aggiungi pulsante per chiudere manualmente
            if hasattr(self, 'progress_widget'):
                self.progress_widget.setWindowTitle("ERRORE - Generazione Matrix")
                self.logger.info("\nPremere X per chiudere questa finestra")

            QApplication.processEvents()
            return "error"

    def _analyze_error(self, error):
        """
        Analizza l'errore e fornisce suggerimenti specifici per risolverlo
        """
        error_type = type(error).__name__
        error_str = str(error)

        # Database connection errors
        if "connection" in error_str.lower() or "connect" in error_str.lower():
            return (
                "Errore di connessione al database",
                "Verificare che il database sia accessibile e le credenziali siano corrette"
            )

        # Table not found
        elif "us_table" in error_str.lower() and ("exist" in error_str.lower() or "found" in error_str.lower()):
            return (
                "Tabella 'us_table' non trovata nel database",
                "Verificare che il database sia inizializzato correttamente con tutte le tabelle richieste"
            )

        # Column errors
        elif "column" in error_str.lower() or "attribute" in error_str.lower():
            return (
                "Colonna mancante o nome campo errato",
                "Verificare che la struttura del database sia aggiornata. Potrebbe essere necessario aggiornare lo schema."
            )

        # NoneType errors
        elif "'NoneType' object is not iterable" in error_str:
            return (
                "Nessun dato da processare o risultato vuoto",
                "Verificare che esistano US per il sito/area selezionato e che abbiano relazioni valide"
            )

        # Empty dataset
        elif error_type == "IndexError" or "list index out of range" in error_str:
            return (
                "Dati mancanti o formato non valido nei rapporti stratigrafici",
                "Verificare che i rapporti siano inseriti correttamente nel formato [['tipo_rapporto', 'us_target', ...]]"
            )

        # SQL syntax errors
        elif "syntax" in error_str.lower() or "sql" in error_str.lower():
            return (
                "Errore di sintassi SQL",
                "Verificare che non ci siano caratteri speciali nei nomi di sito/area. Usare solo lettere, numeri e underscore."
            )

        # Permission errors
        elif "permission" in error_str.lower() or "denied" in error_str.lower():
            return (
                "Permessi insufficienti sul database",
                "Verificare di avere i permessi di lettura sul database e le tabelle"
            )

        # Memory errors
        elif error_type == "MemoryError":
            return (
                "Memoria insufficiente per processare i dati",
                "Il dataset è troppo grande. Provare a processare aree più piccole o aumentare la memoria disponibile."
            )

        # Generic errors
        else:
            return (
                f"{error_type}: {error_str[:200]}...",
                "Controllare il log completo per maggiori dettagli. Verificare che tutti i dati siano corretti."
            )

    def _detect_database_type(self):
        """Rileva il tipo di database (SQLite o PostgreSQL)"""
        try:
            db_url = str(self.db.engine.url)
            if 'sqlite' in db_url.lower():
                return 'SQLite'
            elif 'postgres' in db_url.lower():
                return 'PostgreSQL'
            else:
                return 'Unknown'
        except:
            return 'Unknown'

    def _load_all_data(self):
        """Carica tutti i dati delle US dal database in memoria"""
        try:
            # Rileva tipo database
            db_type = self._detect_database_type()
            self.logger.info(f"Tipo database rilevato: {db_type}")

            # Query per ottenere tutte le US e i loro rapporti
            query = f"""
            SELECT us, rapporti 
            FROM us_table 
            WHERE sito = '{self.SITO}' AND area = '{self.AREA}'
            """

            self.logger.debug(f"Esecuzione query: {query}")

            # Esegui query con gestione errori specifica
            try:
                result = self.db._execute_sql(query)
            except Exception as db_error:
                self.logger.error(f"Errore esecuzione query: {str(db_error)}")
                # Fornisci suggerimenti specifici per il tipo di database
                if db_type == 'SQLite':
                    self.logger.error("Per SQLite: verificare che il file .sqlite esista e sia accessibile")
                elif db_type == 'PostgreSQL':
                    self.logger.error("Per PostgreSQL: verificare connessione, username, password e nome database")
                raise

            self.us_data = {}
            count = 0
            for row in result:
                us = str(row.us)
                rapporti = row.rapporti if row.rapporti else ""
                self.us_data[us] = rapporti
                self.all_us.add(us)
                count += 1

                # Aggiorna log ogni 50 US
                if count % 50 == 0:
                    self.logger.debug(f"Caricate {count} US...")
                    QApplication.processEvents()

            if count == 0:
                self.logger.warning(f"ATTENZIONE: Nessuna US trovata per sito '{self.SITO}' e area '{self.AREA}'")
                self.logger.warning("Verificare che esistano dati per questo sito/area nel database")
            else:
                self.logger.info(f"Completato: caricate {len(self.us_data)} US dal database")

            return True

        except Exception as e:
            error_msg, solution = self._analyze_error(e)
            self.logger.error(f"Errore nel caricamento dati: {error_msg}")
            self.logger.error(f"Suggerimento: {solution}")
            return False

    def _build_graph(self):
        """Costruisce il grafo delle relazioni stratigrafiche"""
        try:
            # Use the central i18n module which covers all 10 languages
            # '>' is s3dgraphy's only voice for is_after (temporal precedence,
            # same direction as Copre) since 1.6.0.dev139: without it the
            # precedences synced from Extended Matrix leave the order. '<'
            # is the reciprocal row, like Coperto da, and stays out.
            rel_covers = list(COVERS_GROUP | FILLS_GROUP | CUTS_GROUP | ABUTS_GROUP | frozenset(['>>', '>']))
            rel_equals = list(SAME_AS_GROUP | CONNECTED_GROUP)
            # «copre» is «Copre»: rapporti written by some imports are lower
            # case, and were left out of the order (27 Nov 2026)
            covers_key = {str(r).strip().lower() for r in rel_covers}
            equals_key = {str(r).strip().lower() for r in rel_equals}

            self.logger.info(f"Relazioni di copertura riconosciute: {rel_covers}")
            self.logger.info(f"Relazioni di uguaglianza riconosciute: {rel_equals}")

            # Contatori per log
            rel_count = 0
            error_count = 0

            # Analizza ogni US
            for us, rapporti_str in self.us_data.items():
                if not rapporti_str:
                    continue

                try:
                    # Parse dei rapporti
                    if rapporti_str.startswith('['):
                        rapporti_list = ast.literal_eval(rapporti_str)
                    else:
                        continue

                    for rapporto in rapporti_list:
                        if isinstance(rapporto, list) and len(rapporto) >= 2:
                            rel_type = rapporto[0]
                            rel_key = str(rel_type).strip().lower()
                            target_us = str(rapporto[1])

                            # Aggiungi target_us al set di tutti i nodi
                            self.all_us.add(target_us)

                            # Relazioni di copertura (us copre target_us = us è più recente, target_us è più antica)
                            # Nel grafo: us -> target_us (us dipende da target_us, che deve essere processata prima)
                            if rel_key in covers_key:
                                self.graph_edges[us].add(target_us)
                                self.graph_reverse[target_us].add(us)
                                rel_count += 1
                                self.logger.debug(f"Aggiunta relazione: {us} -> {target_us} ({rel_type})")

                            # Relazioni di uguaglianza
                            elif rel_key in equals_key:
                                self.us_equals[us].add(target_us)
                                self.us_equals[target_us].add(us)
                                rel_count += 1
                                self.logger.debug(f"Aggiunta uguaglianza: {us} = {target_us}")

                except IndexError as e:
                    # Log dell'errore senza interrompere il processo
                    error_count += 1
                    if error_count == 1:  # Solo al primo errore mostra esempio
                        self.logger.warning("=" * 50)
                        self.logger.warning("ERRORE DI FORMATO NEI RAPPORTI")
                        self.logger.warning(f"US {us}: IndexError - {str(e)}")
                        self.logger.warning(f"Rapporto errato: {rapporti_str[:100]}...")
                        self.logger.warning("FORMATO CORRETTO:")
                        self.logger.warning("[['Copre', '101'], ['Si lega a', '102'], ['Riempie', '103']]")
                        self.logger.warning("Ogni rapporto deve avere: ['tipo_rapporto', 'us_target']")
                        self.logger.warning("=" * 50)
                    else:
                        self.logger.debug(f"IndexError per US {us}")
                    continue
                except Exception as e:
                    error_count += 1
                    self.logger.warning(f"Errore parsing rapporti per US {us}: {str(e)}")
                    continue

            # Log statistiche grafo
            total_edges = sum(len(v) for v in self.graph_edges.values())
            self.logger.info(
                f"Grafo costruito: {len(self.all_us)} nodi, {total_edges} archi, {rel_count} relazioni totali")
            if error_count > 0:
                self.logger.warning(f"Trovati {error_count} errori durante il parsing (ignorati)")

            # Verifica se il grafo è vuoto
            if len(self.all_us) > 0 and total_edges == 0:
                self.logger.warning("=" * 50)
                self.logger.warning("ATTENZIONE: Grafo senza relazioni!")
                self.logger.warning("Le US esistono ma non hanno relazioni stratigrafiche valide")
                self.logger.warning("Possibili cause:")
                self.logger.warning("1. Campo 'rapporti' vuoto per tutte le US")
                self.logger.warning("2. Formato rapporti non riconosciuto")
                self.logger.warning("3. Tipi di rapporto non corrispondenti alla lingua")
                self.logger.warning(f"Lingua rilevata: {self.L}")
                self.logger.warning("=" * 50)

            # Rimuovi eventuali cicli
            self._remove_cycles()

            return True

        except Exception as e:
            self.logger.error(f"Errore nella costruzione del grafo: {str(e)}", exc_info=True)
            return False

    def _remove_cycles(self):
        """Identifica e rimuove i cicli nel grafo — Rust fast path con fallback Python"""
        self.logger.info("Ricerca cicli nel grafo...")

        # Try Rust fast path
        try:
            from modules._rust_bridge import rust_bridge
            if rust_bridge.is_available():
                edges = []
                for from_node, targets in self.graph_edges.items():
                    for to_node in targets:
                        edges.append((str(from_node), str(to_node)))

                clean_edges, cycles_found = rust_bridge.detect_and_remove_cycles(edges)

                if cycles_found:
                    self.logger.warning(f"Trovati {len(cycles_found)} cicli (Rust engine)")
                    # Rebuild graph_edges from clean edges
                    self.graph_edges = defaultdict(set)
                    self.graph_reverse = defaultdict(set)
                    for from_node, to_node in clean_edges:
                        self.graph_edges[from_node].add(to_node)
                        self.graph_reverse[to_node].add(from_node)
                    for i, cycle in enumerate(cycles_found[:5]):
                        self.logger.info(
                            f"Ciclo {i + 1}: {' -> '.join(cycle[:3])}...")
                else:
                    self.logger.info("Nessun ciclo trovato (Rust engine)")
                return
        except Exception as e:
            self.logger.debug(f"Rust engine non disponibile, uso Python: {e}")

        # Python fallback (iterative DFS)
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {node: WHITE for node in self.all_us}
        cycles_found = []

        for start in self.all_us:
            if color[start] != WHITE:
                continue

            # Iterative DFS using explicit stack
            path = [start]
            path_set = {start}
            color[start] = GRAY
            neighbor_iters = [iter(self.graph_edges.get(start, set()))]

            while neighbor_iters:
                try:
                    neighbor = next(neighbor_iters[-1])
                except StopIteration:
                    # Backtrack
                    node = path.pop()
                    path_set.discard(node)
                    color[node] = BLACK
                    neighbor_iters.pop()
                    continue

                if color[neighbor] == GRAY and neighbor in path_set:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:]
                    cycles_found.append(cycle)
                elif color[neighbor] == WHITE:
                    color[neighbor] = GRAY
                    path.append(neighbor)
                    path_set.add(neighbor)
                    neighbor_iters.append(iter(self.graph_edges.get(neighbor, set())))

        # Rimuovi cicli trovati
        if cycles_found:
            self.logger.warning(f"Trovati {len(cycles_found)} cicli nel grafo")
            for i, cycle in enumerate(cycles_found):
                if len(cycle) >= 2:
                    from_node = cycle[-1]
                    to_node = cycle[0]
                    if to_node in self.graph_edges.get(from_node, set()):
                        self.graph_edges[from_node].remove(to_node)
                        self.graph_reverse[to_node].discard(from_node)
                        self.logger.info(
                            f"Ciclo {i + 1}: rimosso arco {from_node} -> {to_node} ({' -> '.join(cycle[:3])}...)")
        else:
            self.logger.info("Nessun ciclo trovato nel grafo")

    def _topological_sort_with_levels(self, reverse_order=True):
        """
        Esegue l'ordinamento topologico restituendo i livelli.
        Usa l'algoritmo di Kahn modificato per raggruppare per livelli.
        Rust fast path con fallback Python.

        Args:
            reverse_order (bool): Se True, inverte i livelli per ottenere ordine antico→recente.
                                 Se False, mantiene l'ordine diretto (recente→antico).
                                 Default: True (comportamento attuale)
        """
        # Try Rust fast path for the core algorithm
        try:
            from modules._rust_bridge import rust_bridge
            if rust_bridge.is_available():
                edges = []
                for from_node, targets in self.graph_edges.items():
                    for to_node in targets:
                        edges.append((str(from_node), str(to_node)))

                levels = rust_bridge.topological_sort_with_levels(edges, reverse_order=reverse_order)
                self.logger.info(f"Ordinamento topologico (Rust engine): {len(levels)} livelli")

                # Apply us_equals grouping in Python
                for i, level in enumerate(levels):
                    expanded = set(level)
                    for node in level:
                        for equal_node in self.us_equals.get(node, set()):
                            expanded.add(equal_node)
                    levels[i] = sorted(list(expanded))

                self.progress_bar.setValue(90)
                QApplication.processEvents()
                return levels
        except Exception as e:
            self.logger.debug(f"Rust topo sort non disponibile, uso Python: {e}")

        # Python fallback — Calcola i gradi entranti
        in_degree = {}
        for node in self.all_us:
            in_degree[node] = len(self.graph_reverse.get(node, set()))

        # Trova i nodi senza predecessori (base del matrix)
        queue = deque([n for n in self.all_us if in_degree[n] == 0])
        levels = []
        processed = set()

        self.logger.info(f"US di base (senza predecessori): {sorted(list(queue))}")

        level_num = 0
        while queue:
            # Processa tutti i nodi del livello corrente
            current_level = set()
            next_queue = deque()

            for node in queue:
                if node not in processed:
                    current_level.add(node)
                    processed.add(node)

                    # Aggiungi anche i nodi "uguali"
                    for equal_node in self.us_equals.get(node, set()):
                        if equal_node not in processed:
                            current_level.add(equal_node)
                            processed.add(equal_node)

                    # Riduci il grado dei successori
                    for successor in self.graph_edges.get(node, set()):
                        in_degree[successor] -= 1
                        if in_degree[successor] == 0:
                            next_queue.append(successor)

            if current_level:
                sorted_level = sorted(list(current_level))
                levels.append(sorted_level)
                self.logger.debug(f"Livello {level_num}: {', '.join(sorted_level)}")
                level_num += 1

            queue = next_queue

            # Aggiorna progress bar
            progress_percent = min(60 + (len(processed) / len(self.all_us)) * 30, 90)
            self.progress_bar.setValue(int(progress_percent))
            QApplication.processEvents()

        # Verifica che tutti i nodi siano stati processati
        unprocessed = self.all_us - processed
        if unprocessed:
            self.logger.warning(f"US non processate (possibili componenti disconnesse): {sorted(list(unprocessed))}")
            # Aggiungi le US non processate come livello finale
            if unprocessed:
                levels.append(sorted(list(unprocessed)))

        # CORREZIONE ORDINE STRATIGRAFICO
        # L'algoritmo di Kahn parte dalle US senza predecessori (quelle più recenti che non sono coperte)
        # e procede verso le US più antiche.
        # Se reverse_order=True: inverti per avere Livello 0 = US più antiche (antico → recente)
        # Se reverse_order=False: mantieni ordine diretto Livello 0 = US più recenti (recente → antico)
        self.logger.info("=" * 80)
        self.logger.info("GESTIONE ORDINE STRATIGRAFICO")
        self.logger.info("=" * 80)

        # Log ordine algoritmo Kahn (sempre mostrato)
        if len(levels) > 0:
            self.logger.info("ORDINE ALGORITMO KAHN (base = US più recenti senza predecessori):")
            # Primi 3 livelli
            for i in range(min(3, len(levels))):
                us_list = ', '.join(str(u) for u in sorted(levels[i]))
                self.logger.info(f"  Livello {i}: [{us_list}]")
            if len(levels) > 6:
                self.logger.info("  ...")
            # Ultimi 3 livelli
            for i in range(max(3, len(levels) - 3), len(levels)):
                us_list = ', '.join(str(u) for u in sorted(levels[i]))
                self.logger.info(f"  Livello {i}: [{us_list}]")

        # Applica inversione se richiesto
        if reverse_order:
            final_levels = levels[::-1]
            order_label = "INVERTITO (antico → recente)"
            level_0_desc = "Più antiche"
            level_n_desc = "Più recenti"
        else:
            final_levels = levels
            order_label = "DIRETTO (recente → antico)"
            level_0_desc = "Più recenti"
            level_n_desc = "Più antiche"

        # Log ordine finale
        if len(final_levels) > 0:
            self.logger.info("")
            self.logger.info(f"ORDINE FINALE {order_label}:")
            # Primi 3 livelli
            for i in range(min(3, len(final_levels))):
                us_list = ', '.join(str(u) for u in sorted(final_levels[i]))
                self.logger.info(f"  Livello {i}: [{us_list}] <- {level_0_desc if i == 0 else ''}")
            if len(final_levels) > 6:
                self.logger.info("  ...")
            # Ultimi 3 livelli
            for i in range(max(3, len(final_levels) - 3), len(final_levels)):
                us_list = ', '.join(str(u) for u in sorted(final_levels[i]))
                last_idx = len(final_levels) - 1
                self.logger.info(f"  Livello {i}: [{us_list}] <- {level_n_desc if i == last_idx else ''}")

        self.logger.info("=" * 80)

        return final_levels

    def update_database_with_order(self, db_manager, mapper_table_class, id_table, sito, area):
        """Aggiorna il database con l'order layer calcolato — versione batch."""
        if not self.order_dict:
            self.logger.error("Nessun order_dict disponibile per l'aggiornamento")
            if self.progress_widget:
                self.progress_widget.close()
            return 0

        try:
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("Aggiornamento database in corso...")
            self.logger.info("=== INIZIO AGGIORNAMENTO DATABASE (BATCH) ===")
            QApplication.processEvents()

            total_updates = sum(len(v) for v in self.order_dict.values())

            # Build batch CASE WHEN statement
            case_parts = []
            us_values = []
            for order_number, us_list in self.order_dict.items():
                for sing_us in us_list:
                    case_parts.append(f"WHEN us = '{sing_us}' THEN {order_number}")
                    us_values.append(str(sing_us))

            if not case_parts:
                self.logger.warning("Nessun dato da aggiornare")
                if self.progress_widget:
                    self.progress_widget.close()
                return 0

            # Single batch UPDATE
            us_in_clause = "','".join(us_values)
            batch_sql = f"""
                UPDATE us_table
                SET order_layer = CASE {' '.join(case_parts)} END
                WHERE sito = '{sito}' AND area = '{area}' AND us IN ('{us_in_clause}')
            """

            self.progress_bar.setValue(50)
            self.progress_bar.setFormat(f"Esecuzione aggiornamento batch per {total_updates} US...")
            QApplication.processEvents()

            db_manager._execute_sql(batch_sql)

            self.progress_bar.setValue(100)
            self.progress_bar.setFormat(f"Aggiornamento completato: {total_updates} US aggiornate")
            self.logger.info(f"=== AGGIORNAMENTO COMPLETATO (BATCH) ===")
            self.logger.info(f"US aggiornate: {total_updates}")

            QApplication.processEvents()
            time.sleep(1)

            if self.progress_widget:
                self.progress_widget.close()

            # Clear cache once at the end
            db_manager.clear_cache()

            return total_updates

        except Exception as e:
            self.logger.error(f"Errore critico durante l'aggiornamento batch: {str(e)}", exc_info=True)
            if self.progress_widget:
                self.progress_bar.setFormat("Errore durante l'aggiornamento!")
                QApplication.processEvents()
                time.sleep(2)
                self.progress_widget.close()
            return 0

    def close_progress_widget(self):
        """Chiude manualmente la finestra di progress se ancora aperta"""
        if self.progress_widget and self.progress_widget.isVisible():
            self.progress_widget.close()

    def find_base_matrix(self):
        """Trova le US di base (senza predecessori) - compatibilità con vecchio codice"""
        if not self.all_us:
            self._load_all_data()
            self._build_graph()

        base_units = []
        for node in self.all_us:
            if len(self.graph_reverse.get(node, set())) == 0:
                base_units.append(node)

        return base_units

    def create_list_values(self, rapp_type_list, value_list, ar, si):
        """Metodo mantenuto per compatibilità"""
        value_list_to_find = []
        for sing_value in value_list:
            for sing_rapp in rapp_type_list:
                sql_query_string = "['%s', '%s', '%s', '%s']" % (sing_rapp, sing_value, ar, si)
                value_list_to_find.append(sql_query_string)
        return value_list_to_find

    def us_extractor(self, res):
        """Metodo mantenuto per compatibilità"""
        rec_list = []
        for rec in res:
            rec_list.append(rec.us)
        return rec_list

    def insert_into_dict(self, base_matrix, v=0):
        """Metodo mantenuto per compatibilità"""
        self.order_dict[self.order_count] = base_matrix
        self.order_count += 1

    def remove_from_list_in_dict(self, curr_base_matrix):
        """Metodo mantenuto per compatibilità"""
        for k, v in list(self.order_dict.items()):
            l = v
            for i in curr_base_matrix:
                try:
                    l.remove(str(i))
                except:
                    pass
            self.order_dict[k] = l
        return

    def _update_database_with_order_legacy(self, db_manager, mapper_table_class, id_table, sito, area):
        """
        Aggiorna il database con l'order layer calcolato (versione legacy, fallback).
        Mantiene aperta la finestra di progress durante l'aggiornamento.

        Args:
            db_manager: Il DB manager per le query
            mapper_table_class: La classe mapper della tabella
            id_table: Il nome del campo ID
            sito: Il sito
            area: L'area

        Returns:
            int: Numero di record aggiornati
        """
        if not self.order_dict:
            self.logger.error("Nessun order_dict disponibile per l'aggiornamento")
            if self.progress_widget:
                self.progress_widget.close()
            return 0

        try:
            # Reset progress per aggiornamento database
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("Aggiornamento database in corso...")
            self.logger.info("=== INIZIO AGGIORNAMENTO DATABASE ===")
            QApplication.processEvents()

            # Calcola totale updates
            total_updates = sum(len(v) for v in self.order_dict.values())
            updates_count = 0
            errors_count = 0

            # Aggiorna il database
            for k, v in self.order_dict.items():
                order_number = k
                us_v = v

                self.logger.debug(f"Aggiornamento livello {order_number}: {len(us_v)} US")

                for sing_us in us_v:
                    search_dict = {
                        'sito': "'" + str(sito) + "'",
                        'area': "'" + str(area) + "'",
                        'us': str(sing_us)
                    }

                    try:
                        records = db_manager.query_bool(search_dict, mapper_table_class)

                        if records:
                            db_manager.update(
                                mapper_table_class,
                                id_table,
                                [int(records[0].id_us)],
                                ['order_layer'],
                                [order_number]
                            )
                            updates_count += 1

                            # Aggiorna progress
                            progress = int((updates_count / total_updates) * 100)
                            self.progress_bar.setValue(progress)
                            self.progress_bar.setFormat(f"Aggiornamento database: {updates_count}/{total_updates} US")

                            # Log ogni 10 updates
                            if updates_count % 10 == 0:
                                self.logger.debug(f"Aggiornate {updates_count} US...")
                                QApplication.processEvents()
                        else:
                            self.logger.warning(f"Nessun record trovato per US {sing_us}")
                            errors_count += 1

                    except Exception as e:
                        errors_count += 1
                        self.logger.error(f"Errore aggiornamento US {sing_us}: {str(e)}")

            # Completato
            self.progress_bar.setValue(100)
            self.progress_bar.setFormat(f"Aggiornamento completato: {updates_count} US aggiornate")

            self.logger.info(f"=== AGGIORNAMENTO COMPLETATO ===")
            self.logger.info(f"US aggiornate: {updates_count}")
            if errors_count > 0:
                self.logger.warning(f"Errori riscontrati: {errors_count}")

            # Attendi prima di chiudere
            QApplication.processEvents()
            time.sleep(2)

            # Chiudi la finestra
            if self.progress_widget:
                self.progress_widget.close()

            return updates_count

        except Exception as e:
            self.logger.error(f"Errore critico durante l'aggiornamento: {str(e)}", exc_info=True)
            if self.progress_widget:
                self.progress_bar.setFormat("Errore durante l'aggiornamento!")
                QApplication.processEvents()
                time.sleep(2)
                self.progress_widget.close()
            return 0

    def close_progress_widget(self):
        """Chiude manualmente la finestra di progress se ancora aperta"""
        if self.progress_widget and self.progress_widget.isVisible():
            self.progress_widget.close()

class MyError(Exception):

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return repr(self.value)


class ProgressDialog:
    def __init__(self):
        self.progressDialog = QProgressDialog()
        self.progressDialog.setWindowTitle("Aggiornamento rapporti area e sito")
        self.progressDialog.setLabelText("Inizializzazione...")
        # self.progressDialog.setCancelButtonText("")  # Disallow cancelling
        self.progressDialog.setRange(0, 0)
        self.progressDialog.setModal(True)
        self.progressDialog.show()

    def setValue(self, value):
        self.progressDialog.setValue(value)
        if value < value + 1:  # Assuming that 100 is the maximum value
            self.progressDialog.setLabelText(f"Aggiornamento in corso... {value}")
        else:
            self.progressDialog.setLabelText("Finito")
            # self.progressDialog.close()

    def closeEvent(self, event):
        self.progressDialog.close()
        event.ignore()
