# -*- coding: utf-8 -*-
"""Texts of the global «Image search» window (``tabs/Image_search.py``) in
the eleven languages of pyArchInit (it, en, de, es, fr, ar, ca, ro, pt, el,
pl) — 15 December 2026.

The window was Italian in every language: no catalogue had its context, and
the code read the entity type from the visible text of the combo box
(«Materiali» → 'REPERTO'), so a translation would have broken the search.
The entity types are now codes — the values the forms and the Media Manager
write in ``media_to_entity_table.entity_type`` — kept in the items' data;
what the user reads comes from here.

The stratigraphic-unit code of each language comes from
:data:`modules.utility.pyarchinit_i18n_stratigraphic.UNIT_TYPE_ABBREV`
(US, SU, SE, UE, ΣΜ, JS…) through the ``{unit}`` placeholder.
"""
from __future__ import annotations

LANGS = ("it", "en", "de", "es", "fr", "ar", "ca", "ro", "pt", "el", "pl")
FALLBACK = "en"

#: Codes of the entity-type combo box, in the order of its items. 'ALL' is
#: «every type» (search without an entity filter); the others are the values
#: of ``media_to_entity_table.entity_type``.
ENTITY_CODES = ("ALL", "US", "CERAMICA", "REPERTO", "TOMBA", "STRUTTURA", "UT")

# Same values as UNIT_TYPE_ABBREV (kept here too so that this module stays
# importable without the plugin package; a test checks they agree).
_UNIT = {
    "it": "US", "en": "SU", "de": "SE", "fr": "US", "es": "UE", "ar": "SU",
    "ca": "UE", "ro": "US", "pt": "UE", "el": "\u03a3\u039c", "pl": "JS",
}

_ENTITIES = {
    "ALL": {
        "it": "-- Tutti --", "en": "-- All --", "de": "-- Alle --", "es": "-- Todos --",
        "fr": "-- Tous --", "ar": "-- الكل --", "ca": "-- Tots --", "ro": "-- Toate --",
        "pt": "-- Todos --", "el": "-- Όλα --", "pl": "-- Wszystkie --"},
    "US": {lang: "{unit}" for lang in LANGS},
    "CERAMICA": {
        "it": "Pottery", "en": "Pottery", "de": "Keramik", "es": "Cerámica", "fr": "Céramique",
        "ar": "الفخار", "ca": "Ceràmica", "ro": "Ceramică", "pt": "Cerâmica", "el": "Κεραμική",
        "pl": "Ceramika"},
    "REPERTO": {
        "it": "Materiali", "en": "Artefacts", "de": "Funde", "es": "Materiales", "fr": "Matériaux",
        "ar": "المواد", "ca": "Materials", "ro": "Materiale", "pt": "Materiais", "el": "Ευρήματα",
        "pl": "Zabytki"},
    "TOMBA": {
        "it": "Tomba", "en": "Grave", "de": "Grab", "es": "Tumba", "fr": "Tombe",
        "ar": "القبر", "ca": "Tomba", "ro": "Mormânt", "pt": "Sepultura", "el": "Τάφος",
        "pl": "Grób"},
    "STRUTTURA": {
        "it": "Struttura", "en": "Structure", "de": "Struktur", "es": "Estructura", "fr": "Structure",
        "ar": "الهيكل", "ca": "Estructura", "ro": "Structură", "pt": "Estrutura", "el": "Κατασκευή",
        "pl": "Struktura"},
    "UT": {lang: "UT" for lang in LANGS},
}

_T = {
    "window_title": {
        "it": "pyArchInit - Ricerca Immagini", "en": "pyArchInit - Image Search",
        "de": "pyArchInit - Bildersuche", "es": "pyArchInit - Búsqueda de imágenes",
        "fr": "pyArchInit - Recherche d'images", "ar": "pyArchInit - البحث عن الصور",
        "ca": "pyArchInit - Cerca d'imatges", "ro": "pyArchInit - Căutare imagini",
        "pt": "pyArchInit - Pesquisa de imagens", "el": "pyArchInit - Αναζήτηση εικόνων",
        "pl": "pyArchInit - Wyszukiwanie obrazów"},
    "filters": {
        "it": "Filtri di ricerca", "en": "Search filters", "de": "Suchfilter",
        "es": "Filtros de búsqueda", "fr": "Filtres de recherche", "ar": "مرشحات البحث",
        "ca": "Filtres de cerca", "ro": "Filtre de căutare", "pt": "Filtros de pesquisa",
        "el": "Φίλτρα αναζήτησης", "pl": "Filtry wyszukiwania"},
    "search_text": {
        "it": "Cerca testo:", "en": "Search text:", "de": "Text suchen:", "es": "Buscar texto:",
        "fr": "Texte à chercher :", "ar": "البحث عن نص:", "ca": "Cerca text:", "ro": "Caută text:",
        "pt": "Pesquisar texto:", "el": "Αναζήτηση κειμένου:", "pl": "Szukaj tekstu:"},
    "search_text_hint": {
        "it": "Nome file o descrizione...", "en": "File name or description...",
        "de": "Dateiname oder Beschreibung...", "es": "Nombre de archivo o descripción...",
        "fr": "Nom de fichier ou description...", "ar": "اسم الملف أو الوصف...",
        "ca": "Nom de fitxer o descripció...", "ro": "Nume de fișier sau descriere...",
        "pt": "Nome do ficheiro ou descrição...", "el": "Όνομα αρχείου ή περιγραφή...",
        "pl": "Nazwa pliku lub opis..."},
    "entity_type": {
        "it": "Tipo entità:", "en": "Entity type:", "de": "Entitätstyp:", "es": "Tipo de entidad:",
        "fr": "Type d'entité :", "ar": "نوع الكيان:", "ca": "Tipus d'entitat:",
        "ro": "Tip de entitate:", "pt": "Tipo de entidade:", "el": "Τύπος οντότητας:",
        "pl": "Typ obiektu:"},
    "untagged_only": {
        "it": "Solo non taggate", "en": "Untagged only", "de": "Nur ohne Tags",
        "es": "Solo sin etiquetar", "fr": "Non étiquetées uniquement", "ar": "غير الموسومة فقط",
        "ca": "Només sense etiquetar", "ro": "Doar neetichetate", "pt": "Apenas sem etiqueta",
        "el": "Μόνο χωρίς ετικέτα", "pl": "Tylko bez tagów"},
    "partial": {
        "it": "Ricerca parziale", "en": "Partial match", "de": "Teilsuche",
        "es": "Búsqueda parcial", "fr": "Recherche partielle", "ar": "بحث جزئي",
        "ca": "Cerca parcial", "ro": "Căutare parțială", "pt": "Pesquisa parcial",
        "el": "Μερική αναζήτηση", "pl": "Wyszukiwanie częściowe"},
    "site": {
        "it": "Sito:", "en": "Site:", "de": "Fundort:", "es": "Sitio:", "fr": "Site :",
        "ar": "الموقع:", "ca": "Jaciment:", "ro": "Sit:", "pt": "Sítio:", "el": "Θέση:",
        "pl": "Stanowisko:"},
    "area": {
        "it": "Area:", "en": "Area:", "de": "Areal:", "es": "Área:", "fr": "Zone :",
        "ar": "المنطقة:", "ca": "Àrea:", "ro": "Zonă:", "pt": "Área:", "el": "Περιοχή:",
        "pl": "Obszar:"},
    "unit": {lang: "{unit}:" for lang in LANGS},
    "inventory": {
        "it": "Nr. Inventario:", "en": "Inventory no.:", "de": "Inventar-Nr.:",
        "es": "N.º de inventario:", "fr": "N° d'inventaire :", "ar": "رقم الجرد:",
        "ca": "Núm. d'inventari:", "ro": "Nr. inventar:", "pt": "N.º de inventário:",
        "el": "Αρ. απογραφής:", "pl": "Nr inwentarza:"},
    "inventory_hint": {
        "it": "Numero inventario...", "en": "Inventory number...", "de": "Inventarnummer...",
        "es": "Número de inventario...", "fr": "Numéro d'inventaire...", "ar": "رقم الجرد...",
        "ca": "Número d'inventari...", "ro": "Număr de inventar...",
        "pt": "Número de inventário...", "el": "Αριθμός απογραφής...",
        "pl": "Numer inwentarza..."},
    "search": {
        "it": "Cerca", "en": "Search", "de": "Suchen", "es": "Buscar", "fr": "Rechercher",
        "ar": "بحث", "ca": "Cerca", "ro": "Caută", "pt": "Pesquisar", "el": "Αναζήτηση",
        "pl": "Szukaj"},
    "clear": {
        "it": "Pulisci filtri", "en": "Clear filters", "de": "Filter zurücksetzen",
        "es": "Limpiar filtros", "fr": "Effacer les filtres", "ar": "مسح المرشحات",
        "ca": "Neteja els filtres", "ro": "Golește filtrele", "pt": "Limpar filtros",
        "el": "Καθαρισμός φίλτρων", "pl": "Wyczyść filtry"},
    "results": {
        "it": "Risultati", "en": "Results", "de": "Ergebnisse", "es": "Resultados",
        "fr": "Résultats", "ar": "النتائج", "ca": "Resultats", "ro": "Rezultate",
        "pt": "Resultados", "el": "Αποτελέσματα", "pl": "Wyniki"},
    "details": {
        "it": "Dettagli immagine selezionata", "en": "Selected image details",
        "de": "Details des ausgewählten Bildes", "es": "Detalles de la imagen seleccionada",
        "fr": "Détails de l'image sélectionnée", "ar": "تفاصيل الصورة المحددة",
        "ca": "Detalls de la imatge seleccionada", "ro": "Detaliile imaginii selectate",
        "pt": "Detalhes da imagem selecionada", "el": "Λεπτομέρειες επιλεγμένης εικόνας",
        "pl": "Szczegóły zaznaczonego obrazu"},
    "preview": {
        "it": "Anteprima", "en": "Preview", "de": "Vorschau", "es": "Vista previa",
        "fr": "Aperçu", "ar": "معاينة", "ca": "Previsualització", "ro": "Previzualizare",
        "pt": "Pré-visualização", "el": "Προεπισκόπηση", "pl": "Podgląd"},
    "preview_missing": {
        "it": "Anteprima\nnon disponibile", "en": "Preview\nnot available",
        "de": "Vorschau\nnicht verfügbar", "es": "Vista previa\nno disponible",
        "fr": "Aperçu\nnon disponible", "ar": "المعاينة\nغير متاحة",
        "ca": "Previsualització\nno disponible", "ro": "Previzualizare\nindisponibilă",
        "pt": "Pré-visualização\nindisponível", "el": "Προεπισκόπηση\nμη διαθέσιμη",
        "pl": "Podgląd\nniedostępny"},
    "file_name": {
        "it": "Nome file:", "en": "File name:", "de": "Dateiname:", "es": "Nombre del archivo:",
        "fr": "Nom du fichier :", "ar": "اسم الملف:", "ca": "Nom del fitxer:",
        "ro": "Nume fișier:", "pt": "Nome do ficheiro:", "el": "Όνομα αρχείου:",
        "pl": "Nazwa pliku:"},
    "linked_entity": {
        "it": "Entità associata:", "en": "Linked entity:", "de": "Verknüpfte Entität:",
        "es": "Entidad asociada:", "fr": "Entité liée :", "ar": "الكيان المرتبط:",
        "ca": "Entitat associada:", "ro": "Entitate asociată:", "pt": "Entidade associada:",
        "el": "Συνδεδεμένη οντότητα:", "pl": "Powiązany obiekt:"},
    "area_unit": {
        "it": "Area/{unit}:", "en": "Area/{unit}:", "de": "Areal/{unit}:", "es": "Área/{unit}:",
        "fr": "Zone/{unit} :", "ar": "المنطقة/{unit}:", "ca": "Àrea/{unit}:",
        "ro": "Zonă/{unit}:", "pt": "Área/{unit}:", "el": "Περιοχή/{unit}:",
        "pl": "Obszar/{unit}:"},
    "goto_record": {
        "it": "Vai al record", "en": "Go to record", "de": "Zum Datensatz",
        "es": "Ir a la ficha", "fr": "Aller à la fiche", "ar": "الانتقال إلى السجل",
        "ca": "Vés a la fitxa", "ro": "Deschide fișa", "pt": "Ir para a ficha",
        "el": "Μετάβαση στο δελτίο", "pl": "Przejdź do rekordu"},
    "open_image": {
        "it": "Apri immagine", "en": "Open image", "de": "Bild öffnen", "es": "Abrir imagen",
        "fr": "Ouvrir l'image", "ar": "فتح الصورة", "ca": "Obre la imatge",
        "ro": "Deschide imaginea", "pt": "Abrir imagem", "el": "Άνοιγμα εικόνας",
        "pl": "Otwórz obraz"},
    "open_media_manager": {
        "it": "Apri in Media Manager", "en": "Open in Media Manager",
        "de": "Im Media Manager öffnen", "es": "Abrir en el Media Manager",
        "fr": "Ouvrir dans le Media Manager", "ar": "فتح في Media Manager",
        "ca": "Obre al Media Manager", "ro": "Deschide în Media Manager",
        "pt": "Abrir no Media Manager", "el": "Άνοιγμα στο Media Manager",
        "pl": "Otwórz w Media Managerze"},
    "export_image": {
        "it": "Esporta immagine", "en": "Export image", "de": "Bild exportieren",
        "es": "Exportar imagen", "fr": "Exporter l'image", "ar": "تصدير الصورة",
        "ca": "Exporta la imatge", "ro": "Exportă imaginea", "pt": "Exportar imagem",
        "el": "Εξαγωγή εικόνας", "pl": "Eksportuj obraz"},
    "close": {
        "it": "Chiudi", "en": "Close", "de": "Schließen", "es": "Cerrar", "fr": "Fermer",
        "ar": "إغلاق", "ca": "Tanca", "ro": "Închide", "pt": "Fechar", "el": "Κλείσιμο",
        "pl": "Zamknij"},
    "various_entities": {
        "it": "Varie entità", "en": "Various entities", "de": "Verschiedene Entitäten",
        "es": "Varias entidades", "fr": "Entités diverses", "ar": "كيانات متعددة",
        "ca": "Diverses entitats", "ro": "Entități diverse", "pt": "Várias entidades",
        "el": "Διάφορες οντότητες", "pl": "Różne obiekty"},
    "untagged": {
        "it": "Non taggata", "en": "Untagged", "de": "Ohne Tags", "es": "Sin etiquetar",
        "fr": "Non étiquetée", "ar": "غير موسومة", "ca": "Sense etiquetar",
        "ro": "Neetichetată", "pt": "Sem etiqueta", "el": "Χωρίς ετικέτα", "pl": "Bez tagów"},
    # --- message boxes -------------------------------------------------------
    "title_error": {
        "it": "Errore", "en": "Error", "de": "Fehler", "es": "Error", "fr": "Erreur",
        "ar": "خطأ", "ca": "Error", "ro": "Eroare", "pt": "Erro", "el": "Σφάλμα", "pl": "Błąd"},
    "title_warning": {
        "it": "Attenzione", "en": "Warning", "de": "Achtung", "es": "Atención",
        "fr": "Attention", "ar": "تنبيه", "ca": "Atenció", "ro": "Atenție", "pt": "Atenção",
        "el": "Προσοχή", "pl": "Uwaga"},
    "title_info": {
        "it": "Info", "en": "Information", "de": "Information", "es": "Información",
        "fr": "Information", "ar": "معلومات", "ca": "Informació", "ro": "Informații",
        "pt": "Informação", "el": "Πληροφορία", "pl": "Informacja"},
    "title_success": {
        "it": "Successo", "en": "Done", "de": "Erledigt", "es": "Hecho", "fr": "Terminé",
        "ar": "تم", "ca": "Fet", "ro": "Gata", "pt": "Concluído", "el": "Ολοκληρώθηκε",
        "pl": "Gotowe"},
    "db_connect_failed": {
        "it": "Connessione al database fallita:\n{error}",
        "en": "Database connection failed:\n{error}",
        "de": "Verbindung zur Datenbank fehlgeschlagen:\n{error}",
        "es": "Error al conectar con la base de datos:\n{error}",
        "fr": "Échec de la connexion à la base de données :\n{error}",
        "ar": "فشل الاتصال بقاعدة البيانات:\n{error}",
        "ca": "No s'ha pogut connectar a la base de dades:\n{error}",
        "ro": "Conectarea la baza de date a eșuat:\n{error}",
        "pt": "A ligação à base de dados falhou:\n{error}",
        "el": "Η σύνδεση με τη βάση δεδομένων απέτυχε:\n{error}",
        "pl": "Nie udało się połączyć z bazą danych:\n{error}"},
    "db_not_connected": {
        "it": "Database non connesso.\nVerificare la connessione al database.",
        "en": "No database connection.\nCheck the database connection.",
        "de": "Keine Datenbankverbindung.\nBitte die Datenbankverbindung prüfen.",
        "es": "Base de datos no conectada.\nCompruebe la conexión a la base de datos.",
        "fr": "Base de données non connectée.\nVérifiez la connexion à la base de données.",
        "ar": "قاعدة البيانات غير متصلة.\nتحقق من الاتصال بقاعدة البيانات.",
        "ca": "Base de dades no connectada.\nComproveu la connexió a la base de dades.",
        "ro": "Baza de date nu este conectată.\nVerificați conexiunea la baza de date.",
        "pt": "Base de dados não ligada.\nVerifique a ligação à base de dados.",
        "el": "Δεν υπάρχει σύνδεση με τη βάση δεδομένων.\nΕλέγξτε τη σύνδεση με τη βάση δεδομένων.",
        "pl": "Brak połączenia z bazą danych.\nSprawdź połączenie z bazą danych."},
    "search_failed": {
        "it": "Errore durante la ricerca:\n{error}\n\n{trace}",
        "en": "Error during the search:\n{error}\n\n{trace}",
        "de": "Fehler bei der Suche:\n{error}\n\n{trace}",
        "es": "Error durante la búsqueda:\n{error}\n\n{trace}",
        "fr": "Erreur pendant la recherche :\n{error}\n\n{trace}",
        "ar": "خطأ أثناء البحث:\n{error}\n\n{trace}",
        "ca": "Error durant la cerca:\n{error}\n\n{trace}",
        "ro": "Eroare în timpul căutării:\n{error}\n\n{trace}",
        "pt": "Erro durante a pesquisa:\n{error}\n\n{trace}",
        "el": "Σφάλμα κατά την αναζήτηση:\n{error}\n\n{trace}",
        "pl": "Błąd podczas wyszukiwania:\n{error}\n\n{trace}"},
    "select_image_first": {
        "it": "Seleziona un'immagine prima", "en": "Select an image first",
        "de": "Bitte zuerst ein Bild auswählen", "es": "Seleccione primero una imagen",
        "fr": "Sélectionnez d'abord une image", "ar": "اختر صورة أولاً",
        "ca": "Seleccioneu primer una imatge", "ro": "Selectați mai întâi o imagine",
        "pt": "Selecione primeiro uma imagem", "el": "Επιλέξτε πρώτα μια εικόνα",
        "pl": "Najpierw zaznacz obraz"},
    "not_linked": {
        "it": "L'immagine non è associata a nessun record.\nUsa il Media Manager per taggarla.",
        "en": "The image is not linked to any record.\nUse the Media Manager to tag it.",
        "de": "Das Bild ist mit keinem Datensatz verknüpft.\nTaggen Sie es im Media Manager.",
        "es": "La imagen no está asociada a ningún registro.\nUse el Media Manager para etiquetarla.",
        "fr": "L'image n'est liée à aucune fiche.\nUtilisez le Media Manager pour l'étiqueter.",
        "ar": "الصورة غير مرتبطة بأي سجل.\nاستخدم Media Manager لوسمها.",
        "ca": "La imatge no està associada a cap registre.\nFeu servir el Media Manager per etiquetar-la.",
        "ro": "Imaginea nu este asociată niciunei înregistrări.\nFolosiți Media Manager pentru a o eticheta.",
        "pt": "A imagem não está associada a nenhum registo.\nUse o Media Manager para a etiquetar.",
        "el": "Η εικόνα δεν συνδέεται με καμία εγγραφή.\nΔώστε της ετικέτα από το Media Manager.",
        "pl": "Obraz nie jest powiązany z żadnym rekordem.\nOtaguj go w Media Managerze."},
    "choose_entity_type": {
        "it": "Per aprire il record scegli il tipo di entità e ripeti la ricerca.",
        "en": "To open the record, choose the entity type and search again.",
        "de": "Um den Datensatz zu öffnen, den Entitätstyp wählen und erneut suchen.",
        "es": "Para abrir el registro, elija el tipo de entidad y repita la búsqueda.",
        "fr": "Pour ouvrir la fiche, choisissez le type d'entité et relancez la recherche.",
        "ar": "لفتح السجل، اختر نوع الكيان وأعد البحث.",
        "ca": "Per obrir el registre, trieu el tipus d'entitat i torneu a cercar.",
        "ro": "Pentru a deschide înregistrarea, alegeți tipul de entitate și repetați căutarea.",
        "pt": "Para abrir o registo, escolha o tipo de entidade e repita a pesquisa.",
        "el": "Για να ανοίξετε την εγγραφή, επιλέξτε τύπο οντότητας και επαναλάβετε την αναζήτηση.",
        "pl": "Aby otworzyć rekord, wybierz typ obiektu i wyszukaj ponownie."},
    "unknown_entity": {
        "it": "Tipo entità non riconosciuto: {entity}", "en": "Unknown entity type: {entity}",
        "de": "Unbekannter Entitätstyp: {entity}", "es": "Tipo de entidad desconocido: {entity}",
        "fr": "Type d'entité inconnu : {entity}", "ar": "نوع كيان غير معروف: {entity}",
        "ca": "Tipus d'entitat desconegut: {entity}", "ro": "Tip de entitate necunoscut: {entity}",
        "pt": "Tipo de entidade desconhecido: {entity}",
        "el": "Άγνωστος τύπος οντότητας: {entity}", "pl": "Nieznany typ obiektu: {entity}"},
    "open_form_failed": {
        "it": "Impossibile aprire la scheda:\n{error}", "en": "Cannot open the form:\n{error}",
        "de": "Das Formular kann nicht geöffnet werden:\n{error}",
        "es": "No se puede abrir la ficha:\n{error}",
        "fr": "Impossible d'ouvrir la fiche :\n{error}", "ar": "تعذّر فتح البطاقة:\n{error}",
        "ca": "No es pot obrir la fitxa:\n{error}", "ro": "Fișa nu poate fi deschisă:\n{error}",
        "pt": "Não é possível abrir a ficha:\n{error}",
        "el": "Δεν είναι δυνατό να ανοίξει το δελτίο:\n{error}",
        "pl": "Nie można otworzyć karty:\n{error}"},
    "opened_from_search": {
        "it": "Aperto da Ricerca Immagini", "en": "Opened from Image Search",
        "de": "Aus der Bildersuche geöffnet", "es": "Abierto desde Búsqueda de imágenes",
        "fr": "Ouvert depuis la Recherche d'images", "ar": "فُتح من البحث عن الصور",
        "ca": "Obert des de Cerca d'imatges", "ro": "Deschis din Căutare imagini",
        "pt": "Aberto a partir da Pesquisa de imagens", "el": "Άνοιξε από την Αναζήτηση εικόνων",
        "pl": "Otwarto z Wyszukiwania obrazów"},
    "unit_not_found": {
        "it": "{unit} {us} non trovata nel sito {sito}",
        "en": "{unit} {us} not found in site {sito}",
        "de": "{unit} {us} im Fundort {sito} nicht gefunden",
        "es": "{unit} {us} no encontrada en el sitio {sito}",
        "fr": "{unit} {us} introuvable dans le site {sito}",
        "ar": "لم يتم العثور على {unit} {us} في الموقع {sito}",
        "ca": "{unit} {us} no trobada al jaciment {sito}",
        "ro": "{unit} {us} nu a fost găsită în situl {sito}",
        "pt": "{unit} {us} não encontrada no sítio {sito}",
        "el": "Η {unit} {us} δεν βρέθηκε στη θέση {sito}",
        "pl": "Nie znaleziono {unit} {us} na stanowisku {sito}"},
    "pottery_not_found": {
        "it": "Ceramica {id} non trovata nel sito {sito}",
        "en": "Pottery {id} not found in site {sito}",
        "de": "Keramik {id} im Fundort {sito} nicht gefunden",
        "es": "Cerámica {id} no encontrada en el sitio {sito}",
        "fr": "Céramique {id} introuvable dans le site {sito}",
        "ar": "لم يتم العثور على الفخار {id} في الموقع {sito}",
        "ca": "Ceràmica {id} no trobada al jaciment {sito}",
        "ro": "Ceramica {id} nu a fost găsită în situl {sito}",
        "pt": "Cerâmica {id} não encontrada no sítio {sito}",
        "el": "Η κεραμική {id} δεν βρέθηκε στη θέση {sito}",
        "pl": "Nie znaleziono ceramiki {id} na stanowisku {sito}"},
    "find_not_found": {
        "it": "Reperto {inv} non trovato nel sito {sito}",
        "en": "Artefact {inv} not found in site {sito}",
        "de": "Fund {inv} im Fundort {sito} nicht gefunden",
        "es": "Hallazgo {inv} no encontrado en el sitio {sito}",
        "fr": "Objet {inv} introuvable dans le site {sito}",
        "ar": "لم يتم العثور على اللقية {inv} في الموقع {sito}",
        "ca": "Troballa {inv} no trobada al jaciment {sito}",
        "ro": "Artefactul {inv} nu a fost găsit în situl {sito}",
        "pt": "Artefacto {inv} não encontrado no sítio {sito}",
        "el": "Το εύρημα {inv} δεν βρέθηκε στη θέση {sito}",
        "pl": "Nie znaleziono zabytku {inv} na stanowisku {sito}"},
    "grave_not_found": {
        "it": "Tomba {nr} non trovata nel sito {sito}",
        "en": "Grave {nr} not found in site {sito}",
        "de": "Grab {nr} im Fundort {sito} nicht gefunden",
        "es": "Tumba {nr} no encontrada en el sitio {sito}",
        "fr": "Tombe {nr} introuvable dans le site {sito}",
        "ar": "لم يتم العثور على القبر {nr} في الموقع {sito}",
        "ca": "Tomba {nr} no trobada al jaciment {sito}",
        "ro": "Mormântul {nr} nu a fost găsit în situl {sito}",
        "pt": "Sepultura {nr} não encontrada no sítio {sito}",
        "el": "Ο τάφος {nr} δεν βρέθηκε στη θέση {sito}",
        "pl": "Nie znaleziono grobu {nr} na stanowisku {sito}"},
    "structure_not_found": {
        "it": "Struttura {sigla} {nr} non trovata nel sito {sito}",
        "en": "Structure {sigla} {nr} not found in site {sito}",
        "de": "Struktur {sigla} {nr} im Fundort {sito} nicht gefunden",
        "es": "Estructura {sigla} {nr} no encontrada en el sitio {sito}",
        "fr": "Structure {sigla} {nr} introuvable dans le site {sito}",
        "ar": "لم يتم العثور على الهيكل {sigla} {nr} في الموقع {sito}",
        "ca": "Estructura {sigla} {nr} no trobada al jaciment {sito}",
        "ro": "Structura {sigla} {nr} nu a fost găsită în situl {sito}",
        "pt": "Estrutura {sigla} {nr} não encontrada no sítio {sito}",
        "el": "Η κατασκευή {sigla} {nr} δεν βρέθηκε στη θέση {sito}",
        "pl": "Nie znaleziono struktury {sigla} {nr} na stanowisku {sito}"},
    "ut_not_found": {
        "it": "UT {nr} non trovata nel progetto {progetto}",
        "en": "UT {nr} not found in project {progetto}",
        "de": "UT {nr} im Projekt {progetto} nicht gefunden",
        "es": "UT {nr} no encontrada en el proyecto {progetto}",
        "fr": "UT {nr} introuvable dans le projet {progetto}",
        "ar": "لم يتم العثور على UT {nr} في المشروع {progetto}",
        "ca": "UT {nr} no trobada al projecte {progetto}",
        "ro": "UT {nr} nu a fost găsită în proiectul {progetto}",
        "pt": "UT {nr} não encontrada no projeto {progetto}",
        "el": "Η UT {nr} δεν βρέθηκε στο έργο {progetto}",
        "pl": "Nie znaleziono UT {nr} w projekcie {progetto}"},
    "file_not_found": {
        "it": "File non trovato:\n{path}", "en": "File not found:\n{path}",
        "de": "Datei nicht gefunden:\n{path}", "es": "Archivo no encontrado:\n{path}",
        "fr": "Fichier introuvable :\n{path}", "ar": "الملف غير موجود:\n{path}",
        "ca": "No s'ha trobat el fitxer:\n{path}", "ro": "Fișierul nu a fost găsit:\n{path}",
        "pt": "Ficheiro não encontrado:\n{path}", "el": "Το αρχείο δεν βρέθηκε:\n{path}",
        "pl": "Nie znaleziono pliku:\n{path}"},
    "source_not_found": {
        "it": "File sorgente non trovato", "en": "Source file not found",
        "de": "Quelldatei nicht gefunden", "es": "Archivo de origen no encontrado",
        "fr": "Fichier source introuvable", "ar": "الملف المصدر غير موجود",
        "ca": "No s'ha trobat el fitxer d'origen", "ro": "Fișierul sursă nu a fost găsit",
        "pt": "Ficheiro de origem não encontrado", "el": "Το αρχείο προέλευσης δεν βρέθηκε",
        "pl": "Nie znaleziono pliku źródłowego"},
    "all_files": {
        "it": "Tutti i file (*.*)", "en": "All files (*.*)", "de": "Alle Dateien (*.*)",
        "es": "Todos los archivos (*.*)", "fr": "Tous les fichiers (*.*)",
        "ar": "كل الملفات (*.*)", "ca": "Tots els fitxers (*.*)", "ro": "Toate fișierele (*.*)",
        "pt": "Todos os ficheiros (*.*)", "el": "Όλα τα αρχεία (*.*)",
        "pl": "Wszystkie pliki (*.*)"},
    "export_done": {
        "it": "Immagine esportata con successo:\n{path}", "en": "Image exported:\n{path}",
        "de": "Bild exportiert:\n{path}", "es": "Imagen exportada:\n{path}",
        "fr": "Image exportée :\n{path}", "ar": "تم تصدير الصورة:\n{path}",
        "ca": "Imatge exportada:\n{path}", "ro": "Imagine exportată:\n{path}",
        "pt": "Imagem exportada:\n{path}", "el": "Η εικόνα εξήχθη:\n{path}",
        "pl": "Wyeksportowano obraz:\n{path}"},
    "export_failed": {
        "it": "Errore durante l'esportazione:\n{error}", "en": "Error during the export:\n{error}",
        "de": "Fehler beim Export:\n{error}", "es": "Error durante la exportación:\n{error}",
        "fr": "Erreur pendant l'exportation :\n{error}", "ar": "خطأ أثناء التصدير:\n{error}",
        "ca": "Error durant l'exportació:\n{error}", "ro": "Eroare la export:\n{error}",
        "pt": "Erro durante a exportação:\n{error}", "el": "Σφάλμα κατά την εξαγωγή:\n{error}",
        "pl": "Błąd podczas eksportu:\n{error}"},
    "media_manager_failed": {
        "it": "Impossibile aprire Media Manager:\n{error}",
        "en": "Cannot open the Media Manager:\n{error}",
        "de": "Der Media Manager kann nicht geöffnet werden:\n{error}",
        "es": "No se puede abrir el Media Manager:\n{error}",
        "fr": "Impossible d'ouvrir le Media Manager :\n{error}",
        "ar": "تعذّر فتح Media Manager:\n{error}",
        "ca": "No es pot obrir el Media Manager:\n{error}",
        "ro": "Media Manager nu poate fi deschis:\n{error}",
        "pt": "Não é possível abrir o Media Manager:\n{error}",
        "el": "Δεν είναι δυνατό να ανοίξει το Media Manager:\n{error}",
        "pl": "Nie można otworzyć Media Managera:\n{error}"},
}

# Result counts, by plural category (see :func:`plural_category`).
_COUNTS = {
    "found": {
        "it": {"one": "{n} immagine trovata", "other": "{n} immagini trovate"},
        "en": {"one": "{n} image found", "other": "{n} images found"},
        "de": {"one": "{n} Bild gefunden", "other": "{n} Bilder gefunden"},
        "es": {"one": "{n} imagen encontrada", "other": "{n} imágenes encontradas"},
        "fr": {"one": "{n} image trouvée", "other": "{n} images trouvées"},
        "ar": {"zero": "لم يتم العثور على أي صورة",
               "one": "تم العثور على صورة واحدة",
               "two": "تم العثور على صورتين",
               "few": "تم العثور على {n} صور",
               "many": "تم العثور على {n} صورة",
               "other": "تم العثور على {n} صورة"},
        "ca": {"one": "{n} imatge trobada", "other": "{n} imatges trobades"},
        "ro": {"one": "{n} imagine găsită", "few": "{n} imagini găsite",
               "other": "{n} de imagini găsite"},
        "pt": {"one": "{n} imagem encontrada", "other": "{n} imagens encontradas"},
        "el": {"one": "Βρέθηκε {n} εικόνα", "other": "Βρέθηκαν {n} εικόνες"},
        "pl": {"one": "Znaleziono {n} obraz", "few": "Znaleziono {n} obrazy",
               "many": "Znaleziono {n} obrazów"},
    },
    "found_untagged": {
        "it": {"one": "{n} immagine non taggata trovata",
               "other": "{n} immagini non taggate trovate"},
        "en": {"one": "{n} untagged image found", "other": "{n} untagged images found"},
        "de": {"one": "{n} Bild ohne Tags gefunden", "other": "{n} Bilder ohne Tags gefunden"},
        "es": {"one": "{n} imagen sin etiquetar encontrada",
               "other": "{n} imágenes sin etiquetar encontradas"},
        "fr": {"one": "{n} image non étiquetée trouvée",
               "other": "{n} images non étiquetées trouvées"},
        "ar": {"zero": "لم يتم العثور على أي صورة غير موسومة",
               "one": "تم العثور على صورة واحدة غير موسومة",
               "two": "تم العثور على صورتين غير موسومتين",
               "few": "تم العثور على {n} صور غير موسومة",
               "many": "تم العثور على {n} صورة غير موسومة",
               "other": "تم العثور على {n} صورة غير موسومة"},
        "ca": {"one": "{n} imatge sense etiquetar trobada",
               "other": "{n} imatges sense etiquetar trobades"},
        "ro": {"one": "{n} imagine neetichetată găsită", "few": "{n} imagini neetichetate găsite",
               "other": "{n} de imagini neetichetate găsite"},
        "pt": {"one": "{n} imagem sem etiqueta encontrada",
               "other": "{n} imagens sem etiqueta encontradas"},
        "el": {"one": "Βρέθηκε {n} εικόνα χωρίς ετικέτα",
               "other": "Βρέθηκαν {n} εικόνες χωρίς ετικέτα"},
        "pl": {"one": "Znaleziono {n} obraz bez tagów", "few": "Znaleziono {n} obrazy bez tagów",
               "many": "Znaleziono {n} obrazów bez tagów"},
    },
}


def lang_code(value=None) -> str:
    """One of :data:`LANGS` from a locale ('el_GR', 'pt', …); English otherwise.

    Without ``value`` the QGIS locale is read (read only).
    """
    if value is None:
        try:
            from qgis.core import QgsSettings
            value = QgsSettings().value("locale/userLocale", "it", type=str)
        except Exception:  # noqa: BLE001 - no QGIS: Italian, as the settings default
            value = "it"
    code = str(value or "")[:2].lower()
    return code if code in LANGS else FALLBACK


def unit_code(lang) -> str:
    """The stratigraphic-unit code of *lang* (US, SU, SE, UE, ΣΜ, JS)."""
    return _UNIT.get(lang, _UNIT[FALLBACK])


def t(lang, key, **kw) -> str:
    """The text *key* in *lang* (English when the language is unknown)."""
    entry = _T[key]
    text = entry.get(lang) or entry[FALLBACK]
    kw.setdefault("unit", unit_code(lang))
    return text.format(**kw)


def entity_name(lang, code) -> str:
    """What the user reads for an entity-type code ('REPERTO' → «Zabytki»…).

    An unknown code is shown as it is.
    """
    entry = _ENTITIES.get(code)
    if entry is None:
        return "" if code is None else str(code)
    return (entry.get(lang) or entry[FALLBACK]).format(unit=unit_code(lang))


def plural_category(lang, n) -> str:
    """CLDR plural category of the integer *n* in *lang*."""
    n = abs(int(n))
    if lang == "fr":
        return "one" if n in (0, 1) else "other"
    if lang == "ro":
        if n == 1:
            return "one"
        if n == 0 or 1 <= n % 100 <= 19:
            return "few"
        return "other"
    if lang == "pl":
        if n == 1:
            return "one"
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return "few"
        return "many"
    if lang == "ar":
        if n == 0:
            return "zero"
        if n == 1:
            return "one"
        if n == 2:
            return "two"
        if 3 <= n % 100 <= 10:
            return "few"
        if 11 <= n % 100 <= 99:
            return "many"
        return "other"
    return "one" if n == 1 else "other"


def count_text(lang, key, n) -> str:
    """«3 immagini trovate», «Znaleziono 5 obrazów»… (*key*: 'found' or 'found_untagged')."""
    forms = _COUNTS[key].get(lang) or _COUNTS[key][FALLBACK]
    if lang not in _COUNTS[key]:
        lang = FALLBACK
    return forms[plural_category(lang, n)].format(n=n)
