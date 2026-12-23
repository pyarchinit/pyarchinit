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


from __future__ import absolute_import

import os
import re
import webbrowser
from datetime import date, datetime

import sys
from qgis._core import QgsMessageLog

# OpenAI import removed to avoid pydantic conflicts - will be imported lazily in contenuto method
import requests
from qgis.PyQt.QtCore import QUrl, Qt, QTimer
from qgis.PyQt.QtWidgets import QApplication, QFileDialog,QDialog, QMessageBox,QCompleter,QComboBox,QInputDialog,QLabel,QFormLayout,QPushButton,QVBoxLayout,QHBoxLayout
from qgis.PyQt.uic import loadUiType
from qgis.core import Qgis
from qgis.core import QgsSettings
import csv, sqlite3
from ..modules.db.pyarchinit_conn_strings import Connection
from ..modules.db.pyarchinit_db_manager import get_db_manager
from ..modules.db.pyarchinit_utility import Utility
from ..modules.gis.pyarchinit_pyqgis import Pyarchinit_pyqgis
from ..modules.utility.pyarchinit_error_check import Error_check
# MyApp is imported lazily in contenuto to avoid pydantic/openai conflicts on Windows
from ..gui.sortpanelmain import SortPanelMain
from ..modules.utility.pyarchinit_theme_manager import ThemeManager
from ..modules.utility.record_compare import records_equal
from ..modules.utility.thesaurus_messages import language_name, th_text
from modules.db.forms_thesaurus import LANGUAGES as THESAURUS_LANGUAGES
from modules.db.thesaurus_lookup import translations as thesaurus_translations

MAIN_DIALOG_CLASS, _ = loadUiType(os.path.join(os.path.dirname(__file__), os.pardir, 'gui', 'ui', 'Thesaurus.ui'))


# Gerarchia TMA: Località (10.3) → Area (10.7) → Settore (10.15). I livelli
# sono quelli degli script di import (scripts/insert_*_from_excel.py) e
# dell'inserimento dalla scheda. Nessuno li usa per filtrare: Tma.py e le
# tendine dei genitori cercano per parent_sigla.
TMA_TABLE = 'tma_materiali_archeologici'
TMA_HIERARCHY_LEVELS = {'10.3': 1, '10.7': 2, '10.15': 3}


def is_tma_table(name):
    """Vero per il nome di tabella e per il vecchio nome visualizzato
    ('TMA materiali archeologici') che gli script scrivevano in nome_tabella:
    il confronto col solo nome visualizzato non riusciva mai."""
    return str(name or '').strip().lower().replace(' ', '_') == TMA_TABLE


def tma_parent_sigla(text):
    """La sigla da «SIGLA - Sigla estesa» delle tendine dei genitori."""
    text = str(text or '')
    return text.split(' - ')[0].strip() if ' - ' in text else ''


class pyarchinit_Thesaurus(QDialog, MAIN_DIALOG_CLASS):
    L=QgsSettings().value("locale/userLocale", "it", type=str)[:2]
    if L=='it':
        MSG_BOX_TITLE = "PyArchInit - Thesaurus"
    
    elif L=='de':
        MSG_BOX_TITLE = "PyArchInit - Thesaurus"
    else:
        MSG_BOX_TITLE = "PyArchInit - Thesaurus" 
    DATA_LIST = []
    DATA_LIST_REC_CORR = []
    DATA_LIST_REC_TEMP = []
    REC_CORR = 0
    REC_TOT = 0
    HOME = os.environ['PYARCHINIT_HOME']
    if L=='it':
        STATUS_ITEMS = {"b": "Usa", "f": "Trova", "n": "Nuovo Record"}
    else :
        STATUS_ITEMS = {"b": "Current", "f": "Find", "n": "New Record"}
    BROWSE_STATUS = "b"
    SORT_MODE = 'asc'
    if L=='it':
        SORTED_ITEMS = {"n": "Non ordinati", "o": "Ordinati"}
    else:
        SORTED_ITEMS = {"n": "Not sorted", "o": "Sorted"}
    SORT_STATUS = "n"
    UTILITY = Utility()
    DB_MANAGER = ""
    TABLE_NAME = 'pyarchinit_thesaurus_sigle'
    MAPPER_TABLE_CLASS = "PYARCHINIT_THESAURUS_SIGLE"
    NOME_SCHEDA = "Scheda Thesaurus Sigle"
    ID_TABLE = "id_thesaurus_sigle"
    if L=='it':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nome tabella": "nome_tabella",
            "Sigla": "sigla",
            "Sigla estesa": "sigla_estesa",
            "Descrizione": "descrizione",
            "Tipologia sigla": "tipologia_sigla",
            "Lingua": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nome tabella",
            "Sigla",
            "Sigla estesa",
            "Descrizione",
            "Tipologia sigla",
            "Lingua"
        ]
    elif L=='de':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Tabellenname": "nome_tabella",
            "Abkürzung": "sigla",
            "Erweitertes Abkürzungszeichen": "sigla_estesa",
            "Beschreibung": "descrizione",
            "Abkürzungtyp": "tipologia_sigla",
            "Sprache": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Tabellenname",
            "Abkürzung",
            "Erweitertes Abkürzungszeichen",
            "Beschreibung",
            "Abkürzungtyp",
            "Sprache"
        ]
    elif L=='en':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Table name": "nome_tabella",
            "Code": "sigla",
            "Code whole": "sigla_estesa",
            "Description": "descrizione",
            "Code typology": "tipologia_sigla",
            "Language": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Table name",
            "Code",
            "Code whole",
            "Description",
            "Code typology",
            "Language"
        ]
    elif L=='es':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nombre de tabla": "nome_tabella",
            "Código de tabla": "sigla",
            "Tipología de código": "sigla_estesa",
            "Descripción": "descrizione",
            "Definición": "tipologia_sigla",
            "Idioma": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nombre de tabla",
            "Código de tabla",
            "Tipología de código",
            "Descripción",
            "Definición",
            "Idioma"
        ]
    elif L=='fr':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nom de table": "nome_tabella",
            "Code de table": "sigla",
            "Typologie de code": "sigla_estesa",
            "Description": "descrizione",
            "Définition": "tipologia_sigla",
            "Langue": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nom de table",
            "Code de table",
            "Typologie de code",
            "Description",
            "Définition",
            "Langue"
        ]
    elif L=='ar':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "اسم الجدول": "nome_tabella",
            "رمز الجدول": "sigla",
            "نمط الرمز": "sigla_estesa",
            "وصف": "descrizione",
            "تعريف": "tipologia_sigla",
            "لغة": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "اسم الجدول",
            "رمز الجدول",
            "نمط الرمز",
            "وصف",
            "تعريف",
            "لغة"
        ]
    elif L=='ca':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nom de taula": "nome_tabella",
            "Codi de taula": "sigla",
            "Tipologia de codi": "sigla_estesa",
            "Descripció": "descrizione",
            "Definició": "tipologia_sigla",
            "Llengua": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nom de taula",
            "Codi de taula",
            "Tipologia de codi",
            "Descripció",
            "Definició",
            "Llengua"
        ]
    elif L=='ro':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nume tabel": "nome_tabella",
            "Cod tabel": "sigla",
            "Tipologie cod": "sigla_estesa",
            "Descriere": "descrizione",
            "Definiție": "tipologia_sigla",
            "Limbă": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nume tabel",
            "Cod tabel",
            "Tipologie cod",
            "Descriere",
            "Definiție",
            "Limbă"
        ]
    elif L=='pt':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nome da tabela": "nome_tabella",
            "Código da tabela": "sigla",
            "Tipologia do código": "sigla_estesa",
            "Descrição": "descrizione",
            "Definição": "tipologia_sigla",
            "Língua": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nome da tabela",
            "Código da tabela",
            "Tipologia do código",
            "Descrição",
            "Definição",
            "Língua"
        ]
    elif L=='el':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Όνομα πίνακα": "nome_tabella",
            "Κωδικός πίνακα": "sigla",
            "Τυπολογία κωδικού": "sigla_estesa",
            "Περιγραφή": "descrizione",
            "Ορισμός": "tipologia_sigla",
            "Γλώσσα": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Όνομα πίνακα",
            "Κωδικός πίνακα",
            "Τυπολογία κωδικού",
            "Περιγραφή",
            "Ορισμός",
            "Γλώσσα"
        ]
    elif L=='pl':
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Nazwa tabeli": "nome_tabella",
            "Kod": "sigla",
            "Pełna nazwa kodu": "sigla_estesa",
            "Opis": "descrizione",
            "Typologia kodu": "tipologia_sigla",
            "Język": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Nazwa tabeli",
            "Kod",
            "Pełna nazwa kodu",
            "Opis",
            "Typologia kodu",
            "Język"
        ]
    else:
        CONVERSION_DICT = {
            ID_TABLE: ID_TABLE,
            "Table name": "nome_tabella",
            "Code": "sigla",
            "Code whole": "sigla_estesa",
            "Description": "descrizione",
            "Code typology": "tipologia_sigla",
            "Language": "lingua"
        }

        SORT_ITEMS = [
            ID_TABLE,
            "Table name",
            "Code",
            "Code whole",
            "Description",
            "Code typology",
            "Language"
        ]
    LANG = {
        "IT": ['it_IT', 'IT', 'it', 'IT_IT'],
        "EN": ['en', 'EN'],
        "EN_US": ['en_US', 'EN_US', 'EN_EN'],
        "DE": ['de_DE', 'de', 'DE', 'DE_DE'],
        "FR": ['fr_FR', 'fr', 'FR', 'FR_FR'],
        "ES": ['es_ES', 'es', 'ES', 'ES_ES'],
        "PT": ['pt_PT', 'pt', 'PT', 'PT_PT'],
        "SV": ['sv_SV', 'sv', 'SV', 'SV_SV'],
        "RU": ['ru_RU', 'ru', 'RU', 'RU_RU'],
        "RO": ['ro_RO', 'ro', 'RO', 'RO_RO'],
        "AR": ['ar_LB', 'ar', 'AR', 'AR_LB', 'ar_AR', 'AR_AR'],
        "CA": ['ca_ES', 'ca', 'CA', 'CA_ES'],
        "PT_BR": ['pt_BR', 'PT_BR'],
        "SL": ['sl_SL', 'sl', 'SL', 'SL_SL'],
        "EL": ['el_GR', 'el', 'EL', 'EL_GR'],
        "PL": ['pl_PL', 'pl', 'PL', 'PL_PL'],
    }

    TABLE_FIELDS = [
        "nome_tabella",
        "sigla",
        "sigla_estesa",
        "descrizione",
        "tipologia_sigla",
        "lingua",
        "order_layer",
        "id_parent", 
        "parent_sigla",
        "hierarchy_level"
    ]
    DB_SERVER = "not defined"  ####nuovo sistema sort

    def __init__(self, iface):
        super().__init__()
        self.iface = iface
        self.pyQGIS = Pyarchinit_pyqgis(iface)
        self.setupUi(self)

        # Apply theme
        ThemeManager.apply_theme(self)
        self.theme_toggle_btn = ThemeManager.add_theme_toggle_to_form(self)

        self.currentLayerId = None
        self.pushButton_add_translation.setText(th_text(self.L, 'button'))
        self.pushButton_add_translation.setToolTip(th_text(self.L, 'tooltip'))
        self.pushButton_import_skos.setText(th_text(self.L, 'skos_button'))
        self.pushButton_import_skos.setToolTip(th_text(self.L, 'skos_tooltip'))
        
        # Create hierarchy widgets after UI setup
        self.create_hierarchy_widgets()
        
        self.comboBox_nome_tabella.currentTextChanged.connect(self.charge_n_sigla)
        try:
            self.on_pushButton_connect_pressed()
        except Exception as e:
            QMessageBox.warning(self, "Connection system", str(e), QMessageBox.StandardButton.Ok)
        self.comboBox_sigla_estesa.editTextChanged.connect(self.find_text)
        self.check_db()

    def read_api_key(self, path):
        with open(path, 'r') as f:
            return f.read().strip()

    def write_api_key(self, path, api_key):
        with open(path, 'w') as f:
            f.write(api_key)



    def apikey_gpt(self):
        # HOME = os.environ['PYARCHINIT_HOME']
        BIN = '{}{}{}'.format(self.HOME, os.sep, "bin")
        api_key = ""
        # Verifica se il file gpt_api_key.txt esiste
        path_key = os.path.join(BIN, 'gpt_api_key.txt')
        if os.path.exists(path_key):

            # Leggi l'API Key dal file
            with open(path_key, 'r') as f:
                api_key = f.read().strip()
                try:

                    return api_key

                except:
                    reply = QMessageBox.question(None, 'Warning', 'Apikey non valida' + '\n'
                                                 + 'Clicca ok per inserire la chiave',
                                                 QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
                    if reply == QMessageBox.StandardButton.Ok:

                        api_key, ok = QInputDialog.getText(None, 'Apikey gpt', 'Inserisci apikey valida:')
                        if ok:
                            # Salva la nuova API Key nel file
                            with open(path_key, 'w') as f:
                                f.write(api_key)
                                f.close()
                            with open(path_key, 'r') as f:
                                api_key = f.read().strip()
                    else:
                        return api_key


        else:
            # Chiedi all'utente di inserire una nuova API Key
            api_key, ok = QInputDialog.getText(None, 'Apikey gpt', 'Inserisci apikey:')
            if ok:
                # Salva la nuova API Key nel file
                with open(path_key, 'w') as f:
                    f.write(api_key)
                    f.close()
                with open(path_key, 'r') as f:
                    api_key = f.read().strip()

        return api_key
    def check_db(self):
        conn = Connection()
        conn_str = conn.conn_str()
        test_conn = conn_str.find('sqlite')

        if test_conn == 0:
            self.pushButton_import_csvthesaurus.setHidden(False)
        else:
            self.pushButton_import_csvthesaurus.setHidden(True)

    def contenuto(self, b):
        # Lazy import to avoid pydantic conflicts
        try:
            from openai import OpenAI
        except ImportError as e:
            QMessageBox.warning(
                self,
                "GPT Feature Unavailable",
                f"Cannot load GPT feature due to import error:\n\n{str(e)}\n\n"
                "Please install or update: python -m pip install --upgrade openai pydantic pydantic-core",
                QMessageBox.StandardButton.Ok
            )
            return ""

        models = ["gpt-5.4-mini", "gpt-5.5"]
        os.environ["OPENAI_API_KEY"] = self.apikey_gpt()
        combo = QComboBox()
        combo.addItems(models)
        selected_model, ok = QInputDialog.getItem(self, "Select Model", "Choose a model for GPT:", models, 0,
                                                  False)

        if ok and selected_model:
            client = OpenAI()

            response = client.chat.completions.create(
                model=selected_model,
                messages=[
                    {"role": "user", "content": f"forniscimi una descrizione e 3 link wikipidia riguardo a questo "
                                                f"contenuto {b}, tenendo presente che il contesto è archeologico"}
                ],
                stream=True
            )

            combined_message = "GPT Response:\n "
            self.textEdit_descrizione_sigla.setPlainText(combined_message)

            try:
                end = ''

                for chunk in response:
                    if chunk.choices[0].delta.content is not None:
                        # print(chunk.choices[0].delta.content, end="")
                        combined_message += chunk.choices[0].delta.content
                        combined_message += end
                        # Rendi i link cliccabili
                        self.textEdit_descrizione_sigla.setPlainText(combined_message)
                        QApplication.processEvents()
                return combined_message
            except requests.exceptions.JSONDecodeError as e:
                print("Error decoding JSON response:", e)

                return str(e)

        elif not ok:
            return "Model selection was canceled."
    def webview(self):
        description=str(self.textEdit_descrizione_sigla.toPlainText())

        links = re.findall("(?P<url>https?://[^\s]+)", description)

        # Create an HTML string to display in the QWebView
        html_string = "<html><body>"
        html_string += "<p>" + description.replace("\n", "<br>") + "</p>"
        html_string += "<ul>"
        for link in links:
            html_string += f"<li><a href='{link}'>{link}</a></li>"
        html_string += "</ul>"
        html_string += "</body></html>"
        vista=html_string
        QMessageBox.information(self, 'testo', str(html_string))
        # Display the HTML in the QTextBrowser widget
        self.webView_adarte.setHtml(vista)


        # Show the QWebView widget
        self.webView_adarte.show()
    def handleComboActivated(self, index):
        selected_text = self.comboBox_sigla_estesa.itemText(index)
        generate_text = self.contenuto(selected_text)
        reply = QMessageBox.information(self, 'Info', generate_text, QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
        if reply == QMessageBox.StandardButton.Ok:
            self.textEdit_descrizione_sigla.setText(generate_text)

    def on_suggerimenti_pressed(self):
        s = self.contenuto(self.comboBox_sigla_estesa.currentText())
        generate_text = s
        #QMessageBox.information(self, 'info', str(generate_text), QMessageBox.Ok | QMessageBox.Cancel)

        if QMessageBox.StandardButton.Ok:
            self.textEdit_descrizione_sigla.setText(str(generate_text))
            self.webview()
        else:
            pass
    def find_text(self):

        if self.comboBox_sigla_estesa.currentText()=='':
            uri= 'https://vast-lab.org/thesaurus/ra/vocab/index.php?'
        else:

            uri= 'https://vast-lab.org/thesaurus/ra/vocab/index.php?ws=t&xstring='+ self.comboBox_sigla_estesa.currentText()+'&hasTopTerm=&hasNote=NA&fromDate=&termDeep=&boton=Conferma&xsearch=1#xstring'
            self.comboBox_sigla_estesa.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
            self.comboBox_sigla_estesa.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        # Load URL content in the internal webView_adarte widget
        try:
            response = requests.get(uri, timeout=10)
            response.raise_for_status()
            self.webView_adarte.setHtml(response.text)
            self.webView_adarte.show()
        except requests.RequestException as e:
            QMessageBox.warning(self, "Thesaurus", f"Errore nel caricamento: {str(e)}", QMessageBox.StandardButton.Ok)
    

    def  on_pushButton_import_csvthesaurus_pressed(self):
        '''funzione valida solo per sqlite'''
        
        s = QgsSettings()
        dbpath = QFileDialog.getOpenFileName(
            self,
            "Set file name",
            '',
            " csv pyarchinit thesaurus (*.csv)"
        )[0]
        filename=dbpath#.split("/")[-1]
        try:
            conn = Connection()
            conn_str = conn.conn_str()
            conn_sqlite = conn.databasename()
            
            sqlite_DB_path = '{}{}{}'.format(self.HOME, os.sep,
                                           "pyarchinit_DB_folder")
            
            con = sqlite3.connect(sqlite_DB_path +os.sep+ conn_sqlite["db_name"])
            cur = con.cursor()
            
            with open(str(filename),'r') as fin: 
                dr = csv.DictReader(fin) # comma is default delimiter
                to_db = [(i['nome_tabella'], i['sigla'], i['sigla_estesa'], i['descrizione'],i['tipologia_sigla'], i['lingua']) for i in dr]

            cur.executemany("INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua ) VALUES (?, ?, ?,?,?,?);", to_db)
            con.commit()
            con.close()
            
        except AssertionError as e:
            QMessageBox.warning(self, 'error', str(e), QMessageBox.StandardButton.Ok)
        self.pushButton_view_all.click()  
    def enable_button(self, n):
        self.pushButton_connect.setEnabled(n)

        self.pushButton_new_rec.setEnabled(n)

        self.pushButton_view_all.setEnabled(n)

        self.pushButton_first_rec.setEnabled(n)

        self.pushButton_last_rec.setEnabled(n)

        self.pushButton_prev_rec.setEnabled(n)

        self.pushButton_next_rec.setEnabled(n)

        self.pushButton_delete.setEnabled(n)

        self.pushButton_new_search.setEnabled(n)

        self.pushButton_search_go.setEnabled(n)

        self.pushButton_sort.setEnabled(n)

    def enable_button_search(self, n):
        self.pushButton_connect.setEnabled(n)

        self.pushButton_new_rec.setEnabled(n)

        self.pushButton_view_all.setEnabled(n)

        self.pushButton_first_rec.setEnabled(n)

        self.pushButton_last_rec.setEnabled(n)

        self.pushButton_prev_rec.setEnabled(n)

        self.pushButton_next_rec.setEnabled(n)

        self.pushButton_delete.setEnabled(n)

        self.pushButton_save.setEnabled(n)

        self.pushButton_sort.setEnabled(n)

    def on_pushButton_connect_pressed(self):
        conn = Connection()
        conn_str = conn.conn_str()
        test_conn = conn_str.find('sqlite')

        if test_conn == 0:
            self.DB_SERVER = "sqlite"

        try:
            self.DB_MANAGER = get_db_manager(conn_str, use_singleton=True)
            self.charge_records()  # charge records from DB
            # check if DB is empty
            if bool(self.DATA_LIST):
                self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
                self.BROWSE_STATUS = 'b'
                self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                self.label_sort.setText(self.SORTED_ITEMS["n"])
                self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
                self.charge_list()
                self.fill_fields()
                #
            else:
                if self.L=='it':
                    QMessageBox.warning(self,"BENVENUTO", "Benvenuto in pyArchInit" + "Scheda Campioni" + ". Il database e' vuoto. Premi 'Ok' e buon lavoro!",
                                        QMessageBox.StandardButton.Ok)
                
                elif self.L=='de':
                    
                    QMessageBox.warning(self,"WILLKOMMEN","WILLKOMMEN in pyArchInit" + "Munsterformular"+ ". Die Datenbank ist leer. Tippe 'Ok' und aufgehts!",
                                        QMessageBox.StandardButton.Ok) 
                else:
                    QMessageBox.warning(self,"WELCOME", "Welcome in pyArchInit" + "Samples form" + ". The DB is empty. Push 'Ok' and Good Work!",
                                        QMessageBox.StandardButton.Ok)   
                self.charge_list()
                self.BROWSE_STATUS = 'x'
                self.on_pushButton_new_rec_pressed()
        except Exception as e:
            e = str(e)
            if e.find("no such table"):
            
                if self.L=='it':
                    msg = "La connessione e' fallita {}. " \
                          "E' NECESSARIO RIAVVIARE QGIS oppure rilevato bug! Segnalarlo allo sviluppatore".format(str(e))
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)
                
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)
                elif self.L=='de':
                    msg = "Verbindungsfehler {}. " \
                          " QGIS neustarten oder es wurde ein bug gefunden! Fehler einsenden".format(str(e))
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)
                else:
                    msg = "The connection failed {}. " \
                          "You MUST RESTART QGIS or bug detected! Report it to the developer".format(str(e))        
            else:
                if self.L=='it':
                    msg = "Attenzione rilevato bug! Segnalarlo allo sviluppatore. Errore: ".format(str(e))
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)
                
                elif self.L=='de':
                    msg = "ACHTUNG. Es wurde ein bug gefunden! Fehler einsenden: ".format(str(e))
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)  
                else:
                    msg = "Warning bug detected! Report it to the developer. Error: ".format(str(e))
                    self.iface.messageBar().pushMessage(self.tr(msg), Qgis.Warning, 0)

    def charge_list(self):
        #pass
        self.comboBox_lingua.clear()
        lingua = []
        for key, values in self.LANG.items():
            lingua.append(key)
        self.comboBox_lingua.addItems(lingua)
        
        # Populate nome_tabella combobox with user-friendly names
        self.comboBox_nome_tabella.clear()

        # Multilingual table mapping: {lang: {display_name: table_name}}
        TABLE_DISPLAY_MAPPING_I18N = {
            'it': {
                'Sito': 'site_table',
                'US': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inventario Materiali': 'inventario_materiali_table',
                'Campioni': 'campioni_table',
                'Inventario Lapidei': 'inventario_lapidei_table',
                'Struttura': 'struttura_table',
                'Tomba': 'tomba_table',
                'Individui': 'individui_table',
                'Documentazione': 'documentazione_table',
                'TMA materiali archeologici': 'tma_materiali_archeologici',
                'TMA Materiali Ripetibili': 'tma_materiali_ripetibili',
                'Ceramica': 'pottery_table',
                'Personale Cantiere': 'cantiere_personale_table',
                'Presenze Cantiere': 'cantiere_presenze_table',
                'Attrezzature Cantiere': 'cantiere_attrezzature_table',
                'Budget Cantiere': 'cantiere_budget_table',
            },
            'en': {
                'Site': 'site_table',
                'SU': 'us_table',
                'TU': 'ut_table',
                'Fauna': 'fauna_table',
                'Finds Inventory': 'inventario_materiali_table',
                'Samples': 'campioni_table',
                'Stone Inventory': 'inventario_lapidei_table',
                'Structure': 'struttura_table',
                'Burial': 'tomba_table',
                'Individuals': 'individui_table',
                'Documentation': 'documentazione_table',
                'TMA Archaeological Materials': 'tma_materiali_archeologici',
                'TMA Repeatable Materials': 'tma_materiali_ripetibili',
                'Pottery': 'pottery_table',
                'Site Personnel': 'cantiere_personale_table',
                'Site Attendance': 'cantiere_presenze_table',
                'Site Equipment': 'cantiere_attrezzature_table',
                'Site Budget': 'cantiere_budget_table',
            },
            'de': {
                'Fundstelle': 'site_table',
                'SE': 'us_table',
                'TE': 'ut_table',
                'Fauna': 'fauna_table',
                'Fundinventar': 'inventario_materiali_table',
                'Proben': 'campioni_table',
                'Steininventar': 'inventario_lapidei_table',
                'Struktur': 'struttura_table',
                'Grab': 'tomba_table',
                'Individuen': 'individui_table',
                'Dokumentation': 'documentazione_table',
                'TMA Archäologische Materialien': 'tma_materiali_archeologici',
                'TMA Wiederholbare Materialien': 'tma_materiali_ripetibili',
                'Keramik': 'pottery_table',
                'Grabungspersonal': 'cantiere_personale_table',
                'Anwesenheit': 'cantiere_presenze_table',
                'Ausrüstung': 'cantiere_attrezzature_table',
                'Budget': 'cantiere_budget_table',
            },
            'es': {
                'Sitio': 'site_table',
                'UE': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inventario de Materiales': 'inventario_materiali_table',
                'Muestras': 'campioni_table',
                'Inventario de Piedras': 'inventario_lapidei_table',
                'Estructura': 'struttura_table',
                'Tumba': 'tomba_table',
                'Individuos': 'individui_table',
                'Documentación': 'documentazione_table',
                'TMA Materiales Arqueológicos': 'tma_materiali_archeologici',
                'TMA Materiales Repetibles': 'tma_materiali_ripetibili',
                'Cerámica': 'pottery_table',
                'Personal de Obra': 'cantiere_personale_table',
                'Asistencia': 'cantiere_presenze_table',
                'Equipamiento': 'cantiere_attrezzature_table',
                'Presupuesto': 'cantiere_budget_table',
            },
            'fr': {
                'Site': 'site_table',
                'US': 'us_table',
                'UT': 'ut_table',
                'Faune': 'fauna_table',
                'Inventaire du Mobilier': 'inventario_materiali_table',
                'Échantillons': 'campioni_table',
                'Inventaire Lapidaire': 'inventario_lapidei_table',
                'Structure': 'struttura_table',
                'Sépulture': 'tomba_table',
                'Individus': 'individui_table',
                'Documentation': 'documentazione_table',
                'TMA Matériaux Archéologiques': 'tma_materiali_archeologici',
                'TMA Matériaux Répétables': 'tma_materiali_ripetibili',
                'Céramique': 'pottery_table',
                'Personnel de Chantier': 'cantiere_personale_table',
                'Présences': 'cantiere_presenze_table',
                'Équipement': 'cantiere_attrezzature_table',
                'Budget': 'cantiere_budget_table',
            },
            'ar': {
                'الموقع': 'site_table',
                'وحدة طبقية': 'us_table',
                'وحدة طوبوغرافية': 'ut_table',
                'حيوانات': 'fauna_table',
                'جرد المواد': 'inventario_materiali_table',
                'عينات': 'campioni_table',
                'جرد الأحجار': 'inventario_lapidei_table',
                'هيكل': 'struttura_table',
                'قبر': 'tomba_table',
                'أفراد': 'individui_table',
                'توثيق': 'documentazione_table',
                'TMA مواد أثرية': 'tma_materiali_archeologici',
                'TMA مواد قابلة للتكرار': 'tma_materiali_ripetibili',
                'فخار': 'pottery_table',
                'موظفو الموقع': 'cantiere_personale_table',
                'الحضور': 'cantiere_presenze_table',
                'المعدات': 'cantiere_attrezzature_table',
                'الميزانية': 'cantiere_budget_table',
            },
            'ca': {
                'Lloc': 'site_table',
                'UE': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inventari de Materials': 'inventario_materiali_table',
                'Mostres': 'campioni_table',
                'Inventari Lapidi': 'inventario_lapidei_table',
                'Estructura': 'struttura_table',
                'Tomba': 'tomba_table',
                'Individus': 'individui_table',
                'Documentació': 'documentazione_table',
                'TMA Materials Arqueològics': 'tma_materiali_archeologici',
                'TMA Materials Repetibles': 'tma_materiali_ripetibili',
                'Ceràmica': 'pottery_table',
                "Personal d'Obra": 'cantiere_personale_table',
                'Assistència': 'cantiere_presenze_table',
                'Equipament': 'cantiere_attrezzature_table',
                'Pressupost': 'cantiere_budget_table',
            },
            'ro': {
                'Sit': 'site_table',
                'US': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inventar Materiale': 'inventario_materiali_table',
                'Eșantioane': 'campioni_table',
                'Inventar Piatra': 'inventario_lapidei_table',
                'Structură': 'struttura_table',
                'Mormânt': 'tomba_table',
                'Indivizi': 'individui_table',
                'Documentație': 'documentazione_table',
                'TMA Materiale Arheologice': 'tma_materiali_archeologici',
                'TMA Materiale Repetabile': 'tma_materiali_ripetibili',
                'Ceramică': 'pottery_table',
                'Personal Șantier': 'cantiere_personale_table',
                'Prezențe': 'cantiere_presenze_table',
                'Echipamente': 'cantiere_attrezzature_table',
                'Buget': 'cantiere_budget_table',
            },
            'pt': {
                'Sítio': 'site_table',
                'UE': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inventário de Materiais': 'inventario_materiali_table',
                'Amostras': 'campioni_table',
                'Inventário de Pedras': 'inventario_lapidei_table',
                'Estrutura': 'struttura_table',
                'Sepultura': 'tomba_table',
                'Indivíduos': 'individui_table',
                'Documentação': 'documentazione_table',
                'TMA Materiais Arqueológicos': 'tma_materiali_archeologici',
                'TMA Materiais Repetíveis': 'tma_materiali_ripetibili',
                'Cerâmica': 'pottery_table',
                'Pessoal de Obra': 'cantiere_personale_table',
                'Presenças': 'cantiere_presenze_table',
                'Equipamento': 'cantiere_attrezzature_table',
                'Orçamento': 'cantiere_budget_table',
            },
            'el': {
                'Τοποθεσία': 'site_table',
                'ΣΜ': 'us_table',
                'ΤΜ': 'ut_table',
                'Πανίδα': 'fauna_table',
                'Κατάλογος Υλικών': 'inventario_materiali_table',
                'Δείγματα': 'campioni_table',
                'Κατάλογος Λίθων': 'inventario_lapidei_table',
                'Δομή': 'struttura_table',
                'Τάφος': 'tomba_table',
                'Άτομα': 'individui_table',
                'Τεκμηρίωση': 'documentazione_table',
                'TMA Αρχαιολογικά Υλικά': 'tma_materiali_archeologici',
                'TMA Επαναλαμβανόμενα Υλικά': 'tma_materiali_ripetibili',
                'Κεραμική': 'pottery_table',
                'Προσωπικό Ανασκαφής': 'cantiere_personale_table',
                'Παρουσίες': 'cantiere_presenze_table',
                'Εξοπλισμός': 'cantiere_attrezzature_table',
                'Προϋπολογισμός': 'cantiere_budget_table',
            },
            'pl': {
                'Stanowisko': 'site_table',
                'JS': 'us_table',
                'UT': 'ut_table',
                'Fauna': 'fauna_table',
                'Inwentarz zabytków': 'inventario_materiali_table',
                'Próbki': 'campioni_table',
                'Inwentarz kamieni': 'inventario_lapidei_table',
                'Struktura': 'struttura_table',
                'Grób': 'tomba_table',
                'Osobniki': 'individui_table',
                'Dokumentacja': 'documentazione_table',
                'TMA Materiały archeologiczne': 'tma_materiali_archeologici',
                'TMA Materiały powtarzalne': 'tma_materiali_ripetibili',
                'Ceramika': 'pottery_table',
                'Personel': 'cantiere_personale_table',
                'Obecności': 'cantiere_presenze_table',
                'Sprzęt': 'cantiere_attrezzature_table',
                'Budżet': 'cantiere_budget_table',
            },
        }

        # Select mapping based on current language, fallback to English then Italian
        self.TABLE_DISPLAY_MAPPING = TABLE_DISPLAY_MAPPING_I18N.get(
            self.L, TABLE_DISPLAY_MAPPING_I18N.get('en', TABLE_DISPLAY_MAPPING_I18N['it']))
        
        # Mappatura dei campi sincronizzati tra tabelle
        # Ogni campo comune ha una lista di tuple (nome_tabella, codice_tipologia)
        self.SYNCHRONIZED_FIELDS = {
            'area': [
                ('us_table', '2.43'),
                ('inventario_materiali_table', '3.11'),
                ('tomba_table', '7.8'),
                ('individui_table', '8.6'),
                ('TMA materiali archeologici', '10.7'),
                ('pottery_table', '11.13')
            ],
            

            'materiale': [
                ('TMA materiali archeologici', '10.4'),
                ('TMA Materiali Ripetibili', '10.4')
            ],
            'categoria': [
                ('TMA materiali archeologici', '10.10'),
                ('TMA Materiali Ripetibili', '10.10')
            ],
            'classe': [
                ('TMA materiali archeologici', '10.11'),
                ('TMA Materiali Ripetibili', '10.11')
            ],
            'precisazione_tipologica': [
                ('TMA materiali archeologici', '10.12'),
                ('TMA Materiali Ripetibili', '10.12')
            ],
            'definizione': [
                ('TMA materiali archeologici', '10.13'),
                ('TMA Materiali Ripetibili', '10.13')
            ],
            'cronologia': [
                ('TMA materiali archeologici', '10.4'),
                ('TMA Materiali Ripetibili', '10.4')
            ],
            
        }
        
        # Add display names to combobox
        display_names = list(self.TABLE_DISPLAY_MAPPING.keys())
        self.comboBox_nome_tabella.addItems(display_names)
    def get_table_name_from_display(self, display_name):
        """Convert display name to actual table name"""
        if hasattr(self, 'TABLE_DISPLAY_MAPPING'):
            return self.TABLE_DISPLAY_MAPPING.get(display_name, display_name)
        return display_name
    
    def get_display_name_from_table(self, table_name):
        """Convert table name to display name"""
        if hasattr(self, 'TABLE_DISPLAY_MAPPING'):
            for display, table in self.TABLE_DISPLAY_MAPPING.items():
                if table == table_name:
                    return display
        return table_name
    
    @staticmethod
    def list_names():
        """{tabella: {codice: {lingua: nome della lista}}}, in 11 lingue."""
        code_descriptions = {
            'site_table': {
                '1.1': {'it': 'Definizione sito', 'en': 'Site definition', 'de': 'Fundortdefinition', 'es': 'Definición del sitio', 'fr': 'Définition du site', 'ar': 'تعريف الموقع', 'ca': 'Definició del jaciment', 'ro': 'Definiția sitului', 'pt': 'Definição do sítio', 'el': 'Ορισμός θέσης', 'pl': 'Definicja stanowiska'},
                # i toponimi della scheda sito (17 ottobre 2026)
                '1.2': {'it': 'Nazione', 'en': 'Nation', 'de': 'Staat', 'es': 'Nación', 'fr': 'Nation', 'ar': 'الدولة', 'ca': 'Nació', 'ro': 'Țară', 'pt': 'Nação', 'el': 'Κράτος', 'pl': 'Państwo'},
                '1.3': {'it': 'Regione', 'en': 'Region', 'de': 'Region', 'es': 'Región', 'fr': 'Région', 'ar': 'الإقليم', 'ca': 'Regió', 'ro': 'Regiune', 'pt': 'Região', 'el': 'Περιφέρεια', 'pl': 'Region'},
                '1.4': {'it': 'Provincia', 'en': 'Province', 'de': 'Provinz', 'es': 'Provincia', 'fr': 'Province', 'ar': 'المحافظة', 'ca': 'Província', 'ro': 'Județ', 'pt': 'Província', 'el': 'Νομός', 'pl': 'Prowincja'},
                '1.5': {'it': 'Comune', 'en': 'Municipality', 'de': 'Gemeinde', 'es': 'Municipio', 'fr': 'Commune', 'ar': 'البلدية', 'ca': 'Municipi', 'ro': 'Comună', 'pt': 'Município', 'el': 'Δήμος', 'pl': 'Gmina'}
            },
            'us_table': {
                '2.1': {'it': 'Settore', 'en': 'Sector', 'de': 'Sektor', 'es': 'Sector', 'fr': 'Secteur', 'ar': 'القطاع', 'ca': 'Sector', 'ro': 'Sector', 'pt': 'Setor', 'el': 'Τομέας', 'pl': 'Sektor'},
                '2.2': {'it': 'Soprintendenza', 'en': 'Superintendence', 'de': 'Aufsichtsbehörde', 'es': 'Superintendencia', 'fr': 'Surintendance', 'ar': 'الإشراف', 'ca': 'Superintendència', 'ro': 'Direcția pentru patrimoniu', 'pt': 'Superintendência', 'el': 'Εφορεία Αρχαιοτήτων', 'pl': 'Urząd konserwatorski'},
                '2.43': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                '2.3': {'it': 'Definizione stratigrafica', 'en': 'Stratigraphic definition', 'de': 'Stratigraphische Definition', 'es': 'Definición estratigráfica', 'fr': 'Définition stratigraphique', 'ar': 'التعريف الطبقي', 'ca': 'Definició estratigràfica', 'ro': 'Definiție stratigrafică', 'pt': 'Definição estratigráfica', 'el': 'Στρωματογραφικός ορισμός', 'pl': 'Definicja stratygraficzna'},
                '2.4': {'it': 'Definizione interpretata', 'en': 'Interpreted definition', 'de': 'Interpretierte Definition', 'es': 'Definición interpretada', 'fr': 'Définition interprétée', 'ar': 'التعريف المفسر', 'ca': 'Definició interpretada', 'ro': 'Definiție interpretativă', 'pt': 'Definição interpretada', 'el': 'Ερμηνευτικός ορισμός', 'pl': 'Definicja interpretacyjna'},
                '2.5': {'it': 'Funzione statica', 'en': 'Static function', 'de': 'Statische Funktion', 'es': 'Función estática', 'fr': 'Fonction statique', 'ar': 'الوظيفة الثابتة', 'ca': 'Funció estàtica', 'ro': 'Funcție statică', 'pt': 'Função estática', 'el': 'Στατική λειτουργία', 'pl': 'Funkcja statyczna'},
                '2.6': {'it': 'Consistenza legante usm', 'en': 'USM binder consistency', 'de': 'USM Bindemittelkonsistenz', 'es': 'Consistencia del aglutinante USM', 'fr': 'Consistance du liant USM', 'ar': 'اتساق رابط USM', 'ca': 'Consistència del lligant UEM', 'ro': 'Consistența liantului USZ', 'pt': 'Consistência do ligante UEM', 'el': 'Συνοχή συνδετικού ΤΜΜ', 'pl': 'Konsystencja spoiwa JSM'},
                '2.7': {'it': 'Consistenza/texture', 'en': 'Consistency/texture', 'de': 'Konsistenz/Textur', 'es': 'Consistencia/textura', 'fr': 'Consistance/texture', 'ar': 'الاتساق/الملمس', 'ca': 'Consistència/textura', 'ro': 'Consistență/textură', 'pt': 'Consistência/textura', 'el': 'Συνεκτικότητα/υφή', 'pl': 'Konsystencja/tekstura'},
                '2.8': {'it': 'Metodo di scavo', 'en': 'Excavation method', 'de': 'Grabungsmethode', 'es': 'Método de excavación', 'fr': 'Méthode de fouille', 'ar': 'طريقة الحفر', 'ca': "Mètode d'excavació", 'ro': 'Metodă de săpătură', 'pt': 'Método de escavação', 'el': 'Μέθοδος ανασκαφής', 'pl': 'Metoda eksploracji'},
                '2.9': {'it': 'Formazione', 'en': 'Formation', 'de': 'Formation', 'es': 'Formación', 'fr': 'Formation', 'ar': 'التكوين', 'ca': 'Formació', 'ro': 'Formare', 'pt': 'Formação', 'el': 'Σχηματισμός', 'pl': 'Formowanie'},
                '2.10': {'it': 'Modo formazione', 'en': 'Formation mode', 'de': 'Bildungsmodus', 'es': 'Modo de formación', 'fr': 'Mode de formation', 'ar': 'نمط التكوين', 'ca': 'Mode de formació', 'ro': 'Mod de formare', 'pt': 'Modo de formação', 'el': 'Τρόπος σχηματισμού', 'pl': 'Sposób powstania'},
                '2.11': {'it': 'Consistenza', 'en': 'Consistency', 'de': 'Konsistenz', 'es': 'Consistencia', 'fr': 'Consistance', 'ar': 'الاتساق', 'ca': 'Consistència', 'ro': 'Consistență', 'pt': 'Consistência', 'el': 'Συνεκτικότητα', 'pl': 'Konsystencja'},
                '2.12': {'it': 'Stato di conservazione', 'en': 'Conservation state', 'de': 'Erhaltungszustand', 'es': 'Estado de conservación', 'fr': 'État de conservation', 'ar': 'حالة الحفظ', 'ca': 'Estat de conservació', 'ro': 'Stare de conservare', 'pt': 'Estado de conservação', 'el': 'Κατάσταση διατήρησης', 'pl': 'Stan zachowania'},
                '2.13': {'it': 'Campioni', 'en': 'Samples', 'de': 'Proben', 'es': 'Muestras', 'fr': 'Échantillons', 'ar': 'العينات', 'ca': 'Mostres', 'ro': 'Probe', 'pt': 'Amostras', 'el': 'Δείγματα', 'pl': 'Próbki'},
                '2.14': {'it': 'Componenti organici', 'en': 'Organic components', 'de': 'Organische Komponenten', 'es': 'Componentes orgánicos', 'fr': 'Composants organiques', 'ar': 'المكونات العضوية', 'ca': 'Components orgànics', 'ro': 'Componente organice', 'pt': 'Componentes orgânicos', 'el': 'Οργανικά συστατικά', 'pl': 'Składniki organiczne'},
                '2.15': {'it': 'Componenti inorganici', 'en': 'Inorganic components', 'de': 'Anorganische Komponenten', 'es': 'Componentes inorgánicos', 'fr': 'Composants inorganiques', 'ar': 'المكونات غير العضوية', 'ca': 'Components inorgànics', 'ro': 'Componente anorganice', 'pt': 'Componentes inorgânicos', 'el': 'Ανόργανα συστατικά', 'pl': 'Składniki nieorganiczne'},
                '2.16': {'it': 'Schedatore', 'en': 'Recorder', 'de': 'Erfasser', 'es': 'Registrador', 'fr': 'Enregistreur', 'ar': 'المسجل', 'ca': 'Fitxador', 'ro': 'Autorul fișei', 'pt': 'Autor da ficha', 'el': 'Συντάκτης δελτίου', 'pl': 'Autor karty'},
                '2.17': {'it': 'Direttore us', 'en': 'SU director', 'de': 'SE Direktor', 'es': 'Director US', 'fr': 'Directeur US', 'ar': 'مدير الوحدة', 'ca': 'Director UE', 'ro': 'Director US', 'pt': 'Diretor UE', 'el': 'Διευθυντής ΣΜ', 'pl': 'Kierownik JS'},
                '2.18': {'it': 'Responsabile us', 'en': 'SU responsible', 'de': 'SE Verantwortlicher', 'es': 'Responsable US', 'fr': 'Responsable US', 'ar': 'المسؤول عن الوحدة', 'ca': 'Responsable UE', 'ro': 'Responsabil US', 'pt': 'Responsável UE', 'el': 'Υπεύθυνος ΣΜ', 'pl': 'Odpowiedzialny za JS'},
                '2.19': {'it': 'Tipo documentazione', 'en': 'Documentation type', 'de': 'Dokumentationstyp', 'es': 'Tipo de documentación', 'fr': 'Type de documentation', 'ar': 'نوع التوثيق', 'ca': 'Tipus de documentació', 'ro': 'Tip de documentație', 'pt': 'Tipo de documentação', 'el': 'Τύπος τεκμηρίωσης', 'pl': 'Typ dokumentacji'},
                '2.20': {'it': 'Tipologia dell\'opera', 'en': 'Work typology', 'de': 'Werktypologie', 'es': 'Tipología de la obra', 'fr': 'Typologie de l\'ouvrage', 'ar': 'تصنيف العمل', 'ca': "Tipologia de l'obra", 'ro': 'Tipologia lucrării', 'pt': 'Tipologia da obra', 'el': 'Τυπολογία κατασκευής', 'pl': 'Typologia konstrukcji'},
                '2.21': {'it': 'Sezione muraria', 'en': 'Wall section', 'de': 'Mauerquerschnitt', 'es': 'Sección de muro', 'fr': 'Section murale', 'ar': 'مقطع الجدار', 'ca': 'Secció del mur', 'ro': 'Secțiune de zid', 'pt': 'Secção do muro', 'el': 'Τομή τοιχοποιίας', 'pl': 'Przekrój muru'},
                '2.22': {'it': 'Superficie analizzata', 'en': 'Analyzed surface', 'de': 'Analysierte Oberfläche', 'es': 'Superficie analizada', 'fr': 'Surface analysée', 'ar': 'السطح المحلل', 'ca': 'Superfície analitzada', 'ro': 'Suprafață analizată', 'pt': 'Superfície analisada', 'el': 'Εξεταζόμενη επιφάνεια', 'pl': 'Analizowana powierzchnia'},
                '2.23': {'it': 'Orientamento', 'en': 'Orientation', 'de': 'Orientierung', 'es': 'Orientación', 'fr': 'Orientation', 'ar': 'التوجه', 'ca': 'Orientació', 'ro': 'Orientare', 'pt': 'Orientação', 'el': 'Προσανατολισμός', 'pl': 'Orientacja'},
                '2.24': {'it': 'Materiali laterizi', 'en': 'Brick materials', 'de': 'Ziegelmaterialien', 'es': 'Materiales de ladrillo', 'fr': 'Matériaux en brique', 'ar': 'مواد الطوب', 'ca': 'Materials ceràmics de construcció', 'ro': 'Materiale ceramice de construcție', 'pt': 'Materiais cerâmicos de construção', 'el': 'Οπτόπλινθοι (υλικά)', 'pl': 'Materiały ceglane'},
                '2.25': {'it': 'Lavorazione laterizi', 'en': 'Brick processing', 'de': 'Ziegelbearbeitung', 'es': 'Procesamiento de ladrillos', 'fr': 'Traitement des briques', 'ar': 'معالجة الطوب', 'ca': 'Treball dels maons', 'ro': 'Prelucrarea cărămizilor', 'pt': 'Trabalho dos tijolos', 'el': 'Κατεργασία οπτόπλινθων', 'pl': 'Obróbka cegieł'},
                '2.26': {'it': 'Consistenza laterizi', 'en': 'Brick consistency', 'de': 'Ziegelkonsistenz', 'es': 'Consistencia de ladrillos', 'fr': 'Consistance des briques', 'ar': 'اتساق الطوب', 'ca': 'Consistència dels maons', 'ro': 'Consistența cărămizilor', 'pt': 'Consistência dos tijolos', 'el': 'Συνοχή οπτόπλινθων', 'pl': 'Konsystencja cegieł'},
                '2.27': {'it': 'Forma laterizi', 'en': 'Brick shape', 'de': 'Ziegelform', 'es': 'Forma de ladrillos', 'fr': 'Forme des briques', 'ar': 'شكل الطوب', 'ca': 'Forma dels maons', 'ro': 'Forma cărămizilor', 'pt': 'Forma dos tijolos', 'el': 'Σχήμα οπτόπλινθων', 'pl': 'Kształt cegieł'},
                '2.28': {'it': 'Colore laterizi', 'en': 'Brick color', 'de': 'Ziegelfarbe', 'es': 'Color de ladrillos', 'fr': 'Couleur des briques', 'ar': 'لون الطوب', 'ca': 'Color dels maons', 'ro': 'Culoarea cărămizilor', 'pt': 'Cor dos tijolos', 'el': 'Χρώμα οπτόπλινθων', 'pl': 'Barwa cegieł'},
                '2.29': {'it': 'Impasto laterizi', 'en': 'Brick fabric', 'de': 'Ziegelteig', 'es': 'Pasta de ladrillos', 'fr': 'Pâte des briques', 'ar': 'عجينة الطوب', 'ca': 'Pasta dels maons', 'ro': 'Pasta cărămizilor', 'pt': 'Pasta dos tijolos', 'el': 'Πηλός οπτόπλινθων', 'pl': 'Masa ceglana'},
                '2.30': {'it': 'Materiali litici', 'en': 'Lithic materials', 'de': 'Steinmaterialien', 'es': 'Materiales líticos', 'fr': 'Matériaux lithiques', 'ar': 'المواد الحجرية', 'ca': 'Materials lítics', 'ro': 'Materiale litice', 'pt': 'Materiais líticos', 'el': 'Λίθινα υλικά', 'pl': 'Materiały kamienne'},
                '2.31': {'it': 'Consistenza materiali litici', 'en': 'Lithic materials consistency', 'de': 'Steinmaterialkonsistenz', 'es': 'Consistencia de materiales líticos', 'fr': 'Consistance des matériaux lithiques', 'ar': 'اتساق المواد الحجرية', 'ca': 'Consistència dels materials lítics', 'ro': 'Consistența materialelor litice', 'pt': 'Consistência dos materiais líticos', 'el': 'Συνοχή λίθινων υλικών', 'pl': 'Konsystencja materiałów kamiennych'},
                '2.32': {'it': 'Forma materiali litici', 'en': 'Lithic materials shape', 'de': 'Steinmaterialform', 'es': 'Forma de materiales líticos', 'fr': 'Forme des matériaux lithiques', 'ar': 'شكل المواد الحجرية', 'ca': 'Forma dels materials lítics', 'ro': 'Forma materialelor litice', 'pt': 'Forma dos materiais líticos', 'el': 'Σχήμα λίθινων υλικών', 'pl': 'Kształt materiałów kamiennych'},
                '2.33': {'it': 'Colore materiali litici', 'en': 'Lithic materials color', 'de': 'Steinmaterialfarbe', 'es': 'Color de materiales líticos', 'fr': 'Couleur des matériaux lithiques', 'ar': 'لون المواد الحجرية', 'ca': 'Color dels materials lítics', 'ro': 'Culoarea materialelor litice', 'pt': 'Cor dos materiais líticos', 'el': 'Χρώμα λίθινων υλικών', 'pl': 'Barwa materiałów kamiennych'},
                '2.34': {'it': 'Taglio', 'en': 'Cut', 'de': 'Schnitt', 'es': 'Corte', 'fr': 'Coupe', 'ar': 'القطع', 'ca': 'Tall', 'ro': 'Tăiere', 'pt': 'Corte', 'el': 'Τομή (λάξευση)', 'pl': 'Obróbka cięcia'},
                '2.35': {'it': 'Posa opera materiali litici', 'en': 'Lithic materials laying', 'de': 'Steinmaterialverlegung', 'es': 'Colocación de materiales líticos', 'fr': 'Pose des matériaux lithiques', 'ar': 'وضع المواد الحجرية', 'ca': 'Posada en obra dels materials lítics', 'ro': 'Punerea în operă a materialelor litice', 'pt': 'Assentamento dos materiais líticos', 'el': 'Τοποθέτηση λίθινων υλικών', 'pl': 'Układanie materiałów kamiennych'},
                '2.36': {'it': 'Posa in opera laterizi', 'en': 'Brick laying', 'de': 'Ziegelverlegung', 'es': 'Colocación de ladrillos', 'fr': 'Pose des briques', 'ar': 'وضع الطوب', 'ca': 'Posada en obra dels maons', 'ro': 'Punerea în operă a cărămizilor', 'pt': 'Assentamento dos tijolos', 'el': 'Τοποθέτηση οπτόπλινθων', 'pl': 'Układanie cegieł'},
                '2.37': {'it': 'Tecniche costruttive', 'en': 'Construction techniques', 'de': 'Bautechniken', 'es': 'Técnicas constructivas', 'fr': 'Techniques de construction', 'ar': 'تقنيات البناء', 'ca': 'Tècniques constructives', 'ro': 'Tehnici de construcție', 'pt': 'Técnicas construtivas', 'el': 'Κατασκευαστικές τεχνικές', 'pl': 'Techniki budowlane'},
                '2.38': {'it': 'Modulo', 'en': 'Module', 'de': 'Modul', 'es': 'Módulo', 'fr': 'Module', 'ar': 'الوحدة', 'ca': 'Mòdul', 'ro': 'Modul', 'pt': 'Módulo', 'el': 'Μονάδα (module)', 'pl': 'Moduł'},
                '2.39': {'it': 'Inerti', 'en': 'Aggregates', 'de': 'Zuschlagstoffe', 'es': 'Áridos', 'fr': 'Agrégats', 'ar': 'الركام', 'ca': 'Àrids', 'ro': 'Agregate', 'pt': 'Agregados', 'el': 'Αδρανή', 'pl': 'Kruszywa'},
                '2.40': {'it': 'Tipologia legante', 'en': 'Binder typology', 'de': 'Bindemitteltypologie', 'es': 'Tipología del aglutinante', 'fr': 'Typologie du liant', 'ar': 'تصنيف الرابط', 'ca': 'Tipologia del lligant', 'ro': 'Tipologia liantului', 'pt': 'Tipologia do ligante', 'el': 'Τυπολογία συνδετικού', 'pl': 'Typologia spoiwa'},
                '2.41': {'it': 'Rifinitura', 'en': 'Finishing', 'de': 'Endbearbeitung', 'es': 'Acabado', 'fr': 'Finition', 'ar': 'التشطيب', 'ca': 'Acabat', 'ro': 'Finisaj', 'pt': 'Acabamento', 'el': 'Τελείωμα', 'pl': 'Wykończenie'},
                '2.42': {'it': 'Lavorazione litica', 'en': 'Lithic processing', 'de': 'Steinbearbeitung', 'es': 'Procesamiento lítico', 'fr': 'Traitement lithique', 'ar': 'المعالجة الحجرية', 'ca': 'Treball lític', 'ro': 'Prelucrare litică', 'pt': 'Trabalho lítico', 'el': 'Λιθοτεχνία', 'pl': 'Obróbka kamienia'},
                '201.201': {'it': 'Colore legante', 'en': 'Binder color', 'de': 'Bindemittelfarbe', 'es': 'Color del aglutinante', 'fr': 'Couleur du liant', 'ar': 'لون الرابط', 'ca': 'Color del lligant', 'ro': 'Culoarea liantului', 'pt': 'Cor do ligante', 'el': 'Χρώμα συνδετικού', 'pl': 'Barwa spoiwa'},
                '202.202': {'it': 'Inclusi', 'en': 'Inclusions', 'de': 'Einschlüsse', 'es': 'Inclusiones', 'fr': 'Inclusions', 'ar': 'الشوائب', 'ca': 'Inclusions', 'ro': 'Incluziuni', 'pt': 'Inclusões', 'el': 'Εγκλείσματα', 'pl': 'Wtręty'},
                '203.203': {'it': 'Valori sì/no', 'en': 'Yes/No values', 'de': 'Ja/Nein-Werte', 'es': 'Valores sí/no', 'fr': 'Valeurs oui/non', 'ar': 'قيم نعم/لا', 'ca': 'Valors sí/no', 'ro': 'Valori da/nu', 'pt': 'Valores sim/não', 'el': 'Τιμές ναι/όχι', 'pl': 'Wartości tak/nie'}
            },
            'inventario_materiali_table': {
                '3.1': {'it': 'Tipo reperto', 'en': 'Find type', 'de': 'Fundtyp', 'es': 'Tipo de hallazgo', 'fr': 'Type de trouvaille', 'ar': 'نوع المكتشف', 'ca': 'Tipus de troballa', 'ro': 'Tip de descoperire', 'pt': 'Tipo de achado', 'el': 'Τύπος ευρήματος', 'pl': 'Typ zabytku'},
                '3.2': {'it': 'Classe materiale', 'en': 'Material class', 'de': 'Materialklasse', 'es': 'Clase de material', 'fr': 'Classe de matériau', 'ar': 'فئة المادة', 'ca': 'Classe de material', 'ro': 'Clasa materialului', 'pt': 'Classe de material', 'el': 'Κατηγορία υλικού', 'pl': 'Klasa materiału'},
                '3.3': {'it': 'Definizione reperto', 'en': 'Find definition', 'de': 'Funddefinition', 'es': 'Definición del hallazgo', 'fr': 'Définition de la trouvaille', 'ar': 'تعريف المكتشف', 'ca': 'Definició de la troballa', 'ro': 'Definiția descoperirii', 'pt': 'Definição do achado', 'el': 'Ορισμός ευρήματος', 'pl': 'Definicja zabytku'},
                '3.4': {'it': 'Elemento rinvenuto', 'en': 'Found element', 'de': 'Gefundenes Element', 'es': 'Elemento encontrado', 'fr': 'Élément trouvé', 'ar': 'العنصر المكتشف', 'ca': 'Element trobat', 'ro': 'Element descoperit', 'pt': 'Elemento encontrado', 'el': 'Σωζόμενο τμήμα', 'pl': 'Zachowany element'},
                '3.5': {'it': 'Tipo di misura', 'en': 'Measurement type', 'de': 'Messungstyp', 'es': 'Tipo de medida', 'fr': 'Type de mesure', 'ar': 'نوع القياس', 'ca': 'Tipus de mesura', 'ro': 'Tip de măsurătoare', 'pt': 'Tipo de medida', 'el': 'Τύπος μέτρησης', 'pl': 'Typ pomiaru'},
                '3.6': {'it': 'Misurazioni - Unità di misura', 'en': 'Measurements - Unit of measure', 'de': 'Messungen - Maßeinheit', 'es': 'Mediciones - Unidad de medida', 'fr': 'Mesures - Unité de mesure', 'ar': 'القياسات - وحدة القياس', 'ca': 'Mesures - Unitat de mesura', 'ro': 'Măsurători - Unitate de măsură', 'pt': 'Medições - Unidade de medida', 'el': 'Μετρήσεις - Μονάδα μέτρησης', 'pl': 'Pomiary - Jednostka miary'},
                '3.7': {'it': 'Tipo tecnologia', 'en': 'Technology type', 'de': 'Technologietyp', 'es': 'Tipo de tecnología', 'fr': 'Type de technologie', 'ar': 'نوع التقنية', 'ca': 'Tipus de tecnologia', 'ro': 'Tip de tehnologie', 'pt': 'Tipo de tecnologia', 'el': 'Τύπος τεχνολογίας', 'pl': 'Typ technologii'},
                '3.8': {'it': 'Posizione', 'en': 'Position', 'de': 'Position', 'es': 'Posición', 'fr': 'Position', 'ar': 'الموقع', 'ca': 'Posició', 'ro': 'Poziție', 'pt': 'Posição', 'el': 'Θέση', 'pl': 'Położenie'},
                '3.9': {'it': 'Tipo quantità', 'en': 'Quantity type', 'de': 'Mengentyp', 'es': 'Tipo de cantidad', 'fr': 'Type de quantité', 'ar': 'نوع الكمية', 'ca': 'Tipus de quantitat', 'ro': 'Tip de cantitate', 'pt': 'Tipo de quantidade', 'el': 'Τύπος ποσότητας', 'pl': 'Typ ilości'},
                '3.10': {'it': 'Tecnologie - Unità di misura', 'en': 'Technologies - Unit of measure', 'de': 'Technologien - Maßeinheit', 'es': 'Tecnologías - Unidad de medida', 'fr': 'Technologies - Unité de mesure', 'ar': 'التقنيات - وحدة القياس', 'ca': 'Tecnologies - Unitat de mesura', 'ro': 'Tehnologii - Unitate de măsură', 'pt': 'Tecnologias - Unidade de medida', 'el': 'Τεχνολογίες - Μονάδα μέτρησης', 'pl': 'Technologie - Jednostka miary'},
                '3.11': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                '3.41': {'it': 'Tipologia', 'en': 'Typology', 'de': 'Typologie', 'es': 'Tipología', 'fr': 'Typologie', 'ar': 'التصنيف', 'ca': 'Tipologia', 'ro': 'Tipologie', 'pt': 'Tipologia', 'el': 'Τυπολογία', 'pl': 'Typologia'},
                '3.13': {'it': 'Anno', 'en': 'Year', 'de': 'Jahr', 'es': 'Año', 'fr': 'Année', 'ar': 'السنة', 'ca': 'Any', 'ro': 'An', 'pt': 'Ano', 'el': 'Έτος', 'pl': 'Rok'},
                '301.301': {'it': 'Valori sì/no', 'en': 'Yes/No values', 'de': 'Ja/Nein-Werte', 'es': 'Valores sí/no', 'fr': 'Valeurs oui/non', 'ar': 'قيم نعم/لا', 'ca': 'Valors sí/no', 'ro': 'Valori da/nu', 'pt': 'Valores sim/não', 'el': 'Τιμές ναι/όχι', 'pl': 'Wartości tak/nie'}
            },
            'campioni_table': {
                '4.1': {'it': 'Tipo campione', 'en': 'Sample type', 'de': 'Probentyp', 'es': 'Tipo de muestra', 'fr': 'Type d\'échantillon', 'ar': 'نوع العينة', 'ca': 'Tipus de mostra', 'ro': 'Tip de probă', 'pt': 'Tipo de amostra', 'el': 'Τύπος δείγματος', 'pl': 'Typ próbki'}
            },
            'inventario_lapidei_table': {
                '5.1': {'it': 'Tipologia', 'en': 'Typology', 'de': 'Typologie', 'es': 'Tipología', 'fr': 'Typologie', 'ar': 'التصنيف', 'ca': 'Tipologia', 'ro': 'Tipologie', 'pt': 'Tipologia', 'el': 'Τυπολογία', 'pl': 'Typologia'},
                '5.2': {'it': 'Materiale', 'en': 'Material', 'de': 'Material', 'es': 'Material', 'fr': 'Matériau', 'ar': 'المادة', 'ca': 'Material', 'ro': 'Material', 'pt': 'Material', 'el': 'Υλικό', 'pl': 'Materiał'},
                '5.3': {'it': 'Oggetto', 'en': 'Object', 'de': 'Objekt', 'es': 'Objeto', 'fr': 'Objet', 'ar': 'الكائن', 'ca': 'Objecte', 'ro': 'Obiect', 'pt': 'Objeto', 'el': 'Αντικείμενο', 'pl': 'Obiekt'}
            },
            'struttura_table': {
                '6.1': {'it': 'Sigla struttura', 'en': 'Structure code', 'de': 'Strukturkürzel', 'es': 'Código estructura', 'fr': 'Code structure', 'ar': 'رمز الهيكل', 'ca': "Sigla de l'estructura", 'ro': 'Cod structură', 'pt': 'Sigla da estrutura', 'el': 'Κωδικός κατασκευής', 'pl': 'Oznaczenie struktury'},
                '6.2': {'it': 'Categoria', 'en': 'Category', 'de': 'Kategorie', 'es': 'Categoría', 'fr': 'Catégorie', 'ar': 'الفئة', 'ca': 'Categoria', 'ro': 'Categorie', 'pt': 'Categoria', 'el': 'Κατηγορία', 'pl': 'Kategoria'},
                '6.3': {'it': 'Tipologia', 'en': 'Typology', 'de': 'Typologie', 'es': 'Tipología', 'fr': 'Typologie', 'ar': 'التصنيف', 'ca': 'Tipologia', 'ro': 'Tipologie', 'pt': 'Tipologia', 'el': 'Τυπολογία', 'pl': 'Typologia'},
                '6.4': {'it': 'Definizione', 'en': 'Definition', 'de': 'Definition', 'es': 'Definición', 'fr': 'Définition', 'ar': 'التعريف', 'ca': 'Definició', 'ro': 'Definiție', 'pt': 'Definição', 'el': 'Ορισμός', 'pl': 'Definicja'},
                '6.5': {'it': 'Materiali impiegati', 'en': 'Materials used', 'de': 'Verwendete Materialien', 'es': 'Materiales utilizados', 'fr': 'Matériaux utilisés', 'ar': 'المواد المستخدمة', 'ca': 'Materials emprats', 'ro': 'Materiale folosite', 'pt': 'Materiais utilizados', 'el': 'Χρησιμοποιούμενα υλικά', 'pl': 'Użyte materiały'},
                '6.6': {'it': 'Tipologia elemento strutturale', 'en': 'Structural element type', 'de': 'Strukturelementtyp', 'es': 'Tipo de elemento estructural', 'fr': 'Type d\'élément structurel', 'ar': 'نوع العنصر الهيكلي', 'ca': "Tipologia de l'element estructural", 'ro': 'Tipul elementului structural', 'pt': 'Tipologia do elemento estrutural', 'el': 'Τύπος δομικού στοιχείου', 'pl': 'Typ elementu konstrukcyjnego'},
                '6.7': {'it': 'Tipo misura', 'en': 'Measurement type', 'de': 'Messungstyp', 'es': 'Tipo de medida', 'fr': 'Type de mesure', 'ar': 'نوع القياس', 'ca': 'Tipus de mesura', 'ro': 'Tip de măsurătoare', 'pt': 'Tipo de medida', 'el': 'Τύπος μέτρησης', 'pl': 'Typ pomiaru'},
                '6.8': {'it': 'Unità di misura', 'en': 'Unit of measure', 'de': 'Maßeinheit', 'es': 'Unidad de medida', 'fr': 'Unité de mesure', 'ar': 'وحدة القياس', 'ca': 'Unitat de mesura', 'ro': 'Unitate de măsură', 'pt': 'Unidade de medida', 'el': 'Μονάδα μέτρησης', 'pl': 'Jednostka miary'},
                '6.9': {'it': 'Elementi architettonici AR', 'en': 'AR architectural elements', 'de': 'AR architektonische Elemente', 'es': 'Elementos arquitectónicos AR', 'fr': 'Éléments architecturaux AR', 'ar': 'العناصر المعمارية AR', 'ca': 'Elements arquitectònics AR', 'ro': 'Elemente arhitecturale AR', 'pt': 'Elementos arquitetónicos AR', 'el': 'Αρχιτεκτονικά στοιχεία AR', 'pl': 'Elementy architektoniczne AR'},
                '6.10': {'it': 'Fattori agenti', 'en': 'Acting factors', 'de': 'Einwirkende Faktoren', 'es': 'Factores agentes', 'fr': 'Facteurs agissants', 'ar': 'العوامل المؤثرة', 'ca': 'Factors actuants', 'ro': 'Factori de acțiune', 'pt': 'Fatores atuantes', 'el': 'Παράγοντες επίδρασης', 'pl': 'Czynniki oddziałujące'},
                '6.11': {'it': 'Prospetto ingresso', 'en': 'Entrance facade', 'de': 'Eingangsfassade', 'es': 'Fachada de entrada', 'fr': 'Façade d\'entrée', 'ar': 'واجهة المدخل', 'ca': "Façana d'entrada", 'ro': 'Fațada intrării', 'pt': 'Fachada de entrada', 'el': 'Πρόσοψη εισόδου', 'pl': 'Elewacja wejściowa'},
                '6.12': {'it': 'Elementi costitutivi', 'en': 'Constituent elements', 'de': 'Bauteile', 'es': 'Elementos constitutivos', 'fr': 'Éléments constitutifs', 'ar': 'العناصر المكونة', 'ca': 'Elements constitutius', 'ro': 'Elemente constitutive', 'pt': 'Elementos constitutivos', 'el': 'Συστατικά στοιχεία', 'pl': 'Elementy składowe'},
                '6.13': {'it': 'Manufatti', 'en': 'Artifacts', 'de': 'Artefakte', 'es': 'Artefactos', 'fr': 'Artefacts', 'ar': 'القطع الأثرية', 'ca': 'Artefactes', 'ro': 'Artefacte', 'pt': 'Artefactos', 'el': 'Τεχνουργήματα', 'pl': 'Artefakty'},
                '6.14': {'it': 'Definizione fasi funzionali', 'en': 'Functional phases definition', 'de': 'Funktionsphasen Definition', 'es': 'Definición fases funcionales', 'fr': 'Définition phases fonctionnelles', 'ar': 'تعريف المراحل الوظيفية', 'ca': 'Definició de les fases funcionals', 'ro': 'Definirea fazelor funcționale', 'pt': 'Definição das fases funcionais', 'el': 'Ορισμός λειτουργικών φάσεων', 'pl': 'Definicja faz funkcjonalnych'},
                '6.15': {'it': 'Sviluppo planimetrico', 'en': 'Planimetric development', 'de': 'Planimetrische Entwicklung', 'es': 'Desarrollo planimétrico', 'fr': 'Développement planimétrique', 'ar': 'التطور المستوي', 'ca': 'Desenvolupament planimètric', 'ro': 'Dezvoltare planimetrică', 'pt': 'Desenvolvimento planimétrico', 'el': 'Κατοψική ανάπτυξη', 'pl': 'Układ planu'}
            },
            'tomba_table': {
                '7.1': {'it': 'Tipo rituale', 'en': 'Ritual type', 'de': 'Ritualtyp', 'es': 'Tipo de ritual', 'fr': 'Type de rituel', 'ar': 'نوع الطقس', 'ca': 'Tipus de ritual', 'ro': 'Tip de ritual', 'pt': 'Tipo de ritual', 'el': 'Τύπος τελετουργίας', 'pl': 'Typ obrządku'},
                '7.2': {'it': 'Stato di conservazione', 'en': 'Conservation state', 'de': 'Erhaltungszustand', 'es': 'Estado de conservación', 'fr': 'État de conservation', 'ar': 'حالة الحفظ', 'ca': 'Estat de conservació', 'ro': 'Stare de conservare', 'pt': 'Estado de conservação', 'el': 'Κατάσταση διατήρησης', 'pl': 'Stan zachowania'},
                '7.3': {'it': 'Tipo copertura', 'en': 'Cover type', 'de': 'Abdeckungstyp', 'es': 'Tipo de cubierta', 'fr': 'Type de couverture', 'ar': 'نوع الغطاء', 'ca': 'Tipus de coberta', 'ro': 'Tip de acoperire', 'pt': 'Tipo de cobertura', 'el': 'Τύπος κάλυψης', 'pl': 'Typ przykrycia'},
                '7.4': {'it': 'Tipo tomba', 'en': 'Tomb type', 'de': 'Grabtyp', 'es': 'Tipo de tumba', 'fr': 'Type de tombe', 'ar': 'نوع القبر', 'ca': 'Tipus de tomba', 'ro': 'Tip de mormânt', 'pt': 'Tipo de sepultura', 'el': 'Τύπος τάφου', 'pl': 'Typ grobu'},
                '7.5': {'it': 'Corredo', 'en': 'Grave goods', 'de': 'Grabbeigaben', 'es': 'Ajuar funerario', 'fr': 'Mobilier funéraire', 'ar': 'المرفقات الجنائزية', 'ca': 'Aixovar', 'ro': 'Inventar funerar', 'pt': 'Espólio funerário', 'el': 'Κτερίσματα', 'pl': 'Wyposażenie grobowe'},
                '7.6': {'it': 'Tipo deposizione', 'en': 'Deposition type', 'de': 'Bestattungstyp', 'es': 'Tipo de deposición', 'fr': 'Type de dépôt', 'ar': 'نوع الإيداع', 'ca': 'Tipus de deposició', 'ro': 'Tip de depunere', 'pt': 'Tipo de deposição', 'el': 'Τύπος απόθεσης', 'pl': 'Typ depozycji'},
                '7.7': {'it': 'Tipo sepoltura', 'en': 'Burial type', 'de': 'Bestattungsart', 'es': 'Tipo de sepultura', 'fr': 'Type de sépulture', 'ar': 'نوع الدفن', 'ca': "Tipus d'enterrament", 'ro': 'Tip de înmormântare', 'pt': 'Tipo de enterramento', 'el': 'Τύπος ταφής', 'pl': 'Typ pochówku'},
                '7.8': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                '701.701': {'it': 'Segnacoli / Canale libatorio', 'en': 'Markers / Libation channel', 'de': 'Markierungen / Libationskanal', 'es': 'Señalizadores / Canal de libación', 'fr': 'Marqueurs / Canal de libation', 'ar': 'العلامات / قناة السكب', 'ca': 'Senyals / Canal de libació', 'ro': 'Marcaje / Canal de libație', 'pt': 'Marcadores / Canal de libação', 'el': 'Σήματα / Αγωγός σπονδών', 'pl': 'Oznaczenia / Kanał libacyjny'},
                '702.702': {'it': 'Presenza Corredo', 'en': 'Grave goods presence', 'de': 'Grabbeigaben vorhanden', 'es': 'Presencia de ajuar', 'fr': 'Présence de mobilier', 'ar': 'وجود المرفقات', 'ca': "Presència d'aixovar", 'ro': 'Prezența inventarului funerar', 'pt': 'Presença de espólio', 'el': 'Παρουσία κτερισμάτων', 'pl': 'Obecność wyposażenia'}
            },
            'individui_table': {
                # 8.1–8.5 portavano i nomi copiati dalla tomba (Tipo rituale,
                # Corredo…), ma la scheda Individui ci tiene le posizioni del
                # corpo: i nomi seguono quello che le liste contengono
                # (dizionario dei campi, 2026-12-21).
                '8.1': {'it': 'Posizione del cranio', 'en': 'Skull position', 'de': 'Schädellage', 'es': 'Posición del cráneo', 'fr': 'Position du crâne', 'ar': 'وضعية الجمجمة', 'ca': 'Posició del crani', 'ro': 'Poziția craniului', 'pt': 'Posição do crânio', 'el': 'Θέση κρανίου', 'pl': 'Położenie czaszki'},
                '8.2': {'it': 'Posizione dello scheletro', 'en': 'Skeleton position', 'de': 'Skelettlage', 'es': 'Posición del esqueleto', 'fr': 'Position du squelette', 'ar': 'وضعية الهيكل العظمي', 'ca': "Posició de l'esquelet", 'ro': 'Poziția scheletului', 'pt': 'Posição do esqueleto', 'el': 'Θέση σκελετού', 'pl': 'Położenie szkieletu'},
                '8.3': {'it': "Orientamento dell'asse", 'en': 'Body axis orientation', 'de': 'Ausrichtung der Körperachse', 'es': 'Orientación del eje', 'fr': "Orientation de l'axe", 'ar': 'اتجاه المحور', 'ca': "Orientació de l'eix", 'ro': 'Orientarea axei', 'pt': 'Orientação do eixo', 'el': 'Προσανατολισμός άξονα', 'pl': 'Orientacja osi'},
                '8.4': {'it': 'Posizione degli arti superiori', 'en': 'Upper limbs position', 'de': 'Lage der oberen Gliedmaßen', 'es': 'Posición de los miembros superiores', 'fr': 'Position des membres supérieurs', 'ar': 'وضعية الأطراف العلوية', 'ca': 'Posició de les extremitats superiors', 'ro': 'Poziția membrelor superioare', 'pt': 'Posição dos membros superiores', 'el': 'Θέση άνω άκρων', 'pl': 'Położenie kończyn górnych'},
                '8.5': {'it': 'Posizione degli arti inferiori', 'en': 'Lower limbs position', 'de': 'Lage der unteren Gliedmaßen', 'es': 'Posición de los miembros inferiores', 'fr': 'Position des membres inférieurs', 'ar': 'وضعية الأطراف السفلية', 'ca': 'Posició de les extremitats inferiors', 'ro': 'Poziția membrelor inferioare', 'pt': 'Posição dos membros inferiores', 'el': 'Θέση κάτω άκρων', 'pl': 'Położenie kończyn dolnych'},
                '8.6': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                # 801.801: completo / disturbato / in connessione, valori Sì/No
                '801.801': {'it': 'Valori sì/no', 'en': 'Yes/no values', 'de': 'Ja/Nein-Werte', 'es': 'Valores sí/no', 'fr': 'Valeurs oui/non', 'ar': 'قيم نعم/لا', 'ca': 'Valors sí/no', 'ro': 'Valori da/nu', 'pt': 'Valores sim/não', 'el': 'Τιμές ναι/όχι', 'pl': 'Wartości tak/nie'}
            },
            'documentazione_table': {
                '9.1': {'it': 'Tipo Documentazione', 'en': 'Documentation type', 'de': 'Dokumentationstyp', 'es': 'Tipo de documentación', 'fr': 'Type de documentation', 'ar': 'نوع التوثيق', 'ca': 'Tipus de documentació', 'ro': 'Tip de documentație', 'pt': 'Tipo de documentação', 'el': 'Τύπος τεκμηρίωσης', 'pl': 'Typ dokumentacji'},
                '9.2': {'it': 'Sorgente', 'en': 'Source', 'de': 'Quelle', 'es': 'Fuente', 'fr': 'Source', 'ar': 'المصدر', 'ca': 'Font', 'ro': 'Sursă', 'pt': 'Fonte', 'el': 'Πηγή', 'pl': 'Źródło'}
            },
            'tma_materiali_archeologici': {
                '10.1': {'it': 'Denominazione collocazione', 'en': 'Location name', 'de': 'Standortbezeichnung', 'es': 'Nombre de ubicación', 'fr': 'Nom de l\'emplacement', 'ar': 'اسم الموقع', 'ca': 'Denominació de la ubicació', 'ro': 'Denumirea amplasării', 'pt': 'Denominação da localização', 'el': 'Ονομασία θέσης φύλαξης', 'pl': 'Nazwa miejsca przechowywania'},
                '10.2': {'it': 'Tipologia Collocazione', 'en': 'Location typology', 'de': 'Standorttypologie', 'es': 'Tipología de ubicación', 'fr': 'Typologie d\'emplacement', 'ar': 'تصنيف الموقع', 'ca': 'Tipologia de la ubicació', 'ro': 'Tipologia amplasării', 'pt': 'Tipologia da localização', 'el': 'Τυπολογία θέσης φύλαξης', 'pl': 'Typ miejsca przechowywania'},
                '10.3': {'it': 'Località', 'en': 'Locality', 'de': 'Ortschaft', 'es': 'Localidad', 'fr': 'Localité', 'ar': 'المحلية', 'ca': 'Localitat', 'ro': 'Localitate', 'pt': 'Localidade', 'el': 'Τοποθεσία', 'pl': 'Miejscowość'},
                '10.4': {'it': 'Fascia Cronologica', 'en': 'Chronological range', 'de': 'Chronologischer Bereich', 'es': 'Rango cronológico', 'fr': 'Plage chronologique', 'ar': 'النطاق الزمني', 'ca': 'Franja cronològica', 'ro': 'Interval cronologic', 'pt': 'Intervalo cronológico', 'el': 'Χρονολογικό εύρος', 'pl': 'Przedział chronologiczny'},
                '10.5': {'it': 'Denominazione Scavo', 'en': 'Excavation name', 'de': 'Grabungsbezeichnung', 'es': 'Nombre de excavación', 'fr': 'Nom de la fouille', 'ar': 'اسم الحفرية', 'ca': "Denominació de l'excavació", 'ro': 'Denumirea săpăturii', 'pt': 'Denominação da escavação', 'el': 'Ονομασία ανασκαφής', 'pl': 'Nazwa badań wykopaliskowych'},
                '10.6': {'it': 'Tipologia Acquisizione', 'en': 'Acquisition typology', 'de': 'Erwerbstypologie', 'es': 'Tipología de adquisición', 'fr': 'Typologie d\'acquisition', 'ar': 'تصنيف الاستحواذ', 'ca': "Tipologia d'adquisició", 'ro': 'Tipologia achiziției', 'pt': 'Tipologia de aquisição', 'el': 'Τυπολογία απόκτησης', 'pl': 'Typ pozyskania'},
                '10.7': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                '10.8': {'it': 'Tipo foto', 'en': 'Photo type', 'de': 'Fototyp', 'es': 'Tipo de foto', 'fr': 'Type de photo', 'ar': 'نوع الصورة', 'ca': 'Tipus de foto', 'ro': 'Tip de fotografie', 'pt': 'Tipo de fotografia', 'el': 'Τύπος φωτογραφίας', 'pl': 'Typ zdjęcia'},
                '10.9': {'it': 'Tipo disegno', 'en': 'Drawing type', 'de': 'Zeichnungstyp', 'es': 'Tipo de dibujo', 'fr': 'Type de dessin', 'ar': 'نوع الرسم', 'ca': 'Tipus de dibuix', 'ro': 'Tip de desen', 'pt': 'Tipo de desenho', 'el': 'Τύπος σχεδίου', 'pl': 'Typ rysunku'},
                '10.15': {'it': 'Settore', 'en': 'Sector', 'de': 'Sektor', 'es': 'Sector', 'fr': 'Secteur', 'ar': 'القطاع', 'ca': 'Sector', 'ro': 'Sector', 'pt': 'Setor', 'el': 'Τομέας', 'pl': 'Sektor'}
            },
            'tma_materiali_ripetibili': {
                '10.10': {'it': 'Categoria', 'en': 'Category', 'de': 'Kategorie', 'es': 'Categoría', 'fr': 'Catégorie', 'ar': 'الفئة', 'ca': 'Categoria', 'ro': 'Categorie', 'pt': 'Categoria', 'el': 'Κατηγορία', 'pl': 'Kategoria'},
                '10.11': {'it': 'Classe', 'en': 'Class', 'de': 'Klasse', 'es': 'Clase', 'fr': 'Classe', 'ar': 'الصنف', 'ca': 'Classe', 'ro': 'Clasă', 'pt': 'Classe', 'el': 'Κλάση', 'pl': 'Klasa'},
                '10.12': {'it': 'Precisazione tipologica', 'en': 'Typological specification', 'de': 'Typologische Präzisierung', 'es': 'Precisión tipológica', 'fr': 'Précision typologique', 'ar': 'التحديد التصنيفي', 'ca': 'Precisió tipològica', 'ro': 'Precizare tipologică', 'pt': 'Precisão tipológica', 'el': 'Τυπολογική εξειδίκευση', 'pl': 'Uszczegółowienie typologiczne'},
                '10.13': {'it': 'Definizione', 'en': 'Definition', 'de': 'Definition', 'es': 'Definición', 'fr': 'Définition', 'ar': 'التعريف', 'ca': 'Definició', 'ro': 'Definiție', 'pt': 'Definição', 'el': 'Ορισμός', 'pl': 'Definicja'},
                '10.4': {'it': 'Cronologia', 'en': 'Chronology', 'de': 'Chronologie', 'es': 'Cronología', 'fr': 'Chronologie', 'ar': 'التسلسل الزمني', 'ca': 'Cronologia', 'ro': 'Cronologie', 'pt': 'Cronologia', 'el': 'Χρονολόγηση', 'pl': 'Chronologia'}
            },
            'pottery_table': {
                '11.1': {'it': 'Impasto', 'en': 'Fabric', 'de': 'Ton', 'es': 'Pasta', 'fr': 'Pâte', 'ar': 'العجينة', 'ca': 'Pasta', 'ro': 'Pastă', 'pt': 'Pasta', 'el': 'Πηλός', 'pl': 'Masa ceramiczna'},
                '11.2': {'it': 'Percentuale', 'en': 'Percent', 'de': 'Prozent', 'es': 'Porcentaje', 'fr': 'Pourcentage', 'ar': 'النسبة المئوية', 'ca': 'Percentatge', 'ro': 'Procent', 'pt': 'Percentagem', 'el': 'Ποσοστό', 'pl': 'Procent'},
                '11.3': {'it': 'Materiale', 'en': 'Material', 'de': 'Material', 'es': 'Material', 'fr': 'Matériau', 'ar': 'المادة', 'ca': 'Material', 'ro': 'Material', 'pt': 'Material', 'el': 'Υλικό', 'pl': 'Materiał'},
                '11.4': {'it': 'Forma', 'en': 'Form', 'de': 'Form', 'es': 'Forma', 'fr': 'Forme', 'ar': 'الشكل', 'ca': 'Forma', 'ro': 'Formă', 'pt': 'Forma', 'el': 'Σχήμα', 'pl': 'Forma'},
                '11.5': {'it': 'Forma specifica', 'en': 'Specific form/part', 'de': 'Spezifische Form/Teil', 'es': 'Forma específica', 'fr': 'Forme spécifique', 'ar': 'الشكل المحدد', 'ca': 'Forma específica', 'ro': 'Formă specifică', 'pt': 'Forma específica', 'el': 'Ειδικό σχήμα/τμήμα', 'pl': 'Forma szczegółowa/część'},
                '11.6': {'it': 'Tipo ceramica', 'en': 'Ware type', 'de': 'Keramiktyp', 'es': 'Tipo de cerámica', 'fr': 'Type de céramique', 'ar': 'نوع الفخار', 'ca': 'Tipus de ceràmica', 'ro': 'Tip de ceramică', 'pt': 'Tipo de cerâmica', 'el': 'Τύπος κεραμικής', 'pl': 'Typ ceramiki'},
                '11.7': {'it': 'Colore Munsell', 'en': 'Munsell color', 'de': 'Munsell-Farbe', 'es': 'Color Munsell', 'fr': 'Couleur Munsell', 'ar': 'لون مونسل', 'ca': 'Color Munsell', 'ro': 'Culoare Munsell', 'pt': 'Cor Munsell', 'el': 'Χρώμα Munsell', 'pl': 'Barwa Munsell'},
                '11.8': {'it': 'Trattamento superficie', 'en': 'Surface treatment', 'de': 'Oberflächenbehandlung', 'es': 'Tratamiento de superficie', 'fr': 'Traitement de surface', 'ar': 'معالجة السطح', 'ca': 'Tractament de superfície', 'ro': 'Tratamentul suprafeței', 'pt': 'Tratamento de superfície', 'el': 'Επεξεργασία επιφάνειας', 'pl': 'Opracowanie powierzchni'},
                '11.9': {'it': 'Decorazione esterna', 'en': 'External decoration', 'de': 'Außendekoration', 'es': 'Decoración externa', 'fr': 'Décoration externe', 'ar': 'الزخرفة الخارجية', 'ca': 'Decoració externa', 'ro': 'Decor exterior', 'pt': 'Decoração externa', 'el': 'Εξωτερική διακόσμηση', 'pl': 'Zdobienie zewnętrzne'},
                '11.10': {'it': 'Decorazione interna', 'en': 'Internal decoration', 'de': 'Innendekoration', 'es': 'Decoración interna', 'fr': 'Décoration interne', 'ar': 'الزخرفة الداخلية', 'ca': 'Decoració interna', 'ro': 'Decor interior', 'pt': 'Decoração interna', 'el': 'Εσωτερική διακόσμηση', 'pl': 'Zdobienie wewnętrzne'},
                '11.11': {'it': 'Tornio', 'en': 'Wheel made', 'de': 'Drehscheibe', 'es': 'Torno', 'fr': 'Tour', 'ar': 'الدولاب', 'ca': 'Torn', 'ro': 'Roată olărească', 'pt': 'Torno', 'el': 'Τροχός', 'pl': 'Koło garncarskie'},
                '11.12': {'it': 'Forma specifica', 'en': 'Specific shape', 'de': 'Spezifische Form', 'es': 'Forma específica', 'fr': 'Forme spécifique', 'ar': 'الشكل المحدد', 'ca': 'Forma específica', 'ro': 'Formă specifică', 'pt': 'Forma específica', 'el': 'Ειδικό σχήμα', 'pl': 'Kształt szczegółowy'},
                '11.13': {'it': 'Area', 'en': 'Area', 'de': 'Bereich', 'es': 'Área', 'fr': 'Zone', 'ar': 'المنطقة', 'ca': 'Àrea', 'ro': 'Zonă', 'pt': 'Área', 'el': 'Περιοχή', 'pl': 'Obszar'},
                '11.14': {'it': 'Tipo decorazione', 'en': 'Decoration type', 'de': 'Dekorationstyp', 'es': 'Tipo de decoración', 'fr': 'Type de décoration', 'ar': 'نوع الزخرفة', 'ca': 'Tipus de decoració', 'ro': 'Tip de decor', 'pt': 'Tipo de decoração', 'el': 'Τύπος διακόσμησης', 'pl': 'Typ zdobienia'},
                '11.15': {'it': 'Motivo decorazione', 'en': 'Decoration motif', 'de': 'Dekorationsmotiv', 'es': 'Motivo de decoración', 'fr': 'Motif de décoration', 'ar': 'زخرفة الزخرفة', 'ca': 'Motiu decoratiu', 'ro': 'Motiv decorativ', 'pt': 'Motivo decorativo', 'el': 'Διακοσμητικό μοτίβο', 'pl': 'Motyw zdobniczy'},
                '11.16': {'it': 'Posizione decorazione', 'en': 'Decoration position', 'de': 'Dekorationsposition', 'es': 'Posición de decoración', 'fr': 'Position de décoration', 'ar': 'موقع الزخرفة', 'ca': 'Posició de la decoració', 'ro': 'Poziția decorului', 'pt': 'Posição da decoração', 'el': 'Θέση διακόσμησης', 'pl': 'Położenie zdobienia'}
            },
            'ut_table': {
                '12.1': {'it': 'Tipo ricognizione', 'en': 'Survey type', 'de': 'Prospektionstyp', 'es': 'Tipo de prospección', 'fr': 'Type de prospection', 'ar': 'نوع المسح', 'ca': 'Tipus de prospecció', 'ro': 'Tip de prospecțiune', 'pt': 'Tipo de prospeção', 'el': 'Τύπος επιφανειακής έρευνας', 'pl': 'Typ prospekcji'},
                '12.2': {'it': 'Copertura vegetazione', 'en': 'Vegetation coverage', 'de': 'Vegetationsbedeckung', 'es': 'Cobertura de vegetación', 'fr': 'Couverture végétale', 'ar': 'الغطاء النباتي', 'ca': 'Cobertura vegetal', 'ro': 'Acoperire cu vegetație', 'pt': 'Cobertura vegetal', 'el': 'Κάλυψη βλάστησης', 'pl': 'Pokrycie roślinnością'},
                '12.3': {'it': 'Metodo GPS', 'en': 'GPS method', 'de': 'GPS-Methode', 'es': 'Método GPS', 'fr': 'Méthode GPS', 'ar': 'طريقة GPS', 'ca': 'Mètode GPS', 'ro': 'Metodă GPS', 'pt': 'Método GPS', 'el': 'Μέθοδος GPS', 'pl': 'Metoda GPS'},
                '12.4': {'it': 'Condizione superficie', 'en': 'Surface condition', 'de': 'Oberflächenzustand', 'es': 'Condición de superficie', 'fr': 'État de surface', 'ar': 'حالة السطح', 'ca': 'Condició de la superfície', 'ro': 'Starea suprafeței', 'pt': 'Condição da superfície', 'el': 'Κατάσταση επιφάνειας', 'pl': 'Stan powierzchni'},
                '12.5': {'it': 'Accessibilità', 'en': 'Accessibility', 'de': 'Zugänglichkeit', 'es': 'Accesibilidad', 'fr': 'Accessibilité', 'ar': 'إمكانية الوصول', 'ca': 'Accessibilitat', 'ro': 'Accesibilitate', 'pt': 'Acessibilidade', 'el': 'Προσβασιμότητα', 'pl': 'Dostępność'},
                '12.6': {'it': 'Condizioni meteo', 'en': 'Weather conditions', 'de': 'Wetterbedingungen', 'es': 'Condiciones meteorológicas', 'fr': 'Conditions météorologiques', 'ar': 'الظروف الجوية', 'ca': 'Condicions meteorològiques', 'ro': 'Condiții meteo', 'pt': 'Condições meteorológicas', 'el': 'Καιρικές συνθήκες', 'pl': 'Warunki pogodowe'}
            },
            'fauna_table': {
                '13.1': {'it': 'Contesto', 'en': 'Context', 'de': 'Kontext', 'es': 'Contexto', 'fr': 'Contexte', 'ar': 'السياق', 'ca': 'Context', 'ro': 'Context', 'pt': 'Contexto', 'el': 'Πλαίσιο', 'pl': 'Kontekst'},
                '13.2': {'it': 'Metodologia Recupero', 'en': 'Recovery methodology', 'de': 'Bergungsmethodik', 'es': 'Metodología de recuperación', 'fr': 'Méthodologie de récupération', 'ar': 'منهجية الاسترداد', 'ca': 'Metodologia de recuperació', 'ro': 'Metodologia de recuperare', 'pt': 'Metodologia de recuperação', 'el': 'Μεθοδολογία περισυλλογής', 'pl': 'Metoda pozyskania'},
                '13.3': {'it': 'Tipologia Accumulo', 'en': 'Accumulation type', 'de': 'Akkumulationstyp', 'es': 'Tipo de acumulación', 'fr': 'Type d\'accumulation', 'ar': 'نوع التراكم', 'ca': "Tipologia d'acumulació", 'ro': 'Tipul acumulării', 'pt': 'Tipologia de acumulação', 'el': 'Τύπος συσσώρευσης', 'pl': 'Typ akumulacji'},
                '13.4': {'it': 'Deposizione', 'en': 'Deposition', 'de': 'Ablagerung', 'es': 'Deposición', 'fr': 'Dépôt', 'ar': 'الترسب', 'ca': 'Deposició', 'ro': 'Depunere', 'pt': 'Deposição', 'el': 'Απόθεση', 'pl': 'Depozycja'},
                '13.5': {'it': 'Stato Frammentazione', 'en': 'Fragmentation state', 'de': 'Fragmentierungszustand', 'es': 'Estado de fragmentación', 'fr': 'État de fragmentation', 'ar': 'حالة التجزئة', 'ca': 'Estat de fragmentació', 'ro': 'Stare de fragmentare', 'pt': 'Estado de fragmentação', 'el': 'Κατάσταση θρυμματισμού', 'pl': 'Stan fragmentacji'},
                '13.6': {'it': 'Stato Conservazione', 'en': 'Conservation state', 'de': 'Erhaltungszustand', 'es': 'Estado de conservación', 'fr': 'État de conservation', 'ar': 'حالة الحفظ', 'ca': 'Estat de conservació', 'ro': 'Stare de conservare', 'pt': 'Estado de conservação', 'el': 'Κατάσταση διατήρησης', 'pl': 'Stan zachowania'},
                '13.7': {'it': 'Affidabilità Stratigrafica', 'en': 'Stratigraphic reliability', 'de': 'Stratigraphische Zuverlässigkeit', 'es': 'Fiabilidad estratigráfica', 'fr': 'Fiabilité stratigraphique', 'ar': 'الموثوقية الطبقية', 'ca': 'Fiabilitat estratigràfica', 'ro': 'Fiabilitate stratigrafică', 'pt': 'Fiabilidade estratigráfica', 'el': 'Στρωματογραφική αξιοπιστία', 'pl': 'Wiarygodność stratygraficzna'},
                '13.8': {'it': 'Tracce Combustione', 'en': 'Burning traces', 'de': 'Verbrennungsspuren', 'es': 'Trazas de combustión', 'fr': 'Traces de combustion', 'ar': 'آثار الاحتراق', 'ca': 'Traces de combustió', 'ro': 'Urme de ardere', 'pt': 'Vestígios de combustão', 'el': 'Ίχνη καύσης', 'pl': 'Ślady przepalenia'},
                '13.9': {'it': 'Tipo Combustione', 'en': 'Combustion type', 'de': 'Verbrennungstyp', 'es': 'Tipo de combustión', 'fr': 'Type de combustion', 'ar': 'نوع الاحتراق', 'ca': 'Tipus de combustió', 'ro': 'Tip de ardere', 'pt': 'Tipo de combustão', 'el': 'Τύπος καύσης', 'pl': 'Typ przepalenia'},
                '13.10': {'it': 'Connessione Anatomica', 'en': 'Anatomical connection', 'de': 'Anatomische Verbindung', 'es': 'Conexión anatómica', 'fr': 'Connexion anatomique', 'ar': 'الاتصال التشريحي', 'ca': 'Connexió anatòmica', 'ro': 'Conexiune anatomică', 'pt': 'Conexão anatómica', 'el': 'Ανατομική σύνδεση', 'pl': 'Układ anatomiczny'},
                '13.11': {'it': 'Specie', 'en': 'Species', 'de': 'Spezies', 'es': 'Especie', 'fr': 'Espèce', 'ar': 'النوع', 'ca': 'Espècie', 'pl': 'Gatunek', 'ro': 'Specie', 'pt': 'Espécie', 'el': 'Είδος'},
                '13.12': {'it': 'Parti Scheletriche (PSI)', 'en': 'Skeletal Parts (PSI)', 'de': 'Skelettteile (PSI)', 'es': 'Partes esqueléticas (PSI)', 'fr': 'Parties squelettiques (PSI)', 'ar': 'أجزاء الهيكل العظمي', 'ca': 'Parts esquelètiques (PSI)', 'pl': 'Części szkieletu (PSI)', 'ro': 'Părți scheletice (PSI)', 'pt': 'Partes esqueléticas (PSI)', 'el': 'Σκελετικά μέρη (PSI)'},
                '13.13': {'it': 'Elemento Anatomico', 'en': 'Anatomical Element', 'de': 'Anatomisches Element', 'es': 'Elemento anatómico', 'fr': 'Élément anatomique', 'ar': 'العنصر التشريحي', 'ca': 'Element anatòmic', 'pl': 'Element anatomiczny', 'ro': 'Element anatomic', 'pt': 'Elemento anatómico', 'el': 'Ανατομικό στοιχείο'},
                '13.14': {'it': 'Segni Tafonomici', 'en': 'Taphonomic Signs', 'de': 'Taphonomische Zeichen', 'es': 'Signos tafonómicos', 'fr': 'Signes taphonomiques', 'ar': 'علامات التافونومية', 'ca': 'Signes tafonòmics', 'pl': 'Ślady tafonomiczne', 'ro': 'Urme tafonomice', 'pt': 'Sinais tafonómicos', 'el': 'Ταφονομικά ίχνη'},
                '13.15': {'it': 'Caratterizzazione Tafonomica', 'en': 'Taphonomic Characterization', 'de': 'Taphonomische Charakterisierung', 'es': 'Caracterización tafonómica', 'fr': 'Caractérisation taphonomique', 'ar': 'وصف التافونومية', 'ca': 'Caracterització tafonòmica', 'pl': 'Charakterystyka tafonomiczna', 'ro': 'Caracterizare tafonomică', 'pt': 'Caracterização tafonómica', 'el': 'Ταφονομικός χαρακτηρισμός'},
                '13.16': {'it': 'Numero Stimato Resti', 'en': 'Estimated Number of Remains', 'de': 'Geschätzte Anzahl der Reste', 'es': 'Número estimado de restos', 'fr': 'Nombre estimé de restes', 'ar': 'العدد المقدر للبقايا', 'ca': 'Nombre estimat de restes', 'pl': 'Szacowana liczba szczątków', 'ro': 'Număr estimat de resturi', 'pt': 'Número estimado de restos', 'el': 'Εκτιμώμενος αριθμός καταλοίπων'}
            },
            'cantiere_personale_table': {
                '14.1': {'it': 'Ruolo', 'en': 'Role', 'de': 'Rolle', 'es': 'Rol', 'fr': 'Rôle', 'ar': 'الدور', 'ca': 'Rol', 'ro': 'Rol', 'pt': 'Função', 'el': 'Ρόλος', 'pl': 'Rola'},
                '14.2': {'it': 'Tipo Contratto', 'en': 'Contract Type', 'de': 'Vertragstyp', 'es': 'Tipo de Contrato', 'fr': 'Type de Contrat', 'ar': 'نوع العقد', 'ca': 'Tipus de Contracte', 'ro': 'Tip Contract', 'pt': 'Tipo de Contrato', 'el': 'Τύπος Σύμβασης', 'pl': 'Typ umowy'}
            },
            'cantiere_presenze_table': {
                '14.3': {'it': 'Tipo Giornata', 'en': 'Day Type', 'de': 'Tagestyp', 'es': 'Tipo de Jornada', 'fr': 'Type de Journée', 'ar': 'نوع اليوم', 'ca': 'Tipus de Jornada', 'ro': 'Tip Zi', 'pt': 'Tipo de Dia', 'el': 'Τύπος Ημέρας', 'pl': 'Typ dnia'}
            },
            'cantiere_attrezzature_table': {
                '14.4': {'it': 'Categoria', 'en': 'Category', 'de': 'Kategorie', 'es': 'Categoría', 'fr': 'Catégorie', 'ar': 'الفئة', 'ca': 'Categoria', 'ro': 'Categorie', 'pt': 'Categoria', 'el': 'Κατηγορία', 'pl': 'Kategoria'},
                '14.5': {'it': 'Stato', 'en': 'Status', 'de': 'Status', 'es': 'Estado', 'fr': 'État', 'ar': 'الحالة', 'ca': 'Estat', 'ro': 'Stare', 'pt': 'Estado', 'el': 'Κατάσταση', 'pl': 'Stan'},
                '14.6': {'it': 'Proprietà', 'en': 'Ownership', 'de': 'Eigentum', 'es': 'Propiedad', 'fr': 'Propriété', 'ar': 'الملكية', 'ca': 'Propietat', 'ro': 'Proprietate', 'pt': 'Propriedade', 'el': 'Ιδιοκτησία', 'pl': 'Własność'}
            },
            'cantiere_budget_table': {
                '14.7': {'it': 'Categoria', 'en': 'Category', 'de': 'Kategorie', 'es': 'Categoría', 'fr': 'Catégorie', 'ar': 'الفئة', 'ca': 'Categoria', 'ro': 'Categorie', 'pt': 'Categoria', 'el': 'Κατηγορία', 'pl': 'Kategoria'}
            }
        }
        return code_descriptions

    def charge_n_sigla(self):
        self.comboBox_tipologia_sigla.clear()
        self.comboBox_tipologia_sigla.update()
        list_names = self.list_names()

        # Convert display name to actual table name
        display_name = self.comboBox_nome_tabella.currentText()
        current_table = self.get_table_name_from_display(display_name)

        if current_table in list_names:
            self.comboBox_tipologia_sigla.clear()
            codes = list(list_names[current_table].keys())

            # Get current language - use self.L which is set from QGIS locale
            # Map QGIS locale to PyArchInit supported languages
            lang = self.L.lower() if hasattr(self, 'L') else 'it'
            # Fallback to 'it' if language not supported
            supported_langs = ['it', 'en', 'de', 'es', 'fr', 'ar', 'ca', 'ro', 'pt', 'el', 'pl']
            if lang not in supported_langs:
                lang = 'it'

            # Add codes with tooltips
            for code in codes:
                self.comboBox_tipologia_sigla.addItem(code)
                index = self.comboBox_tipologia_sigla.count() - 1
                desc_value = list_names[current_table][code]

                # Handle both old format (string) and new format (dict with language keys)
                if isinstance(desc_value, dict):
                    description = desc_value.get(lang, desc_value.get('it', str(desc_value)))
                else:
                    description = str(desc_value)

                self.comboBox_tipologia_sigla.setItemData(index, description, Qt.ItemDataRole.ToolTipRole)
                
        # Show hierarchy management widgets for TMA materials
        if is_tma_table(current_table):
            self.setup_tma_hierarchy_widgets()
    
    def setup_tma_hierarchy_widgets(self):
        """Setup hierarchy management widgets for TMA materials."""
        # Connect tipologia_sigla change to show/hide hierarchy widgets
        try:
            self.comboBox_tipologia_sigla.currentTextChanged.disconnect()
        except:
            pass
        self.comboBox_tipologia_sigla.currentTextChanged.connect(self.on_tma_tipologia_changed)
        
        # Check current tipologia
        self.on_tma_tipologia_changed()
    
    def on_tma_tipologia_changed(self):
        """Handle TMA tipologia change to show hierarchy options."""
        current_tipologia = self.comboBox_tipologia_sigla.currentText()
        
        QgsMessageLog.logMessage(f"TMA tipologia changed to: '{current_tipologia}'", "PyArchInit", Qgis.Info)
        
        # Hide hierarchy widgets by default
        self.hide_hierarchy_widgets()
        
        # Show hierarchy options based on tipologia
        # Correct codes:
        # - 10.3 = Località (no parent needed)
        # - 10.7 = Area (needs Località parent)
        # - 10.15 = Settore (needs Località and Area parent)
        
        if current_tipologia == '10.7':  # Area - needs Località parent
            QgsMessageLog.logMessage("Showing area parent widgets", "PyArchInit", Qgis.Info)
            self.show_area_parent_widgets()
        elif current_tipologia == '10.15':  # Settore - needs Località and Area parent
            QgsMessageLog.logMessage("Showing settore parent widgets", "PyArchInit", Qgis.Info)
            self.show_settore_parent_widgets()
    
    def hide_hierarchy_widgets(self):
        """Hide all hierarchy selection widgets."""
        if hasattr(self, 'label_parent_localita'):
            self.label_parent_localita.hide()
            self.comboBox_parent_localita.hide()
        if hasattr(self, 'label_parent_area'):
            self.label_parent_area.hide()
            self.comboBox_parent_area.hide()
    
    def show_area_parent_widgets(self):
        """Show widgets for selecting località parent for area."""
        # Show località selection
        if hasattr(self, 'label_parent_localita'):
            self.label_parent_localita.show()
            self.comboBox_parent_localita.show()
        
        # Hide area selection (not needed for area)
        if hasattr(self, 'label_parent_area'):
            self.label_parent_area.hide()
            self.comboBox_parent_area.hide()
        
        # Load località options
        QgsMessageLog.logMessage("About to load parent località", "PyArchInit", Qgis.Info)
        self.load_parent_localita()
        
        QgsMessageLog.logMessage("Area parent widgets shown", "PyArchInit", Qgis.Info)
    
    def show_settore_parent_widgets(self):
        """Show widgets for selecting località and area parents for settore."""
        # Show both località and area selection
        if hasattr(self, 'label_parent_localita'):
            self.label_parent_localita.show()
            self.comboBox_parent_localita.show()
        
        if hasattr(self, 'label_parent_area'):
            self.label_parent_area.show()
            self.comboBox_parent_area.show()
        
        # Load località options
        QgsMessageLog.logMessage("About to load parent località for settore", "PyArchInit", Qgis.Info)
        self.load_parent_localita()
        
        QgsMessageLog.logMessage("Settore parent widgets shown", "PyArchInit", Qgis.Info)
    
    def show_area_parent_dialog(self):
        """Show dialog for selecting località parent for area."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Seleziona Località per Area")
        dialog.setModal(True)
        dialog.resize(400, 150)
        
        layout = QVBoxLayout(dialog)
        
        # Create form layout
        form_layout = QFormLayout()
        
        # Località selection
        combo_localita = QComboBox()
        combo_localita.addItem("--- Seleziona località ---")
        
        # Load località options
        lingua = ""
        l = self.comboBox_lingua.currentText()
        for key, values in self.LANG.items():
            if l in values or str(l)[:2] in values:
                lingua = key
        
        search_dict = {
            'nome_tabella': "'tma_materiali_archeologici'",
            'tipologia_sigla': "'10.3'",  # Corrected: Località code
            'lingua': "'" + lingua + "'"
        }
        
        res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
        for i in res:
            combo_localita.addItem(f"{i.sigla} - {i.sigla_estesa}")
        
        form_layout.addRow("Località:", combo_localita)
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_ok = QPushButton("OK")
        btn_cancel = QPushButton("Annulla")
        button_layout.addWidget(btn_ok)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        
        # Store selection
        self.selected_localita_parent = None
        
        def on_ok():
            if combo_localita.currentIndex() > 0:
                self.selected_localita_parent = combo_localita.currentText().split(' - ')[0]
            dialog.accept()
        
        def on_cancel():
            self.selected_localita_parent = None
            dialog.reject()
        
        btn_ok.clicked.connect(on_ok)
        btn_cancel.clicked.connect(on_cancel)
        
        dialog.exec()
    
    def show_settore_parent_dialog(self):
        """Show dialog for selecting località and area parents for settore."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Seleziona Località e Area per Settore")
        dialog.setModal(True)
        dialog.resize(400, 200)
        
        layout = QVBoxLayout(dialog)
        
        # Create form layout
        form_layout = QFormLayout()
        
        # Località selection
        combo_localita = QComboBox()
        combo_localita.addItem("--- Seleziona località ---")
        
        # Area selection
        combo_area = QComboBox()
        combo_area.addItem("--- Prima seleziona località ---")
        combo_area.setEnabled(False)
        
        # Load località options
        lingua = ""
        l = self.comboBox_lingua.currentText()
        for key, values in self.LANG.items():
            if l in values or str(l)[:2] in values:
                lingua = key
        
        search_dict = {
            'nome_tabella': "'tma_materiali_archeologici'",
            'tipologia_sigla': "'10.3'",  # Corrected: Località code
            'lingua': "'" + lingua + "'"
        }
        
        res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
        for i in res:
            combo_localita.addItem(f"{i.sigla} - {i.sigla_estesa}")
        
        # Update areas when località changes
        def on_localita_changed():
            combo_area.clear()
            if combo_localita.currentIndex() > 0:
                combo_area.setEnabled(True)
                combo_area.addItem("--- Seleziona area ---")
                
                localita_sigla = combo_localita.currentText().split(' - ')[0]
                
                search_dict = {
                    'nome_tabella': "'tma_materiali_archeologici'",
                    'tipologia_sigla': "'10.7'",  # Area code,
                    'parent_sigla': "'" + localita_sigla + "'",
                    'lingua': "'" + lingua + "'"
                }
                
                res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                for i in res:
                    combo_area.addItem(f"{i.sigla} - {i.sigla_estesa}")
            else:
                combo_area.setEnabled(False)
                combo_area.addItem("--- Prima seleziona località ---")
        
        combo_localita.currentIndexChanged.connect(on_localita_changed)
        
        form_layout.addRow("Località:", combo_localita)
        form_layout.addRow("Area:", combo_area)
        layout.addLayout(form_layout)
        
        # Buttons
        button_layout = QHBoxLayout()
        btn_ok = QPushButton("OK")
        btn_cancel = QPushButton("Annulla")
        button_layout.addWidget(btn_ok)
        button_layout.addWidget(btn_cancel)
        layout.addLayout(button_layout)
        
        # Store selections
        self.selected_area_parent = None
        
        def on_ok():
            if combo_area.currentIndex() > 0:
                self.selected_area_parent = combo_area.currentText().split(' - ')[0]
            dialog.accept()
        
        def on_cancel():
            self.selected_area_parent = None
            dialog.reject()
        
        btn_ok.clicked.connect(on_ok)
        btn_cancel.clicked.connect(on_cancel)
        
        dialog.exec()
    
    def create_hierarchy_widgets(self):
        """Create hierarchy selection widgets dynamically."""
        # Create widgets for hierarchy selection
        self.label_parent_localita = QLabel("Località parent:")
        self.comboBox_parent_localita = QComboBox()
        self.comboBox_parent_localita.setEditable(True)
        
        self.label_parent_area = QLabel("Area parent:")
        self.comboBox_parent_area = QComboBox()
        self.comboBox_parent_area.setEditable(True)
        
        # Connect localita change to update areas
        self.comboBox_parent_localita.currentTextChanged.connect(self.on_parent_localita_changed)
        
        # Find the gridLayout_8 which contains the form fields
        try:
            # The UI file shows gridLayout_8 contains the form fields
            if hasattr(self, 'gridLayout_8'):
                layout = self.gridLayout_8
                
                # Find the row where tipologia_sigla is located (row 4 according to UI)
                # Add our widgets after tipologia_sigla (which is at row 4)
                
                # Add località parent at row 5
                layout.addWidget(self.label_parent_localita, 5, 0)
                layout.addWidget(self.comboBox_parent_localita, 5, 1)
                
                # Add area parent at row 6 
                layout.addWidget(self.label_parent_area, 6, 0)
                layout.addWidget(self.comboBox_parent_area, 6, 1)
                
                QgsMessageLog.logMessage("Hierarchy widgets added to gridLayout_8", "PyArchInit", Qgis.Info)
            else:
                QgsMessageLog.logMessage("gridLayout_8 not found in UI", "PyArchInit", Qgis.Warning)
                    
        except Exception as e:
            QgsMessageLog.logMessage(f"Could not add hierarchy widgets: {str(e)}", "PyArchInit", Qgis.Warning)
        
        # Initially hide all hierarchy widgets
        self.hide_hierarchy_widgets()
    
    def load_parent_areas(self):
        """Load available parent areas from thesaurus."""
        self.comboBox_parent_area.clear()
        self.comboBox_parent_area.addItem("")  # Empty option
        
        # Query areas from thesaurus
        search_dict = {
            'nome_tabella': 'tma_materiali_archeologici',
            'tipologia_sigla': '10.7',  # Area code
            'lingua': self.comboBox_lingua.currentText()
        }
        
        res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
        
        areas = []
        for i in res:
            areas.append(f"{i.sigla} - {i.sigla_estesa}")
        
        areas.sort()
        self.comboBox_parent_area.addItems(areas)
    
    def load_parent_localita(self):
        """Load available località from thesaurus."""
        self.comboBox_parent_localita.clear()
        self.comboBox_parent_localita.addItem("")  # Empty option
        
        if not self.DB_MANAGER:
            QgsMessageLog.logMessage("DB_MANAGER not available for loading località", "PyArchInit", Qgis.Warning)
            return
            
        try:
            # Get current language
            lingua = ""
            l = self.comboBox_lingua.currentText()
            for key, values in self.LANG.items():
                if l in values or str(l)[:2] in values:
                    lingua = key
            
            # Query località (code 10.3)
            search_dict = {
                'nome_tabella': "'tma_materiali_archeologici'",
                'tipologia_sigla': "'10.3'",  # Località
                'lingua': "'" + lingua + "'"
            }
            
            res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
            
            localita_items = []
            for i in res:
                localita_items.append(f"{i.sigla} - {i.sigla_estesa}")
            
            localita_items.sort()
            self.comboBox_parent_localita.addItems(localita_items)
            
            QgsMessageLog.logMessage(f"Loaded {len(localita_items)} località items", "PyArchInit", Qgis.Info)
            
        except Exception as e:
            QgsMessageLog.logMessage(f"Error loading località: {str(e)}", "PyArchInit", Qgis.Warning)
            self.comboBox_parent_localita.addItem("--- Errore caricamento località ---")
    
    def on_parent_localita_changed(self):
        """When località selection changes, update available areas."""
        if hasattr(self, 'comboBox_parent_area') and self.comboBox_parent_area.isVisible():
            # Clear and reload areas based on selected località
            self.comboBox_parent_area.clear()
            self.comboBox_parent_area.addItem("")  # Empty option
            
            selected_localita = self.comboBox_parent_localita.currentText()
            if selected_localita and selected_localita != "":
                
                # Extract sigla from selection
                localita_sigla = selected_localita.split(' - ')[0] if ' - ' in selected_localita else ''
                
                if not localita_sigla or not self.DB_MANAGER:
                    return
                    
                try:
                    # Get current language
                    lingua = ""
                    l = self.comboBox_lingua.currentText()
                    for key, values in self.LANG.items():
                        if l in values or str(l)[:2] in values:
                            lingua = key
                    
                    # Query areas that belong to this località
                    search_dict = {
                        'nome_tabella': "'tma_materiali_archeologici'",
                        'tipologia_sigla': "'10.7'",  # Area code
                        'parent_sigla': "'" + localita_sigla + "'",
                        'lingua': "'" + lingua + "'"
                    }
                    
                    res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                    
                    areas = []
                    for i in res:
                        areas.append(f"{i.sigla} - {i.sigla_estesa}")
                    
                    areas.sort()
                    self.comboBox_parent_area.addItems(areas)
                    
                    QgsMessageLog.logMessage(f"Loaded {len(areas)} areas for località {localita_sigla}", "PyArchInit", Qgis.Info)
                    
                except Exception as e:
                    QgsMessageLog.logMessage(f"Error loading areas: {str(e)}", "PyArchInit", Qgis.Warning)
    
    def on_pushButton_sort_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            dlg = SortPanelMain(self)
            dlg.insertItems(self.SORT_ITEMS)
            dlg.exec()

            items, order_type = dlg.ITEMS, dlg.TYPE_ORDER

            self.SORT_ITEMS_CONVERTED = []
            for i in items:
                self.SORT_ITEMS_CONVERTED.append(self.CONVERSION_DICT[str(i)])

            self.SORT_MODE = order_type
            self.empty_fields()

            id_list = []
            for i in self.DATA_LIST:
                id_list.append(getattr(i, self.ID_TABLE))
            self.DATA_LIST = []

            temp_data_list = self.DB_MANAGER.query_sort(id_list, self.SORT_ITEMS_CONVERTED, self.SORT_MODE,
                                                        self.MAPPER_TABLE_CLASS, self.ID_TABLE)

            for i in temp_data_list:
                self.DATA_LIST.append(i)
            self.BROWSE_STATUS = "b"
            self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
            if type(self.REC_CORR) == "<type 'str'>":
                corr = 0
            else:
                corr = self.REC_CORR

            self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
            self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
            self.SORT_STATUS = "o"
            self.label_sort.setText(self.SORTED_ITEMS[self.SORT_STATUS])
            self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
            self.fill_fields()

    def on_pushButton_new_rec_pressed(self):
        
        if bool(self.DATA_LIST):
            if self.data_error_check() == 1:
                pass
            else:
                if self.BROWSE_STATUS == "b":
                    if bool(self.DATA_LIST):
                        if self.records_equal_check() == 1:
                            if self.L=='it':
                                self.update_if(QMessageBox.warning(self, 'Errore',
                                                                   "Il record e' stato modificato. Vuoi salvare le modifiche?",QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
                            elif self.L=='de':
                                self.update_if(QMessageBox.warning(self, 'Error',
                                                                   "Der Record wurde geändert. Möchtest du die Änderungen speichern?",
                                                                   QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
                                                                   
                            else:
                                self.update_if(QMessageBox.warning(self, 'Error',
                                                                   "The record has been changed. Do you want to save the changes?",
                                                                   QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))

                            # set the GUI for a new record
        if self.BROWSE_STATUS != "n":
            self.BROWSE_STATUS = "n"
            self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
            self.empty_fields()
            self.label_sort.setText(self.SORTED_ITEMS["n"])

            self.setComboBoxEditable(["self.comboBox_sigla"], 1)
            self.setComboBoxEditable(["self.comboBox_sigla_estesa"], 1)
            self.setComboBoxEditable(["self.comboBox_tipologia_sigla"], 1)
            self.setComboBoxEditable(["self.comboBox_nome_tabella"], 1)
            self.setComboBoxEditable(["self.comboBox_lingua"], 1)

            self.setComboBoxEnable(["self.comboBox_sigla"], "True")
            self.setComboBoxEnable(["self.comboBox_sigla_estesa"], "True")
            self.setComboBoxEnable(["self.comboBox_tipologia_sigla"], "True")
            self.setComboBoxEnable(["self.comboBox_nome_tabella"], "True")
            self.setComboBoxEnable(["self.comboBox_lingua"], "True")

            self.set_rec_counter('', '')
            self.enable_button(0)

    def on_pushButton_save_pressed(self):
        # save record
        if self.BROWSE_STATUS == "b":
            if self.data_error_check() == 0:
                if self.records_equal_check() == 1:
                    if self.L=='it':
                        self.update_if(QMessageBox.warning(self, 'Errore',
                                                           "Il record e' stato modificato. Vuoi salvare le modifiche?",QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
                    elif self.L=='de':
                        self.update_if(QMessageBox.warning(self, 'Error',
                                                           "Der Record wurde geändert. Möchtest du die Änderungen speichern?",
                                                           QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
                                                    
                    else:
                        self.update_if(QMessageBox.warning(self, 'Error',
                                                           "The record has been changed. Do you want to save the changes?",
                                                           QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
                    self.SORT_STATUS = "n"
                    self.label_sort.setText(self.SORTED_ITEMS[self.SORT_STATUS])
                    self.enable_button(1)
                    self.fill_fields(self.REC_CORR)
                else:
                    if self.L=='it':
                        QMessageBox.warning(self, "ATTENZIONE", "Non è stata realizzata alcuna modifica.", QMessageBox.StandardButton.Ok)
                    elif self.L=='de':
                        QMessageBox.warning(self, "ACHTUNG", "Keine Änderung vorgenommen", QMessageBox.StandardButton.Ok)
                    else:
                        QMessageBox.warning(self, "Warning", "No changes have been made", QMessageBox.StandardButton.Ok) 
        else:
            if self.data_error_check() == 0:
                test_insert = self.insert_new_rec()
                if test_insert == 1:
                    self.empty_fields()
                    self.label_sort.setText(self.SORTED_ITEMS["n"])
                    self.charge_list()
                    self.charge_records()
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                    self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), len(self.DATA_LIST) - 1
                    self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)

                    self.setComboBoxEditable(["self.comboBox_sigla"], 1)
                    self.setComboBoxEditable(["self.comboBox_sigla_estesa"], 1)
                    self.setComboBoxEditable(["self.comboBox_tipologia_sigla"], 1)
                    self.setComboBoxEditable(["self.comboBox_nome_tabella"], 1)
                    self.setComboBoxEditable(["self.comboBox_lingua"], 1)

                    self.setComboBoxEnable(["self.comboBox_sigla"], "False")
                    self.setComboBoxEnable(["self.comboBox_sigla_estesa"], "False")
                    self.setComboBoxEnable(["self.comboBox_tipologia_sigla"], "False")
                    self.setComboBoxEnable(["self.comboBox_nome_tabella"], "False")
                    self.setComboBoxEnable(["self.comboBox_lingua"], "False")

                    self.fill_fields(self.REC_CORR)
                    self.enable_button(1)
                else:
                    pass

    def data_error_check(self):
        test = 0
        EC = Error_check()
        if self.L=='it':
            if EC.data_is_empty(str(self.comboBox_sigla.currentText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Campo Sigla \n Il campo non deve essere vuoto", QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_sigla_estesa.currentText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Campo Sigla estesa \n Il campo non deve essere vuoto",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_tipologia_sigla.currentText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Tipologia sigla. \n Il campo non deve essere vuoto",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_nome_tabella.currentText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Campo Nome tabella \n Il campo non deve essere vuoto",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_lingua.currentText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Campo lingua \n Il campo non deve essere vuoto",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.textEdit_descrizione_sigla.toPlainText())) == 0:
                QMessageBox.warning(self, "ATTENZIONE", "Campo Descrizione \n Il campo non deve essere vuoto",
                                    QMessageBox.StandardButton.Ok)
                test = 1
        
        

        elif self.L=='de':
            if EC.data_is_empty(str(self.comboBox_sigla.currentText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Feld Abkürzung \n Das Feld darf nicht leer sein", QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_sigla_estesa.currentText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Feld Erweitertes Abkürzungszeichen \n Das Feld darf nicht leer sein",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_tipologia_sigla.currentText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Abkürzungtyp. \n Das Feld darf nicht leer sein",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_nome_tabella.currentText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Tabellenname \n Das Feld darf nicht leer sein",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_lingua.currentText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Feld Sprache \n Das Feld darf nicht leer sein",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.textEdit_descrizione_sigla.toPlainText())) == 0:
                QMessageBox.warning(self, "ACHTUNG", "Feld Beschreibung \n Das Feld darf nicht leer sein",
                                    QMessageBox.StandardButton.Ok)
                test = 1
        else:
            if EC.data_is_empty(str(self.comboBox_sigla.currentText())) == 0:
                QMessageBox.warning(self, "WARNING", "Code Field \n The field must not be empty", QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_sigla_estesa.currentText())) == 0:
                QMessageBox.warning(self, "WARNING", "Code whole field \n The field must not be empty",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_tipologia_sigla.currentText())) == 0:
                QMessageBox.warning(self, "WARNING", "Code typology \n The field must not be empty",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_nome_tabella.currentText())) == 0:
                QMessageBox.warning(self, "WARNING", "Table name \n The field must not be empty",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.comboBox_lingua.currentText())) == 0:
                QMessageBox.warning(self, "WARNING", "Language field \n The field must not be empty",
                                    QMessageBox.StandardButton.Ok)
                test = 1

            if EC.data_is_empty(str(self.textEdit_descrizione_sigla.toPlainText())) == 0:
                QMessageBox.warning(self, "WARNING", "Description field \n The field must not be empty",
                                    QMessageBox.StandardButton.Ok)
                test = 1        
        return test

    def insert_new_rec(self):
        try:
            # Get display name and convert to actual table name
            display_name = str(self.comboBox_nome_tabella.currentText())
            table_name = self.get_table_name_from_display(display_name)
            
            # Get hierarchy data if this is TMA material
            id_parent = None
            parent_sigla = None
            hierarchy_level = 0
            
            if is_tma_table(table_name):
                tipologia = str(self.comboBox_tipologia_sigla.currentText())
                hierarchy_level = TMA_HIERARCHY_LEVELS.get(tipologia, 0)

                if tipologia == '10.7':  # Area
                    # Show dialog to select parent località
                    self.show_area_parent_dialog()
                    if hasattr(self, 'selected_localita_parent') and self.selected_localita_parent:
                        parent_sigla = self.selected_localita_parent
                    
                    if parent_sigla:
                        # Find parent ID - try multiple table name formats
                        lingua = str(self.comboBox_lingua.currentText())
                        
                        # Try with display name first
                        search_dict = {
                            'nome_tabella': display_name,
                            'sigla': parent_sigla,
                            'tipologia_sigla': "10.3",  # Località
                            'lingua': lingua
                        }
                        QgsMessageLog.logMessage(f"Searching for parent with: {search_dict}", "PyArchInit", Qgis.Info)
                        parent_records = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                        QgsMessageLog.logMessage(f"Found {len(parent_records) if parent_records else 0} parent records", "PyArchInit", Qgis.Info)
                        
                        # Se non si trova, si riprova col **nome di tabella** (quello
                        # vero nel database): prima questo ripeteva il nome
                        # visualizzato, quindi non ripiegava su niente.
                        if not parent_records:
                            search_dict_lowercase = {
                                'nome_tabella': 'tma_materiali_archeologici',
                                'sigla': parent_sigla,
                                'tipologia_sigla': "10.3",  # Località
                                'lingua': lingua
                            }
                            QgsMessageLog.logMessage(f"Trying with lowercase table name: {search_dict_lowercase}", "PyArchInit", Qgis.Info)
                            parent_records = self.DB_MANAGER.query_bool(search_dict_lowercase, self.MAPPER_TABLE_CLASS)
                            QgsMessageLog.logMessage(f"Found {len(parent_records) if parent_records else 0} parent records with lowercase", "PyArchInit", Qgis.Info)
                        
                        if parent_records:
                            id_parent = parent_records[0].id_thesaurus_sigle
                            QgsMessageLog.logMessage(f"Setting id_parent to: {id_parent}", "PyArchInit", Qgis.Info)
                        else:
                            QgsMessageLog.logMessage(f"No parent record found for sigla: {parent_sigla}", "PyArchInit", Qgis.Warning)
                            # Try without language constraint
                            search_dict_no_lang = {
                                'nome_tabella': 'tma_materiali_archeologici',
                                'sigla': parent_sigla,
                                'tipologia_sigla': "10.3"  # Località
                            }
                            QgsMessageLog.logMessage(f"Trying search without language: {search_dict_no_lang}", "PyArchInit", Qgis.Info)
                            parent_records = self.DB_MANAGER.query_bool(search_dict_no_lang, self.MAPPER_TABLE_CLASS)
                            if parent_records:
                                id_parent = parent_records[0].id_thesaurus_sigle
                                QgsMessageLog.logMessage(f"Found parent without language constraint, setting id_parent to: {id_parent}", "PyArchInit", Qgis.Info)
                            else:
                                QgsMessageLog.logMessage(f"Still no parent record found for sigla: {parent_sigla}", "PyArchInit", Qgis.Warning)
                        
                elif tipologia == '10.15':  # Settore
                    # Show dialog to select parent area
                    self.show_settore_parent_dialog()
                    if hasattr(self, 'selected_area_parent') and self.selected_area_parent:
                        parent_sigla = self.selected_area_parent
                        
                        if parent_sigla:
                            # Find parent ID - try multiple table name formats
                            lingua = str(self.comboBox_lingua.currentText())
                            
                            # Try with display name first
                            search_dict = {
                                'nome_tabella': display_name,
                                'sigla': parent_sigla,
                                'tipologia_sigla': "10.7",  # Area
                                'lingua': lingua
                            }
                            QgsMessageLog.logMessage(f"Searching for area parent with: {search_dict}", "PyArchInit", Qgis.Info)
                            parent_records = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                            QgsMessageLog.logMessage(f"Found {len(parent_records) if parent_records else 0} area parent records", "PyArchInit", Qgis.Info)
                            
                            # Se non si trova, si riprova col **nome di tabella** (quello
                        # vero nel database): prima questo ripeteva il nome
                        # visualizzato, quindi non ripiegava su niente.
                            if not parent_records:
                                search_dict_lowercase = {
                                    'nome_tabella': 'tma_materiali_archeologici',
                                    'sigla': parent_sigla,
                                    'tipologia_sigla': "10.7",  # Area
                                    'lingua': lingua
                                }
                                QgsMessageLog.logMessage(f"Trying area search with lowercase table name: {search_dict_lowercase}", "PyArchInit", Qgis.Info)
                                parent_records = self.DB_MANAGER.query_bool(search_dict_lowercase, self.MAPPER_TABLE_CLASS)
                                QgsMessageLog.logMessage(f"Found {len(parent_records) if parent_records else 0} area parent records with lowercase", "PyArchInit", Qgis.Info)
                            
                            if parent_records:
                                id_parent = parent_records[0].id_thesaurus_sigle
                                QgsMessageLog.logMessage(f"Setting id_parent to: {id_parent}", "PyArchInit", Qgis.Info)
                            else:
                                QgsMessageLog.logMessage(f"No area parent record found for sigla: {parent_sigla}", "PyArchInit", Qgis.Warning)
                                # Try without language constraint
                                search_dict_no_lang = {
                                    'nome_tabella': 'tma_materiali_archeologici',
                                    'sigla': parent_sigla,
                                    'tipologia_sigla': "10.7"  # Area
                                }
                                QgsMessageLog.logMessage(f"Trying area search without language: {search_dict_no_lang}", "PyArchInit", Qgis.Info)
                                parent_records = self.DB_MANAGER.query_bool(search_dict_no_lang, self.MAPPER_TABLE_CLASS)
                                if parent_records:
                                    id_parent = parent_records[0].id_thesaurus_sigle
                                    QgsMessageLog.logMessage(f"Found area parent without language constraint, setting id_parent to: {id_parent}", "PyArchInit", Qgis.Info)
                                else:
                                    QgsMessageLog.logMessage(f"Still no area parent record found for sigla: {parent_sigla}", "PyArchInit", Qgis.Warning)
            
            # Create data with hierarchy fields - use actual table name for nome_tabella
            data = self.DB_MANAGER.insert_values_thesaurus(
                self.DB_MANAGER.max_num_id(self.MAPPER_TABLE_CLASS, self.ID_TABLE) + 1,
                table_name,  # 1 - nome tabella (use actual table name, e.g., 'fauna_table')
                str(self.comboBox_sigla.currentText()),  # 2 - sigla
                str(self.comboBox_sigla_estesa.currentText()),  # 3 - sigla estesa
                str(self.textEdit_descrizione_sigla.toPlainText()),  # 4 - descrizione
                str(self.comboBox_tipologia_sigla.currentText()),  # 5 - tipologia sigla
                str(self.comboBox_lingua.currentText()),  # 6 - lingua
                0,  # 7 - order_layer (default)
                id_parent,  # 8 - id_parent
                parent_sigla,  # 9 - parent_sigla
                hierarchy_level)  # 10 - hierarchy_level

            try:
                self.DB_MANAGER.insert_data_session(data)
                
                # Check if this field should be synchronized
                sigla = str(self.comboBox_sigla.currentText())
                sigla_estesa = str(self.comboBox_sigla_estesa.currentText())
                descrizione = str(self.textEdit_descrizione_sigla.toPlainText())
                tipologia_sigla = str(self.comboBox_tipologia_sigla.currentText())
                lingua = str(self.comboBox_lingua.currentText())
                
                # Synchronize if needed - pass actual table name
                self.synchronize_field_values(sigla, sigla_estesa, descrizione, tipologia_sigla, lingua, table_name)
                
                return 1
            except Exception as e:
                e_str = str(e)
                if e_str.__contains__("IntegrityError"):
                    
                    if self.L=='it':
                        msg = self.ID_TABLE + " gia' presente nel database"
                        QMessageBox.warning(self, "Error", "Error" + str(msg), QMessageBox.StandardButton.Ok)
                    elif self.L=='de':
                        msg = self.ID_TABLE + " bereits in der Datenbank"
                        QMessageBox.warning(self, "Error", "Error" + str(msg), QMessageBox.StandardButton.Ok)  
                    else:
                        msg = self.ID_TABLE + " exist in db"
                        QMessageBox.warning(self, "Error", "Error" + str(msg), QMessageBox.StandardButton.Ok)  
                else:
                    msg = e
                    QMessageBox.warning(self, "Error", "Error 1 \n" + str(msg), QMessageBox.StandardButton.Ok)
                return 0
        except Exception as e:
            QMessageBox.warning(self, "Error", "Error 2 \n" + str(e), QMessageBox.StandardButton.Ok)
            return 0
    
    def check_synchronized_field(self, sigla_estesa, tipologia_sigla, table_name):
        """Check if this field should be synchronized across tables"""
        # Convert display name to actual table name for comparison
        actual_table_name = self.get_table_name_from_display(table_name)
        for field_name, table_list in self.SYNCHRONIZED_FIELDS.items():
            for table, code in table_list:
                if table == actual_table_name and code == tipologia_sigla:
                    # This is a synchronized field
                    return field_name, table_list
        return None, None
    
    def synchronize_field_values(self, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua, table_name):
        """Synchronize field values across all related tables"""
        field_name, table_list = self.check_synchronized_field(sigla_estesa, tipologia_sigla, table_name)
        
        if field_name and table_list:
            # This is a synchronized field - propagate to all related tables
            sync_count = 0
            errors = []
            actual_table_name = self.get_table_name_from_display(table_name)
            
            for target_table, target_code in table_list:
                if target_table != actual_table_name:  # Don't sync to the same table
                    try:
                        # Use actual table name for nome_tabella (not display name)
                        # Check if record already exists
                        search_dict = {
                            'nome_tabella': "'" + target_table + "'",
                            'sigla': "'" + sigla + "'",
                            'tipologia_sigla': "'" + target_code + "'",
                            'lingua': "'" + lingua + "'"
                        }
                        existing = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)

                        if not existing:
                            # Insert new synchronized record using actual table name
                            data = self.DB_MANAGER.insert_values_thesaurus(
                                self.DB_MANAGER.max_num_id(self.MAPPER_TABLE_CLASS, self.ID_TABLE) + 1,
                                target_table,  # Use actual table name (e.g., 'fauna_table')
                                sigla,
                                sigla_estesa,
                                descrizione + " [Sincronizzato da " + table_name + "]",
                                target_code,
                                lingua
                            )
                            self.DB_MANAGER.insert_data_session(data)
                            sync_count += 1
                        else:
                            # Update existing record
                            self.DB_MANAGER.update(self.MAPPER_TABLE_CLASS,
                                                 self.ID_TABLE,
                                                 [existing[0].id_thesaurus_sigle],
                                                 ['sigla_estesa', 'descrizione'],
                                                 [sigla_estesa, descrizione + " [Sincronizzato da " + table_name + "]"])
                            sync_count += 1
                    except Exception as e:
                        errors.append("Errore sincronizzazione con " + self.get_display_name_from_table(target_table) + ": " + str(e))
            
            # Report results
            if sync_count > 0:
                if self.L == 'it':
                    msg = f"Campo '{field_name}' sincronizzato su {sync_count} tabelle"
                elif self.L == 'de':
                    msg = f"Feld '{field_name}' auf {sync_count} Tabellen synchronisiert"
                else:
                    msg = f"Field '{field_name}' synchronized to {sync_count} tables"
                
                if errors:
                    msg += "\n\nErrori:\n" + "\n".join(errors)
                
                QMessageBox.information(self, "Sincronizzazione", msg, QMessageBox.StandardButton.Ok)
    
    def check_record_state(self):
        ec = self.data_error_check()
        if ec == 1:
            return 1  # ci sono errori di immissione
        elif self.records_equal_check() == 1 and ec == 0:
            if self.L=='it':
                self.update_if(
                
                    QMessageBox.warning(self, 'Errore', "Il record e' stato modificato. Vuoi salvare le modifiche?",
                                        QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
            elif self.L=='de':
                self.update_if(
                    QMessageBox.warning(self, 'Errore', "Der Record wurde geändert. Möchtest du die Änderungen speichern?",
                                        QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
            else:
                self.update_if(
                    QMessageBox.warning(self, "Error", "The record has been changed. You want to save the changes?",
                                        QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel))
            # self.charge_records()
            return 0  # non ci sono errori di immissione

            # records surf functions

    def on_pushButton_view_all_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            self.empty_fields()
            self.charge_records()
            self.fill_fields()
            self.BROWSE_STATUS = "b"
            self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
            if type(self.REC_CORR) == "<type 'str'>":
                corr = 0
            else:
                corr = self.REC_CORR
            self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
            self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
            self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
            self.label_sort.setText(self.SORTED_ITEMS["n"])

            # records surf functions

    def on_pushButton_first_rec_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            try:
                self.empty_fields()
                self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                self.fill_fields(0)
                self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e), QMessageBox.StandardButton.Ok)

    def on_pushButton_last_rec_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            try:
                self.empty_fields()
                self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), len(self.DATA_LIST) - 1
                self.fill_fields(self.REC_CORR)
                self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e), QMessageBox.StandardButton.Ok)

    def on_pushButton_prev_rec_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            self.REC_CORR = self.REC_CORR - 1
            if self.REC_CORR == -1:
                self.REC_CORR = 0
                if self.L=='it':
                    QMessageBox.warning(self, "Attenzione", "Sei al primo record!", QMessageBox.StandardButton.Ok)
                elif self.L=='de':
                    QMessageBox.warning(self, "Achtung", "du befindest dich im ersten Datensatz!", QMessageBox.StandardButton.Ok)
                else:
                    QMessageBox.warning(self, "Warning", "You are to the first record!", QMessageBox.StandardButton.Ok)        
            else:
                try:
                    self.empty_fields()
                    self.fill_fields(self.REC_CORR)
                    self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)
                except Exception as e:
                    QMessageBox.warning(self, "Error", str(e), QMessageBox.StandardButton.Ok)

    def on_pushButton_next_rec_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            self.REC_CORR = self.REC_CORR + 1
            if self.REC_CORR >= self.REC_TOT:
                self.REC_CORR = self.REC_CORR - 1
                if self.L=='it':
                    QMessageBox.warning(self, "Attenzione", "Sei all'ultimo record!", QMessageBox.StandardButton.Ok)
                elif self.L=='de':
                    QMessageBox.warning(self, "Achtung", "du befindest dich im letzten Datensatz!", QMessageBox.StandardButton.Ok)
                else:
                    QMessageBox.warning(self, "Error", "You are to the first record!", QMessageBox.StandardButton.Ok)  
            else:
                try:
                    self.empty_fields()
                    self.fill_fields(self.REC_CORR)
                    self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)
                except Exception as e:
                    QMessageBox.warning(self, "Error", str(e), QMessageBox.StandardButton.Ok)

    # ── traduzioni di una voce (5.32.0) ──────────────────────────────

    def _translations_of(self, row):
        """La stessa voce nelle altre lingue."""
        return thesaurus_translations(
            row, self.DB_MANAGER.thesaurus_rows(row.nome_tabella, row.tipologia_sigla))

    @staticmethod
    def _language_list(rows):
        return ", ".join(sorted({language_name(r.lingua) for r in rows}))

    def _ask(self, key, rows):
        answer = QMessageBox.question(
            self, th_text(self.L, 'warning'),
            th_text(self.L, key, n=len(rows), langs=self._language_list(rows)),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        return answer == QMessageBox.StandardButton.Yes

    def _ids_to_delete(self):
        """La voce aperta e, se l'utente vuole, le sue traduzioni: se restano,
        le tendine continuano a mostrarla in un'altra lingua."""
        row = self.DATA_LIST[self.REC_CORR]
        ids = [getattr(row, self.ID_TABLE)]
        others = self._translations_of(row)
        if others and self._ask('delete_q', others):
            ids += [getattr(r, self.ID_TABLE) for r in others]
        return ids

    def _rename_translations(self, table, tipologia, lingua, old_sigla, new_sigla):
        """La sigla lega le traduzioni: cambiarla in una lingua sola le separa."""
        others = [r for r in self.DB_MANAGER.thesaurus_rows(table, tipologia)
                  if str(r.sigla or '').strip() == str(old_sigla or '').strip()
                  and str(r.lingua)[:2].lower() != str(lingua)[:2].lower()]
        if others and self._ask('sigla_q', others):
            for r in others:
                self.DB_MANAGER.update(self.MAPPER_TABLE_CLASS, self.ID_TABLE,
                                       [int(getattr(r, self.ID_TABLE))], ['sigla'], [new_sigla])

    def on_pushButton_add_translation_pressed(self):
        if self.BROWSE_STATUS != 'b' or not self.DATA_LIST:
            QMessageBox.information(self, th_text(self.L, 'button'), th_text(self.L, 'select'),
                                    QMessageBox.StandardButton.Ok)
            return
        if self.check_record_state() == 1:
            return
        from ..gui.thesaurus_translation_dialog import ThesaurusTranslationDialog
        row = self.DATA_LIST[self.REC_CORR]
        dialog = ThesaurusTranslationDialog(
            row, self._translations_of(row),
            self.DB_MANAGER.thesaurus_rows(row.nome_tabella, row.tipologia_sigla), self.L, self)
        if not dialog.missing:
            QMessageBox.information(self, th_text(self.L, 'button'), th_text(self.L, 'complete'),
                                    QMessageBox.StandardButton.Ok)
            return
        if dialog.exec():
            self.add_translation(row, *dialog.values())

    def on_pushButton_import_skos_pressed(self):
        """Anteprima e importazione da un vocabolario SKOS; si scrive solo ciò
        che l'utente seleziona e conferma."""
        if self.BROWSE_STATUS == 'b' and self.DATA_LIST and self.check_record_state() == 1:
            return
        from ..gui.thesaurus_skos_dialog import ThesaurusSkosDialog
        dialog = ThesaurusSkosDialog(self.DB_MANAGER, self.L, self.list_names(),
                                     self.get_display_name_from_table, self)
        dialog.exec()
        if dialog.imported:
            self._show_after_import()

    def _show_after_import(self):
        """Ricarica l'elenco e resta sulla voce aperta. Una voce nuova che si
        sta scrivendo non si tocca: l'elenco si ricarica al salvataggio."""
        browsing = self.BROWSE_STATUS == 'b' and bool(self.DATA_LIST)
        if not browsing and str(self.comboBox_sigla_estesa.currentText()).strip():
            return
        row_id = getattr(self.DATA_LIST[self.REC_CORR], self.ID_TABLE) if browsing else None
        self.charge_records()
        self.BROWSE_STATUS = 'b'
        self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
        self.label_sort.setText(self.SORTED_ITEMS["n"])
        self.REC_TOT = len(self.DATA_LIST)
        self.REC_CORR = next((i for i, r in enumerate(self.DATA_LIST)
                              if getattr(r, self.ID_TABLE) == row_id), 0)
        if not browsing:
            for name in ('sigla', 'sigla_estesa', 'tipologia_sigla', 'nome_tabella', 'lingua'):
                self.setComboBoxEnable(["self.comboBox_%s" % name], "False")
            self.enable_button(1)
        self.fill_fields(self.REC_CORR)
        self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)

    def add_translation(self, row, code, text, description):
        """Scrive la voce nella lingua ``code`` con la stessa sigla (e gli
        stessi genitori, per la gerarchia TMA) e la apre."""
        try:
            new_id = self.DB_MANAGER.max_num_id(self.MAPPER_TABLE_CLASS, self.ID_TABLE) + 1
            lingua = THESAURUS_LANGUAGES[code]
            self.DB_MANAGER.insert_data_session(self.DB_MANAGER.insert_values_thesaurus(
                new_id, row.nome_tabella, row.sigla, text, description, row.tipologia_sigla, lingua,
                row.order_layer or 0, row.id_parent, row.parent_sigla, row.hierarchy_level or 0))
            self.synchronize_field_values(row.sigla, text, description, row.tipologia_sigla,
                                          lingua, row.nome_tabella)
        except Exception as e:
            QMessageBox.warning(self, th_text(self.L, 'warning'), str(e),
                                QMessageBox.StandardButton.Ok)
            return False
        self.charge_records()
        self.REC_TOT = len(self.DATA_LIST)
        self.REC_CORR = next((i for i, r in enumerate(self.DATA_LIST)
                              if getattr(r, self.ID_TABLE) == new_id), 0)
        self.fill_fields(self.REC_CORR)
        self.set_rec_counter(self.REC_TOT, self.REC_CORR + 1)
        QMessageBox.information(self, th_text(self.L, 'button'),
                                th_text(self.L, 'added', text=text, lang=language_name(code)),
                                QMessageBox.StandardButton.Ok)
        return True

    def on_pushButton_delete_pressed(self):
        if self.L=='it':
            msg = QMessageBox.warning(self, "Attenzione!!!",
                                      "Vuoi veramente eliminare il record? \n L'azione è irreversibile",
                                      QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
            if msg == QMessageBox.StandardButton.Cancel:
                QMessageBox.warning(self, "Messagio!!!", "Azione Annullata!")
            else:
                try:
                    for id_to_delete in self._ids_to_delete():
                        self.DB_MANAGER.delete_one_record(self.TABLE_NAME, self.ID_TABLE, id_to_delete)
                    self.charge_records()  # charge records from DB
                    QMessageBox.warning(self, "Messaggio!!!", "Record eliminato!")
                except Exception as e:
                    QMessageBox.warning(self, "Messaggio!!!", "Tipo di errore: " + str(e))
                if not bool(self.DATA_LIST):
                    QMessageBox.warning(self, "Attenzione", "Il database è vuoto!", QMessageBox.StandardButton.Ok)
                    self.DATA_LIST = []
                    self.DATA_LIST_REC_CORR = []
                    self.DATA_LIST_REC_TEMP = []
                    self.REC_CORR = 0
                    self.REC_TOT = 0
                    self.empty_fields()
                    self.set_rec_counter(0, 0)
                    # check if DB is empty
                if bool(self.DATA_LIST):
                    self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                    self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                    self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
                    self.charge_list()
                    self.fill_fields()
        elif self.L=='de':
            msg = QMessageBox.warning(self, "Achtung!!!",
                                      "Willst du wirklich diesen Eintrag löschen? \n Der Vorgang ist unumkehrbar",
                                      QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
            if msg == QMessageBox.StandardButton.Cancel:
                QMessageBox.warning(self, "Message!!!", "Aktion annulliert!")
            else:
                try:
                    for id_to_delete in self._ids_to_delete():
                        self.DB_MANAGER.delete_one_record(self.TABLE_NAME, self.ID_TABLE, id_to_delete)
                    self.charge_records()  # charge records from DB
                    QMessageBox.warning(self, "Message!!!", "Record gelöscht!")
                except Exception as e:
                    QMessageBox.warning(self, "Messagge!!!", "Errortyp: " + str(e))
                if not bool(self.DATA_LIST):
                    QMessageBox.warning(self, "Achtung", "Die Datenbank ist leer!", QMessageBox.StandardButton.Ok)
                    self.DATA_LIST = []
                    self.DATA_LIST_REC_CORR = []
                    self.DATA_LIST_REC_TEMP = []
                    self.REC_CORR = 0
                    self.REC_TOT = 0
                    self.empty_fields()
                    self.set_rec_counter(0, 0)
                    # check if DB is empty
                if bool(self.DATA_LIST):
                    self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                    self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                    self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
                    self.charge_list()
                    self.fill_fields()
        else:
            msg = QMessageBox.warning(self, "Warning!!!",
                                      "Do you really want to break the record? \n Action is irreversible.",
                                      QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
            if msg == QMessageBox.StandardButton.Cancel:
                QMessageBox.warning(self, "Message!!!", "Action deleted!")
            else:
                try:
                    for id_to_delete in self._ids_to_delete():
                        self.DB_MANAGER.delete_one_record(self.TABLE_NAME, self.ID_TABLE, id_to_delete)
                    self.charge_records()  # charge records from DB
                    QMessageBox.warning(self, "Message!!!", "Record deleted!")
                except Exception as e:
                    QMessageBox.warning(self, "Message!!!", "error type: " + str(e))
                if not bool(self.DATA_LIST):
                    QMessageBox.warning(self, "Warning", "the db is empty!", QMessageBox.StandardButton.Ok)
                    self.DATA_LIST = []
                    self.DATA_LIST_REC_CORR = []
                    self.DATA_LIST_REC_TEMP = []
                    self.REC_CORR = 0
                    self.REC_TOT = 0
                    self.empty_fields()
                    self.set_rec_counter(0, 0)
                    # check if DB is empty
                if bool(self.DATA_LIST):
                    self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                    self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                    self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
                    self.charge_list()
                    self.fill_fields()  
            
            
            
            self.SORT_STATUS = "n"
            self.label_sort.setText(self.SORTED_ITEMS[self.SORT_STATUS])

    def on_pushButton_sigle_pressed(self):
        """Load thesaurus codes documentation in webView_adarte"""
        filepath = os.path.dirname(__file__)
        # Map language codes to file names
        lang_files = {
            'it': 'codici_it.html',
            'de': 'codici_de.html',
            'en': 'codici_en.html',
            'es': 'codici_es.html',
            'fr': 'codici_fr.html',
            'ar': 'codici_ar.html',
            'ca': 'codici_ca.html',
            # le pagine c'erano, ma l'elenco no: chi usava queste lingue
            # vedeva la pagina inglese (17 ottobre 2026)
            'el': 'codici_el.html',
            'pl': 'codici_pl.html',
            'pt': 'codici_pt.html',
            'ro': 'codici_ro.html',
        }
        # Get the file for current language, default to English
        filename = lang_files.get(self.L, 'codici_en.html')
        filepath = os.path.join(filepath, filename)
        # Check if file exists, fallback to English if not
        if not os.path.exists(filepath):
            filepath = os.path.join(os.path.dirname(__file__), 'codici_en.html')
        # Read HTML content and display in webView_adarte
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                html_content = f.read()
            self.webView_adarte.setHtml(html_content)
            self.webView_adarte.show()
        except Exception as e:
            QMessageBox.warning(self, "Thesaurus", f"Errore nel caricamento: {str(e)}", QMessageBox.StandardButton.Ok)
    def on_pushButton_new_search_pressed(self):
        if self.check_record_state() == 1:
            pass
        else:
            self.enable_button_search(0)

            # set the GUI for a new search
            if self.BROWSE_STATUS != "f":
                self.BROWSE_STATUS = "f"
                self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                ###
                self.setComboBoxEditable(["self.comboBox_sigla"], 1)
                self.setComboBoxEditable(["self.comboBox_sigla_estesa"], 1)
                self.setComboBoxEditable(["self.comboBox_tipologia_sigla"], 1)
                self.setComboBoxEditable(["self.comboBox_nome_tabella"], 1)
                self.setComboBoxEditable(["self.comboBox_lingua"], 1)

                self.setComboBoxEnable(["self.comboBox_sigla"], "True")
                self.setComboBoxEnable(["self.comboBox_sigla_estesa"], "True")
                self.setComboBoxEnable(["self.comboBox_tipologia_sigla"], "True")
                self.setComboBoxEnable(["self.comboBox_nome_tabella"], "True")
                self.setComboBoxEnable(["self.comboBox_lingua"], "True")

                self.setComboBoxEnable(["self.textEdit_descrizione_sigla"], "False")
                ###
                self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                self.set_rec_counter('', '')
                self.label_sort.setText(self.SORTED_ITEMS["n"])
                self.charge_list()
                self.empty_fields()

    def on_pushButton_search_go_pressed(self):
        if self.BROWSE_STATUS != "f":
            if self.L=='it':
                QMessageBox.warning(self, "ATTENZIONE", "Per eseguire una nuova ricerca clicca sul pulsante 'new search' ",
                                    QMessageBox.StandardButton.Ok)
            elif self.L=='de':
                QMessageBox.warning(self, "ACHTUNG", "Um eine neue Abfrage zu starten drücke  'new search' ",
                                    QMessageBox.StandardButton.Ok)
            else:
                QMessageBox.warning(self, "WARNING", "To perform a new search click on the 'new search' button ",
                                    QMessageBox.StandardButton.Ok) 
        else:
            # Convert display name to actual table name for search
            table_name = self.get_table_name_from_display(str(self.comboBox_nome_tabella.currentText()))
            search_dict = {
                self.TABLE_FIELDS[0]: "'" + table_name + "'",  # 1 - Nome tabella
                self.TABLE_FIELDS[1]: "'" + str(self.comboBox_sigla.currentText()) + "'",  # 2 - sigla
                self.TABLE_FIELDS[2]: "'" + str(self.comboBox_sigla_estesa.currentText()) + "'",  # 3 - sigla estesa
                self.TABLE_FIELDS[4]: "'" + str(self.comboBox_tipologia_sigla.currentText()) + "'",
                self.TABLE_FIELDS[5]: "'" + str(self.comboBox_lingua.currentText()) + "'"
                # 3 - tipologia sigla
            }

            u = Utility()
            search_dict = u.remove_empty_items_fr_dict(search_dict)

            if not bool(search_dict):
                if self.L=='it':
                    QMessageBox.warning(self, "ATTENZIONE", "Non è stata impostata nessuna ricerca!!!", QMessageBox.StandardButton.Ok)
                elif self.L=='de':
                    QMessageBox.warning(self, "ACHTUNG", "Keine Abfrage definiert!!!", QMessageBox.StandardButton.Ok)
                else:
                    QMessageBox.warning(self, " WARNING", "No search has been set!!!", QMessageBox.StandardButton.Ok)      
            else:
                res = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                if not bool(res):
                    if self.L=='it':
                        QMessageBox.warning(self, "ATTENZIONE", "Non è stato trovato nessun record!", QMessageBox.StandardButton.Ok)
                    elif self.L=='de':
                        QMessageBox.warning(self, "ACHTUNG", "Keinen Record gefunden!", QMessageBox.StandardButton.Ok)
                    else:
                        QMessageBox.warning(self, "WARNING", "No record found!", QMessageBox.StandardButton.Ok) 

                    self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)
                    self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]

                    self.fill_fields(self.REC_CORR)
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])

                    self.setComboBoxEditable(["self.comboBox_sigla"], 1)
                    self.setComboBoxEditable(["self.comboBox_sigla_estesa"], 1)
                    self.setComboBoxEditable(["self.comboBox_tipologia_sigla"], 1)
                    self.setComboBoxEditable(["self.comboBox_nome_tabella"], 1)
                    self.setComboBoxEditable(["self.comboBox_lingua"], 1)

                    self.setComboBoxEnable(["self.comboBox_sigla"], "False")
                    self.setComboBoxEnable(["self.comboBox_sigla_estesa"], "False")
                    self.setComboBoxEnable(["self.comboBox_tipologia_sigla"], "False")
                    self.setComboBoxEnable(["self.comboBox_nome_tabella"], "False")
                    self.setComboBoxEnable(["self.comboBox_lingua"], "False")

                    self.setComboBoxEnable(["self.textEdit_descrizione_sigla"], "True")

                else:
                    self.DATA_LIST = []

                    for i in res:
                        self.DATA_LIST.append(i)

                    self.REC_TOT, self.REC_CORR = len(self.DATA_LIST), 0
                    self.DATA_LIST_REC_TEMP = self.DATA_LIST_REC_CORR = self.DATA_LIST[0]
                    self.fill_fields()
                    self.BROWSE_STATUS = "b"
                    self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                    self.set_rec_counter(len(self.DATA_LIST), self.REC_CORR + 1)

                    if self.L=='it':
                        if self.REC_TOT == 1:
                            strings = ("E' stato trovato", self.REC_TOT, "record")
                        else:
                            strings = ("Sono stati trovati", self.REC_TOT, "records")
                    elif self.L=='de':
                        if self.REC_TOT == 1:
                            strings = ("Es wurde gefunden", self.REC_TOT, "record")
                        else:
                            strings = ("Sie wurden gefunden", self.REC_TOT, "records")
                    else:
                        if self.REC_TOT == 1:
                            strings = ("It has been found", self.REC_TOT, "record")
                        else:
                            strings = ("They have been found", self.REC_TOT, "records")

                        self.setComboBoxEditable(["self.comboBox_sigla"], 1)
                        self.setComboBoxEditable(["self.comboBox_sigla_estesa"], 1)
                        self.setComboBoxEditable(["self.comboBox_tipologia_sigla"], 1)
                        self.setComboBoxEditable(["self.comboBox_nome_tabella"], 1)
                        self.setComboBoxEditable(["self.comboBox_lingua"], 1)

                        self.setComboBoxEnable(["self.comboBox_sigla"], "False")
                        self.setComboBoxEnable(["self.comboBox_sigla_estesa"], "False")
                        self.setComboBoxEnable(["self.comboBox_tipologia_sigla"], "False")
                        self.setComboBoxEnable(["self.comboBox_nome_tabella"], "False")
                        self.setComboBoxEnable(["self.comboBox_lingua"], "False")

                        self.setComboBoxEnable(["self.textEdit_descrizione_sigla"], "True")

                    QMessageBox.warning(self, "Message", "%s %d %s" % strings, QMessageBox.StandardButton.Ok)

        self.enable_button_search(1)

    def on_pushButton_test_pressed(self):
        pass

    ##      data = "Sito: " + str(self.comboBox_sito.currentText())
    ##
    ##      test = Test_area(data)
    ##      test.run_test()

    def on_pushButton_draw_pressed(self):
        pass

        # self.pyQGIS.charge_layers_for_draw(["1", "2", "3", "4", "5", "7", "8", "9", "10", "12"])

    def on_pushButton_sites_geometry_pressed(self):
        pass

    ##      sito = unicode(self.comboBox_sito.currentText())
    ##      self.pyQGIS.charge_sites_geometry(["1", "2", "3", "4", "8"], "sito", sito)

    def on_pushButton_sync_tma_thesaurus_pressed(self):
        """Sincronizza il thesaurus TMA con inventario materiali e aree"""
        try:
            # Import the sync module
            from ..modules.utility.pyarchinit_tma_thesaurus_sync import TMAThesaurusSync
            
            # Ask user which sync direction they want
            from qgis.PyQt.QtWidgets import QMessageBox
            msg = QMessageBox()
            msg.setWindowTitle("Direzione Sincronizzazione")
            msg.setText("Scegli la direzione della sincronizzazione:")
            msg.setInformativeText("Da Tabelle verso Thesaurus: sincronizza i dati esistenti nelle tabelle verso il thesaurus\n\n"
                                   "Da TMA verso altre tabelle: copia le voci predefinite del thesaurus TMA verso US e Inventario")
            
            btn_to_thesaurus = msg.addButton("Da Tabelle → Thesaurus", QMessageBox.ButtonRole.AcceptRole)
            btn_from_tma = msg.addButton("Da TMA → Altre tabelle", QMessageBox.ButtonRole.AcceptRole)
            msg.addButton(QMessageBox.StandardButton.Cancel)
            
            msg.exec()
            
            if msg.clickedButton() == btn_to_thesaurus:
                # Original sync: from tables to thesaurus
                self._sync_tables_to_thesaurus()
            elif msg.clickedButton() == btn_from_tma:
                # New sync: from TMA thesaurus to other tables
                self._sync_tma_to_other_tables()
                
        except Exception as e:
            QgsMessageLog.logMessage(f"Errore sincronizzazione: {str(e)}", "PyArchInit", Qgis.Critical)
            QMessageBox.critical(self, "Errore", f"Errore durante la sincronizzazione:\n{str(e)}")
    
    def _sync_tables_to_thesaurus(self):
        """Sincronizza dai dati delle tabelle verso il thesaurus"""
        try:
            from ..modules.utility.pyarchinit_tma_thesaurus_sync import TMAThesaurusSync
            from qgis.PyQt.QtWidgets import QProgressDialog
            
            progress = QProgressDialog("Sincronizzazione in corso...", "Annulla", 0, 100, self)
            progress.setWindowTitle("Sincronizzazione Tabelle → Thesaurus")
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.show()
            
            sync = TMAThesaurusSync(self.DB_MANAGER)
            
            # Step 1: Sync all areas from all tables
            progress.setLabelText("Sincronizzazione aree da tutte le tabelle...")
            progress.setValue(20)
            QApplication.processEvents()
            
            if not progress.wasCanceled():
                sync.sync_all_areas_to_thesaurus()
            
            # Step 2: Sync all settori from us_table and tma
            progress.setLabelText("Sincronizzazione settori...")
            progress.setValue(50)
            QApplication.processEvents()
            
            if not progress.wasCanceled():
                sync.sync_all_settori_to_thesaurus()
            
            # Step 3: Sync inventory materials
            progress.setLabelText("Sincronizzazione materiali da inventario...")
            progress.setValue(70)
            QApplication.processEvents()
            
            if not progress.wasCanceled():
                sync.sync_all_inventory_to_thesaurus()
            
            progress.setValue(90)
            
            # Reload thesaurus data
            self.charge_records()
            self.fill_fields()
            
            progress.close()
            
            if self.L == 'it':
                QMessageBox.information(self, "Completato", "Sincronizzazione completata!")
            else:
                QMessageBox.information(self, "Complete", "Synchronization complete!")
                
        except Exception as e:
            progress.close()
            QgsMessageLog.logMessage(f"Errore sync tables to thesaurus: {str(e)}", "PyArchInit", Qgis.Critical)
            QMessageBox.critical(self, "Errore", f"Errore durante la sincronizzazione:\n{str(e)}")
    
    def _sync_tma_to_other_tables(self):
        """Sincronizza dal thesaurus TMA verso le altre tabelle"""
        try:
            from ..modules.utility.pyarchinit_tma_thesaurus_sync import TMAThesaurusSync
            from qgis.PyQt.QtWidgets import QProgressDialog
            
            progress = QProgressDialog("Sincronizzazione in corso...", "Annulla", 0, 100, self)
            progress.setWindowTitle("Sincronizzazione TMA → Altre Tabelle")
            progress.setWindowModality(Qt.WindowModality.WindowModal)
            progress.show()
            
            sync = TMAThesaurusSync(self.DB_MANAGER)
            
            # Step 1: Sync TMA areas to US and other tables
            progress.setLabelText("Sincronizzazione aree TMA verso US...")
            progress.setValue(30)
            QApplication.processEvents()
            
            areas_synced = 0
            if not progress.wasCanceled():
                areas_synced = sync.sync_tma_thesaurus_to_other_tables()
            
            # Step 2: Sync TMA materials to inventory
            progress.setLabelText("Sincronizzazione materiali TMA verso Inventario...")
            progress.setValue(60)
            QApplication.processEvents()
            
            materials_synced = 0
            if not progress.wasCanceled():
                materials_synced = sync.sync_tma_materials_to_inventory()
            
            progress.setValue(90)
            
            # Reload thesaurus data
            if not progress.wasCanceled():
                progress.setLabelText("Ricaricamento dati...")
                self.charge_records()
                self.charge_list()
                self.fill_fields()
            
            progress.close()
            
            # Show results
            msg_text = f"Sincronizzazione completata!\n\n"
            msg_text += f"Aree sincronizzate da TMA verso US: {areas_synced}\n"
            msg_text += f"Valori materiali sincronizzati: {materials_synced}"
            
            if self.L == 'it':
                QMessageBox.information(self, "Completato", msg_text)
            else:
                msg_text = f"Synchronization complete!\n\n"
                msg_text += f"Areas synced from TMA to US: {areas_synced}\n"
                msg_text += f"Material values synced: {materials_synced}"
                QMessageBox.information(self, "Complete", msg_text)
                
        except Exception as e:
            if 'progress' in locals():
                progress.close()
            QgsMessageLog.logMessage(f"Errore sync TMA to other tables: {str(e)}", "PyArchInit", Qgis.Critical)
            QMessageBox.critical(self, "Errore", f"Errore durante la sincronizzazione:\n{str(e)}")
            
    def on_pushButton_rel_pdf_pressed(self):
        pass

    ##      check=QMessageBox.warning(self, "Attention", "Under testing: this method can contains some bugs. Do you want proceed?",QMessageBox.Cancel,1)
    ##      if check == 1:
    ##          erp = exp_rel_pdf(unicode(self.comboBox_sito.currentText()))
    ##          erp.export_rel_pdf()

    def update_if(self, msg):
        rec_corr = self.REC_CORR
        if msg == QMessageBox.StandardButton.Ok:
            test = self.update_record()
            if test == 1:
                id_list = []
                for i in self.DATA_LIST:
                    id_list.append(getattr(i, self.ID_TABLE))
                self.DATA_LIST = []
                if self.SORT_STATUS == "n":
                    temp_data_list = self.DB_MANAGER.query_sort(id_list, [self.ID_TABLE], 'asc',
                                                                self.MAPPER_TABLE_CLASS,
                                                                self.ID_TABLE)  # self.DB_MANAGER.query_bool(self.SEARCH_DICT_TEMP, self.MAPPER_TABLE_CLASS) #
                else:
                    temp_data_list = self.DB_MANAGER.query_sort(id_list, self.SORT_ITEMS_CONVERTED, self.SORT_MODE,
                                                                self.MAPPER_TABLE_CLASS, self.ID_TABLE)
                for i in temp_data_list:
                    self.DATA_LIST.append(i)
                self.BROWSE_STATUS = "b"
                self.label_status.setText(self.STATUS_ITEMS[self.BROWSE_STATUS])
                if type(self.REC_CORR) == "<type 'str'>":
                    corr = 0
                else:
                    corr = self.REC_CORR
                return 1
            elif test == 0:
                return 0

                # custom functions

    def charge_records(self):
        # Single ordered query - replaces double query pattern for better performance
        self.DATA_LIST = self.DB_MANAGER.query_ordered(self.MAPPER_TABLE_CLASS, self.ID_TABLE, 'asc')

    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today

    def table2dict(self, n):
        self.tablename = n
        table = getattr(self, self.tablename.replace("self.", "") if self.tablename.startswith("self.") else self.tablename)
        row = table.rowCount()
        col = table.columnCount()
        lista = []
        for r in range(row):
            sub_list = []
            for c in range(col):
                value = table.item(r, c)
                if bool(value):
                    sub_list.append(str(value.text()))
            lista.append(sub_list)
        return lista

    def empty_fields(self):
        self.comboBox_sigla.setEditText("")  # 1 - Sigla
        self.comboBox_sigla_estesa.setEditText("")  # 2 - Sigla estesa
        self.comboBox_tipologia_sigla.setEditText("")  # 1 - Tipologia sigla
        self.comboBox_nome_tabella.setEditText("")  # 2 - Nome tabella
        self.textEdit_descrizione_sigla.clear()  # 4 - Descrizione
        self.comboBox_lingua.setEditText("")

    def fill_fields(self, n=0):
        self.rec_num = n

        str(self.comboBox_sigla.setEditText(self.DATA_LIST[self.rec_num].sigla))  # 1 - Sigla
        str(self.comboBox_sigla_estesa.setEditText(self.DATA_LIST[self.rec_num].sigla_estesa))  # 2 - Sigla estesa
        # Prima la tabella, poi il codice: cambiare la tabella ricarica la
        # lista dei codici (charge_n_sigla) e cancellava il codice appena
        # scritto, passando a un record di un'altra tabella.
        # Convert table name to display name when loading
        display_name = self.get_display_name_from_table(self.DATA_LIST[self.rec_num].nome_tabella)
        str(self.comboBox_nome_tabella.setEditText(display_name))  # 4 - nome tabella
        str(self.comboBox_tipologia_sigla.setEditText(
            self.DATA_LIST[self.rec_num].tipologia_sigla))  # 3 - tipologia sigla
        str(str(
            self.textEdit_descrizione_sigla.setText(self.DATA_LIST[self.rec_num].descrizione)))  # 5 - descrizione sigla
        str(self.comboBox_lingua.setEditText(self.DATA_LIST[self.rec_num].lingua))  # 6 - lingua

        # I genitori del record precedente non devono restare nelle tendine:
        # set_LIST_REC_TEMP li leggerebbe come una modifica.
        self._clear_parent_selections()

        # Handle hierarchy fields for TMA materials
        if hasattr(self.DATA_LIST[self.rec_num], 'parent_sigla') and self.DATA_LIST[self.rec_num].parent_sigla:
            # Let the tipologia change handler create the widgets and populate them
            # This will trigger on_comboBox_tipologia_sigla_currentIndexChanged which creates the widgets
            # Then we need to set the parent values
            QTimer.singleShot(100, lambda: self._restore_parent_selections(n))

    def _clear_parent_selections(self):
        """Svuota la scelta di Località/Area parent (le voci restano)."""
        for name in ('comboBox_parent_area', 'comboBox_parent_localita'):
            combo = getattr(self, name, None)
            if combo is not None:
                if combo.count():
                    combo.setCurrentIndex(0)  # la voce vuota in testa
                else:
                    combo.setEditText('')

    @staticmethod
    def _select_parent(combo, sigla):
        """Seleziona «SIGLA - …» nella tendina; False se non c'è."""
        for i in range(combo.count()):
            if combo.itemText(i).startswith(sigla + ' - '):
                combo.setCurrentIndex(i)
                return True
        return False

    def _restore_parent_selections(self, n):
        """Restore parent selections after widgets are created."""
        try:
            record = self.DATA_LIST[n]
            table_name = record.nome_tabella
            tipologia = record.tipologia_sigla
            parent_sigla = getattr(record, 'parent_sigla', None)

            if not (is_tma_table(table_name) and parent_sigla):
                return
            if tipologia == '10.7' and hasattr(self, 'comboBox_parent_localita'):  # Area
                self._select_parent(self.comboBox_parent_localita, parent_sigla)
            elif tipologia == '10.15' and hasattr(self, 'comboBox_parent_area'):  # Settore
                # Prima la località dell'area: è la sua scelta che carica le
                # aree (on_parent_localita_changed); poi l'area. Il livello
                # non conta: basta il codice 10.15.
                if hasattr(self, 'comboBox_parent_localita'):
                    search_dict = {
                        'nome_tabella': "'" + table_name + "'",
                        'sigla': "'" + parent_sigla + "'",
                        'tipologia_sigla': "'10.7'"
                    }
                    parent_area = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
                    if parent_area and getattr(parent_area[0], 'parent_sigla', None):
                        self._select_parent(self.comboBox_parent_localita, parent_area[0].parent_sigla)
                if not self._select_parent(self.comboBox_parent_area, parent_sigla):
                    # la località era già quella: le aree non si sono ricaricate
                    self.on_parent_localita_changed()
                    self._select_parent(self.comboBox_parent_area, parent_sigla)
        except Exception as e:
            QgsMessageLog.logMessage(f"Error restoring parent selections: {e}", "PyArchInit", Qgis.Warning)

    def set_rec_counter(self, t, c):
        self.rec_tot = t
        self.rec_corr = c
        self.label_rec_tot.setText(str(self.rec_tot))
        self.label_rec_corrente.setText(str(self.rec_corr))

    def _tma_parent_from_combo(self, tipologia, table_name):
        """(parent_sigla, id_parent) scelti nelle tendine per un'Area o un
        Settore TMA, o None se la tendina non dice niente."""
        if tipologia == '10.7':  # Area: genitore = Località
            combo, parent_code = getattr(self, 'comboBox_parent_localita', None), '10.3'
        elif tipologia == '10.15':  # Settore: genitore = Area
            combo, parent_code = getattr(self, 'comboBox_parent_area', None), '10.7'
        else:
            return None
        if combo is None:
            return None
        sigla = tma_parent_sigla(combo.currentText())
        if not sigla:
            return None
        search_dict = {
            'nome_tabella': "'" + table_name + "'",
            'sigla': "'" + sigla + "'",
            'tipologia_sigla': "'" + parent_code + "'"
        }
        parent_records = self.DB_MANAGER.query_bool(search_dict, self.MAPPER_TABLE_CLASS)
        return sigla, (parent_records[0].id_thesaurus_sigle if parent_records else None)

    def set_LIST_REC_TEMP(self):
        # Get lingua - use the text directly from combobox (it should match what's in DB)
        lingua = str(self.comboBox_lingua.currentText())

        # data - Convert display name to actual table name
        table_name = self.get_table_name_from_display(str(self.comboBox_nome_tabella.currentText()))
        
        # Get hierarchy data if this is TMA material
        id_parent = None
        parent_sigla = None
        hierarchy_level = None
        order_layer = None

        if self.DATA_LIST and self.REC_CORR < len(self.DATA_LIST):
            # Get existing values from record
            current_record = self.DATA_LIST[self.REC_CORR]
            order_layer = getattr(current_record, 'order_layer', None)
            id_parent = getattr(current_record, 'id_parent', None)
            parent_sigla = getattr(current_record, 'parent_sigla', None)
            hierarchy_level = getattr(current_record, 'hierarchy_level', None)

            # Se nelle tendine c'è un altro genitore, la gerarchia cambia:
            # nuovo parent, suo id e livello come all'inserimento. Se è lo
            # stesso non si tocca niente (nemmeno un livello vecchio), così
            # sfogliare non segna il record come modificato.
            if is_tma_table(table_name):
                tipologia = str(self.comboBox_tipologia_sigla.currentText())
                scelto = self._tma_parent_from_combo(tipologia, table_name)
                if scelto and scelto[0] != parent_sigla:
                    parent_sigla, id_parent = scelto
                    hierarchy_level = TMA_HIERARCHY_LEVELS[tipologia]
        
        self.DATA_LIST_REC_TEMP = [
            table_name,  # 1 - Nome tabella
            str(self.comboBox_sigla.currentText()),  # 2 - sigla
            str(self.comboBox_sigla_estesa.currentText()),  # 3 - sigla estesa
            str(self.textEdit_descrizione_sigla.toPlainText()),  # 4 - descrizione
            str(self.comboBox_tipologia_sigla.currentText()),  # 5 - tipologia sigla
            str(lingua),  # 6 - lingua
            str(order_layer) if order_layer is not None else 'None',  # 7 - order_layer (integer)
            str(id_parent) if id_parent is not None else 'None',  # 8 - id_parent (integer)
            str(parent_sigla) if parent_sigla else 'None',  # 9 - parent_sigla (text)
            str(hierarchy_level) if hierarchy_level is not None else 'None'  # 10 - hierarchy_level (integer)
        ]

    def set_LIST_REC_CORR(self):
        self.DATA_LIST_REC_CORR = []
        for i in self.TABLE_FIELDS:
            value = getattr(self.DATA_LIST[self.REC_CORR], i, None)
            # Convert None to 'None' string (for pos_none_in_list compatibility)
            if value is None:
                value = 'None'
            self.DATA_LIST_REC_CORR.append(str(value))

    def setComboBoxEnable(self, f, v):
        """Set enabled state for widgets - uses getattr instead of eval for security"""
        for fn in f:
            widget_name = fn.replace('self.', '') if fn.startswith('self.') else fn
            widget = getattr(self, widget_name, None)
            if widget is not None:
                widget.setEnabled(v == "True" or v is True)

    def setComboBoxEditable(self, f, n):
        """Set editable state for widgets - uses getattr instead of eval for security"""
        for fn in f:
            widget_name = fn.replace('self.' , '') if fn.startswith('self.' ) else fn
            widget = getattr(self, widget_name, None)
            if widget is not None:
                widget.setEditable(bool(n))

    def rec_toupdate(self):
        rec_to_update = self.UTILITY.pos_none_in_list(self.DATA_LIST_REC_TEMP)
        return rec_to_update

    def records_equal_check(self):
        # If we're in new record mode, there's nothing to compare
        if self.BROWSE_STATUS == "n":
            return 0
            
        # If no data list, nothing to compare
        if not self.DATA_LIST:
            return 0
            
        self.set_LIST_REC_TEMP()
        self.set_LIST_REC_CORR()

        if records_equal(self.DATA_LIST_REC_CORR, self.DATA_LIST_REC_TEMP):
            return 0
        else:
            return 1

    def update_record(self):
        try:
            # Get current record data before update
            current_record = self.DATA_LIST[self.REC_CORR]
            old_sigla = current_record.sigla
            old_tipologia = current_record.tipologia_sigla
            old_lingua = current_record.lingua
            old_table = current_record.nome_tabella
            
            # Perform the update
            self.DB_MANAGER.update(self.MAPPER_TABLE_CLASS,
                                   self.ID_TABLE,
                                   [int(getattr(self.DATA_LIST[self.REC_CORR], self.ID_TABLE))],
                                   self.TABLE_FIELDS,
                                   self.rec_toupdate())
            
            # Check if this was a synchronized field that was updated
            new_sigla = str(self.comboBox_sigla.currentText())
            new_sigla_estesa = str(self.comboBox_sigla_estesa.currentText())
            new_descrizione = str(self.textEdit_descrizione_sigla.toPlainText())
            new_tipologia = str(self.comboBox_tipologia_sigla.currentText())
            new_lingua = str(self.comboBox_lingua.currentText())
            table_name = self.get_table_name_from_display(str(self.comboBox_nome_tabella.currentText()))
            
            if old_sigla != new_sigla and old_table == table_name and old_tipologia == new_tipologia:
                self._rename_translations(old_table, old_tipologia, old_lingua, old_sigla, new_sigla)

            # If the sigla_estesa changed, check if we need to synchronize
            if old_sigla == new_sigla and old_tipologia == new_tipologia and old_lingua == new_lingua and old_table == table_name:
                # Same field, just value update - synchronize
                self.synchronize_field_values(new_sigla, new_sigla_estesa, new_descrizione, new_tipologia, new_lingua, table_name)
            
            return 1
        except Exception as e:
            import traceback
            error_msg = str(e)
            error_traceback = traceback.format_exc()

            # Print to console for debugging
            print(f"[Thesaurus] Update error: {error_msg}")
            print(f"[Thesaurus] Traceback: {error_traceback}")

            save_file = os.path.join(self.HOME, "pyarchinit_Report_folder")
            if not os.path.exists(save_file):
                os.makedirs(save_file)
            file_ = os.path.join(save_file, 'error_encoding_data_recover.txt')
            with open(file_, "a", encoding='utf-8') as fh:
                fh.write(f"\n--- Error at {str(datetime.now())} ---\n")
                fh.write(f"Error: {error_msg}\n")
                fh.write(f"Traceback: {error_traceback}\n")
                fh.write(f"DATA_LIST_REC_TEMP: {self.DATA_LIST_REC_TEMP}\n")

            if self.L == 'it':
                QMessageBox.warning(self, "Messaggio",
                                    f"Errore durante l'aggiornamento: {error_msg}\n\nDettagli salvati in pyarchinit_Report_folder", QMessageBox.StandardButton.Ok)
            elif self.L == 'de':
                QMessageBox.warning(self, "Nachricht",
                                    f"Fehler beim Aktualisieren: {error_msg}\n\nDetails im pyarchinit_Report_Ordner gespeichert", QMessageBox.StandardButton.Ok)
            else:
                QMessageBox.warning(self, "Message",
                                    f"Error during update: {error_msg}\n\nDetails saved in pyarchinit_Report_folder", QMessageBox.StandardButton.Ok)
            return 0

    def testing(self, name_file, message):
        f = open(str(name_file), 'w')
        f.write(str(message))
        f.close()


# ## Class end
#
# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     ui = pyarchinit_US()
#     ui.show()
#     sys.exit(app.exec())
