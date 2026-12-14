# PyArchInit – MoveCost – analiza ścieżek najmniejszego kosztu

## Spis treści

1. [Wprowadzenie](#wprowadzenie)
2. [Dostęp do narzędzia](#dostęp-do-narzędzia)
3. [Wymagania wstępne](#wymagania-wstępne)
4. [Interfejs użytkownika](#interfejs-użytkownika)
5. [Zakładka Algorytmy](#zakładka-algorytmy)
6. [Zakładka Wyniki](#zakładka-wyniki)
7. [Zakładka Eksport](#zakładka-eksport)
8. [Zakładka Ustawienia](#zakładka-ustawienia)
9. [Praktyczny przebieg pracy](#praktyczny-przebieg-pracy)
10. [Rozwiązywanie problemów](#rozwiązywanie-problemów)
11. [Uwagi techniczne](#uwagi-techniczne)

---

## Wprowadzenie

**MoveCost** to samodzielne narzędzie PyArchInit do analizy ścieżek najmniejszego kosztu (Least-Cost Path Analysis, LCPA), oparte na skryptach R. Analiza ścieżek najmniejszego kosztu to podstawowa metoda archeologii krajobrazu, która pozwala modelować najbardziej prawdopodobne trasy między miejscami, z uwzględnieniem topografii terenu i kosztu energetycznego poruszania się.

### Historia

Wcześniej funkcja MoveCost była wbudowana bezpośrednio w Kartę stanowiska (Site form) PyArchInit. Od bieżącej wersji MoveCost został wydzielony jako **niezależne narzędzie analityczne**, dostępne w osobnym oknie QDialog. Ten podział daje kilka korzyści:

- **Dedykowany interfejs**: okno z 4 zakładkami uporządkowanymi według funkcji
- **Lepsza organizacja**: algorytmy, wyniki, eksport i ustawienia są wyraźnie rozdzielone
- **Szybki dostęp**: dostępne z paska narzędzi bez otwierania Karty stanowiska
- **Rozszerzalność**: modułowa struktura ułatwia dodawanie nowych algorytmów

### Czym jest analiza ścieżek najmniejszego kosztu?

Analiza ścieżek najmniejszego kosztu oblicza optymalną trasę między dwoma lub większą liczbą punktów na powierzchni kosztu wyprowadzonej z numerycznego modelu terenu (NMT, ang. DTM). Koszt poruszania się zależy od nachylenia terenu i jest obliczany za pomocą anizotropowych funkcji kosztu, które uwzględniają kierunek ruchu (pod górę lub w dół).

<!-- IMAGE: Esempio di percorso di minor costo su DTM -->
> **Rys. 1**: Przykład ścieżki najmniejszego kosztu obliczonej na numerycznym modelu terenu

---

## Dostęp do narzędzia

### Z paska narzędzi

1. Znajdź przycisk **Narzędzia analityczne** (Analysis Tools) na pasku narzędzi PyArchInit – to przycisk z listą rozwijaną i ikoną wykresu/analizy.
2. Kliknij strzałkę listy rozwijanej.
3. Wybierz z menu **MoveCost**.

<!-- IMAGE: Pulsante Analysis Tools nella toolbar -->
> **Rys. 2**: Przycisk Analysis Tools na pasku narzędzi PyArchInit z otwartym menu rozwijanym

### Okno dialogowe

Po kliknięciu otwiera się modalne okno **QDialog** z czterema zakładkami:

```
+-----------------------------------------------------------+
|  MoveCost - Least-Cost Path Analysis                       |
+-----------------------------------------------------------+
| [Algorytmy] | [Wyniki] | [Eksport] | [Ustawienia]         |
+-----------------------------------------------------------+
|                                                           |
|              (Zawartość aktywnej zakładki)                 |
|                                                           |
+-----------------------------------------------------------+
|                              [Zamknij]                     |
+-----------------------------------------------------------+
```

---

## Wymagania wstępne

Zanim użyjesz MoveCost, sprawdź, czy następujące składniki są zainstalowane i skonfigurowane:

### 1. R (język statystyczny)

| Wymaganie | Szczegóły |
|-----------|-----------|
| **Oprogramowanie** | R (zalecana wersja >= 4.0) |
| **Pobieranie** | [https://cran.r-project.org/](https://cran.r-project.org/) |
| **Weryfikacja** | Otwórz terminal i wpisz `R --version` |

### 2. Pakiet R `movecost`

Wymagana wersja to **>= 3.1.1**. Skrypty automatycznie instalują/aktualizują pakiet przy pierwszym uruchomieniu; możesz też zainstalować pakiet z poziomu R:

```r
install.packages("movecost")
```

Główne zależności instalowane automatycznie: `terra`, `sf`, `igraph`, `ggplot2` (oraz `elevatr` dla wariantów „by polygon”).

### 3. QGIS Processing R Provider

| Wymaganie | Szczegóły |
|-----------|-----------|
| **Wtyczka** | Processing R Provider |
| **Instalacja** | QGIS > Wtyczki > Zarządzanie wtyczkami > Wyszukaj „Processing R Provider” |
| **Konfiguracja** | Ustawienia Processingu > Dostawcy > R > Ścieżka folderu R |

### 4. Dane wejściowe

- **DTM/DEM**: raster numerycznego modelu terenu dla badanego obszaru
- **Warstwa punktowa**: punkty początkowe i docelowe analizy
- **Warstwa poligonowa**: (opcjonalnie) dla wariantów algorytmów „by polygon”

### Szybkie sprawdzenie wymagań

```
+-------------------------------------------+
| Lista kontrolna wymagań                    |
+-------------------------------------------+
| [x] R zainstalowany i w PATH              |
| [x] movecost >= 3.1.1 zainstalowany w R   |
| [x] Processing R Provider aktywny w QGIS  |
| [x] NMT wczytany do projektu QGIS         |
| [x] Warstwa punktów z początkami/celami   |
+-------------------------------------------+
```

> **Uwaga – movecost 3.0**
>
> - movecost 3.0 przeprojektował pakiet: powierzchnia kosztu jest obliczana tylko raz i wykorzystywana ponownie przez wszystkie analizy, dzięki czemu analizy dla wielu miejsc są szybsze.
> - Wtyczka QGIS movecost musi mieć wersję >= **4.0.0**: wcześniejsze wersje wtyczki wywołują funkcje, których w movecost 3.0 już nie ma, i kończą się błędem R wspominającym „movecost() was removed in movecost 3.0.0”.
> - Niektóre funkcje kosztu zostały w wersji 3.0 POPRAWIONE (Kondo-Seino, Marin Arroyo, Pandolf z korektą, Hare oraz funkcje metaboliczne z prędkością dynamiczną V=0): wyniki przy tych ustawieniach różnią się – słusznie – od serii 2.x.
> - Wykresy są teraz oparte na ggplot2; nadal są jednak wyświetlane w panelu wyników PyArchInit tak jak wcześniej.

> **Nowość w movecost 3.1**
>
> - Wszystkie algorytmy zyskują dwa opcjonalne dane wejściowe: raster **Terrain** (współczynnik terenu N dla każdej komórki, liczbowy lub kategorialny) oraz **Terrain Table** (CSV z kolumnami `class,N`, który przekłada klasy rastra kategorialnego na współczynniki). Skalarny parametr `N` staje się wartością zastępczą dla komórek bez współczynnika terenu; `Inf` czyni komórkę nieprzekraczalną.
> - Wtyczka QGIS movecost musi mieć wersję >= **4.1.0**, aby pokazywać nowe dane wejściowe; funkcje kosztu, które nie korzystają ze współczynnika terenu, ostrzegają, jeśli go otrzymają.
> - movecost **3.1.1** poprawia znak nachylenia w kilku funkcjach kosztu (Irmischer-Clarke, Rees, Tripcevich, Herzog, Llobera-Sluckin, Ardigo, Minetti, Pandolf z korektą, Van Leusen) oraz niektóre jednostki (Pandolf w J/m i kJ, Hare w kcal): schodzenie nie kosztuje już tyle co podchodzenie, więc wyniki z tymi funkcjami różnią się – słusznie – od wcześniejszych wersji i warto je uruchomić ponownie.

---

## Interfejs użytkownika

Okno MoveCost jest podzielone na **4 zakładki**, z których każda ma określoną funkcję.

### Przegląd zakładek

| Zakładka | Ikona | Funkcja |
|--------|-------|----------|
| **Algorytmy** | Koło zębate | Wybór i uruchamianie 14 algorytmów analitycznych |
| **Wyniki** | Wykres | Wyświetlanie statystyk kosztów i wykresów R |
| **Eksport** | Dysk | Eksport wyników do CSV, PDF lub HTML |
| **Ustawienia** | Klucz płaski | Konfiguracja skryptów R, języka, porządkowania warstw |

<!-- IMAGE: Panoramica del dialogo MoveCost con le 4 schede -->
> **Rys. 3**: Okno MoveCost z widocznymi czterema zakładkami

---

## Zakładka Algorytmy

Zakładka **Algorytmy** to serce narzędzia MoveCost. Zawiera **14 algorytmów** opartych na skryptach R, podzielonych na **3 grupy funkcjonalne**.

### Grupa 1: powierzchnia kosztu i ścieżki

Algorytmy do obliczania skumulowanej powierzchni kosztu i ścieżek najmniejszego kosztu.

| Algorytm | Opis |
|-----------|-------------|
| **movecost** | Oblicza anizotropową, zależną od nachylenia skumulowaną powierzchnię kosztu oraz ścieżki najmniejszego kosztu z punktu początkowego |
| **movecost by polygon** | Jak wyżej, ale z użyciem obszaru poligonowego do określenia zasięgu NMT |
| **movebound** | Oblicza zależne od nachylenia granice kosztu przemieszczania się wokół lokalizacji punktowych |
| **movebound by polygon** | Jak wyżej, ale z użyciem poligonu do określenia zasięgu |

### Grupa 2: analiza korytarzy i sieci

Algorytmy do analizy korytarzy kosztu i sieci optymalnych ścieżek.

| Algorytm | Opis |
|-----------|-------------|
| **movecorr** | Oblicza korytarz najmniejszego kosztu między lokalizacjami punktowymi |
| **movecorr by polygon** | Jak wyżej, ale z użyciem poligonu |
| **movealloc** | Oblicza zależną od nachylenia alokację kosztu przemieszczania się względem punktów początkowych |
| **movealloc by polygon** | Jak wyżej, ale z użyciem poligonu |
| **movenetw** | Oblicza sieć ścieżek najmniejszego kosztu między wieloma punktami |
| **movenetw by polygon** | Jak wyżej, ale z użyciem poligonu |

> **Nowość w movecost 3.0**: algorytmy **movecorr** przyjmują opcjonalny parametr `Corridor_Method`: `reach` (domyślny) oblicza klasyczny korytarz symetryczny, z takimi samymi wynikami jak wcześniej; `through` oblicza korytarz kierunkowy koszt(A->x)+koszt(x->B), nowość w wersji 3.0, przydatny przy podróżach w jedną stronę z anizotropowymi funkcjami kosztu.

### Grupa 3: porównanie i klasyfikacja

Algorytmy do porównywania funkcji kosztu i klasyfikowania celów.

| Algorytm | Opis |
|-----------|-------------|
| **movecomp** | Porównuje ścieżki najmniejszego kosztu wygenerowane z użyciem różnych funkcji kosztu |
| **movecomp by polygon** | Jak wyżej, ale z użyciem poligonu |
| **moverank** | Klasyfikuje cele według kosztu przemieszczania się z punktu początkowego |
| **moverank by polygon** | Jak wyżej, ale z użyciem poligonu |

> **Nowość w movecost 3.0**: algorytmy **moverank** przyjmują opcjonalny parametr `Penalty` (siła unikania dla klasyfikowanych ścieżek suboptymalnych, domyślnie 0.01); ponadto liczba klasyfikowanych ścieżek (LCPN) nie jest już ograniczona do 6.

### Jak uruchomić algorytm

1. Wybierz z listy potrzebny algorytm.
2. Otworzy się interfejs Processing QGIS z parametrami właściwymi dla danego algorytmu.
3. Skonfiguruj parametry wejściowe:
   - **DTM/DEM**: wybierz raster terenu,
   - **Punkt(y) początkowy(-e)**: wybierz warstwę punktową,
   - **Poligon** (w wariancie „by polygon”): wybierz obszar badań,
   - **Funkcja kosztu**: wybierz jedną z dostępnych funkcji (Tobler, Minetti itd.).
4. Kliknij **Uruchom**.
5. Wyniki zostaną automatycznie dodane do projektu QGIS.

<!-- IMAGE: Scheda Algoritmi con i 3 gruppi -->
> **Rys. 4**: Zakładka Algorytmy z wyróżnionymi trzema grupami algorytmów

<!-- IMAGE: Interfaccia Processing per un algoritmo movecost -->
> **Rys. 5**: Interfejs QGIS Processing dla algorytmu movecost ze skonfigurowanymi parametrami

### Warianty „by polygon”

Warianty „by polygon” każdego algorytmu pozwalają:
- **ograniczyć obszar analizy** do określonego regionu,
- **skrócić czas obliczeń** dzięki pracy na przyciętym NMT,
- **skupić analizę** na obszarze istotnym archeologicznie.

---

## Zakładka Wyniki

Zakładka **Wyniki** pozwala przeglądać wyniki wykonanych analiz.

### Podsumowanie kosztów (Cost Summary)

Pole tekstowe (QTextEdit) pokazuje statystyki zbiorcze wygenerowanych warstw kosztu:

| Statystyka | Opis |
|------------|-------------|
| **Minimum** | Minimalna wartość kosztu na powierzchni |
| **Maksimum** | Maksymalna wartość kosztu na powierzchni |
| **Średnia** | Średnia wartość kosztu |
| **Odch. standardowe** | Odchylenie standardowe wartości kosztu |

```
+---------------------------------------------------+
| Podsumowanie kosztów                               |
+---------------------------------------------------+
| Warstwa: movecost_accumulated_cost                 |
| Minimum: 0.00                                      |
| Maksimum: 15234.56                                 |
| Średnia: 4521.89                                   |
| Odch. standardowe: 2103.45                         |
|                                                    |
| Warstwa: movecost_back_link                        |
| Minimum: 0.00                                      |
| Maksimum: 8.00                                     |
| Średnia: 4.12                                      |
+---------------------------------------------------+
```

### Przeglądarka wykresów R (R Plot Viewer)

Przeglądarka wykresów R pokazuje ostatni wykres wygenerowany przez skrypty R:

| Funkcja | Opis |
|----------|-------------|
| **Automatyczne wyświetlanie** | Pokazuje ostatni wykres R z katalogu tymczasowego |
| **Odśwież** | Wczytuje ponownie ostatni dostępny wykres |
| **Zapisz** | Zapisuje bieżący wykres do pliku graficznego (PNG, JPG) |
| **Wybór ręczny** | Pozwala otworzyć konkretny wykres R z dowolnego miejsca |

<!-- IMAGE: Scheda Risultati con riepilogo costi e grafico R -->
> **Rys. 6**: Zakładka Wyniki pokazująca statystyczne podsumowanie kosztów i wykres R

### Lokalizacja wykresów R

Wykresy R są zapisywane w katalogach tymczasowych QGIS/R. Przeglądarka automatycznie przeszukuje następujące lokalizacje:

- katalog tymczasowy QGIS Processing,
- katalog tymczasowy R (`tempdir()`),
- folder wyjściowy wskazany przez użytkownika.

---

## Zakładka Eksport

Zakładka **Eksport** oferuje trzy sposoby eksportu wyników analizy.

### Eksportuj tabelę kosztów (CSV)

Eksportuje statystyki warstw kosztu do pliku CSV:

1. Kliknij **Eksportuj tabelę kosztów**.
2. Wybierz lokalizację i nazwę pliku.
3. Plik CSV zawiera: nazwę warstwy, minimum, maksimum, średnią, odchylenie standardowe.

| Kolumna | Opis |
|---------|-------------|
| `layer_name` | Nazwa warstwy kosztu |
| `min_value` | Wartość minimalna |
| `max_value` | Wartość maksymalna |
| `mean_value` | Wartość średnia |
| `std_dev` | Odchylenie standardowe |

### Eksportuj raport (PDF)

> **Uwaga**: ta funkcja jest obecnie w trakcie opracowywania (zaślepka). Będzie dostępna w jednej z przyszłych wersji.

### Eksportuj raport (HTML)

Generuje kompletny, sformatowany raport HTML, który zawiera:

- **nagłówek** z tytułem projektu i datą,
- użyte **parametry analizy**,
- **statystyki warstw** kosztu w formie tabeli,
- **wykresy R** osadzone jako obrazy,
- wbudowany **styl CSS** zapewniający profesjonalną prezentację.

1. Kliknij **Eksportuj raport (HTML)**.
2. Wybierz lokalizację i nazwę pliku.
3. Raport otworzy się automatycznie w domyślnej przeglądarce.

<!-- IMAGE: Esempio di report HTML esportato -->
> **Rys. 7**: Przykład raportu HTML wygenerowanego przez MoveCost, ze statystykami i wykresami

---

## Zakładka Ustawienia

Zakładka **Ustawienia** pozwala skonfigurować narzędzie MoveCost.

### Zainstaluj skrypty R

| Funkcja | Opis |
|----------|-------------|
| **Zainstaluj skrypty R** | Kopiuje skrypty R movecost do katalogu Processing w QGIS |

Ta operacja jest potrzebna przy **pierwszej konfiguracji** lub po aktualizacji wtyczki. Skrypty są kopiowane do folderu skryptów R dostawcy Processing:

```
{QGIS_HOME}/processing/rscripts/
```

### Wybór języka

MoveCost obsługuje **5 języków** interfejsu:

| Język | Kod |
|--------|--------|
| English | en |
| Italiano | it |
| Francais | fr |
| Espanol | es |
| Deutsch | de |

Wybrany język dotyczy:
- etykiet interfejsu okna,
- komunikatów o stanie i błędach,
- nagłówków tabel wyników.

### Porządkowanie warstw

| Funkcja | Opis |
|----------|-------------|
| **Uporządkuj warstwy** | Automatycznie porządkuje warstwy wynikowe movecost i nadaje im style |

Ta funkcja:
1. Grupuje warstwy wynikowe w logiczne grupy w panelu Warstwy QGIS.
2. Nadaje domyślne style kolorystyczne (rampy kolorów dla powierzchni kosztu).
3. Zmienia nazwy warstw na opisowe.

### Dokumentacja

| Funkcja | Opis |
|----------|-------------|
| **Pomoc** | Otwiera wbudowaną dokumentację narzędzia |

<!-- IMAGE: Scheda Impostazioni con tutte le opzioni -->
> **Rys. 8**: Zakładka Ustawienia MoveCost z opcjami konfiguracji

---

## Praktyczny przebieg pracy

### Przykład krok po kroku: obliczanie ścieżki najmniejszego kosztu

Ten przykład pokazuje, jak obliczyć ścieżkę najmniejszego kosztu między osadą a źródłem wody.

### Krok 1: przygotowanie danych

```
1. Wczytaj NMT badanego obszaru do projektu QGIS
2. Utwórz warstwę punktową z:
   - punktem początkowym (osada)
   - punktem/punktami docelowymi (źródło wody)
3. Sprawdź, czy układ odniesienia jest spójny
```

### Krok 2: sprawdzenie wymagań

```
1. Otwórz MoveCost z paska narzędzi
2. Przejdź do zakładki Ustawienia
3. Kliknij "Zainstaluj skrypty R" (przy pierwszym użyciu)
4. Sprawdź, czy nie są zgłaszane błędy
```

### Krok 3: uruchomienie analizy

```
1. Wróć do zakładki Algorytmy
2. Wybierz "movecost" z Grupy 1
3. W oknie Processing:
   - DTM: wybierz raster terenu
   - Początek: wybierz punkt osady
   - Cel: wybierz punkt źródła wody
   - Funkcja kosztu: Tobler (zalecana domyślnie)
4. Kliknij Uruchom
5. Poczekaj na zakończenie przetwarzania
```

### Krok 4: analiza wyników

```
1. Przejdź do zakładki Wyniki
2. Sprawdź statystyki w Podsumowaniu kosztów
3. Obejrzyj wykres R
4. Na kanwie mapy QGIS zobaczysz:
   - skumulowaną powierzchnię kosztu (kolorowy raster)
   - ścieżkę najmniejszego kosztu (linia wektorowa)
```

### Krok 5: eksport

```
1. Przejdź do zakładki Eksport
2. Wyeksportuj tabelę kosztów do CSV do dalszych analiz
3. Wygeneruj raport HTML do dokumentacji
4. Zapisz wykres R z zakładki Wyniki
```

### Krok 6: porządkowanie

```
1. Wróć do zakładki Ustawienia
2. Kliknij "Uporządkuj warstwy", aby uporządkować wyniki
3. Warstwy zostaną automatycznie zgrupowane i otrzymają style
```

<!-- IMAGE: Flusso di lavoro completo con screenshot annotati -->
> **Rys. 9**: Pełny przebieg pracy od przygotowania danych do wyników końcowych

---

## Rozwiązywanie problemów

### Nie znaleziono R

**Objaw**: komunikat o błędzie „R non trovato” lub „R is not installed”

**Rozwiązania**:
1. Sprawdź, czy R jest zainstalowany: otwórz terminal i wpisz `R --version`.
2. Sprawdź ścieżkę R w ustawieniach Processingu:
   - **QGIS** > **Ustawienia** > **Opcje** > **Processing** > **Dostawcy** > **R**
   - Ustaw poprawnie **ścieżkę folderu R**.
3. W macOS R może się znajdować w `/Library/Frameworks/R.framework/Resources/`.
4. W Windows zwykle w `C:\Program Files\R\R-4.x.x\`.
5. W Linuksie sprawdź poleceniem `which R`.

### Brak skryptów R

**Objaw**: algorytmy nie pojawiają się w przyborniku Processing

**Rozwiązania**:
1. Otwórz MoveCost > Ustawienia > kliknij **Zainstaluj skrypty R**.
2. Po instalacji skryptów uruchom ponownie QGIS.
3. Sprawdź, czy Processing R Provider jest aktywny:
   - **QGIS** > **Wtyczki** > **Zarządzanie wtyczkami** > sprawdź „Processing R Provider”.
4. Sprawdź folder skryptów R: `{QGIS_HOME}/processing/rscripts/`

### Wykresy R nie są wyświetlane

**Objaw**: zakładka Wyniki nie pokazuje żadnego wykresu

**Rozwiązania**:
1. Kliknij **Odśwież** w zakładce Wyniki.
2. Użyj **Wyboru ręcznego**, aby przejść do folderu z wykresami.
3. Sprawdź, czy analiza zakończyła się pomyślnie.
4. Sprawdź katalogi tymczasowe:
   - macOS/Linux: `/tmp/` lub `$TMPDIR`
   - Windows: `%TEMP%`
5. Niektóre algorytmy mogą nie generować wykresów.

### Pakiet movecost nie jest zainstalowany w R

**Objaw**: błąd „there is no package called 'movecost'”

**Rozwiązania**:
1. Otwórz R lub RStudio.
2. Wykonaj: `install.packages("movecost")`
3. Sprawdź: `library(movecost)` – nie może zgłaszać błędów; `packageVersion("movecost")` musi być >= 3.1.1.
4. W razie problemów z zależnościami: `install.packages("movecost", dependencies = TRUE)`

### Bardzo wolna analiza

**Objaw**: przetwarzanie trwa bardzo długo

**Rozwiązania**:
1. Używaj wariantów **„by polygon”**, aby ograniczyć obszar obliczeń.
2. Zmniejsz rozdzielczość NMT (resampling).
3. Sprawdź rozmiar NMT:
   - bardzo duże NMT (>10000x10000 pikseli) wymagają sporo czasu,
   - przed analizą przytnij NMT do obszaru zainteresowania.
4. Zamknij inne aplikacje, aby zwolnić pamięć RAM.

### Błąd odwzorowania / CRS

**Objaw**: niespójne wyniki lub błąd układu odniesienia

**Rozwiązania**:
1. Sprawdź, czy NMT i warstwa punktowa mają **ten sam CRS**.
2. Używaj **odwzorowanego CRS** (metrycznego), a nie geograficznego.
3. Zalecane CRS: UTM (np. EPSG:32632 dla środkowych Włoch).
4. W razie potrzeby przed analizą przeprojektuj warstwy.

---

## Uwagi techniczne

### Architektura narzędzia

MoveCost jest zaimplementowany jako niezależne okno **QDialog** (`MoveCostDialog`), które:
- współpracuje z QGIS Processing Framework przy uruchamianiu algorytmów R,
- odczytuje wyniki z warstw wczytanych do projektu,
- obsługuje wyświetlanie wykresów R za pomocą QLabel/QPixmap,
- generuje raporty HTML na podstawie gotowych szablonów.

### Pliki źródłowe

| Plik | Opis |
|------|-------------|
| `tabs/MoveCost.py` | Główne okno i logika interfejsu |
| `gui/ui/MoveCost.ui` | Układ interfejsu Qt Designer |
| `resources/r_scripts/` | Skrypty R dla algorytmów movecost |

### Obsługiwane funkcje kosztu

Pakiet R `movecost` obsługuje różne anizotropowe funkcje kosztu:

| Funkcja | Autor | Opis |
|----------|--------|-------------|
| **Tobler** | Tobler (1993) | Klasyczna funkcja kosztu wędrówki pieszej |
| **Minetti** | Minetti et al. (2002) | Oparta na koszcie metabolicznym |
| **Herzog** | Herzog (2010) | Wariant zmodyfikowany |
| **Llobera-Sluckin** | Llobera & Sluckin (2007) | Model energetyczny |
| **Inne** | Różni | Zajrzyj do dokumentacji pakietu R |

### Bibliografia

- Alberti, G. (2019). `movecost`: An R package for calculating accumulated slope-dependent anisotropic cost-surfaces and least-cost paths. *SoftwareX*, 10, 100601.
- Tobler, W. (1993). Three presentations on geographical analysis and modeling. *NCGIA Technical Report*, 93-1.
- Minetti, A.E. et al. (2002). Energy cost of walking and running at extreme uphill and downhill slopes. *Journal of Applied Physiology*, 93(3), 1039-1046.

### Zgodność

| Składnik | Minimalna wersja |
|------------|-----------------|
| PyArchInit | 5.0.x |
| QGIS | 3.22+ |
| R | 4.0+ |
| Pakiet movecost (R) | 3.1.1+ |
| Wtyczka QGIS movecost | 4.0.0+ |
| Processing R Provider | 2.0+ |

---

## Samouczek wideo

### MoveCost – analiza ścieżek najmniejszego kosztu
`[Placeholder: video_movecost.mp4]`

**Zawartość**:
- konfiguracja R i pakietu movecost,
- instalacja skryptów R w QGIS,
- uruchomienie podstawowego algorytmu movecost,
- przeglądanie wyników i wykresów R,
- eksport raportów.

**Przewidywany czas trwania**: 20–25 minut

---

*Dokumentacja PyArchInit – MoveCost*
*Wersja: 5.0.x*
*Ostatnia aktualizacja: luty 2026*
