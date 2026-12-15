# PyArchInit - Konfigurationsanleitung

## Inhaltsverzeichnis
1. [Einführung](#einführung)
2. [Zugriff auf die Konfiguration](#zugriff-auf-die-konfiguration)
3. [Tab Verbindungsparameter](#tab-verbindungsparameter)
4. [Tab DB Installation](#tab-db-installation)
5. [Tab Import-Tools](#tab-import-tools)
6. [Tab Graphviz](#tab-graphviz)
7. [Tab PostgreSQL](#tab-postgresql)
8. [Tab Hilfe](#tab-hilfe)
9. [Tab FTP zu Lizmap](#tab-ftp-zu-lizmap)
10. [Paradata-Arbeitsverzeichnis (nur PostgreSQL)](#paradata-arbeitsverzeichnis-nur-postgresql)

---

## Einführung

Das PyArchInit-Konfigurationsfenster ermöglicht die Einstellung aller Parameter, die für das ordnungsgemäße Funktionieren des Plugins erforderlich sind. Bevor Sie mit der Dokumentation einer archäologischen Ausgrabung beginnen, müssen Sie die Datenbankverbindung und die Ressourcenpfade korrekt konfigurieren.

> **Video-Tutorial**: [Link zum Einführungsvideo der Konfiguration einfügen]

---

## Zugriff auf die Konfiguration

Für den Zugriff auf die Konfiguration:
1. QGIS öffnen
2. Menü **PyArchInit** → **Config**

Oder klicken Sie in der PyArchInit-Toolbar auf das Symbol **Einstellungen**.

![Zugriff auf die Konfiguration](images/01_konfiguration/01_menu_config.png)
*Abbildung 1: Zugriff auf das Konfigurationsfenster über das PyArchInit-Menü*

![PyArchInit-Toolbar](images/01_konfiguration/02_toolbar_config.png)
*Abbildung 2: Konfigurationssymbol in der Toolbar*

---

## Tab Verbindungsparameter

Dies ist die Hauptregisterkarte zur Konfiguration der Datenbankverbindung.

![Tab Verbindungsparameter](images/01_konfiguration/03_tab_parametri_connessione.png)
*Abbildung 3: Tab Verbindungsparameter - Vollständige Ansicht*

### Abschnitt DB-Einstellungen

| Feld | Beschreibung |
|------|-------------|
| **Database** | Datenbanktyp auswählen: `sqlite` (lokal) oder `postgres` (Server) |
| **Host** | PostgreSQL-Serveradresse (z.B. `localhost` oder Server-IP) |
| **DBname** | Datenbankname (z.B. `pyarchinit`) |
| **Port** | Verbindungsport (Standard: `5432` für PostgreSQL) |
| **User** | Benutzername für die Verbindung |
| **Password** | Benutzerpasswort |
| **SSL Mode** | SSL-Modus für PostgreSQL: `allow`, `prefer`, `require`, `disable` |

![DB-Einstellungen](images/01_konfiguration/04_db_settings.png)
*Abbildung 4: Abschnitt DB-Einstellungen*

#### Datenbankauswahl

**SQLite/Spatialite** (Empfohlen für Einzelbenutzer):
- Lokale Datenbank, kein Server erforderlich
- Ideal für individuelle oder kleine Projekte
- Die `.sqlite`-Datei wird im Ordner `pyarchinit_DB_folder` gespeichert

![SQLite-Konfiguration](images/01_konfiguration/05_config_sqlite.png)
*Abbildung 5: Beispiel SQLite-Konfiguration*

**PostgreSQL/PostGIS** (Empfohlen für Teams):
- Datenbank auf Server, Mehrbenutzerzugriff
- PostgreSQL mit PostGIS-Erweiterung erforderlich
- Unterstützt Benutzer- und Rechteverwaltung
- Ideal für große Projekte mit mehreren Bearbeitern

**Wenn der Server nicht antwortet** (ausgeschaltet, Netzwerk oder VPN ausgefallen), wartet pyArchInit höchstens **10 Sekunden** und meldet dann, dass die Verbindung fehlgeschlagen ist, anstatt QGIS einfrieren zu lassen. In einem langsamen Netzwerk lässt sich die Wartezeit verlängern: Fügen Sie in QGIS unter **Einstellungen → Optionen → System → Umgebung** die Variable `PGCONNECT_TIMEOUT` mit der Anzahl der Sekunden (zum Beispiel `30`) hinzu und starten Sie QGIS neu.

![PostgreSQL-Konfiguration](images/01_konfiguration/06_config_postgres.png)
*Abbildung 6: Beispiel PostgreSQL-Konfiguration*

> **Video-Tutorial**: [Link zum Video zur Datenbankkonfiguration einfügen]

### Abschnitt Pfadeinstellungen

| Feld | Beschreibung | Schaltfläche |
|------|-------------|--------------|
| **Thumbnail path** | Pfad zum Speichern der Miniaturbilder | `...` zum Durchsuchen |
| **Image resize** | Pfad für skalierte Bilder | `...` zum Durchsuchen |
| **Logo path** | Pfad zum benutzerdefinierten Logo für Berichte | `...` zum Durchsuchen |

> **Beim ersten Start füllen sich die zwei Pfade von selbst.** pyArchInit
> legt `pyarchinit_Thumbnails_folder` (die Miniaturbilder) und
> `pyarchinit_Resize_folder` (die verkleinerten Bilder) im Datenordner an,
> schreibt die zwei Pfade in die Felder oben und zeichnet dort die Medien
> der Beispieldatenbank: **drei je Datensatz** für SE, Keramik, Funde,
> Gräber, Strukturen und UT. Es sind Platzhalter, und das steht auch auf
> dem Bild. **Felder, die Sie schon ausgefüllt haben, werden nicht
> angetastet** — auch nicht, wenn sie auf ein `webdav://` zeigen.

![Pfadeinstellungen](images/01_konfiguration/07_path_settings.png)
*Abbildung 7: Abschnitt Pfadeinstellungen*

#### Unterstützte Remote-Pfade

PyArchInit unterstützt auch Remote-Speicher:
- **Google Drive**: `gdrive://folder/path/`
- **Dropbox**: `dropbox://folder/path/`
- **Amazon S3**: `s3://bucket/path/`
- **Cloudinary**: `cloudinary://cloud_name/folder/`
- **WebDAV**: `webdav://server/path/`
- **HTTP/HTTPS**: `https://server/path/`

![Remote-Speicher](images/01_konfiguration/08_remote_storage.png)
*Abbildung 8: Beispiel Remote-Speicher-Konfiguration*

> **Medien auf WebDAV konfigurieren.** So verwenden Sie einen WebDAV-Server als Bildspeicher:
>
> 1. **Anmeldedaten** — Dialog **Remote Storage Config**, Tab **WebDAV**: geben Sie *Benutzername* und *Passwort* ein.
> 2. **Verify SSL** (gleicher Tab) — verwendet der Server ein **selbstsigniertes Zertifikat** (typisch für Server unter einer reinen IP-Adresse oder einem nicht standardmäßigen HTTPS-Port), stellen Sie **"Verify SSL" → No (Self-signed certificates)** ein: bei aktivierter Überprüfung gegen einen selbstsignierten Server schlägt die Verbindung stillschweigend fehl. Für Server mit einem gültigen Zertifikat (z. B. Nextcloud/ownCloud) belassen Sie es auf **Yes (Verify certificates)**, was die Standardeinstellung ist.
> 3. **Pfade** — verwenden Sie in den Feldern **Thumbnail path** und **Thumbnail resize** das Format `webdav://server:port/folder/` (z. B. `webdav://192.0.2.10:5006/pyarchinit_media/thumb_resize/`).
> 4. **QGIS neu starten** nach dem Speichern, damit die neuen Speichereinstellungen wirksam werden.

### pyArchInit-5-Datenordner (`~/pyarchinit_5`)

pyArchInit 5 speichert alle Arbeitsdaten — `config.cfg`, Datenbanken, Exporte, Backups, Paradata und den `bin/`-Ordner mit den KI-Werkzeugen — in einem dedizierten Ordner im Home-Verzeichnis: **`~/pyarchinit_5/`**.

Dieser Ordner ist vom klassischen pyArchInit getrennt, das weiterhin **`~/pyarchinit/`** verwendet. Die beiden Versionen teilen daher **keine** Daten, sodass pyArchInit 5 ausgeführt werden kann, während die frühere Installation und deren Datenbanken unberührt bleiben.

**Erster Start — Kopieren vorhandener Daten.** Beim ersten Start von pyArchInit 5 erscheint, sofern `~/pyarchinit_5` noch nicht existiert, aber eine frühere `~/pyarchinit`-Installation gefunden wird, ein Dialog, der fragt, ob Konfiguration und Datenbanken in den neuen Ordner kopiert werden sollen:

- Wählen Sie **Ja**, um `pyarchinit_DB_folder` (also `config.cfg` und die SQLite-Datenbanken) nach `~/pyarchinit_5` zu kopieren, damit Sie sofort mit Ihren vorhandenen Daten weiterarbeiten können.
- Der **`bin/`-Ordner wird nicht kopiert**, da er große KI-Assets enthält (virtuelle Umgebungen für SAM und Keramik, CLIP-Modelle, FAISS-Indizes, API-Schlüsseldateien). Erstellen Sie diese neu, indem Sie die entsprechenden KI-Funktionen erneut ausführen, oder kopieren Sie `~/pyarchinit/bin` manuell nach `~/pyarchinit_5/bin`.
- Wenn Sie **Nein** wählen, erstellt pyArchInit 5 einfach eine neue, leere Ordnerstruktur, wie bei einer Neuinstallation.

> **Neu in 5.13.16-alpha — klarerer erster Start.**
> - Die Frage "Konfiguration und Datenbanken in den neuen Ordner `~/pyarchinit_5` kopieren?" erscheint jetzt immer im Vordergrund, vor allen anderen Fenstern. Vorher konnte sie, vor allem unter Windows, hinter QGIS oder dem Startbildschirm (Splash) verborgen bleiben, und der Start schien zu hängen. Antworten Sie mit **Ja** oder **Nein**, um fortzufahren.
> - Während die fehlenden Python-Pakete installiert werden, bleibt der pyArchInit-Startbildschirm im Vordergrund, mit einem Fortschrittsbalken, der Paket n von N, den Prozentsatz und die verstrichene Zeit anzeigt. Die Installation kann mehrere Minuten dauern: Schließen Sie QGIS nicht. Unter Windows öffnen sich während der Installation keine Konsolenfenster.

> **Neu in 5.13.17-alpha — QGIS 4 und mehrere QGIS-Versionen auf demselben Computer.**
> - Die Python-Pakete von pyArchInit werden mit dem Python der QGIS-Version installiert, die Sie gerade verwenden (zum Beispiel Python 3.12 in QGIS 4). Vorher wurden sie, wenn QGIS 3 und QGIS 4 gemeinsam unter macOS installiert waren, für das Python von QGIS 3 installiert, und QGIS 4 brach mit dem Fehler `No module named 'psycopg2._psycopg'` ab.
> - Enthält der Plugin-Ordner Pakete, die für ein anderes Python installiert wurden (zum Beispiel ein nach QGIS 4 kopiertes QGIS-3-Profil), verschiebt pyArchInit sie beim Start in den Ordner `ext_libs_cp39` (der Name gibt die Python-Version an) und installiert die benötigten Pakete neu: Beim ersten Mal kann das einige Minuten dauern, der Fortschritt wird auf dem Startbildschirm (Splash) angezeigt. Die Meldung erscheint im Protokoll-Bedienfeld von QGIS, Registerkarte "PyArchInit".
> - Die Ordner `ext_libs_cp…` können gelöscht werden. Wenn Sie dasselbe Plugin mit zwei QGIS-Versionen verwenden, stellt pyArchInit den passenden Ordner wieder an seinen Platz, statt neu zu installieren.

**Benutzerdefinierter Speicherort (erweitert).** Um einen anderen Datenordner zu verwenden, setzen Sie die Umgebungsvariable `PYARCHINIT_HOME` vor dem Start von QGIS; wenn gesetzt, überschreibt sie den Standardpfad `~/pyarchinit_5`.

### Abschnitt Experimentell

| Feld | Beschreibung |
|------|-------------|
| **Experimental** | Aktiviert experimentelle Funktionen (`Ja`/`Nein`) |

### Abschnitt Fundort-Aktivierung

| Feld | Beschreibung |
|------|-------------|
| **Aktiviere Fundort-Abfrage** | Wählt den aktiven Fundort zum Filtern der Daten in den Formularen |

Diese Option ist wichtig, wenn Sie mit mehreren archäologischen Fundorten in derselben Datenbank arbeiten. Bei Auswahl eines Fundorts zeigen alle Formulare nur die Daten dieses Fundorts an.

![Fundort-Auswahl](images/01_konfiguration/09_selezione_sito.png)
*Abbildung 9: Auswahl des aktiven Fundorts*

### Aktionsschaltflächen

| Schaltfläche | Funktion |
|--------------|----------|
| **Parameter speichern** | Speichert alle konfigurierten Einstellungen |
| **DB aktualisieren** | Aktualisiert das bestehende Datenbankschema ohne Datenverlust |

### Datenbank-Ausrichtungsfunktionen

| Schaltfläche | Beschreibung |
|--------------|-------------|
| **Postgres ausrichten** | Richtet die PostgreSQL-Datenbankstruktur aus und aktualisiert sie |
| **Spatialite ausrichten** | Richtet die SQLite-Datenbankstruktur aus und aktualisiert sie |
| **EPSG-Code** | EPSG-Code des Datenbank-Referenzsystems eingeben |

![Datenbank-Ausrichtung](images/01_konfiguration/10_allineamento_db.png)
*Abbildung 10: Schaltflächen zur Datenbankausrichtung*

### Zusammenfassung

Der Abschnitt Zusammenfassung zeigt eine Übersicht der aktuellen Einstellungen im HTML-Format.

![Zusammenfassung](images/01_konfiguration/11_summary.png)
*Abbildung 11: Zusammenfassungsbereich mit Konfigurationsübersicht*

---

## Tab DB Installation

Diese Registerkarte ermöglicht das Erstellen einer neuen Datenbank von Grund auf.

![Tab DB Installation](images/01_konfiguration/12_tab_installazione_db.png)
*Abbildung 12: Tab DB Installation - Vollständige Ansicht*

> **Video-Tutorial**: [Link zum Video zur Datenbankinstallation einfügen]

### Datenbank installieren (PostgreSQL/PostGIS)

| Feld | Beschreibung |
|------|-------------|
| **host** | Serveradresse (Standard: `localhost`) |
| **port (5432)** | PostgreSQL-Server-Port |
| **user** | Benutzer mit DB-Erstellungsrechten (z.B. `postgres`) |
| **password** | Benutzerpasswort |
| **db name** | Name der neuen Datenbank (Standard: `pyarchinit`) |
| **SRID auswählen** | Räumliches Referenzsystem (z.B. `4326` für WGS84, `32632` für UTM 32N) |

![PostgreSQL-Installation](images/01_konfiguration/13_install_postgres.png)
*Abbildung 13: PostgreSQL-Datenbankinstallationsformular*

**Schaltfläche Installieren**: Erstellt die Datenbank mit allen erforderlichen Tabellen.

### Datenbank installieren (SpatiaLite)

| Feld | Beschreibung |
|------|-------------|
| **db name** | Datenbankdateiname (Standard: `pyarchinit`) |
| **SRID auswählen** | Räumliches Referenzsystem |

![SQLite-Installation](images/01_konfiguration/14_install_sqlite.png)
*Abbildung 14: SQLite-Datenbankinstallationsformular*

**Schaltfläche Installieren**: Erstellt die lokale SQLite-Datenbank.

### Häufige SRIDs in Deutschland

| SRID | Beschreibung |
|------|-------------|
| 4326 | WGS 84 (geographische Koordinaten) |
| 25832 | ETRS89 / UTM Zone 32N (Deutschland) |
| 25833 | ETRS89 / UTM Zone 33N (Ostdeutschland) |
| 31466 | DHDN / 3-Grad Gauss-Krüger Zone 2 |
| 31467 | DHDN / 3-Grad Gauss-Krüger Zone 3 |

![UTM-Zonen](images/01_konfiguration/15_zone_utm.png)
*Abbildung 15: Karte der UTM-Zonen*

---

## Tab Import-Tools

Diese Registerkarte ermöglicht den Import von Daten aus anderen Datenbanken oder CSV-Dateien.

![Tab Import-Tools](images/01_konfiguration/16_tab_importazione.png)
*Abbildung 16: Tab Import-Tools - Vollständige Ansicht*

> **Video-Tutorial**: [Link zum Video zum Datenimport einfügen]

### Abschnitt Datenimport

#### Quelldatenbank (Ressource)

| Feld | Beschreibung |
|------|-------------|
| **Database** | Quelldatenbanktyp (`sqlite` oder `postgres`) |
| **Host/Port/Username/Password** | Anmeldedaten für PostgreSQL-Quelle |
| **...** | SQLite-Quelldatei auswählen |

![Quelldatenbank](images/01_konfiguration/17_db_sorgente.png)
*Abbildung 17: Quelldatenbank-Konfiguration*

#### Zieldatenbank

| Feld | Beschreibung |
|------|-------------|
| **Database** | Zieldatenbanktyp |
| **Host/Port/Username/Password** | Anmeldedaten für PostgreSQL-Ziel |
| **...** | SQLite-Zieldatei auswählen |

![Zieldatenbank](images/01_konfiguration/18_db_destinazione.png)
*Abbildung 18: Zieldatenbank-Konfiguration*

### Verfügbare Tabellen für Import

| Tabelle | Beschreibung |
|---------|-------------|
| SITE | Archäologische Fundorte |
| US | Stratigraphische Einheiten |
| PERIODIZZAZIONE | Periodisierung und Phasen |
| INVENTARIO_MATERIALI | Fundinventar |
| TMA | Archäologische Materialtabellen |
| POTTERY | Keramik |
| STRUTTURA | Strukturen |
| TOMBA | Gräber |
| SCHEDAIND | Anthropologische Individuen |
| ARCHEOZOOLOGY | Archäozoologische Daten |
| MEDIA | Mediendateien |
| ALL | Alle Tabellen |

### Import-Optionen

| Option | Beschreibung |
|--------|-------------|
| **Replace** | Ersetzt vorhandene Datensätze |
| **Ignore** | Ignoriert Duplikate |
| **Abort** | Bricht bei Fehler ab |
| **Apply Constraints** | Wendet Eindeutigkeitsbeschränkungen auf Thesaurus an |

![Import-Optionen](images/01_konfiguration/19_opzioni_import.png)
*Abbildung 19: Import-Optionen*

### Geometrie-Import

| Layer | Beschreibung |
|-------|-------------|
| PYSITO_POLYGON | Fundort-Polygone |
| PYSITO_POINT | Fundort-Punkte |
| PYUS | Stratigraphische Einheiten |
| PYUSM | Mauerwerk-Einheiten |
| PYQUOTE | Höhenpunkte |
| PYSTRUTTURE | Strukturen |
| PYREPERTI | Funde |
| PYINDIVIDUI | Individuen |

![Geometrie-Import](images/01_konfiguration/20_import_geometrie.png)
*Abbildung 20: Layer-Auswahl für Geometrie-Import*

### Schaltflächen

| Schaltfläche | Funktion |
|--------------|----------|
| **Import Table** | Importiert die Daten der ausgewählten Tabelle |
| **Import Geometry** | Importiert die ausgewählten Geometrien |
| **Konvertiere DB zu Spatialite** | Konvertiert von PostgreSQL zu SQLite |
| **Konvertiere DB zu Postgres** | Konvertiert von SQLite zu PostgreSQL |

---

### Eine Stätte als em.json exportieren (Extended Matrix)

Über den Menüpunkt **pyArchInit → Extended Matrix → Esporta sito in em.json…** (Stätte als em.json exportieren) wandert eine ganze Stätte in das Arbeitsformat der Extended Matrix — dasjenige, das **EMStudio** von Haus aus öffnet.

Was zu erwarten ist:

- pyArchInit listet die Stätten der Datenbank auf: man wählt **eine**;
- die Datei entsteht in `pyarchinit_EM_folder` im Datenordner des Plugins, benannt nach der Stätte (jedes Alphabet: `Al-Khutm.em.json`, `Scavo_archeologico.em.json`);
- bevor sie übergeben wird, **liest pyArchInit die Datei zurück**: ein Export, der sich nicht identisch zurücklesen lässt, wird nicht ausgeliefert;
- am Ende wird gefragt, ob die Datei **gleich in EMStudio geöffnet** werden soll; ist EMStudio nicht installiert, sagt pyArchInit, wo die Datei liegt, und **bietet an, es jetzt zu installieren** (siehe nächsten Abschnitt).

In der Datei steht nur die gewählte Stätte, und jede Einheit kommt als das an, was sie ist:

- **nur die Zeilen dieser Stätte**: in einer Datenbank mit mehreren Stätten geraten Dokumentation und Perioden der anderen Stätten nicht mehr in den Export;
- **jede Einheit mit dem Typ, den sie angibt**: virtuelle Einheiten bleiben virtuell, Sonderfunde und Kontinuitätselemente bleiben sie selbst — so zeichnet EMStudio das richtige Symbol, statt aus allem eine Schicht zu machen;
- **Paradaten reisen als Paradaten**, nicht als stratigraphische Einheiten;
- eine **leere Spalte** des Formulars wird nicht mehr zu einer leeren Eigenschaft im Graphen.

Was das Panel **«Vedi la matrice»** zeichnet, ist genau das, was in der Datei steht: ein Blick darauf ist der schnellste Weg, den Export zu prüfen, bevor er nach EMStudio oder in einen Raum geht.

> **Hinweis**: GraphML überlebt nur als **einmaliger Import aus yEd**; das Format zum Ansehen und Validieren der Matrix ist em.json.

### EMStudio aus dem Menü installieren

**EMStudio** ist der Betrachter der Extended Matrix: ein eigenständiges Programm des Extended-Matrix-Projekts (Lizenz GPL-3). pyArchInit enthält es nicht — es **lädt es herunter und startet es**, wenn man darum bittet.

Mit **pyArchInit → Extended Matrix → Installa EMStudio…** (EMStudio installieren):

1. pyArchInit liest die offiziellen EMStudio-Releases und **wählt das Paket für diesen Rechner** (macOS Apple Silicon, Windows, Linux);
2. vor dem Herunterladen zeigt es ein Fenster mit **Version, Dateiname, Größe, Download-Adresse und Zielordner** — `<pyArchInit-Datenordner>/tools/EMStudio` — und wartet auf ein Ja;
3. nach dem Herunterladen **prüft es den sha256-Fingerabdruck**, den das Release angibt: eine Datei, die nicht passt, wird nicht installiert;
4. auf macOS gehört das **Entfernen der Quarantäne** zur Installation: der Build ist nicht von Apple notarisiert, und ohne diesen Schritt würde das System sagen, die App sei "beschädigt";
5. am Ende wird gemeldet, wohin installiert wurde. War EMStudio schon da, wird gefragt, ob die neueste Version erneut geladen werden soll.

Findet der em.json-Export EMStudio nicht, **schlägt er die Installation gleich vor** und öffnet danach die Datei.

> **Bekannte Grenze**: das heutige Release veröffentlicht kein Paket für **Intel-Macs**. In diesem Fall sagt pyArchInit es und verweist auf die Release-Seite (github.com/ExtendedMatrix/EMStudio/releases), von der man es manuell laden kann.

### Die Matrix innerhalb von QGIS ansehen

Über den Menüpunkt **pyArchInit → Extended Matrix → Vedi la matrice…** (Die Matrix ansehen) wird die Matrix einer Stätte in einem **rechts angedockten Panel** des QGIS-Fensters gezeichnet. Kein EMStudio, kein StratiGraph-Knoten, keine Anmeldung und kein Internet: pyArchInit exportiert die em.json der Stätte nach `pyarchinit_EM_folder` — dieselbe Datei wie die des Eintrags **Esporta sito in em.json…** und die von EMStudio — und zeichnet sie. Seit 5.13.106-alpha hat die rechte Spalte zwei Tabs, **Units** und **Narrative**: Der zweite lässt eine KI die Geschichte der Stätte schreiben (siehe Tutorial 36, §10).

Was zu erwarten ist:

- man wählt die **Stätte** aus einer Liste; das Panel öffnet sich mit der bereits ins Fenster eingepassten Matrix und oben einer Zeile, die sagt, **wie viele Einheiten, wie viele Epochen und wie viele Beziehungen** gezeichnet wurden;
- die Zeichnung hat **ein waagerechtes Band pro Periode/Phase**, das **jüngste oben**, jedes mit seinem Namen, seinen Jahren und seiner eigenen Farbe;
- jede Einheit sitzt im Band der Periode, in der sie entstanden ist, und innerhalb des Bandes entscheidet die Stratigraphie über die Ebene: **was überdeckt, steht über dem, was überdeckt wird**;
- jede Einheit wird mit der **Symbolik der Extended Matrix** gezeichnet, der aus den s3dgraphy-Regeln (siehe Tabelle);
- das **Mausrad** zoomt, ein **Doppelklick** holt die ganze Matrix zurück ins Fenster (wie der Knopf **Adatta** / Einpassen), ein **Klick auf eine Einheit** zeigt ihr Formular im Bereich rechts: Definition, Interpretation, Periode und Phase, Datierung, Areal, Struktur;
- unter dem Formular erscheinen die **Medien dieser SE**: die Vorschaubilder der Fotos mit ihren Namen. Liegen die Bilder auf einem entfernten Speicher, werden die Vorschauen nicht von selbst geholt — ein Knopf **Carica le anteprime** (Vorschauen laden) fordert sie an, denn jede ist eine Netzanfrage;
- der Knopf **Zoom sulla geometria** rückt den Grundriss der Einheit auf der Karte ins Bild. Er ist nur für Einheiten aktiv, die Zeilen des SE-Formulars sind (ein Kontinuitätsknoten oder ein Dokument hat keine Geometrie), und er sucht in den **bereits geladenen Layern**, ohne neue hinzuzufügen. Seit 5.13.110-alpha gewinnt unter den Layern, die die Einheit erkennen können, zuerst die **Genauigkeit der Felder** (das Feld `id_us` der SE-Ansicht, dann die Felder `sito`/`area`/`us` des Formulars, dann die der Zeichnungen `scavo_s`/`area_s`/`us_s`), bei gleichen Feldern die **vollständigere Geometrie** (Polygone, dann Linien, dann Punkte: So gewinnt die Ansicht der Höhen, die dieselben Felder trägt wie die SE-Ansicht, nicht, selbst wenn sie in der Legende ganz oben steht), und nur bei völligem Gleichstand die Reihenfolge der Legende. Trägt kein geladener Layer die Felder, um die Einheit zu erkennen, oder wurde der Grundriss nie gezeichnet, sagt das Panel es, statt nichts zu tun.

| Einheit | Symbol |
|---|---|
| SE — stratigraphische Einheit | Rechteck |
| USVs — strukturelle virtuelle Einheit | blaues Parallelogramm |
| USVn — nicht strukturelle virtuelle Einheit | grünes Sechseck |
| SF — Sonderfund (special find) | olivfarbenes Achteck |
| BR / CON — Kontinuität | schwarze Raute |
| Extraktor | Fünfeck |
| Kombinator | gestricheltes Sechseck |
| Dokument | Ellipse |
| Eigenschaft | gestrichelter Kreis |

**Salva SVG…** (SVG speichern) und **Salva PNG…** (PNG speichern) speichern die Zeichnung, wohin man will. Das **SVG ist vektoriell**: es öffnet sich im Browser oder in Inkscape, lässt sich beliebig vergrößern, ohne unscharf zu werden, und in jeder Größe drucken — auch als Poster.

Dieselbe Matrix öffnet sich auch aus dem Fenster **«Export Extended Matrix»** des SE-Formulars: der Knopf **«Vedi la matrice»** neben **«Apri in EMStudio»** wird nach einem erfolgreichen em.json-Export aktiv und zeichnet die gerade exportierte Datei.

> **Hinweis**: bei einer sehr großen Stätte sagt das Panel es selbst, mit einer Meldung in der QGIS-Meldungsleiste, und empfiehlt, **das SVG zu speichern und außerhalb von QGIS anzusehen**: eine Zeichnung mit Tausenden Einheiten am Bildschirm zu durchfahren ist langsam.

> **Hinweis**: die Matrix wird auch gezeichnet, wenn die Grabung nicht aufgeräumt ist. Beziehungen, die auf ein Paradatum zeigen, bleiben in der Zeichnung, und Einheiten, deren Ebene sich nicht entscheiden lässt, weil die Beziehungen einen Kreis enthalten, werden dennoch gezeichnet: das Panel verweigert keine echte Grabung.

### Eine Stätte an einen StratiGraph-Raum übergeben

Über **pyArchInit → Extended Matrix → Consegna sito alla stanza…** (Stätte an den Raum übergeben) reisen die stratigraphischen Einheiten einer Stätte in einen **Raum** auf einem StratiGraph-Knoten (REST, eine Übergabe auf einmal — keine dauernde Verbindung nötig).

Was zu erwarten ist:

- man wählt die **Stätte**, dann fragt das Fenster nach dem **Knoten** (z. B. `http://127.0.0.1:8020`; für einen institutionellen Knoten `https://knoten.org/em` — auch die Wurzel genügt, `/em` wird von selbst gefunden), dem **Raum** und, nur wenn der Knoten es verlangt, einem **Token** (am besten in der Umgebungsvariablen `STRATIGRAPH_TOKEN`: er wird nie gespeichert);
- das Ergebnis ist ein Satz: *"129 von 129 angewendet"* bei der ersten Übergabe; bei der zweiten *"44 von 129 angewendet, 85 schon vorhanden"* — **Wiederholungen verdoppeln nichts**: Knoten verschmelzen, bekannte Kanten kommen als "schon vorhanden" zurück;
- Zeilen, die keine Raum-Einheiten werden können (Dokumente, Extraktoren, Eigenschaften), stehen unter *Details anzeigen* — nie erfunden;
- **wer übergibt, signiert**: den Autor schreibt der Knoten aus der geprüften Identität, nicht die Payload.

Mit **Extended Matrix → Apri il nodo (stanze)…** (Knoten öffnen (Räume)) öffnet sich der Raum **innerhalb von pyArchInit** (Seitenpanel): verwendet wird Qt WebEngine, wenn das QGIS-Profil es hat, sonst Qt WebKit, das QGIS 3 noch mitliefert — so bleibt das Panel auch dort in QGIS, wo WebEngine fehlt, und der externe Browser ist nur die letzte Zuflucht. Mit konfiguriertem Raum öffnet sich direkt dessen Seite, ohne Raum die Eingangstür des Knotens mit allen Räumen.

---

## Tab Graphviz

Graphviz ist erforderlich, um Harris-Matrix-Diagramme zu generieren.

![Tab Graphviz](images/01_konfiguration/21_tab_graphviz.png)
*Abbildung 21: Tab Graphviz*

### Konfiguration

| Feld | Beschreibung |
|------|-------------|
| **bin-Pfad** | Pfad zum Graphviz `/bin`-Ordner |
| **...** | Durchsuchen zur Ordnerauswahl |
| **Speichern** | Speichert den Pfad in der PATH-Umgebungsvariable |

### Graphviz-Installation

**Windows**: Von https://graphviz.org/download/ herunterladen und installieren

![Graphviz-Download](images/01_konfiguration/22_graphviz_download.png)
*Abbildung 22: Graphviz-Download-Seite*

**macOS**:
```bash
brew install graphviz
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install graphviz
```

Wenn Graphviz bereits korrekt im System-PATH installiert ist, werden die Felder automatisch deaktiviert.

> **Video-Tutorial**: [Link zum Graphviz-Video einfügen]

---

## Tab PostgreSQL

Konfiguration des PostgreSQL-Pfads für erweiterte Operationen.

![Tab PostgreSQL](images/01_konfiguration/23_tab_postgresql.png)
*Abbildung 23: Tab PostgreSQL*

| Feld | Beschreibung |
|------|-------------|
| **bin-Pfad** | Pfad zum PostgreSQL `/bin`-Ordner |
| **...** | Durchsuchen zur Ordnerauswahl |
| **Speichern** | Speichert den Pfad in der PATH-Umgebungsvariable |

Erforderlich für Operationen wie Datenbank-Dump/Restore.

---

## Tab Hilfe

Enthält Hilferessourcen und Dokumentation.

![Tab Hilfe](images/01_konfiguration/24_tab_help.png)
*Abbildung 24: Tab Hilfe*

### Nützliche Links

| Ressource | Beschreibung |
|-----------|-------------|
| **Video-Tutorials** | Links zu YouTube-Video-Tutorials |
| **Online-Dokumentation** | https://pyarchinit.github.io/pyarchinit_doc/index.html |
| **Facebook** | UnaQuantum-Seite |

---

## Tab FTP zu Lizmap

Ermöglicht die Veröffentlichung von Daten auf einem Lizmap-Server für die Webvisualisierung.

![Tab FTP Lizmap](images/01_konfiguration/25_tab_ftp_lizmap.png)
*Abbildung 25: Tab FTP zu Lizmap*

> **Video-Tutorial**: [Link zum Lizmap-Video einfügen]

### FTP-Verbindungsparameter

| Feld | Beschreibung |
|------|-------------|
| **IP-Adresse** | IP-Adresse des FTP-Servers |
| **Port** | FTP-Port (Standard: 21) |
| **User** | FTP-Benutzername |
| **Password** | FTP-Passwort |

### Verfügbare Operationen

| Schaltfläche | Funktion |
|--------------|----------|
| **Verbinden** | Mit FTP-Server verbinden |
| **Trennen** | Vom Server trennen |
| **Verzeichnis wechseln** | Aktuelles Verzeichnis wechseln |
| **Verzeichnis erstellen** | Neues Verzeichnis erstellen |
| **Datei hochladen** | Datei auf Server hochladen |
| **Datei herunterladen** | Datei vom Server herunterladen |
| **Datei löschen** | Datei löschen |
| **Verzeichnis löschen** | Verzeichnis löschen |

---

## Registerkarte Rust Acceleration

pyArchInit enthält ein natives, in Rust geschriebenes Modul (`pyarchinit_core`), das zwei Berechnungen beschleunigt:

- **Heatmaps der UT**: die IDW-Interpolation ist 5- bis 30-mal schneller (mehr bei wenigen Punkten);
- **Export der Harris-Matrix**: die transitive Reduktion erfolgt innerhalb von QGIS, ohne Graphviz `tred` zu starten (10.000 SE in wenigen Hundertstelsekunden).

Das Modul ist für Windows, Linux (x86_64 und ARM) und macOS (Intel und Apple Silicon) bereits im Plugin enthalten: Es muss nichts installiert werden. Die Registerkarte zeigt den Status (**Installed** mit der verwendeten Datei oder **Not installed** mit dem Grund) und die Plattform. Das Kästchen **Enable Rust acceleration** schaltet es sofort ein oder aus.

Ohne Rust verwendet das Plugin den gleichwertigen Python-Code und liefert dieselben Ergebnisse, nur langsamer. Die stratigraphische Reihenfolge bleibt immer in Python: Dort ist sie schneller als Rust.

---

## Paradata-Arbeitsverzeichnis (nur PostgreSQL)

Im **Tab DB Sync** des Konfigurationsfensters befindet sich der Abschnitt **Paradata Workspace**, mit dem Sie das Verzeichnis anpassen können, in dem die Dateien `paradata_<standort>.graphml` und `groups_<standort>.graphml` gespeichert werden, wenn eine PostgreSQL-Datenbank verwendet wird.

> **Nur PostgreSQL**: SQLite-Anwender sind von dieser Einstellung nicht betroffen. Bei SQLite werden Paradata-Dateien weiterhin neben der `.sqlite`-Datei gespeichert (byte-identisches Legacy-Verhalten).

### Standardpfad

Ohne Override ergibt sich der Pfad:

```
~/pyarchinit_5/pyarchinit_DB_folder/<host>_<port>_<dbname>/<standort>/
```

Beispiel: `~/pyarchinit_5/pyarchinit_DB_folder/localhost_5432_pyarchinit/Volterra/`

Es ist der pyArchInit-5-Datenordner; das leere Feld zeigt ihn als Vorschlag an.

### Pfad anpassen

- **Durchsuchen...** öffnet einen Dateidialog zur Auswahl eines Verzeichnisses. Der Pfad wird sofort in den QGIS-QSettings gespeichert.
- Sie können den Pfad auch direkt im Textfeld **eintippen**: Der Wert wird beim Verlassen des Feldes (`editingFinished`-Signal) gespeichert. Ein leerer Wert entfernt den Override.
- **Zurücksetzen** leert das Feld, entfernt den Schlüssel aus den QSettings und stellt den Standardpfad wieder her, `~/pyarchinit_5/pyarchinit_DB_folder` (vor 5.13.124-alpha fiel es fälschlicherweise auf den Ordner von pyArchInit 4 zurück, `~/pyarchinit`).

### Auflösungskette (Priorität)

Innerhalb von QGIS wird der effektive Pfad so bestimmt:

1. Der **Paradata Workspace** dieses Abschnitts (QSettings `pyarchinit/paradata_workspace`), falls gesetzt.
2. Die **Umgebungsvariable `PYARCHINIT_WORKSPACE_DIR`**, falls sie bereits vor dem Start von QGIS gesetzt war (nützlich für CI-/Test-Skripte).
3. Der **Standard** `~/pyarchinit_5/pyarchinit_DB_folder/`, der dem Datenordner folgt (`PYARCHINIT_HOME`, falls gesetzt).

Außerhalb von QGIS (Skripte, Tests, Kommandozeile) zählt nur die Umgebungsvariable, und die Skripte von pyArchInit setzen sie selbst auf den Datenordner. Leere Werte werden übersprungen.

### Wann es wirksam wird

Änderungen sind **sofort wirksam**: Der nächste Zugriff auf ParadataStore / GroupStore (z. B. Speichern von Paradata in einem US-Datensatz oder Export einer Matrix) verwendet den neuen Pfad. **Ein Neustart von QGIS ist nicht erforderlich.**

### Anwendungsfälle

- **Gemeinsames Netzlaufwerk**: Workspace auf einen Netzwerkpfad setzen (z. B. `/Volumes/team/pyarchinit_workspace`), um Paradata zwischen Benutzern auf einer zentralen PostgreSQL-Instanz zu teilen.
- **Separates Backup**: Paradata-Dateien außerhalb des Home-Verzeichnisses ablegen, um getrennte Backups zu erleichtern.
- **Isolierte Tests**: `PYARCHINIT_WORKSPACE_DIR` in Test-Skripten setzen, um den Standard-Workspace nicht zu verschmutzen.

---

## Administrator-Funktionen (nur PostgreSQL)

Bei Verbindung als Administrator erscheint ein zusätzlicher Abschnitt:

![Admin-Funktionen](images/01_konfiguration/26_funzioni_admin.png)
*Abbildung 26: Abschnitt Administrator-Funktionen*

### Benutzer- und Rechteverwaltung
Ermöglicht das Erstellen, Ändern und Löschen von Benutzern mit verschiedenen Zugriffsebenen.

![Benutzerverwaltung](images/01_konfiguration/27_gestione_utenti.png)
*Abbildung 27: Dialog Benutzerverwaltung*

### Echtzeit-Aktivitätsmonitor
Zeigt in Echtzeit die Datenbankaktivitäten und verbundenen Benutzer an.

![Aktivitätsmonitor](images/01_konfiguration/28_monitor_attivita.png)
*Abbildung 28: Echtzeit-Aktivitätsmonitor*

---

## Empfohlener Arbeitsablauf für ein neues Projekt

> **Video-Tutorial**: [Link zum Video des vollständigen Arbeitsablaufs einfügen]

1. **Konfiguration öffnen** über das PyArchInit-Menü
2. **Datenbanktyp wählen** (SQLite für Einzelnutzer, PostgreSQL für Teams)
3. **Tab DB Installation**: Neue Datenbank mit entsprechendem SRID erstellen
4. **Tab Verbindungsparameter**: Verbindungsparameter konfigurieren
5. **Pfade festlegen** für Thumbnails, Resize und Logo
6. **Parameter speichern**
7. **Verbindung testen** durch Öffnen eines beliebigen Formulars (z.B. Fundort)

---

## Fehlerbehebung

### PostgreSQL-Verbindungsfehler
- Überprüfen Sie, ob der PostgreSQL-Server gestartet ist
- Kontrollieren Sie Host, Port und Anmeldedaten
- Stellen Sie sicher, dass die PostGIS-Erweiterung installiert ist

### SQLite-Datenbank nicht gefunden
- Überprüfen Sie, ob die Datei im Ordner `pyarchinit_DB_folder` existiert
- Kontrollieren Sie die Lese-/Schreibrechte

### Graphviz funktioniert nicht
- Überprüfen Sie die Graphviz-Installation
- Setzen Sie den Pfad manuell im Tab Graphviz
- Starten Sie QGIS nach der Konfiguration neu

### Bilder werden nicht angezeigt
- Überprüfen Sie die Pfade für Thumbnail und Image resize
- Kontrollieren Sie, ob die Ordner existieren und zugänglich sind

---

## Technische Hinweise

- Die Einstellungen werden in den QgsSettings von QGIS gespeichert
- Die Standard-Datenbank ist `Home/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite`
- Debug-Logs werden in `[TEMP]/pyarchinit_debug.log` gespeichert
- Die Umgebungsvariable `PYARCHINIT_HOME` zeigt auf den `pyarchinit`-Ordner im Home-Verzeichnis

---

*PyArchInit-Dokumentation - Konfigurationsformular*
*Version: 4.9.x*
*Letzte Aktualisierung: Januar 2026*

---

## Interaktive Animation

Erkunden Sie die interaktive Animation, um den Installations- und Konfigurationsprozess besser zu verstehen.

[Installation Animation öffnen](../../animations/pyarchinit_installation_animation.html)

Erkunden Sie die interaktive Animation für die Remote-Speicherverwaltung.

[Remote Storage Animation öffnen](../../animations/pyarchinit_remote_storage_animation.html)
