# PyArchInit - Guida alla Configurazione

## Indice
1. [Introduzione](#introduzione)
2. [Accesso alla Configurazione](#accesso-alla-configurazione)
3. [Tab Parametri di Connessione](#tab-parametri-di-connessione)
4. [Tab Installazione DB](#tab-installazione-db)
5. [Tab Tool di Importazione](#tab-tool-di-importazione)
6. [Tab Graphviz](#tab-graphviz)
7. [Tab PostgreSQL](#tab-postgresql)
8. [Tab Help](#tab-help)
9. [Tab FTP to Lizmap](#tab-ftp-to-lizmap)
10. [Workspace Paradata (solo PostgreSQL)](#workspace-paradata-solo-postgresql)

---

## Introduzione

La finestra di configurazione di PyArchInit permette di impostare tutti i parametri necessari per il corretto funzionamento del plugin. Prima di iniziare a documentare uno scavo archeologico, e necessario configurare correttamente la connessione al database e i percorsi delle risorse.

<!-- VIDEO: Introduzione alla configurazione di PyArchInit -->
<!-- Inserire link YouTube o percorso video locale -->
> **Video Tutorial**: [Inserire link video introduzione configurazione]

---

## Accesso alla Configurazione

Per accedere alla configurazione:
1. Aprire QGIS
2. Menu **PyArchInit** → **Config**

Oppure dalla toolbar di PyArchInit cliccare sull'icona **Impostazioni**.

<!-- IMMAGINE: Screenshot menu accesso configurazione -->
![Accesso alla configurazione](images/01_configurazione/01_menu_config.png)
*Figura 1: Accesso alla finestra di configurazione dal menu PyArchInit*

<!-- IMMAGINE: Screenshot toolbar PyArchInit -->
![Toolbar PyArchInit](images/01_configurazione/02_toolbar_config.png)
*Figura 2: Icona configurazione nella toolbar*

---

## Tab Parametri di Connessione

Questa e la scheda principale per configurare la connessione al database.

<!-- IMMAGINE: Screenshot completo tab Parametri di Connessione -->
![Tab Parametri di Connessione](images/01_configurazione/03_tab_parametri_connessione.png)
*Figura 3: Tab Parametri di Connessione - Vista completa*

### Sezione DB Settings

| Campo | Descrizione |
|-------|-------------|
| **Database** | Selezionare il tipo di database: `sqlite` (locale) o `postgres` (server) |
| **Host** | Indirizzo del server PostgreSQL (es. `localhost` o IP del server) |
| **DBname** | Nome del database (es. `pyarchinit`) |
| **Port** | Porta di connessione (default: `5432` per PostgreSQL) |
| **User** | Nome utente per la connessione |
| **Password** | Password dell'utente |
| **SSL Mode** | Modalita SSL per PostgreSQL: `allow`, `prefer`, `require`, `disable` |

<!-- IMMAGINE: Screenshot sezione DB Settings -->
![DB Settings](images/01_configurazione/04_db_settings.png)
*Figura 4: Sezione DB Settings*

#### Scelta del Database

**SQLite/Spatialite** (Consigliato per uso singolo utente):
- Database locale, nessun server richiesto
- Ideale per progetti individuali o di piccole dimensioni
- Il file `.sqlite` viene salvato nella cartella `pyarchinit_DB_folder`

<!-- IMMAGINE: Screenshot configurazione SQLite -->
![Configurazione SQLite](images/01_configurazione/05_config_sqlite.png)
*Figura 5: Esempio configurazione per SQLite*

**PostgreSQL/PostGIS** (Consigliato per team):
- Database su server, accesso multi-utente
- Necessario avere PostgreSQL con estensione PostGIS installato
- Supporta la gestione utenti e permessi
- Ideale per progetti di grandi dimensioni con piu operatori

**Se il server non risponde** (spento, rete o VPN giù), pyArchInit aspetta al massimo **10 secondi**, poi dice che la connessione è fallita, invece di tenere QGIS fermo. Per una rete lenta il tempo si può alzare: in QGIS, **Impostazioni → Opzioni → Sistema → Ambiente**, aggiungi la variabile `PGCONNECT_TIMEOUT` con i secondi (per esempio `30`) e riavvia QGIS.

<!-- IMMAGINE: Screenshot configurazione PostgreSQL -->
![Configurazione PostgreSQL](images/01_configurazione/06_config_postgres.png)
*Figura 6: Esempio configurazione per PostgreSQL*

<!-- VIDEO: Come configurare la connessione al database -->
> **Video Tutorial**: [Inserire link video configurazione database]

### Sezione Path Settings

| Campo | Descrizione | Bottone |
|-------|-------------|---------|
| **Thumbnail path** | Percorso dove salvare le miniature delle immagini | `...` per sfogliare |
| **Image resize** | Percorso per le immagini ridimensionate | `...` per sfogliare |
| **Logo path** | Percorso del logo personalizzato per i report | `...` per sfogliare |

> **Al primo avvio i due percorsi si riempiono da soli.** pyArchInit crea
> `pyarchinit_Thumbnails_folder` (le miniature) e `pyarchinit_Resize_folder`
> (le immagini ridimensionate) dentro la cartella dei dati, scrive i due
> percorsi nei campi qui sopra e ci disegna le immagini dei media del
> database di esempio: **tre per record** su US, ceramica, reperti, tombe,
> strutture e UT. Sono segnaposto, e c'è scritto sopra — servono a vedere
> come la scheda mostra i media, non sono fotografie di scavo. **Se i due
> campi li hai già compilati tu non vengono toccati**, nemmeno se puntano a
> un `webdav://`.

<!-- IMMAGINE: Screenshot sezione Path Settings -->
![Path Settings](images/01_configurazione/07_path_settings.png)
*Figura 7: Sezione Path Settings*

#### Percorsi Remoti Supportati

PyArchInit supporta anche storage remoto:
- **Google Drive**: `gdrive://folder/path/`
- **Dropbox**: `dropbox://folder/path/`
- **Amazon S3**: `s3://bucket/path/`
- **Cloudinary**: `cloudinary://cloud_name/folder/`
- **WebDAV**: `webdav://server/path/`
- **HTTP/HTTPS**: `https://server/path/`

<!-- IMMAGINE: Screenshot configurazione storage remoto -->
![Storage Remoto](images/01_configurazione/08_remote_storage.png)
*Figura 8: Esempio configurazione storage remoto*

> **Configurazione dei media su WebDAV.** Per usare un server WebDAV come storage delle immagini:
>
> 1. **Credenziali** — finestra **Remote Storage Config**, tab **WebDAV**: inserisci *Username* e *Password*.
> 2. **Verify SSL** (nello stesso tab) — se il server usa un **certificato self-signed** (tipico dei server su indirizzo IP nudo o porta HTTPS non standard), imposta **"Verify SSL" → No (Self-signed certificates)**: con la verifica attiva su un server self-signed la connessione fallisce in modo silenzioso. Per server con certificato valido (es. Nextcloud/ownCloud) lascia **Yes (Verify certificates)**, che è il valore predefinito.
> 3. **Percorsi** — nei campi **Thumbnail path** e **Thumbnail resize** usa il formato `webdav://server:porta/cartella/` (es. `webdav://192.0.2.10:5006/pyarchinit_media/thumb_resize/`).
> 4. **Riavvia QGIS** dopo aver salvato, così le nuove impostazioni di storage vengono applicate.

### Cartella dati di pyArchInit 5 (`~/pyarchinit_5`)

pyArchInit 5 archivia tutti i propri dati di lavoro — `config.cfg`, database, esportazioni, backup, paradata e la cartella `bin/` con gli strumenti AI — in una cartella dedicata nella home dell'utente: **`~/pyarchinit_5/`**.

Questa è separata dal pyArchInit classico, che continua a usare **`~/pyarchinit/`**. Le due versioni quindi **non** condividono i dati, il che significa che è possibile eseguire pyArchInit 5 mentre la precedente installazione e i suoi database rimangono intatti.

**Primo avvio — copia dei dati esistenti.** La prima volta che pyArchInit 5 si avvia, se `~/pyarchinit_5` non esiste ancora ma è presente una precedente installazione `~/pyarchinit`, viene mostrata una finestra di dialogo che chiede se copiare la configurazione e i database nella nuova cartella:

- Scegli **Sì** per copiare `pyarchinit_DB_folder` (ovvero `config.cfg` e i database SQLite) in `~/pyarchinit_5`, così da poter continuare a lavorare subito con i dati esistenti.
- La **cartella `bin/` non viene copiata**, perché contiene asset AI di grandi dimensioni (ambienti virtuali SAM e pottery, modelli CLIP, indici FAISS, file con le chiavi API). Ricreali avviando di nuovo le relative funzioni AI, oppure copia manualmente `~/pyarchinit/bin` in `~/pyarchinit_5/bin`.
- Se scegli **No**, pyArchInit 5 crea semplicemente una nuova struttura di cartelle vuota, come in un'installazione pulita.

> **Novità 5.13.16-alpha — primo avvio più chiaro.**
> - La domanda "copiare configurazione e database nella nuova cartella `~/pyarchinit_5`?" ora compare sempre in primo piano, davanti a ogni finestra. Prima, soprattutto su Windows, poteva restare nascosta dietro QGIS o dietro lo splash e l'avvio sembrava bloccato. Rispondi **Sì** o **No** per proseguire.
> - Durante l'installazione dei pacchetti Python mancanti, lo splash di pyArchInit resta in primo piano con una barra di avanzamento che mostra il pacchetto n di N, la percentuale e il tempo trascorso. L'installazione può richiedere diversi minuti: non chiudere QGIS. Su Windows durante l'installazione non si aprono finestre di console.

> **Novità 5.13.17-alpha — QGIS 4 e più versioni di QGIS sullo stesso computer.**
> - I pacchetti Python di pyArchInit vengono installati con il Python della QGIS che si sta usando (per esempio Python 3.12 in QGIS 4). Prima, con QGIS 3 e QGIS 4 installati insieme su macOS, venivano installati per il Python di QGIS 3 e QGIS 4 si fermava con l'errore `No module named 'psycopg2._psycopg'`.
> - Se la cartella del plugin contiene pacchetti installati per un altro Python (per esempio un profilo di QGIS 3 copiato in QGIS 4), all'avvio pyArchInit li sposta nella cartella `ext_libs_cp39` (il nome indica la versione di Python) e reinstalla quelli che servono: la prima volta può richiedere alcuni minuti, con l'avanzamento sullo splash. Il messaggio compare nel pannello dei log di QGIS, scheda "PyArchInit".
> - Le cartelle `ext_libs_cp…` si possono eliminare. Se si usa lo stesso plugin da due versioni di QGIS, pyArchInit rimette al suo posto quella giusta invece di reinstallare.

**Posizione personalizzata (avanzato).** Per usare una cartella dati diversa, imposta la variabile d'ambiente `PYARCHINIT_HOME` prima di avviare QGIS; quando impostata, sostituisce il percorso predefinito `~/pyarchinit_5`.

### Sezione Experimental

| Campo | Descrizione |
|-------|-------------|
| **Experimental** | Attiva funzionalita sperimentali (`Si`/`No`) |

### Sezione Attivazione Sito

| Campo | Descrizione |
|-------|-------------|
| **Attiva query sito** | Seleziona il sito attivo per filtrare i dati nelle schede |

Questa opzione e fondamentale quando si lavora con piu siti archeologici nello stesso database. Selezionando un sito, tutte le schede mostreranno solo i dati relativi a quel sito.

<!-- IMMAGINE: Screenshot selezione sito attivo -->
![Selezione Sito](images/01_configurazione/09_selezione_sito.png)
*Figura 9: Selezione del sito attivo*

### Bottoni Azione

| Bottone | Funzione |
|---------|----------|
| **Salva i parametri** | Salva tutte le impostazioni configurate |
| **Aggiorna DB** | Aggiorna lo schema del database esistente senza perdere dati |

### Funzioni di Allineamento Database

| Bottone | Descrizione |
|---------|-------------|
| **Allinea Postgres** | Allinea e aggiorna la struttura del database PostgreSQL |
| **Allinea Spatialite** | Allinea e aggiorna la struttura del database SQLite |
| **EPSG code** | Inserire il codice EPSG del sistema di riferimento del database |

<!-- IMMAGINE: Screenshot bottoni allineamento -->
![Allineamento Database](images/01_configurazione/10_allineamento_db.png)
*Figura 10: Bottoni per l'allineamento del database*

### Summary (Riepilogo)

La sezione Summary mostra un riepilogo delle impostazioni correnti in formato HTML.

<!-- IMMAGINE: Screenshot sezione Summary -->
![Summary](images/01_configurazione/11_summary.png)
*Figura 11: Sezione Summary con riepilogo configurazione*

---

## Tab Installazione DB

Questa scheda permette di creare un nuovo database da zero.

<!-- IMMAGINE: Screenshot completo tab Installazione DB -->
![Tab Installazione DB](images/01_configurazione/12_tab_installazione_db.png)
*Figura 12: Tab Installazione DB - Vista completa*

<!-- VIDEO: Come installare un nuovo database -->
> **Video Tutorial**: [Inserire link video installazione database]

### Installa il database (PostgreSQL/PostGIS)

| Campo | Descrizione |
|-------|-------------|
| **host** | Indirizzo del server (default: `localhost`) |
| **port (5432)** | Porta del server PostgreSQL |
| **user** | Utente con permessi di creazione database (es. `postgres`) |
| **password** | Password dell'utente |
| **db name** | Nome del nuovo database (default: `pyarchinit`) |
| **Seleziona SRID** | Sistema di riferimento spaziale (es. `4326` per WGS84, `32632` per UTM 32N) |

<!-- IMMAGINE: Screenshot installazione PostgreSQL -->
![Installazione PostgreSQL](images/01_configurazione/13_install_postgres.png)
*Figura 13: Form installazione database PostgreSQL*

**Bottone Installa**: Crea il database con tutte le tabelle necessarie.

### Installa il database (SpatiaLite)

| Campo | Descrizione |
|-------|-------------|
| **db name** | Nome del file database (default: `pyarchinit`) |
| **Seleziona SRID** | Sistema di riferimento spaziale |

<!-- IMMAGINE: Screenshot installazione SQLite -->
![Installazione SQLite](images/01_configurazione/14_install_sqlite.png)
*Figura 14: Form installazione database SQLite*

**Bottone Installa**: Crea il database SQLite locale.

### SRID Comuni in Italia

| SRID | Descrizione |
|------|-------------|
| 4326 | WGS 84 (coordinate geografiche) |
| 32632 | WGS 84 / UTM zone 32N (Nord Italia) |
| 32633 | WGS 84 / UTM zone 33N (Centro-Sud Italia) |
| 3003 | Monte Mario / Italy zone 1 (Gauss-Boaga Ovest) |
| 3004 | Monte Mario / Italy zone 2 (Gauss-Boaga Est) |

<!-- IMMAGINE: Mappa zone UTM Italia -->
![Zone UTM Italia](images/01_configurazione/15_zone_utm_italia.png)
*Figura 15: Mappa delle zone UTM in Italia*

---

## Tab Tool di Importazione

Questa scheda permette di importare dati da altri database o file CSV.

<!-- IMMAGINE: Screenshot completo tab Tool di Importazione -->
![Tab Tool Importazione](images/01_configurazione/16_tab_importazione.png)
*Figura 16: Tab Tool di Importazione - Vista completa*

<!-- VIDEO: Come importare dati da un altro database -->
> **Video Tutorial**: [Inserire link video importazione dati]

### Sezione Importazione Dati

#### Database Sorgente (Risorsa)

| Campo | Descrizione |
|-------|-------------|
| **Database** | Tipo database sorgente (`sqlite` o `postgres`) |
| **Host/Port/Username/Password** | Credenziali per PostgreSQL sorgente |
| **...** | Seleziona file SQLite sorgente |

<!-- IMMAGINE: Screenshot database sorgente -->
![Database Sorgente](images/01_configurazione/17_db_sorgente.png)
*Figura 17: Configurazione database sorgente*

#### Database Destinazione

| Campo | Descrizione |
|-------|-------------|
| **Database** | Tipo database destinazione |
| **Host/Port/Username/Password** | Credenziali per PostgreSQL destinazione |
| **...** | Seleziona file SQLite destinazione |

<!-- IMMAGINE: Screenshot database destinazione -->
![Database Destinazione](images/01_configurazione/18_db_destinazione.png)
*Figura 18: Configurazione database destinazione*

### Tabelle Disponibili per Import

| Tabella | Descrizione |
|---------|-------------|
| SITE | Siti archeologici |
| US | Unita Stratigrafiche |
| PERIODIZZAZIONE | Periodizzazione e fasi |
| INVENTARIO_MATERIALI | Inventario reperti |
| TMA | Tabelle Materiali Archeologici |
| TMA_MATERIALI | Materiali TMA |
| POTTERY | Ceramica |
| STRUTTURA | Strutture |
| TOMBA | Tombe |
| PYARCHINIT_THESAURUS_SIGLE | Thesaurus sigle |
| SCHEDAIND | Schede individui antropologici |
| DETSESSO | Determinazione sesso |
| DETETA | Determinazione eta |
| ARCHEOZOOLOGY | Dati archeozoologici |
| CAMPIONI | Campioni |
| DOCUMENTAZIONE | Documentazione |
| MEDIA | File media |
| MEDIA_THUMB | Miniature media |
| MEDIATOENTITY | Relazioni media-entita |
| UT | Unita Topografiche |
| INVENTARIO_LAPIDEI | Inventario dei lapidei |
| PDF_ADMINISTRATOR | Amministrazione PDF |
| FAUNA | Fauna |
| PERSONALE | Personale di cantiere |
| PRESENZE | Presenze |
| ATTREZZATURE | Attrezzature |
| BUDGET | Budget |
| COMPUTO_METRICO | Computo metrico |
| ALL | **Tutto il database**: tutte le tabelle e tutte le geometrie in un colpo solo |

### Opzioni di Import

| Opzione | Descrizione |
|---------|-------------|
| **Replace** | Sostituisce i record esistenti |
| **Ignore** | Ignora i duplicati |
| **Abort** | Interrompe in caso di errore |
| **Apply Constraints** | Applica vincoli di unicita al thesaurus |

<!-- IMMAGINE: Screenshot opzioni import -->
![Opzioni Import](images/01_configurazione/19_opzioni_import.png)
*Figura 19: Opzioni di importazione*

### Esportare un sito in em.json (Extended Matrix)

Dal menu **pyArchInit → Extended Matrix → Esporta sito in em.json…** si porta un intero sito nel formato di lavoro dell'Extended Matrix, quello che **EMStudio** apre nativamente.

Cosa aspettarsi:

- pyArchInit elenca i siti del database: se ne sceglie **uno**;
- il file nasce in `pyarchinit_EM_folder` dentro la cartella dati del plugin, col nome del sito (qualunque alfabeto: `Al-Khutm.em.json`, `Scavo_archeologico.em.json`);
- prima di consegnarlo, pyArchInit **rilegge il file**: un export che non rilegge uguale non viene dato;
- alla fine chiede se **aprirlo subito in EMStudio**; se EMStudio non è installato, pyArchInit dice dov'è il file e **offre di installarlo adesso** (vedi il paragrafo seguente).

Nel file c'è soltanto il sito scelto, e ogni unità vi arriva per quello che è:

- **solo le righe di quel sito**: in un database con più siti, la documentazione e i periodi degli altri siti non finiscono più nell'export;
- **ogni unità col tipo che dichiara**: le unità virtuali restano virtuali, gli special find e le continuità restano se stessi, così EMStudio disegna il simbolo giusto invece di fare di tutto uno strato;
- **i paradati viaggiano come paradati**, non come unità stratigrafiche;
- una **colonna vuota** della scheda non diventa più una proprietà vuota nel grafo.

Quello che il pannello **«Vedi la matrice»** disegna è esattamente quello che c'è nel file: guardarlo è il modo più rapido di controllare l'export prima di mandarlo in EMStudio o in una stanza.

> **Nota**: il GraphML resta solo come **import una tantum da yEd**; per guardare e validare il matrix il formato è em.json.

### Installare EMStudio dal menu

**EMStudio** è il visore dell'Extended Matrix: un programma a parte del progetto Extended Matrix (licenza GPL-3). pyArchInit non lo contiene — lo **scarica e lo avvia**, quando glielo si chiede.

Con **pyArchInit → Extended Matrix → Installa EMStudio…**:

1. pyArchInit legge le release ufficiali di EMStudio e **sceglie il pacchetto per questo computer** (macOS Apple Silicon, Windows, Linux);
2. prima di scaricare mostra una finestra con **versione, nome del file, dimensione, indirizzo da cui scarica e cartella di destinazione** — `<cartella dati di pyArchInit>/tools/EMStudio` — e aspetta un sì;
3. a scaricamento finito **verifica l'impronta sha256** dichiarata dalla release: un file che non corrisponde non viene installato;
4. su macOS **togliere la quarantena** fa parte dell'installazione: la build non è firmata da Apple e senza questo passaggio il sistema direbbe che l'applicazione è «danneggiata»;
5. alla fine indica dove è stato installato. Se EMStudio c'era già, chiede se scaricare di nuovo l'ultima versione.

Se l'esportazione in em.json non trova EMStudio, **propone di installarlo lì per lì** e poi apre il file.

> **Limite noto**: la release di oggi non pubblica un pacchetto per i **Mac Intel**. In quel caso pyArchInit lo dice e indica la pagina delle release (github.com/ExtendedMatrix/EMStudio/releases), da cui scaricarlo a mano.

### Vedere la matrice dentro QGIS

Dal menu **pyArchInit → Extended Matrix → Vedi la matrice…** la matrice di un sito si disegna in un **pannello agganciato a destra** della finestra di QGIS. Non serve EMStudio, non serve un nodo StratiGraph, non serve accedere a niente e non serve internet: pyArchInit esporta l'em.json del sito in `pyarchinit_EM_folder` — lo stesso file di «Esporta sito in em.json…» e di EMStudio — e lo disegna. Dalla 5.13.106-alpha il riquadro a destra ha due schede, **Unità** e **Narrativa**: la seconda fa scrivere a un'AI la storia del sito (vedi il Tutorial 36, §10).

Cosa aspettarsi:

- si sceglie il **sito** da un elenco; il pannello si apre con la matrice già adattata alla finestra e, in alto, una riga che dice **quante unità, quante epoche e quanti rapporti** sono stati disegnati;
- il disegno ha **una fascia orizzontale per ogni periodo/fase**, la **più recente in cima**, ciascuna col suo nome, i suoi anni e il suo colore;
- ogni unità sta nella fascia del periodo in cui è nata, e dentro la fascia è la stratigrafia a decidere il livello: **quello che copre sta sopra quello che è coperto**;
- ogni unità è disegnata con la **simbologia dell'Extended Matrix**, quella delle regole s3dgraphy (vedi la tabella);
- la **rotella del mouse** ingrandisce e rimpicciolisce, un **doppio clic** rimette tutta la matrice nella finestra (come il pulsante **Adatta**), un **clic su un'unità** ne mostra la scheda nel riquadro a destra: definizione, interpretazione, periodo e fase, datazione, area, struttura;
- sotto la scheda compaiono i **media legati a quella US**: le anteprime delle foto, con il loro nome. Se le immagini stanno su un archivio remoto le anteprime non si scaricano da sole — un pulsante **Carica le anteprime** le chiede, perché ognuna è una richiesta in rete;
- il pulsante **Zoom sulla geometria** inquadra sulla mappa la pianta dell'unità. Si accende solo per le unità che sono righe della scheda US (un nodo di continuità o un documento non ha una geometria), e cerca fra i **layer già caricati**, senza aggiungerne di nuovi. Dalla 5.13.110-alpha, fra quelli che sanno riconoscere l'unità vince prima la **precisione dei campi** (l'`id_us` della vista US, poi i campi `sito`/`area`/`us` della scheda, poi quelli dei disegni `scavo_s`/`area_s`/`us_s`), a pari campi la **geometria più piena** (poligoni, poi linee, poi punti: così la vista delle quote, che porta gli stessi campi della vista US, non vince anche se sta in cima alla legenda) e solo a parità di tutto l'ordine della legenda. Se nessun layer caricato porta i campi per riconoscere l'unità, o se la pianta non è stata disegnata, il pannello lo dice invece di non fare niente.

| Unità | Simbolo |
|---|---|
| US — unità stratigrafica | rettangolo |
| USVs — unità virtuale strutturale | parallelogramma blu |
| USVn — unità virtuale non strutturale | esagono verde |
| SF — reperto particolare (special find) | ottagono oliva |
| BR / CON — continuità | rombo nero |
| Estrattore | pentagono |
| Combinatore | esagono tratteggiato |
| Documento | ellisse |
| Proprietà | cerchio tratteggiato |

**Salva SVG…** e **Salva PNG…** salvano il disegno dove si vuole. L'**SVG è vettoriale**: si apre in un browser o in Inkscape, si ingrandisce quanto serve senza sfocare e si stampa a qualsiasi misura, poster compresi.

La stessa matrice si apre anche dalla finestra **«Export Extended Matrix»** della Scheda US: il pulsante **«Vedi la matrice»**, accanto ad **«Apri in EMStudio»**, si accende dopo un'esportazione em.json riuscita e disegna il file appena esportato.

> **Nota**: su un sito molto grande il pannello lo dice da sé, con un avviso nella barra dei messaggi di QGIS, e consiglia di **salvare l'SVG e guardarlo fuori da QGIS**: navigare a schermo un disegno di migliaia di unità è lento.

> **Nota**: la matrice si disegna anche quando lo scavo non è in ordine. I rapporti che puntano a un paradato restano nel disegno, e le unità il cui livello non si riesce a decidere perché i rapporti contengono un giro chiuso vengono disegnate comunque: il pannello non rifiuta uno scavo vero.

### Consegnare un sito a una stanza StratiGraph

Dal menu **pyArchInit → Extended Matrix → Consegna sito alla stanza…** le US di un sito viaggiano verso una **stanza** di un nodo StratiGraph (REST, una consegna per volta — non serve restare collegati).

Cosa aspettarsi:

- si sceglie il **sito**, poi la finestra chiede **nodo** (es. `http://127.0.0.1:8020`; per un nodo istituzionale `https://nodo.ente.it/em` — se si scrive la radice, `/em` viene trovato da solo), **stanza** e, solo se il nodo lo esige, un **token** (meglio nella variabile d'ambiente `STRATIGRAPH_TOKEN`: non viene mai salvato);
- l'esito è una frase: *«129 applicate su 129»* alla prima consegna; alla seconda *«44 applicate su 129, 85 già presenti»* — **le ripetizioni non duplicano nulla**: i nodi si fondono, gli archi già noti tornano come «già presenti»;
- le righe che non possono diventare unità della stanza (documenti, estrattori, proprietà) sono elencate in *Mostra dettagli*, mai inventate;
- **chi firma è chi consegna**: l'autore lo scrive il nodo dall'identità verificata, non il payload.

Con **Extended Matrix → Apri il nodo (stanze)…** la stanza si apre **dentro pyArchInit** (pannello laterale): si usa Qt WebEngine se il profilo QGIS ce l'ha, altrimenti Qt WebKit, che QGIS 3 spedisce ancora — così il pannello resta dentro QGIS anche dove WebEngine manca, e il browser esterno resta l'ultimo ripiego. Con una stanza configurata si apre direttamente la sua pagina, senza si apre la porta del nodo con tutte le stanze.

### Migrare tutto il database in un colpo solo

Per travasare un intero database in un altro — da SQLite a PostgreSQL, da PostgreSQL a SQLite, o fra due database dello stesso tipo — non serve ripetere l'operazione tabella per tabella: basta scegliere **ALL** nell'elenco delle tabelle e premere **Import**.

Vengono copiate **44 tabelle**: tutte le schede (compresi budget, personale, presenze, attrezzature, computo metrico, inventario lapidei, archeozoologia, determinazione sesso ed eta) **e tutte le geometrie** (US, USM, quote, siti, sezioni, documentazione, reperti, individui, campionature, tombe, strutture, linee di riferimento, ripartizioni spaziali).

Cosa aspettarsi:

- **Prima di cominciare**, se il database di destinazione contiene gia dei dati, pyArchInit lo dice e mostra quali tabelle e quante righe: dove non c'e un vincolo di unicita i record verrebbero sommati a quelli presenti. Si puo annullare.
- **Durante**, la barra di avanzamento indica la tabella in corso.
- **Alla fine**, una sola finestra riepiloga quante righe sono passate per ogni tabella; il pulsante *Mostra dettagli* elenca anche quello che non e passato e perche.

Alcune accortezze che il programma prende da solo:

- un database SQLite appena creato dal template registra le geometrie senza sistema di riferimento e le rifiuterebbe tutte: se la tabella di destinazione e vuota, la colonna viene registrata con l'SRID dei dati che stanno arrivando;
- i campi numerici lasciati vuoti diventano nulli, perche PostgreSQL non accetta una stringa vuota in una colonna numerica;
- **in un database di destinazione vuoto gli identificativi dei record vengono conservati**, cosi i collegamenti (miniature, media, relazioni con le US) continuano a funzionare.

> **Nota**: utenti, ruoli, permessi e registri di accesso **non** vengono migrati: appartengono all'installazione e contengono le password.

### Import Geometrie

| Layer | Descrizione |
|-------|-------------|
| PYSITO_POLYGON | Poligoni dei siti |
| PYSITO_POINT | Punti dei siti |
| PYUS | Unita Stratigrafiche |
| PYUSM | Unita Stratigrafiche Murarie |
| PYQUOTE | Quote |
| PYQUOTEUSM | Quote USM |
| PYUS_NEGATIVE | US negative |
| PYSTRUTTURE | Strutture |
| PYREPERTI | Reperti |
| PYINDIVIDUI | Individui |
| PYCAMPIONI | Campioni |
| PYTOMBA | Tombe |
| PYSEZIONI | Sezioni |
| PYDOCUMENTAZIONE | Documentazione |
| PYLINEERIFERIMENTO | Linee di riferimento |
| PYRIPARTIZIONI_SPAZIALI | Ripartizioni spaziali |

<!-- IMMAGINE: Screenshot import geometrie -->
![Import Geometrie](images/01_configurazione/20_import_geometrie.png)
*Figura 20: Selezione layer per import geometrie*

### Bottoni

| Bottone | Funzione |
|---------|----------|
| **Import Table** | Importa i dati della tabella selezionata |
| **Import Geometry** | Importa le geometrie selezionate |
| **Converti db to spatialite** | Converte da PostgreSQL a SQLite |
| **Converti db to postgres** | Converte da SQLite a PostgreSQL |

---

## Tab Graphviz

Graphviz e necessario per generare i diagrammi del Matrix di Harris.

<!-- IMMAGINE: Screenshot tab Graphviz -->
![Tab Graphviz](images/01_configurazione/21_tab_graphviz.png)
*Figura 21: Tab Graphviz*

### Configurazione

| Campo | Descrizione |
|-------|-------------|
| **Percorso bin** | Percorso alla cartella `/bin` di Graphviz |
| **...** | Sfoglia per selezionare la cartella |
| **Salva** | Salva il percorso nella variabile d'ambiente PATH |

### Installazione Graphviz

**Windows**: Scaricare da https://graphviz.org/download/ e installare

<!-- IMMAGINE: Screenshot download Graphviz Windows -->
![Download Graphviz](images/01_configurazione/22_graphviz_download.png)
*Figura 22: Pagina download Graphviz*

**macOS**:
```bash
brew install graphviz
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install graphviz
```

Se Graphviz e gia installato correttamente nel PATH di sistema, i campi saranno disabilitati automaticamente.

<!-- VIDEO: Installazione e configurazione Graphviz -->
> **Video Tutorial**: [Inserire link video Graphviz]

---

## Tab PostgreSQL

Configurazione del percorso di PostgreSQL per operazioni avanzate.

<!-- IMMAGINE: Screenshot tab PostgreSQL -->
![Tab PostgreSQL](images/01_configurazione/23_tab_postgresql.png)
*Figura 23: Tab PostgreSQL*

| Campo | Descrizione |
|-------|-------------|
| **Percorso bin** | Percorso alla cartella `/bin` di PostgreSQL |
| **...** | Sfoglia per selezionare la cartella |
| **Salva** | Salva il percorso nella variabile d'ambiente PATH |

Necessario per operazioni come dump/restore del database.

---

## Tab Help

Contiene risorse di aiuto e documentazione.

<!-- IMMAGINE: Screenshot tab Help -->
![Tab Help](images/01_configurazione/24_tab_help.png)
*Figura 24: Tab Help*

### Link Utili

| Risorsa | Descrizione |
|---------|-------------|
| **Video Tutorial** | Link ai video tutorial su YouTube |
| **Documentazione Online** | https://pyarchinit.github.io/pyarchinit_doc/index.html |
| **Facebook** | Pagina UnaQuantum |

### WebView

Area per visualizzare contenuti di help direttamente nel plugin.

---

## Tab FTP to Lizmap

Permette di pubblicare i dati su un server Lizmap per la visualizzazione web.

<!-- IMMAGINE: Screenshot tab FTP to Lizmap -->
![Tab FTP Lizmap](images/01_configurazione/25_tab_ftp_lizmap.png)
*Figura 25: Tab FTP to Lizmap*

<!-- VIDEO: Come pubblicare su Lizmap -->
> **Video Tutorial**: [Inserire link video Lizmap]

### Parametri di Connessione FTP

| Campo | Descrizione |
|-------|-------------|
| **ip address** | Indirizzo IP del server FTP |
| **Port** | Porta FTP (default: 21) |
| **User** | Nome utente FTP |
| **Password** | Password FTP |

### Operazioni Disponibili

| Bottone | Funzione |
|---------|----------|
| **Connect** | Connetti al server FTP |
| **Disconnect** | Disconnetti dal server |
| **Change directory** | Cambia directory corrente |
| **Create Directory** | Crea una nuova directory |
| **Upload file** | Carica un file sul server |
| **Download file** | Scarica un file dal server |
| **Delete file** | Elimina un file |
| **Delete directory** | Elimina una directory |

### Status

| Campo | Descrizione |
|-------|-------------|
| **Status connection** | Stato della connessione corrente |
| **Dialog List** | Lista dei file/directory nella posizione corrente |
| **Input** | Campo per inserire nomi file/directory |

---

## Tab Rust Acceleration

pyArchInit contiene un modulo nativo scritto in Rust (`pyarchinit_core`) che rende più veloci due calcoli:

- **heatmap delle UT**: l'interpolazione IDW è da 5 a 30 volte più rapida (di più con pochi punti);
- **esportazione del matrix di Harris**: la riduzione transitiva si fa dentro QGIS, senza lanciare `tred` di Graphviz (10.000 US in pochi centesimi di secondo).

Il modulo è già incluso nel plugin per Windows, Linux (x86_64 e ARM) e macOS (Intel e Apple Silicon): non c'è niente da installare. La scheda mostra lo stato (**Installed**, con il file usato, oppure **Not installed** con il motivo) e la piattaforma. La casella **Enable Rust acceleration** lo accende o lo spegne, con effetto immediato.

Senza Rust il plugin usa il codice Python equivalente e dà gli stessi risultati, solo più lentamente. L'ordine stratigrafico resta sempre in Python: lì è più veloce di Rust.

---

## Workspace Paradata (solo PostgreSQL)

Nel **Tab DB Sync** della finestra di configurazione e disponibile la sezione **Paradata Workspace**, che permette di personalizzare la directory in cui vengono salvati i file `paradata_<sito>.graphml` e `groups_<sito>.graphml` quando si lavora con un database PostgreSQL.

> **Solo PostgreSQL**: gli utenti SQLite non sono interessati da questa impostazione. Con SQLite i file paradata vengono comunque salvati accanto al file `.sqlite` (comportamento legacy, byte-identical).

### Percorso predefinito

Senza override, il percorso usato e:

```
~/pyarchinit_5/pyarchinit_DB_folder/<host>_<port>_<dbname>/<sito>/
```

Esempio: `~/pyarchinit_5/pyarchinit_DB_folder/localhost_5432_pyarchinit/Volterra/`

È la cartella dei dati di pyArchInit 5; il campo vuoto la mostra come suggerimento.

### Personalizzare il percorso

- **Browse...** apre un file dialog per selezionare una directory. Il percorso viene salvato immediatamente nelle QSettings di QGIS.
- E possibile anche **digitare** il percorso direttamente nel campo di testo: il valore viene persistito quando si esce dal campo (signal `editingFinished`). Lasciandolo vuoto si rimuove l'override.
- **Reset** cancella il campo, rimuove la chiave dalle QSettings e ripristina il percorso predefinito, `~/pyarchinit_5/pyarchinit_DB_folder` (prima della 5.13.124-alpha tornava per errore alla cartella di pyArchInit 4, `~/pyarchinit`).

### Catena di risoluzione (chi vince)

Dentro QGIS il percorso effettivo si decide così:

1. **Paradata Workspace** di questa sezione (QSettings `pyarchinit/paradata_workspace`), se è impostato.
2. La **variabile d'ambiente `PYARCHINIT_WORKSPACE_DIR`**, se era già impostata prima di avviare QGIS (utile per script CI/test).
3. Il **default** `~/pyarchinit_5/pyarchinit_DB_folder/`, che segue la cartella dei dati (`PYARCHINIT_HOME`, se è impostata).

Fuori da QGIS (script, test, riga di comando) conta solo la variabile d'ambiente, e gli script di pyArchInit la impostano da soli sulla cartella dei dati. I valori vuoti vengono saltati.

### Quando ha effetto

Le modifiche sono **immediate**: il prossimo accesso a ParadataStore / GroupStore (es. salvataggio di paradata su una scheda US o export di una Matrix) usa il nuovo percorso. **Non serve riavviare QGIS.**

### Casi d'uso

- **Network drive condiviso**: puntare il workspace a un percorso di rete (es. `/Volumes/team/pyarchinit_workspace`) per condividere paradata tra utenti su un PostgreSQL centralizzato.
- **Backup separato**: tenere i file paradata fuori dalla home per facilitare backup dedicati.
- **Test isolati**: usare `PYARCHINIT_WORKSPACE_DIR` in script di test per non sporcare il workspace di default.

---

## Funzioni Amministratore (Solo PostgreSQL)

Se connessi come amministratore, appare una sezione aggiuntiva:

<!-- IMMAGINE: Screenshot funzioni amministratore -->
![Funzioni Admin](images/01_configurazione/26_funzioni_admin.png)
*Figura 26: Sezione Funzioni Amministratore*

### Gestione Utenti e Permessi
Permette di creare, modificare ed eliminare utenti con diversi livelli di accesso.

<!-- IMMAGINE: Screenshot gestione utenti -->
![Gestione Utenti](images/01_configurazione/27_gestione_utenti.png)
*Figura 27: Dialog gestione utenti*

### Monitor Attivita Real-Time
Visualizza in tempo reale le attivita sul database e gli utenti connessi.

<!-- IMMAGINE: Screenshot monitor attivita -->
![Monitor Attivita](images/01_configurazione/28_monitor_attivita.png)
*Figura 28: Monitor attivita in tempo reale*

### Aggiorna Schema Database
Applica aggiornamenti allo schema senza perdere dati.

### Applica Sistema Concorrenza
Aggiunge il sistema di controllo concorrenza per evitare conflitti di modifica.

---

## Advance Setting (Comparazione Database)

Nella parte superiore della scheda principale, c'e una sezione per confrontare database SQLite:

<!-- IMMAGINE: Screenshot advance settings -->
![Advance Settings](images/01_configurazione/29_advance_settings.png)
*Figura 29: Sezione Advance Settings*

| Opzione | Descrizione |
|---------|-------------|
| **--schema** | Confronta solo lo schema |
| **--summary** | Mostra un riepilogo |
| **--changeset FILE** | Genera un file con le modifiche |

| Bottone | Funzione |
|---------|----------|
| **Convert** | Converte in Spatialite v5 |
| **Converti in Spatialite v5** | Aggiorna formato database |
| **Confronta db** | Confronta due database |

---

## Workflow Consigliato per Nuovo Progetto

<!-- VIDEO: Workflow completo configurazione nuovo progetto -->
> **Video Tutorial**: [Inserire link video workflow completo]

1. **Aprire la Configurazione** dal menu PyArchInit

<!-- IMMAGINE: Step 1 -->
![Workflow Step 1](images/01_configurazione/30_workflow_step1.png)
*Figura 30: Step 1 - Apertura configurazione*

2. **Scegliere il tipo di database** (SQLite per uso singolo, PostgreSQL per team)

<!-- IMMAGINE: Step 2 -->
![Workflow Step 2](images/01_configurazione/31_workflow_step2.png)
*Figura 31: Step 2 - Scelta tipo database*

3. **Tab Installazione DB**: Creare un nuovo database con il SRID appropriato

<!-- IMMAGINE: Step 3 -->
![Workflow Step 3](images/01_configurazione/32_workflow_step3.png)
*Figura 32: Step 3 - Installazione database*

4. **Tab Parametri di Connessione**: Configurare i parametri di connessione

<!-- IMMAGINE: Step 4 -->
![Workflow Step 4](images/01_configurazione/33_workflow_step4.png)
*Figura 33: Step 4 - Configurazione parametri*

5. **Impostare i percorsi** per thumbnail, resize e logo

<!-- IMMAGINE: Step 5 -->
![Workflow Step 5](images/01_configurazione/34_workflow_step5.png)
*Figura 34: Step 5 - Impostazione percorsi*

6. **Salvare i parametri**

<!-- IMMAGINE: Step 6 -->
![Workflow Step 6](images/01_configurazione/35_workflow_step6.png)
*Figura 35: Step 6 - Salvataggio parametri*

7. **Testare la connessione** aprendo una scheda qualsiasi (es. Sito)

<!-- IMMAGINE: Step 7 -->
![Workflow Step 7](images/01_configurazione/36_workflow_step7.png)
*Figura 36: Step 7 - Test connessione con scheda Sito*

---

## Risoluzione Problemi Comuni

### Errore di connessione PostgreSQL

<!-- IMMAGINE: Screenshot errore connessione -->
![Errore Connessione](images/01_configurazione/37_errore_connessione.png)
*Figura 37: Esempio errore di connessione*

- Verificare che il server PostgreSQL sia avviato
- Controllare host, porta e credenziali
- Verificare che l'estensione PostGIS sia installata

### Database SQLite non trovato
- Verificare che il file esista nella cartella `pyarchinit_DB_folder`
- Controllare i permessi di lettura/scrittura

### Graphviz non funziona
- Verificare l'installazione di Graphviz
- Impostare manualmente il percorso nella tab Graphviz
- Riavviare QGIS dopo la configurazione

### Immagini non visualizzate
- Verificare i percorsi Thumbnail path e Image resize
- Controllare che le cartelle esistano e siano accessibili

---

## Note Tecniche

- Le impostazioni sono salvate nelle QgsSettings di QGIS
- Il database predefinito e `Home/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite`
- I log di debug sono salvati in `[TEMP]/pyarchinit_debug.log`
- La variabile d'ambiente `PYARCHINIT_HOME` punta alla cartella `pyarchinit` installata nella Home dell'utente

---

## Lista Immagini da Inserire

Per completare questa documentazione, inserire le seguenti immagini nella cartella `images/01_configurazione/`:

| Nome File | Descrizione |
|-----------|-------------|
| `01_menu_config.png` | Screenshot menu accesso configurazione |
| `02_toolbar_config.png` | Screenshot toolbar PyArchInit |
| `03_tab_parametri_connessione.png` | Tab Parametri di Connessione completo |
| `04_db_settings.png` | Sezione DB Settings |
| `05_config_sqlite.png` | Esempio configurazione SQLite |
| `06_config_postgres.png` | Esempio configurazione PostgreSQL |
| `07_path_settings.png` | Sezione Path Settings |
| `08_remote_storage.png` | Configurazione storage remoto |
| `09_selezione_sito.png` | Selezione sito attivo |
| `10_allineamento_db.png` | Bottoni allineamento database |
| `11_summary.png` | Sezione Summary |
| `12_tab_installazione_db.png` | Tab Installazione DB completo |
| `13_install_postgres.png` | Form installazione PostgreSQL |
| `14_install_sqlite.png` | Form installazione SQLite |
| `15_zone_utm_italia.png` | Mappa zone UTM Italia |
| `16_tab_importazione.png` | Tab Tool Importazione completo |
| `17_db_sorgente.png` | Configurazione database sorgente |
| `18_db_destinazione.png` | Configurazione database destinazione |
| `19_opzioni_import.png` | Opzioni di importazione |
| `20_import_geometrie.png` | Selezione layer import geometrie |
| `21_tab_graphviz.png` | Tab Graphviz |
| `22_graphviz_download.png` | Pagina download Graphviz |
| `23_tab_postgresql.png` | Tab PostgreSQL |
| `24_tab_help.png` | Tab Help |
| `25_tab_ftp_lizmap.png` | Tab FTP to Lizmap |
| `26_funzioni_admin.png` | Sezione Funzioni Amministratore |
| `27_gestione_utenti.png` | Dialog gestione utenti |
| `28_monitor_attivita.png` | Monitor attivita |
| `29_advance_settings.png` | Sezione Advance Settings |
| `30_workflow_step1.png` | Workflow Step 1 |
| `31_workflow_step2.png` | Workflow Step 2 |
| `32_workflow_step3.png` | Workflow Step 3 |
| `33_workflow_step4.png` | Workflow Step 4 |
| `34_workflow_step5.png` | Workflow Step 5 |
| `35_workflow_step6.png` | Workflow Step 6 |
| `36_workflow_step7.png` | Workflow Step 7 |
| `37_errore_connessione.png` | Esempio errore connessione |

## Lista Video da Inserire

| Placeholder | Descrizione |
|-------------|-------------|
| Video introduzione configurazione | Panoramica generale della configurazione |
| Video configurazione database | Come configurare SQLite e PostgreSQL |
| Video installazione database | Come creare un nuovo database |
| Video importazione dati | Come importare dati da altri database |
| Video Graphviz | Installazione e configurazione Graphviz |
| Video Lizmap | Come pubblicare su Lizmap |
| Video workflow completo | Configurazione completa passo-passo |

---

*Documentazione PyArchInit - Scheda Configurazione*
*Versione: 4.9.x*
*Ultimo aggiornamento: Gennaio 2026*

---

## Animazione Interattiva

Esplora l'animazione interattiva per comprendere meglio il processo di installazione e configurazione.

[Apri Animazione Installazione](../../animations/pyarchinit_installation_animation.html)

Esplora l'animazione interattiva per la gestione dello storage remoto.

[Apri Animazione Storage Remoto](../../animations/pyarchinit_remote_storage_animation.html)
