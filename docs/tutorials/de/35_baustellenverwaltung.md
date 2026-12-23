# PyArchInit - Baustellenverwaltung

## Inhaltsverzeichnis
1. [Einführung](#einführung)
2. [Zugriff auf das Modul](#zugriff-auf-das-modul)
3. [Baustellen-Dashboard](#baustellen-dashboard)
4. [Personal](#personal)
5. [Anwesenheit](#anwesenheit)
6. [Ausrüstung](#ausrüstung)
7. [Budget](#budget)
8. [Mengenermittlung und DEM-Berechnung](#mengenermittlung-und-dem-berechnung)
9. [2D- und 3D-Visualisierung der Mengenermittlung](#2d--und-3d-visualisierung-der-mengenermittlung)
10. [PDF- und CSV-Export des Dashboards](#pdf--und-csv-export-des-dashboards)
11. [Empfohlener Arbeitsablauf](#empfohlener-arbeitsablauf)
12. [Fehlerbehebung](#fehlerbehebung)
13. [Häufig gestellte Fragen](#häufig-gestellte-fragen)

---

## Einführung

Das Modul **Baustellenverwaltung** (it. *Gestione Cantiere*) bündelt die Werkzeuge für den operativen und administrativen Teil einer Grabung: Personal, tägliche Anwesenheit, Ausrüstung, Budget und die Mengenermittlung der ausgehobenen Volumen aus zwei DEMs. Die Daten liegen in der PyArchInit-Datenbank (PostgreSQL oder SQLite) zusammen mit den Grabungsdaten, und jeder Datensatz gehört zu einer **Fundstelle**.

<!-- VIDEO: Einführung in das Modul Baustellenverwaltung -->
> **Video-Tutorial**: [Link zum Einführungsvideo Baustellenverwaltung einfügen]

### Komponenten des Moduls

Das Modul besteht aus fünf Fenstern:

| Fenster | Beschreibung | Tabelle |
|---------|--------------|---------|
| **Baustellen-Dashboard** | Übersicht über Budget, Personal und Ausrüstung, Mengenermittlung, PDF/CSV-Export | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (Lesen und Verlauf) |
| **Personal** | Personen- und Vertragsdaten der Mitarbeitenden auf der Grabung | `personale_table` |
| **Anwesenheit** | Tägliches Register von Anwesenheit, Urlaub, Krankheit und Arbeitsstunden | `presenze_table` |
| **Ausrüstung** | Inventar der Ausrüstung mit Status, Zuweisung und Wartung | `attrezzature_table` |
| **Budget** | Kostenpositionen pro Jahr mit geplanten und tatsächlichen Beträgen, dazu ein Analyse-Reiter | `budget_table` |

### Vokabulare (Thesaurus)

Die wichtigsten Auswahllisten der Formulare werden aus dem **Thesaurus** mit den Codes **14.1–14.7** gefüllt. Eine neue Datenbank hat keine Einträge: Die Beispieleinträge in 11 Sprachen stehen nur in der Beispieldatenbank `pyarchinit_db.sqlite`; jedes Projekt verwendet sie, ändert sie oder schreibt eigene. Das Formular zeigt die der QGIS-Sprache und danach jene, die es nur in einer anderen Sprache gibt. Die Auswahllisten sind editierbar: Ein Wert kann auch von Hand eingetragen werden.

| Code | Feld | Standardeinträge (Deutsch) |
|------|------|----------------------------|
| **14.1** | Personal › Rolle | Direktor, Bereichsleiter, Archäologe, Techniker, Arbeiter, Restaurator, Vermesser, Zeichner, Fotograf, Student |
| **14.2** | Personal › Vertragstyp | Unbefristet, Befristet, Zusammenarbeit, Freiberuflich, Ehrenamtlich, Praktikum |
| **14.3** | Anwesenheit › Tagestyp | Arbeitstag, Urlaub, Krankheit, Genehmigung, Ruhetag, Dienstreise |
| **14.4** | Ausrüstung › Kategorie | Maschine, Vermessungsinstrument, Fotoausrüstung, Handwerkzeug, Sicherheitsausrüstung, Laborausrüstung, Fahrzeug |
| **14.5** | Ausrüstung › Status | In Benutzung, In Wartung, Außer Betrieb, Verfügbar |
| **14.6** | Ausrüstung › Eigentum | Eigentum, Miete, Leihe, Ausleihe |
| **14.7** | Budget › Kategorie | Personal, Materialien, Ausrüstung, Logistik, Dokumentation, Labor, Sonstiges |

---

## Zugriff auf das Modul

### Über die Werkzeugleiste

Das Modul hat eine eigene Werkzeugleiste, **„pyArchInit - Gestione Cantiere“**, mit fünf Symbolen (in drei Gruppen getrennt):

1. **Baustellen-Dashboard** -- öffnet die Übersicht
2. **Personal** -- öffnet das Personalformular
3. **Anwesenheit** -- öffnet das Anwesenheitsformular
4. **Ausrüstung** -- öffnet das Ausrüstungsformular
5. **Budget** -- öffnet das Budgetformular

<!-- IMAGE: Werkzeugleiste Baustellenverwaltung mit den 5 Symbolen -->
> **Abb. 1**: Die fünf Symbole der Werkzeugleiste „pyArchInit - Gestione Cantiere“

### Über das Menü

Dieselben fünf Einträge befinden sich im Menü **Erweiterungen › pyArchInit - Archaeological GIS Tools**.

### Berechtigungen

Mit einer **SQLite**-Datenbank ist der Zugriff immer frei. Mit **PostgreSQL** öffnen sich die fünf Fenster, sofern die PyArchInit-Benutzertabelle (`pyarchinit_users`) existiert, nur für aktive Benutzer mit der Rolle **admin** oder **responsabile** und für den Superuser `postgres`; alle anderen erhalten die Meldung **„Zugriff verweigert“**. Ein Benutzer, der nicht in der Tabelle steht, oder eine Datenbank ohne diese Tabelle hat freien Zugriff.

---

## Baustellen-Dashboard

Das **Baustellen-Dashboard** (Controller: `Cantiere.py`) ist die Übersichtszentrale des Moduls. Es wird nicht ausgefüllt: Es liest die Daten der anderen Formulare.

### Kopfzeile: Fundstelle, Jahr, Aktualisieren

Oben, immer sichtbar, befinden sich:

| Steuerelement | Funktion |
|---------------|----------|
| **Fundstelle** | Liste der Fundstellen aus dem Fundstellenformular. Ist in der Konfiguration eine Arbeits-Fundstelle eingestellt, wird sie beim Öffnen ausgewählt |
| **Jahr** | Das aktuelle Jahr und die neun vorherigen. Gilt **nur für das Budget**: Personal, Ausrüstung und der Verlauf der Mengenermittlungen hängen nicht vom Jahr ab |
| **Aktualisieren** | Liest die Daten erneut aus der Datenbank |

Beim Wechsel von Fundstelle oder Jahr aktualisiert sich das Dashboard von selbst.

### Die drei Reiter

| Reiter | Inhalt |
|--------|--------|
| **Übersicht** | Oben die **Budget-Übersicht**; darunter nebeneinander die Übersichten **Personal** und **Ausrüstung** |
| **Mengenermittlung** | Auswahl der DEMs und Polygone, **Berechnen**, Fläche und Volumen, **Speichern**, der Bereich **Kostenanalyse**, die Schaltflächen **2D anzeigen**, **3D anzeigen**, **2DM-Export + 3D** und die Verlaufstabelle der Mengenermittlungen |
| **Export** | Die Schaltflächen **PDF Export** und **CSV Export** |

<!-- IMAGE: Reiter Übersicht / Mengenermittlung / Export des Baustellen-Dashboards -->
> **Abb. 2**: Das Baustellen-Dashboard mit der Kopfzeile Fundstelle / Jahr / Aktualisieren und den drei Reitern

### Budget-Übersicht

Berücksichtigt die Budgetpositionen der gewählten Fundstelle und des gewählten Jahres:

- **Geplant**: Summe der geplanten Beträge
- **Ausgegeben**: Summe der tatsächlichen Beträge
- **Fortschrittsbalken**: Anteil des Ausgegebenen am Geplanten in Prozent (bleibt bei 100 % stehen; null, wenn kein geplanter Betrag vorhanden ist)
- **Tortendiagramm „Budget nach Kategorie“**: **tatsächliche** Beträge nach Kategorie gruppiert (Plotly, falls verfügbar, sonst matplotlib). Positionen ohne Kategorie landen unter „Other“. Hat keine Position einen tatsächlichen Betrag, wird das Diagramm nicht gezeichnet

<!-- IMAGE: Budget-Übersicht mit Fortschrittsbalken und Tortendiagramm -->
> **Abb. 3**: Budget-Übersicht mit Fortschrittsbalken und Diagramm nach Kategorie

### Personal-Übersicht

Liest das Anwesenheitsformular der Fundstelle:

| Kennzahl | Berechnung |
|----------|------------|
| **Anwesend** | Zeilen mit einem gearbeiteten Tagestyp: „Arbeitstag“ oder „Dienstreise“ (und ihre Entsprechungen in den anderen Sprachen, außerdem Werte früherer Versionen wie „Ordinaria“, „Mezza giornata“, „Formazione“) |
| **Urlaub** | Zeilen mit Tagestyp „Urlaub“ |
| **Krank** | Zeilen mit Tagestyp „Krankheit“ |
| **Stunden Gesamt** | Summe der Regel- und Überstunden des laufenden Monats |
| **Kosten Gesamt** | Summe der Tageskosten des laufenden Monats |

Beim Vergleich wird Groß- und Kleinschreibung nicht unterschieden. „Genehmigung“ und „Ruhetag“ fallen unter keine Kennzahl. Achtung, es gibt zwei Ausweichregeln:

- **Anwesend / Urlaub / Krank** zählen die Anwesenheiten **von heute**; gibt es heute keinen Eintrag, zählen sie **alle** Einträge der Fundstelle.
- **Stunden Gesamt / Kosten Gesamt** summieren den **laufenden Monat**; gibt es im Monat nichts, summieren sie **alle** Einträge der Fundstelle.

<!-- IMAGE: Personal-Übersicht des Dashboards -->
> **Abb. 4**: Personal-Übersicht im Baustellen-Dashboard

### Ausrüstungs-Übersicht

| Kennzahl | Berechnung |
|----------|------------|
| **Gesamt** | Die gesamte Ausrüstung der Fundstelle |
| **In Gebrauch** | Status „In Benutzung“ (und die Entsprechungen in den anderen Sprachen) |
| **In Wartung** | Status „In Wartung“ |
| **Wartungshinweis** | In Rot **„⚠ N Wartung überfällig!“**, wenn es Ausrüstung gibt, deren **Nächste Wartung** vor dem heutigen Tag liegt; sonst in Grün **„Keine Überfälligkeiten“** |

**Ausgemusterte** Ausrüstung („Außer Betrieb“ sowie die italienischen Werte „Fuori servizio“, „Dismessa“, „Fuori uso“) löst keinen Hinweis aus. Die Status „Außer Betrieb“ und „Verfügbar“ haben keinen eigenen Zähler: Sie gehen nur in **Gesamt** ein.

<!-- IMAGE: Ausrüstungs-Übersicht mit Hinweis auf überfällige Wartung -->
> **Abb. 5**: Ausrüstungs-Übersicht mit dem Hinweis auf überfällige Wartungen

### Verlauf der Mengenermittlungen

Unten im Reiter **Mengenermittlung** listet eine Tabelle die **gespeicherten** Mengenermittlungen der Fundstelle auf, mit den Spalten **Datum**, **Typ**, **Fläche (m²)**, **Volumen (m³)** und **Notizen**. Berechnung und Speicherung sind im Abschnitt [Mengenermittlung und DEM-Berechnung](#mengenermittlung-und-dem-berechnung) beschrieben.

---

## Personal

Das Formular **Personal** (Controller: `Personale.py`) ist das Verzeichnis der Personen auf der Grabung. Es hat die Standard-DBMS-Werkzeugleiste von PyArchInit (Navigation, neuer Datensatz, Speichern, Löschen, Suchen, Sortieren, Alle anzeigen).

### Felder des Formulars

| Abschnitt | Feld | Beschreibung |
|-----------|------|--------------|
| Kopf | **Fundstelle** | Fundstelle der Grabung. **Pflichtfeld** |
| Persönliche Daten | **Vorname**, **Nachname** | **Pflichtfelder** |
| Persönliche Daten | **Rolle** | Auswahlliste aus Thesaurus 14.1 |
| Persönliche Daten | **Qualifikation** | Berufsbezeichnung, Freitext |
| Persönliche Daten | **Steuernummer** | Bildet zusammen mit der Fundstelle den eindeutigen Schlüssel: Es kann nicht zwei Personen mit derselben Steuernummer an derselben Fundstelle geben |
| Persönliche Daten | **E-Mail**, **Telefon**, **Adresse** | Kontaktdaten |
| Persönliche Daten | **Geburtsdatum** | Kalender |
| Vertrag | **Vertragstyp** | Auswahlliste aus Thesaurus 14.2 |
| Vertrag | **Startdatum**, **Enddatum** | Vertragszeitraum |
| Vertrag | **Stundensatz** | Euro pro Stunde; damit berechnet das Anwesenheitsformular die Tageskosten |
| Vertrag | **Tagessatz** | Euro pro Tag; das Anwesenheitsformular verwendet ihn (÷ 8 Stunden), wenn kein Stundensatz vorhanden ist; erscheint in der Personalliste der Dashboard-Exporte |
| Status | **Aktiv** | Kontrollkästchen: angehakt = im Dienst. Nur eine Information, filtert die anderen Formulare nicht |
| Unten | **Notizen** | Freitext |

Nicht gesetzte Daten bleiben auf **01/01/2000** und werden so gespeichert. Beträge werden mit Dezimalpunkt geschrieben; ein nicht numerischer Wert wird verworfen.

<!-- IMAGE: Personalformular mit ausgefüllten Feldern -->
> **Abb. 6**: Das Personalformular

---

## Anwesenheit

Das Formular **Anwesenheit** (Controller: `Presenze.py`) ist das tägliche Register. Jede Zeile ist eindeutig nach **Fundstelle, Person, Datum und Schicht**: Zwei verschiedene Schichten derselben Person am selben Tag sind erlaubt.

### Felder des Formulars

| Feld | Beschreibung |
|------|--------------|
| **Fundstelle** | **Pflichtfeld** |
| **Personal** | Auswahlliste mit den Personen der Fundstelle in der Form „id - Vorname Nachname“; in der Datenbank wird die Nummer `id_personale` gespeichert |
| **Datum** | **Pflichtfeld**: Mit dem Standarddatum 01/01/2000 wird das Speichern blockiert |
| **Arbeitsbeginn**, **Arbeitsende** | Format hh:mm; sind beide ausgefüllt, berechnet das Formular die Stunden |
| **Regelarbeitszeit**, **Überstunden** | Aus den Uhrzeiten berechnet: bis zu 8 Regelstunden, der Rest sind Überstunden. Die Überstunden können von Hand korrigiert werden (Dezimalpunkt) |
| **Tagestyp** | Auswahlliste aus Thesaurus 14.3 |
| **Schicht** | Freitext (z. B. „Morgen“, „Nachmittag“) |
| **Arbeitsbereich** | Freitext |
| **Tageskosten** | Euro, aus dem Satz der Person berechnet (siehe unten) |
| **Notizen** | Freitext |

So berechnet das Formular Stunden und Kosten:

- Die **Stunden** werden neu berechnet, wenn man Arbeitsbeginn oder Arbeitsende **ändert** und das Feld verlässt (Eingabe oder Tab). Ein Arbeitsende vor dem Arbeitsbeginn gilt als Schicht über Mitternacht. Das Formular hat kein Pausenfeld: Es zählt der gesamte Zeitraum, eine Pause wird also durch Korrigieren der Uhrzeit abgezogen
- Die **Kosten** sind (Regelstunden + Überstunden × 1,25) × **Stundensatz** der Person (Personalformular); hat die Person nur einen **Tagessatz**, ist der Stundensatz der Tagessatz ÷ 8. Sie werden neu berechnet, wenn sich die Uhrzeiten ändern, wenn die Überstunden korrigiert werden und wenn die Person gewählt wird
- Hat die Person gar keinen Satz, bleiben die Kosten unverändert
- Das Blättern durch die Datensätze berechnet **nichts** neu: Gespeicherte Stunden und Kosten, auch aus früheren Versionen, bleiben, bis man eine Uhrzeit, die Überstunden oder die Person ändert

### Schnellschaltflächen

| Schaltfläche | Wirkung |
|--------------|---------|
| **Heute Erfassen** | Heutiges Datum, **Tagestyp = „Arbeitstag“**, Arbeitsbeginn = aktuelle Uhrzeit, 8 Regelstunden, 0 Überstunden, **Schicht = „Morgen“**; ist die Person schon gewählt, die Kosten aus ihrem Satz |
| **Urlaub** / **Krankheit** / **Freistellung** | Heutiges Datum, der entsprechende Tagestyp („Urlaub“, „Krankheit“, „Genehmigung“), Uhrzeiten geleert, Stunden und Kosten auf 0 |

Der Tagestyp wird aus dem Thesaurus in der verwendeten Sprache übernommen („Lavorativa“, „Working“… auf Italienisch, Englisch…); ist der Thesaurus leer, wird derselbe Standardwert verwendet. Wurde gerade ein Datensatz angesehen, wechselt die Schaltfläche zuerst zu einem **neuen Datensatz** und füllt erst dann aus, der angesehene Datensatz bleibt also unverändert; die vier Schaltflächen verhalten sich gleich, ob man von einem neuen oder von einem angesehenen Datensatz ausgeht. Der Datensatz muss anschließend mit **Speichern** gesichert werden.

### Export

- **PDF Export**: A4-Bericht im Querformat mit den aktuellen Datensätzen (den nach einer Suche angezeigten oder allen), mit Vor- und Nachname statt der Nummer der Person
- **Excel Export**: **CSV**- oder **Excel (.xlsx)**-Datei der aktuellen Datensätze; die Person erscheint als Nummer `id_personale`

<!-- IMAGE: Anwesenheitsformular mit den Schnellschaltflächen -->
> **Abb. 7**: Das Anwesenheitsformular mit den Schaltflächen Heute Erfassen, Urlaub, Krankheit, Freistellung

---

## Ausrüstung

Das Formular **Ausrüstung** (Controller: `Attrezzature.py`) ist das Inventar der Grabung. Jedes Ausrüstungsstück ist eindeutig nach **Fundstelle und Inventarcode**.

### Felder des Formulars

| Abschnitt | Feld | Beschreibung |
|-----------|------|--------------|
| Kopf | **Fundstelle** | **Pflichtfeld** |
| Identifikation | **Inventarcode** | Bildet zusammen mit der Fundstelle den eindeutigen Schlüssel |
| Identifikation | **Name** | **Pflichtfeld**, von Hand einzutragen |
| Identifikation | **Kategorie** | Auswahlliste aus Thesaurus 14.4 |
| Identifikation | **Marke**, **Modell**, **Seriennummer** | Freitext |
| Eigentum & Kosten | **Eigentum** | Auswahlliste aus Thesaurus 14.6 |
| Eigentum & Kosten | **Kaufdatum**, **Kaufpreis**, **Mietkosten/Tag** | Daten und Beträge in Euro |
| Status & Zuweisung | **Status** | Auswahlliste aus Thesaurus 14.5 |
| Status & Zuweisung | **Zugewiesen an** | Identifikationsnummer der Person (id aus dem Personalformular); nimmt nur Zahlen an, leer, wenn nicht zugewiesen |
| Wartung | **Letzte Wartung**, **Nächste Wartung** | Kalender |
| Unten | **Notizen** | Freitext |

### Werte des Status

| Wert | Wirkung im Dashboard |
|------|----------------------|
| **In Benutzung** | Gezählt unter „In Gebrauch“ |
| **In Wartung** | Gezählt unter „In Wartung“ |
| **Außer Betrieb** | Gilt als ausgemustert: kein Wartungshinweis |
| **Verfügbar** | Nur in der Gesamtzahl |

### Wartungshinweis

Beim Öffnen eines Datensatzes zeigt das Formular, wenn die **Nächste Wartung** **heute oder bereits vorbei** ist, den Hinweis „Ausrüstung '…' benötigt Wartung!“, außer bei Ausrüstung außer Betrieb. Das Dashboard zählt dagegen die Daten **vor dem heutigen Tag**.

Achtung: Eine nie gesetzte **Nächste Wartung** bleibt auf 01/01/2000 und ist daher überfällig. Nach jedem Eingriff sowohl die letzte als auch die nächste Wartung aktualisieren.

<!-- IMAGE: Ausrüstungsformular mit ausgefüllten Feldern -->
> **Abb. 8**: Das Ausrüstungsformular

---

## Budget

Das Formular **Budget** (Controller: `Budget.py`) hat zwei Reiter: **Daten** und **Analytik**.

### Reiter Daten

| Abschnitt | Feld | Beschreibung |
|-----------|------|--------------|
| Kopf | **Fundstelle** | **Pflichtfeld** |
| Kopf | **Jahr** | **Pflichtfeld** und numerisch |
| Kostenposition | **Kategorie** | Auswahlliste aus Thesaurus 14.7; Summen und Diagramme gruppieren nach diesem Wert |
| Kostenposition | **Beschreibung** | Freitext |
| Kostenposition | **Lieferant**, **Rechnungsnummer** | Freitext |
| Kostenposition | **Ausgabendatum** | Wird vom Monatsdiagramm der Analytik verwendet |
| Kostenposition | **Erfassungsdatum** | Administrative Angabe |
| Beträge | **Geplanter Betrag**, **Tatsächlicher Betrag** | Euro, mit Dezimalpunkt |
| Unten | **Notizen** | Freitext |

Mehrere Positionen können dieselbe Kategorie haben.

### Reiter Analytik

Er aktualisiert sich beim Öffnen oder mit **Analytik Aktualisieren**; der Filter **Jahr** (leer = alle Jahre) schränkt die Positionen der Fundstelle ein.

- Vier Kacheln: **Gesamt Geplant**, **Gesamt Tatsächlich**, **Abweichung** (geplant − tatsächlich: grün, wenn positiv, rot, wenn negativ) und **Budgetauslastung** (grüner Balken bis 100 %, darüber rot)
- Tabelle nach Kategorie: geplant, tatsächlich, Abweichung, Prozentsatz und Status **Unter Budget** / **Im Budget** / **Über Budget**, mit einer Summenzeile
- Diagramme **Ausgaben nach Kategorie**, **Monatlicher Ausgabentrend** (nach Monat des Ausgabendatums) und **Abweichung nach Kategorie**
- **Analytik PDF Exportieren**: PDF der Übersicht

### Beispiel einer Budgetstruktur

| Kategorie | Beschreibung | Geplanter Betrag | Tatsächlicher Betrag |
|-----------|--------------|:----------------:|:--------------------:|
| Personal | Honorare Archäologen | 15000.00 | 12350.00 |
| Personal | Löhne Arbeiter | 8000.00 | 7200.00 |
| Ausrüstung | Miete Totalstation | 3000.00 | 3000.00 |
| Materialien | Abdeckplanen | 500.00 | 480.00 |
| Logistik | Treibstoff | 2000.00 | 1800.00 |
| Dokumentation | Fundtüten, Etiketten, Formblätter | 300.00 | 250.00 |

<!-- IMAGE: Reiter Analytik des Budgetformulars -->
> **Abb. 9**: Der Reiter Analytik des Budgetformulars

---

## Mengenermittlung und DEM-Berechnung

Die Mengenermittlung erfolgt im Reiter **Mengenermittlung** des Dashboards und vergleicht **zwei DEMs** derselben Grabung: eines **vorher** und eines **nachher**.

### Die Steuerelemente

| Steuerelement | Verwendung |
|---------------|------------|
| **DGM vorher** | Geländeraster vor der Grabung |
| **DGM nachher** | Geländeraster nach der Grabung |
| **Polygonlayer** | Optional: Polygon des Eingriffsbereichs, als **Zuschnittmaske** verwendet |
| **Mauern / Strukturen** | Optional: Polygone von Mauern und Strukturen, die vom Volumen **ausgeschlossen** werden |
| **Berechnen** | Führt die Berechnung aus |
| **Fläche (m²)**, **Volumen (m³)** | Ergebnisse |
| **Speichern** | Speichert das Ergebnis im Verlauf |

Die Auswahllisten zeigen die Raster- und Polygonlayer des QGIS-Projekts und werden **bei jedem Klick auf Berechnen neu geladen**: Ein Layer, der nach dem Öffnen des Dashboards hinzugefügt wurde, ist sofort verfügbar.

### Vorgehensweise

1. Die beiden DEMs in QGIS laden (gleiches Koordinatenbezugssystem)
2. Das **Baustellen-Dashboard** öffnen, Reiter **Mengenermittlung**
3. **DGM vorher** und **DGM nachher** wählen: Es müssen zwei **verschiedene** Raster sein (auch als Dateien auf der Festplatte), sonst bricht die Berechnung mit einer Warnung ab
4. Optional: **Polygonlayer** und/oder **Mauern / Strukturen** wählen
5. **Berechnen** drücken
6. Fläche und Volumen ablesen; **Speichern** drücken, um sie im Verlauf zu behalten

### Was berechnet wird

- Die Differenz ist **DEM pre − DEM post** auf dem Raster des DEM pre: **positive** Werte = abgetragener Boden (Abtrag), **negative** = aufgetragener Boden (Auftrag)
- **Volumen (m³)**: Summe der Absolutwerte der Differenz mal Pixelfläche, also die gesamte Erdbewegung (Abtrag + Auftrag)
- **Fläche (m²)**: Fläche der Zellen, in denen die Differenz **1 cm** überschreitet

### Zuschnittpolygon

Ist ein **Polygonlayer** gewählt, werden beide DEMs **vor** der Differenzbildung auf das Polygon zugeschnitten, auf demselben Pixelraster wie das DEM pre (so bleiben die beiden Zuschnitte deckungsgleich). Die zugeschnittenen DEMs werden dem Projekt hinzugefügt. Das Ergebnis des Zuschnitts (geschriebene Dateien oder der Grund des Fehlschlags: anderes KBS, keine Überschneidung, unlesbare Datei) erscheint in der **QGIS-Meldungsleiste**.

### Mauern und Strukturen

Mit einem Layer in **Mauern / Strukturen** werden die von den Mauerpolygonen bedeckten Zellen im Differenzraster zu NODATA und gehen nicht ins Volumen ein. Die Meldungsleiste bestätigt dies (z. B. `walls masked: muri_trincea_42`).

### Speichern im Verlauf

Die Berechnung wird **nicht** automatisch gespeichert: Das übernimmt **Speichern**, das Fundstelle, den Namen „Calcolo jjjj-mm-tt hh:mm“, den Typ `differenza_dem`, die Namen der DEMs und des Polygons, Fläche, Volumen und Datum erfasst. Der Verlauf wird sofort aktualisiert. Mengenermittlungen vom Typ `dem_poligono`, die mit früheren Versionen gespeichert wurden, bleiben im Verlauf sichtbar, dieser Modus kann aber nicht mehr gewählt werden: Das Polygon dient nur noch dem Zuschnitt.

### Kostenanalyse

Der Bereich **Kostenanalyse** unter **Speichern** hat zwei einzustellende Werte:

- **Einheitskosten** (€/m³)
- **Leistung** (m³ pro Tag)

und drei Ergebnisse, berechnet auf dem aktuellen Volumen: **Gesamtkosten** (Volumen × Einheitskosten), **Geschätzte Tage** (Volumen ÷ Leistung) und **Tageskosten** (Einheitskosten × Leistung). Die beiden Werte werden **pro Fundstelle** in den QGIS-Einstellungen gespeichert (`pyArchInit/site_dashboard/costs/<Fundstelle>/…`) und wieder geladen, wenn man zu dieser Fundstelle zurückkehrt.

### Praktische Anwendungen

- **Aushubvolumen**: Der Vergleich der DEMs zweier Kampagnen ergibt das bewegte Volumen
- **Sektoren**: Mit dem Zuschnittpolygon beschränkt sich die Berechnung auf einen Schnitt oder einen Bereich
- **Strukturen**: Mit ausgeschlossenen Mauern ist das Volumen nur das der Erde
- **Fortlaufende Dokumentation**: Der Verlauf hält den Fortschritt über die Zeit fest

<!-- IMAGE: Reiter Mengenermittlung nach einer Berechnung -->
> **Abb. 10**: Der Reiter Mengenermittlung nach einer Berechnung, mit Fläche, Volumen und Kostenanalyse

---

## 2D- und 3D-Visualisierung der Mengenermittlung

### Was beim Drücken von „Berechnen“ geschieht

1. Das Differenzraster wird als GeoTIFF in `<PYARCHINIT_HOME>/site_dashboard/<Name der Fundstelle>/` gespeichert, wo auch die Zuschnitte, das Polygon der Fläche und die 2DM-Dateien liegen
2. Es wird dem Projekt in der Gruppe **„Baustellen-Dashboard - Mengenermittlung“** hinzugefügt
3. Es erhält eine divergierende, auf null zentrierte Farbskala: **Rot** für den Abtrag (positive Werte), **Blau** für den Auftrag (negative Werte), fast Weiß um null
4. Die Zellen mit einer Veränderung über 1 cm werden zu einem Polygonlayer **„Cut area - <Fundstelle>“** (GeoPackage) mit halbtransparenter roter Füllung, in derselben Gruppe
5. Die Karte zoomt auf die Ausdehnung der Berechnung
6. Die Schaltflächen **2D anzeigen**, **3D anzeigen** und **2DM-Export + 3D** werden aktiviert

### 2D anzeigen

Öffnet das Fenster **„DGM-Schnitte - Mengenermittlung“** (matplotlib):

| Bereich | Beschreibung |
|---------|--------------|
| **DGM-Differenz (vorher - nachher)** | Heatmap der Differenz |
| **Verteilung Abtrag / Auftrag** | Histogramm der Abtragstiefen und Auftragshöhen |
| **Längsschnitt (O-W)** | DEM pre und DEM post entlang einer Zeile, mit dem ausgehobenen Volumen zwischen den beiden Linien gefüllt |
| **Querschnitt (N-S)** | Dasselbe entlang einer Spalte |
| **Zeile (0 = Nord)** / **Spalte (0 = West)** | Verschieben die beiden Schnitte über das Raster |
| **PNG speichern** | Speichert die gesamte Abbildung als Bild |

Kann das Fenster nicht geöffnet werden, zoomt die Schaltfläche nur die Karte auf das Differenzraster.

<!-- IMAGE: Fenster DEM Sections mit Heatmap, Histogramm und Schnitten -->
> **Abb. 11**: Das Fenster von 2D anzeigen mit Heatmap, Histogramm und den beiden Schnitten

### 3D anzeigen

Öffnet die **„3D-DGM-Ansicht - Mengenermittlung“** und wählt die erste verfügbare Engine in dieser Reihenfolge:

1. **PyVista** (VTK)
2. **Plotly** in einer Webansicht (erfordert Qt WebEngine)
3. **QGIS-3D-Ansicht** (`Qgs3DMapCanvas`), mit dem DEM pre als Gelände und der darübergelegten Differenz
4. **matplotlib**, das immer funktioniert (an den Rändern des Zuschnitts können Spitzen auftreten)

Die verwendete Engine oder der Grund, warum eine übersprungen wurde, erscheint in der QGIS-Meldungsleiste. In den Fenstern PyVista, Plotly und matplotlib gibt es:

| Steuerelement | Beschreibung |
|---------------|--------------|
| **Modus** | **Vorher + Nachher**, **Nur Differenz**, **Nur DGM vorher** |
| **Überhöhung Z** | Von 0,1 bis 20 (Standard 2) |
| **PNG speichern** / **Schließen** | Speichert das Bild / schließt |

<!-- IMAGE: 3D-Ansicht im Modus Pre + Post -->
> **Abb. 12**: Die 3D-Ansicht der Mengenermittlung im Modus Vorher + Nachher

### 2DM-Export + 3D

Schreibt im Ordner der Fundstelle eine **2DM**-Datei für das DEM pre und eine für das DEM post auf die Festplatte (regelmäßiges Netz aus Vierecken; über etwa **15 000 Zellen** wird das DEM neu abgetastet, NODATA-Zellen werden übersprungen und das Netz folgt dem Zuschnitt). Anschließend öffnet es die 3D-Ansicht (PyVista, sonst Plotly, sonst matplotlib). Die 2DM-Dateien werden **nicht** in das QGIS-Projekt geladen: Sie sind für externe Programme gedacht.

---

## PDF- und CSV-Export des Dashboards

Die Schaltflächen befinden sich im Reiter **Export**. Eine Fundstelle muss ausgewählt sein. Die vorgeschlagene Datei ist `site_dashboard_<Fundstelle>_<Jahr>` im PyArchInit-Ordner.

### PDF-Export

A4-Bericht mit:

- **Deckblatt** mit Fundstelle, Jahr und Erstellungsdatum
- **Budgetübersicht** der Fundstelle und des Jahres: Tabelle Kategorie / Beschreibung / Geplant / Tatsächlich / Differenz mit Summe und Balkendiagramm nach Kategorie
- **Personal**: Liste der Personen der Fundstelle (Vorname, Nachname, Rolle, Vertrag, E-Mail, Tagessatz)
- **Ausrüstungsinventar**: Code, Name, Kategorie, Marke, Modell, Status
- **Mengenermittlung**: alle gespeicherten Mengenermittlungen der Fundstelle, mit Gesamtfläche und Gesamtvolumen
- **Kostenanalyse**: eingestellte Einheitskosten und Leistung sowie für jede Mengenermittlung Volumen, Kosten, Tage und Tageskosten, mit den Summen
- **Statistiken**: Gesamtpersonal, Gesamtausrüstung, geplant, tatsächlich, Abweichung, Anzahl der Mengenermittlungen, Gesamtfläche und Gesamtvolumen, Abtrag und Auftrag, Gesamtkosten und Tage

In den Statistiken summiert **Abtrag** die Volumen der Mengenermittlungen vom Typ `differenza_dem` und **Auftrag** die der anderen Typen (die alten `dem_poligono`). Das PDF verwendet Unicode-Schriften und gibt daher Buchstaben mit diakritischen Zeichen, Griechisch, Arabisch, Rumänisch und Polnisch korrekt wieder.

### CSV-Export

- Kodierung **UTF-8 mit BOM** und Trennzeichen **`;`**, damit Excel die Datei korrekt öffnet
- Abschnitte: `=== METADATEN ===`, `=== BUDGET ===`, `=== PERSONAL ===`, `=== AUSRÜSTUNG ===`, `=== MENGENERMITTLUNG ===`, `=== KOSTENANALYSE ===`, `=== ZUSAMMENFASSUNG ===`
- Das Budget enthält Lieferant, Rechnung und Datum; das Personal auch das Telefon; die Ausrüstung auch das Eigentum
- Die Spaltenköpfe sind in der QGIS-Sprache (alle 11 Sprachen)

<!-- IMAGE: Aus dem Dashboard exportiertes PDF -->
> **Abb. 13**: Beispiel eines aus dem Baustellen-Dashboard exportierten PDF

---

## Empfohlener Arbeitsablauf

### Anfangsphase (vor der Grabung)

1. **Die Fundstelle einrichten** im Fundstellenformular von PyArchInit (falls noch nicht vorhanden)
2. **Das Personal eintragen** mit Rolle, Vertrag und Sätzen
3. **Die Ausrüstung eintragen** mit Status und Wartungsdaten
4. **Das Budget festlegen**: die geplanten Positionen der Kampagne, mit Jahr und geplantem Betrag

### Arbeitsphase (während der Grabung)

1. **Die Anwesenheit täglich erfassen** (Heute Erfassen, dann Speichern)
2. **Die tatsächlichen Beträge** des Budgets laufend mit den Ausgaben aktualisieren
3. **Den Status der Ausrüstung** und die durchgeführten Wartungen aktualisieren
4. **Das Dashboard** für den Verlauf konsultieren

### Abschlussphase (Ende der Grabung)

1. **Die Volumen berechnen** mit der Mengenermittlung und mit **Speichern** sichern
2. **Das Endbudget prüfen** im Reiter Analytik
3. **Die Verträge abschließen**: Enddatum und Kontrollkästchen Aktiv im Personalformular
4. Das PDF oder CSV des Dashboards **exportieren**

```
Kampagnenbeginn         Während der Grabung        Kampagnenende
 +-----------+          +----------------+         +-----------+
 | Personal  |   --->   | Anwesenheit    |   --->  | Mengen-   |
 | Ausrüst.  |          | (täglich)      |         | ermittlung|
 | Budget    |          | Budget         |         | Budget    |
 | (geplant) |          | (tatsächlich)  |         | (final)   |
 +-----------+          +----------------+         +-----------+
                              |
                        Baustellen-Dashboard
                        (laufende Überwachung)
```

---

## Fehlerbehebung

### Das Dashboard zeigt keine Daten

- Die ausgewählte **Fundstelle** prüfen und **Aktualisieren** drücken
- Für das Budget auch das **Jahr** prüfen: Die Übersicht berücksichtigt nur die Positionen dieses Jahres
- Erscheint unter PostgreSQL „Zugriff verweigert“, ist die Rolle admin oder responsabile erforderlich

### „Anwesend“ bleibt bei null

- Der Tagestyp muss „Arbeitstag“ oder „Dienstreise“ sein (oder eine Entsprechung in den anderen Sprachen); ein abweichender, von Hand eingetragener Wert wird nicht gezählt
- „Genehmigung“ und „Ruhetag“ werden nicht als Anwesenheit gezählt

### Das Tortendiagramm des Budgets ist leer

- Das Diagramm verwendet die **tatsächlichen Beträge**: Es braucht mindestens eine Position der Fundstelle und des Jahres mit einem tatsächlichen Betrag größer als null

### Unerwartete Wartungshinweise

- Eine nie gesetzte **Nächste Wartung** bleibt auf 01/01/2000 und ist überfällig: das echte Datum eintragen
- Für nicht mehr verwendete Ausrüstung den Status **Außer Betrieb** setzen

### Die DEM-Berechnung bricht ab

- „Select both DEM layers“: beide DEMs wählen
- DEM pre und DEM post sind derselbe Layer oder dieselbe Datei: zwei verschiedene Raster wählen
- Der Zuschnitt wird nicht angewendet: den Grund in der QGIS-Meldungsleiste lesen (anderes KBS als die DEMs, Polygon, das die Raster nicht berührt)

### Die Person erscheint nicht in der Auswahlliste Personal der Anwesenheit

- Die Auswahlliste zeigt nur die Personen der im Anwesenheitsformular ausgewählten **Fundstelle**

---

## Häufig gestellte Fragen

### Funktioniert das Modul sowohl mit PostgreSQL als auch mit SQLite?

**Ja.** Tabellen und Thesaurus-Einträge werden von der Datenbankaktualisierung auf beiden angelegt. Unter PostgreSQL kann der Zugriff nach Rolle eingeschränkt sein (siehe [Zugriff auf das Modul](#zugriff-auf-das-modul)).

### Kann ich mehrere Grabungen verwalten?

**Ja.** Jeder Datensatz gehört zu einer Fundstelle; das Dashboard zeigt die ausgewählte Fundstelle.

### Ist das Budget mit den Personalkosten verknüpft?

Nein. Das Budget stammt aus dem Budgetformular, die Personalkosten aus der Summe der Tageskosten der Anwesenheit. Für einen Vergleich empfiehlt sich eine Budgetposition der Kategorie „Personal“.

### Lassen sich die Budgetkategorien anpassen?

**Ja.** Man kann dem Thesaurus 14.7 Einträge hinzufügen oder eine Kategorie von Hand eintragen. Immer dieselben Begriffe zu verwenden, hält Summen und Diagramme lesbar.

### Gehen die Berechnungen der Mengenermittlung beim Schließen von QGIS verloren?

Mit **Speichern** gesicherte Mengenermittlungen bleiben in der Datenbank; Raster und Polygone bleiben im Ordner `site_dashboard` der Fundstelle. Eine nicht gespeicherte Berechnung erscheint nicht im Verlauf.

### Kann ich eine Mengenermittlung aus dem Verlauf löschen?

Nicht über das Dashboard. Die Mengenermittlungen sind Zeilen der Tabelle `computo_metrico_table` und können mit einer SQL-Abfrage gelöscht werden.

---

*PyArchInit-Dokumentation - Baustellenverwaltung*
*Version: 5.31*
*Letzte Aktualisierung: Dezember 2026*
