# PyArchInit - Gestione Cantiere

## Indice
1. [Introduzione](#introduzione)
2. [Accesso al modulo](#accesso-al-modulo)
3. [Dashboard Cantiere](#dashboard-cantiere)
4. [Personale](#personale)
5. [Presenze](#presenze)
6. [Attrezzature](#attrezzature)
7. [Budget](#budget)
8. [Computo Metrico e Calcolo DEM](#computo-metrico-e-calcolo-dem)
9. [Visualizzazione 2D e 3D del Computo Metrico](#visualizzazione-2d-e-3d-del-computo-metrico)
10. [Esportazione PDF e CSV del Cruscotto](#esportazione-pdf-e-csv-del-cruscotto)
11. [Flusso di lavoro consigliato](#flusso-di-lavoro-consigliato)
12. [Risoluzione dei problemi](#risoluzione-dei-problemi)
13. [Domande Frequenti](#domande-frequenti)

---

## Introduzione

Il modulo **Gestione Cantiere** raccoglie gli strumenti per la parte operativa e amministrativa di uno scavo: personale, presenze giornaliere, attrezzature, budget e computo metrico dei volumi scavati a partire da due DEM. I dati stanno nel database di PyArchInit (PostgreSQL o SQLite) insieme a quelli di scavo, e ogni record appartiene a un **sito**.

<!-- VIDEO: Introduzione al modulo Gestione Cantiere -->
> **Video Tutorial**: [Inserire link video introduzione Gestione Cantiere]

### Componenti del modulo

Il modulo è composto da cinque finestre:

| Finestra | Descrizione | Tabella |
|----------|-------------|---------|
| **Dashboard Cantiere** | Riepilogo di budget, personale e attrezzature, computo metrico, esportazione PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (lettura e storico) |
| **Personale** | Anagrafica e dati contrattuali delle persone del cantiere | `personale_table` |
| **Presenze** | Registro giornaliero di presenze, ferie, malattie e ore lavorate | `presenze_table` |
| **Attrezzature** | Inventario delle attrezzature con stato, assegnazione e manutenzioni | `attrezzature_table` |
| **Budget** | Voci di spesa per anno con importi previsti ed effettivi, più una linguetta di analisi | `budget_table` |

### Vocabolari (thesaurus)

Le tendine principali delle schede si riempiono dal **Thesaurus** con i codici **14.1–14.7**. Un database nuovo non ha voci: quelle d'esempio, in 11 lingue, stanno solo nel database d'esempio `pyarchinit_db.sqlite`, e ogni progetto le usa, le cambia o scrive le sue. La scheda mostra quelle della lingua di QGIS e poi quelle che esistono solo in un'altra lingua. Le tendine sono modificabili: si può anche scrivere un valore a mano.

| Codice | Campo | Voci predefinite (italiano) |
|--------|-------|-----------------------------|
| **14.1** | Personale › Ruolo | Direttore, Responsabile area, Archeologo, Tecnico, Operaio, Restauratore, Topografo, Disegnatore, Fotografo, Studente |
| **14.2** | Personale › Tipo Contratto | Tempo indeterminato, Tempo determinato, Collaborazione, Partita IVA, Volontario, Stage/Tirocinio |
| **14.3** | Presenze › Tipo Giornata | Lavorativa, Ferie, Malattia, Permesso, Riposo, Trasferta |
| **14.4** | Attrezzature › Categoria | Macchinario, Strumento topografico, Strumento fotografico, Attrezzo manuale, Attrezzatura di sicurezza, Attrezzatura di laboratorio, Veicolo |
| **14.5** | Attrezzature › Stato | In uso, In manutenzione, Fuori servizio, Disponibile |
| **14.6** | Attrezzature › Proprietà | Proprio, Noleggio, Comodato, Prestito |
| **14.7** | Budget › Categoria | Personale, Materiali, Attrezzature, Logistica, Documentazione, Laboratorio, Altro |

---

## Accesso al modulo

### Dalla barra degli strumenti

Il modulo ha una barra degli strumenti propria, **«pyArchInit - Gestione Cantiere»**, con cinque icone (separate in tre gruppi):

1. **Dashboard Cantiere** -- apre il cruscotto riepilogativo
2. **Personale** -- apre la scheda del personale
3. **Presenze** -- apre la scheda delle presenze
4. **Attrezzature** -- apre la scheda delle attrezzature
5. **Budget** -- apre la scheda del budget

<!-- IMAGE: Barra degli strumenti Gestione Cantiere con le 5 icone -->
> **Fig. 1**: Le cinque icone della barra «pyArchInit - Gestione Cantiere»

### Dal menu

Le stesse cinque voci si trovano nel menu **Plugin › pyArchInit - Archaeological GIS Tools**.

### Permessi

Con un database **SQLite** l'accesso è sempre libero. Con **PostgreSQL**, se esiste la tabella degli utenti di pyArchInit (`pyarchinit_users`), le cinque finestre si aprono solo agli utenti attivi con ruolo **admin** o **responsabile** e al superutente `postgres`; agli altri compare il messaggio **«Accesso Negato»**. Un utente che non compare nella tabella, o un database senza la tabella, ha accesso libero.

---

## Dashboard Cantiere

La **Dashboard Cantiere** (controller: `Cantiere.py`) è il cruscotto del modulo. Non si compila: legge i dati delle altre schede.

### Intestazione: Sito, Anno, Aggiorna

In alto, sempre visibili, ci sono:

| Controllo | Funzionamento |
|-----------|---------------|
| **Sito** | Elenco dei siti della scheda Sito. Se nella configurazione è impostato un sito di lavoro, viene selezionato all'apertura |
| **Anno** | L'anno corrente e i nove precedenti. Vale **solo per il budget**: personale, attrezzature e storico computi non dipendono dall'anno |
| **Aggiorna** | Rilegge i dati dal database |

Cambiando sito o anno il cruscotto si aggiorna da solo.

### Le tre linguette

| Linguetta | Contenuto |
|-----------|-----------|
| **Riepilogo** | In alto il **Riepilogo Budget**; sotto, affiancati, i riepiloghi **Personale** e **Attrezzature** |
| **Computo Metrico** | Scelta dei DEM e dei poligoni, **Calcola**, area e volume, **Salva Computo**, il riquadro **Analisi Costi**, i pulsanti **Mostra 2D**, **Mostra 3D**, **Esporta 2DM + 3D** e la tabella dello storico dei computi |
| **Esportazione** | I pulsanti **Esporta PDF** ed **Esporta CSV** |

<!-- IMAGE: Linguette Riepilogo / Computo Metrico / Esportazione della Dashboard Cantiere -->
> **Fig. 2**: La Dashboard Cantiere con l'intestazione Sito / Anno / Aggiorna e le tre linguette

### Riepilogo Budget

Considera le voci di budget del sito e dell'anno selezionati:

- **Budget Previsto**: somma degli importi previsti
- **Budget Speso**: somma degli importi effettivi
- **Barra di avanzamento**: percentuale dello speso sul previsto (si ferma al 100%; a zero se non c'è un previsto)
- **Grafico a torta «Budget per Categoria»**: importi **effettivi** raggruppati per categoria (Plotly se disponibile, altrimenti matplotlib). Le voci senza categoria finiscono in «Altro». Se nessuna voce ha un importo effettivo il grafico non viene disegnato

<!-- IMAGE: Riepilogo budget con barra di avanzamento e grafico a torta -->
> **Fig. 3**: Riepilogo budget con barra di avanzamento e grafico per categoria

### Riepilogo Personale

Legge la scheda Presenze del sito:

| Indicatore | Come viene calcolato |
|------------|----------------------|
| **Presenti** | Righe con un tipo di giornata lavorata: «Lavorativa» o «Trasferta» (e i loro equivalenti nelle altre lingue, oltre ai valori di versioni precedenti come «Ordinaria», «Mezza giornata», «Formazione») |
| **Ferie** | Righe con tipo giornata «Ferie» |
| **Malattia** | Righe con tipo giornata «Malattia» |
| **Ore Totali** | Somma di ore ordinarie e straordinarie del mese corrente |
| **Costo Totale** | Somma dei costi giornata del mese corrente |

Il confronto non distingue maiuscole e minuscole. «Permesso» e «Riposo» non rientrano in nessun contatore. Attenzione a due ripieghi:

- **Presenti / Ferie / Malattia** contano le presenze **di oggi**; se oggi non c'è nessuna registrazione, contano **tutte** le registrazioni del sito.
- **Ore Totali / Costo Totale** sommano il **mese corrente**; se nel mese non c'è nulla, sommano **tutte** le registrazioni del sito.

<!-- IMAGE: Riepilogo personale della dashboard -->
> **Fig. 4**: Riepilogo del personale nella Dashboard Cantiere

### Riepilogo Attrezzature

| Indicatore | Come viene calcolato |
|------------|----------------------|
| **Totali** | Tutte le attrezzature del sito |
| **In Uso** | Stato «In uso» (e gli equivalenti nelle altre lingue) |
| **In Manutenzione** | Stato «In manutenzione» |
| **Avviso manutenzione** | In rosso **«⚠ N scadenze manutenzione!»** se ci sono attrezzature con **Prossima Manutenzione** precedente a oggi; altrimenti in verde **«Nessuna scadenza»** |

Le attrezzature **dismesse** («Fuori servizio», «Dismessa», «Fuori uso») non generano l'avviso. Gli stati «Fuori servizio» e «Disponibile» non hanno un contatore proprio: rientrano solo in **Totali**.

<!-- IMAGE: Riepilogo attrezzature con avviso di manutenzione scaduta -->
> **Fig. 5**: Riepilogo delle attrezzature con l'avviso delle manutenzioni scadute

### Storico computi

In fondo alla linguetta **Computo Metrico** una tabella elenca i computi **salvati** per il sito, con le colonne **Data**, **Tipo**, **Area (mq)**, **Volume (mc)** e **Note**. Il calcolo e il salvataggio sono descritti nella sezione [Computo Metrico e Calcolo DEM](#computo-metrico-e-calcolo-dem).

---

## Personale

La scheda **Personale** (controller: `Personale.py`) è l'anagrafica delle persone del cantiere. Ha la toolbar DBMS standard di PyArchInit (navigazione, nuovo record, salva, elimina, cerca, ordina, mostra tutti).

### Campi della scheda

| Sezione | Campo | Descrizione |
|---------|-------|-------------|
| Testata | **Sito** | Sito del cantiere. **Obbligatorio** |
| Anagrafica | **Nome**, **Cognome** | **Obbligatori** |
| Anagrafica | **Ruolo** | Tendina del thesaurus 14.1 |
| Anagrafica | **Qualifica** | Titolo professionale, testo libero |
| Anagrafica | **Codice Fiscale** | Con il sito forma la chiave univoca: non possono esserci due persone con lo stesso codice fiscale nello stesso sito |
| Anagrafica | **Email**, **Telefono**, **Indirizzo** | Contatti |
| Anagrafica | **Data Nascita** | Calendario |
| Contratto | **Tipo Contratto** | Tendina del thesaurus 14.2 |
| Contratto | **Data Inizio**, **Data Fine** | Periodo del contratto |
| Contratto | **Tariffa Oraria** | Euro all'ora; con questa le Presenze calcolano il costo della giornata |
| Contratto | **Tariffa Giornaliera** | Euro al giorno; le Presenze la usano (÷ 8 ore) se manca la tariffa oraria; compare nell'elenco del personale degli export della Dashboard |
| Contratto | **IBAN** | Dato amministrativo |
| Stato | **Attivo** | Casella: spuntata = in servizio. È solo un'informazione, non filtra le altre schede |
| In basso | **Note** | Testo libero |

Le date che non si impostano restano a **01/01/2000** e vengono salvate così. Gli importi si scrivono con il punto decimale; un valore non numerico viene scartato.

<!-- IMAGE: Scheda Personale con i campi compilati -->
> **Fig. 6**: La scheda Personale

---

## Presenze

La scheda **Presenze** (controller: `Presenze.py`) è il registro giornaliero. Ogni riga è univoca per **sito, persona, data e turno**: due turni diversi della stessa persona nello stesso giorno sono ammessi.

### Campi della scheda

| Campo | Descrizione |
|-------|-------------|
| **Sito** | **Obbligatorio** |
| **Personale** | Tendina con le persone del sito nella forma «id - Nome Cognome»; nel database si salva il numero `id_personale` |
| **Data** | **Obbligatoria**: con la data predefinita 01/01/2000 il salvataggio viene bloccato |
| **Ora Ingresso**, **Ora Uscita** | Formato hh:mm; scritti tutti e due, la scheda calcola le ore |
| **Ore Ordinarie**, **Ore Straordinario** | Calcolate dagli orari: fino a 8 ore ordinarie, il resto straordinario. Lo straordinario si può correggere a mano (punto decimale) |
| **Tipo Giornata** | Tendina del thesaurus 14.3 |
| **Turno** | Testo libero (es. «Mattina», «Pomeriggio») |
| **Area Lavoro** | Testo libero |
| **Costo Giornata** | Euro, calcolato dalla tariffa della persona (vedi sotto) |
| **Note** | Testo libero |

Come la scheda calcola ore e costo:

- Le **ore** si ricalcolano quando si **cambia** Ora Ingresso o Ora Uscita e si esce dal campo (Invio o Tab). Un'uscita prima dell'ingresso vale come turno a cavallo della mezzanotte. La scheda non ha un campo per la pausa: conta l'intervallo intero, quindi la pausa va tolta correggendo l'orario
- Il **costo** è (ore ordinarie + ore di straordinario × 1,25) × **Tariffa Oraria** della persona (scheda Personale); se la persona ha solo la **Tariffa Giornaliera**, la tariffa oraria è la giornaliera ÷ 8. Si ricalcola quando cambiano gli orari, quando si corregge lo straordinario e quando si sceglie la persona
- Se la persona non ha nessuna tariffa il costo resta com'è
- Sfogliare i record **non** ricalcola nulla: ore e costo salvati, anche con versioni precedenti, restano finché non si cambia un orario, lo straordinario o la persona

### Pulsanti rapidi

| Pulsante | Effetto |
|----------|---------|
| **Registra Oggi** | Data di oggi, **Tipo Giornata = «Lavorativa»**, ora di ingresso = ora corrente, 8 ore ordinarie, 0 di straordinario, **Turno = «Mattina»**; se la persona è già scelta, il costo dalla sua tariffa |
| **Ferie** / **Malattia** / **Permesso** | Data di oggi, il tipo giornata corrispondente, orari svuotati, ore e costo a 0 |

Il tipo giornata viene preso dal thesaurus nella lingua in uso («Working», «Arbeitstag»… in inglese, tedesco…); se il thesaurus è vuoto si usa lo stesso valore predefinito. Se si stava consultando un record, il pulsante passa prima a un **nuovo record** e poi lo riempie, quindi il record consultato non cambia; i quattro pulsanti si comportano allo stesso modo partendo da un record nuovo o da uno consultato. Il record va poi salvato con **Salva**.

### Esportazione

- **Esporta PDF**: report A4 orizzontale dei record correnti (quelli mostrati dopo una ricerca, o tutti), con nome e cognome al posto del numero della persona
- **Esporta Excel**: file **CSV** o **Excel (.xlsx)** dei record correnti; la persona esce come numero `id_personale`

<!-- IMAGE: Scheda Presenze con i pulsanti rapidi -->
> **Fig. 7**: La scheda Presenze con i pulsanti Registra Oggi, Ferie, Malattia, Permesso

---

## Attrezzature

La scheda **Attrezzature** (controller: `Attrezzature.py`) è l'inventario del cantiere. Ogni attrezzatura è univoca per **sito e codice d'inventario**.

### Campi della scheda

| Sezione | Campo | Descrizione |
|---------|-------|-------------|
| Testata | **Sito** | **Obbligatorio** |
| Identificazione | **Codice Inventario** | Con il sito forma la chiave univoca |
| Identificazione | **Nome** | **Obbligatorio**, si scrive a mano |
| Identificazione | **Categoria** | Tendina del thesaurus 14.4 |
| Identificazione | **Marca**, **Modello**, **Numero Serie** | Testo libero |
| Proprietà e costi | **Proprietà** | Tendina del thesaurus 14.6 |
| Proprietà e costi | **Data Acquisto**, **Costo Acquisto**, **Costo Noleggio/Giorno** | Date e importi in euro |
| Stato e assegnazione | **Stato** | Tendina del thesaurus 14.5 |
| Stato e assegnazione | **Assegnato a** | Numero identificativo della persona (id della scheda Personale); accetta solo numeri, vuoto se non assegnata |
| Manutenzione | **Ultima Manutenzione**, **Prossima Manutenzione** | Calendario |
| In basso | **Note** | Testo libero |

### Valori dello stato

| Valore | Effetto nella Dashboard |
|--------|-------------------------|
| **In uso** | Contato in «In Uso» |
| **In manutenzione** | Contato in «In Manutenzione» |
| **Fuori servizio** | Considerata dismessa: nessun avviso di manutenzione |
| **Disponibile** | Solo nel totale |

### Avviso di manutenzione

Aprendo un record, se **Prossima Manutenzione** è **oggi o già passata**, la scheda mostra un avviso «L'attrezzatura '…' necessita di manutenzione!», tranne per le attrezzature fuori servizio. La Dashboard conta invece le date **precedenti a oggi**.

Attenzione: una **Prossima Manutenzione** mai impostata resta al 01/01/2000 e quindi risulta scaduta. Dopo ogni intervento aggiornare sia l'ultima sia la prossima manutenzione.

<!-- IMAGE: Scheda Attrezzature con i campi compilati -->
> **Fig. 8**: La scheda Attrezzature

---

## Budget

La scheda **Budget** (controller: `Budget.py`) ha due linguette: **Dati** e **Analisi**.

### Linguetta Dati

| Sezione | Campo | Descrizione |
|---------|-------|-------------|
| Testata | **Sito** | **Obbligatorio** |
| Testata | **Anno** | **Obbligatorio** e numerico |
| Voce di spesa | **Categoria** | Tendina del thesaurus 14.7; totali e grafici raggruppano per questo valore |
| Voce di spesa | **Descrizione** | Testo libero |
| Voce di spesa | **Fornitore**, **Numero Fattura** | Testo libero |
| Voce di spesa | **Data Spesa** | Usata dal grafico mensile dell'Analisi |
| Voce di spesa | **Data Registrazione** | Riferimento amministrativo |
| Importi | **Importo Previsto**, **Importo Effettivo** | Euro, con il punto decimale |
| In basso | **Note** | Testo libero |

Più voci possono avere la stessa categoria.

### Linguetta Analisi

Si aggiorna quando la si apre o con **Aggiorna Analisi**; il filtro **Anno** (vuoto = tutti gli anni) restringe le voci del sito.

- Quattro riquadri: **Totale Previsto**, **Totale Effettivo**, **Scostamento** (previsto − effettivo: verde se positivo, rosso se negativo) e **Utilizzo Budget** (barra verde fino al 100%, rossa oltre)
- Tabella per categoria: previsto, effettivo, scostamento, percentuale e stato **Sotto Budget** / **In Budget** / **Sopra Budget**, con riga dei totali
- Grafici **Spesa per Categoria**, **Andamento Mensile Spese** (per mese della Data Spesa) e **Scostamento per Categoria**
- **Esporta PDF Analisi**: PDF del riepilogo

### Esempio di struttura del budget

| Categoria | Descrizione | Importo previsto | Importo effettivo |
|-----------|-------------|:----------------:|:-----------------:|
| Personale | Compensi archeologi | 15000.00 | 12350.00 |
| Personale | Compensi operai | 8000.00 | 7200.00 |
| Attrezzature | Noleggio stazione totale | 3000.00 | 3000.00 |
| Materiali | Teli di copertura | 500.00 | 480.00 |
| Logistica | Carburante | 2000.00 | 1800.00 |
| Documentazione | Sacchetti, etichette, schede | 300.00 | 250.00 |

<!-- IMAGE: Linguetta Analisi della scheda Budget -->
> **Fig. 9**: La linguetta Analisi della scheda Budget

---

## Computo Metrico e Calcolo DEM

Il computo metrico si fa nella linguetta **Computo Metrico** della Dashboard e confronta **due DEM** dello stesso scavo: uno **prima** e uno **dopo**.

### I controlli

| Controllo | Uso |
|-----------|-----|
| **DEM Pre** | Raster del terreno prima dello scavo |
| **DEM Post** | Raster del terreno dopo lo scavo |
| **Layer Poligono** | Facoltativo: poligono dell'area di intervento, usato come **maschera di ritaglio** |
| **Muri / Strutture** | Facoltativo: poligoni di muri e strutture da **escludere** dal volume |
| **Calcola** | Esegue il calcolo |
| **Area (mq)**, **Volume (mc)** | Risultati |
| **Salva Computo** | Salva il risultato nello storico |

Le tendine elencano i layer raster e poligonali del progetto QGIS e si **ricaricano a ogni clic su Calcola**: un layer aggiunto dopo l'apertura del cruscotto si trova subito.

### Procedura

1. Caricare in QGIS i due DEM (stesso sistema di riferimento)
2. Aprire la **Dashboard Cantiere**, linguetta **Computo Metrico**
3. Scegliere **DEM Pre** e **DEM Post**: devono essere due raster **diversi** (anche come file su disco), altrimenti il calcolo si ferma con un avviso
4. Facoltativo: scegliere il **Layer Poligono** e/o **Muri / Strutture**
5. Premere **Calcola**
6. Leggere area e volume; premere **Salva Computo** per conservarli nello storico

### Cosa calcola

- La differenza è **DEM pre − DEM post** sulla griglia del DEM pre: valori **positivi** = terreno tolto (scavo), **negativi** = terreno aggiunto (riporto)
- **Volume (mc)**: somma dei valori assoluti della differenza per l'area del pixel, cioè il movimento di terra complessivo (scavo + riporto)
- **Area (mq)**: superficie delle celle in cui la differenza supera **1 cm**

### Poligono di ritaglio

Con un **Layer Poligono** scelto, entrambi i DEM vengono ritagliati sul poligono **prima** della differenza, sulla stessa griglia di pixel del DEM pre (così i due ritagli restano allineati). I DEM ritagliati vengono aggiunti al progetto. L'esito del ritaglio (file scritti, oppure il motivo del fallimento: CRS diverso, nessuna intersezione, file non leggibile) compare nella **barra dei messaggi di QGIS**.

### Muri e strutture

Con un layer in **Muri / Strutture**, le celle coperte dai poligoni dei muri diventano NODATA nel raster di differenza e non entrano nel volume. La barra dei messaggi lo conferma (es. `walls masked: muri_trincea_42`).

### Salvataggio nello storico

Il calcolo **non** si salva da solo: lo fa **Salva Computo**, che registra sito, nome «Calcolo aaaa-mm-gg hh:mm», tipo `differenza_dem`, nomi dei DEM e del poligono, area, volume e data. Lo storico si aggiorna subito. I computi di tipo `dem_poligono` salvati con versioni precedenti restano visibili nello storico, ma questa modalità non si può più scegliere: il poligono serve solo da ritaglio.

### Analisi Costi

Il riquadro **Analisi Costi**, sotto **Salva Computo**, ha due valori da impostare:

- **Costo unitario** (€/m³)
- **Produttività** (m³ al giorno)

e tre risultati calcolati sul volume corrente: **Costo totale** (volume × costo unitario), **Giorni stimati** (volume ÷ produttività) e **Costo giornaliero** (costo unitario × produttività). I due valori vengono ricordati **per sito** nelle impostazioni di QGIS (`pyArchInit/site_dashboard/costs/<sito>/…`) e ricaricati quando si torna su quel sito.

### Applicazioni pratiche

- **Volumi di scavo**: confrontando i DEM di due campagne si ottiene il volume movimentato
- **Settori**: con il poligono di ritaglio il calcolo si limita a una trincea o a un'area
- **Strutture**: con i muri esclusi, il volume è solo quello della terra
- **Documentazione progressiva**: lo storico registra l'avanzamento nel tempo

<!-- IMAGE: Linguetta Computo Metrico dopo un calcolo -->
> **Fig. 10**: La linguetta Computo Metrico dopo un calcolo, con area, volume e Analisi Costi

---

## Visualizzazione 2D e 3D del Computo Metrico

### Cosa succede quando premi «Calcola»

1. Il raster di differenza viene salvato come GeoTIFF in `<PYARCHINIT_HOME>/site_dashboard/<nome sito>/`, dove restano anche i ritagli, il poligono dell'area e i file 2DM
2. Viene aggiunto al progetto nel gruppo **«Cruscotto Cantiere - Computi»**
3. Riceve una rampa di colori divergente centrata sullo zero: **rosso** per lo scavo (valori positivi), **blu** per il riporto (valori negativi), quasi bianco intorno allo zero
4. Le celle con variazione oltre 1 cm diventano un layer poligonale **«Cut area»** (GeoPackage), con riempimento rosso semitrasparente, nello stesso gruppo
5. La mappa si inquadra sull'estensione del calcolo
6. Si attivano i pulsanti **Mostra 2D**, **Mostra 3D** ed **Esporta 2DM + 3D**

### Mostra 2D

Apre la finestra **«Sezioni DEM - Computo Metrico»** (matplotlib):

| Pannello | Descrizione |
|----------|-------------|
| **Differenza DEM (pre - post)** | Mappa di calore della differenza |
| **Distribuzione cut / fill** | Istogramma delle profondità di scavo e delle altezze di riporto |
| **Sezione longitudinale (E-W)** | DEM pre e DEM post lungo una riga, con il volume scavato riempito fra le due linee |
| **Sezione trasversale (N-S)** | La stessa cosa lungo una colonna |
| **Riga (0 = nord)** / **Colonna (0 = ovest)** | Spostano le due sezioni sul raster |
| **Salva PNG** | Salva l'intera figura come immagine |

Se la finestra non si può aprire, il pulsante si limita a inquadrare la mappa sul raster di differenza.

<!-- IMAGE: Finestra Sezioni DEM con mappa di calore, istogramma e sezioni -->
> **Fig. 11**: La finestra di Mostra 2D con mappa di calore, istogramma e le due sezioni

### Mostra 3D

Apre la **«Vista 3D DEM - Computo Metrico»** scegliendo il primo motore disponibile, nell'ordine:

1. **PyVista** (VTK)
2. **Plotly** in una vista web (serve Qt WebEngine)
3. **Vista 3D di QGIS** (`Qgs3DMapCanvas`), con il DEM pre come terreno e la differenza drappeggiata
4. **matplotlib**, che funziona sempre (ai bordi del ritaglio possono comparire spuntoni)

Il motore usato, o il motivo per cui uno è stato saltato, compare nella barra dei messaggi di QGIS. Nelle finestre PyVista, Plotly e matplotlib ci sono:

| Controllo | Descrizione |
|-----------|-------------|
| **Modalità** | **Pre + Post**, **Solo differenza**, **Solo DEM pre** |
| **Esagerazione Z** | Da 0,1 a 20 (predefinito 2) |
| **Salva PNG** / **Chiudi** | Salva l'immagine / chiude |

<!-- IMAGE: Vista 3D in modalità Pre + Post -->
> **Fig. 12**: La vista 3D del computo in modalità Pre + Post

### Esporta 2DM + 3D

Scrive su disco, nella cartella del sito, un file **2DM** per il DEM pre e uno per il DEM post (maglia regolare di quadrilateri; oltre circa **15 000 celle** il DEM viene ricampionato, le celle NODATA vengono saltate e la maglia segue il ritaglio). Poi apre la vista 3D (PyVista, altrimenti Plotly, altrimenti matplotlib). I file 2DM **non** vengono caricati nel progetto QGIS: servono per programmi esterni.

---

## Esportazione PDF e CSV del Cruscotto

I pulsanti sono nella linguetta **Esportazione**. Serve un sito selezionato. Il file proposto è `site_dashboard_<sito>_<anno>` nella cartella di PyArchInit.

### Esportazione PDF

Report A4 con:

- **Copertina** con sito, anno e data di generazione
- **Riepilogo Budget** del sito e dell'anno: tabella Categoria / Descrizione / Preventivato / Effettivo / Differenza con totale e grafico a barre per categoria
- **Personale**: elenco delle persone del sito (Nome, Cognome, Ruolo, Contratto, Email, Tariffa giornaliera)
- **Inventario Attrezzature**: Codice, Nome, Categoria, Marca, Modello, Stato
- **Computo Metrico**: tutti i computi salvati del sito, con area e volume totali
- **Analisi Costi**: costo unitario e produttività impostati, e per ogni computo volume, costo, giorni e costo giornaliero, con i totali
- **Statistiche**: totale personale, totale attrezzature, preventivato, effettivo, variazione, numero di computi, area e volume totali, scavo e riporto, costo totale e giorni

Nelle statistiche **Scavo (cut)** somma i volumi dei computi `differenza_dem` e **Riporto (fill)** quelli degli altri tipi (i vecchi `dem_poligono`). Il PDF usa caratteri Unicode, quindi rende correttamente le lettere accentate, il greco, l'arabo, il rumeno e il polacco.

### Esportazione CSV

- Codifica **UTF-8 con BOM** e separatore **`;`**, così Excel lo apre correttamente
- Sezioni: `=== METADATI ===`, `=== BUDGET ===`, `=== PERSONALE ===`, `=== ATTREZZATURE ===`, `=== COMPUTO METRICO ===`, `=== ANALISI COSTI ===`, `=== RIEPILOGO ===`
- Il budget comprende fornitore, fattura e data; il personale anche telefono; le attrezzature anche la proprietà
- Le intestazioni sono nella lingua di QGIS (tutte le 11 lingue)

<!-- IMAGE: PDF esportato dal Cruscotto -->
> **Fig. 13**: Esempio di PDF esportato dalla Dashboard Cantiere

---

## Flusso di lavoro consigliato

### Fase iniziale (prima dello scavo)

1. **Configurare il sito** nella scheda Sito di PyArchInit (se non è già presente)
2. **Inserire il personale** con ruolo, contratto e tariffe
3. **Inserire le attrezzature** con stato e date di manutenzione
4. **Definire il budget**: le voci previste per la campagna, con l'anno e l'importo previsto

### Fase operativa (durante lo scavo)

1. **Registrare le presenze ogni giorno** (Registra Oggi, poi Salva)
2. **Aggiornare gli importi effettivi** del budget man mano che si spende
3. **Aggiornare lo stato delle attrezzature** e le manutenzioni fatte
4. **Consultare la Dashboard** per l'andamento

### Fase di chiusura (fine scavo)

1. **Calcolare i volumi** con il computo metrico e salvarli con **Salva Computo**
2. **Verificare il budget finale** nella linguetta Analisi
3. **Chiudere i contratti**: Data Fine e casella Attivo nella scheda Personale
4. **Esportare** il PDF o il CSV della Dashboard

```
Inizio campagna         Durante lo scavo           Fine campagna
 +-----------+          +----------------+         +-----------+
 | Personale |   --->   | Presenze       |   --->  | Computo   |
 | Attrezz.  |          | (quotidiane)   |         | metrico   |
 | Budget    |          | Budget         |         | Budget    |
 | (previsto)|          | (effettivo)    |         | (finale)  |
 +-----------+          +----------------+         +-----------+
                              |
                        Dashboard Cantiere
                        (monitoraggio continuo)
```

---

## Risoluzione dei problemi

### La dashboard non mostra dati

- Verificare il **sito** selezionato e premere **Aggiorna**
- Per il budget verificare anche l'**anno**: il riepilogo considera solo le voci di quell'anno
- Su PostgreSQL, se compare «Accesso Negato», serve il ruolo admin o responsabile

### «Presenti» resta a zero

- Il tipo giornata deve essere «Lavorativa» o «Trasferta» (o un equivalente nelle altre lingue); un valore scritto a mano diverso non viene contato
- «Permesso» e «Riposo» non sono contati come presenze

### Il grafico a torta del budget è vuoto

- Il grafico usa gli **importi effettivi**: serve almeno una voce del sito e dell'anno con importo effettivo maggiore di zero

### Avvisi di manutenzione inattesi

- Una **Prossima Manutenzione** mai impostata resta al 01/01/2000 e risulta scaduta: impostare la data vera
- Per un'attrezzatura non più usata impostare lo stato **Fuori servizio**

### Il calcolo DEM si ferma

- «Select both DEM layers»: scegliere entrambi i DEM
- DEM pre e DEM post sono lo stesso layer o lo stesso file: scegliere due raster diversi
- Il ritaglio non viene applicato: leggere il motivo nella barra dei messaggi di QGIS (CRS diverso dai DEM, poligono che non tocca i raster)

### La persona non compare nella tendina Personale delle Presenze

- La tendina mostra solo le persone del **sito** selezionato nella scheda Presenze

---

## Domande Frequenti

### Il modulo funziona sia con PostgreSQL che con SQLite?

**Sì.** Tabelle e voci del thesaurus vengono create dall'aggiornamento del database su entrambi. Su PostgreSQL l'accesso può essere limitato per ruolo (vedi [Accesso al modulo](#accesso-al-modulo)).

### Posso gestire più cantieri?

**Sì.** Ogni record appartiene a un sito; la Dashboard mostra il sito selezionato.

### Il budget è collegato ai costi del personale?

No. Il budget viene dalla scheda Budget, il costo del personale dalla somma dei costi giornata delle Presenze. Per confrontarli conviene una voce di budget della categoria «Personale».

### Le categorie di budget si possono personalizzare?

**Sì.** Si possono aggiungere voci al thesaurus 14.7 o scrivere una categoria a mano. Usare sempre gli stessi termini rende leggibili totali e grafici.

### I calcoli del computo metrico si perdono chiudendo QGIS?

I computi salvati con **Salva Computo** restano nel database; i raster e i poligoni restano nella cartella `site_dashboard` del sito. Un calcolo non salvato non compare nello storico.

### Posso eliminare un computo dallo storico?

Non dalla Dashboard. I computi sono righe della tabella `computo_metrico_table` e si possono eliminare con una query SQL.

---

*Documentazione PyArchInit - Gestione Cantiere*
*Versione: 5.31*
*Ultimo aggiornamento: Dicembre 2026*
