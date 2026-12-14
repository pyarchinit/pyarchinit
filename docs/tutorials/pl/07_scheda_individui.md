# Samouczek 07: Karta osobników

## Wprowadzenie

**Karta osobników** to moduł PyArchInit przeznaczony do antropologicznej dokumentacji szczątków ludzkich odkrytych podczas wykopalisk. Karta zapisuje informacje o płci, wieku, ułożeniu ciała i stanie zachowania szkieletu.

### Podstawowe pojęcia

**Osobnik w PyArchInit:**
- Osobnik to zespół szczątków kostnych, które można przypisać jednej osobie
- Jest powiązany z kartą grobu (kontekst grzebalny)
- Jest powiązany z kartą struktury (struktura fizyczna)
- Może być powiązany z archeozoologią na potrzeby specjalistycznych analiz

**Dane antropologiczne:**
- Oszacowanie płci biologicznej
- Oszacowanie wieku w chwili śmierci
- Ułożenie i orientacja ciała
- Stan zachowania i kompletność

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta osobników** (lub **Individual form**)

![Menu accesso](images/07_scheda_individui/02_menu_accesso.png)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Osobniki** (postać ludzka)

![Toolbar accesso](images/07_scheda_individui/03_toolbar_accesso.png)

---

## Przegląd interfejsu

Karta ma układ podzielony na sekcje funkcjonalne:

![Interfaccia completa](images/07_scheda_individui/04_interfaccia_completa.png)

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | DB Info | Stan rekordu, sortowanie, licznik |
| 3 | Pola identyfikacyjne | Stanowisko, Obszar, JS, Nr osobnika |
| 4 | Powiązanie ze strukturą | Skrót i numer struktury |
| 5 | Obszar zakładek | Zakładki tematyczne z danymi szczegółowymi |

---

## Pasek narzędzi DBMS

Główny pasek narzędzi zawiera narzędzia do zarządzania rekordami.

![Toolbar DBMS](images/07_scheda_individui/05_toolbar_dbms.png)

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
| ![New](../../resources/icons/newrec.png) | New record | Tworzy nowy rekord osobnika |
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
| ![PDF](../../resources/icons/pdf-icon.png) | PDF export | Eksportuje do PDF |
| ![Directory](../../resources/icons/directoryExp.png) | Open directory | Otwiera folder eksportu |

---

## Pola identyfikacyjne

Pola identyfikacyjne jednoznacznie określają osobnika w bazie danych.

![Campi identificativi](images/07_scheda_individui/06_campi_identificativi.png)

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Wybiera stanowisko archeologiczne, do którego należy osobnik.

### Obszar

**Pole**: `comboBox_area`
**Baza danych**: `area`

Obszar wykopaliskowy w obrębie stanowiska. Wartości pochodzą z tezaurusa.

### JS

**Pole**: `comboBox_us`
**Baza danych**: `us`

Jednostka stratygraficzna, do której odnosi się osobnik.

### Numer osobnika

**Pole**: `lineEdit_individuo`
**Baza danych**: `nr_individuo`

Kolejny numer osobnika. Automatycznie proponowany jest następny wolny numer.

**Uwagi:**
- Kombinacja Stanowisko + Obszar + JS + Nr osobnika musi być unikalna
- Numer jest nadawany automatycznie przy tworzeniu

### Powiązanie ze strukturą

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Skrót struktury | `sigla_struttura` | Skrót struktury (np. TM) |
| Nr struktury | `nr_struttura` | Numer struktury |

Te pola łączą osobnika ze strukturą grzebalną.

---

## Dane opracowania karty

![Dati schedatura](images/07_scheda_individui/07_dati_schedatura.png)

### Data opracowania karty

**Pole**: `dateEdit_schedatura`
**Baza danych**: `data_schedatura`

Data wypełnienia karty.

### Autor karty

**Pole**: `comboBox_schedatore`
**Baza danych**: `schedatore`

Imię i nazwisko osoby wypełniającej kartę.

---

## Zakładka Dane opisowe

Pierwsza zakładka zawiera podstawowe dane antropologiczne.

![Tab Dati Descrittivi](images/07_scheda_individui/08_tab_descrittivi.png)

### Oszacowanie płci

**Pole**: `comboBox_sesso`
**Baza danych**: `sesso`

Oszacowanie płci biologicznej na podstawie cech morfologicznych.

**Wartości:**
| Wartość | Opis |
|--------|-------------|
| Mężczyzna | Wyraźne cechy męskie |
| Kobieta | Wyraźne cechy żeńskie |
| Prawdopodobnie mężczyzna | Przewaga cech męskich |
| Prawdopodobnie kobieta | Przewaga cech żeńskich |
| Nieokreślona | Nie da się ustalić |

**Kryteria oznaczania:**
- Morfologia miednicy
- Morfologia czaszki
- Ogólna masywność szkieletu
- Wymiary kości

### Oszacowanie wieku w chwili śmierci

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Wiek minimalny | `eta_min` | Dolna granica oszacowania |
| Wiek maksymalny | `eta_max` | Górna granica oszacowania |

**Metody szacowania:**
- Spojenie łonowe
- Powierzchnia uchowata
- Szwy czaszkowe
- Rozwój uzębienia (u osobników niedorosłych)
- Nasady kości (u osobników niedorosłych)

### Klasy wieku

**Pole**: `comboBox_classi_eta`
**Baza danych**: `classi_eta`

Klasyfikacja według przedziałów wieku.

**Typowe wartości:**
| Klasa | Przybliżony wiek |
|--------|-------------------|
| Infans I | 0-6 lat |
| Infans II | 7-12 lat |
| Juvenis | 13-20 lat |
| Adultus | 21-40 lat |
| Maturus | 41-60 lat |
| Senilis | >60 lat |

### Obserwacje

**Pole**: `textEdit_osservazioni`
**Baza danych**: `osservazioni`

Pole tekstowe na szczegółowe uwagi antropologiczne.

**Zalecana zawartość:**
- Zaobserwowane patologie
- Urazy
- Markery aktywności zawodowej
- Anomalie szkieletu
- Uwagi dotyczące oznaczenia płci i wieku

---

## Zakładka Orientacja i ułożenie

Ta zakładka dokumentuje ułożenie i orientację ciała.

![Tab Orientamento](images/07_scheda_individui/09_tab_orientamento.png)

### Stan zachowania

| Pole | Baza danych | Wartości |
|-------|----------|--------|
| Kompletny | `completo_si_no` | Tak / Nie |
| Naruszony | `disturbato_si_no` | Tak / Nie |
| W układzie anatomicznym | `in_connessione_si_no` | Tak / Nie |

**Definicje:**
- **Kompletny**: reprezentowane są wszystkie partie anatomiczne
- **Naruszony**: ślady przemieszczenia po złożeniu (podepozycyjnego)
- **W układzie anatomicznym**: stawy są zachowane w połączeniu

### Długość szkieletu

**Pole**: `lineEdit_lunghezza`
**Baza danych**: `lunghezza_scheletro`

Zmierzona długość szkieletu in situ (w cm lub m).

### Ułożenie szkieletu

**Pole**: `comboBox_posizione_scheletro`
**Baza danych**: `posizione_scheletro`

Ogólne ułożenie ciała.

**Wartości:**
- Na wznak (na plecach)
- Na brzuchu (twarzą w dół)
- Na prawym boku
- Na lewym boku
- Skurczone
- Nieregularne

### Ułożenie czaszki

**Pole**: `comboBox_posizione_cranio`
**Baza danych**: `posizione_cranio`

Orientacja głowy.

**Wartości:**
- Zwrócona w prawo
- Zwrócona w lewo
- Zwrócona ku górze
- Zwrócona ku dołowi
- Nie da się ustalić

### Ułożenie kończyn górnych

**Pole**: `comboBox_arti_superiori`
**Baza danych**: `posizione_arti_superiori`

Ułożenie rąk.

**Wartości:**
- Wyprostowane wzdłuż boków
- Na miednicy
- Na klatce piersiowej
- Skrzyżowane na klatce piersiowej
- Mieszane
- Nie da się ustalić

### Ułożenie kończyn dolnych

**Pole**: `comboBox_arti_inferiori`
**Baza danych**: `posizione_arti_inferiori`

Ułożenie nóg.

**Wartości:**
- Wyprostowane
- Zgięte
- Skrzyżowane
- Rozchylone
- Nie da się ustalić

### Orientacja osi

**Pole**: `comboBox_orientamento_asse`
**Baza danych**: `orientamento_asse`

Orientacja osi długiej ciała.

**Wartości:**
- N-S (głowa na północy)
- S-N (głowa na południu)
- E-W (głowa na wschodzie)
- W-E (głowa na zachodzie)
- NE-SW, NW-SE itd.

### Orientacja – azymut

**Pole**: `lineEdit_azimut`
**Baza danych**: `orientamento_azimut`

Wartość liczbowa azymutu w stopniach (0-360).

---

## Zakładka Szczątki kostne

Ta zakładka służy do dokumentowania partii anatomicznych.

![Tab Resti Osteologici](images/07_scheda_individui/10_tab_osteologici.png)

### Dokumentowanie partii anatomicznych

Pozwala zapisać:
- Obecność/brak poszczególnych elementów kostnych
- Stan zachowania dla każdej partii
- Stronę (prawa/lewa) dla elementów parzystych

**Główne partie:**
| Partia | Elementy |
|-----------|----------|
| Czaszka | Mózgoczaszka, żuchwa, zęby |
| Kręgosłup | Kręgi szyjne, piersiowe, lędźwiowe, kość krzyżowa |
| Klatka piersiowa | Żebra, mostek |
| Kończyny górne | Obojczyki, łopatki, kości ramienne, kość promieniowa, kość łokciowa, dłonie |
| Miednica | Kości miedniczne |
| Kończyny dolne | Kości udowe, piszczel, strzałka, stopy |

---

## Zakładka Inne cechy

Ta zakładka zawiera dodatkowe informacje.

![Tab Altre Caratteristiche](images/07_scheda_individui/11_tab_altre.png)

### Zawartość

- Szczegółowe cechy metryczne
- Wskaźniki antropometryczne
- Szczegółowe patologie
- Relacje z innymi osobnikami

---

## Eksport i drukowanie

### Eksport PDF

Przycisk PDF otwiera panel z opcjami:

| Opcja | Opis |
|---------|-------------|
| Wykaz osobników | Skrócona lista |
| Karty osobników | Pełne, szczegółowe karty |
| Drukuj | Generuje PDF |

### Zawartość karty PDF

Karta PDF zawiera:
- Dane identyfikacyjne
- Dane antropologiczne (płeć, wiek)
- Ułożenie i orientację
- Stan zachowania
- Obserwacje

---

## Przepływ pracy

### Tworzenie nowego osobnika

1. **Otwarcie karty**
   - Z menu lub paska narzędzi

2. **Nowy rekord**
   - Kliknij „New Record”
   - Numer osobnika jest proponowany automatycznie

3. **Dane identyfikacyjne**
   ```
   Stanowisko: Necropoli di Isola Sacra
   Obszar: 1
   JS: 150
   Nr osobnika: 1
   Skrót struktury: TM
   Nr struktury: 45
   ```

4. **Dane opracowania karty**
   ```
   Data: 15/03/2024
   Autor karty: M. Rossi
   ```

5. **Dane antropologiczne** (Zakładka 1)
   ```
   Płeć: Mężczyzna
   Wiek min: 35
   Wiek maks: 45
   Klasa wieku: Adultus

   Obserwacje: Szacowany wzrost 170 cm.
   Zmiany zwyrodnieniowe odcinka lędźwiowego. Liczne ubytki próchnicze.
   ```

6. **Orientacja i ułożenie** (Zakładka 2)
   ```
   Kompletny: Tak
   Naruszony: Nie
   W układzie anatomicznym: Tak
   Długość: 165 cm
   Ułożenie: Na wznak
   Czaszka: Zwrócona w prawo
   Kończyny górne: Wyprostowane wzdłuż boków
   Kończyny dolne: Wyprostowane
   Orientacja: E-W
   Azymut: 90
   ```

7. **Szczątki kostne** (Zakładka 3)
   - Udokumentuj obecne partie anatomiczne

8. **Zapisywanie**
   - Kliknij „Save”

### Wyszukiwanie osobników

1. Kliknij „New Search”
2. Wypełnij kryteria:
   - Stanowisko
   - Płeć
   - Klasa wieku
   - Ułożenie
3. Kliknij „Search”
4. Przeglądaj wyniki

---

## Powiązania z innymi kartami

| Karta | Powiązanie |
|--------|-----------|
| **Karta stanowiska** | Stanowisko zawiera osobniki |
| **Karta struktury** | Struktura zawiera osobnika |
| **Karta grobu** | Grób dokumentuje kontekst |
| **Archeozoologia** | Do specjalistycznych analiz osteologicznych |

### Zalecany przepływ pracy

1. Utwórz **kartę struktury** dla grobu
2. Utwórz **kartę grobu**
3. Utwórz **kartę osobników** dla każdego szkieletu
4. Połącz osobnika z grobem i strukturą

---

## Dobre praktyki

### Oznaczanie płci

- Korzystaj z kilku wskaźników morfologicznych
- Podawaj stopień wiarygodności
- W obserwacjach wymieniaj zastosowane kryteria

### Szacowanie wieku

- Zawsze podawaj przedział (min-maks)
- Wymieniaj zastosowane metody
- U osobników niedorosłych opisuj rozwój uzębienia i nasad kości

### Ułożenie i orientacja

- Dokumentuj zdjęciami przed wybraniem szkieletu
- Używaj kierunków geograficznych
- Mierz azymut kompasem

### Stan zachowania

- Odróżniaj ubytki tafonomiczne od dawnych usunięć
- Dokumentuj zaburzenia podepozycyjne
- Zapisuj warunki pozyskania

---

## Rozwiązywanie problemów

### Problem: zduplikowany numer osobnika

**Przyczyna**: Istnieje już osobnik o tym samym numerze.

**Rozwiązanie**:
1. Sprawdź istniejącą numerację
2. Użyj numeru zaproponowanego automatycznie
3. Sprawdź obszar i JS

### Problem: nie znaleziono struktury

**Przyczyna**: Struktura nie istnieje lub ma inny skrót.

**Rozwiązanie**:
1. Sprawdź, czy istnieje karta struktury
2. Sprawdź skrót i numer
3. W razie potrzeby najpierw utwórz strukturę

### Problem: klasy wieku niedostępne

**Przyczyna**: Tezaurus nie jest skonfigurowany.

**Rozwiązanie**:
1. Sprawdź konfigurację tezaurusa
2. Sprawdź ustawiony język
3. Skontaktuj się z administratorem

---

## Odniesienia

### Baza danych

- **Tabela**: `individui_table`
- **Klasa mapera**: `SCHEDAIND`
- **ID**: `id_scheda_ind`

### Pliki źródłowe

- **UI**: `gui/ui/Schedaind.ui`
- **Kontroler**: `tabs/Schedaind.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Individui_pdf.py`

---

## Samouczki wideo

### Przegląd karty osobników
**Czas trwania**: 5-6 minut
- Prezentacja interfejsu
- Główne pola
- Nawigacja między zakładkami

[Miejsce na wideo: video_panoramica_individui.mp4]

### Pełne opracowanie antropologiczne
**Czas trwania**: 12-15 minut
- Tworzenie nowego rekordu
- Oznaczanie płci i wieku
- Dokumentowanie ułożenia
- Zapisywanie szczątków kostnych

[Miejsce na wideo: video_schedatura_individui.mp4]

### Powiązanie grób–osobnik
**Czas trwania**: 5-6 minut
- Relacje między kartami
- Prawidłowy przepływ pracy
- Dobre praktyki

[Miejsce na wideo: video_collegamento_tomba_individuo.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
