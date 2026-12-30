# -*- coding: utf-8 -*-
"""Titles of the tabs and texts of the buttons of the US form, in 11 languages."""
from __future__ import annotations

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


BUTTONS = ("pushButton_load_media", "pushButton_sync_record",
           "pushButton_sync_all", "pushButton_gis_elevations",
           "pushButton_dem_elevations", "pushButton_hidden_data")

#: Text and tooltip of each of BUTTONS.
BUTTON_TEXTS = {
    'it': (
        ("Carica Media",
         "Carica le anteprime media per questo record"),
        ("Sincronizza Record",
         "Sincronizza i campi TM, RA e N per questo record"),
        ("Sincronizza Tutto DB",
         "Sincronizza TM, RA e N per tutti i record del sito"),
        ("Prendi dalle quote GIS",
         "Riempie quota min e max assoluta, se vuote, dai punti quota dell'unità"),
        ("Quote dal DEM…",
         "Riempie le quote vuote dei punti leggendo il valore da un DEM"),
        ("Ci sono altri dati: mostra", ""),
    ),
    'en': (
        ("Load Media",
         "Load media previews for this record"),
        ("Sync Record",
         "Synchronize TM, RA and N fields for this record"),
        ("Sync All DB",
         "Synchronize TM, RA and N for all records of the site"),
        ("Take from GIS elevations",
         "Fills the min and max absolute elevation, when empty, from the unit's elevation points"),
        ("Elevations from the DEM…",
         "Fills the empty elevations of the points with the value read from a DEM"),
        ("There is more data: show", ""),
    ),
    'de': (
        ("Medien laden",
         "Lädt Medien-Vorschau für diesen Datensatz"),
        ("Datensatz synchronisieren",
         "Synchronisiert TM, RA und N für diesen Datensatz"),
        ("Alle DB synchronisieren",
         "Synchronisiert TM, RA und N für alle Datensätze der Site"),
        ("Aus GIS-Höhen übernehmen",
         "Füllt die leeren absoluten Min- und Max-Höhen aus den Höhenpunkten der Einheit"),
        ("Höhen aus dem DGM…",
         "Füllt die leeren Höhen der Punkte mit dem Wert aus einem DGM"),
        ("Weitere Daten: anzeigen", ""),
    ),
    'es': (
        ("Cargar medios",
         "Carga las vistas previas de los medios de este registro"),
        ("Sincronizar registro",
         "Sincroniza los campos TM, RA y N de este registro"),
        ("Sincronizar toda la BD",
         "Sincroniza TM, RA y N de todos los registros del sitio"),
        ("Tomar de las cotas GIS",
         "Rellena las cotas absolutas mín. y máx., si están vacías, con los puntos de cota de la unidad"),
        ("Cotas desde el MDT…",
         "Rellena las cotas vacías de los puntos con el valor leído de un MDT"),
        ("Hay otros datos: mostrar", ""),
    ),
    'fr': (
        ("Charger les médias",
         "Charge les aperçus des médias de cette fiche"),
        ("Synchroniser la fiche",
         "Synchronise les champs TM, RA et N de cette fiche"),
        ("Synchroniser toute la BD",
         "Synchronise TM, RA et N de toutes les fiches du site"),
        ("Prendre des cotes SIG",
         "Remplit les cotes absolues min. et max., si elles sont vides, avec les points cotés de l'unité"),
        ("Cotes depuis le MNT…",
         "Remplit les cotes vides des points avec la valeur lue dans un MNT"),
        ("Autres données : afficher", ""),
    ),
    'ar': (
        ("تحميل الوسائط",
         "تحميل معاينات الوسائط لهذا السجل"),
        ("مزامنة السجل",
         "مزامنة حقول TM وRA وN لهذا السجل"),
        ("مزامنة قاعدة البيانات كلها",
         "مزامنة TM وRA وN لجميع سجلات الموقع"),
        ("أخذ من مناسيب GIS",
         "يملأ المنسوب المطلق الأدنى والأقصى، إن كانا فارغين، من نقاط مناسيب الوحدة"),
        ("مناسيب من نموذج الارتفاعات…",
         "يملأ المناسيب الفارغة للنقاط بالقيمة المقروءة من نموذج DEM"),
        ("توجد بيانات أخرى: إظهار", ""),
    ),
    'ca': (
        ("Carrega mèdia",
         "Carrega les previsualitzacions dels mèdia d'aquest registre"),
        ("Sincronitza el registre",
         "Sincronitza els camps TM, RA i N d'aquest registre"),
        ("Sincronitza tota la BD",
         "Sincronitza TM, RA i N de tots els registres del jaciment"),
        ("Agafa de les cotes SIG",
         "Omple les cotes absolutes mín. i màx., si són buides, amb els punts de cota de la unitat"),
        ("Cotes des del MDT…",
         "Omple les cotes buides dels punts amb el valor llegit d'un MDT"),
        ("Hi ha altres dades: mostra", ""),
    ),
    'ro': (
        ("Încarcă media",
         "Încarcă previzualizările media pentru această fișă"),
        ("Sincronizează fișa",
         "Sincronizează câmpurile TM, RA și N pentru această fișă"),
        ("Sincronizează toată BD",
         "Sincronizează TM, RA și N pentru toate fișele sitului"),
        ("Preia din cotele GIS",
         "Completează cotele absolute min. și max., dacă sunt goale, din punctele de cotă ale unității"),
        ("Cote din DEM…",
         "Completează cotele goale ale punctelor cu valoarea citită dintr-un DEM"),
        ("Există alte date: arată", ""),
    ),
    'pt': (
        ("Carregar média",
         "Carrega as pré-visualizações dos média deste registo"),
        ("Sincronizar registo",
         "Sincroniza os campos TM, RA e N deste registo"),
        ("Sincronizar toda a BD",
         "Sincroniza TM, RA e N de todos os registos do sítio"),
        ("Obter das cotas SIG",
         "Preenche as cotas absolutas mín. e máx., se vazias, com os pontos de cota da unidade"),
        ("Cotas a partir do MDT…",
         "Preenche as cotas vazias dos pontos com o valor lido de um MDT"),
        ("Há outros dados: mostrar", ""),
    ),
    'el': (
        ("Φόρτωση πολυμέσων",
         "Φορτώνει τις προεπισκοπήσεις πολυμέσων αυτής της εγγραφής"),
        ("Συγχρονισμός εγγραφής",
         "Συγχρονίζει τα πεδία TM, RA και N αυτής της εγγραφής"),
        ("Συγχρονισμός όλης της ΒΔ",
         "Συγχρονίζει τα TM, RA και N όλων των εγγραφών της θέσης"),
        ("Λήψη από υψόμετρα GIS",
         "Συμπληρώνει το ελάχιστο και μέγιστο απόλυτο υψόμετρο, αν είναι κενά, από τα υψομετρικά σημεία της μονάδας"),
        ("Υψόμετρα από το DEM…",
         "Συμπληρώνει τα κενά υψόμετρα των σημείων με την τιμή ενός DEM"),
        ("Υπάρχουν άλλα δεδομένα: εμφάνιση", ""),
    ),
    'pl': (
        ("Wczytaj media",
         "Wczytuje podgląd mediów tego rekordu"),
        ("Synchronizuj rekord",
         "Synchronizuje pola TM, RA i N tego rekordu"),
        ("Synchronizuj całą BD",
         "Synchronizuje TM, RA i N wszystkich rekordów stanowiska"),
        ("Pobierz z rzędnych GIS",
         "Wypełnia puste rzędne bezwzględne min. i maks. z punktów wysokościowych jednostki"),
        ("Rzędne z NMT…",
         "Wypełnia puste rzędne punktów wartością odczytaną z NMT"),
        ("Są inne dane: pokaż", ""),
    ),
}

#: What the elevations button answers.
ELEVATION_MESSAGES = {
    'it': {
        'done': "Punti quota: {n}. Min {low}, max {high} ({unit}).",
        'kept': "I campi già compilati non sono stati toccati.",
        'none': "Nessun punto quota nel GIS per questa unità.",
        'mixed': "I punti usano unità di misura diverse ({unit}): scrivi le quote a mano.",
        'error': "Impossibile leggere le quote GIS.",
    },
    'en': {
        'done': "Elevation points: {n}. Min {low}, max {high} ({unit}).",
        'kept': "Fields already filled were left as they are.",
        'none': "No elevation point on the GIS for this unit.",
        'mixed': "The points use different units of measure ({unit}): enter the elevations by hand.",
        'error': "The GIS elevations could not be read.",
    },
    'de': {
        'done': "Höhenpunkte: {n}. Min {low}, max {high} ({unit}).",
        'kept': "Bereits ausgefüllte Felder blieben unverändert.",
        'none': "Kein Höhenpunkt im GIS für diese Einheit.",
        'mixed': "Die Punkte haben verschiedene Maßeinheiten ({unit}): Höhen bitte von Hand eintragen.",
        'error': "Die GIS-Höhen konnten nicht gelesen werden.",
    },
    'es': {
        'done': "Puntos de cota: {n}. Mín. {low}, máx. {high} ({unit}).",
        'kept': "Los campos ya rellenados no se han modificado.",
        'none': "No hay puntos de cota en el GIS para esta unidad.",
        'mixed': "Los puntos usan unidades de medida distintas ({unit}): escriba las cotas a mano.",
        'error': "No se han podido leer las cotas GIS.",
    },
    'fr': {
        'done': "Points cotés : {n}. Min {low}, max {high} ({unit}).",
        'kept': "Les champs déjà remplis n'ont pas été modifiés.",
        'none': "Aucun point coté dans le SIG pour cette unité.",
        'mixed': "Les points utilisent des unités de mesure différentes ({unit}) : saisissez les cotes à la main.",
        'error': "Impossible de lire les cotes SIG.",
    },
    'ar': {
        'done': "نقاط المناسيب: {n}. الأدنى {low}، الأقصى {high} ({unit}).",
        'kept': "لم تتغير الحقول المملوءة مسبقاً.",
        'none': "لا توجد نقاط مناسيب في GIS لهذه الوحدة.",
        'mixed': "النقاط تستخدم وحدات قياس مختلفة ({unit}): أدخل المناسيب يدوياً.",
        'error': "تعذرت قراءة مناسيب GIS.",
    },
    'ca': {
        'done': "Punts de cota: {n}. Mín. {low}, màx. {high} ({unit}).",
        'kept': "Els camps ja omplerts no s'han modificat.",
        'none': "No hi ha cap punt de cota al SIG per a aquesta unitat.",
        'mixed': "Els punts fan servir unitats de mesura diferents ({unit}): escriviu les cotes a mà.",
        'error': "No s'han pogut llegir les cotes SIG.",
    },
    'ro': {
        'done': "Puncte de cotă: {n}. Min. {low}, max. {high} ({unit}).",
        'kept': "Câmpurile deja completate nu au fost modificate.",
        'none': "Niciun punct de cotă în GIS pentru această unitate.",
        'mixed': "Punctele folosesc unități de măsură diferite ({unit}): introduceți cotele manual.",
        'error': "Cotele GIS nu au putut fi citite.",
    },
    'pt': {
        'done': "Pontos de cota: {n}. Mín. {low}, máx. {high} ({unit}).",
        'kept': "Os campos já preenchidos não foram alterados.",
        'none': "Nenhum ponto de cota no SIG para esta unidade.",
        'mixed': "Os pontos usam unidades de medida diferentes ({unit}): escreva as cotas à mão.",
        'error': "Não foi possível ler as cotas SIG.",
    },
    'el': {
        'done': "Υψομετρικά σημεία: {n}. Ελάχ. {low}, μέγ. {high} ({unit}).",
        'kept': "Τα ήδη συμπληρωμένα πεδία δεν άλλαξαν.",
        'none': "Κανένα υψομετρικό σημείο στο GIS για αυτή τη μονάδα.",
        'mixed': "Τα σημεία έχουν διαφορετικές μονάδες μέτρησης ({unit}): γράψτε τα υψόμετρα με το χέρι.",
        'error': "Δεν ήταν δυνατή η ανάγνωση των υψομέτρων GIS.",
    },
    'pl': {
        'done': "Punkty wysokościowe: {n}. Min. {low}, maks. {high} ({unit}).",
        'kept': "Wypełnione już pola pozostały bez zmian.",
        'none': "Brak punktów wysokościowych w GIS dla tej jednostki.",
        'mixed': "Punkty mają różne jednostki miary ({unit}): wpisz rzędne ręcznie.",
        'error': "Nie udało się odczytać rzędnych GIS.",
    },
}


def translate_buttons(form, lang):
    for name, (text, tip) in zip(BUTTONS, BUTTON_TEXTS.get(lang, BUTTON_TEXTS['en'])):
        button = getattr(form, name, None)
        if button is not None:
            button.setText(text)
            button.setToolTip(tip)


def elevation_message(lang, key, **values):
    return ELEVATION_MESSAGES.get(lang, ELEVATION_MESSAGES['en'])[key].format(**values)
