# Samouczek 28: Eksport do GeoPackage

## Wprowadzenie

Funkcja **Eksport do GeoPackage** pozwala spakować warstwy wektorowe i rastrowe PyArchInit do jednego pliku GeoPackage (.gpkg). Ten format idealnie nadaje się do udostępniania, archiwizacji i przenoszenia danych GIS.

### Zalety GeoPackage

| Aspekt | Zaleta |
|---------|-----------|
| Jeden plik | Wszystkie dane w jednym pliku |
| Przenośność | Łatwe udostępnianie |
| Standard OGC | Powszechna zgodność |
| Wiele warstw | Wektory i rastry razem |
| Oparty na SQLite | Lekki i szybki |

## Dostęp

### Z menu
**PyArchInit** → **Spakuj do GeoPackage**

## Interfejs

### Panel eksportu

```
+--------------------------------------------------+
|        Importuj do GeoPackage                     |
+--------------------------------------------------+
| Miejsce docelowe:                                 |
|   [____________________________] [Przeglądaj]    |
+--------------------------------------------------+
| [Eksportuj warstwy wektorowe]                    |
| [Eksportuj warstwy rastrowe]                     |
+--------------------------------------------------+
```

## Procedura

### Eksport warstw wektorowych

1. Zaznacz warstwy do wyeksportowania w panelu Warstwy QGIS.
2. Otwórz narzędzie Eksport do GeoPackage.
3. Podaj ścieżkę i nazwę pliku docelowego.
4. Kliknij **„Eksportuj warstwy wektorowe”**.

### Eksport warstw rastrowych

1. Zaznacz warstwy rastrowe w panelu Warstwy.
2. Podaj miejsce docelowe (ten sam plik lub nowy).
3. Kliknij **„Eksportuj warstwy rastrowe”**.

### Eksport łączony

Aby umieścić wektory i rastry w tym samym pliku GeoPackage:
1. Najpierw wyeksportuj wektory.
2. Następnie wyeksportuj rastry do tego samego pliku.
3. System doda warstwy do istniejącego pliku GeoPackage.

## Wybór warstw

### Metoda

1. W panelu Warstwy QGIS zaznacz potrzebne warstwy:
   - Ctrl+klik – zaznaczanie wielu warstw,
   - Shift+klik – zaznaczanie zakresu.
2. Otwórz Eksport do GeoPackage.
3. Zaznaczone warstwy zostaną wyeksportowane.

### Zalecane warstwy

| Warstwa | Typ | Uwagi |
|-------|------|------|
| pyunitastratigrafiche | Wektorowa | JS warstw (depozytów) |
| pyunitastratigrafiche_usm | Wektorowa | JS murów |
| pyarchinit_quote | Wektorowa | Punkty wysokościowe (rzędne) |
| pyarchinit_siti | Wektorowa | Stanowiska |
| Ortofoto | Rastrowa | Ortofotomapa wykopu |

## Wynik

### Struktura pliku GeoPackage

```
output.gpkg
├── pyunitastratigrafiche (vector)
├── pyunitastratigrafiche_usm (vector)
├── pyarchinit_quote (vector)
└── ortofoto (raster)
```

### Ścieżka domyślna

```
~/pyarchinit/pyarchinit_DB_folder/
```

## Opcje eksportu

### Warstwy wektorowe

- Zachowuje oryginalne geometrie.
- Zachowuje wszystkie atrybuty.
- Automatycznie przekształca nazwy ze spacjami (używa podkreślenia).

### Warstwy rastrowe

- Obsługuje popularne formaty (GeoTIFF itp.).
- Zachowuje georeferencję.
- Zachowuje układ odniesienia.

## Typowe zastosowania

### Udostępnianie projektu

```
1. Zaznacz wszystkie warstwy projektu
2. Wyeksportuj je do GeoPackage
3. Udostępnij plik .gpkg
4. Odbiorca otwiera go bezpośrednio w QGIS
```

### Archiwizacja sezonu

```
1. Pod koniec sezonu zaznacz warstwy końcowe
2. Wyeksportuj je do GeoPackage z datą w nazwie
3. Zarchiwizuj razem z dokumentacją
```

### Kopia zapasowa GIS

```
1. Okresowo eksportuj bieżący stan
2. Przechowuj wersje z datami
3. Używaj ich do odtwarzania po awarii
```

## Dobre praktyki

### 1. Przed eksportem

- Sprawdź kompletność warstw.
- Sprawdź układ odniesienia.
- Zapisz projekt QGIS.

### 2. Nazewnictwo

- Używaj opisowych nazw plików.
- Umieszczaj datę w nazwie.
- Unikaj znaków specjalnych.

### 3. Weryfikacja

- Otwórz utworzony plik GeoPackage.
- Sprawdź, czy są w nim wszystkie warstwy.
- Sprawdź atrybuty.

## Rozwiązywanie problemów

### Eksport nie powiódł się

**Przyczyny**:
- nieprawidłowa warstwa,
- brak uprawnień zapisu w ścieżce,
- za mało miejsca na dysku.

**Rozwiązania**:
- Sprawdź poprawność warstwy.
- Sprawdź uprawnienia folderu.
- Zwolnij miejsce na dysku.

### Brakujące warstwy

**Przyczyna**: warstwa nie została zaznaczona.

**Rozwiązanie**: sprawdź zaznaczenie w panelu Warstwy.

### Raster nie został wyeksportowany

**Przyczyny**:
- nieobsługiwany format,
- plik źródłowy jest niedostępny.

**Rozwiązania**:
- Przekonwertuj raster do GeoTIFF.
- Sprawdź ścieżkę pliku źródłowego.

## Źródła

### Pliki źródłowe
- `tabs/gpkg_export.py` – interfejs eksportu
- `gui/ui/gpkg_export.ui` – układ interfejsu

### Dokumentacja
- [GeoPackage Standard](https://www.geopackage.org/)
- [QGIS GeoPackage Support](https://docs.qgis.org/)

---

## Samouczek wideo

### Eksport do GeoPackage
`[Placeholder: video_geopackage.mp4]`

**Zawartość**:
- wybór warstw,
- eksport wektorów i rastrów,
- weryfikacja wyniku,
- dobre praktyki.

**Przewidywany czas trwania**: 8–10 minut

---

*Ostatnia aktualizacja: styczeń 2026*
