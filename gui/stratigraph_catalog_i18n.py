"""The words of the Catalogue window, in pyArchInit's eleven languages. Same
rules as ``stratigraph_i18n``: ``t(key, **values)``, English when a language or
a key is missing."""
from __future__ import annotations

from .stratigraph_i18n import LANGS, lang  # noqa: F401 — LANGS for the tests


def t(key: str, **values) -> str:
    entry = TEXTS.get(key) or {}
    text = entry.get(lang()) or entry.get("en") or key
    return text.format(**values) if values else text


def _same(text: str) -> dict:
    return {code: text for code in LANGS}


TEXTS = {
    "title": {
        "it": "Catalogo StratiGraph", "en": "StratiGraph Catalogue", "de": "StratiGraph-Katalog",
        "es": "Catálogo StratiGraph", "fr": "Catalogue StratiGraph", "ar": "فهرس StratiGraph",
        "ca": "Catàleg StratiGraph", "ro": "Catalogul StratiGraph", "pt": "Catálogo StratiGraph",
        "el": "Κατάλογος StratiGraph", "pl": "Katalog StratiGraph"},
    "button": {
        "it": "Cerca nel Catalogo…", "en": "Search the Catalogue…", "de": "Im Katalog suchen…",
        "es": "Buscar en el Catálogo…", "fr": "Chercher dans le Catalogue…", "ar": "البحث في الفهرس…",
        "ca": "Cerca al Catàleg…", "ro": "Caută în Catalog…", "pt": "Pesquisar no Catálogo…",
        "el": "Αναζήτηση στον Κατάλογο…", "pl": "Szukaj w Katalogu…"},
    "button_tip": {
        "it": "Gli studi pubblicati sul nodo: cerca, guarda i gemelli digitali, scarica o importa un em.json",
        "en": "The studies published on the node: search, look at the digital twins, download or import an em.json",
        "de": "Die auf dem Knoten veröffentlichten Studien: suchen, digitale Zwillinge ansehen, ein em.json herunterladen oder importieren",
        "es": "Los estudios publicados en el nodo: buscar, ver los gemelos digitales, descargar o importar un em.json",
        "fr": "Les études publiées sur le nœud : chercher, voir les jumeaux numériques, télécharger ou importer un em.json",
        "ar": "الدراسات المنشورة على العقدة: ابحث، اطّلع على التوائم الرقمية، نزّل أو استورد em.json",
        "ca": "Els estudis publicats al node: cerca, mira els bessons digitals, descarrega o importa un em.json",
        "ro": "Studiile publicate pe nod: caută, vezi gemenii digitali, descarcă sau importă un em.json",
        "pt": "Os estudos publicados no nó: pesquisar, ver os gémeos digitais, descarregar ou importar um em.json",
        "el": "Οι μελέτες που δημοσιεύτηκαν στον κόμβο: αναζήτηση, ψηφιακά δίδυμα, λήψη ή εισαγωγή em.json",
        "pl": "Badania opublikowane w węźle: wyszukaj, zobacz cyfrowe bliźniaki, pobierz lub zaimportuj em.json"},
    "f_node": {
        "it": "Nodo", "en": "Node", "de": "Knoten", "es": "Nodo", "fr": "Nœud", "ar": "العقدة",
        "ca": "Node", "ro": "Nod", "pt": "Nó", "el": "Κόμβος", "pl": "Węzeł"},
    "f_query": {
        "it": "Testo", "en": "Text", "de": "Text", "es": "Texto", "fr": "Texte", "ar": "النص",
        "ca": "Text", "ro": "Text", "pt": "Texto", "el": "Κείμενο", "pl": "Tekst"},
    "f_query_tip": {
        "it": "Titoli, autori e luoghi", "en": "Titles, authors and places", "de": "Titel, Autoren und Orte",
        "es": "Títulos, autores y lugares", "fr": "Titres, auteurs et lieux", "ar": "العناوين والمؤلفون والأماكن",
        "ca": "Títols, autors i llocs", "ro": "Titluri, autori și locuri", "pt": "Títulos, autores e lugares",
        "el": "Τίτλοι, δημιουργοί και τόποι", "pl": "Tytuły, autorzy i miejsca"},
    "f_license": {
        "it": "Licenza", "en": "Licence", "de": "Lizenz", "es": "Licencia", "fr": "Licence", "ar": "الترخيص",
        "ca": "Llicència", "ro": "Licență", "pt": "Licença", "el": "Άδεια", "pl": "Licencja"},
    "f_kind": {
        "it": "Tipo", "en": "Kind", "de": "Art", "es": "Tipo", "fr": "Type", "ar": "النوع",
        "ca": "Tipus", "ro": "Tip", "pt": "Tipo", "el": "Είδος", "pl": "Rodzaj"},
    "kind_all": {
        "it": "tutti", "en": "all", "de": "alle", "es": "todos", "fr": "tous", "ar": "الكل",
        "ca": "tots", "ro": "toate", "pt": "todos", "el": "όλα", "pl": "wszystkie"},
    "kind_site": {
        "it": "sito", "en": "site", "de": "Fundstelle", "es": "sitio", "fr": "site", "ar": "موقع",
        "ca": "jaciment", "ro": "sit", "pt": "sítio", "el": "θέση", "pl": "stanowisko"},
    "kind_landscape": {
        "it": "paesaggio", "en": "landscape", "de": "Landschaft", "es": "paisaje", "fr": "paysage",
        "ar": "مشهد", "ca": "paisatge", "ro": "peisaj", "pt": "paisagem", "el": "τοπίο", "pl": "krajobraz"},
    "f_view": {
        "it": "Vista", "en": "View", "de": "Ansicht", "es": "Vista", "fr": "Vue", "ar": "العرض",
        "ca": "Vista", "ro": "Vizualizare", "pt": "Vista", "el": "Προβολή", "pl": "Widok"},
    "view_flat": {
        "it": "elenco", "en": "list", "de": "Liste", "es": "lista", "fr": "liste", "ar": "قائمة",
        "ca": "llista", "ro": "listă", "pt": "lista", "el": "λίστα", "pl": "lista"},
    "view_hdt": {
        "it": "per gemello digitale", "en": "by digital twin", "de": "nach digitalem Zwilling",
        "es": "por gemelo digital", "fr": "par jumeau numérique", "ar": "حسب التوأم الرقمي",
        "ca": "per bessó digital", "ro": "pe geamăn digital", "pt": "por gémeo digital",
        "el": "ανά ψηφιακό δίδυμο", "pl": "według cyfrowego bliźniaka"},
    "search": {
        "it": "Cerca studi", "en": "Search studies", "de": "Studien suchen", "es": "Buscar estudios",
        "fr": "Chercher des études", "ar": "ابحث عن دراسات", "ca": "Cerca estudis", "ro": "Caută studii",
        "pt": "Pesquisar estudos", "el": "Αναζήτηση μελετών", "pl": "Szukaj badań"},
    "twins": {
        "it": "Gemelli digitali", "en": "Digital twins", "de": "Digitale Zwillinge", "es": "Gemelos digitales",
        "fr": "Jumeaux numériques", "ar": "التوائم الرقمية", "ca": "Bessons digitals", "ro": "Gemeni digitali",
        "pt": "Gémeos digitais", "el": "Ψηφιακά δίδυμα", "pl": "Cyfrowe bliźniaki"},
    "twins_tip": {
        "it": "C'è già un gemello digitale per quello che stai scavando? Il registro suggerisce, non obbliga.",
        "en": "Is there already a digital twin for what you are digging? The register suggests, it never obliges.",
        "de": "Gibt es schon einen digitalen Zwilling für das, was du ausgräbst? Das Register schlägt vor, es verpflichtet nie.",
        "es": "¿Existe ya un gemelo digital de lo que estás excavando? El registro sugiere, nunca obliga.",
        "fr": "Existe-t-il déjà un jumeau numérique de ce que tu fouilles ? Le registre suggère, il n'oblige jamais.",
        "ar": "هل يوجد توأم رقمي لما تنقّب عنه؟ السجل يقترح ولا يُلزم أبدًا.",
        "ca": "Ja hi ha un bessó digital del que estàs excavant? El registre suggereix, mai obliga.",
        "ro": "Există deja un geamăn digital pentru ce sapi? Registrul sugerează, nu obligă niciodată.",
        "pt": "Já existe um gémeo digital do que estás a escavar? O registo sugere, nunca obriga.",
        "el": "Υπάρχει ήδη ψηφιακό δίδυμο γι' αυτό που ανασκάπτεις; Το μητρώο προτείνει, δεν υποχρεώνει ποτέ.",
        "pl": "Czy istnieje już cyfrowy bliźniak tego, co wykopujesz? Rejestr podpowiada, nigdy nie zmusza."},
    "anon": {
        "it": "Senza accesso: solo gli studi pubblici. Accedi per vedere anche le schede degli studi riservati.",
        "en": "Not signed in: public studies only. Sign in to see the cards of restricted studies too.",
        "de": "Nicht angemeldet: nur öffentliche Studien. Melde dich an, um auch die Karten eingeschränkter Studien zu sehen.",
        "es": "Sin acceso: solo los estudios públicos. Inicia sesión para ver también las fichas de los estudios restringidos.",
        "fr": "Sans connexion : seulement les études publiques. Connecte-toi pour voir aussi les fiches des études restreintes.",
        "ar": "دون تسجيل دخول: الدراسات العامة فقط. سجّل الدخول لترى بطاقات الدراسات المقيّدة أيضًا.",
        "ca": "Sense accés: només els estudis públics. Inicia la sessió per veure també les fitxes dels estudis restringits.",
        "ro": "Neautentificat: doar studiile publice. Autentifică-te pentru a vedea și fișele studiilor restricționate.",
        "pt": "Sem sessão: apenas os estudos públicos. Inicia sessão para ver também as fichas dos estudos restritos.",
        "el": "Χωρίς σύνδεση: μόνο δημόσιες μελέτες. Συνδέσου για να δεις και τις κάρτες των περιορισμένων μελετών.",
        "pl": "Bez logowania: tylko badania publiczne. Zaloguj się, aby zobaczyć także karty badań z ograniczonym dostępem."},
    "signed": {
        "it": "Con accesso ({name}): anche le schede degli studi riservati. Il contenuto di uno studio non pubblico si apre solo con un ruolo nella sua stanza.",
        "en": "Signed in ({name}): the cards of restricted studies too. The content of a study that is not public opens only with a role in its room.",
        "de": "Angemeldet ({name}): auch die Karten eingeschränkter Studien. Der Inhalt einer nicht öffentlichen Studie öffnet sich nur mit einer Rolle in ihrem Raum.",
        "es": "Con acceso ({name}): también las fichas de los estudios restringidos. El contenido de un estudio no público se abre solo con un rol en su sala.",
        "fr": "Connecté ({name}) : aussi les fiches des études restreintes. Le contenu d'une étude non publique ne s'ouvre qu'avec un rôle dans sa salle.",
        "ar": "مسجّل الدخول ({name}): بطاقات الدراسات المقيّدة أيضًا. محتوى الدراسة غير العامة لا يُفتح إلا بدور في غرفتها.",
        "ca": "Amb accés ({name}): també les fitxes dels estudis restringits. El contingut d'un estudi no públic només s'obre amb un rol a la seva sala.",
        "ro": "Autentificat ({name}): și fișele studiilor restricționate. Conținutul unui studiu care nu e public se deschide doar cu un rol în camera lui.",
        "pt": "Com sessão ({name}): também as fichas dos estudos restritos. O conteúdo de um estudo não público só abre com um papel na sua sala.",
        "el": "Συνδεδεμένος/η ({name}): και οι κάρτες των περιορισμένων μελετών. Το περιεχόμενο μιας μη δημόσιας μελέτης ανοίγει μόνο με ρόλο στην αίθουσά της.",
        "pl": "Zalogowano ({name}): także karty badań z ograniczonym dostępem. Treść badania niepublicznego otwiera się tylko z rolą w jego pokoju."},
    "catalog_at": {
        "it": "Catalogo: {url}", "en": "Catalogue: {url}", "de": "Katalog: {url}", "es": "Catálogo: {url}",
        "fr": "Catalogue : {url}", "ar": "الفهرس: {url}", "ca": "Catàleg: {url}", "ro": "Catalog: {url}",
        "pt": "Catálogo: {url}", "el": "Κατάλογος: {url}", "pl": "Katalog: {url}"},
    # ── columns ──────────────────────────────────────────────────────────
    "col_code": {
        "it": "Codice", "en": "Code", "de": "Kürzel", "es": "Código", "fr": "Code", "ar": "الرمز",
        "ca": "Codi", "ro": "Cod", "pt": "Código", "el": "Κωδικός", "pl": "Kod"},
    "col_title": {
        "it": "Titolo", "en": "Title", "de": "Titel", "es": "Título", "fr": "Titre", "ar": "العنوان",
        "ca": "Títol", "ro": "Titlu", "pt": "Título", "el": "Τίτλος", "pl": "Tytuł"},
    "col_place": {
        "it": "Luogo", "en": "Place", "de": "Ort", "es": "Lugar", "fr": "Lieu", "ar": "المكان",
        "ca": "Lloc", "ro": "Loc", "pt": "Lugar", "el": "Τόπος", "pl": "Miejsce"},
    "col_date": {
        "it": "Date", "en": "Dates", "de": "Daten", "es": "Fechas", "fr": "Dates", "ar": "التواريخ",
        "ca": "Dates", "ro": "Date", "pt": "Datas", "el": "Χρονολογίες", "pl": "Daty"},
    "col_authors": {
        "it": "Autori", "en": "Authors", "de": "Autoren", "es": "Autores", "fr": "Auteurs", "ar": "المؤلفون",
        "ca": "Autors", "ro": "Autori", "pt": "Autores", "el": "Δημιουργοί", "pl": "Autorzy"},
    "col_license": {
        "it": "Licenza", "en": "Licence", "de": "Lizenz", "es": "Licencia", "fr": "Licence", "ar": "الترخيص",
        "ca": "Llicència", "ro": "Licență", "pt": "Licença", "el": "Άδεια", "pl": "Licencja"},
    "col_visibility": {
        "it": "Chi lo vede", "en": "Who sees it", "de": "Wer sie sieht", "es": "Quién lo ve",
        "fr": "Qui la voit", "ar": "من يراها", "ca": "Qui el veu", "ro": "Cine îl vede", "pt": "Quem o vê",
        "el": "Ποιος τη βλέπει", "pl": "Kto je widzi"},
    "col_twin": {
        "it": "Gemello digitale", "en": "Digital twin", "de": "Digitaler Zwilling", "es": "Gemelo digital",
        "fr": "Jumeau numérique", "ar": "التوأم الرقمي", "ca": "Bessó digital", "ro": "Geamăn digital",
        "pt": "Gémeo digital", "el": "Ψηφιακό δίδυμο", "pl": "Cyfrowy bliźniak"},
    "col_studies": {
        "it": "Studi", "en": "Studies", "de": "Studien", "es": "Estudios", "fr": "Études", "ar": "الدراسات",
        "ca": "Estudis", "ro": "Studii", "pt": "Estudos", "el": "Μελέτες", "pl": "Badania"},
    "col_custodians": {
        "it": "Chi ci lavora", "en": "Who works on it", "de": "Wer daran arbeitet", "es": "Quién trabaja en él",
        "fr": "Qui y travaille", "ar": "من يعمل عليه", "ca": "Qui hi treballa", "ro": "Cine lucrează la el",
        "pt": "Quem trabalha nele", "el": "Ποιος εργάζεται σε αυτό", "pl": "Kto nad nim pracuje"},
    "col_provisional": {
        "it": "Provvisorio", "en": "Provisional", "de": "Vorläufig", "es": "Provisional", "fr": "Provisoire",
        "ar": "مؤقت", "ca": "Provisional", "ro": "Provizoriu", "pt": "Provisório", "el": "Προσωρινό",
        "pl": "Tymczasowy"},
    "col_source": {
        "it": "Registro", "en": "Register", "de": "Register", "es": "Registro", "fr": "Registre", "ar": "السجل",
        "ca": "Registre", "ro": "Registru", "pt": "Registo", "el": "Μητρώο", "pl": "Rejestr"},
    "yes": {
        "it": "sì", "en": "yes", "de": "ja", "es": "sí", "fr": "oui", "ar": "نعم", "ca": "sí", "ro": "da",
        "pt": "sim", "el": "ναι", "pl": "tak"},
    "vis_public": {
        "it": "tutti", "en": "everyone", "de": "alle", "es": "todos", "fr": "tout le monde", "ar": "الجميع",
        "ca": "tothom", "ro": "toată lumea", "pt": "todos", "el": "όλοι", "pl": "wszyscy"},
    "vis_restricted": {
        "it": "chi ha un ruolo nella stanza", "en": "those with a role in the room",
        "de": "wer eine Rolle im Raum hat", "es": "quien tiene un rol en la sala",
        "fr": "qui a un rôle dans la salle", "ar": "من له دور في الغرفة", "ca": "qui té un rol a la sala",
        "ro": "cine are un rol în cameră", "pt": "quem tem um papel na sala",
        "el": "όσοι έχουν ρόλο στην αίθουσα", "pl": "osoby z rolą w pokoju"},
    "embargo": {
        "it": "{vis}, embargo fino al {date}", "en": "{vis}, embargo until {date}", "de": "{vis}, Sperrfrist bis {date}",
        "es": "{vis}, embargo hasta el {date}", "fr": "{vis}, embargo jusqu'au {date}", "ar": "{vis}، حظر حتى {date}",
        "ca": "{vis}, embargament fins al {date}", "ro": "{vis}, embargo până la {date}",
        "pt": "{vis}, embargo até {date}", "el": "{vis}, αποκλεισμός έως {date}", "pl": "{vis}, embargo do {date}"},
    "license_default": {
        "it": "{lic} (predefinita)", "en": "{lic} (default)", "de": "{lic} (Standard)", "es": "{lic} (por defecto)",
        "fr": "{lic} (par défaut)", "ar": "{lic} (افتراضي)", "ca": "{lic} (per defecte)", "ro": "{lic} (implicită)",
        "pt": "{lic} (predefinida)", "el": "{lic} (προεπιλογή)", "pl": "{lic} (domyślna)"},
    # ── answers ──────────────────────────────────────────────────────────
    "found": {
        "it": "{n} studi trovati.", "en": "{n} study/studies found.", "de": "{n} Studie(n) gefunden.",
        "es": "{n} estudio(s) encontrado(s).", "fr": "{n} étude(s) trouvée(s).", "ar": "عُثر على {n} دراسة.",
        "ca": "{n} estudi(s) trobat(s).", "ro": "{n} studiu/studii găsite.", "pt": "{n} estudo(s) encontrado(s).",
        "el": "Βρέθηκαν {n} μελέτες.", "pl": "Znalezione badania: {n}."},
    "twins_found": {
        "it": "{n} gemelli digitali · {untwinned} studi senza gemello (va bene così: il registro suggerisce, non obbliga).",
        "en": "{n} digital twin(s) · {untwinned} study/studies without a twin (that is fine: the register suggests, it never obliges).",
        "de": "{n} digitale(r) Zwilling(e) · {untwinned} Studie(n) ohne Zwilling (das ist in Ordnung: das Register schlägt vor, es verpflichtet nie).",
        "es": "{n} gemelo(s) digital(es) · {untwinned} estudio(s) sin gemelo (está bien así: el registro sugiere, nunca obliga).",
        "fr": "{n} jumeau(x) numérique(s) · {untwinned} étude(s) sans jumeau (c'est normal : le registre suggère, il n'oblige jamais).",
        "ar": "{n} توأم رقمي · {untwinned} دراسة بلا توأم (لا بأس: السجل يقترح ولا يُلزم).",
        "ca": "{n} bessó(ons) digital(s) · {untwinned} estudi(s) sense bessó (està bé així: el registre suggereix, mai obliga).",
        "ro": "{n} geamăn/gemeni digitali · {untwinned} studiu/studii fără geamăn (e în regulă: registrul sugerează, nu obligă).",
        "pt": "{n} gémeo(s) digital(is) · {untwinned} estudo(s) sem gémeo (está bem assim: o registo sugere, nunca obriga).",
        "el": "{n} ψηφιακά δίδυμα · {untwinned} μελέτες χωρίς δίδυμο (δεν πειράζει: το μητρώο προτείνει, δεν υποχρεώνει).",
        "pl": "Cyfrowe bliźniaki: {n} · badania bez bliźniaka: {untwinned} (to w porządku: rejestr podpowiada, nie zmusza)."},
    "source_ok": {
        "it": "{label}: risponde ({n})", "en": "{label}: answered ({n})", "de": "{label}: antwortet ({n})",
        "es": "{label}: responde ({n})", "fr": "{label} : répond ({n})", "ar": "{label}: يستجيب ({n})",
        "ca": "{label}: respon ({n})", "ro": "{label}: răspunde ({n})", "pt": "{label}: responde ({n})",
        "el": "{label}: απαντά ({n})", "pl": "{label}: odpowiada ({n})"},
    "source_other": {
        "it": "{label}: {status}", "en": "{label}: {status}", "de": "{label}: {status}", "es": "{label}: {status}",
        "fr": "{label} : {status}", "ar": "{label}: {status}", "ca": "{label}: {status}", "ro": "{label}: {status}",
        "pt": "{label}: {status}", "el": "{label}: {status}", "pl": "{label}: {status}"},
    "source_off": {
        "it": "{label}: non ancora attivo", "en": "{label}: not configured yet", "de": "{label}: noch nicht eingerichtet",
        "es": "{label}: aún no configurado", "fr": "{label} : pas encore configuré", "ar": "{label}: غير مُعدّ بعد",
        "ca": "{label}: encara no configurat", "ro": "{label}: încă neconfigurat", "pt": "{label}: ainda não configurado",
        "el": "{label}: δεν έχει ρυθμιστεί ακόμη", "pl": "{label}: jeszcze nieskonfigurowany"},
    # ── actions ──────────────────────────────────────────────────────────
    "download": {
        "it": "Scarica em.json…", "en": "Download em.json…", "de": "em.json herunterladen…",
        "es": "Descargar em.json…", "fr": "Télécharger em.json…", "ar": "تنزيل em.json…",
        "ca": "Descarrega em.json…", "ro": "Descarcă em.json…", "pt": "Descarregar em.json…",
        "el": "Λήψη em.json…", "pl": "Pobierz em.json…"},
    "import": {
        "it": "Importa in pyArchInit…", "en": "Import into pyArchInit…", "de": "In pyArchInit importieren…",
        "es": "Importar en pyArchInit…", "fr": "Importer dans pyArchInit…", "ar": "استيراد إلى pyArchInit…",
        "ca": "Importa a pyArchInit…", "ro": "Importă în pyArchInit…", "pt": "Importar para o pyArchInit…",
        "el": "Εισαγωγή στο pyArchInit…", "pl": "Importuj do pyArchInit…"},
    "read": {
        "it": "Leggi nel browser", "en": "Read in the browser", "de": "Im Browser lesen", "es": "Leer en el navegador",
        "fr": "Lire dans le navigateur", "ar": "اقرأ في المتصفح", "ca": "Llegeix al navegador",
        "ro": "Citește în browser", "pt": "Ler no navegador", "el": "Ανάγνωση στον περιηγητή",
        "pl": "Czytaj w przeglądarce"},
    "open_page": {
        "it": "Apri il Catalogo nel browser", "en": "Open the Catalogue in the browser",
        "de": "Katalog im Browser öffnen", "es": "Abrir el Catálogo en el navegador",
        "fr": "Ouvrir le Catalogue dans le navigateur", "ar": "افتح الفهرس في المتصفح",
        "ca": "Obre el Catàleg al navegador", "ro": "Deschide Catalogul în browser",
        "pt": "Abrir o Catálogo no navegador", "el": "Άνοιγμα του Καταλόγου στον περιηγητή",
        "pl": "Otwórz Katalog w przeglądarce"},
    "save_title": {
        "it": "Salva l'em.json dello studio", "en": "Save the study's em.json", "de": "em.json der Studie speichern",
        "es": "Guardar el em.json del estudio", "fr": "Enregistrer l'em.json de l'étude", "ar": "احفظ em.json للدراسة",
        "ca": "Desa l'em.json de l'estudi", "ro": "Salvează em.json-ul studiului", "pt": "Guardar o em.json do estudo",
        "el": "Αποθήκευση του em.json της μελέτης", "pl": "Zapisz em.json badania"},
    "downloaded": {
        "it": "Scaricato: {path}", "en": "Downloaded: {path}", "de": "Heruntergeladen: {path}",
        "es": "Descargado: {path}", "fr": "Téléchargé : {path}", "ar": "نُزّل: {path}", "ca": "Descarregat: {path}",
        "ro": "Descărcat: {path}", "pt": "Descarregado: {path}", "el": "Λήφθηκε: {path}", "pl": "Pobrano: {path}"},
    "import_hint": {
        "it": "Scaricato in {path}. Si apre l'importazione em.json di pyArchInit con questo file: controlla il nome del sito, premi «Anteprima» e poi «Applica». Foto e modelli 3D restano sul nodo.",
        "en": "Downloaded to {path}. pyArchInit's em.json import opens with this file: check the site name, press «Anteprima» (preview) and then «Applica» (apply). Photos and 3D models stay on the node.",
        "de": "Heruntergeladen nach {path}. Der em.json-Import von pyArchInit öffnet sich mit dieser Datei: Fundstellennamen prüfen, «Anteprima» (Vorschau) und dann «Applica» (anwenden) drücken. Fotos und 3D-Modelle bleiben auf dem Knoten.",
        "es": "Descargado en {path}. Se abre la importación em.json de pyArchInit con este archivo: revisa el nombre del sitio, pulsa «Anteprima» (vista previa) y luego «Applica» (aplicar). Fotos y modelos 3D quedan en el nodo.",
        "fr": "Téléchargé dans {path}. L'import em.json de pyArchInit s'ouvre avec ce fichier : vérifie le nom du site, appuie sur «Anteprima» (aperçu) puis «Applica» (appliquer). Photos et modèles 3D restent sur le nœud.",
        "ar": "نُزّل إلى {path}. تُفتح نافذة استيراد em.json في pyArchInit بهذا الملف: تحقق من اسم الموقع واضغط «Anteprima» (معاينة) ثم «Applica» (تطبيق). تبقى الصور والنماذج ثلاثية الأبعاد على العقدة.",
        "ca": "Descarregat a {path}. S'obre la importació em.json de pyArchInit amb aquest fitxer: revisa el nom del jaciment, prem «Anteprima» (previsualització) i després «Applica» (aplica). Fotos i models 3D queden al node.",
        "ro": "Descărcat în {path}. Se deschide importul em.json din pyArchInit cu acest fișier: verifică numele sitului, apasă «Anteprima» (previzualizare) și apoi «Applica» (aplică). Fotografiile și modelele 3D rămân pe nod.",
        "pt": "Descarregado para {path}. Abre-se a importação em.json do pyArchInit com este ficheiro: verifica o nome do sítio, carrega em «Anteprima» (pré-visualização) e depois em «Applica» (aplicar). Fotos e modelos 3D ficam no nó.",
        "el": "Λήφθηκε στο {path}. Ανοίγει η εισαγωγή em.json του pyArchInit με αυτό το αρχείο: έλεγξε το όνομα της θέσης, πάτα «Anteprima» (προεπισκόπηση) και μετά «Applica» (εφαρμογή). Οι φωτογραφίες και τα τρισδιάστατα μοντέλα μένουν στον κόμβο.",
        "pl": "Pobrano do {path}. Otworzy się import em.json w pyArchInit z tym plikiem: sprawdź nazwę stanowiska, naciśnij «Anteprima» (podgląd), a potem «Applica» (zastosuj). Zdjęcia i modele 3D zostają w węźle."},
    "no_selection": {
        "it": "Scegli prima uno studio nell'elenco.", "en": "Choose a study in the list first.",
        "de": "Wähle zuerst eine Studie in der Liste.", "es": "Elige primero un estudio de la lista.",
        "fr": "Choisis d'abord une étude dans la liste.", "ar": "اختر دراسة من القائمة أولًا.",
        "ca": "Tria primer un estudi de la llista.", "ro": "Alege mai întâi un studiu din listă.",
        "pt": "Escolhe primeiro um estudo da lista.", "el": "Διάλεξε πρώτα μια μελέτη από τη λίστα.",
        "pl": "Najpierw wybierz badanie z listy."},
    "offline": {
        "it": "⚠ Il Catalogo non risponde (rete assente?): {why}", "en": "⚠ The Catalogue does not answer (no network?): {why}",
        "de": "⚠ Der Katalog antwortet nicht (kein Netz?): {why}", "es": "⚠ El Catálogo no responde (¿sin red?): {why}",
        "fr": "⚠ Le Catalogue ne répond pas (pas de réseau ?) : {why}", "ar": "⚠ الفهرس لا يستجيب (لا شبكة؟): {why}",
        "ca": "⚠ El Catàleg no respon (sense xarxa?): {why}", "ro": "⚠ Catalogul nu răspunde (fără rețea?): {why}",
        "pt": "⚠ O Catálogo não responde (sem rede?): {why}", "el": "⚠ Ο Κατάλογος δεν απαντά (χωρίς δίκτυο;): {why}",
        "pl": "⚠ Katalog nie odpowiada (brak sieci?): {why}"},
    "need_sign_in": {
        "it": "Questo studio non è pubblico: accedi (e serve un ruolo nella sua stanza). {why}",
        "en": "This study is not public: sign in (and a role in its room is needed). {why}",
        "de": "Diese Studie ist nicht öffentlich: melde dich an (und eine Rolle in ihrem Raum ist nötig). {why}",
        "es": "Este estudio no es público: inicia sesión (y hace falta un rol en su sala). {why}",
        "fr": "Cette étude n'est pas publique : connecte-toi (et il faut un rôle dans sa salle). {why}",
        "ar": "هذه الدراسة ليست عامة: سجّل الدخول (ويلزم دور في غرفتها). {why}",
        "ca": "Aquest estudi no és públic: inicia la sessió (i cal un rol a la seva sala). {why}",
        "ro": "Acest studiu nu este public: autentifică-te (și e nevoie de un rol în camera lui). {why}",
        "pt": "Este estudo não é público: inicia sessão (e é preciso um papel na sua sala). {why}",
        "el": "Αυτή η μελέτη δεν είναι δημόσια: συνδέσου (και χρειάζεται ρόλος στην αίθουσά της). {why}",
        "pl": "To badanie nie jest publiczne: zaloguj się (potrzebna jest też rola w jego pokoju). {why}"},
    "no_role": {
        "it": "Il contenuto di questo studio si apre solo con un ruolo nella sua stanza; la scheda resta visibile per sapere a chi chiedere. Il Catalogo dice: {why}",
        "en": "The content of this study opens only with a role in its room; the card stays visible so you know whom to ask. The Catalogue says: {why}",
        "de": "Der Inhalt dieser Studie öffnet sich nur mit einer Rolle in ihrem Raum; die Karte bleibt sichtbar, damit du weißt, wen du fragen kannst. Der Katalog sagt: {why}",
        "es": "El contenido de este estudio solo se abre con un rol en su sala; la ficha sigue visible para saber a quién pedir. El Catálogo dice: {why}",
        "fr": "Le contenu de cette étude ne s'ouvre qu'avec un rôle dans sa salle ; la fiche reste visible pour savoir à qui demander. Le Catalogue dit : {why}",
        "ar": "محتوى هذه الدراسة لا يُفتح إلا بدور في غرفتها؛ تبقى البطاقة ظاهرة لتعرف من تسأل. يقول الفهرس: {why}",
        "ca": "El contingut d'aquest estudi només s'obre amb un rol a la seva sala; la fitxa continua visible per saber a qui demanar-ho. El Catàleg diu: {why}",
        "ro": "Conținutul acestui studiu se deschide doar cu un rol în camera lui; fișa rămâne vizibilă ca să știi pe cine să întrebi. Catalogul spune: {why}",
        "pt": "O conteúdo deste estudo só abre com um papel na sua sala; a ficha continua visível para saberes a quem pedir. O Catálogo diz: {why}",
        "el": "Το περιεχόμενο αυτής της μελέτης ανοίγει μόνο με ρόλο στην αίθουσά της· η κάρτα μένει ορατή για να ξέρεις ποιον να ρωτήσεις. Ο Κατάλογος λέει: {why}",
        "pl": "Treść tego badania otwiera się tylko z rolą w jego pokoju; karta pozostaje widoczna, abyś wiedział, kogo zapytać. Katalog mówi: {why}"},
    "twin_hint": {
        "it": "ℹ Il Catalogo conosce già {n} gemelli digitali che somigliano a «{site}»: {list}. Se il tuo scavo è una nuova campagna di uno di questi, guardali con «{button}» prima di inviare. È un suggerimento, non un obbligo.",
        "en": "ℹ The Catalogue already knows {n} digital twin(s) resembling «{site}»: {list}. If your excavation is a new campaign of one of them, look at them with «{button}» before sending. A suggestion, not an obligation.",
        "de": "ℹ Der Katalog kennt schon {n} digitale(n) Zwilling(e), die «{site}» ähneln: {list}. Ist deine Grabung eine neue Kampagne davon, sieh sie dir vor dem Senden mit «{button}» an. Ein Vorschlag, keine Pflicht.",
        "es": "ℹ El Catálogo ya conoce {n} gemelo(s) digital(es) parecido(s) a «{site}»: {list}. Si tu excavación es una nueva campaña de alguno, míralos con «{button}» antes de enviar. Es una sugerencia, no una obligación.",
        "fr": "ℹ Le Catalogue connaît déjà {n} jumeau(x) numérique(s) qui ressemblent à «{site}» : {list}. Si ta fouille est une nouvelle campagne de l'un d'eux, regarde-les avec «{button}» avant d'envoyer. Une suggestion, pas une obligation.",
        "ar": "ℹ يعرف الفهرس {n} توأمًا رقميًا يشبه «{site}»: {list}. إن كان تنقيبك حملة جديدة لأحدها فاطّلع عليها عبر «{button}» قبل الإرسال. اقتراح لا إلزام.",
        "ca": "ℹ El Catàleg ja coneix {n} bessó(ons) digital(s) semblant(s) a «{site}»: {list}. Si la teva excavació és una nova campanya d'algun, mira'ls amb «{button}» abans d'enviar. És un suggeriment, no una obligació.",
        "ro": "ℹ Catalogul cunoaște deja {n} geamăn/gemeni digitali asemănători cu «{site}»: {list}. Dacă săpătura ta e o nouă campanie a unuia dintre ei, uită-te cu «{button}» înainte de a trimite. E o sugestie, nu o obligație.",
        "pt": "ℹ O Catálogo já conhece {n} gémeo(s) digital(is) parecido(s) com «{site}»: {list}. Se a tua escavação é uma nova campanha de algum, vê-os com «{button}» antes de enviar. É uma sugestão, não uma obrigação.",
        "el": "ℹ Ο Κατάλογος γνωρίζει ήδη {n} ψηφιακά δίδυμα που μοιάζουν με «{site}»: {list}. Αν η ανασκαφή σου είναι νέα περίοδος ενός από αυτά, δες τα με «{button}» πριν την αποστολή. Πρόταση, όχι υποχρέωση.",
        "pl": "ℹ Katalog zna już cyfrowe bliźniaki podobne do «{site}» ({n}): {list}. Jeśli twoje wykopaliska to nowa kampania jednego z nich, obejrzyj je przez «{button}» przed wysłaniem. To sugestia, nie obowiązek."},
    "d_within": {
        "it": "Dentro", "en": "Within", "de": "Innerhalb", "es": "Dentro de", "fr": "Dans", "ar": "ضمن",
        "ca": "Dins", "ro": "În", "pt": "Dentro de", "el": "Εντός", "pl": "W obrębie"},
    "d_room": {
        "it": "Stanza", "en": "Room", "de": "Raum", "es": "Sala", "fr": "Salle", "ar": "الغرفة",
        "ca": "Sala", "ro": "Cameră", "pt": "Sala", "el": "Αίθουσα", "pl": "Pokój"},
    "d_version": {
        "it": "Versione", "en": "Version", "de": "Version", "es": "Versión", "fr": "Version", "ar": "الإصدار",
        "ca": "Versió", "ro": "Versiune", "pt": "Versão", "el": "Έκδοση", "pl": "Wersja"},
    "d_id": _same("ID"),
}
