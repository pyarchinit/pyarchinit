# Samouczek 16: Karta Pottery (ceramika – opracowanie specjalistyczne)

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Otwieranie karty](#otwieranie-karty)
3. [Interfejs użytkownika](#interfejs-użytkownika)
4. [Główne pola](#główne-pola)
5. [Zakładki karty](#zakładki-karty)
6. [Pottery Tools](#pottery-tools)
7. [Wyszukiwanie według podobieństwa wizualnego](#wyszukiwanie-według-podobieństwa-wizualnego)
8. [Kwantyfikacje](#kwantyfikacje)
9. [Zarządzanie mediami](#zarządzanie-mediami)
10. [Eksport i raporty](#eksport-i-raporty)
11. [Przepływ pracy](#przepływ-pracy)
12. [Dobre praktyki](#dobre-praktyki)
13. [Rozwiązywanie problemów](#rozwiązywanie-problemów)

---

## Wprowadzenie

**Karta Pottery** to wyspecjalizowane narzędzie do szczegółowego katalogowania ceramiki archeologicznej. W odróżnieniu od karty inwentarza zabytków (bardziej ogólnej) ta karta jest zaprojektowana specjalnie do pogłębionej analizy ceramologicznej, z polami przeznaczonymi na masę ceramiczną (fabric), grupę technologiczną (ware), zdobienia i wymiary charakterystyczne dla naczyń.

### Różnice w stosunku do karty inwentarza zabytków

| Aspekt | Inwentarz zabytków | Pottery |
|---------|---------------------|---------|
| **Cel** | Wszystkie rodzaje zabytków | Tylko ceramika |
| **Szczegółowość** | Ogólna | Specjalistyczna |
| **Pola masy (fabric)** | Masa ceramiczna (ogólnie) | Szczegółowy fabric |
| **Zdobienia** | Jedno pole | Osobno wewnętrzne/zewnętrzne |
| **Wymiary** | Ogólne | Charakterystyczne dla naczyń |
| **Narzędzia AI** | SketchGPT | PotteryInk, YOLO, Similarity Search |

### Funkcje zaawansowane

Karta Pottery zawiera nowoczesne funkcje AI:
- **PotteryInk**: automatyczne generowanie rysunków archeologicznych ze zdjęć
- **YOLO Detection**: automatyczne rozpoznawanie form ceramicznych
- **Visual Similarity Search**: wyszukiwanie podobnej ceramiki za pomocą wizualnych embeddingów
- **Layout Generator**: automatyczne generowanie tablic z ceramiką

![Panoramica Scheda Pottery](images/16_scheda_pottery/01_panoramica.png)
*Rycina 1: Ogólny widok karty Pottery*

---

## Otwieranie karty

### Z menu

1. Otwórz QGIS z aktywną wtyczką PyArchInit
2. Menu **PyArchInit** → **Archaeological record management** → **Artefact** → **Pottery**

![Menu Pottery](images/16_scheda_pottery/02_menu_accesso.png)
*Rycina 2: Otwieranie karty z menu*

### Z paska narzędzi

1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Pottery** (ikona naczynia/amfory ceramicznej)

![Toolbar Pottery](images/16_scheda_pottery/03_toolbar_accesso.png)
*Rycina 3: Ikona na pasku narzędzi*

---

## Interfejs użytkownika

Interfejs jest zorganizowany tak, aby sprawnie prowadzić opracowanie ceramologiczne:

![Interfaccia Completa](images/16_scheda_pottery/04_interfaccia_completa.png)
*Rycina 4: Pełny układ interfejsu*

### Główne obszary

| Obszar | Opis |
|------|-------------|
| **1. Nagłówek** | Pasek narzędzi DBMS, wskaźniki stanu, filtry |
| **2. Identyfikacja** | Stanowisko, Obszar, JS, ID Number, Box, Bag |
| **3. Klasyfikacja** | Form, Ware, Fabric, Material |
| **4. Zakładki szczegółów** | Description, Technical Data, Supplements |
| **5. Panel mediów** | Przeglądarka obrazów, podgląd |

### Dostępne zakładki

| Zakładka | Zawartość |
|-----|-----------|
| **Description data** | Opis, zdobienia, uwagi |
| **Technical Data** | Wymiary, obróbka powierzchni, Munsell |
| **Supplements** | Bibliografia, statystyki |

---

## Główne pola

### Pola identyfikacyjne

#### ID Number
- **Typ**: Integer
- **Obowiązkowe**: Tak
- **Opis**: Unikalny numer identyfikacyjny fragmentu ceramiki
- **Ograniczenie**: Unikalny w obrębie stanowiska

#### Stanowisko
- **Typ**: ComboBox
- **Obowiązkowe**: Tak
- **Opis**: Stanowisko archeologiczne, z którego pochodzi fragment

#### Obszar
- **Typ**: edytowalny ComboBox
- **Opis**: Obszar wykopaliskowy

#### JS (jednostka stratygraficzna)
- **Typ**: Integer
- **Opis**: Numer JS, w której znaleziono fragment

#### Sector
- **Typ**: Text
- **Opis**: Konkretny sektor znalezienia

![Campi Identificativi](images/16_scheda_pottery/05_campi_identificativi.png)
*Rycina 5: Pola identyfikacyjne*

### Pola magazynowe

#### Box
- **Typ**: Integer
- **Opis**: Numer skrzynki magazynowej

#### Bag
- **Typ**: Integer
- **Opis**: Numer worka

#### Year (rok)
- **Typ**: Integer
- **Opis**: Rok znalezienia/opracowania karty

### Pola klasyfikacji ceramiki

#### Form (forma)
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Zalecane
- **Typowe wartości**: Bowl, Jar, Jug, Plate, Cup, Amphora, Lid itd.
- **Opis**: Ogólna forma naczynia

![Campo Form](images/16_scheda_pottery/06_campo_form.png)
*Rycina 6: Wybór formy*

#### Specific Form (forma szczegółowa)
- **Typ**: edytowalny ComboBox
- **Opis**: Szczegółowa typologia (np. Hayes 50, Dressel 1)

#### Specific Shape
- **Typ**: Text
- **Opis**: Szczegółowy wariant morfologiczny

#### Ware
- **Typ**: edytowalny ComboBox
- **Opis**: Klasa ceramiki (grupa technologiczna)
- **Przykłady**:
  - African Red Slip
  - Italian Sigillata
  - Thin Walled Ware
  - Coarse Ware
  - Amphora
  - Cooking Ware

![Campo Ware](images/16_scheda_pottery/07_campo_ware.png)
*Rycina 7: Wybór ware*

#### Material
- **Typ**: edytowalny ComboBox
- **Opis**: Materiał podstawowy
- **Wartości**: Ceramic, Terracotta, Porcelain itd.

#### Fabric
- **Typ**: edytowalny ComboBox
- **Opis**: Rodzaj masy ceramicznej
- **Cechy, które warto uwzględnić**:
  - Barwa masy
  - Granulacja domieszek
  - Twardość
  - Porowatość

![Campo Fabric](images/16_scheda_pottery/08_campo_fabric.png)
*Rycina 8: Wybór fabric*

### Pola stanu zachowania

#### Percent
- **Typ**: edytowalny ComboBox
- **Opis**: Zachowany procent naczynia
- **Typowe wartości**: <10%, 10-25%, 25-50%, 50-75%, >75%, Complete

#### QTY (Quantity)
- **Typ**: Integer
- **Opis**: Liczba fragmentów

### Pola dokumentacji

#### Photo
- **Typ**: Text
- **Opis**: Odniesienie do zdjęcia

#### Drawing
- **Typ**: Text
- **Opis**: Odniesienie do rysunku

---

## Zakładki karty

### Zakładka 1: Description Data

Główna zakładka do opisu fragmentu.

![Tab Description](images/16_scheda_pottery/09_tab_description.png)
*Rycina 9: Zakładka Description Data*

#### Zdobienia

| Pole | Opis |
|-------|-------------|
| **External Decoration** | Rodzaj zdobienia zewnętrznego |
| **Internal Decoration** | Rodzaj zdobienia wewnętrznego |
| **Description External Deco** | Szczegółowy opis zdobienia zewnętrznego |
| **Description Internal Deco** | Szczegółowy opis zdobienia wewnętrznego |
| **Decoration Type** | Typ zdobienia (Painted, Incised, Applique itd.) |
| **Decoration Motif** | Motyw zdobniczy (Geometric, Vegetal, Figurative) |
| **Decoration Position** | Położenie zdobienia (Rim, Body, Base, Handle) |

#### Wheel Made
- **Typ**: ComboBox
- **Wartości**: Yes, No, Unknown
- **Opis**: Wskazuje, czy naczynie wykonano na kole garncarskim

#### Note
- **Typ**: wielowierszowy TextEdit
- **Opis**: Dodatkowe uwagi i obserwacje

#### Przeglądarka mediów
Obszar do wyświetlania powiązanych obrazów:
- Przeciągnij i upuść, aby powiązać obrazy, filmy, modele 3D (także GLB i GLTF) i dokumenty (PDF, Word, Excel, CSV, TXT…)
- Dwukrotne kliknięcie otwiera pełną przeglądarkę
- Przyciski do zarządzania tagami

### Zakładka 2: Technical Data

Dane techniczne i pomiary.

![Tab Technical](images/16_scheda_pottery/10_tab_technical.png)
*Rycina 10: Zakładka Technical Data*

#### Munsell Color
- **Typ**: edytowalny ComboBox
- **Opis**: Kod barwy masy według Munsella
- **Format**: np. „10YR 7/4”, „5YR 6/6”
- **Uwagi**: Korzystaj z Munsell Soil Color Chart

![Campo Munsell](images/16_scheda_pottery/11_campo_munsell.png)
*Rycina 11: Wybór barwy Munsella*

#### Surface Treatment
- **Typ**: edytowalny ComboBox
- **Opis**: Obróbka powierzchni
- **Typowe wartości**:
  - Slip (angoba)
  - Burnished (wyświecana)
  - Glazed (szkliwiona)
  - Painted (malowana)
  - Plain (bez obróbki)

#### Wymiary (w cm)

| Pole | Opis |
|-------|-------------|
| **Diameter Max** | Maksymalna średnica naczynia |
| **Diameter Rim** | Średnica wylewu |
| **Diameter Bottom** | Średnica dna |
| **Total Height** | Wysokość całkowita (jeśli da się ją zrekonstruować) |
| **Preserved Height** | Wysokość zachowana |

![Campi Misure](images/16_scheda_pottery/12_campi_misure.png)
*Rycina 12: Pola wymiarów*

#### Datowanie
- **Typ**: edytowalny ComboBox
- **Opis**: Ramy chronologiczne
- **Format**: tekstowy (np. „I-II w. n.e.”)

### Zakładka 3: Supplements

Zakładka z podsekcjami na dane uzupełniające.

![Tab Supplements](images/16_scheda_pottery/13_tab_supplements.png)
*Rycina 13: Zakładka Supplements*

#### Podzakładka: Bibliography
Zarządzanie odniesieniami bibliograficznymi do analogii typologicznych.

| Kolumna | Opis |
|---------|-------------|
| Author | Autor/autorzy |
| Year | Rok publikacji |
| Title | Tytuł skrócony |
| Page | Strona |
| Figure | Rycina/tablica |

#### Podzakładka: Statistic
Dostęp do funkcji kwantyfikacji i wykresów statystycznych.

---

## Pottery Tools

Karta Pottery zawiera rozbudowany zestaw narzędzi AI do przetwarzania obrazów ceramiki.

### Dostęp do Pottery Tools

1. Menu **PyArchInit** → **Archaeological record management** → **Artefact** → **Pottery Tools**

Albo za pomocą przeznaczonego do tego przycisku w karcie Pottery.

![Pottery Tools](images/16_scheda_pottery/14_pottery_tools.png)
*Rycina 14: Interfejs Pottery Tools*

### PotteryInk - generowanie rysunków

Automatycznie przekształca zdjęcia ceramiki w stylizowane rysunki archeologiczne.

![PotteryInk](images/16_scheda_pottery/15_potteryink.png)
*Rycina 15: PotteryInk w działaniu*

#### Użycie

1. Wybierz zdjęcie ceramiki
2. Kliknij „Generate Drawing”
3. System przetwarza obraz za pomocą AI
4. Rysunek zostaje wygenerowany w stylu archeologicznym

#### Wymagania
- Dedykowane środowisko wirtualne (tworzone automatycznie)
- Wstępnie wytrenowane modele AI
- Zalecany procesor graficzny (GPU) dla optymalnej wydajności

### YOLO Pottery Detection

Automatyczne rozpoznawanie form ceramicznych na obrazach.

![YOLO Detection](images/16_scheda_pottery/16_yolo_detection.png)
*Rycina 16: YOLO Detection*

#### Funkcje

- Automatycznie identyfikuje formę naczynia
- Podpowiada klasyfikację
- Wykrywa części naczynia (wylew, brzusiec, dno, ucho)

### Layout Generator

Automatycznie generuje tablice z ceramiką do publikacji.

![Layout Generator](images/16_scheda_pottery/17_layout_generator.png)
*Rycina 17: Layout Generator*

#### Wynik

- Tablice w standardowym formacie archeologicznym
- Automatyczna skala metryczna
- Zoptymalizowany układ
- Eksport do PDF lub obrazu

### PDF Extractor

Wyodrębnia obrazy ceramiki z publikacji PDF do porównań.

---

## Wyszukiwanie według podobieństwa wizualnego

Zaawansowana funkcja do znajdowania w bazie danych ceramiki podobnej wizualnie.

### Jak to działa

System używa **embeddingów wizualnych** generowanych przez modele głębokiego uczenia, aby przedstawić każdy obraz ceramiki jako wektor liczbowy. Wyszukiwanie znajduje ceramikę o najbardziej podobnych wektorach.

![Similarity Search](images/16_scheda_pottery/18_similarity_search.png)
*Rycina 18: Wyszukiwanie według podobieństwa wizualnego*

### Użycie

1. Wybierz obraz referencyjny
2. Kliknij „Find Similar”
3. System przeszukuje bazę danych
4. Wyświetlana jest najbardziej podobna ceramika, uporządkowana według podobieństwa

### Dostępne modele

- **ResNet50**: dobry kompromis szybkość/dokładność
- **EfficientNet**: optymalna wydajność
- **CLIP**: wyszukiwanie multimodalne (tekst + obraz)

### Aktualizacja embeddingów

Embeddingi są generowane automatycznie po dodaniu nowych obrazów. Aktualizację możesz wymusić z menu Pottery Tools.

---

## Kwantyfikacje

### Dostęp

1. Kliknij przycisk **Quant** na pasku narzędzi
2. Wybierz parametr kwantyfikacji
3. Wyświetl wykres

![Pannello Quantificazioni](images/16_scheda_pottery/19_pannello_quant.png)
*Rycina 19: Panel kwantyfikacji*

### Dostępne parametry

| Parametr | Opis |
|-----------|-------------|
| **Fabric** | Rozkład według rodzaju masy |
| **US** | Rozkład według jednostki stratygraficznej |
| **Area** | Rozkład według obszaru wykopaliskowego |
| **Material** | Rozkład według materiału |
| **Percent** | Rozkład według zachowanego procentu |
| **Shape/Form** | Rozkład według formy |
| **Specific form** | Rozkład według formy szczegółowej |
| **Ware** | Rozkład według klasy ceramiki |
| **Munsell color** | Rozkład według barwy |
| **Surface treatment** | Rozkład według obróbki powierzchni |
| **External decoration** | Rozkład według zdobienia zewnętrznego |
| **Internal decoration** | Rozkład według zdobienia wewnętrznego |
| **Wheel made** | Rozkład: koło garncarskie tak/nie |

### Eksport kwantyfikacji

Dane są eksportowane do:
- Pliku CSV w `pyarchinit_Quantificazioni_folder`
- Wykresu wyświetlanego na ekranie

---

## Zarządzanie mediami

### Powiązywanie obrazów

![Gestione Media](images/16_scheda_pottery/20_gestione_media.png)
*Rycina 20: Zarządzanie mediami*

#### Sposoby

1. **Przeciągnij i upuść**: przeciągnij obrazy na listę
2. **Przycisk All Images**: wczytuje wszystkie powiązane obrazy
3. **Search Images**: wyszukuje konkretne obrazy

### Odtwarzacz wideo

Dla ceramiki z dokumentacją wideo dostępny jest wbudowany odtwarzacz.

### Integracja z Cloudinary

Obsługa zdalnych obrazów w Cloudinary:
- Automatyczne wczytywanie miniatur
- Lokalna pamięć podręczna dla wydajności
- Synchronizacja z chmurą

---

## Eksport i raporty

### Eksport karty do PDF

![Export PDF](images/16_scheda_pottery/21_export_pdf.png)
*Rycina 21: Eksport PDF*

Generuje pełną kartę PDF zawierającą:
- Dane identyfikacyjne
- Klasyfikację
- Wymiary
- Powiązane obrazy
- Uwagi

### Eksport listy

Generuje wykaz PDF wszystkich wyświetlanych rekordów.

### Eksport danych

Przycisk eksportu w formie tabelarycznej (CSV/Excel).

---

## Przepływ pracy

### Opracowanie nowego fragmentu ceramiki

#### Krok 1: Otwarcie i nowy rekord
1. Otwórz kartę Pottery
2. Kliknij **New record**

![Workflow Step 1](images/16_scheda_pottery/22_workflow_step1.png)
*Rycina 22: Nowy rekord*

#### Krok 2: Dane identyfikacyjne
1. Sprawdź/wybierz **Stanowisko**
2. Wpisz **ID Number** (kolejny)
3. Wpisz **Obszar**, **JS**, **Sector**
4. Wpisz **Box** i **Bag**

![Workflow Step 2](images/16_scheda_pottery/23_workflow_step2.png)
*Rycina 23: Dane identyfikacyjne*

#### Krok 3: Klasyfikacja
1. Wybierz **Form** (Bowl, Jar itd.)
2. Wybierz **Ware** (klasa ceramiki)
3. Wybierz **Fabric** (rodzaj masy)
4. Podaj **Material** i **Percent**

![Workflow Step 3](images/16_scheda_pottery/24_workflow_step3.png)
*Rycina 24: Klasyfikacja*

#### Krok 4: Dane techniczne
1. Otwórz zakładkę **Technical Data**
2. Wpisz **Munsell color**
3. Wybierz **Surface treatment**
4. Wpisz **wymiary** (średnice, wysokości)
5. Określ **Wheel made**

![Workflow Step 4](images/16_scheda_pottery/25_workflow_step4.png)
*Rycina 25: Dane techniczne*

#### Krok 5: Zdobienia (jeśli występują)
1. Wróć do zakładki **Description data**
2. Wybierz rodzaj **External/Internal decoration**
3. Wypełnij szczegółowe opisy
4. Podaj **Decoration type**, **motif**, **position**

![Workflow Step 5](images/16_scheda_pottery/26_workflow_step5.png)
*Rycina 26: Zdobienia*

#### Krok 6: Dokumentacja
1. Powiąż zdjęcia (przeciągnij i upuść)
2. Wpisz odniesienia **Photo** i **Drawing**
3. Wypełnij pole **Note** obserwacjami

#### Krok 7: Datowanie i analogie
1. Wpisz **Datowanie**
2. Otwórz zakładkę **Supplements** → **Bibliography**
3. Dodaj odniesienia bibliograficzne

#### Krok 8: Zapisywanie
1. Kliknij **Save**
2. Sprawdź potwierdzenie

![Workflow Step 8](images/16_scheda_pottery/27_workflow_step8.png)
*Rycina 27: Zapisywanie*

---

## Dobre praktyki

### Spójna klasyfikacja

- Używaj standaryzowanych słowników dla Form, Ware, Fabric
- Zachowuj spójność nazewnictwa
- W razie potrzeby aktualizuj tezaurus

### Dokumentacja fotograficzna

- Fotografuj każdy fragment ze skalą
- Uwzględniaj widok wnętrza i zewnętrza
- Dokumentuj szczegóły zdobień

### Pomiary

- Do dokładnych pomiarów używaj suwmiarki
- Zawsze podawaj jednostkę miary (cm)
- W przypadku fragmentów mierz tylko zachowane części

### Barwa według Munsella

- Zawsze korzystaj z Munsell Soil Color Chart
- Mierz na świeżym przełomie
- Podawaj warunki oświetlenia

### Korzystanie z narzędzi AI

- Zawsze weryfikuj wyniki automatyczne
- PotteryInk działa najlepiej ze zdjęciami dobrej jakości
- Wyszukiwanie według podobieństwa pomaga w porównaniach, ale nie zastępuje analizy

---

## Rozwiązywanie problemów

### Częste problemy

#### Zduplikowany ID Number
- **Błąd**: „Istnieje już rekord z tym ID”
- **Rozwiązanie**: Sprawdź następny wolny numer

#### Pottery Tools się nie uruchamia
- **Przyczyna**: Środowisko wirtualne nie jest skonfigurowane
- **Rozwiązanie**:
  1. Sprawdź połączenie z internetem
  2. Poczekaj na automatyczną konfigurację
  3. Sprawdź logi w `pyarchinit/bin/pottery_venv`

#### PotteryInk działa wolno
- **Przyczyna**: Przetwarzanie na CPU zamiast na GPU
- **Rozwiązanie**:
  1. Zainstaluj sterowniki CUDA (NVIDIA)
  2. Sprawdź, czy PyTorch korzysta z GPU

#### Puste wyniki Similarity Search
- **Przyczyna**: Embeddingi nie zostały wygenerowane
- **Rozwiązanie**:
  1. Otwórz Pottery Tools
  2. Kliknij „Update Embeddings”
  3. Poczekaj na zakończenie

#### Obrazy się nie wczytują
- **Przyczyna**: Nieprawidłowa ścieżka lub nieskonfigurowane Cloudinary
- **Rozwiązanie**:
  1. Sprawdź konfigurację ścieżki w ustawieniach (Settings)
  2. Dla Cloudinary: sprawdź dane uwierzytelniające

---

## Samouczki wideo

### Wideo 1: Przegląd karty Pottery
*Czas trwania: 5-6 minut*

[Miejsce na wideo]

### Wideo 2: Pełne opracowanie ceramiki
*Czas trwania: 8-10 minut*

[Miejsce na wideo]

### Wideo 3: Pottery Tools i AI
*Czas trwania: 10-12 minut*

[Miejsce na wideo]

### Wideo 4: Wyszukiwanie według podobieństwa
*Czas trwania: 5-6 minut*

[Miejsce na wideo]

---

## Podsumowanie pól bazy danych

| Pole | Typ | Baza danych | Obowiązkowe |
|-------|------|----------|--------------|
| ID Number | Integer | id_number | Tak |
| Stanowisko | Text | sito | Tak |
| Obszar | Text | area | Nie |
| JS | Integer | us | Nie |
| Box | Integer | box | Nie |
| Bag | Integer | bag | Nie |
| Sector | Text | sector | Nie |
| Photo | Text | photo | Nie |
| Drawing | Text | drawing | Nie |
| Year | Integer | anno | Nie |
| Fabric | Text | fabric | Nie |
| Percent | Text | percent | Nie |
| Material | Text | material | Nie |
| Form | Text | form | Nie |
| Specific Form | Text | specific_form | Nie |
| Specific Shape | Text | specific_shape | Nie |
| Ware | Text | ware | Nie |
| Munsell Color | Text | munsell | Nie |
| Surface Treatment | Text | surf_trat | Nie |
| External Decoration | Text | exdeco | Nie |
| Internal Decoration | Text | intdeco | Nie |
| Wheel Made | Text | wheel_made | Nie |
| Descrip. External Deco | Text | descrip_ex_deco | Nie |
| Descrip. Internal Deco | Text | descrip_in_deco | Nie |
| Note | Text | note | Nie |
| Diameter Max | Numeric | diametro_max | Nie |
| QTY | Integer | qty | Nie |
| Diameter Rim | Numeric | diametro_rim | Nie |
| Diameter Bottom | Numeric | diametro_bottom | Nie |
| Total Height | Numeric | diametro_height | Nie |
| Preserved Height | Numeric | diametro_preserved | Nie |
| Decoration Type | Text | decoration_type | Nie |
| Decoration Motif | Text | decoration_motif | Nie |
| Decoration Position | Text | decoration_position | Nie |
| Datowanie | Text | datazione | Nie |

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - Archaeological Pottery Analysis*

---

## Animacja interaktywna

Poznaj interaktywną animację, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_pottery_tools_animation.html)
