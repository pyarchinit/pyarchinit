# Tutorial 23: Bildersuche

## Einführung

Die Funktion **Bildersuche** ermöglicht das schnelle Auffinden von Bildern in der PyArchInit-Datenbank durch Filterung nach Fundort, Entitätstyp und anderen Kriterien. Sie ist ein ergänzendes Werkzeug zum Medien-Manager für die globale Suche.

## Zugriff

### Über Menü
**PyArchInit** → **Bildersuche**

## Oberfläche

### Suchpanel

```
+--------------------------------------------------------+
| Bildersuche                                            |
+--------------------------------------------------------+
| Suchfilter                                             |
|   Text suchen: [..................]                    |
|   Entitätstyp: [-- Alle -- | SE | Keramik | ... | UT]  |
|   [ ] Nur ohne Tags   [x] Teilsuche                    |
|   Fundort: [....]  Areal: [....]                       |
|   SE: [....]  Inventar-Nr.: [....]                     |
|   [Suchen]  [Filter zurücksetzen]                      |
+--------------------------------------------------------+
| Ergebnisse: 3 Bilder gefunden                          |
|  +------+  +------+  +------+                          |
|  | img  |  | img  |  | img  |                          |
|  +------+  +------+  +------+                          |
+--------------------------------------------------------+
| Details des ausgewählten Bildes                        |
|   Dateiname: ...                                       |
|   Verknüpfte Entität: ...                              |
|   Fundort: ...                                         |
|   Areal/SE: ...                                        |
|   [Zum Datensatz] [Bild öffnen]                        |
|   [Im Media Manager öffnen] [Bild exportieren]         |
+--------------------------------------------------------+
```

Das Fenster verwendet die Sprache von QGIS: Beschriftungen, Entitätstypen und Meldungen folgen der eingestellten Sprache.

### Verfügbare Filter

| Filter | Beschreibung |
|--------|-------------|
| Text suchen | Teil des Dateinamens (mit "Nur ohne Tags" auch der Beschreibung) |
| Entitätstyp | Art des Datensatzes, mit dem das Bild verknüpft ist |
| Nur ohne Tags | Nur Bilder, die mit keinem Datensatz verknüpft sind |
| Teilsuche | Teilübereinstimmung für Fundort, Areal, SE und Inventarnummer |
| Fundort | Fundort (bei UT: das Projekt) |
| Areal | Areal |
| SE | SE-Nummer |
| Inventar-Nr. | Inventarnummer (nur für Funde) |

### Entitätstypen

| Typ | Beschreibung |
|-----|-------------|
| -- Alle -- | Alle Entitäten |
| SE | Stratigraphische Einheiten |
| Keramik | Pottery-Formular (Keramik) |
| Funde | Fundinventar |
| Grab | Gräber |
| Struktur | Strukturen |
| UT | Topographische Einheiten: der Filter "Fundort" sucht im Projekt der UT |

## Funktionen

### Basissuche

1. Gewünschte Filter auswählen
2. Auf **"Suchen"** klicken
3. Ergebnisse im Raster ansehen

### Aktionen auf Ergebnissen

| Schaltfläche | Funktion |
|--------------|----------|
| Zum Datensatz | Öffnet das Formular des verknüpften Datensatzes (bei "-- Alle --" zuerst einen Typ wählen) |
| Bild öffnen | Öffnet das Bild (verkleinerte Kopie oder, falls nicht vorhanden, das Original) |
| Im Media Manager öffnen | Öffnet den Media Manager |
| Bild exportieren | Speichert eine Kopie des Bildes |

### Kontextmenü (Rechtsklick)

- **Bild öffnen**
- **Bild exportieren...**
- **Zum Datensatz**

### Nicht getaggte Bilder suchen

Kontrollkästchen **"Nur ohne Tags"**:
- Findet Bilder in der Datenbank ohne Verknüpfungen
- Nützlich für Bereinigung und Organisation
- Ermöglicht die Identifikation noch zu katalogisierender Bilder

## Typischer Arbeitsablauf

### 1. Bilder eines Fundorts finden

```
1. Fundort aus ComboBox auswählen
2. "-- Alle --" für Entitätstyp belassen
3. Auf Suchen klicken
4. Ergebnisse durchsuchen
```

### 2. Spezifische SE-Bilder finden

```
1. Fundort auswählen
2. "SE" als Entitätstyp auswählen
3. Auf Suchen klicken
4. Doppelklick zum Öffnen des Bildes
```

### 3. Nicht katalogisierte Bilder identifizieren

```
1. Fundort auswählen (oder alle)
2. "Nur ohne Tags" aktivieren
3. Auf Suchen klicken
4. Für jedes Ergebnis:
   - Bild öffnen
   - Inhalt identifizieren
   - Über Medien-Manager verknüpfen
```

## Export

### Einzelbild exportieren

1. Bild in den Ergebnissen auswählen
2. Auf **"Bild exportieren"** oder Kontextmenü klicken
3. Ziel auswählen
4. Speichern

### Mehrfachexport

Für den Export mehrerer Bilder die dedizierte Funktion **Bilder exportieren** verwenden (Tutorial 24).

## Best Practices

### 1. Effiziente Suche

- Spezifische Filter für gezielte Ergebnisse verwenden
- Mit breiten Filtern beginnen, dann einschränken
- Regelmäßig nicht getaggte Suche verwenden

### 2. Organisation

- Nicht getaggte Bilder regelmäßig katalogisieren
- Verknüpfungen nach Import überprüfen
- Konsistente Benennung beibehalten

## Fehlerbehebung

### Keine Ergebnisse

**Ursachen**:
- Zu restriktive Filter
- Keine Bilder für die Kriterien

**Lösungen**:
- Filter erweitern
- Datenexistenz überprüfen

### Bild nicht anzeigbar

**Ursachen**:
- Datei nicht gefunden
- Format nicht unterstützt

**Lösungen**:
- Dateipfad überprüfen
- Bildformat kontrollieren

## Referenzen

### Quelldateien
- `tabs/Image_search.py` - Suchoberfläche
- `gui/ui/pyarchinit_image_search_dialog.ui` - UI-Layout

### Datenbank
- `media_table` - Mediendaten
- `media_to_entity_table` - Verknüpfungen

---

## Video-Tutorial

### Bildersuche
`[Platzhalter: video_bildersuche.mp4]`

**Inhalte**:
- Filterverwendung
- Erweiterte Suche
- Ergebnisexport

**Voraussichtliche Dauer**: 8-10 Minuten

---

*Letzte Aktualisierung: Januar 2026*
