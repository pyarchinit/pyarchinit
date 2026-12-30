# PyArchInit - Karta JS/JSM (jednostka stratygraficzna)

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Podstawowe pojęcia](#podstawowe-pojęcia)
3. [Otwieranie karty](#otwieranie-karty)
4. [Interfejs ogólny](#interfejs-ogólny)
5. [Pola identyfikacyjne](#pola-identyfikacyjne)
6. [Zakładka Lokalizacja](#zakładka-lokalizacja)
7. [Zakładka Dane opisowe](#zakładka-dane-opisowe)
8. [Zakładka Periodyzacja](#zakładka-periodyzacja)
9. [Zakładka Relacje stratygraficzne](#zakładka-relacje-stratygraficzne)
10. [Zakładka Dane fizyczne](#zakładka-dane-fizyczne)
11. [Zakładka Dane karty](#zakładka-dane-karty)
12. [Zakładka Pomiary](#zakładka-pomiary)
13. [Zakładka Dokumentacja](#zakładka-dokumentacja)
14. [Zakładka Technika budowlana JSM](#zakładka-technika-budowlana-jsm)
15. [Zakładka Spoiwa JSM](#zakładka-spoiwa-jsm)
16. [Zakładka Media](#zakładka-media)
17. [Zakładka Pomoc - Tool Box](#zakładka-pomoc---tool-box)
18. [Macierz Harrisa](#macierz-harrisa)
19. [Funkcje GIS](#funkcje-gis)
20. [Eksport](#eksport)
21. [Procedura robocza](#procedura-robocza)
22. [Rozwiązywanie problemów](#rozwiązywanie-problemów)

---

## Wprowadzenie

**Karta JS/JSM** (jednostka stratygraficzna / jednostka stratygraficzna muru) to serce dokumentacji archeologicznej w PyArchInit. Jest głównym narzędziem do rejestrowania wszystkich informacji o jednostkach stratygraficznych rozpoznanych podczas wykopalisk.

Karta realizuje zasady **metody stratygraficznej** opracowanej przez Edwarda C. Harrisa i pozwala dokumentować:
- cechy fizyczne każdej warstwy
- relacje stratygraficzne między jednostkami
- chronologię względną i bezwzględną
- powiązaną dokumentację rysunkową i fotograficzną

<!-- VIDEO: Introduzione alla Scheda US -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do karty JS]

---

## Podstawowe pojęcia

### Czym jest jednostka stratygraficzna (JS)

**Jednostka stratygraficzna** to najmniejsza jednostka wykopaliskowa, którą da się wyodrębnić i odróżnić od pozostałych. Może to być:
- **Warstwa**: depozyt ziemi o jednorodnych cechach
- **Interfejs**: powierzchnia styku między warstwami (np. wkop jamy)
- **Element konstrukcyjny**: część budowli

### Typy jednostek

| Typ | Kod | Opis |
|------|--------|-------------|
| US | jednostka stratygraficzna | Warstwa ogólna |
| USM | jednostka stratygraficzna muru | Murowany element konstrukcyjny |
| USVA | pionowa jednostka stratygraficzna A | Pionowa elewacja typu A |
| USVB | pionowa jednostka stratygraficzna B | Pionowa elewacja typu B |
| USVC | pionowa jednostka stratygraficzna C | Pionowa elewacja typu C |
| USD | jednostka stratygraficzna rozbiórki | Warstwa zawaliska/rozbiórki |
| CON | ciosy (Conci) | Bloki architektoniczne |
| VSF | Virtual Stratigraphic Feature | Element wirtualny |
| SF | Stratigraphic Feature | Obiekt stratygraficzny |
| SUS | podjednostka stratygraficzna | Podział JS |
| DOC | dokumentacja | Element dokumentacyjny |

### Relacje stratygraficzne

Relacje stratygraficzne określają zależności czasowe między JS:

| Relacja | Odwrotna | Znaczenie |
|----------|---------|-------------|
| **Przykrywa** | Przykryty przez | JS fizycznie leży na innej |
| **Przecina** | Przecięty przez | JS przerywa/przechodzi przez inną |
| **Wypełnia** | Wypełniony przez | JS wypełnia zagłębienie |
| **Opiera się o** | Jest oparty przez | Relacja oparcia |

<!-- IMMAGINE: Schema rapporti stratigrafici -->
![Relacje stratygraficzne](images/03_scheda_us/01_schema_rapporti.png)
*Rycina 1: Schemat relacji stratygraficznych*

---

## Otwieranie karty

Aby otworzyć Kartę JS:

1. Menu **PyArchInit** → **Archaeological record management** → **SU/WSU**
2. Albo na pasku narzędzi PyArchInit kliknij ikonę **US/USM**

<!-- IMMAGINE: Screenshot menu accesso -->
![Otwieranie Karty JS](images/03_scheda_us/02_menu_scheda_us.png)
*Rycina 2: Otwieranie Karty JS z menu*

<!-- IMMAGINE: Screenshot toolbar -->
![Pasek narzędzi JS](images/03_scheda_us/03_toolbar_us.png)
*Rycina 3: Ikona Karty JS na pasku narzędzi*

---

## Interfejs ogólny

Karta JS jest podzielona na kilka obszarów funkcjonalnych:

<!-- IMMAGINE: Screenshot interfaccia completa con aree numerate -->
![Interfejs JS](images/03_scheda_us/04_interfaccia_completa.png)
*Rycina 4: Pełny interfejs Karty JS*

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | **Pola identyfikacyjne** | Stanowisko, Obszar, JS, Typ, Definicje |
| 2 | **Pasek DBMS** | Nawigacja, zapisywanie, wyszukiwanie |
| 3 | **Zakładki danych** | Tematyczne zakładki z danymi |
| 4 | **Pasek GIS** | Narzędzia wyświetlania mapy |
| 5 | **Zakładka Tool Box** | Narzędzia zaawansowane i macierz |

### Pasek DBMS

Pasek DBMS jest taki sam jak w Karcie stanowiska, z kilkoma dodatkowymi funkcjami:

<!-- IMMAGINE: Screenshot toolbar DBMS US -->
![Pasek DBMS](images/03_scheda_us/05_toolbar_dbms.png)
*Rycina 5: Pasek DBMS Karty JS*

| Przycisk | Funkcja | Opis |
|---------|----------|-------------|
| **New record** | Nowy | Tworzy nową kartę JS |
| **Save** | Zapisz | Zapisuje zmiany |
| **Delete** | Usuń | Usuwa bieżącą kartę |
| **View all** | Pokaż wszystkie | Pokazuje rekordy bieżącego stanowiska |
| **First/Prev/Next/Last** | Nawigacja | Przechodzi między rekordami |
| **new search** | Szukaj | Włącza tryb wyszukiwania |
| **search !!!** | Wykonaj | Wykonuje wyszukiwanie |
| **Order by** | Sortuj | Sortuje rekordy |
| **Report** | Drukuj | Generuje raport PDF |
| **Elenco US/Foto** | Lista | Generuje wykazy |

---

## Pola identyfikacyjne

Pola identyfikacyjne są zawsze widoczne w górnej części karty.

<!-- IMMAGINE: Screenshot campi identificativi -->
![Pola identyfikacyjne](images/03_scheda_us/06_campi_identificativi.png)
*Rycina 6: Pola identyfikacyjne*

### Pola obowiązkowe

| Pole | Opis | Format |
|-------|-------------|---------|
| **Stanowisko** | Nazwa stanowiska archeologicznego | Tekst (z listy rozwijanej) |
| **Obszar** | Numer obszaru wykopaliskowego | Liczba całkowita (1-20) |
| **JS/JSM** | Numer jednostki stratygraficznej | Liczba całkowita |
| **Typ jednostki** | Typ jednostki (US, USM itd.) | Wybór |

### Pola opisowe

| Pole | Opis |
|-------|-------------|
| **Definicja stratygraficzna** | Klasyfikacja stratygraficzna (z tezaurusa) |
| **Definicja interpretacyjna** | Interpretacja funkcjonalna (z tezaurusa) |

### Definicje stratygraficzne (przykłady)

| Definicja | Opis |
|-------------|-------------|
| Warstwa | Depozyt ogólny |
| Wypełnisko | Materiał wypełniający |
| Wkop | Interfejs negatywny |
| Poziom użytkowy | Powierzchnia chodzenia |
| Zawalisko | Materiał z zawaliska |
| Klepisko | Nawierzchnia z ubitej ziemi |

### Definicje interpretacyjne (przykłady)

| Definicja | Opis |
|-------------|-------------|
| Działalność budowlana | Faza budowy |
| Porzucenie | Faza porzucenia |
| Posadzka | Poziom posadzki |
| Mur | Konstrukcja murowana |
| Jama | Celowe wykopanie |
| Niwelacja | Warstwa wyrównawcza |

---

## Zakładka Lokalizacja

Zawiera dane o położeniu w obrębie wykopu.

<!-- IMMAGINE: Screenshot tab localizzazione -->
![Zakładka Lokalizacja](images/03_scheda_us/07_tab_localizzazione.png)
*Rycina 7: Zakładka Lokalizacja*

### Pola lokalizacji

| Pole | Opis | Uwagi |
|-------|-------------|------|
| **Sektor** | Sektor wykopu | Litery A-H lub liczby 1-20 |
| **Ar/Ściana** | Odniesienie przestrzenne | Przy wykopach w siatce |
| **Pomieszczenie** | Numer pomieszczenia | Przy budynkach/strukturach |
| **Sondaż** | Numer sondażu | Przy sondażach kontrolnych |

### Numery katalogowe

| Pole | Opis |
|-------|-------------|
| **Nr kat. ogólny** | Ogólny numer katalogowy |
| **Nr kat. wewnętrzny** | Wewnętrzny numer katalogowy |
| **Nr kat. międzynarodowy** | Kod międzynarodowy |

---

## Zakładka Dane opisowe

Zawiera tekstowy opis jednostki stratygraficznej.

<!-- IMMAGINE: Screenshot tab dati descrittivi -->
![Zakładka Dane opisowe](images/03_scheda_us/08_tab_dati_descrittivi.png)
*Rycina 8: Zakładka Dane opisowe*

### Pola opisowe

| Pole | Opis | Wskazówki |
|-------|-------------|--------------|
| **Opis** | Opis fizyczny JS | Kolor, konsystencja, skład, granice |
| **Interpretacja** | Interpretacja funkcjonalna | Funkcja, sposób powstania, znaczenie |
| **Elementy datujące** | Materiały do datowania | Ceramika, monety, przedmioty datujące |
| **Obserwacje** | Uwagi dodatkowe | Wątpliwości, hipotezy, analogie |

### Jak opisać JS

**Opis fizyczny:**
```
Warstwa ziemi gliniastej, ciemnobrązowej (10YR 3/3),
o zwartej konsystencji, z wtrętami fragmentów ceramiki budowlanej (2-5 cm),
otoczaków wapiennych (1-3 cm) i węgli drzewnych. Granice ostre u góry,
rozmyte u dołu. Miąższość zmienna 15-25 cm.
```

**Interpretacja:**
```
Warstwa porzucenia powstała po ustaniu działalności
w pomieszczeniu. Obecność rozdrobnionego materiału
budowlanego wskazuje na częściowe zawalenie się struktur.
```

---

## Zakładka Periodyzacja

Obsługuje chronologię jednostki stratygraficznej.

<!-- IMMAGINE: Screenshot tab periodizzazione -->
![Zakładka Periodyzacja](images/03_scheda_us/09_tab_periodizzazione.png)
*Rycina 9: Zakładka Periodyzacja*

### Periodyzacja względna

| Pole | Opis |
|-------|-------------|
| **Okres początkowy** | Okres powstania |
| **Faza początkowa** | Faza powstania |
| **Okres końcowy** | Okres zatarcia |
| **Faza końcowa** | Faza zatarcia |

**Uwaga**: Okresy i fazy trzeba najpierw utworzyć w **Karcie periodyzacji**.

### Chronologia bezwzględna

| Pole | Opis |
|-------|-------------|
| **Datowanie** | Data bezwzględna lub przedział |
| **Rok** | Rok wykopalisk |

### Inne pola

| Pole | Opis | Wartości |
|-------|-------------|--------|
| **Działalność** | Rodzaj działalności | Dowolny tekst |
| **Struktura** | Kod powiązanej struktury | Z Karty struktury |
| **Wyeksplorowana** | Stan eksploracji | Tak / Nie |
| **Metoda eksploracji** | Sposób eksploracji | Mechaniczna / Stratygraficzna |

### Pole Struktura - powiązanie z Kartą struktury

Pole **Struktura** pozwala powiązać jedną lub więcej struktur z bieżącą jednostką stratygraficzną. Jest to pole wielokrotnego wyboru (pola wyboru).

#### Jak działa synchronizacja

1. **Najpierw** utwórz struktury w **Karcie struktury**
2. W Karcie struktury wypełnij: **Stanowisko** (to samo co w JS), **Skrót** (np. "MUR"), **Numer** (np. 1)
3. W Karcie JS pole Struktura pokaże dostępne struktury w formacie `SIGLA-NUMERO`

#### Wybieranie struktur

1. Kliknij pole **Struktura**, aby otworzyć menu rozwijane
2. Zaznacz pola wyboru struktur, które chcesz powiązać
3. Możesz wybrać **kilka struktur** naraz
4. Zapisz rekord

#### Usuwanie pojedynczej struktury

1. Kliknij pole **Struktura**, aby otworzyć menu rozwijane
2. **Odznacz** pole wyboru struktury, którą chcesz usunąć
3. Zapisz rekord

#### Usuwanie wszystkich struktur (Wyczyść pole)

1. **Kliknij prawym przyciskiem** pole Struktura
2. Wybierz z menu kontekstowego „**Wyczyść pole Struktura**”
3. Zapisz rekord, aby potwierdzić zmianę

> **Uwaga**: Funkcja „Wyczyść pole” usuwa WSZYSTKIE powiązane struktury. Aby usunąć tylko jedną, użyj pól wyboru.

---

## Zakładka Relacje stratygraficzne

**To najważniejsza zakładka Karty JS.** Określa relacje stratygraficzne z innymi jednostkami.

<!-- IMMAGINE: Screenshot tab rapporti stratigrafici -->
![Zakładka Relacje](images/03_scheda_us/10_tab_rapporti.png)
*Rycina 10: Zakładka Relacje stratygraficzne*

<!-- VIDEO: Come inserire rapporti stratigrafici -->
> **Samouczek wideo**: [Wstaw link do wideo o relacjach stratygraficznych]

### Struktura tabeli relacji

| Kolumna | Opis |
|---------|-------------|
| **Stanowisko** | Stanowisko powiązanej JS |
| **Obszar** | Obszar powiązanej JS |
| **JS** | Numer powiązanej JS |
| **Typ relacji** | Rodzaj relacji |

### Dostępne typy relacji

| Italiano | English | Deutsch | Polski |
|----------|---------|---------|--------|
| Copre | Covers | Liegt über | Przykrywa |
| Coperto da | Covered by | Liegt unter | Przykryty przez |
| Taglia | Cuts | Schneidet | Przecina |
| Tagliato da | Cut by | Geschnitten von | Przecięty przez |
| Riempie | Fills | Verfüllt | Wypełnia |
| Riempito da | Filled by | Verfüllt von | Wypełniony przez |
| Si appoggia a | Abuts | Stützt sich auf | Opiera się o |
| Gli si appoggia | Supports | Wird gestützt von | Jest oparty przez |
| Uguale a (=) | Same as | Gleich | Równy (=) |
| Anteriore (>>) | Earlier | Früher | Wcześniejszy (>>) |
| Posteriore (<<) | Later | Später | Późniejszy (<<) |

### Wprowadzanie relacji

1. Kliknij **+**, aby dodać wiersz
2. Wpisz Stanowisko, Obszar i numer powiązanej JS
3. Wybierz typ relacji
4. Zapisz

<!-- IMMAGINE: Screenshot inserimento rapporto -->
![Wprowadzanie relacji](images/03_scheda_us/11_inserimento_rapporto.png)
*Rycina 11: Wprowadzanie relacji stratygraficznej*

### Przyciski relacji

| Przycisk | Funkcja |
|---------|----------|
| **+** | Dodaj wiersz |
| **-** | Usuń wiersz |
| **Insert or update inverse relat.** | Automatycznie tworzy relację odwrotną |
| **Przejdź do JS** | Przechodzi do wybranej JS |
| **Pokaż macierz** | Wyświetla macierz Harrisa |
| **Fix** | Poprawia błędy w relacjach |

### Podgląd macierzy: macierz u góry, plan u dołu

Przycisk **Pokaż macierz** w zakładce Relacje otwiera podgląd w postaci pliku **PNG** (już nie rysunek Graphviz). Plik zawiera dwie części w jednym obrazie: u góry **macierz s3dgraphy**, u dołu **plan** jednostek. Obraz dopasowuje się do zawartości i jest zapisywany **w tym samym folderze co eksport**.

Podgląd respektuje **zastosowany filtr**: jeśli po wyszukiwaniu karta pokazuje tylko JS od 1 do 10, na rysunku pojawią się tylko one, a nie całe stanowisko. Plan rysuje geometrie z `pyunitastratigrafiche`, `pyunitastratigrafiche_usm` oraz punkty wysokościowe.

**Etykiety planu.** Każda jednostka ma swój numer **w kółku**. Gdy dwie etykiety by się nakładały, QGIS **przesuwa** jedną z nich i rysuje **linię odnośnika** do jednostki, do której należy — tak samo jak w atlasie Time Managera. Numer nigdy nie znika: jeśli nie ma dobrego miejsca, trafia w gorsze, ale pozostaje czytelny.

### Automatyczne relacje odwrotne

Gdy wprowadzasz relację, możesz automatycznie utworzyć relację odwrotną:

| Jeśli wpiszesz | Zostanie utworzone |
|--------------|--------------|
| JS 1 **przykrywa** JS 2 | JS 2 **przykryta przez** JS 1 |
| JS 1 **przecina** JS 2 | JS 2 **przecięta przez** JS 1 |
| JS 1 **wypełnia** JS 2 | JS 2 **wypełniona przez** JS 1 |

### Kontrola relacji

Przycisk **Check rapporti** sprawdza spójność relacji:
- wykrywa brakujące relacje
- znajduje niespójności
- zgłasza błędy logiczne

<!-- IMMAGINE: Screenshot controllo rapporti -->
![Kontrola relacji](images/03_scheda_us/12_controllo_rapporti.png)
*Rycina 12: Wynik kontroli relacji*

### Obszar i stanowisko w relacjach (Ctrl+U)

Relację zapisuje się w czterech kolumnach: **relacja, JS, obszar, stanowisko**. Wiele kart — tych starych i tych importowanych — ma tylko dwie pierwsze: w przykładowej bazie danych to 1683 wpisy na 1871. Przycisk **Uzupełnij obszar/stanowisko w relacjach** (skrót **Ctrl+U**) w zakładce Relacje stratygraficzne uzupełnia za jednym razem obie brakujące kolumny we wszystkich kartach stanowiska.

Wpisywany obszar to obszar **powiązanej jednostki**, a nie karty:

- jeśli powiązana jednostka istnieje w obszarze karty, to właśnie ten (na wykopie z jednym obszarem zawsze tak jest);
- jeśli istnieje **tylko** w innym obszarze, wpisywany jest ten inny: JS 60 z obszaru 1, która «Copre 61» (przykrywa 61), przy JS 61 występującej tylko w obszarze 2, dostaje obszar 2;
- już wpisany obszar, który wskazuje istniejącą kartę, **nie jest zmieniany**;
- gdy obszaru nie da się ustalić — powiązana jednostka istnieje w kilku obszarach i żaden nie jest obszarem karty albo nie istnieje w żadnym obszarze stanowiska — kolumna **pozostaje pusta**, a komunikat wymienia JS do poprawienia ręcznie. Żaden obszar nie jest wymyślany.

Wiersze rozpoczęte i niedokończone (typ relacji wpisany, a numer JS jeszcze nie) nie są usuwane.

### Puste wiersze w relacjach (naprawa)

We wcześniejszych wersjach (do 4.9.9 oraz w wersjach 5.x sprzed sierpnia 2026) tabela **Relacje stratygraficzne** **pierwszego rekordu w bazie** (zwykle JS 1) mogła gromadzić całkowicie puste wiersze `['', '', '', '']`: przy każdym otwarciu karty lub zapisie nowego rekordu tabela nie była w pełni czyszczona przed ponownym wczytaniem, a pozostałe wiersze zapisywały się po kliknięciu **OK** w komunikacie „Rekord został zmieniony. Czy chcesz zapisać?”. Liczba wierszy rosła mniej więcej trzykrotnie w każdej sesji (do dziesiątek tysięcy), co bardzo spowalniało otwieranie karty; prawdziwe relacje nie ginęły, ale lądowały na samym dole tabeli. Od tego wydania problem jest rozwiązany: tabela jest w całości czyszczona przy ponownym wczytaniu, a całkowicie puste wiersze nigdy nie są zapisywane (nawet wiersz dodany przyciskiem **+** i pozostawiony pusty).

Aby oczyścić bazę, której to już dotyczy, użyj specjalnej pozycji menu:

1. `Wtyczki → pyArchInit → Migracje → Napraw puste relacje (wiersze ['', '', '', ''])`
2. Narzędzie analizuje podłączoną bazę danych w trybie tylko do odczytu i pokazuje **podgląd** z liczbą znalezionych rekordów i pustych wierszy (np. „JS 1 relacje: 78676 → 2 wiersze”)
3. Potwierdź: tworzona jest **automatyczna kopia zapasowa** (kopia pliku SQLite obok oryginału albo `pg_dump` dla PostgreSQL w `~/pyarchinit_5/pyarchinit_DB_folder/_pga_backups`)
4. Usuwane są **tylko** całkowicie puste wiersze; na koniec pojawia się podsumowanie
5. Otwórz ponownie Kartę JS, aby zobaczyć oczyszczone relacje

Narzędzie jest idempotentne: jeśli baza jest już czysta, zgłasza „Relacje już oczyszczone”. Wypełnione relacje nigdy nie są zmieniane, a rekordy już zanieczyszczone same się poprawiają także przy następnym zapisie z karty.

> **Użytkownicy zaawansowani (CLI)**: `python3 scripts/migrations/2026_08_rapporti_blank_rows.py --dry-run --db <file.sqlite>` dla podglądu, potem `--apply`, aby zastosować zmiany (dla PostgreSQL użyj `--conn-str <postgresql://...>`).

<!-- IMMAGINE: Anteprima riparazione rapporti vuoti -->
![Napraw puste relacje](images/03_scheda_us/34_ripara_rapporti_vuoti.png)
*Rycina 34: Podgląd naprawy pustych relacji*

### Kody USVA/USVB/USVC w relacjach (ujednolicenie słownika)

Słownik jednostek pionowych został uporządkowany: **USVA i USVB stają się USVs** (wirtualna jednostka strukturalna), a **USVC staje się USVn** (wirtualna jednostka niestrukturalna). Pozycja menu wykonująca konwersję już istniała, ale poprawiała tylko pole **Typ jednostki**: w zakładce **Relacje stratygraficzne** nadal widniało «USVA 104» obok jednostki, która była już USVs.

Od tego wydania migracja **przepisuje również relacje**:

1. `Wtyczki → pyArchInit → Migracje → Ujednolij słownik JS (USVA/USVB→USVs, USVC→USVn)`
2. Wybierz plik bazy danych (`.sqlite`)
3. Pojawia się **plan**: ile jednostek ma każdy stary kod, ile wpisów trzeba przepisać w kolumnach `rapporti` i `rapporti2`, ile komórek jest nieczytelnych. Okno mówi wprost, że migracja zmienia typ jednostki **oraz** stare kody w relacjach, a nieczytelne komórki pozostają nietknięte
4. Potwierdź: przed zapisem tworzona jest **automatyczna kopia zapasowa** bazy danych
5. Otwórz ponownie Kartę JS: kody w relacjach są ujednolicone

Narzędzie jest idempotentne: przy drugim przebiegu plan pokazuje same zera. Komórka relacji, której nie da się odczytać, nie jest przepisywana w połowie — pozostaje bez zmian i jest liczona osobno, dzięki czemu wiesz, ile ich jest, i możesz je sprawdzić ręcznie.

---

## Zakładka Relacje dla Extended Matrix

Zakładka przeznaczona do zaawansowanej obsługi relacji na potrzeby Extended Matrix.

<!-- IMMAGINE: Screenshot tab EM -->
![Zakładka EM](images/03_scheda_us/13_tab_em.png)
*Rycina 13: Zakładka Relacje dla Extended Matrix*

Ta zakładka pozwala dodać do każdej relacji dodatkowe informacje:
- typ jednostki
- definicję interpretacyjną
- periodyzację

---

## Zakładka Dane fizyczne

Opisuje cechy fizyczne jednostki stratygraficznej.

<!-- IMMAGINE: Screenshot tab dati fisici -->
![Zakładka Dane fizyczne](images/03_scheda_us/14_tab_dati_fisici.png)
*Rycina 14: Zakładka Dane fizyczne*

### Cechy ogólne

| Pole | Wartości |
|-------|--------|
| **Kolor** | Brązowy, żółty, szary, czarny itd. |
| **Konsystencja** | Gliniasta, zwarta, krucha, piaszczysta |
| **Powstanie** | Sztuczne, naturalne |
| **Położenie** | - |
| **Sposób powstania** | Nawarstwienie, ubytek, akumulacja, osuwisko |
| **Kryteria rozróżnienia** | Dowolny tekst |

### Tabele składników

| Tabela | Zawartość |
|---------|-----------|
| **Skł. organiczne** | Kości, drewno, węgle, nasiona itd. |
| **Skł. nieorganiczne** | Kamienie, ceramika budowlana, ceramika itd. |
| **Wtręty sztuczne** | Zawarte materiały antropogeniczne |

Dla każdej tabeli:
- **+** Dodaj wiersz
- **-** Usuń wiersz

### Pobieranie próbek

| Pole | Wartości |
|-------|--------|
| **Flotacja** | Tak / Nie |
| **Przesiewanie** | Tak / Nie |
| **Wiarygodność** | Słaba, dobra, dostateczna, bardzo dobra |
| **Stan zachowania** | Niedostateczny, słaby, dobry, dostateczny, bardzo dobry |

---

## Zakładka Dane karty

Informacje o wypełnieniu karty.

<!-- IMMAGINE: Screenshot tab dati schedatura -->
![Zakładka Dane karty](images/03_scheda_us/15_tab_schedatura.png)
*Rycina 15: Zakładka Dane karty*

### Instytucja i osoby odpowiedzialne

| Pole | Opis |
|-------|-------------|
| **Instytucja odpowiedzialna** | Instytucja prowadząca wykopaliska |
| **Soprintendenza** | Właściwy urząd ochrony zabytków (we Włoszech SABAP) |
| **Kierownik naukowy** | Kierownik wykopalisk |
| **Osoba wypełniająca** | Kto wypełnił kartę w terenie |
| **Osoba opracowująca** | Kto opracował dane |

### Odniesienia

| Pole | Opis |
|-------|-------------|
| **Ref. TM** | Odniesienie do karty TM (Tabela materiałów) |
| **Ref. RA** | Odniesienie do karty RA (zabytki archeologiczne) |
| **Ref. Pottery** | Odniesienie do Karty ceramiki |

### Daty

| Pole | Format |
|-------|---------|
| **Data pomiaru** | DD/MM/RRRR |
| **Data wypełnienia karty** | DD/MM/RRRR |
| **Data opracowania** | DD/MM/RRRR |

---

## Zakładka Pomiary

Zawiera wszystkie pomiary jednostki stratygraficznej.

<!-- IMMAGINE: Screenshot tab misure -->
![Zakładka Pomiary](images/03_scheda_us/16_tab_misure.png)
*Rycina 16: Zakładka Pomiary*

> **Widać tylko to, co dotyczy jednostki.** Przy **JS** znikają trzy zakładki JSM; przy **JSM** znika długość średnia, bo obowiązuje długość JSM; przy **DOC, Extractor, Combinar, property i CON** znikają dane fizyczne, pomiary i zakładki JSM. Jeśli ukryta część zawiera wartości, pod typem jednostki pojawia się «Są inne dane: pokaż»; zmiana typu niczego nie usuwa, a podczas wyszukiwania widać wszystko.

> **Rzędne.** Wszystkie pola wpisuje się ręcznie, z kropką lub przecinkiem. **Pobierz z rzędnych GIS** wypełnia puste rzędne bezwzględne min. i maks. z punktów wysokościowych jednostki; potem zapisz rekord. Rzędne względne wpisuje się zawsze ręcznie.

> **Rzędne z NMT.** «Rzędne z NMT…» (w zakładce Pomiary, w menu i na pasku pyArchInit) wypełnia puste rzędne punktów z NMT otwartego w projekcie: wybierz NMT i jednostkę miary, sprawdź listę, potem **Zapisz rzędne**. Z opcją **Używaj tego NMT także dla punktów, które rysuję** nowe punkty same otrzymują rzędną. Używaj NMT wykonanego, gdy jednostka była odsłonięta; dla JSM dotyczy to tylko punktów pomierzonych w planie.

### Wysokości

| Pole | Opis | Jednostka |
|-------|-------------|-------|
| **Wysokość bezwzględna** | Wysokość nad poziomem morza | metry |
| **Wysokość względna** | Wysokość względem punktu odniesienia | metry |
| **Maks. wysokość bezwzględna** | Maksymalna wysokość bezwzględna | metry |
| **Maks. wysokość względna** | Maksymalna wysokość względna | metry |
| **Min. wysokość bezwzględna** | Minimalna wysokość bezwzględna | metry |
| **Min. wysokość względna** | Minimalna wysokość względna | metry |

### Wymiary

| Pole | Opis | Jednostka |
|-------|-------------|-------|
| **Maks. długość** | Długość maksymalna | metry |
| **Średnia szerokość** | Szerokość średnia | metry |
| **Maks. wysokość** | Wysokość maksymalna | metry |
| **Min. wysokość** | Wysokość minimalna | metry |
| **Miąższość** | Miąższość warstwy | metry |
| **Maks. głębokość** | Głębokość maksymalna | metry |
| **Min. głębokość** | Głębokość minimalna | metry |

---

## Zakładka Dokumentacja

Obsługuje odniesienia do dokumentacji rysunkowej i fotograficznej.

<!-- IMMAGINE: Screenshot tab documentazione -->
![Zakładka Dokumentacja](images/03_scheda_us/17_tab_documentazione.png)
*Rycina 17: Zakładka Dokumentacja*

### Tabela dokumentacji

| Kolumna | Opis |
|---------|-------------|
| **Typ dokumentacji** | Zdjęcie, plan, przekrój, widok itd. |
| **Odniesienia** | Numer/kod dokumentu |

### Typy dokumentacji

| Typ | Opis |
|------|-------------|
| Zdjęcie | Dokumentacja fotograficzna |
| Plan | Plan wykopu |
| Przekrój | Przekrój stratygraficzny |
| Widok | Widok (elewacja) muru |
| Rysunek pomiarowy | Dokumentacja rysunkowa |
| 3D | Model trójwymiarowy |

### Przyciski

| Przycisk | Funkcja |
|---------|----------|
| **Wstaw wiersz** | Dodaje odniesienie |
| **Usuń wiersz** | Usuwa odniesienie |
| **Aktualizuj dok.** | Aktualizuje na podstawie tabeli dokumentacji |
| **Pokaż dokumentację** | Wyświetla powiązane dokumenty |

---

## Zakładka Technika budowlana JSM

Zakładka przeznaczona dla jednostek stratygraficznych muru (JSM).

<!-- IMMAGINE: Screenshot tab tecnica edilizia -->
![Zakładka Technika budowlana](images/03_scheda_us/18_tab_tecnica_usm.png)
*Rycina 18: Zakładka Technika budowlana JSM*

### Dane specyficzne dla JSM

| Pole | Opis |
|-------|-------------|
| **Długość JSM** | Długość muru (metry) |
| **Wysokość JSM** | Wysokość muru (metry) |
| **Przeanalizowana powierzchnia** | Procent przeanalizowanej powierzchni |
| **Przekrój muru** | Typ przekroju |
| **Moduł** | Moduł konstrukcyjny |
| **Typ wątku** | Rodzaj muru |
| **Orientacja** | Orientacja konstrukcji |
| **Wtórne użycie** | Tak / Nie |

### Materiały i techniki

| Sekcja | Pola |
|---------|-------|
| **Ceramika budowlana** | Materiały, obróbka, konsystencja, kształt, kolor, masa, sposób ułożenia |
| **Elementy kamienne** | Materiały, obróbka, konsystencja, kształt, kolor, cięcie, sposób ułożenia |

### Próbki

| Pole | Opis |
|-------|-------------|
| **Próbki zaprawy** | Odniesienia do próbek zaprawy |
| **Próbki cegły** | Odniesienia do próbek ceramiki budowlanej |
| **Próbki kamienia** | Odniesienia do próbek kamienia |

---

## Zakładka Spoiwa JSM

Opisuje cechy spoiw (zaprawy) w konstrukcjach murowanych.

<!-- IMMAGINE: Screenshot tab leganti -->
![Zakładka Spoiwa](images/03_scheda_us/19_tab_leganti.png)
*Rycina 19: Zakładka Spoiwa JSM*

### Cechy spoiwa

| Pole | Opis |
|-------|-------------|
| **Typ spoiwa** | Zaprawa, glina, brak itd. |
| **Konsystencja** | Twarda, krucha itd. |
| **Kolor** | Kolor spoiwa |
| **Wykończenie** | Rodzaj wykończenia |
| **Grubość spoiny** | Grubość w cm |

### Skład

| Sekcja | Opis |
|---------|-------------|
| **Kruszywo** | Składniki grube |
| **Wypełniacze** | Składniki drobne |
| **Wtręty** | Zawarte materiały |

---

## Zakładka Media

Wyświetla obrazy powiązane z jednostką stratygraficzną.

Media dodajesz, przeciągając pliki na listę miniatur. **Obsługiwane formaty:** obrazy (JPG, JPEG, PNG, TIFF, TIF, BMP), wideo (MP4, AVI, MOV, MKV, FLV), modele 3D (OBJ, STL, PLY, FBX, 3DS, GLB, GLTF) i dokumenty (PDF, DOC, DOCX, ODT, RTF, XLS, XLSX, ODS, CSV, TXT). Nazwa może zawierać kropki (`D.07.05.jpg`): liczy się ostatnia. Dwukrotne kliknięcie miniatury otwiera obraz, wideo, przeglądarkę 3D (pliki GLB i GLTF z ich kolorami) albo, w przypadku dokumentów, program systemowy.

<!-- IMMAGINE: Screenshot tab media -->
![Zakładka Media](images/03_scheda_us/20_tab_media.png)
*Rycina 20: Zakładka Media*

### Lista JS

Tabela pokazuje wszystkie JS z powiązanymi obrazami:
- przejście do karty
- pola wyboru do zaznaczania wielu pozycji
- podgląd miniatury

### Przyciski

| Przycisk | Funkcja |
|---------|----------|
| **Szukaj obrazów** | Wyszukuje powiązane obrazy |
| **Save** | Zapisuje powiązania |
| **Revert** | Cofa zmiany |

---

## Zakładka Pomoc - Tool Box

Zawiera zaawansowane narzędzia do kontroli i eksportu.

<!-- IMMAGINE: Screenshot tab toolbox -->
![Zakładka Tool Box](images/03_scheda_us/21_tab_toolbox.png)
*Rycina 21: Zakładka Tool Box*

### Systemy kontroli

| Narzędzie | Opis |
|-----------|-------------|
| **Check rapporti stratigrafici** | Sprawdza spójność relacji |
| **Check, go!!!!** | Uruchamia kontrolę |

### Eksport macierzy

| Przycisk | Wynik |
|---------|--------|
| **Esporta Matrix** | Plik DOT dla Graphviz |
| **Export Graphml** | Plik GraphML dla yEd |
| **Export to Extended Matrix** | Format S3DGraphy |
| **Interactive Matrix** | Wizualizacja interaktywna |

### Narzędzia dodatkowe

| Narzędzie | Opis |
|-----------|-------------|
| **Porządek stratygraficzny** | Oblicza sekwencję stratygraficzną |
| **Utwórz kod okresu** | Generuje kody okresów |
| **csv2us** | Importuje JS z pliku CSV |
| **Graphml2csv** | Eksportuje GraphML do CSV |

---

## Porządkowanie stratygraficzne (Order Layer)

System **porządkowania stratygraficznego** automatycznie oblicza sekwencję JS na podstawie wprowadzonych relacji stratygraficznych. To automatyczne obliczenie, które przypisuje każdej JS kolejną wartość liczbową zależnie od jej miejsca w sekwencji stratygraficznej.

### Jak to działa

System analizuje relacje stratygraficzne (przykrywa/przykryty przez, przecina/przecięty przez itd.) i buduje graf skierowany. Następnie oblicza porządek topologiczny, przypisując:
- **Poziom 0**: najstarsze JS (u podstawy stratygrafii)
- **Poziom 1, 2, 3...**: coraz młodsze JS
- **Poziom N**: najmłodsze JS (na szczycie stratygrafii)

### Wymagania dotyczące porządkowania

1. **Kompletne relacje**: wszystkie JS muszą mieć wprowadzone relacje stratygraficzne
2. **Brak paradoksów**: w relacjach nie mogą występować cykle (np. JS1 przykrywa JS2, a JS2 przykrywa JS1)
3. **Relacje odwrotne**: każda relacja musi mieć swoją odwrotność

### Jak uruchomić porządkowanie

1. Wykonaj **wyszukiwanie** według Stanowiska i Obszaru (system działa na pojedynczym stanowisku/obszarze)
2. Przejdź do **Zakładka Pomoc** → **Tool Box**
3. Kliknij **Porządek stratygraficzny**
4. Potwierdź operację
5. Poczekaj na zakończenie

### Format porządkowania

Porządek jest **zawsze liczbowy i kolejny**:
```
0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13...
```

**Zasady:**
- Liczby są **zawsze kolejne** (nigdy 1, 2, 5, 8 — zawsze 1, 2, 3, 4)
- W sekwencji nie ma przeskoków
- JS na tym samym poziomie stratygraficznym mają ten sam numer
- Porządek może być **odwrócony** (pole wyboru „Porządek: od najstarszego → do najmłodszego”):
  - **Włączone** (domyślnie): 0 = najstarsza, N = najmłodsza
  - **Wyłączone**: 0 = najmłodsza, N = najstarsza

### Pole Order Layer

Wynik zapisywany jest w polu **Order Layer** (lineEditOrderLayer) każdej JS. To pole:
- jest **obliczane automatycznie** przez system
- jest **zablokowane** w karcie: wypełnia je przycisk **Porządek stratygraficzny**
- służy do sortowania JS przy wyświetlaniu

### Typowe błędy

| Błąd | Przyczyna | Rozwiązanie |
|--------|-------|-----------|
| „Paradoks stratygraficzny” | Cykl w relacjach | Sprawdź i popraw relacje |
| „Brakujące JS” | JS przywołane, ale nieistniejące | Utwórz brakujące JS |
| „Brakująca relacja” | Relacja bez typu lub numeru | Uzupełnij relacje |

### Wyświetlanie

Po obliczeniu porządku możesz:
- **sortować** rekordy według Order Layer
- **filtrować** według określonych poziomów
- **eksportować** macierz z poziomami

### Funkcje GIS

| Przycisk | Funkcja |
|---------|----------|
| **Rysuj JS** | Wczytuje warstwę do rysowania |
| **Podgląd planu JS** | Podgląd na mapie |
| **Otwórz karty JS** | Otwiera wybrane karty |
| **Pan** | Narzędzie przesuwania widoku |
| **Pokaż obrazy** | Wyświetla zdjęcia |

### Eksport plansz

| Przycisk | Wynik |
|---------|--------|
| **Eksport plansz** | Plansze z wykopalisk |
| **symbology** | Zarządzanie symbolizacją |
| **Open folder** | Otwiera folder wyników |

---

## Macierz Harrisa

Macierz Harrisa to graficzne przedstawienie relacji stratygraficznych.

<!-- IMMAGINE: Screenshot matrix harris -->
![Macierz Harrisa](images/03_scheda_us/22_matrix_harris.png)
*Rycina 22: Przykład macierzy Harrisa*

<!-- VIDEO: Generazione Matrix di Harris -->
> **Samouczek wideo**: [Wstaw link do wideo o macierzy Harrisa]

### Generowanie macierzy

1. Wybierz stanowisko i obszar
2. Sprawdź, czy relacje są poprawne
3. Przejdź do **Zakładka Pomoc** → **Tool Box**
4. Kliknij **Export Matrix**

### Formaty eksportu

| Format | Program | Zastosowanie |
|---------|----------|-----|
| DOT | Graphviz | Podstawowa wizualizacja |
| GraphML | yEd, Gephi | Zaawansowana edycja |
| Extended Matrix | S3DGraphy | Wizualizacja 3D |
| CSV | Excel | Analiza danych |

### Extended Matrix

Extended Matrix dodaje informacje uzupełniające:
- periodyzację
- definicje interpretacyjne
- dane chronologiczne
- zgodność z CIDOC-CRM

<!-- IMMAGINE: Screenshot extended matrix -->
![Extended Matrix](images/03_scheda_us/23_extended_matrix.png)
*Rycina 23: Okno Extended Matrix*

### Interactive Matrix

Interaktywna wizualizacja macierzy:
- powiększanie i przesuwanie
- zaznaczanie węzłów
- przechodzenie do kart

---

## Funkcje GIS

Karta JS jest ściśle zintegrowana z QGIS.

<!-- IMMAGINE: Screenshot GIS integration -->
![Integracja GIS](images/03_scheda_us/24_gis_integration.png)
*Rycina 24: Integracja z GIS*

### Pasek GIS

| Przycisk | Funkcja | Skrót |
|---------|----------|----------|
| **GIS Viewer** | Wczytuje warstwy JS | Ctrl+G |
| **Podgląd planu JS** | Podgląd geometrii | Ctrl+G |
| **Rysuj JS** | Włącza rysowanie | - |

### Powiązane warstwy GIS

| Warstwa | Geometria | Opis |
|-------|-----------|-------------|
| PYUS | Poligon | Jednostki stratygraficzne |
| PYUSM | Poligon | Jednostki muru |
| PYQUOTE | Punkt | Punkty wysokościowe |
| PYQUOTEUSM | Punkt | Punkty wysokościowe JSM |
| PYUS_NEGATIVE | Poligon | JS negatywne |

### Wyświetlanie wyników wyszukiwania

Gdy tryb GIS jest włączony:
- wyniki wyszukiwania są wyświetlane na mapie
- wyniki są podświetlone
- możesz przechodzić między wynikami

---

## Eksport

### Karty JS w PDF

1. Kliknij **Report** na pasku narzędzi
2. Wybierz format (PDF, Word)
3. Wybierz karty do eksportu

<!-- IMMAGINE: Screenshot esportazione PDF -->
![Eksport PDF](images/03_scheda_us/25_esportazione_pdf.png)
*Rycina 25: Opcje eksportu PDF*

### Wykazy

| Typ | Zawartość |
|------|-----------|
| **Wykaz JS** | Lista wszystkich JS |
| **Wykaz zdjęć z miniaturami** | Lista z podglądami |
| **Wykaz zdjęć bez miniatur** | Prosta lista |
| **Karty JS** | Pełne karty |

### Bardzo liczne relacje (załącznik)

Jeśli JS ma setki relacji stratygraficznych (np. warstwa przecięta przez 500 jam), dawniej eksport karty kończył się błędem ReportLab `LayoutError ... too large on page`. Od tego wydania karta jest składana tak:

- każda komórka relacji (Przykrywa, Przykryty przez, Przecina, Przecięty przez, Wypełnia, Wypełniony przez, Wiąże się z, Równy, Opiera się o, Jest oparty przez oraz komórki złożone POSTERIORE A / ANTERIORE A) pokazuje najwyżej **80** JS, a po nich `… (+N, vedi allegato)`;
- pełna lista drukowana jest zaraz po karcie w tabeli `ALLEGATO – RAPPORTI STRATIGRAFICI US <n> (elenco completo)`: jeden wiersz na typ relacji, 60 JS na wiersz, z kontynuacją na kolejnych stronach i etykietą `(segue)` w wierszach kontynuacji;
- JS mające 80 lub mniej relacji danego typu są drukowane dokładnie tak jak dotąd, bez załącznika;
- w **Wykazie JS** każda kolumna relacji jest ograniczona do **40** JS z dopiskiem `… (+N)`: pełna lista znajduje się w załączniku do karty.

### Konwersja do Worda

Przycisk **Konwertuj do Worda** pozwala:
1. wybrać plik PDF
2. przekonwertować go do formatu DOCX
3. edytować go w Wordzie

---

## Procedura robocza

### Tworzenie nowej JS

<!-- VIDEO: Workflow creazione US -->
> **Samouczek wideo**: [Wstaw link do wideo o tworzeniu JS]

#### Krok 1: Otwórz kartę
<!-- IMMAGINE: Step 1 -->
![Krok 1](images/03_scheda_us/26_workflow_step1.png)

#### Krok 2: Kliknij New Record
<!-- IMMAGINE: Step 2 -->
![Krok 2](images/03_scheda_us/27_workflow_step2.png)

#### Krok 3: Wprowadź dane identyfikacyjne
- Wybierz Stanowisko
- Wpisz Obszar
- Wpisz numer JS
- Wybierz Typ

<!-- IMMAGINE: Step 3 -->
![Krok 3](images/03_scheda_us/28_workflow_step3.png)

#### Krok 4: Definicje
- Wybierz definicję stratygraficzną
- Wybierz definicję interpretacyjną

<!-- IMMAGINE: Step 4 -->
![Krok 4](images/03_scheda_us/29_workflow_step4.png)

#### Krok 5: Opis
- Wypełnij opis fizyczny
- Wypełnij interpretację

<!-- IMMAGINE: Step 5 -->
![Krok 5](images/03_scheda_us/30_workflow_step5.png)

#### Krok 6: Relacje stratygraficzne
- Wprowadź relacje z innymi JS
- Utwórz relacje odwrotne

<!-- IMMAGINE: Step 6 -->
![Krok 6](images/03_scheda_us/31_workflow_step6.png)

#### Krok 7: Dane fizyczne i pomiary
- Wypełnij cechy fizyczne
- Wprowadź pomiary

<!-- IMMAGINE: Step 7 -->
![Krok 7](images/03_scheda_us/32_workflow_step7.png)

#### Krok 8: Zapisz
- Kliknij Save
- Sprawdź, czy zapis się powiódł

<!-- IMMAGINE: Step 8 -->
![Krok 8](images/03_scheda_us/33_workflow_step8.png)

### Generowanie macierzy Harrisa

1. Sprawdź, czy wszystkie relacje zostały wprowadzone
2. Uruchom kontrolę relacji
3. Popraw ewentualne błędy
4. Wyeksportuj macierz

### Łączenie dokumentacji

1. Najpierw utwórz karty w tabeli Dokumentacja
2. W Karcie JS przejdź do zakładki Dokumentacja
3. Dodaj odniesienia
4. Sprawdź je przyciskiem „Pokaż dokumentację”

---

## Rozwiązywanie problemów

### Błąd przy zapisie
- Sprawdź, czy Stanowisko, Obszar i JS są wypełnione
- Sprawdź, czy ta kombinacja jest unikatowa

### Niespójne relacje
- Użyj kontroli relacji
- Sprawdź relacje odwrotne
- Popraw je przyciskiem Fix

### Macierz się nie generuje
- Sprawdź, czy Graphviz jest zainstalowany
- Sprawdź ścieżkę w konfiguracji
- Sprawdź, czy istnieją relacje

### Warstwy GIS się nie wczytują
- Sprawdź połączenie z bazą danych
- Sprawdź, czy istnieją geometrie
- Sprawdź układ odniesienia

### Obrazy się nie wyświetlają
- Sprawdź ścieżki miniatur
- Sprawdź powiązania mediów
- Sprawdź uprawnienia folderów

---

## Uwagi techniczne

### Baza danych

- **Tabela główna**: `us_table`
- **Pola główne**: ponad 80 pól
- **Klucz główny**: `id_us`
- **Klucz złożony**: sito + area + us

### Tezaurus

Pola z tezaurusem (definicje) korzystają z tabeli `pyarchinit_thesaurus_sigle`:
- tipologia_sigla = '2.3' dla definicji stratygraficznej
- tipologia_sigla = '2.4' dla definicji interpretacyjnej

### Warstwy GIS

| Warstwa | Tabela | Typ |
|-------|---------|------|
| PYUS | pyarchinit_us_view | Poligon |
| PYUSM | pyarchinit_usm_view | Poligon |
| PYQUOTE | pyarchinit_quote_view | Punkt |

---

## Lista obrazów do wstawienia

Aby uzupełnić tę dokumentację, wstaw następujące obrazy do folderu `images/03_scheda_us/`:

| # | Nazwa pliku | Opis |
|---|-----------|-------------|
| 01 | `01_schema_rapporti.png` | Schemat relacji stratygraficznych |
| 02 | `02_menu_scheda_us.png` | Menu otwierania karty |
| 03 | `03_toolbar_us.png` | Pasek narzędzi |
| 04 | `04_interfaccia_completa.png` | Interfejs z ponumerowanymi obszarami |
| 05 | `05_toolbar_dbms.png` | Pasek DBMS |
| 06 | `06_campi_identificativi.png` | Pola identyfikacyjne |
| 07 | `07_tab_localizzazione.png` | Zakładka Lokalizacja |
| 08 | `08_tab_dati_descrittivi.png` | Zakładka Dane opisowe |
| 09 | `09_tab_periodizzazione.png` | Zakładka Periodyzacja |
| 10 | `10_tab_rapporti.png` | Zakładka Relacje |
| 11 | `11_inserimento_rapporto.png` | Wprowadzanie relacji |
| 12 | `12_controllo_rapporti.png` | Kontrola relacji |
| 13 | `13_tab_em.png` | Zakładka Extended Matrix |
| 14 | `14_tab_dati_fisici.png` | Zakładka Dane fizyczne |
| 15 | `15_tab_schedatura.png` | Zakładka Dane karty |
| 16 | `16_tab_misure.png` | Zakładka Pomiary |
| 17 | `17_tab_documentazione.png` | Zakładka Dokumentacja |
| 18 | `18_tab_tecnica_usm.png` | Zakładka Technika JSM |
| 19 | `19_tab_leganti.png` | Zakładka Spoiwa |
| 20 | `20_tab_media.png` | Zakładka Media |
| 21 | `21_tab_toolbox.png` | Zakładka Tool Box |
| 22 | `22_matrix_harris.png` | Przykład macierzy |
| 23 | `23_extended_matrix.png` | Okno Extended Matrix |
| 24 | `24_gis_integration.png` | Integracja z GIS |
| 25 | `25_esportazione_pdf.png` | Eksport PDF |
| 26-33 | `26_workflow_step*.png` | Kroki procedury |
| 34 | `34_ripara_rapporti_vuoti.png` | Podgląd naprawy pustych relacji |

## Lista filmów do wstawienia

| Miejsce | Opis |
|-------------|-------------|
| Wideo wprowadzające do karty JS | Pełny przegląd |
| Wideo o relacjach stratygraficznych | Jak wprowadzać relacje |
| Wideo o macierzy Harrisa | Generowanie i eksport |
| Wideo o tworzeniu JS | Procedura krok po kroku |

---

*Dokumentacja PyArchInit - Karta JS/JSM*
*Wersja: 4.9.x*
*Ostatnia aktualizacja: styczeń 2026*
