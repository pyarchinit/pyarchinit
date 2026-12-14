# PyArchInit - GeoArchaeo - Analiza geostatystyczna

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Dostęp do narzędzia](#dostęp-do-narzędzia)
3. [Interfejs użytkownika](#interfejs-użytkownika)
4. [Zakładka Dane](#zakładka-dane)
5. [Zakładka Wariogram](#zakładka-wariogram)
6. [Zakładka Kriging](#zakładka-kriging)
7. [Zakładka Wzorce (ML)](#zakładka-wzorce-ml)
8. [Zakładka Próbkowanie](#zakładka-próbkowanie)
9. [Zakładka Raport](#zakładka-raport)
10. [Praktyczny przepływ pracy](#praktyczny-przepływ-pracy)
11. [Rozwiązywanie problemów](#rozwiązywanie-problemów)
12. [Uwagi techniczne](#uwagi-techniczne)

---

## Wprowadzenie

**GeoArchaeo** to moduł analizy geostatystycznej zintegrowany z PyArchInit, odpowiadający wersji **1.3.1** wtyczki GeoArchaeo. Działa na dowolnej warstwie punktowej projektu QGIS, która ma pole liczbowe (liczba fragmentów, pomiary geofizyczne, analizy gleby, wymiary grobów…), i prowadzi cię przez całą analizę: od statystyk opisowych, przez wariogram, interpolację krigingiem zwyczajnym wraz z jego niepewnością, wyszukiwanie grup i anomalii za pomocą uczenia maszynowego, propozycję nowych punktów próbkowania, aż po raport końcowy.

> **Uwaga o języku interfejsu**: panel GeoArchaeo jest dostępny tylko po włosku i po angielsku (zob. [Wybór języka](#wybór-języka)), dlatego w tym przewodniku etykiety interfejsu podajemy w wersji angielskiej, którą zobaczysz w polskim QGIS, a obok — w nawiasie — ich polskie znaczenie.

<!-- VIDEO: Introduzione a GeoArchaeo -->
> **Samouczek wideo**: [Wstaw link do filmu wprowadzającego do GeoArchaeo]

### Dlaczego analiza geostatystyczna w archeologii?

Analiza geostatystyczna pozwala:

- **Opisać** rozkład zmierzonych wartości (średnia, rozproszenie, asymetria, wartości odstające)
- **Określić ilościowo** korelację przestrzenną, czyli do jakiej odległości wartości są do siebie podobne (wariogram)
- **Interpolować** wartości między znanymi punktami, otrzymując ciągłą powierzchnię wraz z jej niepewnością (kriging)
- **Rozpoznać** grupy podobnych punktów i anomalie (uczenie maszynowe)
- **Zaplanować**, gdzie pobierać próbki lub kopać w kolejnych sezonach
- **Udokumentować** analizy w raporcie

### Przegląd przepływu pracy

```
Dane wejściowe: warstwa punktowa + pole liczbowe (wybierane u góry, tylko raz)
  │
  ├─ 1 Dane ............ statystyki opisowe, histogram
  ├─ 2 Wariogram ....... nugget, sill, range, anizotropia
  ├─ 3 Kriging ......... raster estymacji i niepewności, walidacja krzyżowa
  ├─ 4 Wzorce (ML) ..... grupy i anomalie (warstwa punktowa)
  ├─ 5 Próbkowanie ..... proponowane nowe punkty (warstwa punktowa)
  └─ 6 Raport .......... dokument HTML z interaktywnymi wykresami albo PDF
```

### Nowości w wersji 1.3.1

- Warstwę i pole wybierasz **tylko raz** u góry i obowiązują one we wszystkich zakładkach; każda zakładka zachowuje własne wyniki
- Wykresy pojawiają się w panelu także bez QtWebEngine (statyczny podgląd i przycisk otwierający je w przeglądarce)
- Kriging tworzy również **raster niepewności**, stosuje rampę kolorów i oblicza prawdziwą **walidację krzyżową leave-one-out**
- Anizotropię sprawdza się za pomocą prawdziwych **wariogramów kierunkowych**; nugget, sill i range można ustawić ręcznie
- Wariogram i kriging są znacznie szybsze (wyszukiwanie sąsiadów za pomocą KD-tree): siatki do **500 × 500 komórek**
- Wartości NULL nie blokują już statystyk ani krigingu; raport zawiera wykresy; dane przykładowe pochodzą z folderu modułu
- Język panelu pozostaje zapisany w ustawieniach QGIS

---

## Dostęp do narzędzia

GeoArchaeo należy do grupy narzędzi analitycznych PyArchInit.

### Z paska narzędzi

1. Na pasku narzędzi PyArchInit znajdź rozwijany przycisk **narzędzi analitycznych** (ta sama grupa, która zawiera między innymi SAM, Pottery Tools i MoveCost)
2. Kliknij strzałkę obok przycisku: widoczna ikona może należeć do innego narzędzia z tej grupy
3. Wybierz **GeoArchaeo - Analisi Geostatistica** (w wersji angielskiej **GeoArchaeo - Geostatistical Analysis**)

<!-- IMAGE: Pulsante a tendina degli strumenti di analisi nella barra degli strumenti -->
> **Rys. 1**: Rozwijane menu narzędzi analitycznych na pasku narzędzi PyArchInit

Ta sama pozycja znajduje się w menu **pyArchInit** na pasku menu QGIS oraz w menu wtyczek, w sekcji **pyArchInit - Archaeological GIS Tools**.

Panel GeoArchaeo otwiera się jako **panel dokowany (dock)** po prawej stronie okna QGIS: możesz go przesuwać, zmieniać jego rozmiar lub odłączać jak każdy panel QGIS. Jeśli go zamkniesz, ta sama pozycja otworzy go ponownie, a wyniki bieżącej sesji nadal będą w nim dostępne.

<!-- IMAGE: Pannello GeoArchaeo agganciato sul lato destro di QGIS -->
> **Rys. 2**: Panel GeoArchaeo zadokowany po prawej stronie okna QGIS

### Wybór języka

W prawym górnym rogu lista rozwijana **«Language:»** («Lingua:» po włosku; „Język:”) oferuje **Italiano** i **English** — to jedyne dwa języki interfejsu GeoArchaeo. Zmiana działa natychmiast, bez ponownego uruchamiania QGIS, a wybór zostaje zapisany w ustawieniach QGIS. Dopóki niczego nie wybierzesz, panel używa języka QGIS: włoskiego, jeśli QGIS działa po włosku, a angielskiego we wszystkich pozostałych przypadkach.

---

## Interfejs użytkownika

Panel zawiera, od góry do dołu: nagłówek z przyciskami, grupę **«Input data (used by all tabs)»** („Dane wejściowe (używane przez wszystkie zakładki)”), **6 zakładek** analizy oraz — podczas obliczeń — pasek postępu z przyciskiem **«Cancel»** („Anuluj”).

### Nagłówek

| Element | Funkcja |
|----------|----------|
| **«Load example data»** („Wczytaj dane przykładowe”) | Otwiera listę testowych zbiorów danych dołączonych do modułu (zob. zakładkę Dane) |
| **«Tutorial»** („Samouczek”) | Otwiera wbudowany przewodnik GeoArchaeo, po włosku lub po angielsku, który można też przeglądać w przeglądarce |
| **«Language:»** („Język:”) | Lista rozwijana Italiano / English |

### Dane wejściowe

W grupie **«Input data (used by all tabs)»** („Dane wejściowe (używane przez wszystkie zakładki)”) wybierasz tylko raz:

- **«Point layer:»** („Warstwa punktowa:”): wektorową warstwę punktową projektu
- **«Value field (numeric):»** („Pole wartości (liczbowe):”): pole do analizy (lista rozwijana pokazuje tylko pola liczbowe)

Poniżej pojawia się podsumowanie z liczbą prawidłowych punktów na tle wszystkich, układem współrzędnych (CRS) i zasięgiem warstwy, na przykład «500 valid points of 500 · CRS EPSG:32633 · …» („500 prawidłowych punktów z 500 · CRS EPSG:32633 · …”). Punkty bez wartości (NULL lub tekst nieliczbowy) nie są liczone jako prawidłowe. Podsumowanie ostrzega również, jeśli w projekcie nie ma warstw punktowych, jeśli warstwa nie ma pól liczbowych lub jeśli CRS jest geograficzny (stopnie).

Gdy zmieniasz warstwę, panel proponuje też maksymalną odległość wariogramu i rozdzielczość krigingu, a jeśli w zakładce Wzorce (ML) nie jest zaznaczona żadna warstwa, wstępnie zaznacza tam tę warstwę.

### Sześć zakładek

| Zakładka | Funkcja | Wynik |
|--------|----------|-----------|
| **Data** (Dane) | Statystyki opisowe pola | Tabela statystyk, histogram z wykresem pudełkowym |
| **Variogram** (Wariogram) | Struktura przestrzenna wartości | Nugget, sill, range, anizotropia, wykres |
| **Kriging** | Interpolacja na regularnej siatce | Raster estymacji i niepewności, walidacja krzyżowa |
| **Patterns (ML)** (Wzorce (ML)) | Grupy i anomalie wykrywane uczeniem maszynowym | Warstwa punktowa z etykietą grupy |
| **Sampling** (Próbkowanie) | Propozycja nowych punktów do opróbowania | Warstwa punktowa i tabela współrzędnych |
| **Report** (Raport) | Zestawienie analiz z sesji | Plik HTML z interaktywnymi wykresami albo PDF |

<!-- IMAGE: Intestazione, gruppo Dati di input e le sei schede di GeoArchaeo -->
> **Rys. 3**: Nagłówek, grupa «Input data» („Dane wejściowe”) i sześć zakładek panelu GeoArchaeo

### Wyniki i wykresy

Każda zakładka pokazuje wyniki w **ramce** pod przyciskiem obliczeń — pozostaje ona widoczna, dopóki nie powtórzysz analizy — oraz **wykres** w panelu:

- jeśli QGIS ma QtWebEngine, wykres Plotly jest interaktywny bezpośrednio w panelu (powiększanie, wartości po najechaniu myszą)
- w przeciwnym razie pojawia się **statyczny podgląd** z uwagą «Static preview (QtWebEngine not available in this QGIS installation).» („Podgląd statyczny (QtWebEngine niedostępny w tej instalacji QGIS).”)
- w obu przypadkach przycisk **«Open interactive chart in browser»** („Otwórz interaktywny wykres w przeglądarce”) otwiera wersję interaktywną w przeglądarce internetowej

Zakładki Dane, Wariogram i Kriging kończą się odnośnikiem do następnego kroku, na przykład **«Next step: Variogram →»** („Następny krok: Wariogram →”).

### Trwająca analiza

Wariogram, kriging, rozpoznawanie wzorców i próbkowanie są obliczane w **osobnym wątku**: QGIS pozostaje w pełni używalny, a na dole panelu pojawiają się **pasek postępu** (w procentach dla krigingu) i przycisk **«Cancel»** („Anuluj”). Naraz możesz uruchomić tylko jedną analizę: jeśli spróbujesz uruchomić kolejną, pojawi się komunikat «An analysis is already running: wait for it to finish or cancel it.» („Analiza już trwa: poczekaj, aż się zakończy, albo ją anuluj.”)

---

## Zakładka Dane

Zakładka **Data** (Dane) — «1. Exploratory analysis» („1. Analiza eksploracyjna”) — opisuje rozkład wartości przed ich interpolacją.

### Obliczanie statystyk

1. W grupie «Input data» („Dane wejściowe”) wybierz warstwę punktową i pole liczbowe
2. Otwórz zakładkę **Data** (Dane)
3. Kliknij **«Calculate statistics»** („Oblicz statystyki”)

<!-- IMAGE: Scheda Dati con statistiche e istogramma -->
> **Rys. 4**: Zakładka Dane z tabelą statystyk i histogramem wybranego pola

### Statystyki i ich interpretacja

| Statystyka | Opis |
|------------|-------------|
| **Liczba wartości**, **Brakujące wartości** | Punkty z prawidłową wartością i punkty wykluczone (NULL lub tekst nieliczbowy) |
| **Minimum**, **Maksimum**, **Średnia**, **Mediana** | Zakres i położenie wartości |
| **Odchylenie standardowe**, **Współczynnik zmienności** | Rozproszenie bezwzględne i względne |
| **Pierwszy kwartyl (Q1)**, **Trzeci kwartyl (Q3)** | Granice środkowych 50% wartości |
| **Asymetria (skośność)**, **Kurtoza** | Kształt rozkładu |

Pod tabelą panel dodaje interpretację słowną:

- asymetria większa niż 1: rozkład prawostronnie asymetryczny (nieliczne bardzo wysokie wartości); przed krigingiem warto rozważyć transformację logarytmiczną, na przykład tworząc nowe pole w Kalkulatorze pól
- asymetria mniejsza niż -1: rozkład lewostronnie asymetryczny (nieliczne bardzo niskie wartości)
- w pozostałych przypadkach: rozkład w przybliżeniu symetryczny, odpowiedni do krigingu
- liczba możliwych wartości odstających, czyli oddalonych o ponad 3 odchylenia standardowe od średniej

Wykres pokazuje **histogram** wartości z **wykresem pudełkowym** (w podglądzie statycznym tylko histogram).

### Dane przykładowe

Przycisk **«Load example data»** („Wczytaj dane przykładowe”) otwiera okno «GeoArchaeo example data» („Dane przykładowe GeoArchaeo”) ze zbiorami danych z folderu `test_layers` modułu; ścieżka jest podana w polu **«Folder:»** („Folder:”) i możesz ją zmienić przyciskiem **«Browse…»** („Przeglądaj…”). Pliki GeoPackage i GeoJSON są już zaznaczone. Pliki CSV pojawiają się tylko wtedy, gdy nie istnieje GeoPackage ani GeoJSON o tej samej nazwie; trzeba je zaznaczyć ręcznie i są wczytywane jako tekst rozdzielany (pola `x` i `y`, EPSG:32633). Po kliknięciu **OK** warstwy zostają dodane do projektu, a pierwsza wczytana warstwa punktowa staje się warstwą wejściową panelu.

| Zbiór danych | Punkty | Główne pola liczbowe | Zalecane zastosowanie |
|---------|-------|---------------------------|-----------------|
| `villa_ceramica` (GeoPackage) | 500 | `ceramic_count`, `weight_g`, `depth_cm` | Statystyki, wariogram, kriging |
| `geoarchaeo_test_complete` (GeoPackage) | 500 | Te same co w `villa_ceramica` | Test wszystkich zakładek |
| `geofisica_survey` (GeoPackage) | 4800 | `gpr_amplitude`, `mag_nt` | Isolation Forest, test na dużym zbiorze danych |
| `necropoli` (GeoPackage) | 120 grobów | `length_cm`, `width_cm`, `depth_cm`, `n_grave_goods` | DBSCAN lub K-Means |
| `soil_samples` (GeoPackage) | 80 | `sand_pct`, `silt_pct`, `clay_pct`, `ph`, `p_ppm`, `organic_pct` | Kriging właściwości gleby |
| `ricognizione_survey` (GeoJSON) | 100 | `densita_mq`, `visibilita`, `pendenza`, `distanza_acqua` | Kriging gęstości, próbkowanie |
| `unita_scavo_ceramica` (GeoJSON) | 50 | `ceramica_tot`, `ceramica_fine`, `ceramica_comune` | Wariogram i kriging przy małej liczbie punktów |
| `area_studio` (GeoJSON) | 1 poligon | — | Obszar badań do próbkowania |

Wśród plików CSV `magnetometria_grid` (2500 punktów, pole `mag_nT`) zawiera symulowane anomalie magnetyczne (dwa mury, jamę i piec). Wszystkie dane są symulowane i zapisane w EPSG:32633 (UTM 33N, metry). Poligon `area_studio` obejmuje strefę `ricognizione_survey`, `unita_scavo_ceramica` i `magnetometria_grid`, ale nie pozostałych zbiorów danych.

### Wymagania dotyczące danych

- Warstwa musi być wektorową warstwą **punktową** (dla wielopunktów używany jest pierwszy punkt)
- Pole musi być **liczbowe**: pole tekstowe zawierające liczby trzeba przekonwertować w Kalkulatorze pól
- Wartości NULL lub nieliczbowe są automatycznie wykluczane i liczone jako brakujące
- Wariogram i kriging wymagają co najmniej **5 punktów** z prawidłową wartością (statystyki — 1); wiarygodny wariogram wymaga zwykle kilkudziesięciu punktów
- Zalecany jest **odwzorowany CRS** w metrach (na przykład UTM): przy geograficznym CRS podsumowanie wyświetla ostrzeżenie, a wariogram i kriging proszą o potwierdzenie

---

## Zakładka Wariogram

Zakładka **Variogram** (Wariogram) — «2. Variogram» („2. Wariogram”) — mierzy, jak różnica między wartościami rośnie wraz z odległością: opisuje strukturę przestrzenną danych i jest podstawą krigingu.

### Czym jest wariogram?

Wariogram zestawia **semiwariancję** par punktów z **odległością**, która je dzieli. Parametry modelu to:

| Parametr | Opis |
|-----------|-------------|
| **Nugget** | Zmienność przy odległości bliskiej zeru: błąd pomiaru i zmienność w małej skali |
| **Sill** | Całkowita wariancja osiągana przez model („plateau”) |
| **Range** | Odległość, powyżej której wartości nie są już skorelowane; w GeoArchaeo jest to range praktyczny (95% sill) |

### Obliczanie wariogramu

1. Otwórz zakładkę **Variogram** (Wariogram)
2. W grupie **«Parameters»** („Parametry”) sprawdź **«Maximum distance:»** („Maksymalna odległość:”): przycisk **«Auto»** proponuje około 1/3 przekątnej obszaru zajmowanego przez punkty (ta sama wartość jest proponowana przy zmianie warstwy)
3. Wybierz **«Theoretical model:»** („Model teoretyczny:”)
4. W razie potrzeby zaznacz **«Check anisotropy (directional variograms)»** („Sprawdź anizotropię (wariogramy kierunkowe)”)
5. Kliknij **«Calculate variogram»** („Oblicz wariogram”)

Pary punktów są grupowane w **15 klas odległości** (lag) między zerem a maksymalną odległością; liczby klas nie można zmienić w panelu. Powyżej **3000 punktów** wariogram jest obliczany na losowej podpróbie 3000 punktów, ponieważ liczba par rośnie z kwadratem liczby punktów. Model jest dopasowywany metodą najmniejszych kwadratów ważonych liczbą par w każdej klasie.

<!-- IMAGE: Scheda Variogramma con parametri e risultati -->
> **Rys. 5**: Zakładka Wariogram z parametrami, modelem teoretycznym i ramką wyników

### Modele teoretyczne

| Model | Przebieg | Kiedy go używać |
|---------|-----------|---------------|
| **«Spherical (recommended)»** („Sferyczny (zalecany)”) | Rośnie do wartości range, a potem pozostaje stały | Najczęściej używany: gęstość zabytków, rozkłady o wyraźnych granicach |
| **«Exponential»** („Wykładniczy”) | Rośnie szybko w pobliżu początku układu i stopniowo osiąga sill | Zjawiska o ciągłym zaniku, na przykład pierwiastki chemiczne w glebie |
| **«Gaussian»** („Gaussowski”) | Bardzo regularny w pobliżu początku układu | Zjawiska bardzo „gładkie” (powierzchnie); używaj ostrożnie |
| **«Matérn»** | Pośredni między wykładniczym a gaussowskim (ν = 1,5) | Elastyczna alternatywa |

Praktyczna zasada: zacznij od modelu sferycznego i porównaj RMSE dopasowania z RMSE pozostałych modeli. Kriging używa **ostatniego** obliczonego wariogramu: po porównaniach oblicz ponownie ten, który wybrałeś.

### Parametry ręczne

Grupa **«Manual parameters (optional)»** („Parametry ręczne (opcjonalne)”), domyślnie wyłączona, pozwala ustalić **«Nugget:»** („Nugget (efekt samorodka):”), **«Sill (total variance):»** („Sill (wariancja całkowita):”) i **«Range (correlation distance):»** („Range (odległość korelacji):”). Gdy grupa jest włączona, wartości różne od zera pozostają stałe, a te pozostawione na «Auto» (zero) są estymowane.

### Odczytywanie wyników

Ramka wyników podaje:

- model z wartościami **Nugget**, **Sill**, **Range** (w jednostkach CRS) i **RMSE** dopasowania
- liczbę par punktów i klas odległości oraz ewentualnie użytą podpróbę
- interpretację range: do tej odległości wartości są przestrzennie skorelowane, powyżej niej nie wpływają na siebie
- stosunek nugget/sill: poniżej 25% — silna ciągłość w małej skali, do 60% — umiarkowana ciągłość, powyżej 60% — duża zmienność w małej skali lub błąd pomiaru (kriging będzie mało informatywny)

Wykres pokazuje punkty wariogramu empirycznego (większe tam, gdzie par jest więcej), krzywą modelu oraz linie nugget, sill i range.

<!-- IMAGE: Variogramma sperimentale con il modello adattato -->
> **Rys. 6**: Wariogram empiryczny i model sferyczny z liniami nugget, sill i range

### Wariogramy kierunkowe (anizotropia)

Gdy opcja **«Check anisotropy (directional variograms)»** („Sprawdź anizotropię (wariogramy kierunkowe)”) jest włączona, GeoArchaeo oblicza również wariogramy w kierunkach **0°, 45°, 90° i 135°** (kąty mierzone od wschodu przeciwnie do ruchu wskazówek zegara, tolerancja ±22,5°). Nugget i sill pozostają takie jak w wariogramie ogólnym; dla każdego kierunku estymowany jest range.

- Jeśli stosunek największego range do najmniejszego przekracza **2**, ramka sygnalizuje anizotropię i kierunek główny (na przykład wzdłuż muru, drogi lub stoku)
- W przeciwnym razie podaje «No relevant anisotropy» („Brak istotnej anizotropii”) wraz z obliczonym stosunkiem
- Przy zbyt małej liczbie par w danym kierunku pojawia się «Not enough pairs for directional variograms.» („Za mało par dla wariogramów kierunkowych.”)

Na wykresie interaktywnym wariogramy kierunkowe są pozycjami legendy początkowo ukrytymi: kliknij 0°, 45°, 90° lub 135°, aby je wyświetlić (w podglądzie statycznym są zawsze rysowane). Kriging w panelu używa modelu dookólnego (omnidirectional): anizotropia służy do interpretacji.

---

## Zakładka Kriging

Zakładka **Kriging** — «3. Ordinary kriging» („3. Kriging zwyczajny”) — interpoluje wartości na regularnej siatce z użyciem wariogramu, tworzy również mapę niepewności i dodaje rastry do projektu.

### Kriging zwyczajny

Panel wykonuje **kriging zwyczajny** (stała, lecz nieznana średnia lokalna), odpowiedni dla większości danych archeologicznych. Dla każdej komórki używa **20 najbliższych punktów**, znalezionych za pomocą KD-tree; tej liczby nie można zmienić w panelu. Co-kriging, kriging czasoprzestrzenny i kriging blokowy dla bardzo dużych zbiorów danych istnieją tylko jako algorytmy Processing samodzielnej wtyczki GeoArchaeo i nie są dostępne w PyArchInit.

### Uruchamianie krigingu

1. Otwórz zakładkę **Kriging** i przeczytaj wiersz stanu wariogramu (zob. niżej); przycisk **«← Go to Variogram»** („← Przejdź do wariogramu”) prowadzi z powrotem do poprzedniej zakładki
2. Ustaw **«Cell size:»** („Rozmiar komórki:”), czyli rozmiar komórki w jednostkach CRS: panel proponuje około 100 komórek na dłuższym boku warstwy i pokazuje poniżej wynikową siatkę («Grid: … × … = … cells» — „Siatka: … × … = … komórek”)
3. Pozostaw włączoną opcję **«Use the calculated variogram»** („Użyj obliczonego wariogramu”), aby użyć wariogramu z poprzedniej zakładki; jeśli jest wyłączona, wariogram jest estymowany automatycznie
4. Pozostaw włączoną opcję **«Also create the uncertainty raster (std. deviation)»** („Utwórz także raster niepewności (odch. standardowe)”), jeśli potrzebujesz mapy niepewności
5. Kliknij **«Run kriging»** („Uruchom kriging”): pasek postępu pokazuje procenty, a **«Cancel»** („Anuluj”) przerywa obliczenia

Wiersz stanu może wskazywać:

- «Variogram available: …, range … ✓» („Wariogram dostępny: …, range … ✓”): używany jest wariogram obliczony dla tej samej warstwy i pola
- «No variogram calculated: it will be estimated automatically (spherical model).» („Nie obliczono wariogramu: zostanie oszacowany automatycznie (model sferyczny).”)
- «The variogram was calculated on another layer/field: it will be recalculated.» („Wariogram obliczono dla innej warstwy/pola: zostanie obliczony ponownie.”) (również w tym przypadku z automatyczną estymacją)

> **Siatka**: siatka obejmuje zasięg warstwy punktowej i jest ograniczona do **500 komórek na bok**. Jeśli wybrana rozdzielczość jest zbyt drobna, rozmiar komórki zostaje automatycznie zwiększony, a wiersz siatki to sygnalizuje («minimum cell size … (max 500 cells per side)» — „minimalny rozmiar komórki … (maks. 500 komórek na bok)”). Powyżej **40 000 komórek** wiersz staje się pomarańczowy, a przy uruchomieniu panel prosi o potwierdzenie, ponieważ obliczenia mogą potrwać kilka minut.

<!-- IMAGE: Raster del kriging e metriche di cross-validation -->
> **Rys. 7**: Rastry estymacji i niepewności na mapie wraz z ramką wyników i walidacją krzyżową

### Wyniki krigingu

Kriging dodaje do projektu dwa rastry GeoTIFF w CRS warstwy punktowej:

| Warstwa | Zawartość | Styl |
|-------|-----------|-------|
| `Kriging_<campo>` | Wartość estymowana w każdej komórce | Rampa kolorów od niebieskiego przez żółty do czerwonego; widoczna |
| `Kriging_<campo>_incertezza` | Odchylenie standardowe estymacji (niepewność) | Rampa od jasnożółtego do czerwonego; dodana na górze listy warstw, ale ukryta |

Gdy panel działa po angielsku, drugi raster nazywa się `Kriging_<campo>_uncertainty` (`<campo>` oznacza nazwę pola). Pliki są zapisywane w **folderze tymczasowym**: aby je zachować, wyeksportuj je z menu kontekstowego warstwy (**Eksportuj**).

Ramka wyników podsumowuje użyte punkty, wymiary siatki, rozdzielczość, model i range; wykres pokazuje mapę wartości estymowanych i mapę niepewności z nałożonymi punktami próbek.

### Walidacja krzyżowa leave-one-out

Po krigingu GeoArchaeo wykonuje **walidację krzyżową leave-one-out**: każdy punkt jest usuwany i ponownie estymowany na podstawie pozostałych (w większych zbiorach danych na maksymalnie 200 losowo wybranych punktach). Miary pojawiają się w ramce wyników:

| Miara | Znaczenie | Pożądana wartość |
|---------|-------------|---------------------|
| **RMSE** | Typowy błąd estymacji | Jak najniższa, w odniesieniu do odchylenia standardowego danych |
| **MAE** (średni błąd bezwzględny) | Średni błąd w wartości bezwzględnej | Jak najniższa |
| **ME** (błąd średni, obciążenie) | Systematyczne zawyżanie lub zaniżanie | Bliska 0 |
| **R²** (udział wyjaśnionej wariancji) | Zdolność predykcyjna | Od 0,5 w górę dobra, poniżej 0,2 niska |
| **MSDR** (błąd standaryzowany) | Realizm oszacowanej niepewności | Około 1; powyżej 1,5 niepewność niedoszacowana, poniżej 0,5 przeszacowana |

Panel dodaje słowną ocenę zdolności predykcyjnej (dobra, umiarkowana lub niska) oraz, gdy to potrzebne, ocenę MSDR.

> **Uwaga**: kriging jest wykonywany w **wątku w tle**, więc QGIS pozostaje używalny podczas obliczeń; pasek postępu pokazuje stan przetwarzania.

---

## Zakładka Wzorce (ML)

Zakładka **Patterns (ML)** (Wzorce (ML)) — «4. Pattern recognition (machine learning)» („4. Rozpoznawanie wzorców (uczenie maszynowe)”) — grupuje punkty według położenia i atrybutów liczbowych albo wskazuje anomalie, a następnie tworzy warstwę z etykietą każdego punktu.

### Dostępne metody

| Metoda (pozycja listy rozwijanej) | Co robi | Parametry |
|-----------------------------|---------|-----------|
| **«K-Means – groups by similarity»** („K-Means – grupy według podobieństwa”) | Dzieli punkty na K grup podobnych pod względem położenia i atrybutów | **«Number of groups (0 = automatic):»** („Liczba grup (0 = automatycznie):”); przy 0 liczba jest dobierana na podstawie liczby punktów (od 2 do 5) |
| **«DBSCAN – groups by density (also finds isolated points)»** („DBSCAN – grupy według gęstości (znajduje też punkty izolowane)”) | Znajduje grupy według gęstości bez ustalania ich liczby; punkty izolowane tworzą grupę «Isolated / noise» („Izolowane / szum”) | Automatyczne |
| **«Isolation Forest – anomaly detection»** („Isolation Forest – wykrywanie anomalii”) | Oznacza jako «Anomaly» („Anomalia”) około 10% punktów najbardziej odbiegających od pozostałych; reszta to «Normal» („Normalny”) | Automatyczne |

### Uruchamianie

1. Otwórz zakładkę **Patterns (ML)** (Wzorce (ML))
2. Na liście **«Point layers to analyse (one or more):»** („Warstwy punktowe do analizy (jedna lub więcej):”) zaznacz jedną lub więcej warstw punktowych (jeśli na liście nic nie jest zaznaczone, wstępnie zaznaczana jest warstwa wejściowa)
3. Wybierz **«Method:»** („Metoda:”)
4. Tylko dla K-Means ustaw **«Number of groups (0 = automatic):»** („Liczba grup (0 = automatycznie):”)
5. Kliknij **«Run pattern recognition»** („Uruchom rozpoznawanie wzorców”)

Analizowanymi zmiennymi są **współrzędne X i Y** oraz **wszystkie pola liczbowe** zaznaczonych warstw, po standaryzacji; brakujące wartości są zastępowane średnią pola. Nie jest używane wyłącznie pole wartości wybrane u góry: uwzględniane są wszystkie pola liczbowe, w tym identyfikatory i numery porządkowe, więc jeśli zniekształcają one grupy, lepiej przeanalizować kopię warstwy zawierającą tylko przydatne pola. Analizując kilka warstw razem, najlepiej, by miały te same pola liczbowe w tej samej kolejności i ten sam CRS (utworzona warstwa używa CRS pierwszej zaznaczonej warstwy).

<!-- IMAGE: Scheda Pattern (ML) con il layer dei gruppi -->
> **Rys. 8**: Zakładka Wzorce (ML) z wykresem grup i warstwą `Gruppi_ML` na mapie

### Wyniki

- Ramka wyników podaje metodę, liczbę grup i liczbę punktów w każdej z nich (na przykład «Group A (n=42)» — „Grupa A (n=42)”)
- Wykres pokazuje punkty na płaszczyźnie dwóch pierwszych składowych głównych (PC1, PC2) zmiennych, pokolorowane według grup
- Tworzona jest tymczasowa warstwa punktowa `Gruppi_ML` (K-Means, DBSCAN) albo `Anomalie_ML` (Isolation Forest) z legendą według kategorii: szare punkty izolowane, czerwone i większe anomalie; gdy panel działa po angielsku, nazwy to `ML_groups` i `ML_anomalies`

| Pole | Zawartość |
|-------|-----------|
| `cluster_id` | Numer grupy (-1 = punkty izolowane w DBSCAN; 1 = anomalia i 0 = normalny w Isolation Forest) |
| `cluster_name` | Czytelna nazwa, na przykład «Group A (n=42)», «Isolated / noise (n=5)», «Anomaly (n=12)» („Grupa A (n=42)”, „Izolowane / szum (n=5)”, „Anomalia (n=12)”) |
| `cluster_size` | Liczba punktów w grupie |
| `method` | Użyta metoda |
| `x_coord`, `y_coord` | Współrzędne punktu |

### Klasyfikacja nadzorowana

Pod wyborem metody panel przypomina, że klasyfikacja nadzorowana (Random Forest z polem etykiet) znajduje się w **Processing → GeoArchaeo**. Ten algorytm należy do samodzielnej wtyczki GeoArchaeo: w PyArchInit dostawca (provider) Processing GeoArchaeo nie jest rejestrowany, więc Random Forest nie jest dostępny. Aby z niego korzystać, potrzebujesz osobnej wtyczki GeoArchaeo.

---

## Zakładka Próbkowanie

Zakładka **Sampling** (Próbkowanie) — «5. New sampling locations» („5. Nowe punkty próbkowania”) — podpowiada, gdzie w przyszłości pobierać próbki lub kopać, na podstawie istniejących punktów, i tworzy warstwę z proponowanymi punktami.

### Kryteria próbkowania

| Kryterium (pozycja listy rozwijanej) | Jak wybiera punkty | Kiedy go używać |
|-------------------------------|----------------------|---------------|
| **«Coverage (maximin)»** („Pokrycie (maximin)”) | Każdy nowy punkt leży jak najdalej od wszystkich pozostałych | Równomierne wypełnianie luk |
| **«Uncertainty reduction (kriging variance)»** („Redukcja niepewności (wariancja krigingu)”) | Każdy nowy punkt trafia tam, gdzie wariancja krigingu jest największa | Zmniejszenie błędu krigingu tam, gdzie jest największy |
| **«Stratified grid»** („Siatka warstwowa”) | Jedna pozycja na komórkę regularnej siatki, z niewielkim losowym przesunięciem | Regularne pokrycie określonego obszaru |
| **«Adaptive (sparser areas)»** („Adaptacyjne (obszary rzadsze)”) | Losowanie z większym prawdopodobieństwem tam, gdzie jest mało punktów | Faworyzowanie słabiej opróbowanych stref przy zachowaniu składnika losowego |

Kryterium «Uncertainty reduction» („Redukcja niepewności”) używa obliczonego wariogramu, jeśli dotyczy on tej samej warstwy i pola oraz jeśli w zakładce Kriging włączona jest opcja «Use the calculated variogram» („Użyj obliczonego wariogramu”); w przeciwnym razie używa ogólnego modelu opartego na typowej odległości między punktami.

### Projektowanie próbkowania

1. Sprawdź **«Existing points:»** („Istniejące punkty:”): to warstwa wybrana u góry w grupie «Input data» („Dane wejściowe”) (do próbkowania pole liczbowe nie jest potrzebne)
2. Opcjonalnie: w **«Study area (polygon, optional):»** („Obszar badań (poligon, opcjonalnie):”) wybierz warstwę poligonową; wszystkie jej poligony są scalane i przeliczane do CRS punktów, nawet jeśli warstwa jest w innym CRS
3. Ustaw **«New points to propose:»** („Liczba nowych punktów do zaproponowania:”) (od 1 do 500, domyślnie 10)
4. Wybierz **«Criterion:»** („Kryterium:”): pod listą rozwijaną pojawia się jego opis
5. Kliknij **«Calculate new points»** („Oblicz nowe punkty”)

Bez obszaru badań punkty są wyszukiwane w prostokącie obejmującym istniejące punkty, poszerzonym o 20% z każdej strony.

<!-- IMAGE: Nuovi punti di campionamento proposti -->
> **Rys. 9**: Nowe punkty próbkowania (żółte gwiazdki) zaproponowane wewnątrz obszaru badań

### Wyniki próbkowania

- Ramka wyników podaje, ile punktów zaproponowano i według jakiego kryterium; pod nią tabela «Coordinates of the proposed points:» („Współrzędne proponowanych punktów:”) zawiera numer, X i Y
- Tworzona jest tymczasowa warstwa punktowa `Nuovi_punti_campionamento` (`New_sampling_points`, gdy panel działa po angielsku) z symbolem żółtej gwiazdki i polami `point_id`, `x_coord`, `y_coord` oraz `type` (wartość `suggested`)

---

## Zakładka Raport

Zakładka **Report** (Raport) — «6. Report» („6. Raport”) — zbiera w jednym dokumencie analizy wykonane w tej sesji: statystyki, interaktywne wykresy, parametry i walidację.

### Zawartość raportu

W grupie **«Sections to include»** („Sekcje do uwzględnienia”) każda sekcja jest oznaczona jako «available» („dostępna”) albo «not yet calculated» („jeszcze nie obliczona”); sekcji nieobliczonych nie można wybrać.

| Sekcja | Zawartość |
|---------|-----------|
| **Statystyki opisowe** | Warstwa i pole, tabela statystyk z interpretacją słowną, histogram |
| **Wariogram** | Model, nugget, sill, range, RMSE, maksymalna odległość, interpretacja, wykres |
| **Kriging i walidacja krzyżowa** | Metoda, rozdzielczość, wymiary siatki, miary walidacji krzyżowej, wykres |
| **Rozpoznawanie wzorców** | Przeanalizowane warstwy, grupy z liczbą punktów, wykres |
| **Nowe punkty próbkowania** | Kryterium, warstwa, tabela współrzędnych |

Każda sekcja zawiera **ostatnią** analizę danego typu wykonaną w sesji.

### Generowanie raportu

1. Wykonaj wybrane analizy w pozostałych zakładkach
2. Otwórz zakładkę **Report** (Raport) i pozostaw zaznaczone sekcje do uwzględnienia (domyślnie są zaznaczone)
3. Kliknij **«Save HTML report»** („Zapisz raport HTML”) albo **«Save PDF report»** („Zapisz raport PDF”) i wybierz nazwę pliku

Przy zapisie panel pokazuje też podgląd raportu bez wykresów; uwaga «Preview: the interactive charts are included in the saved HTML file.» („Podgląd: interaktywne wykresy są zawarte w zapisanym pliku HTML.”) przypomina, gdzie się znajdują.


<!-- IMAGE: Report HTML di GeoArchaeo aperto nel browser -->
> **Rys. 10**: Raport HTML GeoArchaeo z interaktywnymi wykresami, otwarty w przeglądarce

### Eksport

| Format | Zawartość | Uwagi |
|---------|-----------|------|
| **HTML** (`geoarchaeo_report.html`) | Tekst, tabele i **interaktywne wykresy** | Plik jest samodzielny (biblioteka wykresów jest dołączona, działa również bez sieci) i od razu otwiera się w przeglądarce |
| **PDF** (`geoarchaeo_report.pdf`) | Tekst i tabele, **bez wykresów** | Jeśli PDF nie zostanie utworzony, zapisz raport HTML i wydrukuj go do PDF z przeglądarki |

Jeśli nie wykonano żadnej analizy, pojawia się «No analysis available: run at least one analysis first.» („Brak dostępnych analiz: najpierw wykonaj co najmniej jedną analizę.”); jeśli nie zaznaczono żadnej sekcji — «Select at least one section» („Zaznacz co najmniej jedną sekcję”).

---

## Praktyczny przepływ pracy

Pełny przykład z użyciem danych przykładowych dołączonych do modułu.

### Krok 1: Przygotowanie danych

1. Otwórz GeoArchaeo z paska narzędzi PyArchInit
2. Kliknij **«Load example data»** („Wczytaj dane przykładowe”) i potwierdź przyciskiem **OK** (zostaną wczytane pliki GeoPackage i GeoJSON)
3. W grupie «Input data» („Dane wejściowe”) wybierz warstwę `villa_ceramica` i pole `ceramic_count`
4. Sprawdź podsumowanie: 500 prawidłowych punktów z 500, CRS EPSG:32633

### Krok 2: Eksploracja danych

1. Zakładka **Data** (Dane) → **«Calculate statistics»** („Oblicz statystyki”)
2. Odczytaj asymetrię i wartości odstające; przy silnej asymetrii prawostronnej rozważ transformację logarytmiczną

### Krok 3: Analiza wariogramu

1. Zakładka **Variogram** (Wariogram) → **«Auto»** dla maksymalnej odległości, model **«Spherical (recommended)»** („Sferyczny (zalecany)”) → **«Calculate variogram»** („Oblicz wariogram”)
2. Powtórz z modelem **«Exponential»** („Wykładniczy”) i porównaj RMSE dopasowania
3. Opcjonalnie: oblicz ponownie z opcją **«Check anisotropy (directional variograms)»** („Sprawdź anizotropię (wariogramy kierunkowe)”)
4. Na koniec ponownie oblicz wybrany model i zanotuj nugget, sill i range

### Krok 4: Interpolacja

1. Zakładka **Kriging**: sprawdź wiersz «Variogram available … ✓» („Wariogram dostępny … ✓”)
2. Pozostaw proponowaną rozdzielczość albo ustaw 1 (metr)
3. **«Run kriging»** („Uruchom kriging”)
4. Przeanalizuj rastry `Kriging_ceramic_count` i `Kriging_ceramic_count_incertezza` (przy panelu po angielsku `Kriging_ceramic_count_uncertainty`) oraz wartości R² i MSDR

### Krok 5: Wzorce i próbkowanie (opcjonalnie)

1. Zakładka **Patterns (ML)** (Wzorce (ML)): na liście pozostaw zaznaczoną tylko warstwę `necropoli`, metoda DBSCAN → **«Run pattern recognition»** („Uruchom rozpoznawanie wzorców”); warstwa `Gruppi_ML` pokazuje grupy grobów i punkty izolowane
2. U góry wybierz warstwę `ricognizione_survey` (pole `densita_mq`); zakładka **Sampling** (Próbkowanie): obszar badań `area_studio`, 10 punktów, kryterium «Coverage (maximin)» („Pokrycie (maximin)”) → **«Calculate new points»** („Oblicz nowe punkty”)

### Krok 6: Raport

1. Zakładka **Report** (Raport): pozostaw zaznaczone dostępne sekcje
2. **«Save HTML report»** („Zapisz raport HTML”): raport otworzy się w przeglądarce z interaktywnymi wykresami
3. Wyeksportuj rastry i warstwy tymczasowe, które chcesz zachować

---

## Rozwiązywanie problemów

### Typowe problemy

| Problem | Przyczyna | Rozwiązanie |
|----------|-------|-----------|
| «No point layer in the project: load one or use the example data.» („Brak warstwy punktowej w projekcie: wczytaj jakąś albo użyj danych przykładowych.”) | W projekcie nie ma warstw punktowych | Dodaj warstwę punktową lub użyj **«Load example data»** („Wczytaj dane przykładowe”) |
| «The layer has no numeric fields…» („Warstwa nie ma pól liczbowych…”) | Pole do analizy jest typu tekstowego | Przekonwertuj je na liczbę w Kalkulatorze pól |
| «At least 5 points with a valid value are required (found …)» („Potrzeba co najmniej 5 punktów z prawidłową wartością (znaleziono …)”) | Zbyt wiele wartości NULL lub nieliczbowych | Sprawdź tabelę atrybutów lub wybierz inne pole |
| Ostrzeżenie «geographic CRS (degrees)» („geograficzny CRS (stopnie)”) | Warstwa nie jest w odwzorowanym CRS | Przelicz warstwę, na przykład do UTM, i powtórz analizę |
| Błąd «No point pairs within the maximum distance…» („Brak par punktów w obrębie maksymalnej odległości…”) | Zbyt mała maksymalna odległość wariogramu | Zwiększ **«Maximum distance:»** („Maksymalna odległość:”) lub użyj **«Auto»** |
| «Not enough pairs for directional variograms.» („Za mało par dla wariogramów kierunkowych.”) | Zbyt mało par w danym kierunku | Zwiększ maksymalną odległość lub zrezygnuj ze sprawdzania anizotropii |
| Wolny kriging, prośba o potwierdzenie lub «Out of memory: increase the cell size.» („Za mało pamięci: zwiększ rozmiar komórki.”) | Siatka ma zbyt wiele komórek | Zwiększ **«Cell size:»** („Rozmiar komórki:”) |
| Niskie R² w walidacji krzyżowej | Słaba korelacja przestrzenna lub zbyt duży szum | Traktuj mapę tylko orientacyjnie i sprawdź raster niepewności |
| DBSCAN umieszcza prawie wszystkie punkty w grupie «Isolated / noise» („Izolowane / szum”) | Jednolita gęstość lub zbyt wiele zmiennych | Spróbuj K-Means lub ogranicz liczbę pól liczbowych |
| «Machine Learning features not available. Please install scikit-learn.» | Brak scikit-learn | Zainstaluj scikit-learn w środowisku Pythona QGIS |
| «Plotly visualization not available. Please install plotly.» | Brak Plotly | Zainstaluj plotly w środowisku Pythona QGIS |
| Wykres tylko jako statyczny obraz | QtWebEngine niedostępny | Użyj **«Open interactive chart in browser»** („Otwórz interaktywny wykres w przeglądarce”) |
| «Cannot create the PDF…» („Nie można utworzyć pliku PDF…”) | Błąd podczas drukowania PDF | Zapisz raport HTML i wydrukuj go z przeglądarki |
| Panel niewidoczny | Panel został zamknięty | Otwórz go ponownie z paska narzędzi lub z menu pyArchInit: wyniki sesji nadal tam są |

### Częste błędy

- **«An analysis is already running: wait for it to finish or cancel it.»** („Analiza już trwa: poczekaj, aż się zakończy, albo ją anuluj.”): poczekaj na koniec obliczeń lub naciśnij «Cancel» („Anuluj”)
- **«Analysis cancelled»** („Analiza anulowana”): analiza została przerwana przyciskiem «Cancel» („Anuluj”) i nie dała wyników
- **«Select at least one layer»** („Zaznacz co najmniej jedną warstwę”) (zakładka Wzorce): zaznacz co najmniej jedną warstwę na liście
- **«Select the existing points layer (above)»** („Wybierz warstwę istniejących punktów (u góry)”) (zakładka Próbkowanie): wybierz warstwę w grupie «Input data» („Dane wejściowe”)
- **«Select a point layer and a numeric field (at the top of the panel)»** („Wybierz warstwę punktową i pole liczbowe (u góry panelu)”): uzupełnij wybór w grupie «Input data» („Dane wejściowe”)

### Wydajność

- Analizy działają w **wątku w tle**: QGIS pozostaje używalny, a obliczenia można anulować
- Wariogram używa maksymalnie 3000 punktów (losowa podpróba), walidacja krzyżowa maksymalnie 200
- Kriging używa 20 punktów najbliższych każdej komórce: czas zależy przede wszystkim od liczby komórek
- Siatka jest ograniczona do 500 × 500 komórek; powyżej 40 000 komórek panel prosi o potwierdzenie
- Przy dużych zbiorach danych (na przykład 4800 punktów `geofisica_survey`) zwiększ rozmiar komórki

---

## Uwagi techniczne

### Wersja i pochodzenie

- Moduł `modules/geoarchaeo/` jest zgodny z **GeoArchaeo 1.3.1**, samodzielną wtyczką autorstwa Enzo Cocca (github.com/enzococca/GeoArchaeo)
- W PyArchInit zintegrowany jest wyłącznie panel: dostawca Processing GeoArchaeo (co-kriging, kriging czasoprzestrzenny, kriging blokowy, analiza kompozycyjna, Random Forest) **nie** jest rejestrowany
- Moduł jest zgodny z QGIS 3 (Qt5) i QGIS 4 (Qt6)

### Zależności

| Biblioteka | Zastosowanie |
|----------|----------|
| **NumPy** | Obliczenia numeryczne |
| **SciPy** | Dopasowanie modeli wariogramu, wyszukiwanie sąsiadów (KD-tree), statystyki |
| **scikit-learn** | K-Means, DBSCAN, Isolation Forest, składowe główne (wymagana w zakładce Wzorce) |
| **Plotly** | Interaktywne wykresy w panelu i w raporcie HTML |
| **Matplotlib** | Statyczne podglądy wykresów, gdy QtWebEngine jest niedostępny |
| **QtWebEngine** (opcjonalnie) | Interaktywne wykresy bezpośrednio w panelu |
| **threadpoolctl** (opcjonalnie) | Ogranicza wątki obliczeniowe podczas analiz w tle |
| **GDAL** | Zapis rastrów GeoTIFF (dołączony do QGIS) |

### Układy odniesienia

- Odległości (maksymalna odległość, range, rozmiar komórki) są wyrażone w **jednostkach CRS warstwy punktowej**
- Używaj **odwzorowanego CRS** w metrach: przy geograficznym CRS podsumowanie wyświetla ostrzeżenie, a wariogram i kriging proszą o potwierdzenie
- Rastry krigingu i utworzone warstwy używają CRS warstwy punktowej (w zakładce Wzorce — CRS pierwszej zaznaczonej warstwy)
- Obszar badań jest automatycznie przeliczany do CRS punktów

### Tworzone warstwy i pliki

| Produkt | Typ | Gdzie się znajduje |
|----------|------|---------------|
| `Kriging_<campo>`, `Kriging_<campo>_incertezza` | Raster GeoTIFF (kompresja LZW) | Systemowy folder tymczasowy |
| `Gruppi_ML` / `Anomalie_ML` | Tymczasowa warstwa punktowa (w pamięci) | Tylko w otwartym projekcie |
| `Nuovi_punti_campionamento` | Tymczasowa warstwa punktowa (w pamięci) | Tylko w otwartym projekcie |
| Raport | HTML lub PDF | Ścieżka wybrana przy zapisie |

Rastry i warstwy tymczasowe trzeba wyeksportować (menu kontekstowe warstwy → **Eksportuj**), aby nie utracić ich po zamknięciu projektu. Nazwy warstw zależą od języka panelu w chwili obliczeń.

### Ustawienia

- Język panelu jest zapisywany w ustawieniach QGIS (klucz `GeoArchaeo/language`)
- Wyniki pozostają w pamięci, dopóki QGIS jest otwarty: zamknięcie panelu ich nie usuwa

---

> **Uwaga**: GeoArchaeo jest stale rozwijany. Aby zgłosić błąd lub zaproponować ulepszenie, skorzystaj z systemu zgłoszeń (issue tracking) projektu PyArchInit na GitHubie.
