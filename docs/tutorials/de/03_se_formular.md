# PyArchInit - SE/USM-Formular (Stratigraphische Einheit)

## Inhaltsverzeichnis
1. [Einführung](#einführung)
2. [Grundlegende Konzepte](#grundlegende-konzepte)
3. [Zugriff auf das Formular](#zugriff-auf-das-formular)
4. [Allgemeine Oberfläche](#allgemeine-oberfläche)
5. [Identifikationsfelder](#identifikationsfelder)
6. [Tab Lokalisierung](#tab-lokalisierung)
7. [Tab Beschreibende Daten](#tab-beschreibende-daten)
8. [Tab Periodisierung](#tab-periodisierung)
9. [Tab Stratigraphische Beziehungen](#tab-stratigraphische-beziehungen)
10. [Tab Physische Daten](#tab-physische-daten)
11. [Tab Erfassungsdaten](#tab-erfassungsdaten)
12. [Tab Messungen](#tab-messungen)
13. [Tab Dokumentation](#tab-dokumentation)
14. [Tab Bautechnik USM](#tab-bautechnik-usm)
15. [Tab Bindemittel USM](#tab-bindemittel-usm)
16. [Tab Medien](#tab-medien)
17. [Tab Hilfe - Tool Box](#tab-hilfe---tool-box)
18. [Harris-Matrix](#harris-matrix)
19. [GIS-Funktionen](#gis-funktionen)
20. [Exporte](#exporte)
21. [Operativer Arbeitsablauf](#operativer-arbeitsablauf)
22. [Fehlerbehebung](#fehlerbehebung)

---

## Einführung

Das **SE/USM-Formular** (Stratigraphische Einheit / Mauerwerks-Stratigraphische Einheit) ist das Herzstück der archäologischen Dokumentation in PyArchInit. Es stellt das Hauptwerkzeug zur Erfassung aller Informationen zu den bei der Ausgrabung identifizierten stratigraphischen Einheiten dar.

Dieses Formular implementiert die Prinzipien der **stratigraphischen Methode**, die von Edward C. Harris entwickelt wurde, und ermöglicht die Dokumentation von:
- Den physischen Eigenschaften jeder Schicht
- Den stratigraphischen Beziehungen zwischen den Einheiten
- Der relativen und absoluten Chronologie
- Der zugehörigen grafischen und fotografischen Dokumentation

> **Video-Tutorial**: [Link zum Einführungsvideo des SE-Formulars einfügen]

---

## Grundlegende Konzepte

### Was ist eine Stratigraphische Einheit (SE)

Eine **Stratigraphische Einheit** ist die kleinste identifizierbare und von anderen unterscheidbare Ausgrabungseinheit. Sie kann sein:
- **Schicht**: Erdablagerung mit homogenen Eigenschaften
- **Interface**: Kontaktfläche zwischen Schichten (z.B. Grubenschnitt)
- **Strukturelement**: Teil eines Bauwerks

### Einheitentypen

| Typ | Kürzel | Beschreibung |
|-----|--------|-------------|
| SE | Stratigraphische Einheit | Allgemeine Schicht |
| USM | Mauerwerks-SE | Mauerwerk-Bauelement |
| USVA | Vertikale SE A | Vertikaler Aufbau Typ A |
| USVB | Vertikale SE B | Vertikaler Aufbau Typ B |
| USD | Abbruch-SE | Schutt-/Abbruchschicht |
| CON | Werkstücke | Architekturblöcke |
| VSF | Virtuelles Stratigraphisches Feature | Virtuelles Element |
| SF | Stratigraphisches Feature | Stratigraphisches Merkmal |
| SUS | Sub-Stratigraphische Einheit | Unterteilung einer SE |

### Stratigraphische Beziehungen

Stratigraphische Beziehungen definieren die zeitlichen Verhältnisse zwischen den SE:

| Beziehung | Umkehrung | Bedeutung |
|-----------|-----------|-----------|
| **Liegt über** | Liegt unter | Die SE überlagert physisch |
| **Schneidet** | Geschnitten von | Die SE unterbricht/durchquert |
| **Verfüllt** | Verfüllt von | Die SE füllt einen Hohlraum |
| **Stützt sich auf** | Wird gestützt von | Anlehnungsbeziehung |

![Stratigraphische Beziehungen](images/03_se_formular/01_schema_rapporti.png)
*Abbildung 1: Schema der stratigraphischen Beziehungen*

---

## Zugriff auf das Formular

Um auf das SE-Formular zuzugreifen:

1. Menü **PyArchInit** → **Archaeological record management** → **SU/WSU**
2. Oder klicken Sie in der PyArchInit-Toolbar auf das Symbol **SE/USM**

![Zugriff SE-Formular](images/03_se_formular/02_menu_scheda_us.png)
*Abbildung 2: Zugriff auf das SE-Formular über Menü*

![Toolbar SE](images/03_se_formular/03_toolbar_us.png)
*Abbildung 3: SE-Formularsymbol in der Toolbar*

---

## Allgemeine Oberfläche

Das SE-Formular ist in verschiedene Funktionsbereiche unterteilt:

![SE-Oberfläche](images/03_se_formular/04_interfaccia_completa.png)
*Abbildung 4: Vollständige Oberfläche des SE-Formulars*

### Hauptbereiche

| # | Bereich | Beschreibung |
|---|---------|-------------|
| 1 | **Identifikationsfelder** | Fundort, Areal, SE, Typ, Definitionen |
| 2 | **DBMS-Toolbar** | Navigation, Speichern, Suche |
| 3 | **Daten-Tabs** | Thematische Registerkarten für Daten |
| 4 | **GIS-Toolbar** | Kartenvisualisierungswerkzeuge |
| 5 | **Tab Tool Box** | Erweiterte Werkzeuge und Matrix |

### DBMS-Toolbar

Die DBMS-Toolbar ist identisch mit der des Fundort-Formulars mit einigen zusätzlichen Funktionen:

![DBMS-Toolbar](images/03_se_formular/05_toolbar_dbms.png)
*Abbildung 5: DBMS-Toolbar des SE-Formulars*

| Schaltfläche | Funktion | Beschreibung |
|--------------|----------|-------------|
| **Neuer Datensatz** | Neu | Erstellt ein neues SE-Formular |
| **Speichern** | Speichern | Speichert Änderungen |
| **Löschen** | Löschen | Löscht aktuelles Formular |
| **Alle anzeigen** | Alle ansehen | Zeigt die Datensätze des aktuellen Fundorts |
| **Erster/Vorher/Nächster/Letzter** | Navigation | Navigiert zwischen Datensätzen |
| **Neue Suche** | Suche | Startet Suchmodus |
| **Suche!!!** | Ausführen | Führt Suche aus |
| **Sortieren nach** | Sortieren | Sortiert Datensätze |
| **Bericht** | Drucken | Generiert PDF-Bericht |
| **SE-Liste/Fotos** | Liste | Generiert Listen |

---

## Identifikationsfelder

Die Identifikationsfelder sind immer im oberen Teil des Formulars sichtbar.

![Identifikationsfelder](images/03_se_formular/06_campi_identificativi.png)
*Abbildung 6: Identifikationsfelder*

### Pflichtfelder

| Feld | Beschreibung | Format |
|------|-------------|--------|
| **Fundort** | Name des archäologischen Fundorts | Text (aus Combobox) |
| **Areal** | Nummer des Ausgrabungsareals | Ganzzahl (1-20) |
| **SE/USM** | Nummer der stratigraphischen Einheit | Ganzzahl |
| **Einheitentyp** | Typ der Einheit (SE, USM, usw.) | Auswahl |

### Beschreibende Felder

| Feld | Beschreibung |
|------|-------------|
| **Stratigraphische Definition** | Stratigraphische Klassifizierung (aus Thesaurus) |
| **Interpretative Definition** | Funktionale Interpretation (aus Thesaurus) |

### Stratigraphische Definitionen (Beispiele)

| Definition | Beschreibung |
|------------|-------------|
| Schicht | Allgemeine Ablagerung |
| Verfüllung | Füllmaterial |
| Schnitt | Negative Schnittstelle |
| Nutzungshorizont | Begehungsoberfläche |
| Schutt | Schuttmaterial |
| Stampfboden | Gestampfter Erdboden |

### Interpretative Definitionen (Beispiele)

| Definition | Beschreibung |
|------------|-------------|
| Baustellentätigkeit | Bauphase |
| Aufgabe | Aufgabephase |
| Bodenbelag | Fußbodenebene |
| Mauer | Mauerstruktur |
| Grube | Absichtliche Aushebung |
| Nivellierung | Vorbereitungsschicht |

---

## Tab Lokalisierung

Enthält die Positionierungsdaten innerhalb der Ausgrabung.

![Tab Lokalisierung](images/03_se_formular/07_tab_localizzazione.png)
*Abbildung 7: Tab Lokalisierung*

### Lokalisierungsfelder

| Feld | Beschreibung | Hinweis |
|------|-------------|---------|
| **Sektor** | Ausgrabungssektor | Buchstaben A-H oder Zahlen 1-20 |
| **Quadrat/Wand** | Räumliche Referenz | Für Rasterausgrabungen |
| **Raum** | Raumnummer | Für Gebäude/Strukturen |
| **Sondage** | Sondagenummer | Für Prüfsondagen |

### Katalognummern

| Feld | Beschreibung |
|------|-------------|
| **Allg. Katalog-Nr.** | Allgemeine Katalognummer |
| **Interne Katalog-Nr.** | Interne Katalognummer |
| **Internat. Katalog-Nr.** | Internationaler Code |

---

## Tab Beschreibende Daten

Enthält die textliche Beschreibung der stratigraphischen Einheit.

![Tab Beschreibende Daten](images/03_se_formular/08_tab_dati_descrittivi.png)
*Abbildung 8: Tab Beschreibende Daten*

### Beschreibende Felder

| Feld | Beschreibung | Tipps |
|------|-------------|-------|
| **Beschreibung** | Physische Beschreibung der SE | Farbe, Konsistenz, Zusammensetzung, Grenzen |
| **Interpretation** | Funktionale Interpretation | Funktion, Entstehung, Bedeutung |
| **Datierende Elemente** | Datierungsmaterialien | Keramik, Münzen, datierende Objekte |
| **Bemerkungen** | Zusätzliche Notizen | Zweifel, Hypothesen, Vergleiche |

### So beschreiben Sie eine SE

**Physische Beschreibung:**
```
Tonige Erdschicht, dunkelbraune Farbe (10YR 3/3),
kompakte Konsistenz, mit Einschlüssen von Ziegelfragmenten (2-5 cm),
Kalksteingeröllen (1-3 cm) und Holzkohle. Scharfe Grenzen oben,
verschwommene Grenzen unten. Variable Stärke 15-25 cm.
```

**Interpretation:**
```
Aufgabeschicht, entstanden nach Beendigung der
Aktivitäten im Raum. Das Vorhandensein von fragmentiertem
Baumaterial deutet auf einen teilweisen Einsturz der Strukturen hin.
```

---

## Tab Periodisierung

Verwaltet die Chronologie der stratigraphischen Einheit.

![Tab Periodisierung](images/03_se_formular/09_tab_periodizzazione.png)
*Abbildung 9: Tab Periodisierung*

### Relative Periodisierung

| Feld | Beschreibung |
|------|-------------|
| **Anfangsperiode** | Entstehungsperiode |
| **Anfangsphase** | Entstehungsphase |
| **Endperiode** | Obliterierungsperiode |
| **Endphase** | Obliterierungsphase |

**Hinweis**: Perioden und Phasen müssen zuerst im **Periodisierungsformular** erstellt werden.

### Absolute Chronologie

| Feld | Beschreibung |
|------|-------------|
| **Datierung** | Absolutes Datum oder Intervall |
| **Jahr** | Ausgrabungsjahr |

### Weitere Felder

| Feld | Beschreibung | Werte |
|------|-------------|-------|
| **Aktivität** | Art der Aktivität | Freitext |
| **Struktur** | Zugehöriger Strukturcode | Aus Strukturformular |
| **Ausgegraben** | Ausgrabungsstatus | Ja / Nein |
| **Ausgrabungsmethode** | Ausgrabungsweise | Mechanisch / Stratigraphisch |

### Feld Struktur

Das **Struktur**-Feld (`comboBox_struttura`) ist ein Mehrfachauswahlfeld, das mit dem Strukturformular synchronisiert wird.

**Wichtige Merkmale:**
- Das Feld zeigt alle im Strukturformular für den aktuellen Fundort definierten Strukturen
- Sie können mehrere Strukturen auswählen, indem Sie die entsprechenden Kontrollkästchen ankreuzen
- Nach dem Speichern werden die Daten zwischen SE und Struktur synchronisiert

**Wie man Strukturen zuweist:**
1. Auf das Strukturfeld klicken, um das Dropdown zu öffnen
2. Die gewünschten Strukturen durch Ankreuzen der Kontrollkästchen auswählen
3. Die Datensatz speichern

**Wie man alle Strukturen entfernt:**
1. **Rechtsklick** auf das Strukturfeld
2. Im Kontextmenü **"Feld Struktur leeren"** auswählen
3. Alle Auswahlen werden entfernt
4. Den Datensatz speichern, um die Änderung zu bestätigen

> **Hinweis**: Das Leeren des Feldes entfernt die Auswahlen im aktuellen Datensatz. Um nur einzelne Strukturen abzuwählen, die Kontrollkästchen im Dropdown manuell deaktivieren.

### Feld Schichtordnung

Das **Schichtordnung**-Feld (`order_layer`) definiert die Position der SE in der stratigraphischen Sequenz. Es befindet sich im **Tab Hilfe** → **Tool Box**, unter der Schaltfläche **Stratigraphische Ordnung**.

**Automatische Berechnung:**
Die Schichtordnung wird automatisch aus den stratigraphischen Beziehungen berechnet. Das System analysiert die Beziehungen zwischen den SE (liegt über, liegt unter, schneidet, usw.), baut daraus einen gerichteten Graphen und berechnet die topologische Reihenfolge. Dabei vergibt es:
- **Stufe 0**: die ältesten SE (an der Basis der Stratigraphie)
- **Stufe 1, 2, 3...**: zunehmend jüngere SE
- **Stufe N**: die jüngsten SE (an der Spitze der Stratigraphie)

**Voraussetzungen:**
1. **Vollständige Beziehungen**: Für alle SE müssen die stratigraphischen Beziehungen eingetragen sein
2. **Keine Paradoxa**: Es darf keine Zyklen in den Beziehungen geben (z. B. SE 1 liegt über SE 2 und SE 2 liegt über SE 1)
3. **Inverse Beziehungen**: Jede Beziehung muss ihre Umkehrbeziehung haben

**Berechnung ausführen:**
1. Eine **Suche** nach Fundort und Areal durchführen (die Berechnung arbeitet auf einem einzelnen Fundort/Areal)
2. Zu **Tab Hilfe** → **Tool Box** gehen
3. Auf **Stratigraphische Ordnung** klicken
4. Den Vorgang bestätigen
5. Das Ende der Berechnung abwarten

**Wichtige Regeln:**
- Die Ordnung ist **immer numerisch fortlaufend** und beginnt bei 0: 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13...
- **Keine Lücken**: Die Nummern sind immer aufeinanderfolgend (nie 0, 1, 4, 7 – immer 0, 1, 2, 3)
- **Gleiche Stufe, gleiche Nummer**: SE auf derselben stratigraphischen Stufe erhalten dieselbe Nummer (doppelte Werte sind also normal)
- Das Kontrollkästchen **"Reihenfolge: Alt → Neu"** legt die Richtung fest:
  - **Aktiviert** (Standard): 0 = älteste, N = jüngste
  - **Deaktiviert**: 0 = jüngste, N = älteste
- Das Feld ist im Formular **gesperrt**: Es wird von der Schaltfläche **Stratigraphische Ordnung** ausgefüllt, nicht von Hand eingegeben

**Beispiel (Kontrollkästchen aktiviert):**
| SE | Schichtordnung | Hinweis |
|-----|---------------|---------|
| US 1 | 3 | jüngste |
| US 2 | 2 | |
| US 3 | 2 | gleiche Stufe wie US 2 |
| US 4 | 1 | |
| US 5 | 0 | älteste |

---

## Tab Stratigraphische Beziehungen

**Dies ist der wichtigste Tab des SE-Formulars.** Er definiert die stratigraphischen Beziehungen zu anderen Einheiten.

![Tab Beziehungen](images/03_se_formular/10_tab_rapporti.png)
*Abbildung 10: Tab Stratigraphische Beziehungen*

> **Video-Tutorial**: [Link zum Video stratigraphische Beziehungen einfügen]

### Struktur der Beziehungstabelle

| Spalte | Beschreibung |
|--------|-------------|
| **Fundort** | Fundort der korr. SE |
| **Areal** | Areal der korr. SE |
| **SE** | Nummer der korr. SE |
| **Beziehungstyp** | Art der Beziehung |

### Verfügbare Beziehungstypen

| Deutsch | Englisch | Italienisch |
|---------|----------|-------------|
| Liegt über | Covers | Copre |
| Liegt unter | Covered by | Coperto da |
| Schneidet | Cuts | Taglia |
| Geschnitten von | Cut by | Tagliato da |
| Verfüllt | Fills | Riempie |
| Verfüllt von | Filled by | Riempito da |
| Stützt sich auf | Abuts | Si appoggia a |
| Wird gestützt von | Supports | Gli si appoggia |
| Gleich | Same as | Uguale a |
| Früher | Earlier | Anteriore |
| Später | Later | Posteriore |

### Beziehungen einfügen

1. Klicken Sie auf **+** zum Hinzufügen einer Zeile
2. Geben Sie Fundort, Areal, SE der korr. SE ein
3. Wählen Sie den Beziehungstyp
4. Speichern

![Beziehung einfügen](images/03_se_formular/11_inserimento_rapporto.png)
*Abbildung 11: Einfügen einer stratigraphischen Beziehung*

### Beziehungsschaltflächen

| Schaltfläche | Funktion |
|--------------|----------|
| **+** | Zeile hinzufügen |
| **-** | Zeile entfernen |
| **Inverse Beziehung einfügen/aktualisieren** | Erstellt automatisch die inverse Beziehung |
| **Zur SE gehen** | Navigiert zur ausgewählten SE |
| **Matrix anzeigen** | Zeigt die Harris-Matrix |
| **Reparieren** | Korrigiert Beziehungsfehler |

### Matrix-Vorschau: Matrix oben, Plan unten

Die Schaltfläche **Matrix anzeigen** des Tabs Beziehungen öffnet eine Vorschau als **PNG** (nicht mehr die Graphviz-Zeichnung). Die Datei enthält zwei Teile in einem einzigen Bild: oben die **s3dgraphy-Matrix**, unten den **Plan** der Einheiten. Das Bild passt sich dem Inhalt an und wird **im selben Ordner wie der Export** gespeichert.

Die Vorschau berücksichtigt den **angewendeten Filter**: Zeigt das Formular nach einer Suche nur die SE 1 bis 10, enthält die Zeichnung diese und nicht den ganzen Fundplatz. Der Plan zeichnet die Geometrien von `pyunitastratigrafiche`, `pyunitastratigrafiche_usm` und die Höhenwerte.

**Beschriftungen des Plans.** Jede Einheit trägt ihre eigene **eingekreiste** Nummer. Würden sich zwei Beschriftungen überdecken, **verschiebt** QGIS eine davon und zieht eine **Hilfslinie** zu der Einheit, zu der sie gehört, nach derselben Konvention wie der Atlas des Time Managers. Die Nummer verschwindet nie: Gibt es keinen guten Platz, wird sie an einer weniger guten Stelle platziert, bleibt aber lesbar.

### Automatische inverse Beziehungen

Wenn Sie eine Beziehung eingeben, können Sie automatisch die Umkehrung erstellen:

| Bei Eingabe von | Wird erstellt |
|-----------------|---------------|
| SE 1 **liegt über** SE 2 | SE 2 **liegt unter** SE 1 |
| SE 1 **schneidet** SE 2 | SE 2 **geschnitten von** SE 1 |
| SE 1 **verfüllt** SE 2 | SE 2 **verfüllt von** SE 1 |

### Beziehungsprüfung

Die Schaltfläche **Beziehungen prüfen** überprüft die Konsistenz:
- Erkennt fehlende Beziehungen
- Findet Inkonsistenzen
- Meldet logische Fehler

![Beziehungsprüfung](images/03_se_formular/12_controllo_rapporti.png)
*Abbildung 12: Ergebnis der Beziehungsprüfung*

### Areal und Ausgrabungsstätte in den Beziehungen (Ctrl+U)

Eine Beziehung wird auf vier Spalten geschrieben: **Beziehung, SE, Areal, Ausgrabungsstätte**. Viele Formulare — die alten und die importierten — haben nur die ersten zwei: in der Beispieldatenbank sind das 1683 Einträge von 1871. Die Schaltfläche **Areal/Ausgrabungsstätte in den Beziehungen aktualisieren** (Tastenkürzel **Ctrl+U**) im Reiter Stratigraphische Beziehungen füllt die zwei fehlenden Spalten in einem Zug für alle Formulare der Ausgrabungsstätte.

Das geschriebene Areal ist das **der verbundenen Einheit**, nicht das des Formulars:

- existiert die verbundene Einheit im Areal des Formulars, ist es dieses (auf einer Ausgrabung mit einem einzigen Areal immer);
- existiert sie **nur** in einem anderen Areal, wird jenes geschrieben: SE 60 des Areals 1, die «Liegt über 61» erklärt, mit SE 61 nur im Areal 2, erhält Areal 2;
- ein bereits geschriebenes Areal, das ein vorhandenes Formular benennt, **wird nicht angetastet**;
- lässt sich das Areal nicht entscheiden — die verbundene Einheit existiert in mehreren Arealen und keines ist das des Formulars, oder sie existiert in keinem Areal der Ausgrabungsstätte — **bleibt die Spalte leer**, und ein Hinweis listet die von Hand zu setzenden SE auf. Kein Areal wird erfunden.

Begonnene und nicht beendete Zeilen (die Beziehungsart eingetippt, die SE-Nummer noch nicht) werden nicht gelöscht.

### Leere Zeilen in den Beziehungen (Reparatur)

In früheren Versionen (bis 4.9.9 und den 5.x-Versionen vor August 2026) konnte die Tabelle **Stratigraphische Beziehungen** des **ersten Datensatzes der DB** (in der Regel SE 1) vollständig leere Zeilen `['', '', '', '']` ansammeln: Bei jedem Öffnen des Formulars oder Speichern eines neuen Datensatzes wurde die Tabelle vor dem Neuladen nicht vollständig geleert, und die verbliebenen Zeilen wurden gespeichert, sobald man die Frage „Der Datensatz wurde geändert. Speichern?" mit **OK** bestätigte. Die Zeilenzahl verdreifachte sich etwa pro Sitzung (bis zu Zehntausenden), wodurch sich das Formular nur noch sehr langsam öffnen ließ; die echten Beziehungen gingen nicht verloren, lagen aber am Ende der Tabelle begraben. Ab dieser Version ist das Problem behoben: Die Tabelle wird beim Neuladen vollständig geleert, und komplett leere Zeilen werden nie gespeichert (auch keine mit **+** hinzugefügte und leer gelassene Zeile).

Um eine bereits betroffene DB zu bereinigen, den eigenen Menüeintrag verwenden:

1. `Plugins → pyArchInit → Migrazioni → Ripara rapporti vuoti (righe ['', '', '', ''])` (Migrationen → Leere Beziehungen reparieren)
2. Das Werkzeug analysiert die verbundene DB nur lesend und zeigt eine **Vorschau** mit der Anzahl der gefundenen Datensätze und leeren Zeilen (z. B. „US 1 rapporti: 78676 → 2 righe")
3. Bestätigen: Es wird ein **automatisches Backup** erstellt (Kopie der SQLite-Datei neben dem Original bzw. `pg_dump` für PostgreSQL in `~/pyarchinit_5/pyarchinit_DB_folder/_pga_backups`)
4. Es werden **ausschließlich** vollständig leere Zeilen entfernt; am Ende erscheint eine Zusammenfassung
5. Das SE-Formular erneut öffnen, um die bereinigten Beziehungen zu sehen

Das Werkzeug ist idempotent: Ist die DB bereits sauber, meldet es „Rapporti già puliti" (Beziehungen bereits bereinigt). Ausgefüllte Beziehungen werden nie angetastet, und bereits betroffene Datensätze korrigieren sich auch beim nächsten Speichern aus dem Formular von selbst.

> **Fortgeschrittene Anwender (CLI)**: `python3 scripts/migrations/2026_08_rapporti_blank_rows.py --dry-run --db <datei.sqlite>` für die Vorschau, danach `--apply` zum Anwenden (für PostgreSQL `--conn-str <postgresql://...>` verwenden).

![Leere Beziehungen reparieren](images/03_se_formular/34_ripara_rapporti_vuoti.png)
*Abbildung 34: Vorschau der Reparatur leerer Beziehungen*

### USVA/USVB/USVC-Codes in den Beziehungen (Vokabular-Abgleich)

Das Vokabular der vertikalen Einheiten wurde aufgeräumt: **USVA und USVB werden USVs** (strukturelle virtuelle Einheit) und **USVC wird USVn** (nicht-strukturelle virtuelle Einheit). Den Menüpunkt für die Umstellung gab es schon, aber er korrigierte nur das Feld **Unità tipo** (Einheitentyp): im Tab **Rapporti stratigrafici** stand weiter "USVA 104" neben einer Einheit, die längst eine USVs war.

Ab dieser Version **schreibt die Migration auch die Beziehungen um**:

1. `Plugins → pyArchInit → Migrazioni → Allinea vocabolario US (USVA/USVB→USVs, USVC→USVn)` (Migrationen → SE-Vokabular abgleichen)
2. Die Datenbankdatei (`.sqlite`) auswählen
3. Es erscheint ein **Plan**: wie viele Einheiten je altem Code, wie viele Einträge in den Spalten `rapporti` und `rapporti2` umzuschreiben sind, wie viele Zellen unlesbar sind. Das Fenster sagt in Worten, dass die Migration den Einheitentyp **und** die alten Codes in den Beziehungen anfasst und dass unlesbare Zellen unangetastet bleiben
4. Bestätigen: vor dem Schreiben wird ein **automatisches Backup** der Datenbank angelegt
5. Das SE-Formular wieder öffnen: in den Beziehungen stimmen die Codes

Das Werkzeug ist idempotent: beim zweiten Durchgang steht im Plan überall null. Eine Beziehungszelle, die nicht gelesen werden kann, wird nie halb umgeschrieben — sie bleibt, wie sie ist, und wird getrennt gezählt, damit man weiß, wie viele es sind, und sie von Hand prüfen kann.

---

## Tab Physische Daten

Beschreibt die physischen Eigenschaften der stratigraphischen Einheit.

![Tab Physische Daten](images/03_se_formular/14_tab_dati_fisici.png)
*Abbildung 14: Tab Physische Daten*

### Allgemeine Eigenschaften

| Feld | Werte |
|------|-------|
| **Farbe** | Braun, Gelb, Grau, Schwarz, usw. |
| **Konsistenz** | Tonig, Kompakt, Locker, Sandig |
| **Entstehung** | Künstlich, Natürlich |
| **Position** | - |
| **Entstehungsweise** | Aufschüttung, Abtragung, Anhäufung, Rutschung |
| **Unterscheidungskriterien** | Freitext |

### Komponententabellen

| Tabelle | Inhalt |
|---------|--------|
| **Organische Komp.** | Knochen, Holz, Holzkohle, Samen, usw. |
| **Anorganische Komp.** | Steine, Ziegel, Keramik, usw. |
| **Künstliche Einschlüsse** | Enthaltene anthropogene Materialien |

### Beprobung

| Feld | Werte |
|------|-------|
| **Flotation** | Ja / Nein |
| **Siebung** | Ja / Nein |
| **Zuverlässigkeit** | Gering, Gut, Befriedigend, Ausgezeichnet |
| **Erhaltungszustand** | Ungenügend, Gering, Gut, Befriedigend, Ausgezeichnet |

---

## Tab Erfassungsdaten

Informationen zur Formularerstellung.

![Tab Erfassungsdaten](images/03_se_formular/15_tab_schedatura.png)
*Abbildung 15: Tab Erfassungsdaten*

### Behörde und Verantwortliche

| Feld | Beschreibung |
|------|-------------|
| **Zuständige Behörde** | Behörde, die die Ausgrabung leitet |
| **Denkmalamt** | Zuständiges Denkmalamt |
| **Wissenschaftliche Leitung** | Grabungsleiter |
| **Erfasser** | Wer das Formular vor Ort ausgefüllt hat |
| **Bearbeiter** | Wer die Daten bearbeitet hat |

### Daten

| Feld | Format |
|------|--------|
| **Aufnahmedatum** | TT/MM/JJJJ |
| **Erfassungsdatum** | TT/MM/JJJJ |
| **Bearbeitungsdatum** | TT/MM/JJJJ |

---

## Tab Messungen

Enthält alle Messungen der stratigraphischen Einheit.

![Tab Maße](images/03_se_formular/16_tab_misure.png)
*Abbildung 16: Tab Messungen*

> **Es wird nur angezeigt, was die Einheit betrifft.** Bei **SE** verschwinden die drei MSE-Tabs; bei **MSE** verschwindet die mittlere Länge, weil die MSE-Länge gilt; bei **DOC, Extractor, Combinar, property und CON** verschwinden physische Daten, Messungen und MSE-Tabs. Enthält der verborgene Teil Werte, erscheint unter dem Einheitstyp «Weitere Daten: anzeigen»; ein Typwechsel löscht nichts, und bei einer Suche ist alles sichtbar.

> **Höhen.** Alle Felder lassen sich von Hand ausfüllen, mit Punkt oder Komma. **Aus GIS-Höhen übernehmen** füllt die leere absolute Mindest- und Höchsthöhe aus den Höhenpunkten der Einheit; danach den Datensatz speichern. Relative Höhen werden immer von Hand eingetragen.

> **Höhen aus dem DGM.** «Höhen aus dem DGM…» (im Tab Messungen, im Menü und in der Werkzeugleiste von pyArchInit) füllt die leeren Höhen der Punkte aus einem im Projekt geöffneten DGM: DGM und Maßeinheit wählen, Liste prüfen, dann **Höhen schreiben**. Mit **Dieses DGM auch für neu gezeichnete Punkte verwenden** erhalten neue Punkte ihre Höhe selbst. Das DGM verwenden, das aufgenommen wurde, als die Einheit freilag; bei MSE gilt es nur für im Grundriss gemessene Punkte.

### Höhen

| Feld | Beschreibung | Einheit |
|------|-------------|---------|
| **Absolute Höhe** | Höhe über Meeresspiegel | Meter |
| **Relative Höhe** | Höhe bezogen auf Referenzpunkt | Meter |
| **Max. absolute Höhe** | Maximale absolute Höhe | Meter |
| **Min. absolute Höhe** | Minimale absolute Höhe | Meter |

### Abmessungen

| Feld | Beschreibung | Einheit |
|------|-------------|---------|
| **Max. Länge** | Maximale Länge | Meter |
| **Mittlere Breite** | Durchschnittliche Breite | Meter |
| **Max. Höhe** | Maximale Höhe | Meter |
| **Min. Höhe** | Minimale Höhe | Meter |
| **Stärke** | Schichtdicke | Meter |
| **Max. Tiefe** | Maximale Tiefe | Meter |

---

## Tab Dokumentation

Verwaltet die Verweise auf grafische und fotografische Dokumentation.

![Tab Dokumentation](images/03_se_formular/17_tab_documentazione.png)
*Abbildung 17: Tab Dokumentation*

### Dokumentationstabelle

| Spalte | Beschreibung |
|--------|-------------|
| **Dokumentationstyp** | Foto, Planum, Profil, Ansicht, usw. |
| **Referenzen** | Nummer/Code des Dokuments |

### Dokumentationstypen

| Typ | Beschreibung |
|-----|-------------|
| Foto | Fotodokumentation |
| Planum | Grabungsplan |
| Profil | Stratigraphisches Profil |
| Ansicht | Maueransicht |
| Zeichnung | Grafische Zeichnung |
| 3D | Dreidimensionales Modell |

---

## Tab Bautechnik USM

Tab speziell für Mauerwerks-Stratigraphische Einheiten (USM).

![Tab Bautechnik](images/03_se_formular/18_tab_tecnica_usm.png)
*Abbildung 18: Tab Bautechnik USM*

### USM-spezifische Daten

| Feld | Beschreibung |
|------|-------------|
| **USM-Länge** | Länge des Mauerwerks (Meter) |
| **USM-Höhe** | Höhe des Mauerwerks (Meter) |
| **Analysierte Fläche** | Prozentsatz analysiert |
| **Mauerquerschnitt** | Querschnittstyp |
| **Modul** | Baumodul |
| **Werktyp** | Mauerwerkstyp |
| **Orientierung** | Strukturausrichtung |
| **Wiederverwendung** | Ja / Nein |

### Materialien und Techniken

| Bereich | Felder |
|---------|--------|
| **Ziegel** | Materialien, Bearbeitung, Konsistenz, Form, Farbe, Mischung, Verlegung |
| **Steinelemente** | Materialien, Bearbeitung, Konsistenz, Form, Farbe, Schnitt, Verlegung |

---

## Tab Bindemittel USM

Beschreibt die Eigenschaften der Bindemittel (Mörtel) in Mauerstrukturen.

![Tab Bindemittel](images/03_se_formular/19_tab_leganti.png)
*Abbildung 19: Tab Bindemittel USM*

### Bindemitteleigenschaften

| Feld | Beschreibung |
|------|-------------|
| **Bindemitteltyp** | Mörtel, Lehm, Keines, usw. |
| **Konsistenz** | Fest, Locker, usw. |
| **Farbe** | Bindemittelfarbe |
| **Oberfläche** | Oberflächentyp |
| **Bindemittelstärke** | Stärke in cm |

---

## Tab Medien

Zeigt die der stratigraphischen Einheit zugeordneten Bilder an.

Medien werden hinzugefügt, indem man die Dateien auf die Liste der Miniaturen zieht. **Unterstützte Formate:** Bilder (JPG, JPEG, PNG, TIFF, TIF, BMP), Videos (MP4, AVI, MOV, MKV, FLV), 3D-Modelle (OBJ, STL, PLY, FBX, 3DS, GLB, GLTF) und Dokumente (PDF, DOC, DOCX, ODT, RTF, XLS, XLSX, ODS, CSV, TXT). Der Name darf Punkte enthalten (`D.07.05.jpg`): Es zählt der letzte. Mit einem Doppelklick öffnet die Miniatur das Bild, das Video, den 3D-Viewer (GLB und GLTF mit ihren Farben) oder, bei Dokumenten, das Systemprogramm.

![Tab Medien](images/03_se_formular/20_tab_media.png)
*Abbildung 20: Tab Medien*

### SE-Liste

Die Tabelle zeigt alle SE mit zugehörigen Bildern:
- Zum Formular navigieren
- Kontrollkästchen für Mehrfachauswahl
- Vorschau-Thumbnails

---

## Tab Hilfe - Tool Box

Enthält erweiterte Werkzeuge für Kontrolle und Export.

![Tab Tool Box](images/03_se_formular/21_tab_toolbox.png)
*Abbildung 21: Tab Tool Box*

### Kontrollsysteme

| Werkzeug | Beschreibung |
|----------|-------------|
| **Stratigraphische Beziehungen prüfen** | Überprüft Beziehungskonsistenz |
| **Prüfen, los!!!!** | Führt Prüfung aus |

### Matrix-Export

| Schaltfläche | Ausgabe |
|--------------|---------|
| **Matrix exportieren** | DOT-Datei für Graphviz |
| **GraphML exportieren** | GraphML-Datei für yEd |
| **In Extended Matrix exportieren** | S3DGraphy-Format |
| **Interaktive Matrix** | Interaktive Visualisierung |

---

## Harris-Matrix

Die Harris-Matrix ist eine grafische Darstellung der stratigraphischen Beziehungen.

![Harris-Matrix](images/03_se_formular/22_matrix_harris.png)
*Abbildung 22: Beispiel einer Harris-Matrix*

> **Video-Tutorial**: [Link zum Video Harris-Matrix einfügen]

### Matrix-Generierung

1. Fundort und Areal auswählen
2. Überprüfen, ob die Beziehungen korrekt sind
3. Zu **Tab Hilfe** → **Tool Box** gehen
4. Auf **Matrix exportieren** klicken

### Exportformate

| Format | Software | Verwendung |
|--------|----------|------------|
| DOT | Graphviz | Basisvisualisierung |
| GraphML | yEd, Gephi | Erweiterte Bearbeitung |
| Extended Matrix | S3DGraphy | 3D-Visualisierung |
| CSV | Excel | Datenanalyse |

---

## GIS-Funktionen

Das SE-Formular ist eng mit QGIS integriert.

![GIS-Integration](images/03_se_formular/24_gis_integration.png)
*Abbildung 24: GIS-Integration*

### GIS-Toolbar

| Schaltfläche | Funktion | Tastenkürzel |
|--------------|----------|--------------|
| **GIS-Viewer** | Lädt SE-Layer | Strg+G |
| **SE-Plan-Vorschau** | Geometrievorschau | Strg+G |
| **SE zeichnen** | Aktiviert Zeichnen | - |

### Zugehörige GIS-Layer

| Layer | Geometrie | Beschreibung |
|-------|-----------|-------------|
| PYUS | Polygon | Stratigraphische Einheiten |
| PYUSM | Polygon | Mauerwerkseinheiten |
| PYQUOTE | Punkt | Höhenpunkte |
| PYQUOTEUSM | Punkt | USM-Höhenpunkte |
| PYUS_NEGATIVE | Polygon | Negative SE |

---

## Exporte

### SE-Formulare PDF

1. Klicken Sie auf **Bericht** in der Toolbar
2. Format wählen (PDF, Word)
3. Zu exportierende Formulare auswählen

![PDF-Export](images/03_se_formular/25_esportazione_pdf.png)
*Abbildung 25: PDF-Exportoptionen*

### Listen

| Typ | Inhalt |
|-----|--------|
| **SE-Liste** | Liste aller SE |
| **Fotoliste mit Thumbnails** | Liste mit Vorschauen |
| **Fotoliste ohne Thumbnails** | Einfache Liste |
| **SE-Formulare** | Vollständige Formulare |

### Sehr viele Beziehungen (Anhang)

Hat eine SE Hunderte stratigraphischer Beziehungen (z. B. eine Schicht, die von 500 Gruben geschnitten wird), schlug der Export des Formulars bisher mit dem ReportLab-Fehler `LayoutError ... too large on page` fehl. Ab dieser Version wird das Formular wie folgt gesetzt:

- jede Beziehungszelle (Liegt über, Liegt unter, Schneidet, Geschnitten von, Verfüllt, Verfüllt von, Verbunden mit, Gleich, Stützt sich auf, Wird gestützt von sowie die zusammengesetzten Zellen SPÄTER ALS / FRÜHER ALS) zeigt höchstens **80** SE, gefolgt von `… (+N, siehe Anhang)`;
- die vollständige Liste wird direkt nach dem Formular in der Tabelle `ANHANG – STRATIGRAPHISCHE BEZIEHUNGEN SE <n> (vollständige Liste)` gedruckt: eine Zeile pro Beziehungstyp, 60 SE pro Zeile, seitenübergreifend fortgesetzt, Fortsetzungszeilen tragen die Kennzeichnung `(cont.)`;
- SE mit 80 oder weniger Beziehungen pro Typ werden genau wie bisher gedruckt, ohne Anhang;
- in der **SE-Liste** ist jede Beziehungsspalte auf **40** SE mit `… (+N)` begrenzt: die vollständige Liste steht im Anhang des Formulars.

---

## Operativer Arbeitsablauf

### Neue SE erstellen

> **Video-Tutorial**: [Link zum Video SE-Erstellung einfügen]

#### Schritt 1: Formular öffnen
![Schritt 1](images/03_se_formular/26_workflow_step1.png)

#### Schritt 2: Neuer Datensatz klicken
![Schritt 2](images/03_se_formular/27_workflow_step2.png)

#### Schritt 3: Identifikatoren eingeben
- Fundort auswählen
- Areal eingeben
- SE-Nummer eingeben
- Typ auswählen

![Schritt 3](images/03_se_formular/28_workflow_step3.png)

#### Schritt 4: Definitionen
- Stratigraphische Definition auswählen
- Interpretative Definition auswählen

![Schritt 4](images/03_se_formular/29_workflow_step4.png)

#### Schritt 5: Beschreibung
- Physische Beschreibung ausfüllen
- Interpretation ausfüllen

![Schritt 5](images/03_se_formular/30_workflow_step5.png)

#### Schritt 6: Stratigraphische Beziehungen
- Beziehungen zu anderen SE eingeben
- Inverse Beziehungen erstellen

![Schritt 6](images/03_se_formular/31_workflow_step6.png)

#### Schritt 7: Physische Daten und Maße
- Physische Eigenschaften ausfüllen
- Maße eingeben

![Schritt 7](images/03_se_formular/32_workflow_step7.png)

#### Schritt 8: Speichern
- Auf Speichern klicken
- Speicherung überprüfen

![Schritt 8](images/03_se_formular/33_workflow_step8.png)

---

## Fehlerbehebung

### Speicherfehler
- Überprüfen Sie, ob Fundort, Areal und SE ausgefüllt sind
- Stellen Sie sicher, dass die Kombination eindeutig ist

### Inkonsistente Beziehungen
- Beziehungsprüfung verwenden
- Inverse Beziehungen überprüfen
- Mit der Reparieren-Schaltfläche korrigieren

### Matrix wird nicht generiert
- Überprüfen Sie, ob Graphviz installiert ist
- Pfad in der Konfiguration kontrollieren
- Stellen Sie sicher, dass Beziehungen existieren

### GIS-Layer werden nicht geladen
- Datenbankverbindung überprüfen
- Kontrollieren, ob Geometrien existieren
- Referenzsystem überprüfen

---

## Technische Hinweise

### Datenbank

- **Haupttabelle**: `us_table`
- **Hauptfelder**: über 80 Felder
- **Primärschlüssel**: `id_us`
- **Zusammengesetzter Schlüssel**: fundort + areal + se

### Thesaurus

Felder mit Thesaurus (Definitionen) verwenden die Tabelle `pyarchinit_thesaurus_sigle`:
- tipologia_sigla = '2.3' für stratigraphische Definition
- tipologia_sigla = '2.4' für interpretative Definition

---

*PyArchInit-Dokumentation - SE/USM-Formular*
*Version: 4.9.x*
*Letzte Aktualisierung: Januar 2026*
