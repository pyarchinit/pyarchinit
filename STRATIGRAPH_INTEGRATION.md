# PyArchInit — Piano di Integrazione StratiGraph (Progetto Horizon)

> Documento di riferimento per l'implementazione delle funzionalità richieste dal progetto europeo StratiGraph.
> Aggiornare le percentuali di completamento man mano che si procede.
> Ultimo aggiornamento: 2026-12-15

---

## Indice

1. [Contesto del Progetto](#1-contesto-del-progetto)
2. [Stato Attuale di PyArchInit](#2-stato-attuale-di-pyarchinit)
3. [Requisiti StratiGraph e Gap Analysis](#3-requisiti-stratigraph-e-gap-analysis)
4. [Piano di Implementazione](#4-piano-di-implementazione)
   - [Fase 1 — Fondamenta (M7–M10)](#fase-1--fondamenta-m7m10)
   - [Fase 2 — Offline-First (M10–M14)](#fase-2--offline-first-m10m14)
   - [Fase 3 — Integrazione WP4 (M12–M16)](#fase-3--integrazione-wp4-m12m16)
   - [Fase 4 — Testing e Raffinamento (M15–M18)](#fase-4--testing-e-raffinamento-m15m18)
5. [Dipendenze Esterne](#5-dipendenze-esterne)
6. [Registro Modifiche](#6-registro-modifiche)

---

## 1. Contesto del Progetto

PyArchInit partecipa al progetto StratiGraph come **Task 5.4 di WP5**, guidato da 3DR con CNR e ARC.
L'obiettivo NON è riscrivere PyArchInit, ma estenderlo con moduli aggiuntivi per:

- Esportare dati verso il **Knowledge Graph** centrale tramite formato **bundle** standardizzato
- Funzionare **completamente offline** con sincronizzazione automatica al ritorno della connessione
- Mappare i dati interni verso l'ontologia **CIDOC-CRM**
- Assegnare **identificatori persistenti (PID/UUID)** a ogni entità
- Integrarsi con il **toolkit Python di WP4** (API, auth, sync)

**Tempistiche**: M1 = Novembre 2025, deadline primo periodo = M18 (Maggio 2027)
**Risorse**: ~8,5 person-months (4,5 WP5 + 4 WP13)

### 1.1 Architettura del Knowledge Graph StratiGraph

Il progetto StratiGraph **NON** è un sistema di sincronizzazione bidirezionale tra database.
È un **Knowledge Graph condiviso** — un grafo di conoscenza centralizzato dove confluiscono dati da diversi strumenti archeologici, ciascuno specializzato in un aspetto:

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  PyArchInit  │     │    3DHOP    │     │  ArcheoGrid  │     │   AltroTool  │
│ (scavo, US,  │     │  (modelli   │     │  (GIS web,   │     │  (analisi,   │
│  materiali)  │     │   3D, mesh) │     │  survey)     │     │   report)    │
└──────┬───────┘     └──────┬───────┘     └──────┬───────┘     └──────┬───────┘
       │                    │                    │                    │
       │  bundle ZIP        │  bundle ZIP        │  bundle ZIP        │  bundle ZIP
       │  (CIDOC-CRM)       │  (CIDOC-CRM)       │  (CIDOC-CRM)       │  (CIDOC-CRM)
       │                    │                    │                    │
       ▼                    ▼                    ▼                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    StratiGraph Knowledge Graph (WP4)                        │
│                                                                             │
│   Server centrale che:                                                      │
│   - Riceve bundle da tutti gli strumenti                                    │
│   - Valida la conformità CIDOC-CRM                                          │
│   - Integra i dati nel grafo di conoscenza                                  │
│   - Permette query SPARQL trasversali                                       │
│   - Gestisce i PID (identificatori persistenti)                             │
│   - Collega dati provenienti da strumenti diversi tramite UUID condivisi    │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### Flusso dati (unidirezionale)

1. **L'archeologo lavora offline** con PyArchInit (registra US, materiali, foto, relazioni stratigrafiche)
2. **Esporta un bundle** — PyArchInit impacchetta i dati in formato CIDOC-CRM dentro un file ZIP con manifest e metadati obbligatori (BMD)
3. **Il bundle viene validato localmente** — si verificano campi obbligatori, hash integrità, UUID coerenti
4. **Quando c'è connessione**, il bundle viene inviato al server StratiGraph (KG) tramite HTTP POST
5. **Il server integra** i dati nel Knowledge Graph, collegandoli con dati di altri strumenti (es. modelli 3D da 3DHOP che si riferiscono alle stesse US)

#### Cosa NON è

- **Non è un backup** — non replica il database PyArchInit
- **Non è un sync bidirezionale** — i dati vanno solo da PyArchInit verso il KG, non viceversa
- **Non è un server personale** — il KG è gestito da WP4 ed è condiviso tra tutti i partner del progetto
- **Non sostituisce il database locale** — PyArchInit continua a funzionare normalmente con il suo SQLite/PostgreSQL

#### Perché l'architettura offline-first

Gli archeologi spesso lavorano su scavi in zone senza connessione internet. L'architettura offline-first garantisce che:
- Il lavoro non si interrompe mai per mancanza di rete
- I dati vengono accodati localmente e inviati automaticamente al ritorno della connessione
- In caso di errore nella trasmissione, il sistema ritenta automaticamente con backoff esponenziale
- L'utente ha sempre visibilità sullo stato della sincronizzazione tramite il pannello UI

### 1.2 Mock Server per Testing Locale

Poiché il server StratiGraph (WP4) non è ancora disponibile, è incluso un **mock server** per testare il flusso di sync completo:

```
scripts/stratigraph_mock_server.py
```

Il mock server simula gli endpoint del Knowledge Graph:

| Endpoint | Metodo | Descrizione |
|----------|--------|-------------|
| `/health` | GET | Health check (usato dal ConnectivityMonitor) |
| `/api/v1/bundles` | POST | Riceve bundle ZIP (usato dal SyncOrchestrator) |
| `/api/v1/bundles` | GET | Lista bundle ricevuti (JSON) |
| `/` | GET | Pagina web di stato (solo con FastAPI) |

**Come usarlo**:

```bash
# Modalità completa (richiede: pip install fastapi uvicorn python-multipart)
python scripts/stratigraph_mock_server.py

# Modalità semplice (nessuna dipendenza esterna)
python scripts/stratigraph_mock_server.py --simple

# Opzioni
python scripts/stratigraph_mock_server.py --host 0.0.0.0 --port 9090 --storage /tmp/bundles
```

Una volta avviato, il ConnectivityMonitor di PyArchInit rileverà il server su `localhost:8080/health` e il pannello mostrerà "Online". A quel punto si può cliccare "Esporta Bundle" e poi "Sincronizza" per verificare il flusso completo.

I bundle ricevuti vengono salvati in `$PYARCHINIT_HOME/stratigraph_mock_received/`.

---

## 2. Stato Attuale di PyArchInit

Riepilogo delle funzionalità già presenti nel codebase, con riferimenti ai file.

### 2.1 Mappatura CIDOC-CRM

File: `modules/s3dgraphy/cidoc_crm_mapper.py`

- **Class mapping**: stratigraphic\_unit -- E18, site -- E53, period -- E4, special\_find -- E19
- **Property mapping**: P120, P119, P132, P113, P46, P122
- **JSON-LD export**: `export_to_cidoc_jsonld()`
- **RDF Turtle export**: `export_to_rdf_turtle()`
- **Namespace**: `http://www.cidoc-crm.org/cidoc-crm/` e `http://pyarchinit.org/ontology/`

### 2.2 Vocabolari Controllati

- **Vocabolari GNA (8+)** -- `modules/gna/gna_vocabulary_mapper.py`
  AMA, MTDM, VGTC, GPMT, MCND, ACCB, WTHR, VRP, VRD
- **Thesaurus multi-lingua** -- `tabs/Thesaurus.py`
  IT, EN, DE, ES, FR, AR. Tabella `pyarchinit_thesaurus_sigle`
- **Field mapping GNA** -- `modules/gna/gna_field_mapper.py`
  Mappatura campi interni verso standard GNA

### 2.3 Export

Formati supportati (10+):

- **PDF** -- `tabs/Pdf_export.py` -- generate\_US\_pdf() ecc.
- **Excel** -- `tabs/Excel_export.py` -- Pandas + xlsxwriter
- **GeoPackage** -- `tabs/gpkg_export.py` -- QgsVectorFileWriter
- **GeoPackage GNA** -- `modules/gna/gna_exporter.py` -- MOPR, MOSI, VRP, VRD
- **CSV** -- `modules/utility/csv_writer.py` -- UTF-8
- **JSON-LD** -- `modules/s3dgraphy/cidoc_crm_mapper.py` -- CIDOC-CRM
- **RDF Turtle** -- `modules/s3dgraphy/cidoc_crm_mapper.py` -- CIDOC-CRM
- **GraphML** -- `modules/s3dgraphy/s3dgraphy_integration.py`
- **Harris Matrix (DOT)** -- `modules/utility/pyarchinit_matrix_exp.py`
- **ZIP** -- `tabs/pyarchinit_Pottery_mainapp.py` -- ceramica index+model

### 2.4 Sincronizzazione Database

File: `modules/db/database_sync.py` (1290 righe)

- **Sync engine**: PostgreSQL -- SQLite bidirezionale
- **Sync differenziale**: solo record nuovi/modificati
- **Threading**: SyncAnalyzer e SyncWorker (QThread)
- **Config persistente**: SyncConfig + QgsSettings
- **123 tabelle gestite**: data, thesaurus, media, geometric

### 2.5 Validazione Dati

- **Validazione entita** -- `modules/report/validation_tools.py`
  US, siti, materiali, ceramica, tombe, periodi, strutture
- **Validazione GeoPackage** -- `modules/gna/gna_exporter.py`
  validate\_geopackage()
- **Validazione campi** -- `modules/utility/tma_import_parser.py`
  validate\_field\_value(), validate\_required\_fields()

### 2.6 Autenticazione e Permessi

- **User management** -- `gui/user_management_dialog.py`
  Ruoli, admin, permessi
- **Permission handler** -- `modules/db/permission_handler.py`
  has\_permission(), PostgreSQL has\_table\_privilege()
- **Credenziali multi-source** -- `modules/storage/credentials.py`
  Env, .env, QGIS, JSON, manual
- **JWT (Unibo backend)** -- `modules/storage/unibo_filemanager_backend.py`
  Token refresh automatico

### 2.7 Concorrenza e Versioning

- **Conflict detection** -- `modules/db/concurrency_manager.py`
  check\_version\_conflict(), lock/unlock
- **Versioning columns** -- `modules/db/add_versioning_support.py`
  last\_modified\_timestamp, last\_modified\_by, version\_number
- **ID migration mapper** -- `modules/db/media_migration_mapper.py`
  Rimappatura ID tra database

### 2.8 Infrastruttura di Rete

- **Network manager** -- `tabs/networkaccessmanager.py`
  Qt-based, SSL, auth, redirect
- **Storage manager** -- `modules/storage/storage_manager.py`
  Auto-detect backend da URL scheme
- **Storage backends** -- `modules/storage/`
  HTTP, S3, WebDAV, GDrive, Dropbox, Cloudinary, SFTP
- **API proxy** -- `storage_server/main.py`
  FastAPI, Google Drive proxy

### 2.9 Schema ID Entita (stato attuale)

- **Auto-increment** (id\_us, id\_invmat, ecc.) -- **INSTABILE**: cambia tra database diversi
- **Vincoli compositi** (sito+area+us+unita\_tipo) -- **STABILE**: identifica semanticamente il record
- **Campi catalogo** (n\_catalogo\_generale, ecc.) -- **STABILE**: standard ICCD, non sempre compilati
- **UUID persistenti** -- **IMPLEMENTATO**: `entity_uuid` (UUID v4) su tutte le 19 tabelle, auto-generato all'inserimento

---

## 3. Requisiti StratiGraph e Gap Analysis

### Legenda stato

- `[FATTO]` — Funzionalità presente e completa
- `[PARZIALE]` — Base presente, da estendere
- `[DA FARE]` — Non esiste, da implementare
- `[BLOCCATO]` — Dipende da deliverable esterni (WP3/WP4)

### 3.1 Interoperabilità con il Knowledge Graph

> Mappatura semantica: per ogni campo dati di PyArchInit deve esistere corrispondenza con classi/proprietà CIDOC-CRM.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Mappatura classi CIDOC-CRM | `[PARZIALE]` | 85% | Presente per US, siti, periodi, reperti. Allineare a specifiche WP3 finali. |
| Mappatura proprietà CIDOC-CRM | `[PARZIALE]` | 80% | Relazioni stratigrafiche mappate. Verificare completezza con WP3. |
| Vocabolari controllati StratiGraph | `[PARZIALE]` | 70% | Vocabolari GNA presenti. Aggiungere vocabolari specifici StratiGraph da WP3. |
| URI persistenti per entità | `[FATTO]` | 90% | UUID v4 stabili su tutte le tabelle. URI costruite via `uuid_manager.build_uri()`. |
| Export JSON-LD conforme | `[PARZIALE]` | 75% | Funziona. Va verificata conformità alle specifiche finali WP3. |
| Export RDF Turtle conforme | `[PARZIALE]` | 75% | Funziona. Va verificata conformità alle specifiche finali WP3. |

**File da modificare**: `modules/s3dgraphy/cidoc_crm_mapper.py`, `modules/gna/gna_vocabulary_mapper.py`
**File da creare**: nessuno (estensione di esistenti)

---

### 3.2 Sistema di Esportazione a Bundle

> Pacchetti strutturati contenenti: dati esportati, manifest, 6 campi metadati obbligatori (BMD).

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Struttura directory bundle | `[FATTO]` | 100% | data/, metadata/, media/ in bundle\_creator.py |
| Manifest JSON (indice contenuti) | `[FATTO]` | 100% | bundle\_manifest.py con file list + hashes |
| BMD: versione schema | `[FATTO]` | 100% | "1.0-draft" (da aggiornare con spec WP4) |
| BMD: identificativo tool | `[FATTO]` | 100% | "pyarchinit/" + versione da metadata.txt |
| BMD: dati provenienza | `[FATTO]` | 100% | user, organization, created\_at |
| BMD: hash integrità | `[FATTO]` | 100% | SHA-256 su tutti i file del bundle |
| BMD: timestamp esportazione | `[FATTO]` | 100% | ISO 8601 UTC |
| BMD: riferimenti ontologici | `[FATTO]` | 100% | CIDOC-CRM 7.1.2, CRMdig 3.2.2, PyArchInit 1.0 |
| Generazione ZIP bundle | `[FATTO]` | 100% | bundle\_creator.py con struttura completa |
| Versionamento bundle | `[PARZIALE]` | 50% | Schema version presente, versionamento da WP4 |

**File creati**: `modules/stratigraph/bundle_creator.py`, `modules/stratigraph/bundle_manifest.py`
**File da estendere**: `modules/report/validation_tools.py`

---

### 3.3 Validazione Pre-Export

> Verificare metadati obbligatori, file referenziati nel manifest, coerenza ID. Report con warning/errori.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Validazione BMD completi | `[FATTO]` | 100% | 6 campi verificati in bundle\_validator.py |
| Validazione file nel manifest | `[FATTO]` | 100% | Esistenza + hash SHA-256 match |
| Coerenza ID/UUID | `[FATTO]` | 100% | Formato, duplicati, mancanti verificati |
| Report warning/errori | `[FATTO]` | 100% | ValidationResult con ERROR/WARNING/INFO |
| Validazione dati archeologici | `[FATTO]` | 90% | Già presente per US, siti, materiali, ecc. |
| Verifica rapporti prima dell'invio | `[FATTO]` | 95% | Pannello «Verifica rapporti» (tutorial 36 §8.4): self-loop, reciproci mancanti e datazioni disallineate si correggono da soli (con backup e annulla), contraddizioni, cicli e paradossi temporali restano manuali; dalla 5.19.3-alpha nelle 10 lingue e il self-loop non si raddoppia più |

**File creato**: `modules/stratigraph/bundle_validator.py`
**File da estendere**: `modules/report/validation_tools.py`

---

### 3.4 Architettura Offline-First

> Macchina a 6 stati con feedback visivo. Sincronizzazione automatica via micro-server WP4.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Stato 1: cattura/modifica offline | `[FATTO]` | 95% | SQLite locale funziona già offline |
| Stato 2: esportazione locale | `[FATTO]` | 100% | Integrato nella state machine via SyncOrchestrator |
| Stato 3: validazione locale | `[FATTO]` | 100% | Integrato nella state machine via SyncOrchestrator |
| Stato 4: coda pronta per sync | `[FATTO]` | 100% | SyncQueue con SQLite dedicato |
| Stato 5: sincronizzato con successo | `[FATTO]` | 100% | State machine + upload + feedback UI |
| Stato 6: sync fallita + retry | `[FATTO]` | 100% | Backoff esponenziale [30s, 60s, 120s, 300s, 900s] |
| State machine formale | `[FATTO]` | 100% | SyncStateMachine a 6 stati con persistenza QgsSettings |
| Rilevamento connettività | `[FATTO]` | 100% | ConnectivityMonitor con debounce e health check |
| Feedback visivo transizioni | `[FATTO]` | 100% | StratiGraphSyncPanel dock widget |
| Scheduler sync automatica | `[FATTO]` | 100% | SyncOrchestrator + ConnectivityMonitor trigger |

**File creati**: `modules/stratigraph/sync_state_machine.py`, `modules/stratigraph/sync_queue.py`, `modules/stratigraph/connectivity_monitor.py`, `modules/stratigraph/sync_orchestrator.py`, `gui/stratigraph_sync_panel.py`
**File modificati**: `pyarchinitPlugin.py` (initGui/unload), `modules/stratigraph/__init__.py`

---

### 3.5 Interfaccia di Sincronizzazione con WP4

> Usare interfaccia standard WP4: autenticazione, submit bundle, query stato, recupero errori, retry.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
> **Aggiornamento 26 nov 2026 (5.14.0-alpha).** Le specifiche WP4 esistono: sono lo StratiGraph Server (`StratiGraph-ECCCH/stratigraph-server`, `docs/REST-API.md`). Il server **non riceve bundle**: lavora a *stanze* e *operazioni* sul grafo (`POST /v1/rooms`, `POST /v1/rooms/{id}/ops`), con identità Keycloak (`GET /v1/auth-config`). Le righe sotto sono riscritte su questo modello.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Client API StratiGraph | `[FATTO]` | 100% | `modules/stratigraph/node_client.py` (accesso, invio; errori classificati: senza rete / accesso scaduto / rifiuto), `room_sync.py` (confronto a tre vie, invio delle modifiche, pull), `room_state.py` (base e cursore per stanza; lettura incrementale con `GET …/ops?after=`, operazioni applicate con `s3dgraphy.api.apply_op`; documento intero se il cursore non vale), `room_outcome.py` (risposta del nodo scheda per scheda). Base, cursore e documento vivo portati in s3dgraphy con la PR ExtendedMatrix/s3Dgraphy#46 (#45 punti 1–2), unita il 15 dic 2026 in `s3dgraphy_v1.6dev` e pubblicata nella dev196: dalla 5.27.1-alpha `room_state` usa `s3dgraphy.room_base` (cartella della base invariata, basi esistenti ritrovate); restano in pyArchInit la chiave senza password, la base scartata se il sito non ha più righe, l'orologio che una modifica inviata prende nella base, il registro dei valori sovrascritti e le stanze in attesa. Non usato: `GET …/changes?since=` (riepilogo per persona) |
| Autenticazione token-based | `[FATTO]` | 100% | Login nativo Authorization Code + PKCE sul Keycloak del nodo; `NodeSession` rinnova da sola il token con il refresh token |
| Lettura delle modifiche dalla stanza | `[FATTO]` | 95% | `room_sync.pull_room`: la stanza nelle schede native via ingestore, a secco di default, conflitti classificati (formato / veri), conferma se si toglierebbero rapporti locali. Verificato: un sito ricostruito da una stanza in un database vuoto (50 unità su 51, manca solo la continuità CON generata). Media delle US nei due sensi (`room_media.py`): 150 foto ricostruite su un altro computer con legami (foto, US) identici, secondo pull senza effetti, foto nuova arrivata con descrizione e tag. Le ortofoto restano fuori (layer QGIS). Scheda US intera nella stanza (`room_records.py`) e riscritta dal pull: ricostruita altrove, 130 colonne su 131 identiche (i rapporti tornano nella forma completa a quattro elementi: tipo, US, area, sito). Verificato anche su PostgreSQL (database creato vuoto con lo schema di pyArchInit): pull, secondo pull senza effetti, confronto con la stanza a zero differenze; pannello e finestra della stanza nelle undici lingue. Fuori per scelta: i media di reperti/ceramica/tombe/strutture (non sono nell'ambito StratiGraph) |
| Invio dati al nodo (era «submit bundle») | `[FATTO]` | 100% | Sito → em.json → `s3dgraphy.room_import` (stanza creata, file caricati una volta, grafo come operazioni). I file di database restano riferimenti |
| Query stato sync | `[FATTO]` | 95% | Confronto a tre vie con la base dell'ultima sincronizzazione: cambiato qui (si invia), cambiato nella stanza (lo porta il pull), conflitto (mostrato), tolto nella stanza (il pull lo toglie), tolto qui (si invia, solo rapporti fra unità). Il pull non sovrascrive in silenzio lavoro non inviato. Rimozioni nella stanza lette come lapidi CRDT. Verificato su due computer simulati (SQLite) e su PostgreSQL 17 |
| Provenienza dei media (deposito con la scheda) | `[FATTO]` | 100% | `modules/stratigraph/media_provenance.py` + `gui/media_provenance_dialog.py` (5.23.0-alpha): ogni file va nella stanza con la sua scheda `em-bucket-dtc/1` (`POST …/objects`): autore, licenza, data, tipo; valori predefiniti per sito (fotografo, licenza), EXIF prima, data della scheda US se la foto non ne ha; lotti per tipo/giorno/autore; allo scaricamento rilettura con `GET …/objects/{sha}/dtc`. Colonne nuove in `media_table` e `site_table` su SQLite/PostgreSQL esistenti, template vuoti e SQL di creazione. 10 lingue. |
| Cosa è cambiato nella stanza | `[FATTO]` | 100% | `modules/stratigraph/room_changes.py` + `gui/stratigraph_changes_dialog.py` (5.20.0-alpha): le operazioni arrivate dopo l'ultima sincronizzazione (`GET …/ops?after=<cursore della base>`), descritte per unità come nella scheda (campo · prima barrato → dopo, chi, quando; rapporti come voci; foto; unità nuove), con lo stato rispetto al database (da scaricare / già qui / cambiato anche qui). I campi che nella stanza stanno su nodi collegati (interpretazione…) tornano alla loro US via `RowReader`. Solo lettura; 10 lingue; tema di pyArchInit. Dalla 5.22.0 i colleghi hanno il nome che dà il nodo (`/changes?detail=1`, server dev148+); su un nodo più vecchio resta l'ORCID. |
| Geometrie nella stanza | `[FATTO]` | 85% | Nei due sensi: sito, saggi, aree/settori, tagli (US negative) partono come impronte WKT+CRS (SQLite e PostGIS) e il pull le riscrive nei layer GIS (`room_geometry.py`): aggiunge ciò che manca, lascia ciò che è uguale, non sovrascrive mai un disegno locale diverso (lo segnala); trasformazione di CRS con OGR, layer senza CRS (srid -1) gestiti. I poligoni delle US positive viaggiano come piante di scavo (vedi riga sotto) |
| Piante di scavo (US positive) | `[FATTO]` | 80% | Forma decisa da E.D. in s3Dgraphy#44: un documento «Piante di scavo · sito», una RMDoc per pianta (US + data + layer), geometria in un file GeoJSON con CRS caricato nel bucket come le foto; la US raggiunge la pianta con `has_linked_resource` sulla stessa risorsa (nel modello dati non c'è un arco US↔RMDoc). Pull: scritte nei layer US/USM solo dove manca il disegno, mai sopra un disegno locale; confronto con unioni OGR rese valide. `room_plans.py`, 5.17.0-alpha. Verificato SQLite e PostGIS: 56/56 identiche. Legame diretto US→GeoJSON confermato da E.D. (s3Dgraphy#44, 27 nov). Una pianta nuova viaggia solo con un nuovo «Invia il sito» |
| Prestazioni | `[FATTO]` | 90% | Misurato 26 nov: 3.060 US → export 17,8 s (era 47,8), confronto a tre vie < 2 s, pull in database vuoto 4,0 s, secondo pull 2,8 s. s3Dgraphy#27 chiusa il 15 dic: esportazione GraphML su dev195 0,28 s per 758 US, 11,5 s per 9.854 US (alla segnalazione 990 US non finivano in 30 minuti). Accelerazione Rust 5.26.2: riduzione transitiva del matrix 6–45×, IDW 5–32× |
| Recupero errori validazione | `[FATTO]` | 100% | `room_outcome.py` + `gui/stratigraph_outcome_dialog.py` (5.26.3-alpha): la risposta del nodo scheda per scheda (scheda, cosa, esito, perché), nel registro e in una tabella da copiare; rifiuti spiegati (valore più recente nella stanza, scheda tolta, campo sconosciuto, lingua non valida, permesso, modello dati), «già presente» solo contato; i conflitti che il nodo restituisce (il valore di un collega sostituito) mostrati con chi e quando. La base avanza per ciò che la stanza ha preso, non più tutto-o-niente. Verificato sul dev-stack (server dev149 / s3dgraphy dev195). 11 lingue |
| Retry su fallimento | `[FATTO]` | 100% | Backoff esponenziale in SyncOrchestrator; l'invio a una stanza è idempotente (un secondo invio non duplica) |
| Un progetto EMStudio fino alla stanza e ritorno | `[FATTO]` | 100% | Provato 27 nov 2026 con TempluMare v3.2 (E.D.): import in pyArchInit vuoto (851 schede, 106 media, con «Ricava piante e prospetti dai modelli 3D» 65 piante e 320 prospetti in un DB EPSG:31700 o 3844), invio (7.878 operazioni, 0 rifiutate, 129 piante come GeoJSON), pull in un altro DB vuoto: 851 schede, 106 media, rapporti identici. Correzioni 5.19.1–5.19.3: identità dei media importati, indirizzi delle risorse ricordate, `doc_usv` delle schede DOC, niente rapporti di una scheda con sé stessa |

**File creati**: `modules/stratigraph/node_client.py`, `gui/stratigraph_room_dialog.py`, `scripts/stratigraph_send_site.py`
**Verificato**: dev-stack di stratigraph-server con Keycloak attivo — login completo, sito di esempio in 4 grafi (844 operazioni, 0 rifiutate), 401 senza token, 403 senza ruolo

---

### 3.6 Stabilità degli Identificatori

> ID stabili tra sessioni e tra export multipli. Merge/update invece di duplicazione.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| UUID v4 per entità core | `[FATTO]` | 100% | Colonna `entity_uuid` aggiunta a 19 tabelle |
| Generazione UUID automatica | `[FATTO]` | 100% | Auto-generato in entity `__init__` + `uuid_manager.py` |
| Mappatura UUID → URI | `[FATTO]` | 100% | `build_uri()` in uuid\_manager.py |
| Preservazione UUID in sync | `[FATTO]` | 100% | Verificato il 15 dic 2026 (5.27.2-alpha) sul database d'esempio, SQLite→SQLite, nelle quattro modalità di `database_sync.py` (upload, download, differenziali): 11.308 UUID su 11.308 arrivati identici. Prima ne mancavano 600–800: le schede del cantiere (personale, presenze, attrezzature, budget, computo metrico) non erano nell'elenco delle tabelle e `tomba_table` era saltata perché nei file SQLite distribuiti non dichiara una chiave primaria (ora vale la colonna `id_…`). La migrazione fra database (`db_migrator.py`) portava gli `entity_uuid` ma perdeva il `node_uuid` di US, materiali e periodi (colonna fuori dal mapper: un database migrato non riconosceva più le sue US nella stanza): ora lo copia anche quando rinumera le righe |
| Preservazione UUID in export/import | `[PARZIALE]` | 90% | Stanza (invio/pull, verificato su due «computer» col dev-stack): US 50/50 `node_uuid` ed `entity_uuid` uguali, sito 1/1, foto 150/150. File em.json: `node_uuid` delle US come id dei nodi (51/51); l'`entity_uuid` viaggia nella stanza, non nel file. Export della scheda US (JSON, GraphML, CIDOC-CRM JSON-LD e Turtle, matrice per fasi): dalla 5.27.2 (la matrice per fasi dalla 5.27.3, tabella `units`) portano l'`entity_uuid` (51/51) e in CIDOC l'unità è `urn:uuid:<entity_uuid>` con un E42 «UUID». **Manca**: i periodi tornano dalla stanza con UUID nuovi finché l'id dell'epoca è `epoch_<periodo>_<fase>`. E.D. ha deciso (s3Dgraphy#49, 15 dic): l'id diventa il `node_uuid` della riga; PR della libreria aperta (s3Dgraphy#50). pyArchInit è pronto dalla 5.27.4 (legge periodo e fase dai dati dell'epoca e salva l'id come `node_uuid` della riga): basta la dev che la contiene |
| Migration dati esistenti | `[FATTO]` | 100% | `add_uuid_support.py` integrato nel flusso di connessione |
| Schema SQL aggiornati | `[FATTO]` | 100% | entity\_uuid in schema PostgreSQL, SQLite, views, template DB |

**File creati/modificati**:
- `modules/db/add_uuid_support.py` — migration automatica al primo avvio
- `modules/db/pyarchinit_db_manager.py` — hook UUID nel metodo `connection()`
- `modules/db/entities/*.py` — 19 entità con `entity_uuid=None` + auto-generazione
- `modules/db/structures/*.py` — 19 strutture con colonna `entity_uuid`
- `modules/db/structures_metadata/*.py` — 18 strutture metadata aggiornate
- `resources/dbfiles/pyarchinit_schema_updated.sql` — schema PostgreSQL
- `resources/dbfiles/pyarchinit_schema_clean.sql` — schema PostgreSQL clean
- `resources/dbfiles/pyarchinit_update_postgres.sql` — migration PostgreSQL
- `resources/dbfiles/pyarchinit_update_sqlite.sql` — migration SQLite
- `resources/dbfiles/create_view.sql` — views con entity\_uuid
- `resources/dbfiles/create_view_updated.sql` — views aggiornate
- `resources/dbfiles/pyarchinit.sqlite` — template SQLite
- `resources/dbfiles/pyarchinit_db.sqlite` — DB esempio SQLite

---

### 3.7 Autenticazione e Sicurezza

> Token-based quando connesso + autenticazione locale offline.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Auth locale (offline) | `[FATTO]` | 90% | `user_management_dialog.py` + `permission_handler.py` |
| Auth token StratiGraph | `[FATTO]` | 95% | OIDC Authorization Code + PKCE (S256) con il client nativo che il nodo indica (`native_client_id`), ritorno su `127.0.0.1`; nessuna password in pyArchInit. Client Keycloak dedicato `pyarchinit` pronto (`docs/stratigraph/keycloak-client-pyarchinit.json`, importato nel realm del dev-stack); sul nodo CNR si usa ancora `em-tools`: da chiedere a chi gestisce il nodo |
| Token storage sicuro | `[FATTO]` | 100% | Per scelta il token **non viene salvato**: resta in memoria nella finestra |
| Token refresh automatico | `[FATTO]` | 100% | `NodeSession.access_token()` rinnova a meno di 30 s dalla scadenza (verificato sul Keycloak del dev-stack); un rinnovo rifiutato chiede un nuovo accesso |
| Fallback offline su scadenza token | `[FATTO]` | 100% | 5.26.3-alpha: il lavoro è sempre nel database, il nodo è solo dove va. Senza rete (anche durante il rinnovo del token) la sessione resta e la stanza è segnata «in attesa» (`room_state.mark_pending`, `pending.json` accanto alla base, database senza password); accesso rifiutato → sessione chiusa, «accedi di nuovo». Il pannello StratiGraph elenca le stanze in attesa e, quando la rete torna, dice cosa fare; il segno sparisce al primo scambio riuscito. Niente coda: il confronto successivo ritrova il lavoro da base e database. La macchina a stati dei bundle (Fase 2) resta per i bundle |

**File**: `modules/stratigraph/node_client.py` (`NodeSession`, `error_kind`), `modules/stratigraph/room_state.py` (segni di attesa), `gui/stratigraph_room_dialog.py`, `gui/stratigraph_sync_panel.py`. Il token non viene salvato: `credentials.py` non serve

---

### 3.8 Integrazione SDK Python WP4

> Librerie Python riusabili per accesso KG, autenticazione, sync, I/O dati.

| Sotto-requisito | Stato | % | Note |
|-----------------|-------|---|------|
| Installazione dipendenze WP4 | `[FATTO]` | 100% | La libreria condivisa è s3dgraphy (pin esatto `1.6.0.dev260` in `requirements.txt` dalla 5.34.3-alpha): i campi della scheda viaggiano come nodi e archi (`s3dgraphy.unit_row`), il `data` di un'unità tiene solo `node_uuid`; dalla dev144 `quad_par` è il luogo `quadrato` e schedatore/direttore/responsabile tornano col pull (autori di atti) |
| Wrapper per accesso KG | `[FATTO]` | 90% | Stanze via REST in `node_client.py`; Catalogo del nodo in `catalog_client.py` (5.27.0-alpha): indirizzo dichiarato dal nodo (`GET /v1/node` → `offers`), ricerca degli studi pubblicati (testo, licenza, tipo; elenco o per gemello digitale), registro dei gemelli digitali (`/catalog/twins`, dice quali registri ha interrogato), scheda, em.json scaricato e importato con l'importazione em.json di pyArchInit. Visibilità decisa dal Catalogo: senza accesso solo gli studi pubblici, con accesso anche le schede riservate, il contenuto solo con un ruolo nella stanza dello studio. Non c'è ancora un endpoint SPARQL del grafo da interrogare: il Catalogo è la porta di lettura che il nodo offre |
| Wrapper per auth WP4 | `[FATTO]` | 100% | Vedi 3.7 |
| Wrapper per sync WP4 | `[PARZIALE]` | 70% | Sito ↔ stanza nei due sensi: invio del sito, invio delle modifiche, pull, base e cursore, media, geometrie e piante. Resta la sincronizzazione campo ↔ cloud fra nodi, ancora aperta lato WP4 (`docs/SYNC-FIELD-TO-CLOUD.md` del server, decisioni D1–D5 con PSNC) |
| Wrapper per I/O dati WP4 | `[FATTO]` | 100% | em.json via `s3dgraphy.room_import`, il motore usato anche da EMStudio ed EM Tools |

**File**: nessun `wp4_sdk_wrapper.py`: la «SDK» è s3dgraphy (pin in `requirements.txt`) più la REST del nodo, usate da `modules/stratigraph/node_client.py`, `room_*.py`, `media_provenance.py`

---

## 4. Piano di Implementazione

### Struttura moduli nuovi

Tutti i nuovi moduli vanno nella directory `modules/stratigraph/`. Questo isola completamente il codice StratiGraph dal core di PyArchInit.

```
modules/stratigraph/
    __init__.py                # Exports pubblici Fase 1 + Fase 2
    bundle_creator.py          # Fase 1 — generazione bundle ZIP
    bundle_manifest.py         # Fase 1 — manifest JSON + BMD
    bundle_validator.py        # Fase 1 — validazione pre-export
    uuid_manager.py            # Fase 1 — gestione UUID entità
    sync_state_machine.py      # Fase 2 — macchina a 6 stati
    sync_queue.py              # Fase 2 — coda operazioni pendenti (SQLite)
    connectivity_monitor.py    # Fase 2 — rilevamento connettività
    sync_orchestrator.py       # Fase 2 — orchestratore automatico
    node_client.py             # Fase 3 — accesso al nodo (PKCE), invio del sito, errori
    room_state.py              # Fase 3 — base, cursore, segni di attesa per stanza
    room_sync.py               # Fase 3 — confronto a tre vie, invio modifiche, pull
    room_outcome.py            # Fase 3 — risposta del nodo scheda per scheda
    catalog_client.py          # Fase 3 — Catalogo del nodo: studi, gemelli digitali, em.json
    room_media.py / room_geometry.py / room_plans.py / room_records.py
                               # Fase 3 — media, impronte, piante, scheda intera
    room_changes.py            # Fase 3 — cosa è cambiato nella stanza
    media_provenance.py        # Fase 3 — deposito con la scheda em-bucket-dtc/1

gui/
    stratigraph_sync_panel.py  # Fase 2 — dock widget stato sync (+ stanze in attesa)
    stratigraph_room_dialog.py # Fase 3 — finestra della stanza
    stratigraph_outcome_dialog.py # Fase 3 — esito dell'invio, scheda per scheda
    stratigraph_catalog_dialog.py # Fase 3 — «Cerca nel Catalogo…»

scripts/
    stratigraph_mock_server.py # Testing — mock server KG per test locale
```

---

### Fase 1 — Fondamenta (M7–M10)

**Obiettivo**: UUID stabili, sistema bundle, validazione pre-export.
**Dipendenze esterne**: Nessuna (lavoro autonomo).

#### Task 1.1 — Aggiungere UUID a tutte le entità

- **Cosa**: Colonna `entity_uuid` (TEXT, UUID v4) in ogni tabella principale
- **Dove**: Migration SQL + modifica strutture e entità
- **Come**:
  1. Migration SQL: `ALTER TABLE <table> ADD COLUMN entity_uuid TEXT;`
  2. Trigger o logica applicativa: generare UUID alla creazione
  3. Script migrazione: generare UUID per record esistenti
  4. Aggiornare `database_sync.py` per preservare UUID
- **Tabelle coinvolte**: `site_table`, `us_table`, `inventario_materiali_table`, `tomba_table`, `periodizzazione_table`, `struttura_table`, `campioni_table`, `individui_table`, `tafonomia_table`, `pottery_table`, `media_table`, `media_thumb_table`, `media_entity_to_table`, `fauna_table`, `ut_table`, `tma_materiali_ripetibili`, `tma_materiali_archeologici`
- **Impatto**: BASSO — aggiunge colonna, non modifica logica esistente
- **Stato**: `[FATTO]` | **95%** (colonne aggiunte a 19 tabelle, migration automatica al primo avvio, schema SQL/SQLite aggiornati, auto-generazione in entity. Manca solo integrazione con database_sync.py per preservazione UUID in sync)

#### Task 1.2 — Modulo UUID Manager

- **Cosa**: Classe per generazione, validazione e gestione UUID
- **Dove**: `modules/stratigraph/uuid_manager.py`
- **Come**:
  1. `generate_uuid()` — genera UUID v4
  2. `ensure_uuid(record)` — assegna UUID se mancante
  3. `build_uri(entity_type, uuid)` — costruisce URI persistente
  4. `validate_uuid(value)` — verifica formato
- **Impatto**: NESSUNO — modulo nuovo
- **Stato**: `[FATTO]` | **100%**

#### Task 1.3 — Bundle Creator

- **Cosa**: Generazione bundle ZIP con struttura directory standardizzata
- **Dove**: `modules/stratigraph/bundle_creator.py`
- **Come**:
  1. Classe `BundleCreator` che raccoglie dati da export esistenti
  2. Crea struttura directory: `data/`, `metadata/`, `manifest.json`
  3. Include export CIDOC-CRM (JSON-LD), GeoPackage, media
  4. Genera hash SHA-256 per ogni file
  5. Crea ZIP finale
- **Usa**: `cidoc_crm_mapper.py`, `gna_exporter.py`, `hashlib`
- **Impatto**: NESSUNO — modulo nuovo che riusa funzioni esistenti
- **Stato**: `[FATTO]` | **100%**

#### Task 1.4 — Bundle Manifest e BMD

- **Cosa**: Generazione manifest JSON con i 6 campi BMD obbligatori
- **Dove**: `modules/stratigraph/bundle_manifest.py`
- **Come**:
  1. Classe `BundleManifest` con i 6 campi BMD:
     - `schema_version`: versione schema bundle (da WP4, default `"1.0"`)
     - `tool_id`: `"pyarchinit"` + versione plugin
     - `provenance`: utente, organizzazione, ruolo, timestamp creazione
     - `integrity_hash`: SHA-256 del contenuto bundle
     - `export_timestamp`: ISO 8601 UTC
     - `ontology_references`: lista URI ontologie usate (CIDOC-CRM, CRMdig, ecc.)
  2. `generate()` — crea manifest completo
  3. `to_json()` — serializza
  4. Lista file inclusi con path relativo e hash individuale
- **Impatto**: NESSUNO — modulo nuovo
- **Stato**: `[FATTO]` | **100%**

#### Task 1.5 — Bundle Validator

- **Cosa**: Validazione pre-export con report warning/errori
- **Dove**: `modules/stratigraph/bundle_validator.py`
- **Come**:
  1. Classe `BundleValidator` con metodi:
     - `validate_bmd()` — verifica 6 campi presenti e validi
     - `validate_files()` — verifica che i file nel manifest esistano
     - `validate_ids()` — verifica coerenza UUID (no mancanti, no duplicati)
     - `validate_ontology_refs()` — verifica URI ontologie risolvibili
     - `validate_data()` — riusa `validation_tools.py` per dati archeologici
  2. Output: lista di `ValidationResult(level, code, message, context)`
  3. Livelli: `ERROR` (blocca export), `WARNING` (segnala, non blocca)
- **Usa**: `modules/report/validation_tools.py`
- **Impatto**: BASSO — estende validazione esistente
- **Stato**: `[FATTO]` | **100%**

---

### Fase 2 — Offline-First (M10–M14)

**Obiettivo**: State machine, coda sync, monitoring connettività, UI feedback.
**Dipendenze esterne**: Specifiche micro-server da WP4 (parziale).

#### Task 2.1 — Sync State Machine

- **Cosa**: Macchina a 6 stati con transizioni e segnali Qt
- **Dove**: `modules/stratigraph/sync_state_machine.py`
- **Come**:
  1. Enum `SyncState`: `OFFLINE_EDITING`, `LOCAL_EXPORT`, `LOCAL_VALIDATION`, `QUEUED_FOR_SYNC`, `SYNC_SUCCESS`, `SYNC_FAILED`
  2. Classe `SyncStateMachine(QObject)` con:
     - `current_state` property
     - `transition(new_state)` con validazione transizioni ammesse
     - Segnale Qt `state_changed(old_state, new_state)`
     - Log transizioni con timestamp
     - Persistenza stato in `QgsSettings`
  3. Transizioni valide:
     - `OFFLINE_EDITING` → `LOCAL_EXPORT`
     - `LOCAL_EXPORT` → `LOCAL_VALIDATION`
     - `LOCAL_VALIDATION` → `QUEUED_FOR_SYNC` | `OFFLINE_EDITING` (se validazione fallisce)
     - `QUEUED_FOR_SYNC` → `SYNC_SUCCESS` | `SYNC_FAILED`
     - `SYNC_FAILED` → `QUEUED_FOR_SYNC` (retry)
     - `SYNC_SUCCESS` → `OFFLINE_EDITING`
- **Impatto**: NESSUNO — modulo nuovo
- **Stato**: `[FATTO]` | **100%**

#### Task 2.2 — Sync Queue

- **Cosa**: Coda persistente di bundle pronti per la sincronizzazione
- **Dove**: `modules/stratigraph/sync_queue.py`
- **Come**:
  1. Tabella SQLite locale `stratigraph_sync_queue`:
     - `id` INTEGER PK
     - `bundle_path` TEXT — percorso bundle ZIP locale
     - `created_at` TIMESTAMP
     - `status` TEXT — `pending`, `uploading`, `completed`, `failed`
     - `attempts` INTEGER — numero tentativi
     - `last_attempt_at` TIMESTAMP
     - `last_error` TEXT
     - `bundle_hash` TEXT — SHA-256 per verifica integrità
  2. Classe `SyncQueue`:
     - `enqueue(bundle_path)` — aggiunge bundle alla coda
     - `dequeue()` — prende prossimo pending
     - `mark_completed(id)`, `mark_failed(id, error)`
     - `get_pending()` — lista bundle da sincronizzare
     - `retry_failed()` — ri-accoda bundle falliti
     - `cleanup_completed(older_than_days)` — pulizia
- **Impatto**: BASSO — nuova tabella locale, non tocca tabelle esistenti
- **Stato**: `[FATTO]` | **100%**

#### Task 2.3 — Connectivity Monitor

- **Cosa**: Rilevamento periodico della connessione verso micro-server WP4
- **Dove**: `modules/stratigraph/connectivity_monitor.py`
- **Come**:
  1. Classe `ConnectivityMonitor(QObject)`:
     - Timer Qt con intervallo configurabile (default 30s)
     - Ping verso endpoint health-check micro-server
     - Segnali: `connection_available()`, `connection_lost()`
     - Stato corrente: `is_online` property
     - Debounce: conferma cambio stato dopo N check consecutivi
  2. Usa `QgsNetworkAccessManager` per i check HTTP
- **Impatto**: NESSUNO — modulo nuovo
- **Stato**: `[FATTO]` | **100%**

#### Task 2.4 — Pannello UI Stato Sync

- **Cosa**: Widget Qt integrato nel pannello principale PyArchInit
- **Dove**: `gui/stratigraph_sync_panel.py`
- **Come**:
  1. Classe `StratiGraphSyncPanel(QDockWidget)`:
     - Indicatore stato corrente (icona + testo)
     - Indicatore connettività (online/offline)
     - Contatore bundle in coda
     - Ultimo sync: timestamp + esito
     - Pulsanti: "Esporta Bundle", "Sincronizza Ora", "Vedi Coda"
     - Log recente transizioni di stato
     - Dialog modale per visualizzare dettaglio coda
  2. Connesso a segnali di `SyncStateMachine` e `ConnectivityMonitor`
  3. Integrato come dock widget con toggle da toolbar
- **Impatto**: BASSO — nuovo widget, non modifica UI esistente
- **Stato**: `[FATTO]` | **100%**

#### Task 2.5 — Orchestratore Sync Automatica

- **Cosa**: Coordinamento tra state machine, coda, connectivity e sync engine
- **Dove**: `modules/stratigraph/sync_orchestrator.py`
- **Come**:
  1. Classe `SyncOrchestrator(QObject)`:
     - Ascolta `connection_available()` dal monitor
     - Quando online: processa coda bundle automaticamente
     - Retry con backoff esponenziale (30s, 1m, 2m, 5m, max 15m)
     - Aggiorna state machine ad ogni transizione
     - Emette segnali per UI
     - Upload HTTP POST temporaneo (fino a API WP4)
  2. Pipeline: export → validate → enqueue → upload
- **Impatto**: BASSO — orchestra moduli esistenti
- **Stato**: `[FATTO]` | **100%**

---

### Fase 3 — Integrazione WP4 (M12–M16)

**Obiettivo**: Client API, autenticazione StratiGraph, integrazione SDK.
**Dipendenze esterne**: ~~CRITICA — richiede specifiche API e SDK da WP4~~ → sbloccata: lo StratiGraph Server e s3dgraphy forniscono API, identità e motore di importazione. Resta aperta la sincronizzazione campo ↔ cloud fra nodi (decisioni D1–D5 con PSNC).
**Avviata**: 26 nov 2026, release 5.14.0-alpha. Il disegno dei task qui sotto (bundle, `api_client.py`, `auth_stratigraph.py`) è superato dal modello a stanze e operazioni: lo stato reale è nelle tabelle §3.5, §3.7, §3.8.
**Stato al 15 dic 2026 (5.27.3-alpha)**: fatto tutto ciò che dipende solo da pyArchInit: stanze nei due sensi, query sul Catalogo (5.27.0), base della stanza da `s3dgraphy.room_base` (5.27.1, dev196), UUID verificati in sincronizzazione, migrazione ed export (5.27.2), «Prova il nodo» (5.27.3). Aspettano altri: la sincronizzazione fra nodi (D1–D5, WP4/PSNC) e il nodo istituzionale PSNC (board #35/#36); il client Keycloak `pyarchinit` sul nodo CNR (oggi si entra come `em-tools`); s3Dgraphy PR #48 (timbro delle operazioni inviate, #47), s3Dgraphy#49 (id delle epoche: i periodi perdono gli UUID passando dalla stanza), stratigraph-catalog#1 (chi pubblica nel Catalogo, oggi vuoto sul dev-stack e al CNR); `resolve_pid` del Task 3.3 non ha ancora un servizio di identificativi persistenti a cui chiedere.

#### Task 3.1 — Client API StratiGraph

- **Cosa**: Client HTTP per interazione con servizi StratiGraph
- **Dove**: `modules/stratigraph/api_client.py`
- **Come**:
  1. Classe `StratiGraphClient`:
     - `authenticate(username, password)` → token
     - `submit_bundle(bundle_path)` → submission_id
     - `get_sync_status(submission_id)` → stato
     - `get_validation_errors(submission_id)` → lista errori
     - `retry_submission(submission_id)` → nuovo tentativo
  2. Basato su `NetworkAccessManager` esistente
  3. Gestione errori HTTP con retry
  4. Configurazione endpoint via `QgsSettings`
- **Dipendenza**: sbloccata (StratiGraph Server)
- **Impatto**: NESSUNO — modulo nuovo
- **Stato**: `[FATTO]` | **100%** — realizzato come `node_client.py` + `room_*.py` (stanze e operazioni, non bundle): invio, stato con il confronto a tre vie, errori scheda per scheda (`room_outcome.py`), nuovo tentativo idempotente

#### Task 3.2 — Autenticazione StratiGraph

- **Cosa**: Gestione token StratiGraph con fallback offline
- **Dove**: `modules/stratigraph/auth_stratigraph.py`
- **Come**:
  1. Classe `StratiGraphAuth`:
     - `login(username, password)` → token
     - `refresh_token()` → nuovo token
     - `is_authenticated()` → bool
     - `get_token()` → token corrente (o None se scaduto)
     - Token storage via `credentials.py` esistente
  2. Pattern: riusare logica JWT da `unibo_filemanager_backend.py`
  3. Fallback: se token scaduto e offline, permettere operazioni locali
- **Dipendenza**: sbloccata (Keycloak del nodo)
- **Impatto**: BASSO — non serve più estendere `credentials.py`
- **Stato**: `[FATTO]` | **100%** — login nativo PKCE in `node_client.py`, senza username/password in pyArchInit; rinnovo automatico del token (`NodeSession`); senza rete o con l'accesso scaduto il lavoro resta locale e la stanza è segnata in attesa (5.26.3-alpha)

#### Task 3.3 — Wrapper SDK WP4

- **Cosa**: Layer di astrazione sopra le librerie Python di WP4
- **Dove**: `modules/stratigraph/wp4_sdk_wrapper.py`
- **Come**:
  1. Import condizionale delle librerie WP4 (graceful degradation se non installate)
  2. Classe `WP4SDKWrapper`:
     - `query_knowledge_graph(sparql)` → risultati
     - `push_to_knowledge_graph(jsonld_data)` → status
     - `resolve_pid(entity_uuid)` → URI/PID esterno
  3. Aggiungere dipendenze WP4 a `requirements.txt`
  4. Gestire installazione via `modules_installer.py`
- **Dipendenza**: sbloccata — la «SDK» è s3dgraphy (`room_import`) più la REST del server
- **Impatto**: BASSO
- **Stato**: `[PARZIALE]` | **85%** — stanze nei due sensi e query sul Catalogo fatte (`catalog_client.py`, 5.27.0-alpha); resta la sync fra nodi

#### Task 3.4 — Tab StratiGraph nella UI

- **Cosa**: Sezione dedicata nell'interfaccia per login e configurazione StratiGraph
- **Dove**: `gui/user_management_dialog.py` (estensione) o nuovo tab
- **Come**:
  1. Tab "StratiGraph" con:
     - Campi login (username/password)
     - URL micro-server configurabile
     - Stato connessione e token
     - Pulsante test connessione
  2. Integrato nel dialog user management esistente
- **Dipendenza**: nessuna
- **Impatto**: BASSO
- **Stato**: `[FATTO]` | **100%** — finestra «Send site to a room…» dal pannello StratiGraph Sync: indirizzo del nodo ricordato, **Prova il nodo** (5.27.3: versione e tipo del nodo, stessa lingua di pyArchInit — em.json, datamodel, connector API —, accesso disponibile e con quale client, servizi offerti; senza accedere), accesso nel browser con l'identità mostrata e il token rinnovato da solo, invio. Niente campi username/password, per scelta (PKCE)

---

### Fase 4 — Testing e Raffinamento (M15–M18)

**Obiettivo**: Conformità CIDOC-CRM, performance, documentazione.

#### Task 4.1 — Test Conformità CIDOC-CRM

- **Cosa**: Validatore che verifica export contro ontologia CIDOC-CRM ufficiale
- **Dove**: `modules/stratigraph/cidoc_conformance_test.py`
- **Come**:
  1. Caricare ontologia CIDOC-CRM (RDF/OWL)
  2. Verificare che ogni tripla nell'export usi classi/proprietà valide
  3. Verificare che i range e domain siano rispettati
  4. Report conformità con % di copertura
- **Stato**: `[DA FARE]` | **0%**

#### Task 4.2 — Allineamento Mappatura a Specifiche WP3 Finali

- **Cosa**: Aggiornare `cidoc_crm_mapper.py` alle specifiche definitive WP3
- **Dove**: `modules/s3dgraphy/cidoc_crm_mapper.py`
- **Come**:
  1. Integrare nuove classi/proprietà definite da WP3
  2. Aggiungere vocabolari controllati StratiGraph
  3. Verificare strategia PID definitiva
- **Dipendenza**: `[BLOCCATO]` fino a deliverable finali WP3
- **Stato**: `[DA FARE]` | **0%**

#### Task 4.3 — Ottimizzazione Performance

- **Cosa**: Profiling e ottimizzazione per dataset GIS grandi
- **Dove**: vari file
- **Come**:
  1. Profiling tempi di export bundle per dataset > 10.000 record
  2. Profiling query spaziali
  3. Ottimizzazione batch processing
  4. Il query caching in `pyarchinit_db_manager.py` è già presente — verificare efficacia
- **Stato**: `[DA FARE]` | **0%**

#### Task 4.4 — Documentazione Tecnica

- **Cosa**: Documentare API interne, formato bundle, flusso sync per SRS
- **Dove**: `docs/stratigraph/` (nuova directory)
- **Come**:
  1. Descrizione architettura modulo `stratigraph/`
  2. Schema bundle con esempi
  3. Diagramma state machine
  4. Guida integrazione per sviluppatori WP4
- **Stato**: `[DA FARE]` | **0%**

---

## 5. Dipendenze Esterne

**Da WP3:**

- **Ontologia CIDOC-CRM definitiva** -- Classi, proprieta, regole mappatura.
  Impatto se ritarda: mappatura GIS verso KG incompleta. Task bloccati: 4.2
- **Vocabolari controllati StratiGraph** -- Liste termini standardizzati.
  Impatto se ritarda: vocabolari parziali. Task bloccati: 3.1 (parziale)
- **Strategia PID definitiva** -- Regole per URI persistenti.
  Impatto se ritarda: UUID locali ok, PID esterni no. Task bloccati: 1.2 (parziale)

**Da WP4:**

- **Schema bundle** -- Struttura directory, schema manifest.
  Impatto se ritarda: bundle provvisorio funziona, da adattare. Task bloccati: 1.3, 1.4
- **API sincronizzazione** -- Endpoint, formati request/response.
  Impatto se ritarda: sync impossibile. Task bloccati: 3.1
- **SDK Python** -- Librerie per KG, auth, sync.
  Impatto se ritarda: integrazione impossibile. Task bloccati: 3.3
- **Micro-server specs** -- Configurazione, deployment.
  Impatto se ritarda: monitor connettivita generico ok. Task bloccati: 2.3
- **Protocollo autenticazione** -- OAuth/JWT specs, endpoint.
  Impatto se ritarda: auth locale ok, remota no. Task bloccati: 3.2

### Strategia di mitigazione ritardi

Per i task `[BLOCCATO]`, la strategia è:
1. **Implementare con interfacce astratte**: definire le API interne di PyArchInit come se le specifiche fossero note, usando valori placeholder e interfacce che saranno facilmente adattabili.
2. **Mock dei servizi esterni**: `scripts/stratigraph_mock_server.py` simula il server KG di WP4 in locale, permettendo di testare il flusso completo (export → validazione → coda → upload) senza dipendere dall'infrastruttura WP4. Vedi sezione 1.2 per dettagli.
3. **Prioritizzare il lavoro autonomo**: Fase 1 e buona parte di Fase 2 non dipendono da WP3/WP4.

---

## 6. Registro Modifiche

| Data | Autore | Modifica |
|------|--------|----------|
| 2026-02-07 | — | Creazione documento. Analisi stato attuale e gap analysis completata. |
| 2026-02-08 | — | Fase 1: UUID su 19 tabelle, uuid\_manager, bundle\_creator, bundle\_manifest, bundle\_validator. Branch Stratigraph\_00001. |
| 2026-02-08 | — | UUID auto-generazione: entity `__init__` con default `None` + `uuid.uuid4()`. Hook migration in `connection()`. |
| 2026-02-08 | — | Schema SQL: entity\_uuid in schema PostgreSQL, SQLite, views, template DB. Fix nomi tabelle TMA. |
| 2026-02-08 | — | Metadata: versione 5.0.1-alpha, experimental=True. Task 1.5 bundle\_validator completato. |
| 2026-02-08 | — | Fase 2 completata: sync\_state\_machine, sync\_queue, connectivity\_monitor, sync\_orchestrator, stratigraph\_sync\_panel. Integrato in pyarchinitPlugin.py. |
| 2026-02-08 | — | Aggiunta sezione 1.1 (architettura KG) e 1.2 (mock server). Creato `scripts/stratigraph_mock_server.py` per testing locale del flusso sync. |
| 2026-11-27 | — | 5.19.1–5.19.3-alpha: ciclo completo di TempluMare (EMStudio → pyArchInit → stanza → pyArchInit), narrativa HTML con mappa e 3D di nuovo con s3dgraphy dev143+, verifica rapporti nelle 10 lingue, codici EPSG deprecati (31700 → 3844). |
| 2026-11-30 | — | 5.19.7-alpha: s3dgraphy dev149 (come stratigraph-server dev99). Primo giro completo sul nodo CNR di staging (`strativerse-test.ispc.cnr.it`, server dev89, login ORCID, profilo Node editor): invio del sito di esempio (431 nodi, 1055 archi, 153 foto, 56 piante), pull in un database vuoto su un secondo PC (50 US, 150 foto, 500 poligoni), modifiche e rapporti inviati e tornati, nessuna differenza residua da inviare. Stesso risultato sul nodo locale con dev149. Resta solo CON 500, che per scelta non viaggia. |
| 2026-11-30 | — | 5.20.0-alpha: finestra «Cosa è cambiato nella stanza» (dalla finestra della stanza): le modifiche arrivate dopo l'ultima sincronizzazione, una scheda per unità, prima → dopo, chi e quando, e se sono già nel database. Tutorial 32 nelle 10 lingue. |
| 2026-11-30 | — | 5.20.1-alpha: «Chi ha scritto» conta le modifiche come la pagina (un'interpretazione = due operazioni, una modifica). Prova completa sul nodo CNR aggiornato a dev102 / s3dgraphy dev149: andata e ritorno fra due database, finestra delle modifiche corretta. |
| 2026-12-14 | — | 5.22.0-alpha: s3dgraphy dev194 (come stratigraph-server dev148), tre nuovi tipi non stratigrafici della libreria esclusi da us_table; i colleghi con il nome dato dal nodo in «Cosa è cambiato nella stanza». Andata e ritorno a due PC su dev148/dev194 identica a quella su dev102/dev149. |
| 2026-12-14 | — | 5.23.0-alpha: provenienza dei media nel deposito StratiGraph (autore, licenza, data con la scheda `em-bucket-dtc/1`, predefiniti per sito, EXIF, rilettura allo scaricamento); colonne nuove in media_table e site_table su tutti i percorsi del database. |
| 2026-12-14 | — | 5.23.1-alpha: «Applica ora» della provenienza del sito non copre più autore e data scritti dalla fotocamera (EXIF) con il fotografo del sito. Video dimostrativo senza audio della provenienza dei media. |
| 2026-12-14 | — | 5.23.2-alpha: PCSS «LLM as a service» provato con la chiave vera (chat, embedding, Text2SQL sul database di esempio in 10 lingue); elenco dei modelli dai modi di LiteLLM, ripiego con nomi veri, modelli che ragionano richiesti senza ragionamento. |
| 2026-12-14 | — | 5.23.3-alpha: AI provata con tutti i 15 modelli PCSS a parità di domande (chat EN/PL, Text2SQL, RAG, foto, OCR) e report in 8 lingue; risposte nella lingua della domanda (riconosciuta), RAG sulla domanda vera, finestre immagini dal flag «vision» di PCSS, report solo del sito e titoli tradotti. Prossimo: polacco come lingua dell'interfaccia. |
| 2026-12-14 | — | 5.23.4-alpha: report AI nella lingua scelta anche con Claude 5 (lingua ripetuta in ogni chiamata); rapporto di prova PCSS in inglese per Marcin (tabelle, tempi contro OpenAI/Claude, screenshot). |
| 2026-12-14 | — | 5.24.0-alpha: s3dgraphy 1.6.0.dev195 (server dev149): autore senza ORCID registrato per nome (nota solo per nodi vecchi); «Correggi provenienza sul nodo» con l'atto di attribuzione (`POST /v1/corpus/append`); data di scatto letta dall'acquisizione. Verificato su dev-stack dev149/dev195; CNR ancora dev148/dev194. |
| 2026-12-14 | — | 5.25.0-alpha: polacco (`pl_PL`) undicesima lingua — interfaccia, finestre StratiGraph, sigle JS/JSM e rapporti polacchi (innestati in s3dgraphy finché upstream non li ha, compreso il ritorno dalla stanza in polacco), esportazioni PDF, guida in 38 capitoli. |
| 2026-12-14 | — | 5.25.1-alpha: tutte le schede PDF e gli elenchi in 11 lingue — numero di pagina nella lingua, elenchi tombe/US/foto/casse non più solo italiani, errori di US, Individui, Lapidei, Reperti, TMA ed Esporta PDF corretti, lettere polacche con Cambria. |
| 2026-12-15 | — | 5.25.2-alpha: etichette polacche in tutte le schede PDF ed elenchi (US, foto, Individui, Periodizzazione, Campioni, Documentazione, Lapidei, Reperti, analisi UT); testi con «<»/«&» protetti, esportazione US parziale segnalata, scheda reperti con righe che crescono, elenchi casse, Documentazione in/de con etichette proprie. |
| 2026-12-15 | — | 5.25.3-alpha: arabo vero in tutte le schede PDF ed elenchi (arabic-reshaper + python-bidi, font DejaVu Sans, elenchi da destra a sinistra); senza librerie si torna all'inglese. Elenco UT con valori interi, scheda UT con data e numero di pagina nella lingua, elenco TMA senza `LayoutError`. |
| 2026-12-15 | — | 5.25.4-alpha: tutte le schede PDF ed elenchi con etichette proprie in francese, spagnolo, catalano, rumeno, portoghese e greco (Cambria, nomi di file nella lingua); scheda TMA in en/de/pl, Ceramica italiana e suoi elenchi in 11 lingue, valori con «<» protetti, report UT senza parole italiane. |
| 2026-12-15 | — | 5.26.0-alpha: pulsante «Scheda vuota» in tutte le schede (PDF senza valori, campi allungati fino al fondo di ogni pagina, 11 lingue); numero di pagina nella lingua della scheda; rapporti es/ca corretti con i termini vecchi come alias; ΣΜ/ΤΣΜ in greco; 635 traduzioni rumene corrette; strumento d'importazione e impostazioni matrix non più rotti dalle traduzioni. |
| 2026-12-15 | — | 5.26.1-alpha: ricerca immagini in 11 lingue, tipo di entità per codice (non rompibile dalle traduzioni), UT nel menu e «Vai al record» corretto per UT, Reperti e Ceramica. |
| 2026-12-15 | — | 5.26.2-alpha: accelerazione Rust caricata davvero (binari inclusi per Windows, Linux x86_64/ARM con glibc 2.17, macOS Intel e Apple Silicon); riduzione transitiva del matrix riscritta (da O(V³) a 16 ms per 10000 US); ordine stratigrafico lasciato in Python, più veloce. |
| 2026-12-15 | — | 5.26.3-alpha: Fase 3 — errori dell'invio scheda per scheda (`room_outcome.py`, tabella «Esito dell'invio»: rifiuti spiegati, conflitti con chi e quando, base che avanza per ciò che la stanza ha preso) e fallback offline (errori di rete / accesso scaduto distinti, sessione tenuta senza rete, stanze «in attesa» nel pannello, avviso al ritorno della rete). Verificato sul dev-stack dev149/dev195. Documento riallineato: task 3.1/3.2 chiusi, pin s3dgraphy dev195, #27 chiusa, riepilogo globale corretto. |
| 2026-12-15 | — | 5.27.0-alpha: Fase 3 — query sul Catalogo del nodo (`catalog_client.py`, finestra «Cerca nel Catalogo…» dalla finestra della stanza): studi pubblicati (testo, licenza, tipo, per gemello digitale), registro dei gemelli digitali, lettura nel browser, em.json scaricato o importato; dopo l'accesso, avviso se il Catalogo conosce già un gemello simile al sito. Verificato sul Catalogo del dev-stack (anonimo / con accesso / 401 / 403). s3Dgraphy#46 unita. |
| 2026-12-15 | — | 5.27.1-alpha: s3dgraphy dev196; base, cursore, documento vivo e lettura incrementale della stanza da `s3dgraphy.room_base` (#46) al posto del codice di pyArchInit. Le modifiche inviate entrano nella base con l'orologio del campo + 1 ms (senza, un campo già modificato nella stanza le rifiutava come vecchie) e le relazioni tolte con l'orologio della relazione + 1 ms (senza, il segno di rimozione vuoto non le toglieva dal documento vivo). |
| 2026-12-15 | — | 5.27.2-alpha: §3.6 verificata. La sincronizzazione fra database porta ora tutti gli UUID (aggiunte le schede del cantiere, `tomba_table` senza chiave dichiarata non più saltata); la migrazione copia il `node_uuid` di US, materiali e periodi; gli export della scheda US (JSON, GraphML, CIDOC-CRM) portano l'`entity_uuid`, e i due export CIDOC si leggono di nuovo come RDF (il JSON-LD non si scriveva, il Turtle aveva IRI con spazi). Resta aperta l'identità dei periodi nella stanza (domanda a E.D.). |
| 2026-12-15 | — | 5.27.3-alpha: Task 3.4 chiuso — **Prova il nodo** nella finestra della stanza (`node_client.probe`: `/v1/node` e `/v1/auth-config` senza accedere; versione, tipo, lingua parlata confrontata con quella di questo pyArchInit, accesso e client, servizi), testi in 11 lingue, tutorial 32. Matrice per fasi con `entity_uuid`. Verificato sul nodo CNR (dev150, istituzionale) e sul dev-stack (dev149, di cantiere). PR s3Dgraphy #48 per #47; domande aperte s3Dgraphy#49 e stratigraph-catalog#1. |
| 2026-12-15 | — | 5.27.4-alpha: pronto per s3Dgraphy#49 (id dell'epoca = `node_uuid` della riga, deciso da E.D.): al ritorno da una stanza periodo e fase si leggono dai dati dell'epoca prima che dall'id (con un id UUID i periodi sarebbero stati rinumerati, con gli UUID scambiati) e la riga del periodo prende l'id dell'epoca come `node_uuid` (una riga di prima lo impara, uno già presente non si tocca, uno di un'altra riga non si duplica). Funziona con le stanze di oggi e con quelle di domani. |
| 2026-12-15 | — | 5.27.5-alpha: s3dgraphy 1.6.0.dev197. La libreria timbra per la base le modifiche e le rimozioni inviate senza timbro (`room_base.advance(…, author=)`, s3Dgraphy#47/#48, nostra PR) e `apply_op` rifiuta una rimozione senza timbro: tolta la copia locale `room_state._clocked_for_base`. Datamodel 1.6.72 (campioni, MICRO-DM1). Verificato sul dev-stack: due PC, modifiche e rimozione di una relazione, nulla resta da inviare. |
| 2026-12-21 | — | 5.28.0-alpha: la scheda Fauna salva il collegamento alla sua US con `id_us` e con il nuovo `us_uuid` (l'`entity_uuid` della US, stabile fra database e nella stanza); i record vecchi collegati dagli updater dove la US è univoca, mai `id_us` sotto una chiave esterna a cascata. |
| 2026-12-21 | — | 5.29.0-alpha: s3dgraphy resta alla dev197. Provata la dev219 (quella di stratigraph-server): 6 test in più falliscono per due scelte della libreria — i grafi di un sito chiamati con uno slug (MICRO-PT81: `scavo_archeologico`, `scavo|saggio_a`; la riesportazione non ritrova il suo em.json, una stanza già riempita rischia un secondo grafo dello stesso sito) e la mappatura US che esclude `inclusi`, `attivita`, `struttura` (MICRO-PT68: dalla stanza non tornerebbero). Il passaggio aspetta il mapping pyArchInit di E.D. e una prova su una stanza del dev-stack. |
| 2026-12-30 | — | 5.34.0-alpha: s3dgraphy 1.6.0.dev254. Nelle stanze nuove le colonne della scheda US sono nodi e archi secondo il mapping di em-profiles; le stanze riempite prima restano nella loro forma. Tolta `deliver_site`. I rapporti tornano nella lingua del sito. Provato sul nodo di prova del CNR fra due utenti (stanza nuova e stanza della 5.33.5) |
| 2026-12-30 | — | 5.34.1-alpha: scheda US secondo «Unità tipo», linguette in 11 lingue, misure scrivibili, quote dei punti dal GIS e dal DEM. Nessun cambiamento alle stanze: s3dgraphy resta alla dev254. Una sola lunghezza per unità (`lunghezza_max` per le US, `lunghezza_usm` per le USM), come concordato con E.D. per il prossimo mapping. |
| 2026-12-30 | — | 5.34.2-alpha: la scheda US segue solo «Unità tipo», linguette alte con scorrimento, dati murari tolti dalle 480 schede non murarie dell'esempio. Stanze e s3dgraphy (dev254) invariati. |
| 2027-01-02 | — | 5.34.3-alpha: s3dgraphy 1.6.0.dev260. Il plugin riconosce i componenti dei muri (`serCOMP`, mapping 1.13 di em-profiles, in arrivo): seguono la loro unità, non fanno schede. Il concetto di una parola in conflitto non parte da solo; i siti a saggi si riconoscono dal luogo «sito». |

---

## Riepilogo Percentuali Globali

| Area | Completamento |
|------|--------------|
| Mappatura CIDOC-CRM | 80% |
| Vocabolari controllati | 70% |
| Export semantici (JSON-LD, RDF) | 80% |
| Sistema Bundle | 95% |
| Validazione pre-export bundle | 95% |
| UUID/PID stabili | 95% |
| Offline-first (state machine) | 100% |
| Coda sync + orchestratore | 100% |
| UI pannello sync | 100% |
| Client API StratiGraph (stanze) | 100% |
| Auth StratiGraph | 100% |
| SDK WP4 (s3dgraphy + REST del nodo + Catalogo) | 85% |
| Test conformità CIDOC-CRM | 0% |
| Performance optimization | 50% |
| **MEDIA COMPLESSIVA** | **~82%** |
