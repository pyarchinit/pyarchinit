# Samouczek 27: TOPS – Total Open Station

## Wprowadzenie

**TOPS** (Total Open Station) to integracja PyArchInit z otwartoźródłowym oprogramowaniem do pobierania i konwersji danych z tachimetrów. Pozwala importować pomiary geodezyjne bezpośrednio do systemu PyArchInit.

### Czym jest Total Open Station?

Total Open Station to wolne oprogramowanie służące do:
- pobierania danych z tachimetrów,
- konwersji między formatami,
- eksportu do formatów zgodnych z GIS.

PyArchInit integruje TOPS, aby uprościć import danych z wykopalisk.

## Dostęp

### Z menu
**PyArchInit** → **TOPS (Total Open Station)**

## Interfejs

### Panel główny

```
+--------------------------------------------------+
|         Total Open Station do PyArchInit          |
+--------------------------------------------------+
| Wejście:                                          |
|   Plik: [___________________] [Przeglądaj]       |
|   Format wejściowy: [ComboBox formatów]          |
+--------------------------------------------------+
| Wyjście:                                          |
|   Plik: [___________________] [Przeglądaj]       |
|   Format wyjściowy: [csv | dxf | ...]            |
+--------------------------------------------------+
| [ ] Konwertuj współrzędne                        |
+--------------------------------------------------+
| [Podgląd danych – TableView]                     |
+--------------------------------------------------+
|              [Eksportuj]                          |
+--------------------------------------------------+
```

## Obsługiwane formaty

### Formaty wejściowe (tachimetry)

| Format | Producent | Rozszerzenie |
|---------|------------|------------|
| Leica GSI | Leica | .gsi |
| Topcon GTS | Topcon | .raw |
| Sokkia SDR | Sokkia | .sdr |
| Trimble DC | Trimble | .dc |
| Nikon RAW | Nikon | .raw |
| Zeiss R5 | Zeiss | .r5 |
| Ogólny CSV | - | .csv |

### Formaty wyjściowe

| Format | Zastosowanie |
|---------|----------|
| CSV | Import do Rzędnych PyArchInit |
| DXF | Import do CAD/GIS |
| GeoJSON | Bezpośredni import do GIS |
| Shapefile | Standard GIS |

## Przebieg pracy

### 1. Import danych z tachimetru

```
1. Podłącz tachimetr do komputera
2. Pobierz plik danych (format natywny)
3. Zapisz go w folderze roboczym
```

### 2. Konwersja za pomocą TOPS

```
1. Otwórz TOPS w PyArchInit
2. Wybierz plik wejściowy (Przeglądaj)
3. Wybierz właściwy format wejściowy
4. Ustaw plik wyjściowy
5. Wybierz format wyjściowy (zalecany CSV)
6. Kliknij Eksportuj
```

### 3. Import do PyArchInit

Po eksporcie do CSV:
1. System automatycznie zapyta o:
   - **nazwę stanowiska** archeologicznego,
   - **jednostkę miary** (metry),
   - **nazwisko rysownika**.
2. Punkty zostaną wczytane jako warstwa QGIS.
3. Opcjonalnie: kopia do warstwy Rzędne JS.

### 4. Konwersja współrzędnych (opcjonalnie)

Jeśli pole wyboru **„Konwertuj współrzędne”** jest zaznaczone:
- wpisz przesunięcie (offset) X, Y, Z,
- zastosuj translację współrzędnych,
- przydatne w lokalnych układach odniesienia.

## Podgląd danych

### TableView

Pokazuje podgląd importowanych danych:
| point_name | area_q | x | y | z |
|------------|--------|---|---|---|
| P001 | 1000 | 100.234 | 200.456 | 10.50 |
| P002 | 1000 | 100.567 | 200.789 | 10.45 |

### Edycja danych

- Zaznacz wiersze do usunięcia.
- Przycisk **Delete** usuwa zaznaczone wiersze.
- Przydaje się do odfiltrowania niepotrzebnych punktów.

## Integracja z Rzędnymi JS

### Automatyczne kopiowanie

Po imporcie TOPS może skopiować punkty do warstwy **„Quote US disegno”** (rzędne JS z rysunku):
1. Zostaniesz zapytany o nazwę stanowiska.
2. Zostaniesz zapytany o jednostkę miary.
3. Zostaniesz zapytany o rysownika.
4. Punkty zostaną skopiowane z poprawnymi atrybutami.

### Wypełniane atrybuty

| Atrybut | Wartość |
|-----------|--------|
| sito_q | Wpisana nazwa stanowiska |
| area_q | Wyodrębniony z point_name |
| unita_misu_q | Wpisana jednostka (metry) |
| disegnatore | Wpisane nazwisko |
| data | Bieżąca data |

## Konwencje nazewnictwa

### Format point_name

Do automatycznego wyodrębnienia obszaru:
```
[OBSZAR]-[NAZWA_PUNKTU]
Przykład: 1000-P001
```

System automatycznie rozdziela:
- `area_q` = 1000
- `point_name` = P001

## Dobre praktyki

### 1. W terenie

- Nazywaj punkty w spójny sposób.
- Umieszczaj kod obszaru w nazwie punktu.
- Zapisuj używany układ odniesienia.

### 2. Import

- Sprawdź, czy format wejściowy jest właściwy.
- Przejrzyj podgląd przed eksportem.
- Usuń błędne lub zduplikowane punkty.

### 3. Po imporcie

- Sprawdź współrzędne w QGIS.
- Skontroluj warstwę Rzędne JS.
- Powiąż punkty z właściwymi JS.

## Rozwiązywanie problemów

### Nierozpoznany format

**Przyczyna**: format tachimetru nie jest obsługiwany.

**Rozwiązanie**:
- Wyeksportuj dane z tachimetru w formacie ogólnym (CSV).
- Sprawdź dokumentację tachimetru.

### Błędne współrzędne

**Przyczyny**:
- inny układ odniesienia,
- nie zastosowano przesunięcia (offsetu).

**Rozwiązania**:
- Sprawdź układ odniesienia projektu.
- Zastosuj konwersję współrzędnych.

### Warstwa nie została utworzona

**Przyczyna**: błąd podczas importu.

**Rozwiązanie**:
- Sprawdź dziennik błędów.
- Sprawdź format pliku wyjściowego.
- Powtórz konwersję.

## Źródła

### Pliki źródłowe
- `tabs/tops_pyarchinit.py` – interfejs główny
- `gui/ui/Tops2pyarchinit.ui` – układ interfejsu

### Oprogramowanie zewnętrzne
- [Total Open Station](https://tops.iosa.it/) – główne oprogramowanie
- Dokumentacja formatów tachimetrów

---

## Samouczek wideo

### Import TOPS
`[Placeholder: video_tops.mp4]`

**Zawartość**:
- pobieranie danych z tachimetru,
- konwersja formatów,
- import do PyArchInit,
- integracja z Rzędnymi JS.

**Przewidywany czas trwania**: 12–15 minut

---

*Ostatnia aktualizacja: styczeń 2026*
