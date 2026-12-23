# -*- coding: utf-8 -*-
"""I messaggi sulle traduzioni nella scheda Thesaurus, in 11 lingue (5.32.0)."""

#: nome di ogni lingua, nella lingua stessa
LANGUAGE_NAMES = {
    "it": "Italiano", "en": "English", "de": "Deutsch", "es": "Español", "fr": "Français",
    "ar": "العربية", "ca": "Català", "ro": "Română", "pt": "Português", "el": "Ελληνικά",
    "pl": "Polski",
}

_KEYS = ("button", "tooltip", "entry", "already", "language", "term", "description",
         "empty", "duplicate", "complete", "select", "added", "delete_q", "sigla_q", "warning")

_TEXT = {
    "it": ("Aggiungi traduzione",
           "Scrive questa voce in un'altra lingua, con la stessa sigla",
           "Voce: {text} ({lang}) — sigla {sigla}", "Già presente in: {langs}", "Lingua", "Termine", "Descrizione",
           "Scrivi il termine.", "«{text}» c'è già in questa lista, in {lang}.",
           "Questa voce c'è già in tutte le lingue.", "Apri prima una voce salvata.", "Traduzione aggiunta: {text} ({lang}).",
           "Questa voce ha anche {n} traduzioni ({langs}). Eliminare anche quelle?\n\nSe restano, la voce si vede ancora nelle tendine, in un'altra lingua.",
           "La sigla lega questa voce alle sue {n} traduzioni ({langs}). Cambiarla anche lì?", "Attenzione"),
    "en": ("Add translation",
           "Writes this entry in another language, with the same code",
           "Entry: {text} ({lang}) — code {sigla}", "Already present in: {langs}", "Language", "Term", "Description",
           "Write the term.", "“{text}” is already in this list, in {lang}.",
           "This entry already exists in every language.", "Open a saved entry first.", "Translation added: {text} ({lang}).",
           "This entry also has {n} translations ({langs}). Delete them too?\n\nIf they stay, the entry is still shown in the drop-down lists, in another language.",
           "The code links this entry to its {n} translations ({langs}). Change it there too?", "Warning"),
    "de": ("Übersetzung hinzufügen",
           "Schreibt diesen Eintrag in einer anderen Sprache, mit demselben Kürzel",
           "Eintrag: {text} ({lang}) — Kürzel {sigla}", "Bereits vorhanden in: {langs}", "Sprache", "Begriff", "Beschreibung",
           "Bitte den Begriff eingeben.", "„{text}“ ist in dieser Liste bereits vorhanden ({lang}).",
           "Dieser Eintrag ist bereits in allen Sprachen vorhanden.", "Bitte zuerst einen gespeicherten Eintrag öffnen.", "Übersetzung hinzugefügt: {text} ({lang}).",
           "Dieser Eintrag hat auch {n} Übersetzungen ({langs}). Diese ebenfalls löschen?\n\nBleiben sie erhalten, erscheint der Eintrag weiterhin in den Auswahllisten, in einer anderen Sprache.",
           "Das Kürzel verbindet diesen Eintrag mit seinen {n} Übersetzungen ({langs}). Auch dort ändern?", "Achtung"),
    "es": ("Añadir traducción",
           "Escribe esta voz en otro idioma, con la misma sigla",
           "Voz: {text} ({lang}) — sigla {sigla}", "Ya presente en: {langs}", "Idioma", "Término", "Descripción",
           "Escribe el término.", "«{text}» ya está en esta lista, en {lang}.",
           "Esta voz ya existe en todos los idiomas.", "Abre primero una voz guardada.", "Traducción añadida: {text} ({lang}).",
           "Esta voz tiene también {n} traducciones ({langs}). ¿Eliminarlas también?\n\nSi se quedan, la voz sigue apareciendo en los desplegables, en otro idioma.",
           "La sigla une esta voz a sus {n} traducciones ({langs}). ¿Cambiarla también allí?", "Atención"),
    "fr": ("Ajouter une traduction",
           "Écrit cette entrée dans une autre langue, avec le même sigle",
           "Entrée : {text} ({lang}) — sigle {sigla}", "Déjà présente en : {langs}", "Langue", "Terme", "Description",
           "Écrivez le terme.", "« {text} » est déjà dans cette liste, en {lang}.",
           "Cette entrée existe déjà dans toutes les langues.", "Ouvrez d'abord une entrée enregistrée.", "Traduction ajoutée : {text} ({lang}).",
           "Cette entrée a aussi {n} traductions ({langs}). Les supprimer aussi ?\n\nSi elles restent, l'entrée apparaît encore dans les listes déroulantes, dans une autre langue.",
           "Le sigle relie cette entrée à ses {n} traductions ({langs}). Le changer là aussi ?", "Attention"),
    "ar": ("إضافة ترجمة",
           "يكتب هذا المدخل بلغة أخرى، بالرمز نفسه",
           "المدخل: {text} ({lang}) — الرمز {sigla}", "موجود بالفعل في: {langs}", "اللغة", "المصطلح", "الوصف",
           "اكتب المصطلح.", "«{text}» موجود بالفعل في هذه القائمة، في {lang}.",
           "هذا المدخل موجود بالفعل بجميع اللغات.", "افتح أولاً مدخلاً محفوظاً.", "أضيفت الترجمة: {text} ({lang}).",
           "لهذا المدخل أيضاً {n} من الترجمات ({langs}). هل تريد حذفها أيضاً؟\n\nإذا بقيت، يستمر ظهور المدخل في القوائم المنسدلة بلغة أخرى.",
           "يربط الرمز هذا المدخل بترجماته وعددها {n} ({langs}). هل تريد تغييره هناك أيضاً؟", "تنبيه"),
    "ca": ("Afegeix traducció",
           "Escriu aquesta entrada en una altra llengua, amb la mateixa sigla",
           "Entrada: {text} ({lang}) — sigla {sigla}", "Ja present en: {langs}", "Llengua", "Terme", "Descripció",
           "Escriu el terme.", "«{text}» ja és en aquesta llista, en {lang}.",
           "Aquesta entrada ja existeix en totes les llengües.", "Obre primer una entrada desada.", "Traducció afegida: {text} ({lang}).",
           "Aquesta entrada té també {n} traduccions ({langs}). Vols eliminar-les també?\n\nSi es queden, l'entrada continua sortint als desplegables, en una altra llengua.",
           "La sigla uneix aquesta entrada amb les seves {n} traduccions ({langs}). Vols canviar-la també allà?", "Atenció"),
    "ro": ("Adaugă traducere",
           "Scrie această intrare în altă limbă, cu aceeași siglă",
           "Intrare: {text} ({lang}) — sigla {sigla}", "Prezentă deja în: {langs}", "Limbă", "Termen", "Descriere",
           "Scrieți termenul.", "„{text}” este deja în această listă, în {lang}.",
           "Această intrare există deja în toate limbile.", "Deschideți mai întâi o intrare salvată.", "Traducere adăugată: {text} ({lang}).",
           "Această intrare are și {n} traduceri ({langs}). Le ștergeți și pe acestea?\n\nDacă rămân, intrarea apare în continuare în listele derulante, în altă limbă.",
           "Sigla leagă această intrare de cele {n} traduceri ale ei ({langs}). O schimbați și acolo?", "Atenție"),
    "pt": ("Adicionar tradução",
           "Escreve esta entrada noutra língua, com a mesma sigla",
           "Entrada: {text} ({lang}) — sigla {sigla}", "Já presente em: {langs}", "Língua", "Termo", "Descrição",
           "Escreva o termo.", "«{text}» já está nesta lista, em {lang}.",
           "Esta entrada já existe em todas as línguas.", "Abra primeiro uma entrada guardada.", "Tradução adicionada: {text} ({lang}).",
           "Esta entrada tem também {n} traduções ({langs}). Eliminá-las também?\n\nSe ficarem, a entrada continua a aparecer nas listas pendentes, noutra língua.",
           "A sigla liga esta entrada às suas {n} traduções ({langs}). Alterá-la também lá?", "Atenção"),
    "el": ("Προσθήκη μετάφρασης",
           "Γράφει αυτή την εγγραφή σε άλλη γλώσσα, με τον ίδιο κωδικό",
           "Εγγραφή: {text} ({lang}) — κωδικός {sigla}", "Υπάρχει ήδη σε: {langs}", "Γλώσσα", "Όρος", "Περιγραφή",
           "Γράψτε τον όρο.", "Το «{text}» υπάρχει ήδη σε αυτή τη λίστα ({lang}).",
           "Αυτή η εγγραφή υπάρχει ήδη σε όλες τις γλώσσες.", "Ανοίξτε πρώτα μια αποθηκευμένη εγγραφή.", "Προστέθηκε μετάφραση: {text} ({lang}).",
           "Αυτή η εγγραφή έχει και {n} μεταφράσεις ({langs}). Να διαγραφούν και αυτές;\n\nΑν μείνουν, η εγγραφή εμφανίζεται ακόμη στις αναπτυσσόμενες λίστες, σε άλλη γλώσσα.",
           "Ο κωδικός συνδέει αυτή την εγγραφή με τις {n} μεταφράσεις της ({langs}). Να αλλάξει και εκεί;", "Προσοχή"),
    "pl": ("Dodaj tłumaczenie",
           "Zapisuje to hasło w innym języku, z tym samym skrótem",
           "Hasło: {text} ({lang}) — skrót {sigla}", "Istnieje już w językach: {langs}", "Język", "Termin", "Opis",
           "Wpisz termin.", "„{text}” jest już na tej liście ({lang}).",
           "To hasło istnieje już we wszystkich językach.", "Najpierw otwórz zapisane hasło.", "Dodano tłumaczenie: {text} ({lang}).",
           "To hasło ma też tłumaczenia: {n} ({langs}). Usunąć także je?\n\nJeśli zostaną, hasło nadal będzie widoczne na listach rozwijanych, w innym języku.",
           "Skrót łączy to hasło z jego tłumaczeniami: {n} ({langs}). Zmienić go także tam?", "Uwaga"),
}
MESSAGES = {lang: dict(zip(_KEYS, texts)) for lang, texts in _TEXT.items()}


def th_text(ui_lang, key, **values):
    text = MESSAGES.get(str(ui_lang or "")[:2].lower(), MESSAGES["en"])[key]
    for name, value in values.items():
        text = text.replace("{%s}" % name, str(value))
    return text


def language_name(lang):
    code = str(lang or "").strip()[:2].lower()
    return LANGUAGE_NAMES.get(code, code)
