# Samouczek 05: Karta struktury

## Wprowadzenie

**Karta struktury** to moduł PyArchInit przeznaczony do dokumentowania struktur archeologicznych. Struktura to uporządkowany zespół jednostek stratygraficznych (JS/JSM), które tworzą rozpoznawalną całość konstrukcyjną lub funkcjonalną, np. mur, posadzkę, grób, piec lub dowolny inny element zbudowany.

### Podstawowe pojęcia

**Struktura a jednostka stratygraficzna:**
- **JS** to pojedyncza jednostka (warstwa, wkop, wypełnisko)
- **Struktura** grupuje kilka JS powiązanych funkcjonalnie
- Przykład: mur (struktura) składa się z fundamentu, części nadziemnej, zaprawy (różne JS)

**Hierarchie:**
- Struktury mogą mieć relacje między sobą
- Każda struktura należy do jednego lub kilku okresów/faz chronologicznych
- Struktury są powiązane z JS, które je tworzą

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Zarządzanie strukturami** (lub **Structure form**)

![Menu accesso](images/05_scheda_struttura/02_menu_accesso.png)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Struktura** (stylizowany budynek)

![Toolbar accesso](images/05_scheda_struttura/03_toolbar_accesso.png)

---

## Przegląd interfejsu

Karta ma układ podzielony na sekcje funkcjonalne:

![Interfaccia completa](images/05_scheda_struttura/04_interfaccia_completa.png)

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | DB Info | Stan rekordu, sortowanie, licznik |
| 3 | Pola identyfikacyjne | Stanowisko, Skrót, Numer struktury |
| 4 | Pola klasyfikacji | Kategoria, Typ, Definicja |
| 5 | Obszar zakładek | Zakładki tematyczne z danymi szczegółowymi |

---

## Pasek narzędzi DBMS

Główny pasek narzędzi zawiera wszystkie narzędzia do zarządzania rekordami.

![Toolbar DBMS](images/05_scheda_struttura/05_toolbar_dbms.png)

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
| ![New](../../resources/icons/newrec.png) | New record | Tworzy nowy rekord struktury |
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
| ![Map Preview](map_preview.png) | Map preview | Włącza/wyłącza podgląd mapy |
| ![Media Preview](../../resources/icons/photo.png) | Media preview | Włącza/wyłącza podgląd mediów |
| ![Draw Structure](../../resources/icons/iconStrutt.png) | Draw structure | Rysuje strukturę na mapie |
| ![GIS](../../resources/icons/GIS.png) | Load to GIS | Wczytuje strukturę na mapę |
| ![Layers](../../resources/icons/layers-icon.png) | Load all | Wczytuje wszystkie struktury |
| ![PDF](../../resources/icons/pdf-icon.png) | PDF export | Eksportuje do PDF |
| ![Directory](../../resources/icons/directoryExp.png) | Open directory | Otwiera folder eksportu |

---

## Pola identyfikacyjne

Pola identyfikacyjne jednoznacznie określają strukturę w bazie danych.

![Campi identificativi](images/05_scheda_struttura/06_campi_identificativi.png)

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Wybiera stanowisko archeologiczne, do którego należy struktura. Lista rozwijana pokazuje wszystkie stanowiska zapisane w bazie danych.

**Uwagi:**
- Pole obowiązkowe
- Kombinacja Stanowisko + Skrót + Numer musi być unikalna
- Zablokowane po utworzeniu rekordu

### Skrót struktury

**Pole**: `comboBox_sigla_struttura`
**Baza danych**: `sigla_struttura`

Kod alfanumeryczny określający typ struktury. Typowe konwencje:

| Skrót | Znaczenie | Przykład |
|-------|-------------|---------|
| MR | Mur | MR 1 |
| ST | Struktura | ST 5 |
| PV | Posadzka | PV 2 |
| FO | Piec | FO 1 |
| VA | Basen/zbiornik | VA 3 |
| TM | Grób | TM 10 |
| PT | Studnia | PT 2 |
| CN | Kanał | CN 1 |

**Uwagi:**
- Edytowalne, z dowolnym wpisem
- Zablokowane po utworzeniu

### Numer struktury

**Pole**: `numero_struttura`
**Baza danych**: `numero_struttura`

Kolejny numer struktury w obrębie skrótu.

**Uwagi:**
- Pole liczbowe
- Musi być unikalny dla kombinacji Stanowisko + Skrót
- Zablokowany po utworzeniu

---

## Synchronizacja z kartą JS

Struktury utworzone w tej karcie pojawiają się automatycznie w polu **Struktura** **karty JS** dla tego samego stanowiska.

### Jak działa powiązanie

1. **Utwórz strukturę**, wypełniając co najmniej:
   - **Stanowisko**: stanowisko archeologiczne (np. „Roma_Foro”)
   - **Skrót**: kod struktury (np. „MUR”)
   - **Numer**: kolejny numer (np. 1)
   - Zapisz rekord

2. **W karcie JS** tego samego stanowiska:
   - Pole **Struktura** pokaże strukturę w formacie `SKRÓT-NUMER`
   - Przykład: „MUR-1”, „PV-2”, „ST-3”

### Format wyświetlania

Struktury pojawiają się w karcie JS w formacie:
```
SKRÓT_STRUKTURY - NUMER_STRUKTURY
```

**Przykłady:**
| Karta struktury | Wyświetlane w karcie JS |
|------------------|---------------------------|
| Stanowisko=Roma, Skrót=MUR, Numer=1 | MUR-1 |
| Stanowisko=Roma, Skrót=PV, Numer=2 | PV-2 |
| Stanowisko=Roma, Skrót=ST, Numer=10 | ST-10 |

### Ważne uwagi

- Struktura musi zostać **zapisana**, zanim pojawi się w karcie JS
- Widoczne są tylko struktury z **tego samego stanowiska**
- W karcie JS możesz **wybrać kilka struktur** (wielokrotny wybór za pomocą pól wyboru)
- Aby **usunąć** strukturę z JS: otwórz listę rozwijaną i odznacz ją
- Aby **wyczyścić** wszystkie struktury: prawy przycisk myszy → „Wyczyść pole Struktura”

---

## Pola klasyfikacji

Pola klasyfikacji określają charakter struktury.

![Campi classificazione](images/05_scheda_struttura/07_campi_classificazione.png)

### Kategoria struktury

**Pole**: `comboBox_categoria_struttura`
**Baza danych**: `categoria_struttura`

Funkcjonalna makrokategoria struktury.

**Typowe wartości:**
- Mieszkalna
- Produkcyjna
- Grzebalna
- Sakralna
- Obronna
- Hydrauliczna
- Drogowa
- Rzemieślnicza

### Typ struktury

**Pole**: `comboBox_tipologia_struttura`
**Baza danych**: `tipologia_struttura`

Konkretny typ w obrębie kategorii.

**Przykłady dla kategorii:**
| Kategoria | Typy |
|-----------|-----------|
| Mieszkalna | Dom, Willa, Pałac, Chata |
| Produkcyjna | Piec, Młyn, Tłocznia oliwy |
| Grzebalna | Grób jamowy, Grób komorowy, Sarkofag |
| Hydrauliczna | Studnia, Cysterna, Akwedukt, Kanał |

### Definicja struktury

**Pole**: `comboBox_definizione_struttura`
**Baza danych**: `definizione_struttura`

Zwięzła i konkretna definicja elementu konstrukcyjnego.

**Przykłady:**
- Mur obwodowy
- Posadzka z cocciopesto
- Kamienny próg
- Schody
- Baza kolumny

---

## Zakładka Dane opisowe

Pierwsza zakładka zawiera pola tekstowe do szczegółowego opisu.

![Tab Dati Descrittivi](images/05_scheda_struttura/08_tab_descrittivi.png)

### Opis

**Pole**: `textEdit_descrizione_struttura`
**Baza danych**: `descrizione`

Dowolne pole tekstowe na opis fizyczny struktury.

**Zalecana zawartość:**
- Technika budowlana
- Użyte materiały
- Stan zachowania
- Ogólne wymiary
- Orientacja
- Cechy szczególne

**Przykład:**
```
Mur w technice opus incertum wzniesiony z bloków miejscowego wapienia
o zmiennych wymiarach (15-30 cm). Spoiwo z zaprawy wapiennej
w kolorze białawym. Zachowany do maksymalnej wysokości 1,20 m.
Średnia szerokość 50 cm. Orientacja NE-SW. Na stronie wewnętrznej
zachowane ślady tynku.
```

### Interpretacja

**Pole**: `textEdit_interpretazione_struttura`
**Baza danych**: `interpretazione`

Interpretacja funkcjonalna i historyczna struktury.

**Zalecana zawartość:**
- Przypuszczalna pierwotna funkcja
- Fazy użytkowania/ponownego użycia
- Analogie typologiczne
- Ramy chronologiczne
- Relacje z innymi strukturami

**Przykład:**
```
Północny mur obwodowy budynku mieszkalnego z okresu rzymskiego
cesarskiego. Technika budowlana i materiały wskazują
na datowanie na II w. n.e. W późniejszej fazie (III-IV w.)
mur został częściowo rozebrany i włączony w strukturę
produkcyjną.
```

---

## Zakładka Periodyzacja

Ta zakładka obsługuje ramy chronologiczne struktury.

![Tab Periodizzazione](images/05_scheda_struttura/09_tab_periodizzazione.png)

### Okres i faza początkowa

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Okres początkowy | `periodo_iniziale` | Okres budowy/początku użytkowania |
| Faza początkowa | `fase_iniziale` | Faza w obrębie okresu |

Wartości są wypełniane automatycznie na podstawie okresów zdefiniowanych w karcie periodyzacji dla wybranego stanowiska.

### Okres i faza końcowa

| Pole | Baza danych | Opis |
|-------|----------|-------------|
| Okres końcowy | `periodo_finale` | Okres porzucenia/wycofania z użytku |
| Faza końcowa | `fase_finale` | Faza w obrębie okresu |

### Datowanie rozszerzone

**Pole**: `comboBox_datazione_estesa`
**Baza danych**: `datazione_estesa`

Datowanie opisowe obliczane automatycznie lub wpisywane ręcznie.

**Formaty:**
- „I w. p.n.e. - II w. n.e.”
- „100 p.n.e. - 200 n.e.”
- „Okres rzymski cesarski”

**Uwagi:**
- Jest proponowane automatycznie na podstawie okresu/fazy
- W szczególnych przypadkach można je zmienić ręcznie

---

## Zakładka Relacje

Ta zakładka obsługuje relacje między strukturami.

![Tab Rapporti](images/05_scheda_struttura/10_tab_rapporti.png)

### Tabela relacji struktury

**Widżet**: `tableWidget_rapporti`
**Baza danych**: `rapporti_struttura`

Zapisuje relacje między bieżącą strukturą a innymi strukturami.

**Kolumny:**
| Kolumna | Opis |
|---------|-------------|
| Typ relacji | Relacja stratygraficzna/funkcjonalna |
| Stanowisko | Stanowisko powiązanej struktury |
| Skrót | Skrót powiązanej struktury |
| Numer | Numer powiązanej struktury |

**Typy relacji:**

| Relacja | Odwrotna | Opis |
|----------|---------|-------------|
| Wiąże się z | Wiąże się z | Współczesne połączenie fizyczne |
| Przykrywa | Przykryty przez | Relacja nadległości |
| Przecina | Przecięty przez | Relacja przecięcia |
| Wypełnia | Wypełniony przez | Relacja wypełnienia |
| Opiera się o | Jest oparty przez | Relacja oparcia |
| Równy | Równy | Ta sama struktura pod inną nazwą |

### Zarządzanie wierszami

| Przycisk | Funkcja |
|----------|----------|
| + | Dodaj nowy wiersz |
| - | Usuń zaznaczony wiersz |

---

## Zakładka Elementy konstrukcyjne

Ta zakładka dokumentuje materiały i elementy, z których składa się struktura.

![Tab Elementi Costruttivi](images/05_scheda_struttura/11_tab_elementi.png)

### Użyte materiały

**Widżet**: `tableWidget_materiali_impiegati`
**Baza danych**: `materiali_impiegati`

Lista materiałów użytych w konstrukcji.

**Kolumna:**
- Materiały: opis materiału

**Przykłady materiałów:**
- Bloki wapienne
- Cegły
- Zaprawa wapienna
- Otoczaki rzeczne
- Dachówki
- Marmur
- Tuf

### Elementy konstrukcyjne

**Widżet**: `tableWidget_elementi_strutturali`
**Baza danych**: `elementi_strutturali`

Lista elementów konstrukcyjnych z ilością.

**Kolumny:**
| Kolumna | Opis |
|---------|-------------|
| Typ elementu | Rodzaj elementu |
| Ilość | Liczba elementów |

**Przykłady elementów:**
| Element | Ilość |
|----------|----------|
| Baza kolumny | 4 |
| Kapitel | 2 |
| Próg | 1 |
| Blok ciosowy | 45 |

### Zarządzanie wierszami

Dla obu tabel:
| Przycisk | Funkcja |
|----------|----------|
| + | Dodaj nowy wiersz |
| - | Usuń zaznaczony wiersz |

---

## Zakładka Wymiary

Ta zakładka zapisuje wymiary struktury.

![Tab Misure](images/05_scheda_struttura/12_tab_misure.png)

### Tabela pomiarów

**Widżet**: `tableWidget_misurazioni`
**Baza danych**: `misure_struttura`

**Kolumny:**
| Kolumna | Opis |
|---------|-------------|
| Typ pomiaru | Rodzaj wymiaru |
| Jednostka miary | m, cm, m², itp. |
| Wartość | Wartość liczbowa |

### Typowe rodzaje pomiarów

| Typ | Opis |
|------|-------------|
| Długość | Większy wymiar |
| Szerokość | Mniejszy wymiar |
| Wysokość zachowana | Zachowana część nadziemna |
| Wysokość pierwotna | Szacowana pierwotna wysokość |
| Głębokość | Dla struktur zagłębionych |
| Średnica | Dla struktur kolistych |
| Grubość | Dla murów, posadzek |
| Powierzchnia | Obszar w m² |

### Przykład wypełnienia

| Typ pomiaru | Jednostka miary | Wartość |
|-------------|-----------------|--------|
| Długość | m | 8.50 |
| Szerokość | cm | 55 |
| Wysokość zachowana | m | 1.20 |
| Powierzchnia | mq | 4.68 |

---

## Zakładka Media

Zarządzanie obrazami, filmami i modelami 3D powiązanymi ze strukturą.

![Tab Media](images/05_scheda_struttura/13_tab_media.png)

### Funkcje

**Widżet**: `iconListWidget`

Wyświetla miniatury powiązanych mediów.

### Przyciski

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| ![All Images](../../resources/icons/photo2.png) | All images | Pokazuje wszystkie obrazy |
| ![Remove Tags](../../resources/icons/remove_tag.png) | Remove tags | Usuwa powiązanie mediów |
| ![Search](../../resources/icons/search.png) | Search images | Wyszukuje obrazy w bazie danych |

### Przeciągnij i upuść

Możesz przeciągać pliki bezpośrednio na kartę:

**Obsługiwane formaty:**
- Obrazy: JPG, JPEG, PNG, TIFF, TIF, BMP
- Wideo: MP4, AVI, MOV, MKV, FLV
- 3D: OBJ, STL, PLY, FBX, 3DS, GLB, GLTF
- Dokumenty: PDF, DOC, DOCX, ODT, RTF, XLS, XLSX, ODS, CSV, TXT

Nazwa pliku może zawierać kropki (na przykład `D.07.05.jpg`): rozszerzeniem jest część po ostatniej kropce.

### Wyświetlanie

- **Dwukrotne kliknięcie** miniatury: otwiera przeglądarkę
- Dla filmów: otwiera wbudowany odtwarzacz wideo
- Dla modeli 3D: otwiera przeglądarkę 3D PyVista (GLB i GLTF z ich kolorami)
- Dla dokumentów: otwierają się w programie systemowym (czytnik PDF, Word, Excel…); miniaturą jest pierwsza strona dla PDF i ikona typu dla pozostałych

---

## Zakładka Map

Podgląd położenia struktury na mapie.

![Tab Map](images/05_scheda_struttura/14_tab_map.png)

### Funkcje

- Wyświetla geometrię struktury
- Automatyczne przybliżenie do elementu
- Integracja z warstwami GIS projektu

---

## Integracja z GIS

### Wizualizacja na mapie

| Przycisk | Funkcja |
|----------|----------|
| Map Preview | Przełącza podgląd w zakładce Map |
| Draw Structure | Wyróżnia strukturę na mapie QGIS |
| Load to GIS | Wczytuje warstwę struktur |
| Load All | Wczytuje wszystkie struktury stanowiska |

### Warstwa GIS

Karta używa do wizualizacji warstwy **pyarchinit_strutture**:
- Geometria: poligon lub multipoligon
- Atrybuty powiązane z polami karty

---

## Eksport i drukowanie

### Eksport PDF

![Export Panel](images/05_scheda_struttura/15_export_panel.png)

Przycisk PDF otwiera panel z opcjami eksportu:

| Opcja | Opis |
|---------|-------------|
| Wykaz struktur | Skrócona lista struktur |
| Karty struktur | Pełne, szczegółowe karty |
| Drukuj | Generuje PDF |
| Konwertuj do Worda | Konwertuje PDF do formatu Word |

### Konwersja PDF do Worda

Zaawansowana funkcja konwersji wygenerowanych plików PDF na edytowalne dokumenty Word:

1. Wybierz plik PDF do konwersji
2. Podaj zakres stron (opcjonalnie)
3. Kliknij „Convert”
4. Plik Word zostanie zapisany w tym samym folderze

---

## Przepływ pracy

### Tworzenie nowej struktury

1. **Otwarcie karty**
   - Z menu lub paska narzędzi

2. **Nowy rekord**
   - Kliknij przycisk „New Record”
   - Pola identyfikacyjne stają się edytowalne

3. **Dane identyfikacyjne**
   ```
   Stanowisko: Villa Romana di Settefinestre
   Skrót: MR
   Numer: 15
   ```

4. **Klasyfikacja**
   ```
   Kategoria: Mieszkalna
   Typ: Mur obwodowy
   Definicja: Mur w technice opus incertum
   ```

5. **Dane opisowe** (Zakładka 1)
   ```
   Opis: Mur wzniesiony w technice opus incertum z
   bloków miejscowego wapienia...

   Interpretacja: Północna granica domus, faza I
   założenia mieszkalnego...
   ```

6. **Periodyzacja** (Zakładka 2)
   ```
   Okres początkowy: I - Faza: A
   Okres końcowy: II - Faza: B
   Datowanie: I w. p.n.e. - II w. n.e.
   ```

7. **Relacje** (Zakładka 3)
   ```
   Wiąże się z: MR 16, MR 17
   Przecięty przez: ST 5
   ```

8. **Elementy konstrukcyjne** (Zakładka 4)
   ```
   Materiały: Bloki wapienne, Zaprawa wapienna
   Elementy: Bloki ciosowe (52), Próg (1)
   ```

9. **Wymiary** (Zakładka 5)
   ```
   Długość: 12.50 m
   Szerokość: 0.55 m
   Wysokość zachowana: 1.80 m
   ```

10. **Zapisywanie**
    - Kliknij „Save”
    - Sprawdź potwierdzenie zapisu

### Wyszukiwanie struktur

1. Kliknij „New Search”
2. Wypełnij jedno lub kilka pól filtra:
   - Stanowisko
   - Skrót struktury
   - Kategoria
   - Okres
3. Kliknij „Search”
4. Przeglądaj wyniki

### Edycja istniejącej struktury

1. Przejdź do wybranego rekordu
2. Zmień potrzebne pola
3. Kliknij „Save”

---

## Dobre praktyki

### Nazewnictwo

- Używaj spójnych skrótów w całym projekcie
- Dokumentuj stosowane konwencje
- Unikaj powtórzeń w numeracji

### Opis

- Opisuj systematycznie
- Trzymaj się schematu: technika > materiały > wymiary > stan
- Oddzielaj obiektywny opis od interpretacji

### Periodyzacja

- Zawsze łącz z okresami zdefiniowanymi w karcie periodyzacji
- Podawaj zarówno fazę początkową, jak i końcową
- Używaj datowania rozszerzonego jako podsumowania

### Relacje

- Zapisuj wszystkie istotne relacje
- Sprawdzaj wzajemność relacji
- Łącz z JS, które tworzą strukturę

### Media

- Dołączaj reprezentatywne zdjęcia
- Uwzględniaj zdjęcia detali konstrukcyjnych
- Dokumentuj etapy wykopalisk

---

## Rozwiązywanie problemów

### Problem: struktura niewidoczna na mapie

**Przyczyna**: Brak powiązanej geometrii lub warstwa nie jest wczytana.

**Rozwiązanie**:
1. Sprawdź, czy istnieje warstwa `pyarchinit_strutture`
2. Sprawdź, czy struktura ma powiązaną geometrię
3. Sprawdź układ odniesienia

### Problem: okresy niedostępne

**Przyczyna**: Dla stanowiska nie zdefiniowano okresów.

**Rozwiązanie**:
1. Otwórz kartę periodyzacji
2. Zdefiniuj okresy dla bieżącego stanowiska
3. Wróć do karty struktury

### Problem: błąd zapisu „rekord istnieje”

**Przyczyna**: Kombinacja Stanowisko + Skrót + Numer już istnieje.

**Rozwiązanie**:
1. Sprawdź istniejącą numerację
2. Użyj wolnego kolejnego numeru
3. Sprawdź, czy nie ma duplikatów

### Problem: media się nie wyświetlają

**Przyczyna**: Nieprawidłowa ścieżka obrazów.

**Rozwiązanie**:
1. Sprawdź ścieżkę w konfiguracji
2. Sprawdź, czy pliki istnieją
3. W razie potrzeby wygeneruj ponownie miniatury

---

## Powiązania z innymi kartami

| Karta | Powiązanie |
|--------|-----------|
| **Karta stanowiska** | Stanowisko zawiera struktury |
| **Karta JS** | JS tworzą struktury |
| **Karta periodyzacji** | Dostarcza chronologię |
| **Karta inwentarza zabytków** | Zabytki powiązane ze strukturami |
| **Karta grobu** | Groby jako szczególny typ struktury |

---

## Odniesienia

### Baza danych

- **Tabela**: `struttura_table`
- **Klasa mapera**: `STRUTTURA`
- **ID**: `id_struttura`

### Pliki źródłowe

- **UI**: `gui/ui/Struttura.ui`
- **Kontroler**: `tabs/Struttura.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Strutturasheet_pdf.py`

---

## Samouczki wideo

### Przegląd karty struktury
**Czas trwania**: 5-6 minut
- Ogólna prezentacja interfejsu
- Nawigacja między zakładkami
- Główne funkcje

[Miejsce na wideo: video_panoramica_struttura.mp4]

### Pełne opracowanie karty struktury
**Czas trwania**: 10-12 minut
- Tworzenie nowego rekordu
- Wypełnianie wszystkich pól
- Zarządzanie relacjami i wymiarami

[Miejsce na wideo: video_schedatura_struttura.mp4]

### Integracja z GIS i eksport
**Czas trwania**: 6-8 minut
- Wizualizacja na mapie
- Wczytywanie warstw
- Eksport do PDF i Worda

[Miejsce na wideo: video_gis_export_struttura.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
