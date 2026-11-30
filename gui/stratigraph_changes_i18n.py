"""The words of the «What changed in the room» window, in pyArchInit's ten
languages, and the names of the SU sheet fields it shows.

Field names follow the SU form's own labels where it has them."""
from __future__ import annotations

from .stratigraph_i18n import LANGS, lang

TEXTS = {
    "button": ("Cosa è cambiato nella stanza", "What changed in the room", "Was sich im Raum geändert hat",
               "Qué ha cambiado en la sala", "Ce qui a changé dans la salle", "ما الذي تغيّر في الغرفة",
               "Què ha canviat a la sala", "Ce s-a schimbat în cameră", "O que mudou na sala",
               "Τι άλλαξε στην αίθουσα"),
    "button_tip": ("Le modifiche arrivate nella stanza dopo il tuo ultimo invio o scaricamento: chi, quando, prima e dopo",
                   "Changes that reached the room after your last send or pull: who, when, before and after",
                   "Änderungen, die nach deinem letzten Senden oder Abrufen im Raum ankamen: wer, wann, vorher und nachher",
                   "Cambios llegados a la sala tras tu último envío o descarga: quién, cuándo, antes y después",
                   "Modifications arrivées dans la salle après ton dernier envoi ou téléchargement : qui, quand, avant et après",
                   "التغييرات التي وصلت إلى الغرفة بعد آخر إرسال أو تنزيل لك: من، متى، قبل وبعد",
                   "Canvis arribats a la sala després del teu darrer enviament o baixada: qui, quan, abans i després",
                   "Modificările ajunse în cameră după ultima ta trimitere sau descărcare: cine, când, înainte și după",
                   "Alterações que chegaram à sala depois do teu último envio ou descarga: quem, quando, antes e depois",
                   "Αλλαγές που έφτασαν στην αίθουσα μετά την τελευταία σου αποστολή ή λήψη: ποιος, πότε, πριν και μετά"),
    "heading": ("Cosa è cambiato nella stanza", "What changed in the room", "Was sich im Raum geändert hat",
                "Qué ha cambiado en la sala", "Ce qui a changé dans la salle", "ما الذي تغيّر في الغرفة",
                "Què ha canviat a la sala", "Ce s-a schimbat în cameră", "O que mudou na sala",
                "Τι άλλαξε στην αίθουσα"),
    "since": ("dal tuo ultimo allineamento, {when}", "since your last sync, {when}", "seit deinem letzten Abgleich, {when}",
              "desde tu última sincronización, {when}", "depuis ta dernière synchronisation, {when}",
              "منذ آخر مزامنة لك، {when}", "des de la teva darrera sincronització, {when}",
              "de la ultima ta sincronizare, {when}", "desde a tua última sincronização, {when}",
              "από τον τελευταίο σου συγχρονισμό, {when}"),
    "w_changes": ("modifiche", "changes", "Änderungen", "cambios", "modifications", "تغييرات", "canvis", "modificări", "alterações", "αλλαγές"),
    "w_change": ("modifica", "change", "Änderung", "cambio", "modification", "تغيير", "canvi", "modificare", "alteração", "αλλαγή"),
    "w_units": ("unità", "units", "Einheiten", "unidades", "unités", "وحدات", "unitats", "unități", "unidades", "μονάδες"),
    "w_unit": ("unità", "unit", "Einheit", "unidad", "unité", "وحدة", "unitat", "unitate", "unidade", "μονάδα"),
    "w_people": ("persone", "people", "Personen", "personas", "personnes", "أشخاص", "persones", "persoane", "pessoas", "άτομα"),
    "w_person": ("persona", "person", "Person", "persona", "personne", "شخص", "persona", "persoană", "pessoa", "άτομο"),
    "n_changes": ("{n} modifiche", "{n} changes", "{n} Änderungen", "{n} cambios", "{n} modifications", "{n} تغييرات",
                  "{n} canvis", "{n} modificări", "{n} alterações", "{n} αλλαγές"),
    "n_one_change": ("1 modifica", "1 change", "1 Änderung", "1 cambio", "1 modification", "تغيير واحد",
                     "1 canvi", "1 modificare", "1 alteração", "1 αλλαγή"),
    "n_units": ("{n} unità", "{n} units", "{n} Einheiten", "{n} unidades", "{n} unités", "{n} وحدات",
                "{n} unitats", "{n} unități", "{n} unidades", "{n} μονάδες"),
    "n_people": ("{n} persone", "{n} people", "{n} Personen", "{n} personas", "{n} personnes", "{n} أشخاص",
                 "{n} persones", "{n} persoane", "{n} pessoas", "{n} άτομα"),
    "n_one_person": ("1 persona", "1 person", "1 Person", "1 persona", "1 personne", "شخص واحد",
                     "1 persona", "1 persoană", "1 pessoa", "1 άτομο"),
    "who": ("Chi ha scritto", "Who wrote", "Wer geschrieben hat", "Quién ha escrito", "Qui a écrit", "من كتب",
            "Qui ha escrit", "Cine a scris", "Quem escreveu", "Ποιος έγραψε"),
    "person_ops": ("{n} modifiche, l'ultima {when}", "{n} changes, the last {when}", "{n} Änderungen, die letzte {when}",
                   "{n} cambios, el último {when}", "{n} modifications, la dernière {when}", "{n} تغييرات، آخرها {when}",
                   "{n} canvis, l'últim {when}", "{n} modificări, ultima {when}", "{n} alterações, a última {when}",
                   "{n} αλλαγές, η τελευταία {when}"),
    "person_one_op": ("1 modifica, {when}", "1 change, {when}", "1 Änderung, {when}", "1 cambio, {when}",
                      "1 modification, {when}", "تغيير واحد، {when}", "1 canvi, {when}", "1 modificare, {when}",
                      "1 alteração, {when}", "1 αλλαγή, {when}"),
    "you": ("Tu", "You", "Du", "Tú", "Toi", "أنت", "Tu", "Tu", "Tu", "Εσύ"),
    "legend_to_pull": ("Da scaricare", "To pull", "Abzurufen", "Por descargar", "À télécharger", "للتنزيل",
                       "Per baixar", "De descărcat", "Por descarregar", "Για λήψη"),
    "legend_here": ("Già nel tuo database", "Already in your database", "Schon in deiner Datenbank",
                    "Ya en tu base de datos", "Déjà dans ta base", "موجود في قاعدة بياناتك",
                    "Ja a la teva base de dades", "Deja în baza ta de date", "Já na tua base de dados",
                    "Ήδη στη βάση σου"),
    "legend_conflict": ("Cambiato anche da te", "Changed by you too", "Auch von dir geändert",
                        "Cambiado también por ti", "Modifié aussi par toi", "غيّرته أنت أيضًا",
                        "Canviat també per tu", "Schimbat și de tine", "Alterado também por ti",
                        "Το άλλαξες κι εσύ"),
    "yours_now": ("da te ora: {value}", "yours now: {value}", "bei dir jetzt: {value}", "en la tuya ahora: {value}",
                  "chez toi maintenant : {value}", "لديك الآن: {value}", "a la teva ara: {value}",
                  "la tine acum: {value}", "na tua agora: {value}", "σε σένα τώρα: {value}"),
    "empty_value": ("vuoto", "empty", "leer", "vacío", "vide", "فارغ", "buit", "gol", "vazio", "κενό"),
    "relation": ("Rapporto", "Relation", "Beziehung", "Relación", "Relation", "علاقة", "Relació", "Relație",
                 "Relação", "Σχέση"),
    "relation_added": ("aggiunto", "added", "hinzugefügt", "añadida", "ajoutée", "أُضيفت", "afegida", "adăugată",
                       "acrescentada", "προστέθηκε"),
    "relation_removed": ("tolto", "removed", "entfernt", "quitada", "retirée", "أُزيلت", "treta", "eliminată",
                         "retirada", "αφαιρέθηκε"),
    "media_added": ("Foto aggiunta", "Photo added", "Foto hinzugefügt", "Foto añadida", "Photo ajoutée",
                    "أُضيفت صورة", "Foto afegida", "Fotografie adăugată", "Foto acrescentada", "Προστέθηκε φωτογραφία"),
    "unit_added": ("Nuova unità", "New unit", "Neue Einheit", "Unidad nueva", "Nouvelle unité", "وحدة جديدة",
                   "Unitat nova", "Unitate nouă", "Unidade nova", "Νέα μονάδα"),
    "unit_removed": ("Unità tolta dalla stanza", "Unit removed from the room", "Einheit aus dem Raum entfernt",
                     "Unidad quitada de la sala", "Unité retirée de la salle", "أُزيلت الوحدة من الغرفة",
                     "Unitat treta de la sala", "Unitate eliminată din cameră", "Unidade retirada da sala",
                     "Η μονάδα αφαιρέθηκε από την αίθουσα"),
    "area": ("area {a}", "area {a}", "Bereich {a}", "área {a}", "zone {a}", "المنطقة {a}", "àrea {a}",
             "zona {a}", "área {a}", "περιοχή {a}"),
    "other": ("Altre {n} modifiche tecniche (luoghi, atti, piante, collegamenti) non mostrate qui.",
              "{n} more technical changes (places, acts, plans, links) not shown here.",
              "{n} weitere technische Änderungen (Orte, Akte, Pläne, Verknüpfungen) hier nicht gezeigt.",
              "Otros {n} cambios técnicos (lugares, actos, planos, vínculos) no mostrados aquí.",
              "{n} autres modifications techniques (lieux, actes, plans, liens) non affichées ici.",
              "{n} تغييرات تقنية أخرى (أماكن، أفعال، مخططات، روابط) غير معروضة هنا.",
              "Altres {n} canvis tècnics (llocs, actes, plantes, enllaços) no mostrats aquí.",
              "Alte {n} modificări tehnice (locuri, acte, planuri, legături) neafișate aici.",
              "Outras {n} alterações técnicas (lugares, atos, plantas, ligações) não mostradas aqui.",
              "Άλλες {n} τεχνικές αλλαγές (τόποι, πράξεις, κατόψεις, συνδέσεις) δεν εμφανίζονται εδώ."),
    "nothing": ("Nessuna modifica nella stanza dal tuo ultimo allineamento.",
                "Nothing has changed in the room since your last sync.",
                "Seit deinem letzten Abgleich hat sich im Raum nichts geändert.",
                "Nada ha cambiado en la sala desde tu última sincronización.",
                "Rien n'a changé dans la salle depuis ta dernière synchronisation.",
                "لم يتغيّر شيء في الغرفة منذ آخر مزامنة لك.",
                "No ha canviat res a la sala des de la teva darrera sincronització.",
                "Nimic nu s-a schimbat în cameră de la ultima ta sincronizare.",
                "Nada mudou na sala desde a tua última sincronização.",
                "Τίποτα δεν άλλαξε στην αίθουσα από τον τελευταίο σου συγχρονισμό."),
    "no_base": ("Questo database non è ancora allineato con la stanza. Prima «{send}» o «{pull}»: da lì in poi qui vedi cosa cambia.",
                "This database has not synced with the room yet. First «{send}» or «{pull}»: from then on, this window shows what changes.",
                "Diese Datenbank ist noch nicht mit dem Raum abgeglichen. Zuerst «{send}» oder «{pull}»: danach zeigt dieses Fenster, was sich ändert.",
                "Esta base de datos aún no está sincronizada con la sala. Primero «{send}» o «{pull}»: desde entonces, aquí ves lo que cambia.",
                "Cette base n'est pas encore synchronisée avec la salle. D'abord « {send} » ou « {pull} » : ensuite, cette fenêtre montre ce qui change.",
                "لم تُزامَن قاعدة البيانات هذه مع الغرفة بعد. أولًا «{send}» أو «{pull}»: بعدها تُظهر هذه النافذة ما يتغيّر.",
                "Aquesta base de dades encara no està sincronitzada amb la sala. Primer «{send}» o «{pull}»: a partir d'aquí veus què canvia.",
                "Această bază de date nu este încă sincronizată cu camera. Mai întâi «{send}» sau «{pull}»: de atunci încolo vezi aici ce se schimbă.",
                "Esta base de dados ainda não está sincronizada com a sala. Primeiro «{send}» ou «{pull}»: a partir daí vês aqui o que muda.",
                "Αυτή η βάση δεν έχει ακόμη συγχρονιστεί με την αίθουσα. Πρώτα «{send}» ή «{pull}»: από εκεί και πέρα βλέπεις εδώ τι αλλάζει."),
    "resync": ("Il nodo non conserva più le operazioni da quel momento ({why}). Usa «{compare}»: confronta lo stato intero.",
               "The node no longer keeps the operations since then ({why}). Use «{compare}»: it compares the whole state.",
               "Der Knoten hält die Operationen seit damals nicht mehr vor ({why}). Nutze «{compare}»: es vergleicht den ganzen Stand.",
               "El nodo ya no conserva las operaciones desde entonces ({why}). Usa «{compare}»: compara el estado completo.",
               "Le nœud ne conserve plus les opérations depuis ce moment ({why}). Utilise « {compare} » : il compare l'état entier.",
               "لم تعد العقدة تحتفظ بالعمليات منذ ذلك الحين ({why}). استخدم «{compare}»: تقارن الحالة كاملة.",
               "El node ja no conserva les operacions des d'aleshores ({why}). Fes servir «{compare}»: compara l'estat sencer.",
               "Nodul nu mai păstrează operațiile de atunci ({why}). Folosește «{compare}»: compară starea întreagă.",
               "O nó já não guarda as operações desde então ({why}). Usa «{compare}»: compara o estado inteiro.",
               "Ο κόμβος δεν κρατά πια τις λειτουργίες από τότε ({why}). Χρησιμοποίησε «{compare}»: συγκρίνει όλη την κατάσταση."),
    "how_to_pull": ("Per portarle nel tuo database: «{compare}», poi «{pull}». Prima di sovrascrivere una tua modifica pyArchInit chiede, e conserva il tuo valore.",
                    "To bring them into your database: «{compare}», then «{pull}». Before overwriting an edit of yours pyArchInit asks, and keeps your value.",
                    "Um sie in deine Datenbank zu holen: «{compare}», dann «{pull}». Bevor eine deiner Änderungen überschrieben wird, fragt pyArchInit und bewahrt deinen Wert.",
                    "Para traerlos a tu base de datos: «{compare}» y luego «{pull}». Antes de sobrescribir un cambio tuyo pyArchInit pregunta y guarda tu valor.",
                    "Pour les amener dans ta base : « {compare} », puis « {pull} ». Avant d'écraser une de tes modifications, pyArchInit demande et garde ta valeur.",
                    "لإحضارها إلى قاعدة بياناتك: «{compare}» ثم «{pull}». قبل الكتابة فوق تعديل لك يسأل pyArchInit ويحتفظ بقيمتك.",
                    "Per portar-los a la teva base de dades: «{compare}» i després «{pull}». Abans de sobreescriure un canvi teu pyArchInit pregunta i en conserva el valor.",
                    "Ca să le aduci în baza ta: «{compare}», apoi «{pull}». Înainte de a suprascrie o modificare a ta, pyArchInit întreabă și îți păstrează valoarea.",
                    "Para as trazer para a tua base de dados: «{compare}» e depois «{pull}». Antes de sobrescrever uma alteração tua o pyArchInit pergunta e guarda o teu valor.",
                    "Για να τις φέρεις στη βάση σου: «{compare}» και μετά «{pull}». Πριν αντικαταστήσει δική σου αλλαγή, το pyArchInit ρωτά και κρατά την τιμή σου."),
    "reading": ("Leggo le modifiche della stanza…", "Reading the room's changes…", "Ich lese die Änderungen des Raums…",
                "Leyendo los cambios de la sala…", "Lecture des modifications de la salle…", "جارٍ قراءة تغييرات الغرفة…",
                "Llegint els canvis de la sala…", "Citesc modificările camerei…", "A ler as alterações da sala…",
                "Διαβάζω τις αλλαγές της αίθουσας…"),
    "refresh": ("Aggiorna", "Refresh", "Aktualisieren", "Actualizar", "Actualiser", "تحديث", "Actualitza",
                "Reîmprospătează", "Atualizar", "Ανανέωση"),
    "close": ("Chiudi", "Close", "Schließen", "Cerrar", "Fermer", "إغلاق", "Tanca", "Închide", "Fechar", "Κλείσιμο"),
    "sign_in_first": ("Prima accedi al nodo.", "Sign in to the node first.", "Melde dich zuerst am Knoten an.",
                      "Primero inicia sesión en el nodo.", "Connecte-toi d'abord au nœud.", "سجّل الدخول إلى العقدة أولًا.",
                      "Primer inicia sessió al node.", "Mai întâi autentifică-te la nod.", "Primeiro entra no nó.",
                      "Συνδέσου πρώτα στον κόμβο."),
}

#: SU sheet fields, in the order of LANGS
FIELDS = {
    "d_stratigrafica": ("Definizione stratigrafica", "Stratigraphic definition", "Stratigraphische Definition", "Definición estratigráfica", "Définition stratigraphique", "التعريف الطبقي", "Definició estratigràfica", "Definiție stratigrafică", "Definição estratigráfica", "Στρωματογραφικός ορισμός"),
    "d_interpretativa": ("Definizione interpretativa", "Interpretative definition", "Interpretative Definition", "Definición interpretativa", "Définition interprétative", "التعريف التفسيري", "Definició interpretativa", "Definiție interpretativă", "Definição interpretativa", "Ερμηνευτικός ορισμός"),
    "descrizione": ("Descrizione", "Description", "Beschreibung", "Descripción", "Description", "الوصف", "Descripció", "Descriere", "Descrição", "Περιγραφή"),
    "interpretazione": ("Interpretazione", "Interpretation", "Interpretation", "Interpretación", "Interprétation", "التفسير", "Interpretació", "Interpretare", "Interpretação", "Ερμηνεία"),
    "colore": ("Colore", "Colour", "Farbe", "Color", "Couleur", "اللون", "Color", "Culoare", "Cor", "Χρώμα"),
    "consistenza": ("Consistenza", "Consistency", "Konsistenz", "Consistencia", "Consistance", "القوام", "Consistència", "Consistență", "Consistência", "Συνεκτικότητα"),
    "formazione": ("Formazione", "Formation", "Entstehung", "Formación", "Formation", "التكوّن", "Formació", "Formare", "Formação", "Σχηματισμός"),
    "modo_formazione": ("Modo di formazione", "Formation process", "Entstehungsweise", "Modo de formación", "Mode de formation", "طريقة التكوّن", "Mode de formació", "Mod de formare", "Modo de formação", "Τρόπος σχηματισμού"),
    "stato_di_conservazione": ("Stato di conservazione", "State of preservation", "Erhaltungszustand", "Estado de conservación", "État de conservation", "حالة الحفظ", "Estat de conservació", "Stare de conservare", "Estado de conservação", "Κατάσταση διατήρησης"),
    "periodo_iniziale": ("Periodo iniziale", "Initial period", "Anfangsperiode", "Periodo inicial", "Période initiale", "الفترة الأولى", "Període inicial", "Perioada inițială", "Período inicial", "Αρχική περίοδος"),
    "fase_iniziale": ("Fase iniziale", "Initial phase", "Anfangsphase", "Fase inicial", "Phase initiale", "المرحلة الأولى", "Fase inicial", "Faza inițială", "Fase inicial", "Αρχική φάση"),
    "periodo_finale": ("Periodo finale", "Final period", "Endperiode", "Periodo final", "Période finale", "الفترة الأخيرة", "Període final", "Perioada finală", "Período final", "Τελική περίοδος"),
    "fase_finale": ("Fase finale", "Final phase", "Endphase", "Fase final", "Phase finale", "المرحلة الأخيرة", "Fase final", "Faza finală", "Fase final", "Τελική φάση"),
    "attivita": ("Attività", "Activity", "Aktivität", "Actividad", "Activité", "النشاط", "Activitat", "Activitate", "Atividade", "Δραστηριότητα"),
    "struttura": ("Struttura", "Structure", "Struktur", "Estructura", "Structure", "البنية", "Estructura", "Structură", "Estrutura", "Κατασκευή"),
    "settore": ("Settore", "Sector", "Sektor", "Sector", "Secteur", "القطاع", "Sector", "Sector", "Setor", "Τομέας"),
    "quad_par": ("Quadrato/Parete", "Square/Wall", "Quadrat/Wand", "Cuadro/Pared", "Carré/Paroi", "المربع/الجدار", "Quadre/Paret", "Pătrat/Perete", "Quadrado/Parede", "Τετράγωνο/Τοίχος"),
    "ambient": ("Ambiente", "Room", "Raum", "Ambiente", "Pièce", "الحيّز", "Àmbit", "Încăpere", "Ambiente", "Χώρος"),
    "saggio": ("Saggio", "Excavation test", "Sondage", "Sondeo", "Sondage", "المجس", "Sondeig", "Sondaj", "Sondagem", "Τομή"),
    "scavato": ("Scavato", "Excavated", "Ausgegraben", "Excavado", "Fouillé", "محفور", "Excavat", "Săpat", "Escavado", "Ανασκαμμένο"),
    "anno_scavo": ("Anno di scavo", "Excavation year", "Grabungsjahr", "Año de excavación", "Année de fouille", "سنة التنقيب", "Any d'excavació", "Anul săpăturii", "Ano de escavação", "Έτος ανασκαφής"),
    "metodo_di_scavo": ("Metodo di scavo", "Excavation method", "Grabungsmethode", "Método de excavación", "Méthode de fouille", "طريقة التنقيب", "Mètode d'excavació", "Metoda de săpătură", "Método de escavação", "Μέθοδος ανασκαφής"),
    "schedatore": ("Schedatore", "Recorder", "Bearbeiter", "Responsable de la ficha", "Rédacteur de la fiche", "مُعِدّ البطاقة", "Responsable de la fitxa", "Autorul fișei", "Autor da ficha", "Συντάκτης δελτίου"),
    "data_schedatura": ("Data di schedatura", "Recording date", "Aufnahmedatum", "Fecha de registro", "Date d'enregistrement", "تاريخ التسجيل", "Data de registre", "Data înregistrării", "Data de registo", "Ημερομηνία καταγραφής"),
    "direttore_us": ("Direttore US", "SU director", "SE-Leiter", "Director UE", "Directeur US", "مدير الوحدة الطبقية", "Director UE", "Director US", "Diretor UE", "Διευθυντής ΣΜ"),
    "responsabile_us": ("Responsabile rielaborazione", "Revision responsible", "Verantwortlich für die Überarbeitung", "Responsable de la revisión", "Responsable de la révision", "المسؤول عن المراجعة", "Responsable de la revisió", "Responsabil revizie", "Responsável pela revisão", "Υπεύθυνος αναθεώρησης"),
    "inclusi": ("Inclusi", "Inclusions", "Einschlüsse", "Inclusiones", "Inclusions", "المحتويات", "Inclusions", "Incluziuni", "Inclusões", "Εγκλείσματα"),
    "campioni": ("Campioni", "Samples", "Proben", "Muestras", "Échantillons", "العيّنات", "Mostres", "Probe", "Amostras", "Δείγματα"),
    "documentazione": ("Documentazione", "Documentation", "Dokumentation", "Documentación", "Documentation", "التوثيق", "Documentació", "Documentație", "Documentação", "Τεκμηρίωση"),
    "osservazioni": ("Osservazioni", "Notes", "Bemerkungen", "Observaciones", "Observations", "ملاحظات", "Observacions", "Observații", "Observações", "Παρατηρήσεις"),
    "elem_datanti": ("Elementi datanti", "Dating elements", "Datierende Elemente", "Elementos datantes", "Éléments de datation", "عناصر التأريخ", "Elements datants", "Elemente de datare", "Elementos de datação", "Χρονολογικά στοιχεία"),
    "criteri_distinzione": ("Criteri di distinzione", "Distinction criteria", "Unterscheidungskriterien", "Criterios de distinción", "Critères de distinction", "معايير التمييز", "Criteris de distinció", "Criterii de distincție", "Critérios de distinção", "Κριτήρια διάκρισης"),
    "organici": ("Componenti organici", "Organic components", "Organische Bestandteile", "Componentes orgánicos", "Composants organiques", "المكوّنات العضوية", "Components orgànics", "Componente organice", "Componentes orgânicos", "Οργανικά συστατικά"),
    "inorganici": ("Componenti inorganici", "Inorganic components", "Anorganische Bestandteile", "Componentes inorgánicos", "Composants inorganiques", "المكوّنات غير العضوية", "Components inorgànics", "Componente anorganice", "Componentes inorgânicos", "Ανόργανα συστατικά"),
    "quota_min_usm": ("Quota minima", "Minimum elevation", "Mindesthöhe", "Cota mínima", "Altitude minimale", "الارتفاع الأدنى", "Cota mínima", "Cota minimă", "Cota mínima", "Ελάχιστο υψόμετρο"),
    "quota_max_usm": ("Quota massima", "Maximum elevation", "Höchsthöhe", "Cota máxima", "Altitude maximale", "الارتفاع الأقصى", "Cota màxima", "Cota maximă", "Cota máxima", "Μέγιστο υψόμετρο"),
}


def _pick(entry, code: str) -> str:
    i = LANGS.index(code) if code in LANGS else 1
    return entry[i] if i < len(entry) and entry[i] else entry[1]


def _buttons(code: str) -> dict:
    """The room window's own button names, so the text says what is on screen."""
    from .stratigraph_i18n import TEXTS as ROOM
    pick = lambda k: (ROOM.get(k) or {}).get(code) or (ROOM.get(k) or {}).get("en") or k
    return {"send": pick("send_site"), "pull": pick("pull"), "compare": pick("compare")}


def t(key: str, code: str = None, **values) -> str:
    code = code or lang()
    entry = TEXTS.get(key)
    text = _pick(entry, code) if entry else key
    if "{send}" in text or "{pull}" in text or "{compare}" in text:
        values = {**_buttons(code), **values}
    return text.format(**values) if values else text


def field(column: str, code: str = None) -> str:
    """The name of a us_table column in the language; an unknown column is
    shown as words («quota_relativa» → «Quota relativa»)."""
    entry = FIELDS.get(column)
    if entry:
        return _pick(entry, code or lang())
    words = str(column).replace("data.", "").replace("_", " ").strip()
    return words[:1].upper() + words[1:]
