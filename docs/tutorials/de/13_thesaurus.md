# Tutorial 13: Thesaurus-Verwaltung

## Einführung

Der **Thesaurus** von PyArchInit ist das zentralisierte System zur Verwaltung kontrollierter Vokabulare. Er ermöglicht die Definition und Pflege von Wertelisten, die in allen Formularen des Plugins verwendet werden, und gewährleistet terminologische Konsistenz und erleichtert die Suche.

### Hauptfunktionen

- Vokabularverwaltung für jedes Formular
- Mehrsprachige Unterstützung
- Kürzel und erweiterte Beschreibungen
- Integration mit GPT für Vorschläge
- Import/Export aus CSV-Dateien

---

## Zugriff auf den Thesaurus

### Über Menü
1. Menü **PyArchInit** in der QGIS-Menüleiste
2. **Thesaurus** (oder **Thesaurus form**) auswählen

### Über Toolbar
1. PyArchInit-Toolbar finden
2. Auf das **Thesaurus**-Symbol (Buch/Wörterbuch) klicken

---

## Oberflächenübersicht

### Hauptbereiche

| # | Bereich | Beschreibung |
|---|---------|-------------|
| 1 | DBMS-Toolbar | Navigation, Suche, Speichern |
| 2 | Tabellenauswahl | Auswahl des zu konfigurierenden Formulars |
| 3 | Kürzelfelder | Code, Erweiterung, Typologie |
| 4 | Beschreibung | Detaillierte Beschreibung des Begriffs |
| 5 | Sprache | Sprachauswahl |
| 6 | Werkzeuge | CSV-Import, GPT-Vorschläge |

---

## Thesaurus-Felder

### Tabellenname

**Feld**: `comboBox_nome_tabella`
**Datenbank**: `nome_tabella`

Wählt das Formular, für das Werte definiert werden sollen.

**Verfügbare Tabellen:**
| Tabelle | Beschreibung |
|---------|-------------|
| `us_table` | SE/USM-Formular |
| `site_table` | Fundort-Formular |
| `periodizzazione_table` | Periodisierung |
| `inventario_materiali_table` | Materialinventar |
| `pottery_table` | Keramik-Formular |
| `campioni_table` | Proben-Formular |
| `documentazione_table` | Dokumentation |
| `tomba_table` | Grab-Formular |
| `individui_table` | Individuen-Formular |
| `fauna_table` | Archäozoologie |
| `ut_table` | UT-Formular |

### Kürzel

**Feld**: `comboBox_sigla`
**Datenbank**: `sigla`

Kurzcode/Abkürzung des Begriffs.

**Beispiele:**
- `MR` für Mauer
- `SE` für Stratigraphische Einheit
- `KR` für Keramik

### Erweitertes Kürzel

**Feld**: `comboBox_sigla_estesa`
**Datenbank**: `sigla_estesa`

Vollständige Form des Begriffs.

**Beispiele:**
- `Perimetrale Mauer`
- `Stratigraphische Einheit`
- `Gebrauchskeramik`

### Beschreibung

**Feld**: `textEdit_descrizione_sigla`
**Datenbank**: `descrizione`

Detaillierte Beschreibung des Begriffs, Definition, Verwendungshinweise.

### Kürzeltypologie

**Feld**: `comboBox_tipologia_sigla`
**Datenbank**: `tipologia_sigla`

Numerischer Code, der das Zielfeld identifiziert.

**Code-Struktur:**
```
X.Y wobei:
X = Formularnummer (1 Fundort, 2 SE/USM, 3 Materialinventar, 4 Proben, 6 Struktur,
    7 Grab, 8 Individuen, 9 Dokumentation, 10 TMA, 11 Keramik, 12 UT, 13 Fauna)
Y = Feldnummer
```

**Beispiele für us_table:**
| Code | Feld |
|------|------|
| 2.1 | Sektor |
| 2.3 | Stratigraphische Definition |
| 2.4 | Interpretierte Definition |

### Sprache

**Feld**: `comboBox_lingua`
**Datenbank**: `lingua`

Sprache des Begriffs.

**Unterstützte Sprachen:**
- IT (Italienisch)
- EN_US (Englisch)
- DE (Deutsch)
- FR (Französisch)
- ES (Spanisch)
- AR (Arabisch)
- CA (Katalanisch)
- RO (Rumänisch)
- PT (Portugiesisch)
- EL (Griechisch)
- PL (Polnisch)

---

## Hierarchie-Felder

### Parent-ID

**Feld**: `comboBox_id_parent`
**Datenbank**: `id_parent`

ID des übergeordneten Begriffs (für hierarchische Strukturen).

### Parent-Kürzel

**Feld**: `comboBox_parent_sigla`
**Datenbank**: `parent_sigla`

Kürzel des übergeordneten Begriffs.

### Hierarchie-Ebene

**Feld**: `spinBox_hierarchy`
**Datenbank**: `hierarchy_level`

Ebene in der Hierarchie (0=Wurzel, 1=erste Ebene, usw.).

---

## Spezielle Funktionen

### Ihr Thesaurus und die anderen Sprachen

Der Thesaurus gehört zum Projekt. Eine neue Datenbank ist zunächst **leer**; die Beispieleinträge in 11 Sprachen stehen nur in der Beispieldatenbank (`resources/dbfiles/pyarchinit_db.sqlite`): Sie können sie verwenden, ergänzen, ändern oder alle löschen und neu beginnen. Das Plugin fügt nie von sich aus Einträge hinzu.

**Begriffe in einer anderen Sprache.** Die Auswahllisten zeigen zuerst die Einträge in der QGIS-Sprache und danach jene, die es nur in einer anderen Sprache gibt, mit dem Sprachkürzel: `Strato di cenere (it)`. Der Hinweis erscheint nur am Bildschirm: Gespeichert wird `Strato di cenere`.

**Übersetzung hinzufügen.** Öffnen Sie einen Eintrag, drücken Sie die Schaltfläche, wählen Sie die Sprache und geben Sie Begriff und Beschreibung ein: Der neue Eintrag erhält dasselbe **Kürzel**, das die Übersetzungen verbindet. Für die Beispieleinträge wird die Übersetzung bereits vorgeschlagen. Beim Ändern des Kürzels oder Löschen eines Eintrags fragt das Formular, ob dies auch für die Übersetzungen gelten soll.

**Ein Kürzel pro Begriff.** Haben zwei Begriffe derselben Liste dasselbe Kürzel, lassen sich ihre Übersetzungen nicht verbinden.

### Aus SKOS importieren

Die Schaltfläche **Aus SKOS importieren** übernimmt die im Vokabular-Repository von Extended Matrix veröffentlichten pyArchInit-Begriffe in Ihren Thesaurus. Das ist praktisch für eine neue Datenbank, die leer beginnt.

1. Wählen Sie das Formular und drücken Sie **Aus dem Repository laden**, oder öffnen Sie mit **Datei öffnen…** eine `.ttl`-Datei.
2. Wählen Sie Listen und Sprachen. Neben jeder Sprache steht, wie viele Begriffe die Quelle enthält.
3. Prüfen Sie die Vorschau und entfernen Sie die Häkchen bei unerwünschten Einträgen.
4. Drücken Sie **Importieren** und bestätigen Sie.

Vor der Bestätigung wird nichts geschrieben, und Ihre Einträge bleiben unverändert. **Anders als Ihrer**: Der Eintrag ist nicht ausgewählt; wählen Sie ihn aus, ersetzt der Text der Quelle Ihren. **Mehrdeutiges Kürzel**: Das Kürzel steht für mehrere Begriffe, der Eintrag wird nicht importiert. Übersetzungen erhalten das Kürzel, das Sie bereits verwenden. Ein gelöschter Eintrag wird wieder als neu vorgeschlagen. Aus dem Vokabular zurückgezogene Einträge werden nicht vorgeschlagen; die bereits in Ihrem Thesaurus vorhandenen bleiben.

### GPT-Vorschläge

Die Schaltfläche "Vorschläge" verwendet OpenAI GPT für:
- Automatische Beschreibungsgenerierung
- Bereitstellung von Wikipedia-Referenzlinks
- Definitionsvorschläge im archäologischen Kontext

**Verwendung:**
1. Einen Begriff unter "Erweitertes Kürzel" auswählen oder eingeben
2. Auf "Vorschläge" klicken
3. GPT-Modell auswählen
4. Auf Generierung warten
5. Überprüfung und Speicherung

**Hinweis:** Erfordert konfigurierte OpenAI API-Key.

### CSV-Import

Für SQLite-Datenbanken können Vokabulare aus CSV-Dateien importiert werden.

**Erforderliches CSV-Format:**
```text
nome_tabella,sigla,sigla_estesa,descrizione,tipologia_sigla,lingua
us_table,MR,Mauer,Mauerstruktur,2.4,DE
us_table,BO,Boden,Begehungsfläche,2.4,DE
```

**Vorgehensweise:**
1. Auf "CSV importieren" klicken
2. Datei auswählen
3. Import bestätigen
4. Importierte Daten überprüfen

---

## Operativer Arbeitsablauf

### Neuen Begriff hinzufügen

1. **Thesaurus öffnen**
   - Über Menü oder Toolbar

2. **Neuer Datensatz**
   - Auf "New Record" klicken

3. **Tabelle auswählen**
   ```
   Tabellenname: us_table
   ```

4. **Begriff definieren**
   ```
   Kürzel: BR
   Erweitertes Kürzel: Brunnen
   Kürzeltypologie: 2.4
   Sprache: DE
   ```

5. **Beschreibung**
   ```
   In den Boden gegrabene Struktur zur
   Wasserversorgung. Gewöhnlich runde Form
   mit Auskleidung aus Stein oder Ziegeln.
   ```

6. **Speichern**
   - Auf "Save" klicken

### Begriffe suchen

1. Auf "New Search" klicken
2. Kriterien ausfüllen:
   - Tabellenname
   - Kürzel oder erweitertes Kürzel
   - Sprache
3. Auf "Search" klicken
4. Zwischen Ergebnissen navigieren

### Bestehenden Begriff bearbeiten

1. Zu ändernden Begriff suchen
2. Erforderliche Felder bearbeiten
3. Auf "Save" klicken

---

## Organisation der Typologie-Codes

### Die Codes der Formulare

Die Codes werden nicht frei gewählt: Jede Dropdown-Liste eines Formulars liest ihren eigenen, festen Code. Einige Beispiele — die vollständige Liste, Formular für Formular, öffnet sich im Thesaurus-Fenster über die Schaltfläche **Siehe Liste der Codes**:

**site_table (1.x):**
| Code | Feld |
|------|------|
| 1.1 | Fundortdefinition |
| 1.2 | Staat |
| 1.3 | Region |
| 1.4 | Provinz |
| 1.5 | Gemeinde |

**us_table (2.x):**
| Code | Feld |
|------|------|
| 2.1 | Sektor |
| 2.3 | Stratigraphische Definition |
| 2.4 | Interpretierte Definition |
| 2.8 | Ausgrabungsmethode |

**inventario_materiali_table (3.x):**
| Code | Feld |
|------|------|
| 3.1 | Fundtyp |
| 3.2 | Materialklasse |
| 3.3 | Definition |

**pottery_table (11.x):**
| Code | Feld |
|------|------|
| 11.1 | Fabric |
| 11.4 | Form |
| 11.6 | Ware |

---

## Best Practices

### Terminologische Konsistenz

- Immer dieselben Begriffe für dieselben Konzepte verwenden
- Undokumentierte Synonyme vermeiden
- Angenommene Konventionen dokumentieren

### Mehrsprachigkeit

- Begriffe in allen erforderlichen Sprachen erstellen
- Entsprechungen zwischen Sprachen beibehalten
- Offizielle Übersetzungen verwenden, wenn verfügbar

### Hierarchie

- Hierarchische Struktur für verwandte Begriffe verwenden
- Ebenen klar definieren
- Beziehungen dokumentieren

### Wartung

- Vokabulare regelmäßig überprüfen
- Veraltete Begriffe löschen
- Beschreibungen aktualisieren

---

## Fehlerbehebung

### Problem: Begriff nicht in ComboBox sichtbar

**Ursache:** Falscher Typologie-Code oder nicht übereinstimmende Sprache.

**Lösung:**
1. tipologia_sigla-Code überprüfen
2. Eingestellte Sprache kontrollieren
3. Überprüfen, dass der Datensatz gespeichert ist

### Problem: CSV-Import fehlgeschlagen

**Ursache:** Falsches Dateiformat.

**Lösung:**
1. CSV-Struktur überprüfen
2. Trennzeichen kontrollieren (Komma)
3. Kodierung überprüfen (UTF-8)

### Problem: GPT-Vorschläge funktionieren nicht

**Ursache:** API-Key fehlt oder ungültig.

**Lösung:**
1. API-Key-Konfiguration überprüfen
2. Internetverbindung kontrollieren
3. OpenAI-Guthaben überprüfen

---

## Referenzen

### Datenbank

- **Tabelle**: `pyarchinit_thesaurus_sigle`
- **Mapper-Klasse**: `PYARCHINIT_THESAURUS_SIGLE`
- **ID**: `id_thesaurus_sigle`

### Quelldateien

- **UI**: `gui/ui/Thesaurus.ui`
- **Controller**: `tabs/Thesaurus.py`

---

## Video-Tutorial

### Vokabularverwaltung
**Dauer**: 10-12 Minuten
- Thesaurus-Struktur
- Begriffe hinzufügen
- Code-Organisation

[Platzhalter Video: video_thesaurus_verwaltung.mp4]

### Mehrsprachigkeit und Import
**Dauer**: 8-10 Minuten
- Sprachkonfiguration
- Import aus CSV
- GPT-Vorschläge

[Platzhalter Video: video_thesaurus_erweitert.mp4]

---

*Letzte Aktualisierung: Januar 2026*
*PyArchInit - Archäologisches Datenverwaltungssystem*

---

## Interaktive Animation

Erkunden Sie die interaktive Animation, um mehr über dieses Thema zu erfahren.

[Interaktive Animation öffnen](../../animations/pyarchinit_thesaurus_animation.html)
