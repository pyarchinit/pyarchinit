# Samouczek 21: Karta UT – jednostki topograficzne

## Wprowadzenie

**Karta UT** (jednostki topograficzne) to moduł PyArchInit przeznaczony do dokumentowania archeologicznych badań powierzchniowych (survey). Pozwala rejestrować dane o koncentracjach materiału, anomaliach terenu i stanowiskach rozpoznanych podczas prospekcji.

### Podstawowe pojęcia

**Jednostka topograficzna (UT):**
- Wydzielony obszar o jednorodnych cechach archeologicznych
- Rozpoznany podczas prospekcji powierzchniowej
- Określony przez koncentrację materiału lub widoczne anomalie

**Prospekcja (survey):**
- Systematyczne rozpoznanie terenu
- Zbieranie danych o dawnej obecności człowieka
- Dokumentacja bez prowadzenia wykopalisk

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta UT** (lub **TU form**)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **UT**

---

## Przegląd interfejsu

Karta jest podzielona na kilka zakładek, które pozwalają udokumentować wszystkie aspekty prospekcji.

### Główne zakładki

| # | Zakładka | Opis |
|---|-----|-------------|
| 1 | Identyfikacja | Projekt, nr UT, lokalizacja |
| 2 | Opis | Definicja, opis, interpretacja |
| 3 | Dane UT | Warunki, metodyka, daty |
| 4 | Analiza | Potencjał i zagrożenie archeologiczne |

### Główny pasek narzędzi

| Przycisk | Funkcja |
|----------|----------|
| ⏮ First | Przejdź do pierwszego rekordu |
| ◀ Prev | Poprzedni rekord |
| ▶ Next | Następny rekord |
| ⏭ Last | Przejdź do ostatniego rekordu |
| 🔍 Search | Wyszukiwanie zaawansowane |
| 💾 Save | Zapisz rekord |
| 🗑 Delete | Usuń rekord |
| 📄 PDF | Eksportuj kartę do PDF |
| 📋 **PDF List** | Eksportuj listę UT do PDF |
| 📦 **GNA Export** | Eksportuj w formacie GNA |
| 🗺 Show Layer | Pokaż warstwę na mapie |

---

## Pola identyfikacyjne

### Projekt

**Pole**: `comboBox_progetto`
**Baza danych**: `progetto`

Nazwa projektu prospekcji.

### Numer UT

**Pole**: `comboBox_nr_ut`
**Baza danych**: `nr_ut`

Kolejny numer jednostki topograficznej.

### Litera UT

**Pole**: `lineEdit_ut_letterale`
**Baza danych**: `ut_letterale`

Ewentualny przyrostek literowy (np. UT 15a, 15b).

---

## Pola lokalizacji

### Dane administracyjne

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Państwo | `nazione` | Państwo |
| Region | `regione` | Region administracyjny |
| Prowincja | `provincia` | Prowincja |
| Gmina | `comune` | Gmina |
| Część miejscowości | `frazione` | Część miejscowości / osada |
| Miejscowość | `localita` | Nazwa lokalna (toponim) |
| Adres | `indirizzo` | Ulica / droga |
| Nr domu | `nr_civico` | Numer domu |

### Dane kartograficzne

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Mapa IGM | `carta_topo_igm` | Arkusz IGM |
| Mapa CTR | `carta_ctr` | Element CTR |
| Arkusz katastralny | `foglio_catastale` | Odniesienie do katastru |

### Współrzędne

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Współrz. geograficzne | `coord_geografiche` | Szer./dł. geogr. (format: lat, lon) |
| Współrz. płaskie | `coord_piane` | UTM/Gauss-Boaga (format: x, y) |
| Wysokość | `quota` | Wysokość n.p.m. |
| Dokładność współrz. | `coordinate_precision` | Dokładność GPS w metrach |

**⚠️ WAŻNE**: Współrzędne służą do generowania map cieplnych (heatmap). Dla każdej UT musi być wypełnione co najmniej jedno z pól `coord_geografiche` i `coord_piane`.

---

## Pola opisowe

### Definicja UT

**Pole**: `comboBox_def_ut`
**Baza danych**: `def_ut`
**Tezaurus**: kod 12.7

Klasyfikacja typologiczna UT. Wartości są wczytywane z tezaurusa i automatycznie tłumaczone na bieżący język.

**Wartości standardowe:**
| Kod | Polski | Angielski |
|-------|----------|---------|
| scatter | Obszar rozrzutu materiału | Material scatter |
| site | Stanowisko archeologiczne | Archaeological site |
| anomaly | Anomalia terenu | Terrain anomaly |
| structure | Struktura widoczna na powierzchni | Outcropping structure |
| concentration | Koncentracja zabytków | Finds concentration |
| traces | Ślady działalności człowieka | Anthropic traces |
| findspot | Znalezisko luźne | Sporadic find |
| negative | Wynik negatywny | Negative result |

### Opis UT

**Pole**: `textEdit_descrizione`
**Baza danych**: `descrizione_ut`

Szczegółowy opis jednostki topograficznej.

**Zawartość:**
- Rozległość i kształt obszaru
- Gęstość materiału
- Cechy terenu
- Widoczność i warunki

### Interpretacja UT

**Pole**: `textEdit_interpretazione`
**Baza danych**: `interpretazione_ut`

Interpretacja funkcjonalna/historyczna.

---

## Pola prospekcji z tezaurusem

Poniższe pola korzystają z systemu tezaurusa, który zapewnia ustandaryzowaną terminologię przetłumaczoną na 7 języków (IT, EN, DE, ES, FR, AR, CA).

### Typ prospekcji (12.1)

**Pole**: `comboBox_survey_type`
**Baza danych**: `survey_type`

| Kod | Polski | Opis |
|-------|----------|-------------|
| intensive | Prospekcja intensywna | Systematyczna prospekcja intensywna |
| extensive | Prospekcja ekstensywna | Prospekcja próbkowa |
| targeted | Prospekcja ukierunkowana | Badanie wybranych obszarów |
| random | Próbkowanie losowe | Metodyka losowa |

### Pokrycie roślinnością (12.2)

**Pole**: `comboBox_vegetation_coverage`
**Baza danych**: `vegetation_coverage`

| Kod | Polski | Opis |
|-------|----------|-------------|
| none | Brak | Odsłonięta gleba |
| sparse | Rzadkie | Pokrycie < 25% |
| moderate | Umiarkowane | Pokrycie 25-50% |
| dense | Gęste | Pokrycie 50-75% |
| very_dense | Bardzo gęste | Pokrycie > 75% |

### Metoda GPS (12.3)

**Pole**: `comboBox_gps_method`
**Baza danych**: `gps_method`

| Kod | Polski | Opis |
|-------|----------|-------------|
| handheld | GPS ręczny | Przenośny odbiornik GPS |
| dgps | GPS różnicowy | DGPS ze stacją bazową |
| rtk | GPS RTK | Pomiar kinematyczny w czasie rzeczywistym |
| total_station | Tachimetr | Pomiar tachimetrem |

### Stan powierzchni (12.4)

**Pole**: `comboBox_surface_condition`
**Baza danych**: `surface_condition`

| Kod | Polski | Opis |
|-------|----------|-------------|
| ploughed | Zaorane | Pole niedawno zaorane |
| stubble | Ściernisko | Obecność ścierniska |
| pasture | Pastwisko | Pastwisko / łąka |
| woodland | Las | Obszar zalesiony |
| urban | Teren zabudowany | Obszar miejski / zabudowany |

### Dostępność (12.5)

**Pole**: `comboBox_accessibility`
**Baza danych**: `accessibility`

| Kod | Polski | Opis |
|-------|----------|-------------|
| easy | Łatwy dostęp | Brak ograniczeń |
| moderate_access | Umiarkowany dostęp | Pewne trudności |
| difficult | Trudny dostęp | Poważne problemy |
| restricted | Ograniczony dostęp | Tylko za zezwoleniem |

### Warunki pogodowe (12.6)

**Pole**: `comboBox_weather_conditions`
**Baza danych**: `weather_conditions`

| Kod | Polski | Opis |
|-------|----------|-------------|
| sunny | Słonecznie | Pogodnie |
| cloudy | Pochmurno | Zachmurzenie |
| rainy | Deszczowo | Deszcz podczas prospekcji |
| windy | Wietrznie | Silny wiatr |

---

## Dane środowiskowe

### Widoczność procentowa

**Pole**: `spinBox_visibility_percent`
**Baza danych**: `visibility_percent`

Procentowa widoczność powierzchni gruntu (0-100%). Wartość liczbowa ważna przy obliczaniu potencjału archeologicznego.

### Ukształtowanie terenu

**Pole**: `lineEdit_andamento_terreno_pendenza`
**Baza danych**: `andamento_terreno_pendenza`

Morfologia i nachylenie terenu.

### Użytkowanie gruntu

**Pole**: `lineEdit_utilizzo_suolo_vegetazione`
**Baza danych**: `utilizzo_suolo_vegetazione`

Sposób użytkowania gruntu w chwili prospekcji.

---

## Dane o materiale

### Wymiary UT

**Pole**: `lineEdit_dimensioni_ut`
**Baza danych**: `dimensioni_ut`

Powierzchnia w m².

### Zabytki na m²

**Pole**: `lineEdit_rep_per_mq`
**Baza danych**: `rep_per_mq`

Gęstość materiału na metr kwadratowy. Wartość kluczowa przy obliczaniu potencjału.

### Zabytki datujące

**Pole**: `lineEdit_rep_datanti`
**Baza danych**: `rep_datanti`

Opis materiału diagnostycznego.

---

## Chronologia

### Okres I

| Pole | Baza danych |
|-------|----------|
| Okres I | `periodo_I` |
| Datowanie I | `datazione_I` |
| Interpretacja I | `interpretazione_I` |

### Okres II

| Pole | Baza danych |
|-------|----------|
| Okres II | `periodo_II` |
| Datowanie II | `datazione_II` |
| Interpretacja II | `interpretazione_II` |

---

## Zakładka Analiza – potencjał i zagrożenie archeologiczne

Zakładka **Analiza** udostępnia zaawansowane narzędzia do automatycznego obliczania potencjału i zagrożenia archeologicznego.

### Potencjał archeologiczny

System oblicza wynik od 0 do 100 na podstawie kilku ważonych czynników:

| Czynnik | Waga | Opis | Sposób obliczania |
|---------|------|-------------|---------------------|
| Definicja UT | 30% | Rodzaj świadectwa archeologicznego | "site" = 100, "structure" = 90, "concentration" = 80, "scatter" = 60 itd. |
| Okres historyczny | 25% | Chronologia materiału | Okresy dawniejsze mają większą wagę (pradzieje = 90, okres rzymski = 85, średniowiecze = 70 itd.) |
| Gęstość zabytków | 20% | Materiał na m² | >10/m² = 100, 5-10 = 80, 2-5 = 60, <2 = 40 |
| Stan powierzchni | 15% | Widoczność i dostępność | "ploughed" = 90, "stubble" = 70, "pasture" = 50, "woodland" = 30 |
| Dokumentacja | 10% | Jakość dokumentacji | Zdjęcia = +20, bibliografia = +30, badania = +50 |

**Klasyfikacja wyniku:**

| Wynik | Poziom | Kolor | Znaczenie |
|-----------|---------|--------|-------------|
| 80-100 | Wysoki | 🟢 Zielony | Wysokie prawdopodobieństwo istotnych nawarstwień |
| 60-79 | Średnio-wysoki | 🟡 Żółto-zielony | Duże prawdopodobieństwo, zalecana weryfikacja |
| 40-59 | Średni | 🟠 Pomarańczowy | Umiarkowane prawdopodobieństwo |
| 20-39 | Niski | 🔴 Czerwony | Niskie prawdopodobieństwo |
| 0-19 | Nie do oceny | ⚫ Szary | Niewystarczające dane |

### Zagrożenie archeologiczne

Ocenia ryzyko oddziaływania na dziedzictwo lub jego utraty:

| Czynnik | Waga | Opis | Sposób obliczania |
|---------|------|-------------|---------------------|
| Dostępność | 25% | Łatwość dostępu do obszaru | "easy" = 80, "moderate" = 50, "difficult" = 30, "restricted" = 10 |
| Użytkowanie gruntu | 25% | Działalność rolnicza/budowlana | "urban" = 90, "ploughed" = 70, "pasture" = 40, "woodland" = 20 |
| Istniejące ograniczenia | 20% | Ochrona prawna | Brak ochrony = 80, ochrona krajobrazowa = 40, ochrona archeologiczna = 10 |
| Wcześniejsze badania | 15% | Stan wiedzy | Brak badań = 60, prospekcja = 40, wykopaliska = 20 |
| Potencjał | 15% | Odwrotnie proporcjonalny do potencjału | Wysoki potencjał = wysokie ryzyko utraty |

**Klasyfikacja zagrożenia:**

| Wynik | Poziom | Kolor | Zalecane działanie |
|-----------|---------|--------|---------------------|
| 75-100 | Wysoki | 🔴 Czerwony | Pilna interwencja, natychmiastowe środki ochrony |
| 50-74 | Średni | 🟠 Pomarańczowy | Aktywny monitoring, rozważ ochronę |
| 25-49 | Niski | 🟡 Żółty | Okresowy monitoring |
| 0-24 | Zerowy | 🟢 Zielony | Brak potrzeby natychmiastowej interwencji |

### Pola bazy danych dla analizy

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Wynik potencjału | `potential_score` | Obliczona wartość 0-100 |
| Wynik zagrożenia | `risk_score` | Obliczona wartość 0-100 |
| Czynniki potencjału | `potential_factors` | JSON ze szczegółami czynników |
| Czynniki zagrożenia | `risk_factors` | JSON ze szczegółami czynników |
| Data analizy | `analysis_date` | Znacznik czasu obliczenia |
| Metoda analizy | `analysis_method` | Użyty algorytm |

---

## Warstwy geometryczne UT

PyArchInit obsługuje trzy typy geometrii dla jednostek topograficznych:

### Tabele geometryczne

| Warstwa | Tabela | Typ geometrii | Zastosowanie |
|-------|---------|----------------|-----|
| UT punkty | `pyarchinit_ut_point` | Point | Lokalizacja punktowa |
| UT linie | `pyarchinit_ut_line` | LineString | Przebiegi, trasy |
| UT poligony | `pyarchinit_ut_polygon` | Polygon | Obszary rozrzutu |

### Tworzenie warstw UT

1. **Z przeglądarki QGIS:**
   - Otwórz bazę danych w przeglądarce (Browser)
   - Znajdź tabelę `pyarchinit_ut_point/line/polygon`
   - Przeciągnij ją na mapę

2. **Z menu PyArchInit:**
   - Menu **PyArchInit** > **GIS Tools** > **Load UT Layers**
   - Wybierz typ geometrii

### Powiązanie UT z geometrią

Każdy rekord geometryczny jest powiązany z kartą UT przez:

| Pole | Opis |
|-------|-------------|
| `progetto` | Nazwa projektu (musi się zgadzać) |
| `nr_ut` | Numer UT (musi się zgadzać) |

### Procedura tworzenia geometrii

1. **Włącz edycję** wybranej warstwy UT
2. **Narysuj** geometrię na mapie
3. **Wypełnij** atrybuty `progetto` i `nr_ut`
4. **Zapisz** warstwę
5. **Sprawdź** powiązanie z poziomu karty UT

---

## Generowanie map cieplnych (heatmap)

Moduł generowania map cieplnych pozwala zobrazować przestrzenny rozkład potencjału i zagrożenia archeologicznego.

### Wymagania minimalne

- **Co najmniej 2 UT** z poprawnymi współrzędnymi (`coord_geografiche` LUB `coord_piane`)
- **Obliczone wyniki** potencjału i/lub zagrożenia
- **Zdefiniowany układ współrzędnych (CRS)** w projekcie QGIS

### Metody interpolacji

| Metoda | Opis | Kiedy jej użyć |
|--------|-------------|---------------|
| **KDE** (Kernel Density) | Estymacja gęstości jądrem gaussowskim | Rozkład ciągły, wiele punktów |
| **IDW** (Inverse Distance) | Wagi odwrotne do odległości | Dane rozproszone, ważne wartości punktowe |
| **Grid** | Interpolacja na regularnej siatce | Analizy systematyczne |

### Parametry mapy cieplnej

| Parametr | Wartość domyślna | Opis |
|-----------|----------------|-------------|
| Cell Size | 50 m | Rozdzielczość siatki |
| Bandwidth (KDE) | Auto | Promień oddziaływania |
| Power (IDW) | 2 | Wykładnik ważenia |

### Procedura generowania

1. **Z karty UT:**
   - Przejdź do zakładki **Analiza**
   - Sprawdź, czy wyniki są obliczone
   - Kliknij **Generuj mapę cieplną**

2. **Wybór parametrów:**
   - Typ: potencjał lub zagrożenie
   - Metoda: KDE, IDW lub Grid
   - Rozmiar komórki: zwykle 25-100 m

3. **Wynik:**
   - Warstwa rastrowa dodana do QGIS
   - Zapisana w `pyarchinit_Raster_folder`
   - Symbolizacja stosowana automatycznie

### Mapa cieplna z maską poligonową (GNA)

Aby wygenerować mapę cieplną **wewnątrz obszaru projektu** (np. granicy obszaru badań):

1. **Przygotuj poligon** obszaru projektu
2. **Użyj GNA Export** (zob. następny rozdział)
3. System automatycznie **przycina** mapę cieplną do poligonu

---

## Eksport GNA – Geoportale Nazionale per l'Archeologia

### Czym jest GNA?

**Geoportale Nazionale per l'Archeologia** (GNA) to system informacyjny włoskiego Ministerstwa Kultury służący do zarządzania przestrzennymi danymi archeologicznymi. PyArchInit obsługuje eksport do standardowego formatu GeoPackage GNA.

### Struktura GeoPackage GNA

| Warstwa | Typ | Opis |
|-------|------|-------------|
| **MOPR** | Polygon | Obszar / granica projektu |
| **MOSI** | Point/Polygon | Stanowiska archeologiczne (UT) |
| **VRP** | MultiPolygon | Mapa potencjału archeologicznego |
| **VRD** | MultiPolygon | Mapa zagrożenia archeologicznego |

### Mapowanie pól UT → MOSI GNA

| Pole GNA | Pole UT PyArchInit | Uwagi |
|-----------|---------------------|------|
| ID | `{progetto}_{nr_ut}` | Identyfikator złożony |
| AMA | `def_ut` | Słownik kontrolowany GNA |
| OGD | `interpretazione_ut` | Definicja obiektu |
| OGT | `geometria` | Typ geometrii |
| DES | `descrizione_ut` | Opis (maks. 10000 znaków) |
| OGM | `metodo_rilievo_e_ricognizione` | Sposób rozpoznania |
| DTSI | `periodo_I` → data | Data początkowa (ujemna dla p.n.e.) |
| DTSF | `periodo_II` → data | Data końcowa |
| PRVN | `nazione` | Państwo |
| PVCR | `regione` | Region |
| PVCP | `provincia` | Prowincja |
| PVCC | `comune` | Gmina |
| LCDQ | `quota` | Wysokość n.p.m. |

### Klasyfikacja VRP (potencjał)

| Zakres | Kod GNA | Etykieta | Kolor |
|-------|------------|-----------|--------|
| 0-20 | NV | Nie do oceny | Szary |
| 20-40 | NU | Zerowy | Zielony |
| 40-60 | BA | Niski | Żółty |
| 60-80 | ME | Średni | Pomarańczowy |
| 80-100 | AL | Wysoki | Czerwony |

### Klasyfikacja VRD (zagrożenie)

| Zakres | Kod GNA | Etykieta | Kolor |
|-------|------------|-----------|--------|
| 0-25 | NU | Zerowy | Zielony |
| 25-50 | BA | Niski | Żółty |
| 50-75 | ME | Średni | Pomarańczowy |
| 75-100 | AL | Wysoki | Czerwony |

### Procedura eksportu GNA

1. **Przygotowanie danych:**
   - Sprawdź, czy wszystkie UT mają współrzędne
   - Oblicz wyniki potencjału/zagrożenia
   - Przygotuj poligon obszaru projektu (MOPR)

2. **Uruchomienie eksportu:**
   - W karcie UT kliknij **GNA Export**
   - Albo menu **PyArchInit** > **GNA** > **Export**

3. **Konfiguracja:**
   ```
   Projekt: [wybierz projekt]
   Obszar projektu: [wybierz warstwę poligonową MOPR]
   Wynik: [ścieżka do pliku .gpkg]

   ☑ Eksportuj MOSI (stanowiska)
   ☑ Generuj VRP (potencjał)
   ☑ Generuj VRD (zagrożenie)

   Metoda mapy cieplnej: KDE
   Cell size: 50 m
   ```

4. **Wykonanie:**
   - Kliknij **Eksportuj**
   - Poczekaj na wygenerowanie (może to potrwać kilka minut)
   - GeoPackage zostanie zapisany we wskazanej ścieżce

5. **Sprawdzenie wyniku:**
   - Otwórz GeoPackage w QGIS
   - Sprawdź warstwy MOPR, MOSI, VRP, VRD
   - Upewnij się, że geometrie VRP/VRD są przycięte do MOPR

### Walidacja GNA

Aby zwalidować wynik względem specyfikacji GNA:

1. Wczytaj GeoPackage do **oficjalnego szablonu GNA**
2. Sprawdź, czy warstwy są rozpoznawane
3. Skontroluj słowniki kontrolowane
4. Sprawdź relacje geometryczne (MOSI wewnątrz MOPR)

---

## Eksport PDF

### Pojedyncza karta UT

Eksportuje pełną kartę UT do profesjonalnego dokumentu PDF.

**Zawartość:**
- Nagłówek z projektem i numerem UT
- Sekcja Identyfikacja
- Sekcja Lokalizacja
- Sekcja Teren
- Sekcja Dane prospekcji
- Sekcja Chronologia
- Sekcja Analiza (potencjał/zagrożenie z kolorowymi paskami)
- Sekcja Dokumentacja

**Procedura:**
1. Wybierz rekord UT
2. Kliknij przycisk **PDF** na pasku narzędzi
3. PDF zostanie zapisany w `pyarchinit_PDF_folder`

### Lista UT (PDF List)

Eksportuje tabelaryczną listę wszystkich UT w układzie poziomym.

**Kolumny:**
- UT, Projekt, Definicja, Interpretacja
- Gmina, Współrzędne, Okres I, Okres II
- Zab./m², Widoczność, Potencjał, Zagrożenie

**Procedura:**
1. Wczytaj UT do eksportu (wyszukiwanie lub „pokaż wszystko”)
2. Kliknij przycisk **PDF List** na pasku narzędzi
3. PDF zostanie zapisany jako `Elenco_UT.pdf`

### Raport analizy UT

Generuje szczegółowy raport z analizy potencjału/zagrożenia.

**Zawartość:**
1. Dane identyfikacyjne UT
2. Sekcja Potencjał archeologiczny
   - Wynik ze wskaźnikiem graficznym
   - Opisowy tekst narracyjny
   - Tabela czynników z ich udziałem
3. Sekcja Zagrożenie archeologiczne
   - Wynik ze wskaźnikiem graficznym
   - Tekst narracyjny z zaleceniami
   - Tabela czynników z ich udziałem
4. Sekcja Metodyka

---

## Pełna procedura pracy

### Etap 1: Przygotowanie projektu

1. **Utwórz nowy projekt** w PyArchInit lub użyj istniejącego
2. **Wyznacz obszar badań** (poligon MOPR)
3. **Skonfiguruj CRS** projektu QGIS

### Etap 2: Rejestracja UT w terenie

1. **Otwórz kartę UT**
2. **Nowy rekord** (kliknij „New Record”)
3. **Wypełnij dane identyfikacyjne:**
   ```
   Projekt: Survey Valle del Tevere 2024
   Nr UT: 25
   ```

4. **Wypełnij lokalizację:**
   ```
   Region: Lazio
   Prowincja: Roma
   Gmina: Fiano Romano
   Miejscowość: Colle Alto
   Współrz. geograficzne: 42.1234, 12.5678
   Wysokość: 125 m
   Dokładność GPS: 3 m
   ```

5. **Wypełnij opis** (korzystając z tezaurusa):
   ```
   Definicja: Koncentracja zabytków
   Opis: Obszar eliptyczny ok. 50x30 m
   z koncentracją fragmentów ceramiki
   i materiałów budowlanych na stoku wzgórza...
   ```

6. **Wypełnij dane prospekcji** (korzystając z tezaurusa):
   ```
   Typ prospekcji: Prospekcja intensywna
   Pokrycie roślinnością: Rzadkie
   Metoda GPS: GPS różnicowy
   Stan powierzchni: Zaorane
   Dostępność: Łatwy dostęp
   Warunki pogodowe: Słonecznie
   Widoczność: 80%
   Data: 15/04/2024
   Kierownik: Team A
   ```

7. **Wypełnij materiał i chronologię:**
   ```
   Wymiary: 1500 m²
   Zab./m²: 5-8
   Zabytki datujące: Ceramika pospolita,
   terra sigillata italska, materiały budowlane

   Okres I: Okres rzymski
   Datowanie I: I-II w. n.e.
   Interpretacja I: Villa rustica
   ```

8. **Zapisz** (kliknij „Save”)

### Etap 3: Tworzenie geometrii

1. **Wczytaj warstwę** `pyarchinit_ut_polygon`
2. **Włącz edycję**
3. **Narysuj** granicę UT na mapie
4. **Wypełnij atrybuty**: progetto, nr_ut
5. **Zapisz** warstwę

### Etap 4: Analiza

1. **Otwórz zakładkę Analiza** w karcie UT
2. **Sprawdź** automatycznie obliczone wyniki
3. **Wygeneruj mapę cieplną**, jeśli to potrzebne
4. **Wyeksportuj raport PDF** z analizy

### Etap 5: Eksport GNA (jeśli jest wymagany)

1. **Sprawdź kompletność danych** wszystkich UT
2. **Przygotuj poligon MOPR** obszaru projektu
3. **Wykonaj GNA Export**
4. **Zwaliduj wynik** względem specyfikacji GNA

---

## Wskazówki i triki

### Usprawnienie pracy

1. **Uzupełnij tezaurusy** przed rozpoczęciem prospekcji
2. **Korzystaj z szablonów projektu** ze wstępnie ustawionymi wspólnymi danymi
3. **Przenoś współrzędne** z GPS do pola `coord_geografiche`
4. **Często zapisuj** podczas wypełniania

### Poprawa jakości danych

1. **Wypełniaj WSZYSTKIE istotne pola** dla każdej UT
2. **Zawsze używaj tezaurusów** zamiast wolnego tekstu
3. **Sprawdzaj współrzędne** na mapie przed zapisaniem
4. **Dokumentuj fotograficznie** każdą UT

### Optymalizacja map cieplnych

1. **Odpowiedni rozmiar komórki**: 25-50 m dla małych obszarów, 100-200 m dla rozległych
2. **Metoda KDE** dla rozkładów ciągłych i jednorodnych
3. **Metoda IDW**, gdy wartości punktowe mają kluczowe znaczenie
4. **Zawsze sprawdzaj**, czy współrzędne są poprawne, zanim zaczniesz generować

### Sprawny eksport GNA

1. **Przygotuj poligon MOPR** z wyprzedzeniem jako osobną warstwę
2. **Sprawdź, czy wszystkie UT** mają poprawne współrzędne
3. **Oblicz wyniki** przed eksportem
4. **Nadawaj plikom GeoPackage** opisowe nazwy

### Praca wielu użytkowników

1. **Ustalcie wspólne zasady** numeracji UT
2. **Używaj bazy danych PostgreSQL**, aby umożliwić jednoczesny dostęp
3. **Okresowo synchronizuj** dane
4. **Dokumentuj zmiany** w polach uwag

---

## Rozwiązywanie problemów

### Problem: puste listy rozwijane tezaurusa

**Objawy:** listy rozwijane survey_type, vegetation itd. są puste.

**Przyczyny:**
- Brak haseł tezaurusa w bazie danych
- Błędny kod języka
- Nieaktualna tabela tezaurusa

**Rozwiązania:**
1. Menu **PyArchInit** > **Database** > **Aktualizuj bazę danych**
2. Sprawdź tabelę `pyarchinit_thesaurus_sigle` pod kątem haseł `ut_table`
3. Sprawdź ustawienia języka
4. W razie potrzeby zaimportuj ponownie tezaurusy z szablonu

### Problem: niepoprawne współrzędne

**Objawy:** błąd przy zapisie lub współrzędne wyświetlane w złym miejscu.

**Przyczyny:**
- Błędny format (przecinek zamiast kropki dziesiętnej)
- Niezgodny układ odniesienia
- Zamieniona kolejność lat/lon

**Rozwiązania:**
1. Poprawny format `coord_geografiche`: `42.1234, 12.5678` (lat, lon)
2. Poprawny format `coord_piane`: `1234567.89, 4567890.12` (x, y)
3. Zawsze używaj kropki jako separatora dziesiętnego
4. Sprawdź CRS projektu QGIS

### Problem: UT niewidoczna na mapie

**Objawy:** po zapisaniu UT nie pojawia się na mapie.

**Przyczyny:**
- Geometria nie została utworzona w warstwie
- Atrybuty `progetto`/`nr_ut` się nie zgadzają
- Warstwa nie jest wczytana lub jest ukryta
- Różny CRS warstwy i projektu

**Rozwiązania:**
1. Sprawdź, czy istnieje warstwa `pyarchinit_ut_point/polygon`
2. Sprawdź, czy atrybuty są poprawnie wypełnione
3. Włącz widoczność warstwy w panelu Warstwy
4. Użyj „Zoom to Layer”, aby sprawdzić zasięg

### Problem: mapa cieplna nie została wygenerowana

**Objawy:** błąd „Potrzebne są co najmniej 2 punkty z poprawnymi współrzędnymi”.

**Przyczyny:**
- Mniej niż 2 UT ze współrzędnymi
- Współrzędne w błędnym formacie
- Puste pola współrzędnych

**Rozwiązania:**
1. Sprawdź, czy co najmniej 2 UT mają wypełnione `coord_geografiche` LUB `coord_piane`
2. Sprawdź format współrzędnych (kropka dziesiętna, poprawna kolejność)
3. Przelicz wyniki przed wygenerowaniem mapy cieplnej
4. Sprawdź, czy pola nie zawierają znaków specjalnych

### Problem: wynik potencjału/zagrożenia nie został obliczony

**Objawy:** pola potenziale_score i risk_score są puste lub mają wartość zero.

**Przyczyny:**
- Niewypełnione pola obowiązkowe
- Nierozpoznane wartości tezaurusa
- Błąd obliczeń

**Rozwiązania:**
1. Wypełnij co najmniej: `def_ut`, `periodo_I`, `visibility_percent`
2. Używaj wartości z tezaurusa (nie wolnego tekstu)
3. Zapisz rekord i otwórz go ponownie
4. Sprawdź w logach QGIS ewentualne błędy

### Problem: eksport GNA nie powiódł się

**Objawy:** GeoPackage nie zostaje utworzony lub jest niekompletny.

**Przyczyny:**
- Moduł GNA niedostępny
- Niekompletne dane UT
- Niepoprawny poligon MOPR
- Brak uprawnień do zapisu

**Rozwiązania:**
1. Sprawdź, czy moduł `modules/gna` jest zainstalowany
2. Sprawdź, czy wszystkie UT mają poprawne współrzędne
3. Sprawdź, czy poligon MOPR jest poprawny (bez samoprzecięć)
4. Sprawdź uprawnienia do folderu wyjściowego
5. Sprawdź, czy jest wystarczająco dużo miejsca na dysku

### Problem: eksport PDF z brakującymi polami

**Objawy:** wygenerowany PDF nie pokazuje niektórych pól lub pokazuje błędne wartości.

**Przyczyny:**
- Nieaktualne pola bazy danych
- Przestarzała wersja schematu bazy danych
- Dane niezapisane przed eksportem

**Rozwiązania:**
1. Zapisz rekord przed eksportem
2. W razie potrzeby zaktualizuj bazę danych
3. Sprawdź, czy nowe pola (v4.9.67+) istnieją w tabeli

### Problem: błąd Qt6/QGIS 4.x

**Objawy:** wtyczka nie wczytuje się w QGIS 4.x i zgłasza błąd `AllDockWidgetFeatures`.

**Przyczyny:**
- Niezgodność Qt5/Qt6
- Nieaktualny plik UI

**Rozwiązania:**
1. Zaktualizuj PyArchInit do najnowszej wersji
2. Plik `UT_ui.ui` musi używać jawnych flag zamiast `AllDockWidgetFeatures`

---

## Odnośniki

### Baza danych

- **Tabela**: `ut_table`
- **Klasa mappera**: `UT`
- **ID**: `id_ut`

### Tabele geometryczne

- **Punkty**: `pyarchinit_ut_point`
- **Linie**: `pyarchinit_ut_line`
- **Poligony**: `pyarchinit_ut_polygon`

### Pliki źródłowe

| Plik | Opis |
|------|-------------|
| `gui/ui/UT_ui.ui` | Interfejs użytkownika Qt |
| `tabs/UT.py` | Główny kontroler |
| `modules/utility/pyarchinit_exp_UTsheet_pdf.py` | Eksport kart do PDF |
| `modules/utility/pyarchinit_exp_UT_analysis_pdf.py` | Eksport analizy do PDF |
| `modules/analysis/ut_potential.py` | Obliczanie potencjału |
| `modules/analysis/ut_risk.py` | Obliczanie zagrożenia |
| `modules/analysis/ut_heatmap_generator.py` | Generowanie map cieplnych |
| `modules/gna/gna_exporter.py` | Eksport GNA |
| `modules/gna/gna_vocabulary_mapper.py` | Mapowanie słowników GNA |

### Kody tezaurusa UT

| Kod | Pole | Opis |
|--------|-------|-------------|
| 12.1 | survey_type | Typ prospekcji |
| 12.2 | vegetation_coverage | Pokrycie roślinnością |
| 12.3 | gps_method | Metoda GPS |
| 12.4 | surface_condition | Stan powierzchni |
| 12.5 | accessibility | Dostępność |
| 12.6 | weather_conditions | Warunki pogodowe |
| 12.7 | def_ut | Definicja UT |

---

## Samouczki wideo

### Dokumentowanie prospekcji
**Czas trwania**: 15-18 minut
- Rejestracja UT
- Dane prospekcji z tezaurusem
- Geolokalizacja

### Analiza potencjału i zagrożenia
**Czas trwania**: 10-12 minut
- Automatyczne obliczanie wyników
- Interpretacja wyników
- Generowanie map cieplnych

### Eksport GNA
**Czas trwania**: 12-15 minut
- Przygotowanie danych
- Konfiguracja eksportu
- Walidacja wyniku

### Eksport raportów PDF
**Czas trwania**: 8-10 minut
- Standardowa karta UT
- Lista UT
- Raport analizy z mapami

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit v4.9.68 – System zarządzania danymi archeologicznymi*
