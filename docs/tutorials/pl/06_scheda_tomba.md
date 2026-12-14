# Samouczek 06: Karta grobu

## Wprowadzenie

**Karta grobu** to moduł PyArchInit przeznaczony do dokumentowania pochówków archeologicznych. Narzędzie pozwala zapisać wszystkie aspekty grobu: od struktury grzebalnej po obrządek, od wyposażenia grobowego po pochowane osobniki.

### Podstawowe pojęcia

**Grób w PyArchInit:**
- Grób to struktura grzebalna zawierająca jednego lub więcej osobników
- Jest powiązany z kartą struktury (fizyczną strukturą pochówku)
- Jest powiązany z kartą osobników (dla danych antropologicznych)
- Dokumentuje obrządek, wyposażenie grobowe i cechy złożenia

**Relacje:**
```
Grób → Struktura (fizyczny pojemnik)
     → Osobnik/osobniki (szczątki ludzkie)
     → Wyposażenie grobowe (przedmioty towarzyszące)
     → Inwentarz zabytków (powiązane zabytki)
```

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta grobu** (lub **Grave form**)

![Menu accesso](images/06_scheda_tomba/02_menu_accesso.png)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Grób** (symbol pochówku)

![Toolbar accesso](images/06_scheda_tomba/03_toolbar_accesso.png)

---

## Przegląd interfejsu

Karta ma układ podzielony na sekcje funkcjonalne:

![Interfaccia completa](images/06_scheda_tomba/04_interfaccia_completa.png)

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | DB Info | Stan rekordu, sortowanie, licznik |
| 3 | Pola identyfikacyjne | Stanowisko, Obszar, Nr karty, Struktura |
| 4 | Pola osobnika | Powiązanie z osobnikiem |
| 5 | Obszar zakładek | Zakładki tematyczne z danymi szczegółowymi |

---

## Pasek narzędzi DBMS

Główny pasek narzędzi zawiera narzędzia do zarządzania rekordami.

![Toolbar DBMS](images/06_scheda_tomba/05_toolbar_dbms.png)

### Przyciski nawigacji

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| ![First](../../resources/icons/5_leftArrows.png) | First rec | Przejdź do pierwszego rekordu |
| ![Prev](../../resources/icons/4_leftArrow.png) | Prev rec | Przejdź do poprzedniego rekordu |
| ![Next](../../resources/icons/6_rightArrow.png) | Next rec | Przejdź do następnego rekordu |
| ![Last](../../resources/icons/7_rightArrows.png) | Last rec | Przejdź do ostatniego rekordu |

### Przyciski CRUD

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| ![New](../../resources/icons/newrec.png) | New record | Tworzy nowy rekord grobu |
| ![Save](../../resources/icons/b_save.png) | Save | Zapisuje zmiany |
| ![Delete](../../resources/icons/delete.png) | Delete | Usuwa bieżący rekord |

### Przyciski wyszukiwania

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| ![New Search](../../resources/icons/new_search.png) | New search | Rozpoczyna nowe wyszukiwanie |
| ![Search](../../resources/icons/search.png) | Search!!! | Wykonuje wyszukiwanie |
| ![Sort](../../resources/icons/sort.png) | Order by | Sortuje wyniki |
| ![View All](../../resources/icons/view_all.png) | View all | Wyświetla rekordy bieżącego stanowiska |

### Przyciski specjalne

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| ![GIS](../../resources/icons/GIS.png) | GIS | Wczytuje grób na mapę |
| ![PDF](../../resources/icons/pdf-icon.png) | PDF export | Eksportuje do PDF |
| ![Directory](../../resources/icons/directoryExp.png) | Open directory | Otwiera folder eksportu |

---

## Pola identyfikacyjne

Pola identyfikacyjne jednoznacznie określają grób w bazie danych.

![Campi identificativi](images/06_scheda_tomba/06_campi_identificativi.png)

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Wybiera stanowisko archeologiczne, do którego należy grób.

### Obszar

**Pole**: `comboBox_area`
**Baza danych**: `area`

Obszar wykopaliskowy w obrębie stanowiska.

### Numer karty

**Pole**: `lineEdit_nr_scheda`
**Baza danych**: `nr_scheda_taf`

Kolejny numer karty grobu. Automatycznie proponowany jest następny wolny numer.

### Skrót i numer struktury

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Skrót struktury | `sigla_struttura` | Skrót struktury (np. TM, TB) |
| Nr struktury | `nr_struttura` | Numer struktury |

Te pola łączą grób z odpowiadającą mu kartą struktury.

### Numer osobnika

**Pole**: `comboBox_nr_individuo`
**Baza danych**: `nr_individuo`

Numer pochowanego osobnika. Łączy grób z kartą osobników.

**Uwagi:**
- Grób może zawierać kilka osobników (pochówek wielokrotny)
- Menu pokazuje osobniki dostępne dla wybranej struktury

---

## Zakładka Dane opisowe

Pierwsza zakładka zawiera podstawowe pola do opisu pochówku.

![Tab Dati Descrittivi](images/06_scheda_tomba/07_tab_descrittivi.png)

### Obrządek

**Pole**: `comboBox_rito`
**Baza danych**: `rito`

Rodzaj stosowanego obrządku pogrzebowego.

**Typowe wartości:**
| Obrządek | Opis |
|------|-------------|
| Inhumacja | Złożenie całego ciała |
| Kremacja | Spalenie szczątków |
| Kremacja pierwotna | Spalenie na miejscu |
| Kremacja wtórna | Spalenie w innym miejscu i złożenie |
| Mieszany | Połączenie obrządków |
| Nieokreślony | Nie da się ustalić |

### Typ pochówku

**Pole**: `comboBox_tipo_sepoltura`
**Baza danych**: `tipo_sepoltura`

Klasyfikacja typologiczna pochówku.

**Przykłady:**
- Prosty grób jamowy
- Grób skrzynkowy
- Grób komorowy
- Grób „alla cappuccina” (z dachówek ustawionych dwuspadowo)
- Grób typu enchytrismos (w naczyniu)
- Sarkofag
- Ossuarium

### Typ złożenia

**Pole**: `comboBox_tipo_deposizione`
**Baza danych**: `tipo_deposizione`

Sposób złożenia ciała.

**Wartości:**
- Pierwotne (złożenie bezpośrednie)
- Wtórne (redukcja/przemieszczenie)
- Wielokrotne jednoczesne
- Wielokrotne sukcesywne

### Stan zachowania

**Pole**: `comboBox_stato_conservazione`
**Baza danych**: `stato_di_conservazione`

Ocena stanu zachowania.

**Skala:**
- Bardzo dobry
- Dobry
- Średni
- Zły
- Bardzo zły

### Opis

**Pole**: `textEdit_descrizione`
**Baza danych**: `descrizione_taf`

Szczegółowy opis grobu.

**Zalecana zawartość:**
- Kształt i wymiary jamy
- Orientacja
- Głębokość
- Cechy wypełniska
- Stan w chwili eksploracji

### Interpretacja

**Pole**: `textEdit_interpretazione`
**Baza danych**: `interpretazione_taf`

Interpretacja historyczno-archeologiczna pochówku.

---

## Cechy grobu

### Oznaczenia grobu

**Pole**: `comboBox_segnacoli`
**Baza danych**: `segnacoli`

Obecność i rodzaj oznaczeń grobowych.

**Wartości:**
- Brak
- Stela
- Cippus
- Kurhan
- Ogrodzenie
- Inne

### Kanał libacyjny

**Pole**: `comboBox_canale_libatorio`
**Baza danych**: `canale_libatorio_si_no`

Obecność kanału do rytualnych libacji.

**Wartości:** Tak / Nie

### Przykrycie

**Pole**: `comboBox_copertura_tipo`
**Baza danych**: `copertura_tipo`

Rodzaj przykrycia grobu.

**Przykłady:**
- Dachówki
- Płyty kamienne
- Deski drewniane
- Ziemia
- Brak

### Pojemnik na szczątki

**Pole**: `comboBox_tipo_contenitore`
**Baza danych**: `tipo_contenitore_resti`

Rodzaj pojemnika na szczątki.

**Przykłady:**
- Jama ziemna
- Skrzynia drewniana
- Skrzynia kamienna
- Amfora
- Urna
- Sarkofag

### Przedmioty zewnętrzne

**Pole**: `comboBox_oggetti_esterno`
**Baza danych**: `oggetti_rinvenuti_esterno`

Przedmioty znalezione na zewnątrz grobu, ale z nim powiązane.

---

## Zakładka Wyposażenie grobowe

Ta zakładka obsługuje dokumentację wyposażenia grobowego.

![Tab Corredo](images/06_scheda_tomba/08_tab_corredo.png)

### Obecność wyposażenia

**Pole**: `comboBox_corredo_presenza`
**Baza danych**: `corredo_presenza`

Wskazuje, czy grób zawierał wyposażenie.

**Wartości:**
- Tak
- Nie
- Prawdopodobnie
- Usunięte

### Rodzaj wyposażenia

**Pole**: `comboBox_corredo_tipo`
**Baza danych**: `corredo_tipo`

Ogólna klasyfikacja wyposażenia.

**Kategorie:**
- Osobiste (biżuteria, fibule)
- Rytualne (naczynia, lampki)
- Symboliczne (monety, amulety)
- Narzędziowe (narzędzia)
- Mieszane

### Opis wyposażenia

**Pole**: `textEdit_corredo_descrizione`
**Baza danych**: `corredo_descrizione`

Szczegółowy opis przedmiotów wyposażenia.

### Tabela wyposażenia

**Widżet**: `tableWidget_corredo_tipo`

Tabela do zapisywania poszczególnych elementów wyposażenia.

**Kolumny:**
| Kolumna | Opis |
|---------|-------------|
| ID zabytku | Numer inwentarzowy zabytku |
| ID osobn. | Powiązany osobnik |
| Materiał | Rodzaj materiału |
| Położenie wyposażenia | Gdzie znajdował się w grobie |
| Położenie w wyposażeniu | Położenie względem ciała |

**Uwagi:**
- Elementy są powiązane z kartą inwentarza zabytków
- Tabela wypełnia się automatycznie zabytkami ze struktury

---

## Zakładka Inne cechy

Ta zakładka zawiera dodatkowe informacje o pochówku.

![Tab Altre Caratteristiche](images/06_scheda_tomba/09_tab_altre.png)

### Periodyzacja

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Okres początkowy | `periodo_iniziale` | Okres rozpoczęcia użytkowania |
| Faza początkowa | `fase_iniziale` | Faza w okresie |
| Okres końcowy | `periodo_finale` | Okres zakończenia użytkowania |
| Faza końcowa | `fase_finale` | Faza w okresie |
| Datowanie rozszerzone | `datazione_estesa` | Datowanie opisowe |

Wartości są wypełniane na podstawie karty periodyzacji stanowiska.

---

## Zakładka Narzędzia

Zakładka Narzędzia (Tools) zawiera dodatkowe funkcje.

![Tab Tools](images/06_scheda_tomba/10_tab_tools.png)

### Zarządzanie mediami

Pozwala:
- Wyświetlać powiązane obrazy
- Dodawać nowe zdjęcia przez przeciągnij i upuść
- Wyszukiwać media w bazie danych

### Eksport

Opcje eksportu:
- Wykaz grobów (skrócona lista)
- Karty grobów (pełne karty)
- Konwersja PDF do Worda

---

## Integracja z GIS

### Wizualizacja na mapie

| Przycisk | Funkcja |
|----------|----------|
| GIS Toggle | Włącza/wyłącza automatyczne wczytywanie |
| Load to GIS | Wczytuje grób na mapę |

### Warstwy GIS

Karta używa warstw przeznaczonych dla grobów:
- **pyarchinit_tomba**: geometria grobów
- Powiązanie z warstwami struktur i JS

---

## Eksport i drukowanie

### Eksport PDF

Przycisk PDF otwiera panel z opcjami:

| Opcja | Opis |
|---------|-------------|
| Wykaz grobów | Skrócona lista grobów |
| Karty grobów | Pełne, szczegółowe karty |
| Drukuj | Generuje PDF |

### Zawartość karty PDF

Karta PDF zawiera:
- Dane identyfikacyjne
- Obrządek i typ pochówku
- Opis i interpretację
- Dane wyposażenia
- Periodyzację
- Powiązane obrazy

---

## Przepływ pracy

### Tworzenie nowego grobu

1. **Otwarcie karty**
   - Z menu lub paska narzędzi

2. **Nowy rekord**
   - Kliknij „New Record”
   - Numer karty jest proponowany automatycznie

3. **Dane identyfikacyjne**
   ```
   Stanowisko: Necropoli di Isola Sacra
   Obszar: 1
   Nr karty: 45
   Skrót struktury: TM
   Nr struktury: 45
   ```

4. **Powiązanie osobnika**
   ```
   Nr osobnika: 1
   ```

5. **Dane opisowe** (Zakładka 1)
   ```
   Obrządek: Inhumacja
   Typ pochówku: Prosty grób jamowy
   Typ złożenia: Pierwotne
   Stan zachowania: Dobry

   Opis: Jama prostokątna o zaokrąglonych
   narożnikach, zorientowana E-W...

   Oznaczenia grobu: Cippus
   Przykrycie: Dachówki ustawione dwuspadowo (alla cappuccina)
   ```

6. **Wyposażenie grobowe** (Zakładka 2)
   ```
   Obecność: Tak
   Rodzaj: Osobiste
   Opis: Fibula z brązu przy
   prawym barku, moneta przy ustach...
   ```

7. **Periodyzacja**
   ```
   Okres początkowy: II - Faza A
   Okres końcowy: II - Faza A
   Datowanie: II w. n.e.
   ```

8. **Zapisywanie**
   - Kliknij „Save”

### Wyszukiwanie grobów

1. Kliknij „New Search”
2. Wypełnij kryteria:
   - Stanowisko
   - Obrządek
   - Typ pochówku
   - Okres
3. Kliknij „Search”
4. Przeglądaj wyniki

---

## Powiązania z innymi kartami

| Karta | Powiązanie |
|--------|-----------|
| **Karta stanowiska** | Stanowisko zawiera groby |
| **Karta struktury** | Fizyczna struktura grobu |
| **Karta osobników** | Szczątki ludzkie w grobie |
| **Karta inwentarza zabytków** | Zabytki z wyposażenia grobowego |
| **Karta periodyzacji** | Chronologia |

### Zalecany przepływ pracy

1. Utwórz **kartę stanowiska** (jeśli nie istnieje)
2. Utwórz **kartę struktury** dla grobu
3. Utwórz **kartę grobu**, łącząc ją ze strukturą
4. Utwórz **kartę osobników** dla każdego osobnika
5. Zapisz wyposażenie grobowe w **karcie inwentarza zabytków**

---

## Dobre praktyki

### Nazewnictwo

- Używaj spójnych skrótów (TM, TB, SEP)
- Numeracja kolejna w obrębie stanowiska
- Dokumentuj przyjęte konwencje

### Opis

- Systematycznie opisuj kształt, wymiary, orientację
- Dokumentuj stan w chwili eksploracji
- Oddzielaj obiektywne obserwacje od interpretacji

### Wyposażenie grobowe

- Zapisuj dokładne położenie każdego przedmiotu
- Łącz każdy element z inwentarzem zabytków
- Dokumentuj istotne asocjacje

### Periodyzacja

- Opieraj datowanie na elementach diagnostycznych
- Wskazuj stopień wiarygodności
- Porównuj z podobnymi pochówkami

---

## Rozwiązywanie problemów

### Problem: osobnik niedostępny w menu

**Przyczyna**: Osobnik nie został jeszcze utworzony lub nie jest powiązany ze strukturą.

**Rozwiązanie**:
1. Sprawdź, czy istnieje karta osobników
2. Sprawdź, czy osobnik jest powiązany z tą samą strukturą

### Problem: wyposażenie nie wyświetla się w tabeli

**Przyczyna**: Zabytki nie są powiązane ze strukturą.

**Rozwiązanie**:
1. Otwórz kartę inwentarza zabytków
2. Sprawdź, czy zabytki mają poprawną strukturę
3. Odśwież kartę grobu

### Problem: grób niewidoczny na mapie

**Przyczyna**: Brak powiązanej geometrii.

**Rozwiązanie**:
1. Sprawdź, czy istnieje warstwa grobów
2. Sprawdź, czy struktura ma geometrię
3. Sprawdź układ odniesienia

---

## Odniesienia

### Baza danych

- **Tabela**: `tomba_table`
- **Klasa mapera**: `TOMBA`
- **ID**: `id_tomba`

### Pliki źródłowe

- **UI**: `gui/ui/Tomba.ui`
- **Kontroler**: `tabs/Tomba.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Tombasheet_pdf.py`

---

## Samouczki wideo

### Przegląd karty grobu
**Czas trwania**: 5-6 minut
- Prezentacja interfejsu
- Główne pola
- Nawigacja między zakładkami

[Miejsce na wideo: video_panoramica_tomba.mp4]

### Pełne opracowanie karty grobu
**Czas trwania**: 10-12 minut
- Tworzenie nowego rekordu
- Wypełnianie wszystkich pól
- Powiązanie osobników i wyposażenia

[Miejsce na wideo: video_schedatura_tomba.mp4]

### Zarządzanie wyposażeniem grobowym
**Czas trwania**: 6-8 minut
- Zapisywanie elementów wyposażenia
- Powiązanie z inwentarzem zabytków
- Dokumentowanie położenia

[Miejsce na wideo: video_corredo_tomba.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
