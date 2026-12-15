#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script per aggiungere le traduzioni della scheda Fauna ai file .ts
"""

import os
import re
from pathlib import Path

PLUGIN_DIR = Path(__file__).parent.parent
I18N_DIR = PLUGIN_DIR / "i18n"

# Dizionario delle traduzioni per la scheda Fauna
# Chiave: stringa sorgente (italiano)
# Valore: dizionario con traduzioni per ogni lingua

FAUNA_TRANSLATIONS = {
    # === TAB NAMES ===
    "Dati Identificativi": {
        "en_US": "Identification Data",
        "de_DE": "Identifikationsdaten",
        "fr_FR": "Données d'identification",
        "es_ES": "Datos de Identificación",
        "ar_LB": "بيانات التعريف",
        "ca_ES": "Dades d'Identificació",
        "ro_RO": "Date de Identificare",
        "pt_PT": "Dados de Identificação",
        "el_GR": "Δεδομένα Ταυτοποίησης",
        "pl_PL": "Dane identyfikacyjne",
        "it_IT": "Dati Identificativi"
    },
    "Dati Archeozoologici": {
        "en_US": "Archaeozoological Data",
        "de_DE": "Archäozoologische Daten",
        "fr_FR": "Données archéozoologiques",
        "es_ES": "Datos Arqueozoológicos",
        "ar_LB": "البيانات الأثرية الحيوانية",
        "ca_ES": "Dades Arqueozoològiques",
        "ro_RO": "Date Arheozoologice",
        "pt_PT": "Dados Arqueozoológicos",
        "el_GR": "Αρχαιοζωολογικά Δεδομένα",
        "pl_PL": "Dane archeozoologiczne",
        "it_IT": "Dati Archeozoologici"
    },
    "Dati Tafonomici": {
        "en_US": "Taphonomic Data",
        "de_DE": "Taphonomische Daten",
        "fr_FR": "Données taphonomiques",
        "es_ES": "Datos Tafonómicos",
        "ar_LB": "البيانات التافونومية",
        "ca_ES": "Dades Tafonòmiques",
        "ro_RO": "Date Tafonomice",
        "pt_PT": "Dados Tafonómicos",
        "el_GR": "Ταφονομικά Δεδομένα",
        "pl_PL": "Dane tafonomiczne",
        "it_IT": "Dati Tafonomici"
    },
    "Dati Contestuali": {
        "en_US": "Contextual Data",
        "de_DE": "Kontextdaten",
        "fr_FR": "Données contextuelles",
        "es_ES": "Datos Contextuales",
        "ar_LB": "البيانات السياقية",
        "ca_ES": "Dades Contextuals",
        "ro_RO": "Date Contextuale",
        "pt_PT": "Dados Contextuais",
        "el_GR": "Συμφραζόμενα Δεδομένα",
        "pl_PL": "Dane kontekstowe",
        "it_IT": "Dati Contestuali"
    },
    "Statistiche": {
        "en_US": "Statistics",
        "de_DE": "Statistiken",
        "fr_FR": "Statistiques",
        "es_ES": "Estadísticas",
        "ar_LB": "إحصائيات",
        "ca_ES": "Estadístiques",
        "ro_RO": "Statistici",
        "pt_PT": "Estatísticas",
        "el_GR": "Στατιστικά",
        "pl_PL": "Statystyki",
        "it_IT": "Statistiche"
    },

    # === TOOLBAR ===
    "First record": {
        "en_US": "First record",
        "de_DE": "Erster Datensatz",
        "fr_FR": "Premier enregistrement",
        "es_ES": "Primer registro",
        "ar_LB": "السجل الأول",
        "ca_ES": "Primer registre",
        "ro_RO": "Prima înregistrare",
        "pt_PT": "Primeiro registo",
        "el_GR": "Πρώτη εγγραφή",
        "pl_PL": "Pierwszy rekord",
        "it_IT": "Primo record"
    },
    "Previous record": {
        "en_US": "Previous record",
        "de_DE": "Vorheriger Datensatz",
        "fr_FR": "Enregistrement précédent",
        "es_ES": "Registro anterior",
        "ar_LB": "السجل السابق",
        "ca_ES": "Registre anterior",
        "ro_RO": "Înregistrarea anterioară",
        "pt_PT": "Registo anterior",
        "el_GR": "Προηγούμενη εγγραφή",
        "pl_PL": "Poprzedni rekord",
        "it_IT": "Record precedente"
    },
    "Next record": {
        "en_US": "Next record",
        "de_DE": "Nächster Datensatz",
        "fr_FR": "Enregistrement suivant",
        "es_ES": "Siguiente registro",
        "ar_LB": "السجل التالي",
        "ca_ES": "Registre següent",
        "ro_RO": "Înregistrarea următoare",
        "pt_PT": "Registo seguinte",
        "el_GR": "Επόμενη εγγραφή",
        "pl_PL": "Następny rekord",
        "it_IT": "Record successivo"
    },
    "Last record": {
        "en_US": "Last record",
        "de_DE": "Letzter Datensatz",
        "fr_FR": "Dernier enregistrement",
        "es_ES": "Último registro",
        "ar_LB": "السجل الأخير",
        "ca_ES": "Últim registre",
        "ro_RO": "Ultima înregistrare",
        "pt_PT": "Último registo",
        "el_GR": "Τελευταία εγγραφή",
        "pl_PL": "Ostatni rekord",
        "it_IT": "Ultimo record"
    },
    "New record": {
        "en_US": "New record",
        "de_DE": "Neuer Datensatz",
        "fr_FR": "Nouvel enregistrement",
        "es_ES": "Nuevo registro",
        "ar_LB": "سجل جديد",
        "ca_ES": "Nou registre",
        "ro_RO": "Înregistrare nouă",
        "pt_PT": "Novo registo",
        "el_GR": "Νέα εγγραφή",
        "pl_PL": "Nowy rekord",
        "it_IT": "Nuovo record"
    },
    "Save": {
        "en_US": "Save",
        "de_DE": "Speichern",
        "fr_FR": "Enregistrer",
        "es_ES": "Guardar",
        "ar_LB": "حفظ",
        "ca_ES": "Desar",
        "ro_RO": "Salvare",
        "pt_PT": "Guardar",
        "el_GR": "Αποθήκευση",
        "pl_PL": "Zapisz",
        "it_IT": "Salva"
    },
    "Delete record": {
        "en_US": "Delete record",
        "de_DE": "Datensatz löschen",
        "fr_FR": "Supprimer l'enregistrement",
        "es_ES": "Eliminar registro",
        "ar_LB": "حذف السجل",
        "ca_ES": "Eliminar registre",
        "ro_RO": "Șterge înregistrarea",
        "pt_PT": "Eliminar registo",
        "el_GR": "Διαγραφή εγγραφής",
        "pl_PL": "Usuń rekord",
        "it_IT": "Elimina record"
    },
    "View all records": {
        "en_US": "View all records",
        "de_DE": "Alle Datensätze anzeigen",
        "fr_FR": "Voir tous les enregistrements",
        "es_ES": "Ver todos los registros",
        "ar_LB": "عرض جميع السجلات",
        "ca_ES": "Veure tots els registres",
        "ro_RO": "Vizualizare toate înregistrările",
        "pt_PT": "Ver todos os registos",
        "el_GR": "Προβολή όλων των εγγραφών",
        "pl_PL": "Pokaż wszystkie rekordy",
        "it_IT": "Visualizza tutti i record"
    },
    "New search": {
        "en_US": "New search",
        "de_DE": "Neue Suche",
        "fr_FR": "Nouvelle recherche",
        "es_ES": "Nueva búsqueda",
        "ar_LB": "بحث جديد",
        "ca_ES": "Nova cerca",
        "ro_RO": "Căutare nouă",
        "pt_PT": "Nova pesquisa",
        "el_GR": "Νέα αναζήτηση",
        "pl_PL": "Nowe wyszukiwanie",
        "it_IT": "Nuova ricerca"
    },
    "Execute search": {
        "en_US": "Execute search",
        "de_DE": "Suche ausführen",
        "fr_FR": "Exécuter la recherche",
        "es_ES": "Ejecutar búsqueda",
        "ar_LB": "تنفيذ البحث",
        "ca_ES": "Executar cerca",
        "ro_RO": "Execută căutarea",
        "pt_PT": "Executar pesquisa",
        "el_GR": "Εκτέλεση αναζήτησης",
        "pl_PL": "Wykonaj wyszukiwanie",
        "it_IT": "Esegui ricerca"
    },
    "Export PDF sheets": {
        "en_US": "Export PDF sheets",
        "de_DE": "PDF-Blätter exportieren",
        "fr_FR": "Exporter les fiches PDF",
        "es_ES": "Exportar fichas PDF",
        "ar_LB": "تصدير صفحات PDF",
        "ca_ES": "Exportar fitxes PDF",
        "ro_RO": "Exportă fișe PDF",
        "pt_PT": "Exportar fichas PDF",
        "el_GR": "Εξαγωγή δελτίων PDF",
        "pl_PL": "Eksportuj karty PDF",
        "it_IT": "Esporta schede PDF"
    },

    # === TAB IDENTIFICATIVI ===
    "Dati Identificativi (da US)": {
        "en_US": "Identification Data (from SU)",
        "de_DE": "Identifikationsdaten (von SE)",
        "fr_FR": "Données d'identification (de l'US)",
        "es_ES": "Datos de Identificación (de UE)",
        "ar_LB": "بيانات التعريف (من الوحدة الطبقية)",
        "ca_ES": "Dades d'Identificació (de la UE)",
        "ro_RO": "Date de Identificare (de la US)",
        "pt_PT": "Dados de Identificação (de US)",
        "el_GR": "Δεδομένα Ταυτοποίησης (από ΣΜ)",
        "pl_PL": "Dane identyfikacyjne (z JS)",
        "it_IT": "Dati Identificativi (da US)"
    },
    "Seleziona US": {
        "en_US": "Select SU",
        "de_DE": "SE auswählen",
        "fr_FR": "Sélectionner US",
        "es_ES": "Seleccionar UE",
        "ar_LB": "اختر الوحدة الطبقية",
        "ca_ES": "Seleccionar UE",
        "ro_RO": "Selectează US",
        "pt_PT": "Selecionar US",
        "el_GR": "Επιλογή ΣΜ",
        "pl_PL": "Wybierz JS",
        "it_IT": "Seleziona US"
    },
    "Sito": {
        "en_US": "Site",
        "de_DE": "Fundstelle",
        "fr_FR": "Site",
        "es_ES": "Sitio",
        "ar_LB": "الموقع",
        "ca_ES": "Jaciment",
        "ro_RO": "Sit",
        "pt_PT": "Sítio",
        "el_GR": "Θέση",
        "pl_PL": "Stanowisko",
        "it_IT": "Sito"
    },
    "Area": {
        "en_US": "Area",
        "de_DE": "Bereich",
        "fr_FR": "Zone",
        "es_ES": "Área",
        "ar_LB": "المنطقة",
        "ca_ES": "Àrea",
        "ro_RO": "Zonă",
        "pt_PT": "Área",
        "el_GR": "Περιοχή",
        "pl_PL": "Obszar",
        "it_IT": "Area"
    },
    "Saggio": {
        "en_US": "Excavation test",
        "de_DE": "Sondage",
        "fr_FR": "Sondage",
        "es_ES": "Sondeo",
        "ar_LB": "حفرية تجريبية",
        "ca_ES": "Sondeig",
        "ro_RO": "Sondaj",
        "pt_PT": "Sondagem",
        "el_GR": "Δοκιμαστική τομή",
        "pl_PL": "Sondaż",
        "it_IT": "Saggio"
    },
    "Datazione US": {
        "en_US": "SU Dating",
        "de_DE": "SE Datierung",
        "fr_FR": "Datation US",
        "es_ES": "Datación UE",
        "ar_LB": "تأريخ الوحدة الطبقية",
        "ca_ES": "Datació UE",
        "ro_RO": "Datarea US",
        "pt_PT": "Datação US",
        "el_GR": "Χρονολόγηση ΣΜ",
        "pl_PL": "Datowanie JS",
        "it_IT": "Datazione US"
    },
    "Dati Deposizionali": {
        "en_US": "Depositional Data",
        "de_DE": "Ablagerungsdaten",
        "fr_FR": "Données de dépôt",
        "es_ES": "Datos Deposicionales",
        "ar_LB": "بيانات الترسيب",
        "ca_ES": "Dades Deposicionals",
        "ro_RO": "Date Depoziționale",
        "pt_PT": "Dados Deposicionais",
        "el_GR": "Δεδομένα Απόθεσης",
        "pl_PL": "Dane depozycyjne",
        "it_IT": "Dati Deposizionali"
    },
    "Responsabile": {
        "en_US": "Responsible",
        "de_DE": "Verantwortlich",
        "fr_FR": "Responsable",
        "es_ES": "Responsable",
        "ar_LB": "المسؤول",
        "ca_ES": "Responsable",
        "ro_RO": "Responsabil",
        "pt_PT": "Responsável",
        "el_GR": "Υπεύθυνος",
        "pl_PL": "Odpowiedzialny",
        "it_IT": "Responsabile"
    },
    "Data Compilazione": {
        "en_US": "Compilation Date",
        "de_DE": "Erstellungsdatum",
        "fr_FR": "Date de compilation",
        "es_ES": "Fecha de Compilación",
        "ar_LB": "تاريخ الإعداد",
        "ca_ES": "Data de Compilació",
        "ro_RO": "Data Completării",
        "pt_PT": "Data de Compilação",
        "el_GR": "Ημερομηνία Σύνταξης",
        "pl_PL": "Data wypełnienia",
        "it_IT": "Data Compilazione"
    },
    "Doc. Fotografica": {
        "en_US": "Photo Documentation",
        "de_DE": "Fotodokumentation",
        "fr_FR": "Doc. Photographique",
        "es_ES": "Doc. Fotográfica",
        "ar_LB": "التوثيق الفوتوغرافي",
        "ca_ES": "Doc. Fotogràfica",
        "ro_RO": "Doc. Fotografică",
        "pt_PT": "Doc. Fotográfica",
        "el_GR": "Φωτ. Τεκμηρίωση",
        "pl_PL": "Dokumentacja fotograficzna",
        "it_IT": "Doc. Fotografica"
    },
    "Metodologia Recupero": {
        "en_US": "Recovery Methodology",
        "de_DE": "Bergungsmethode",
        "fr_FR": "Méthodologie de récupération",
        "es_ES": "Metodología de Recuperación",
        "ar_LB": "منهجية الاسترداد",
        "ca_ES": "Metodologia de Recuperació",
        "ro_RO": "Metodologia de Recuperare",
        "pt_PT": "Metodologia de Recuperação",
        "el_GR": "Μεθοδολογία Ανάκτησης",
        "pl_PL": "Metodyka pozyskania",
        "it_IT": "Metodologia Recupero"
    },
    "Contesto": {
        "en_US": "Context",
        "de_DE": "Kontext",
        "fr_FR": "Contexte",
        "es_ES": "Contexto",
        "ar_LB": "السياق",
        "ca_ES": "Context",
        "ro_RO": "Context",
        "pt_PT": "Contexto",
        "el_GR": "Πλαίσιο",
        "pl_PL": "Kontekst",
        "it_IT": "Contesto"
    },
    "Descrizione Contesto": {
        "en_US": "Context Description",
        "de_DE": "Kontextbeschreibung",
        "fr_FR": "Description du contexte",
        "es_ES": "Descripción del Contexto",
        "ar_LB": "وصف السياق",
        "ca_ES": "Descripció del Context",
        "ro_RO": "Descrierea Contextului",
        "pt_PT": "Descrição do Contexto",
        "el_GR": "Περιγραφή Πλαισίου",
        "pl_PL": "Opis kontekstu",
        "it_IT": "Descrizione Contesto"
    },

    # === TAB ARCHEOZOOLOGICI ===
    "Connessione Anatomica": {
        "en_US": "Anatomical Connection",
        "de_DE": "Anatomische Verbindung",
        "fr_FR": "Connexion anatomique",
        "es_ES": "Conexión Anatómica",
        "ar_LB": "الاتصال التشريحي",
        "ca_ES": "Connexió Anatòmica",
        "ro_RO": "Conexiune Anatomică",
        "pt_PT": "Conexão Anatómica",
        "el_GR": "Ανατομική Σύνδεση",
        "pl_PL": "Połączenie anatomiczne",
        "it_IT": "Connessione Anatomica"
    },
    "Tipologia Accumulo": {
        "en_US": "Accumulation Type",
        "de_DE": "Akkumulationstyp",
        "fr_FR": "Type d'accumulation",
        "es_ES": "Tipo de Acumulación",
        "ar_LB": "نوع التراكم",
        "ca_ES": "Tipus d'Acumulació",
        "ro_RO": "Tipologia Acumulării",
        "pt_PT": "Tipologia de Acumulação",
        "el_GR": "Τύπος Συσσώρευσης",
        "pl_PL": "Typ nagromadzenia",
        "it_IT": "Tipologia Accumulo"
    },
    "Deposizione": {
        "en_US": "Deposition",
        "de_DE": "Ablagerung",
        "fr_FR": "Dépôt",
        "es_ES": "Deposición",
        "ar_LB": "الترسيب",
        "ca_ES": "Deposició",
        "ro_RO": "Depunere",
        "pt_PT": "Deposição",
        "el_GR": "Απόθεση",
        "pl_PL": "Depozycja",
        "it_IT": "Deposizione"
    },
    "Numero Stimato Resti": {
        "en_US": "Estimated Number of Remains",
        "de_DE": "Geschätzte Anzahl der Überreste",
        "fr_FR": "Nombre estimé de restes",
        "es_ES": "Número Estimado de Restos",
        "ar_LB": "العدد التقديري للبقايا",
        "ca_ES": "Nombre Estimat de Restes",
        "ro_RO": "Număr Estimat de Resturi",
        "pt_PT": "Número Estimado de Restos",
        "el_GR": "Εκτιμώμενος Αριθμός Καταλοίπων",
        "pl_PL": "Szacunkowa liczba szczątków",
        "it_IT": "Numero Stimato Resti"
    },
    "Specie e Parti Scheletriche (PSI)": {
        "en_US": "Species and Skeletal Parts (SPI)",
        "de_DE": "Arten und Skelettelemente (SKI)",
        "fr_FR": "Espèces et parties squelettiques (IPS)",
        "es_ES": "Especies y Partes Esqueléticas (IPE)",
        "ar_LB": "الأنواع والأجزاء الهيكلية",
        "ca_ES": "Espècies i Parts Esquelètiques (IPE)",
        "ro_RO": "Specii și Părți Scheletice (PSI)",
        "pt_PT": "Espécies e Partes Esqueléticas (PSI)",
        "el_GR": "Είδη και Σκελετικά Μέρη (PSI)",
        "pl_PL": "Gatunki i części szkieletu (PSI)",
        "it_IT": "Specie e Parti Scheletriche (PSI)"
    },
    "Aggiungi Riga": {
        "en_US": "Add Row",
        "de_DE": "Zeile hinzufügen",
        "fr_FR": "Ajouter une ligne",
        "es_ES": "Añadir Fila",
        "ar_LB": "إضافة صف",
        "ca_ES": "Afegir Fila",
        "ro_RO": "Adaugă Rând",
        "pt_PT": "Adicionar Linha",
        "el_GR": "Προσθήκη Γραμμής",
        "pl_PL": "Dodaj wiersz",
        "it_IT": "Aggiungi Riga"
    },
    "Rimuovi Riga": {
        "en_US": "Remove Row",
        "de_DE": "Zeile entfernen",
        "fr_FR": "Supprimer la ligne",
        "es_ES": "Eliminar Fila",
        "ar_LB": "إزالة صف",
        "ca_ES": "Eliminar Fila",
        "ro_RO": "Elimină Rând",
        "pt_PT": "Remover Linha",
        "el_GR": "Αφαίρεση Γραμμής",
        "pl_PL": "Usuń wiersz",
        "it_IT": "Rimuovi Riga"
    },
    "Specie": {
        "en_US": "Species",
        "de_DE": "Art",
        "fr_FR": "Espèce",
        "es_ES": "Especie",
        "ar_LB": "النوع",
        "ca_ES": "Espècie",
        "ro_RO": "Specie",
        "pt_PT": "Espécie",
        "el_GR": "Είδος",
        "pl_PL": "Gatunek",
        "it_IT": "Specie"
    },
    "PSI (Parti Scheletriche)": {
        "en_US": "SPI (Skeletal Parts)",
        "de_DE": "SKI (Skelettelemente)",
        "fr_FR": "IPS (Parties squelettiques)",
        "es_ES": "IPE (Partes Esqueléticas)",
        "ar_LB": "الأجزاء الهيكلية",
        "ca_ES": "IPE (Parts Esquelètiques)",
        "ro_RO": "PSI (Părți Scheletice)",
        "pt_PT": "PSI (Partes Esqueléticas)",
        "el_GR": "PSI (Σκελετικά Μέρη)",
        "pl_PL": "PSI (części szkieletu)",
        "it_IT": "PSI (Parti Scheletriche)"
    },
    "Misure Ossa": {
        "en_US": "Bone Measurements",
        "de_DE": "Knochenmaße",
        "fr_FR": "Mesures osseuses",
        "es_ES": "Medidas de Huesos",
        "ar_LB": "قياسات العظام",
        "ca_ES": "Mesures d'Ossos",
        "ro_RO": "Măsurători Oase",
        "pt_PT": "Medidas Ósseas",
        "el_GR": "Μετρήσεις Οστών",
        "pl_PL": "Pomiary kości",
        "it_IT": "Misure Ossa"
    },
    "Elemento Anatomico": {
        "en_US": "Anatomical Element",
        "de_DE": "Anatomisches Element",
        "fr_FR": "Élément anatomique",
        "es_ES": "Elemento Anatómico",
        "ar_LB": "العنصر التشريحي",
        "ca_ES": "Element Anatòmic",
        "ro_RO": "Element Anatomic",
        "pt_PT": "Elemento Anatómico",
        "el_GR": "Ανατομικό Στοιχείο",
        "pl_PL": "Element anatomiczny",
        "it_IT": "Elemento Anatomico"
    },

    # === TAB TAFONOMICI ===
    "Stato Frammentazione": {
        "en_US": "Fragmentation State",
        "de_DE": "Fragmentierungszustand",
        "fr_FR": "État de fragmentation",
        "es_ES": "Estado de Fragmentación",
        "ar_LB": "حالة التجزئة",
        "ca_ES": "Estat de Fragmentació",
        "ro_RO": "Starea de Fragmentare",
        "pt_PT": "Estado de Fragmentação",
        "el_GR": "Κατάσταση Θραυσματοποίησης",
        "pl_PL": "Stan fragmentacji",
        "it_IT": "Stato Frammentazione"
    },
    "Tracce Combustione": {
        "en_US": "Combustion Traces",
        "de_DE": "Verbrennungsspuren",
        "fr_FR": "Traces de combustion",
        "es_ES": "Trazas de Combustión",
        "ar_LB": "آثار الاحتراق",
        "ca_ES": "Traces de Combustió",
        "ro_RO": "Urme de Combustie",
        "pt_PT": "Vestígios de Combustão",
        "el_GR": "Ίχνη Καύσης",
        "pl_PL": "Ślady spalenia",
        "it_IT": "Tracce Combustione"
    },
    "Combustione Altri Materiali US": {
        "en_US": "Combustion Other SU Materials",
        "de_DE": "Verbrennung anderer SE-Materialien",
        "fr_FR": "Combustion autres matériaux US",
        "es_ES": "Combustión Otros Materiales UE",
        "ar_LB": "احتراق مواد أخرى في الوحدة الطبقية",
        "ca_ES": "Combustió Altres Materials UE",
        "ro_RO": "Combustie Alte Materiale US",
        "pt_PT": "Combustão Outros Materiais US",
        "el_GR": "Καύση Λοιπών Υλικών ΣΜ",
        "pl_PL": "Spalenie innych materiałów JS",
        "it_IT": "Combustione Altri Materiali US"
    },
    "Tipo Combustione": {
        "en_US": "Combustion Type",
        "de_DE": "Verbrennungstyp",
        "fr_FR": "Type de combustion",
        "es_ES": "Tipo de Combustión",
        "ar_LB": "نوع الاحتراق",
        "ca_ES": "Tipus de Combustió",
        "ro_RO": "Tip de Combustie",
        "pt_PT": "Tipo de Combustão",
        "el_GR": "Τύπος Καύσης",
        "pl_PL": "Typ spalenia",
        "it_IT": "Tipo Combustione"
    },
    "Segni Tafonomici": {
        "en_US": "Taphonomic Signs",
        "de_DE": "Taphonomische Zeichen",
        "fr_FR": "Signes taphonomiques",
        "es_ES": "Signos Tafonómicos",
        "ar_LB": "علامات تافونومية",
        "ca_ES": "Signes Tafonòmics",
        "ro_RO": "Semne Tafonomice",
        "pt_PT": "Sinais Tafonómicos",
        "el_GR": "Ταφονομικά Σημάδια",
        "pl_PL": "Ślady tafonomiczne",
        "it_IT": "Segni Tafonomici"
    },
    "Caratterizzazione": {
        "en_US": "Characterization",
        "de_DE": "Charakterisierung",
        "fr_FR": "Caractérisation",
        "es_ES": "Caracterización",
        "ar_LB": "التوصيف",
        "ca_ES": "Caracterització",
        "ro_RO": "Caracterizare",
        "pt_PT": "Caracterização",
        "el_GR": "Χαρακτηρισμός",
        "pl_PL": "Charakterystyka",
        "it_IT": "Caratterizzazione"
    },
    "Stato Conservazione": {
        "en_US": "Conservation State",
        "de_DE": "Erhaltungszustand",
        "fr_FR": "État de conservation",
        "es_ES": "Estado de Conservación",
        "ar_LB": "حالة الحفظ",
        "ca_ES": "Estat de Conservació",
        "ro_RO": "Stare de Conservare",
        "pt_PT": "Estado de Conservação",
        "el_GR": "Κατάσταση Διατήρησης",
        "pl_PL": "Stan zachowania",
        "it_IT": "Stato Conservazione"
    },
    "Alterazioni Morfologiche": {
        "en_US": "Morphological Alterations",
        "de_DE": "Morphologische Veränderungen",
        "fr_FR": "Altérations morphologiques",
        "es_ES": "Alteraciones Morfológicas",
        "ar_LB": "التغيرات المورفولوجية",
        "ca_ES": "Alteracions Morfològiques",
        "ro_RO": "Alterări Morfologice",
        "pt_PT": "Alterações Morfológicas",
        "el_GR": "Μορφολογικές Αλλοιώσεις",
        "pl_PL": "Zmiany morfologiczne",
        "it_IT": "Alterazioni Morfologiche"
    },

    # === TAB CONTESTUALI ===
    "Note Terreno Giacitura": {
        "en_US": "Terrain and Position Notes",
        "de_DE": "Gelände- und Lagehinweise",
        "fr_FR": "Notes terrain et position",
        "es_ES": "Notas Terreno y Posición",
        "ar_LB": "ملاحظات التضاريس والموقع",
        "ca_ES": "Notes Terreny i Posició",
        "ro_RO": "Note Teren și Poziție",
        "pt_PT": "Notas Terreno e Posição",
        "el_GR": "Σημειώσεις Εδάφους και Θέσης",
        "pl_PL": "Uwagi o gruncie i położeniu",
        "it_IT": "Note Terreno Giacitura"
    },
    "Campionature Effettuate": {
        "en_US": "Samples Taken",
        "de_DE": "Durchgeführte Probennahmen",
        "fr_FR": "Échantillonnages effectués",
        "es_ES": "Muestreos Realizados",
        "ar_LB": "العينات المأخوذة",
        "ca_ES": "Mostrejos Realitzats",
        "ro_RO": "Eșantionări Efectuate",
        "pt_PT": "Amostragens Realizadas",
        "el_GR": "Δειγματοληψίες",
        "pl_PL": "Pobrane próbki",
        "it_IT": "Campionature Effettuate"
    },
    "Affidabilità Stratigrafica": {
        "en_US": "Stratigraphic Reliability",
        "de_DE": "Stratigraphische Zuverlässigkeit",
        "fr_FR": "Fiabilité stratigraphique",
        "es_ES": "Fiabilidad Estratigráfica",
        "ar_LB": "الموثوقية الطبقية",
        "ca_ES": "Fiabilitat Estratigràfica",
        "ro_RO": "Fiabilitate Stratigrafică",
        "pt_PT": "Fiabilidade Estratigráfica",
        "el_GR": "Στρωματογραφική Αξιοπιστία",
        "pl_PL": "Wiarygodność stratygraficzna",
        "it_IT": "Affidabilità Stratigrafica"
    },
    "Classi Reperti Associazione": {
        "en_US": "Associated Finds Classes",
        "de_DE": "Zugehörige Fundklassen",
        "fr_FR": "Classes de mobilier associé",
        "es_ES": "Clases de Hallazgos Asociados",
        "ar_LB": "فئات اللقى المرتبطة",
        "ca_ES": "Classes de Troballes Associades",
        "ro_RO": "Clase de Descoperiri Asociate",
        "pt_PT": "Classes de Achados Associados",
        "el_GR": "Κατηγορίες Συσχετιζόμενων Ευρημάτων",
        "pl_PL": "Klasy zabytków w asocjacji",
        "it_IT": "Classi Reperti Associazione"
    },
    "Osservazioni": {
        "en_US": "Observations",
        "de_DE": "Beobachtungen",
        "fr_FR": "Observations",
        "es_ES": "Observaciones",
        "ar_LB": "ملاحظات",
        "ca_ES": "Observacions",
        "ro_RO": "Observații",
        "pt_PT": "Observações",
        "el_GR": "Παρατηρήσεις",
        "pl_PL": "Obserwacje",
        "it_IT": "Osservazioni"
    },
    "Interpretazione": {
        "en_US": "Interpretation",
        "de_DE": "Interpretation",
        "fr_FR": "Interprétation",
        "es_ES": "Interpretación",
        "ar_LB": "التفسير",
        "ca_ES": "Interpretació",
        "ro_RO": "Interpretare",
        "pt_PT": "Interpretação",
        "el_GR": "Ερμηνεία",
        "pl_PL": "Interpretacja",
        "it_IT": "Interpretazione"
    },
}

# Lingue target (escludendo italiano che è la sorgente)
TARGET_LANGUAGES = ["en_US", "de_DE", "fr_FR", "es_ES", "ar_LB", "ca_ES", "it_IT", "ro_RO", "pt_PT", "el_GR", "pl_PL"]


def escape_xml(text):
    """Escape special XML characters."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;").replace("'", "&apos;")


def update_ts_file(lang_code):
    """Update a single .ts file with Fauna translations."""
    ts_file = I18N_DIR / f"pyarchinit_plugin_{lang_code}.ts"

    if not ts_file.exists():
        print(f"File non trovato: {ts_file}")
        return 0

    print(f"\nAggiornamento {ts_file.name}...")

    with open(ts_file, 'r', encoding='utf-8') as f:
        content = f.read()

    updated_count = 0

    for source_text, translations in FAUNA_TRANSLATIONS.items():
        if lang_code not in translations:
            continue

        translation = translations[lang_code]

        # Pattern to find unfinished translations for this source
        # Match: <source>SOURCE_TEXT</source>\n        <translation type="unfinished">ANYTHING</translation>
        pattern = (
            r'(<source>' + re.escape(source_text) + r'</source>\s*'
            r'<translation type="unfinished")>[^<]*(</translation>)'
        )

        replacement = r'\1>' + escape_xml(translation) + r'\2'

        new_content, count = re.subn(pattern, replacement, content)
        if count > 0:
            content = new_content
            updated_count += count

        # Also handle empty translations without type="unfinished"
        pattern2 = (
            r'(<source>' + re.escape(source_text) + r'</source>\s*'
            r'<translation)>(</translation>)'
        )
        replacement2 = r'\1>' + escape_xml(translation) + r'\2'

        new_content, count2 = re.subn(pattern2, replacement2, content)
        if count2 > 0:
            content = new_content
            updated_count += count2

    # Write updated content
    with open(ts_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"  Aggiornate {updated_count} traduzioni")
    return updated_count


def main():
    print("=" * 60)
    print("Aggiornamento traduzioni scheda Fauna")
    print("=" * 60)

    total_updated = 0

    for lang in TARGET_LANGUAGES:
        count = update_ts_file(lang)
        total_updated += count

    print("\n" + "=" * 60)
    print(f"Totale traduzioni aggiornate: {total_updated}")
    print("=" * 60)

    print("\nOra esegui 'lrelease' per compilare i file .qm:")
    print("  cd i18n && lrelease *.ts")


if __name__ == "__main__":
    main()
