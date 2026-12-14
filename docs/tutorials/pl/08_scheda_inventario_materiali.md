# Samouczek 08: Karta inwentarza zabytków

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Otwieranie karty](#otwieranie-karty)
3. [Interfejs użytkownika](#interfejs-użytkownika)
4. [Główne pola](#główne-pola)
5. [Zakładki karty](#zakładki-karty)
6. [Pasek narzędzi DBMS](#pasek-narzędzi-dbms)
7. [Zarządzanie mediami](#zarządzanie-mediami)
8. [Funkcje GIS](#funkcje-gis)
9. [Kwantyfikacje i statystyki](#kwantyfikacje-i-statystyki)
10. [Eksport i raporty](#eksport-i-raporty)
11. [Integracja z AI](#integracja-z-ai)
12. [Przepływ pracy](#przepływ-pracy)
13. [Dobre praktyki](#dobre-praktyki)
14. [Rozwiązywanie problemów](#rozwiązywanie-problemów)

---

## Wprowadzenie

**Karta inwentarza zabytków** to główne narzędzie do zarządzania zabytkami archeologicznymi w PyArchInit. Pozwala katalogować, opisywać i kwantyfikować wszystkie materiały znalezione podczas wykopalisk, od ceramiki po metale, od szkła po kości zwierzęce.

### Cel karty

- Inwentaryzacja wszystkich znalezionych zabytków
- Powiązanie zabytków z JS, z których pochodzą
- Zarządzanie klasyfikacją typologiczną
- Dokumentowanie cech fizycznych i technologicznych
- Obliczanie kwantyfikacji (minimalna liczba naczyń, EVE, waga)
- Łączenie zdjęć i rysunków z zabytkami
- Generowanie raportów i statystyk

### Obsługiwane rodzaje materiałów

Karta obsługuje różne rodzaje materiałów:
- **Ceramika**: naczynia, terakoty, materiały budowlane z wypalanej gliny
- **Metale**: brąz, żelazo, ołów, złoto, srebro
- **Szkło**: pojemniki, szkło okienne
- **Kość/kość słoniowa**: wyroby z twardych surowców zwierzęcych
- **Kamień**: narzędzia kamienne, rzeźby
- **Monety**: numizmatyka
- **Materiały organiczne**: drewno, tkaniny, skóra

![Panoramica Scheda Inventario](images/08_scheda_inventario_materiali/01_panoramica.png)
*Rycina 1: Ogólny widok karty inwentarza zabytków*

---

## Otwieranie karty

### Z menu

1. Otwórz QGIS z aktywną wtyczką PyArchInit
2. Menu **PyArchInit** → **Archaeological record management** → **Artefact** → **Artefact form**

![Menu Inventario](images/08_scheda_inventario_materiali/02_menu_accesso.png)
*Rycina 2: Otwieranie karty z menu*

### Z paska narzędzi

1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Zabytki** (ikona amfory/naczynia)

![Toolbar Inventario](images/08_scheda_inventario_materiali/03_toolbar_accesso.png)
*Rycina 3: Ikona na pasku narzędzi*

### Skrót klawiaturowy

- **Ctrl+G**: włącza/wyłącza wyświetlanie bieżącego zabytku w GIS

---

## Interfejs użytkownika

Interfejs jest podzielony na trzy główne obszary:

![Interfaccia Completa](images/08_scheda_inventario_materiali/04_interfaccia_completa.png)
*Rycina 4: Pełny układ interfejsu*

### Główne obszary

| Obszar | Opis |
|------|-------------|
| **1. Nagłówek** | Pasek narzędzi DBMS, wskaźniki stanu, przyciski GIS i eksportu |
| **2. Pola identyfikacyjne** | Stanowisko, Obszar, JS, Numer inwentarzowy, RA, Rodzaj zabytku |
| **3. Pola opisowe** | Klasa, Definicja, Stan zachowania, Datowanie |
| **4. Zakładki szczegółów** | 6 zakładek z danymi szczegółowymi |

### Dostępne zakładki

| Zakładka | Zawartość |
|-----|-----------|
| **Opis** | Tekst opisowy, przeglądarka mediów, datowanie |
| **Diapozytywy** | Zarządzanie diapozytywami i negatywami fotograficznymi |
| **Dane ilościowe** | Elementy zabytku, formy, pomiary ceramiki |
| **Technologie** | Techniki wytwarzania i zdobienia |
| **Bibliografia** | Odniesienia bibliograficzne |
| **Kwantyfikacje** | Wykresy i statystyki |

---

## Główne pola

### Pola identyfikacyjne

#### Stanowisko
- **Typ**: ComboBox (tylko do odczytu po zapisaniu)
- **Obowiązkowe**: Tak
- **Opis**: Stanowisko archeologiczne, z którego pochodzi zabytek
- **Uwagi**: Jeśli jest ustawione w konfiguracji, wypełnia się automatycznie

#### Numer inwentarzowy
- **Typ**: liczbowy LineEdit
- **Obowiązkowe**: Tak
- **Opis**: Unikalny kolejny numer zabytku w obrębie stanowiska
- **Ograniczenie**: Unikalny w obrębie stanowiska

![Campi Identificativi](images/08_scheda_inventario_materiali/05_campi_identificativi.png)
*Rycina 5: Główne pola identyfikacyjne*

#### Obszar
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Nie
- **Opis**: Obszar wykopaliskowy, z którego pochodzi zabytek

#### JS (jednostka stratygraficzna)
- **Typ**: LineEdit
- **Obowiązkowe**: Nie (ale zdecydowanie zalecane)
- **Opis**: Numer JS, w której znaleziono zabytek
- **Powiązanie**: Łączy zabytek z odpowiednią kartą JS

#### Struktura
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Nie
- **Opis**: Struktura, do której należy zabytek (jeśli dotyczy)
- **Uwagi**: Wypełnia się automatycznie na podstawie JS

#### RA (zabytek archeologiczny)
- **Typ**: liczbowy LineEdit
- **Obowiązkowe**: Nie
- **Opis**: Numer zabytku archeologicznego (numeracja alternatywna)
- **Uwagi**: Używany dla zabytków szczególnie istotnych

### Pola klasyfikacji

#### Rodzaj zabytku
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Tak
- **Typowe wartości**: Ceramika, Metal, Szkło, Kość, Kamień, Moneta itd.
- **Uwagi**: Określa, które pola szczegółowe należy wypełnić

![Tipo Reperto](images/08_scheda_inventario_materiali/06_tipo_reperto.png)
*Rycina 6: Wybór rodzaju zabytku*

#### Klasa materiału (kryterium opracowania)
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Nie
- **Opis**: Klasa, do której należy materiał
- **Przykłady dla ceramiki**:
  - Ceramika zwykła (użytkowa)
  - Sigillata italska
  - Sigillata afrykańska
  - Ceramika czarnopokostowana
  - Ceramika cienkościenna
  - Amfory
  - Lampki oliwne

#### Definicja
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Nie
- **Opis**: Szczegółowa definicja typologiczna
- **Przykłady**: Talerz, Czarka, Garnek (olla), Dzban, Pokrywka itd.

#### Typ
- **Typ**: LineEdit
- **Obowiązkowe**: Nie
- **Opis**: Szczegółowa typologia (np. Dressel 1, Hayes 50)

### Pola stanu i zachowania

#### Umyty
- **Typ**: ComboBox
- **Wartości**: Tak, Nie
- **Opis**: Wskazuje, czy zabytek został umyty

#### Wybrany do opracowania
- **Typ**: ComboBox
- **Wartości**: Tak, Nie
- **Opis**: Wskazuje, czy zabytek został wybrany do badań

#### Diagnostyczny
- **Typ**: ComboBox
- **Wartości**: Tak, Nie
- **Opis**: Wskazuje, czy zabytek jest diagnostyczny (przydatny do klasyfikacji)

![Stato Reperto](images/08_scheda_inventario_materiali/07_stato_reperto.png)
*Rycina 7: Pola stanu zabytku*

#### Stan zachowania
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Nie
- **Typowe wartości**: Cały, Fragmentaryczny, Niekompletny, Odrestaurowany

### Pola magazynowe

#### Nr skrzynki
- **Typ**: LineEdit
- **Opis**: Numer skrzynki magazynowej

#### Rodzaj pojemnika
- **Typ**: edytowalny ComboBox
- **Opis**: Rodzaj pojemnika (skrzynka, worek, pudełko)

#### Miejsce przechowywania
- **Typ**: edytowalny ComboBox
- **Opis**: Magazyn lub składnica, w której przechowywany jest zabytek

#### Rok
- **Typ**: edytowalny ComboBox
- **Opis**: Rok znalezienia

### Pola opracowania karty

#### Autor karty
- **Typ**: edytowalny ComboBox
- **Opis**: Imię i nazwisko osoby opracowującej kartę

#### Punkt znalezienia
- **Typ**: LineEdit
- **Opis**: Współrzędne lub odniesienie przestrzenne punktu znalezienia

---

## Zakładki karty

### Zakładka 1: Opis

Główna zakładka zawiera tekstowy opis zabytku i zarządzanie mediami.

![Tab Descrizione](images/08_scheda_inventario_materiali/08_tab_descrizione.png)
*Rycina 8: Zakładka Opis*

#### Pole Opis
- **Typ**: wielowierszowy TextEdit
- **Sugerowana zawartość**:
  - Ogólny kształt
  - Zachowane części
  - Cechy technologiczne
  - Zdobienia
  - Analogie typologiczne

#### Datowanie zabytku
- **Typ**: edytowalny ComboBox
- **Opis**: Ramy chronologiczne zabytku
- **Format**: tekstowy (np. „I w. p.n.e.”, „II-III w. n.e.”)

#### Przeglądarka mediów
Obszar do wyświetlania obrazów powiązanych z zabytkiem:
- **Pokaż wszystkie obrazy**: wczytuje wszystkie powiązane zdjęcia
- **Szukaj obrazów**: wyszukiwanie w obrazach
- **Usuń tag**: usuwa powiązanie obraz–zabytek
- **SketchGPT**: generuje opis AI na podstawie obrazu

### Zakładka 2: Diapozytywy

Zarządzanie tradycyjną dokumentacją fotograficzną.

![Tab Diapositive](images/08_scheda_inventario_materiali/09_tab_diapositive.png)
*Rycina 9: Zakładka Diapozytywy*

#### Tabela diapozytywów
| Kolumna | Opis |
|---------|-------------|
| Kod | Kod identyfikacyjny diapozytywu |
| Nr | Kolejny numer |

#### Tabela negatywów
| Kolumna | Opis |
|---------|-------------|
| Kod | Kod rolki negatywu |
| Nr | Numer klatki |

#### Pola dodatkowe
- **Photo ID**: nazwy powiązanych zdjęć (wypełniane automatycznie)
- **Drawing ID**: nazwy powiązanych rysunków (wypełniane automatycznie)

### Zakładka 3: Dane ilościowe

Podstawowa zakładka do analizy ilościowej, zwłaszcza ceramiki.

![Tab Dati Quantitativi](images/08_scheda_inventario_materiali/10_tab_dati_quantitativi.png)
*Rycina 10: Zakładka Dane ilościowe*

#### Tabela elementów zabytku
Pozwala zapisać poszczególne elementy, z których składa się zabytek:

| Kolumna | Opis | Przykład |
|---------|-------------|---------|
| Znaleziony element | Część naczynia | Wylew, Brzusiec, Dno, Ucho |
| Rodzaj ilości | Stan fragmentu | Fragment, Całość |
| Ilość | Liczba kawałków | 5 |

#### Pola kwantyfikacji ceramiki

| Pole | Opis |
|-------|-------------|
| **Formy minimalne** | Minimalna liczba naczyń (NMI) |
| **Formy maksymalne** | Maksymalna liczba naczyń |
| **Razem fragmentów** | Liczone automatycznie z tabeli elementów |
| **Waga** | Waga w gramach |
| **Średnica wylewu** | Średnica wylewu w cm |
| **EVE wylewu** | Estimated Vessel Equivalent (procent zachowanego wylewu) |

![Campi Ceramica](images/08_scheda_inventario_materiali/11_campi_ceramica.png)
*Rycina 11: Pola przeznaczone dla ceramiki*

#### Przycisk obliczania sumy fragmentów
Automatycznie oblicza łączną liczbę fragmentów, sumując ilości z tabeli elementów.

#### Tabela pomiarów
Pozwala zapisać wiele pomiarów:

| Kolumna | Opis |
|---------|-------------|
| Typ pomiaru | Wysokość, Szerokość, Grubość itd. |
| Jednostka miary | cm, mm, m |
| Wartość | Wartość liczbowa |

### Zakładka 4: Technologie

Zapisywanie technik wytwarzania i zdobienia.

![Tab Tecnologie](images/08_scheda_inventario_materiali/12_tab_tecnologie.png)
*Rycina 12: Zakładka Technologie*

#### Tabela technologii

| Kolumna | Opis | Przykład |
|---------|-------------|---------|
| Rodzaj technologii | Kategoria techniczna | Wytwarzanie, Zdobienie |
| Położenie | Gdzie się znajduje | Wewnątrz, Na zewnątrz, Brzusiec |
| Ilość | Jeśli dotyczy | - |
| Jednostka miary | Jeśli dotyczy | - |

#### Pola przeznaczone dla ceramiki

| Pole | Opis |
|-------|-------------|
| **Masa ceramiczna** | Rodzaj masy (oczyszczona, półoczyszczona, gruboziarnista) |
| **Powłoka** | Rodzaj powłoki (pokost, angoba, szkliwo) |

### Zakładka 5: Bibliografia

Zarządzanie bibliografią porównawczą.

![Tab Rif Biblio](images/08_scheda_inventario_materiali/13_tab_rif_biblio.png)
*Rycina 13: Zakładka Bibliografia*

#### Tabela odniesień

| Kolumna | Opis |
|---------|-------------|
| Autor | Nazwisko autora/autorów |
| Rok | Rok publikacji |
| Tytuł | Tytuł skrócony |
| Strona | Odniesienie do strony |
| Rycina | Odniesienie do ryciny/tablicy |

### Zakładka 6: Kwantyfikacje

Zakładka do generowania wykresów i statystyk z danych.

![Tab Quantificazioni](images/08_scheda_inventario_materiali/14_tab_quantificazioni.png)
*Rycina 14: Zakładka Kwantyfikacje*

#### Dostępne rodzaje kwantyfikacji

| Rodzaj | Opis |
|------|-------------|
| **Formy minimalne** | Wykres według NMI |
| **Formy maksymalne** | Wykres według liczby maksymalnej |
| **Razem fragmentów** | Wykres według liczby fragmentów |
| **Waga** | Wykres według wagi |
| **EVE wylewu** | Wykres według EVE |

#### Parametry grupowania

Wykresy można grupować według:
- Rodzaju zabytku
- Klasy materiału
- Definicji
- Masy ceramicznej
- Powłoki
- Typu
- Datowania
- RA
- Roku

---

## Pasek narzędzi DBMS

Pasek narzędzi zawiera wszystkie narzędzia do zarządzania rekordami.

![Toolbar DBMS](images/08_scheda_inventario_materiali/15_toolbar_dbms.png)
*Rycina 15: Pełny pasek narzędzi DBMS*

### Przyciski standardowe

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| Connection test | Test połączenia | Sprawdza połączenie z bazą danych |
| First/Prev/Next/Last | Nawigacja | Nawigacja między rekordami |
| New record | Nowy | Tworzy nowy zabytek |
| Save | Zapisz | Zapisuje zmiany |
| Delete | Usuń | Usuwa bieżący zabytek |
| View all | Wszystkie | Wyświetla rekordy bieżącego stanowiska |
| New search | Wyszukiwanie | Włącza tryb wyszukiwania |
| Search!!! | Wykonaj | Wykonuje wyszukiwanie |
| Order by | Sortuj | Sortuje rekordy |

### Przyciski specjalne

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| GIS | Pokaż w GIS | Pokazuje zabytek na mapie |
| PDF | Eksport PDF | Generuje kartę PDF |
| Sheet | Eksport listy | Generuje wykaz PDF |
| Excel | Eksport Excel | Eksportuje do formatu Excel/CSV |
| A5 | Eksport A5 | Generuje etykietę w formacie A5 |
| Quant | Kwantyfikacje | Otwiera panel kwantyfikacji |

---

## Zarządzanie mediami

### Powiązywanie obrazów

![Gestione Media](images/08_scheda_inventario_materiali/16_gestione_media.png)
*Rycina 16: Zarządzanie mediami i obrazami*

#### Przeciągnij i upuść
Możesz przeciągać bezpośrednio na listę obrazy, filmy, modele 3D (także GLB i GLTF) i dokumenty (PDF, Word, Excel, CSV, TXT…), aby powiązać je z zabytkiem; dokumenty otwierają się w programie systemowym.

#### Przyciski mediów

| Przycisk | Funkcja |
|----------|----------|
| **Wszystkie obrazy** | Wczytuje wszystkie powiązane obrazy |
| **Szukaj obrazów** | Otwiera wyszukiwanie w obrazach |
| **Usuń tag** | Usuwa bieżące powiązanie |

### Przeglądarka obrazów

Dwukrotne kliknięcie obrazu na liście otwiera pełną przeglądarkę z funkcjami:
- Powiększanie
- Przesuwanie
- Obracanie
- Informacje EXIF

### Odtwarzacz wideo

Dla zabytków z powiązanymi filmami dostępny jest wbudowany odtwarzacz do:
- Odtwarzania filmów z artefaktami
- Wyświetlania modeli 3D (jeśli są dostępne)

---

## Funkcje GIS

### Wizualizacja na mapie

![GIS Integration](images/08_scheda_inventario_materiali/17_gis_integration.png)
*Rycina 17: Zabytek wyświetlony na mapie*

#### Przycisk GIS (przełącznik)
- **Włączony**: zabytek jest wyróżniony na mapie QGIS
- **Wyłączony**: brak wizualizacji
- **Skrót**: Ctrl+G

#### Wymagania
- Zabytek musi mieć określoną JS, z której pochodzi
- JS musi mieć geometrię w warstwie GIS

### Wybór z mapy

Możesz wybrać zabytek, klikając na mapie:
1. Włącz narzędzie zaznaczania w QGIS
2. Kliknij interesującą Cię JS
3. Zabytki z tej JS zostaną przefiltrowane w karcie

---

## Kwantyfikacje i statystyki

### Dostęp do kwantyfikacji

1. Kliknij przycisk **Quant** na pasku narzędzi
2. Wybierz rodzaj kwantyfikacji
3. Wybierz parametry grupowania
4. Kliknij OK

![Pannello Quantificazioni](images/08_scheda_inventario_materiali/18_pannello_quant.png)
*Rycina 18: Panel wyboru kwantyfikacji*

### Rodzaje wykresów

#### Wykres słupkowy
Pokazuje rozkład według wybranej kategorii.

![Grafico Barre](images/08_scheda_inventario_materiali/19_grafico_barre.png)
*Rycina 19: Przykład wykresu słupkowego*

### Eksport kwantyfikacji

Dane kwantyfikacji są automatycznie eksportowane do:
- Pliku CSV w folderze `pyarchinit_Quantificazioni_folder`
- Wykresu wyświetlanego na ekranie

---

## Eksport i raporty

### Eksport pojedynczej karty do PDF

![Export PDF](images/08_scheda_inventario_materiali/20_export_pdf.png)
*Rycina 20: Przycisk eksportu PDF*

Generuje pełną kartę PDF bieżącego zabytku zawierającą:
- Wszystkie dane identyfikacyjne
- Opis
- Dane ilościowe
- Odniesienia bibliograficzne
- Powiązane obrazy (jeśli są dostępne)

### Eksport listy do PDF

Generuje wykaz PDF wszystkich wyświetlanych zabytków (wynik bieżącego wyszukiwania):
- Tabela zbiorcza
- Podstawowe dane każdego zabytku

### Eksport A5 (etykiety)

![Export A5](images/08_scheda_inventario_materiali/21_export_a5.png)
*Rycina 21: Przykład etykiety A5*

Generuje etykiety w formacie A5 do:
- Oznaczania skrzynek
- Etykietowania zabytków
- Kart ruchomych

Konfiguracja ścieżki PDF:
1. Kliknij ikonę folderu obok pola ścieżki
2. Wybierz folder docelowy
3. Kliknij „Eksportuj A5”

### Eksport Excel/CSV

Eksportuje dane w formie tabelarycznej do:
- Zewnętrznych opracowań statystycznych
- Importu w innych programach
- Archiwizacji

---

## Integracja z AI

### SketchGPT

![SketchGPT](images/08_scheda_inventario_materiali/22_sketchgpt.png)
*Rycina 22: Przycisk SketchGPT*

Funkcja AI do automatycznego generowania opisów zabytków na podstawie obrazów.

#### Użycie

1. Powiąż obraz z zabytkiem
2. Kliknij przycisk **SketchGPT**
3. Wybierz obraz do analizy
4. Wybierz model GPT (gpt-4-vision, gpt-4o)
5. System wygeneruje opis archeologiczny

#### Wynik

Wygenerowany opis zawiera:
- Identyfikację rodzaju zabytku
- Opis widocznych cech
- Możliwe analogie typologiczne
- Propozycje datowania

> **Uwaga**: Wymaga skonfigurowanego klucza API OpenAI.

---

## Przepływ pracy

### Tworzenie nowego zabytku

#### Krok 1: Otwarcie karty
1. Otwórz kartę inwentarza zabytków
2. Sprawdź połączenie z bazą danych

![Workflow Step 1](images/08_scheda_inventario_materiali/23_workflow_step1.png)
*Rycina 23: Otwarcie karty*

#### Krok 2: Nowy rekord
1. Kliknij **New record**
2. Status zmienia się na „Nowy rekord”

![Workflow Step 2](images/08_scheda_inventario_materiali/24_workflow_step2.png)
*Rycina 24: Nowy rekord*

#### Krok 3: Dane identyfikacyjne
1. Sprawdź/wybierz **Stanowisko**
2. Wpisz **Numer inwentarzowy** (kolejny)
3. Wpisz **Obszar** i **JS**, z których pochodzi zabytek

![Workflow Step 3](images/08_scheda_inventario_materiali/25_workflow_step3.png)
*Rycina 25: Dane identyfikacyjne*

#### Krok 4: Klasyfikacja
1. Wybierz **Rodzaj zabytku**
2. Wybierz **Klasę materiału**
3. Wybierz/wpisz **Definicję**

![Workflow Step 4](images/08_scheda_inventario_materiali/26_workflow_step4.png)
*Rycina 26: Klasyfikacja*

#### Krok 5: Opis
1. Wypełnij pole **Opis** w zakładce Opis
2. Wybierz **Datowanie**
3. Powiąż ewentualne obrazy

![Workflow Step 5](images/08_scheda_inventario_materiali/27_workflow_step5.png)
*Rycina 27: Opis*

#### Krok 6: Dane ilościowe (dla ceramiki)
1. Otwórz zakładkę **Dane ilościowe**
2. Wpisz elementy do tabeli
3. Wypełnij formy minimalne/maksymalne
4. Wpisz wagę i wymiary

![Workflow Step 6](images/08_scheda_inventario_materiali/28_workflow_step6.png)
*Rycina 28: Dane ilościowe*

#### Krok 7: Magazyn
1. Wpisz **Nr skrzynki**
2. Wybierz **Miejsce przechowywania**
3. Podaj **Stan zachowania**

![Workflow Step 7](images/08_scheda_inventario_materiali/29_workflow_step7.png)
*Rycina 29: Dane magazynowe*

#### Krok 8: Zapisywanie
1. Kliknij **Save**
2. Sprawdź komunikat potwierdzenia
3. Rekord jest teraz zapisany w bazie danych

![Workflow Step 8](images/08_scheda_inventario_materiali/30_workflow_step8.png)
*Rycina 30: Zapisywanie*

### Wyszukiwanie zabytków

#### Wyszukiwanie proste
1. Kliknij **New search**
2. Wypełnij wybrane pola wyszukiwania
3. Kliknij **Search!!!**

#### Wyszukiwanie według JS
1. Włącz wyszukiwanie
2. Wpisz tylko numer JS w polu JS
3. Wykonaj wyszukiwanie

---

## Dobre praktyki

### Numeracja inwentarza

- Stosuj numerację kolejną bez przerw
- Jeden numer = jeden zabytek (lub jednorodna grupa)
- Dokumentuj przyjęte kryterium inwentaryzacji

### Klasyfikacja

- Używaj słowników kontrolowanych dla klas
- Zachowuj spójność w definiowaniu typów
- W razie potrzeby aktualizuj tezaurus

### Kwantyfikacja ceramiki

Aby kwantyfikacja była poprawna:
1. **Formy minimalne (NMI)**: licz tylko elementy diagnostyczne (wylewy, charakterystyczne dna)
2. **EVE**: mierz procent zachowanego obwodu
3. **Waga**: waż wszystkie fragmenty z grupy

### Dokumentacja fotograficzna

- Fotografuj wszystkie zabytki diagnostyczne
- Umieszczaj na zdjęciach skalę metryczną
- Wiąż zdjęcia za pomocą menedżera mediów

### Powiązanie z JS

- Zawsze sprawdzaj, czy JS istnieje, zanim ją powiążesz
- Dla zabytków z czyszczenia/powierzchni używaj odpowiednich JS
- Dokumentuj przypadki zabytków poza kontekstem

---

## Rozwiązywanie problemów

### Częste problemy

#### Zduplikowany numer inwentarzowy
- **Błąd**: „Istnieje już rekord z tym numerem inwentarzowym”
- **Przyczyna**: Numer jest już użyty dla tego stanowiska
- **Rozwiązanie**: Sprawdź następny wolny numer za pomocą „View all”

#### Obrazy się nie wyświetlają
- **Przyczyna**: Nieprawidłowa ścieżka obrazów
- **Rozwiązanie**:
  1. Sprawdź konfigurację ścieżki w ustawieniach (Settings)
  2. Sprawdź, czy obrazy znajdują się we właściwym folderze
  3. Powiąż obrazy ponownie

#### Puste kwantyfikacje
- **Przyczyna**: Pola ilościowe nie są wypełnione
- **Rozwiązanie**: Wypełnij formy minimalne/maksymalne lub liczbę fragmentów

#### Pusty eksport PDF
- **Przyczyna**: Nie wybrano żadnego rekordu
- **Rozwiązanie**: Upewnij się, że wyświetlany jest co najmniej jeden rekord

#### GIS nie działa
- **Przyczyna**: JS nie ma geometrii lub warstwa nie jest wczytana
- **Rozwiązanie**:
  1. Sprawdź, czy warstwa JS jest wczytana w QGIS
  2. Sprawdź, czy JS ma powiązaną geometrię

---

## Samouczki wideo

### Wideo 1: Przegląd karty inwentarza
*Czas trwania: 5-6 minut*

[Miejsce na samouczek wideo]

**Zawartość:**
- Ogólny interfejs
- Nawigacja między zakładkami
- Główne funkcje

### Wideo 2: Pełne opracowanie ceramiki
*Czas trwania: 8-10 minut*

[Miejsce na samouczek wideo]

**Zawartość:**
- Wypełnianie wszystkich pól
- Kwantyfikacja ceramiki
- Elementy zabytku
- Technologie

### Wideo 3: Zarządzanie mediami i zdjęciami
*Czas trwania: 4-5 minut*

[Miejsce na samouczek wideo]

**Zawartość:**
- Powiązywanie obrazów
- Przeglądarka
- SketchGPT

### Wideo 4: Eksport i kwantyfikacje
*Czas trwania: 5-6 minut*

[Miejsce na samouczek wideo]

**Zawartość:**
- Eksport PDF
- Eksport Excel
- Wykresy kwantyfikacji

---

## Podsumowanie pól bazy danych

| Pole | Typ | Baza danych | Obowiązkowe |
|-------|------|----------|--------------|
| Stanowisko | Text | sito | Tak |
| Numer inwentarzowy | Integer | numero_inventario | Tak |
| Rodzaj zabytku | Text | tipo_reperto | Tak |
| Klasa materiału | Text | criterio_schedatura | Nie |
| Definicja | Text | definizione | Nie |
| Opis | Text | descrizione | Nie |
| Obszar | Text | area | Nie |
| JS | Text | us | Nie |
| Umyty | String(3) | lavato | Nie |
| Nr skrzynki | Text | nr_cassa | Nie |
| Miejsce przechowywania | Text | luogo_conservazione | Nie |
| Stan zachowania | String(200) | stato_conservazione | Nie |
| Datowanie | String(200) | datazione_reperto | Nie |
| Formy minimalne | Integer | forme_minime | Nie |
| Formy maksymalne | Integer | forme_massime | Nie |
| Razem fragmentów | Integer | totale_frammenti | Nie |
| Masa ceramiczna | String(200) | corpo_ceramico | Nie |
| Powłoka | String(200) | rivestimento | Nie |
| Średnica wylewu | Numeric | diametro_orlo | Nie |
| Waga | Numeric | peso | Nie |
| Typ | String(200) | tipo | Nie |
| EVE wylewu | Numeric | eve_orlo | Nie |
| Wybrany do opracowania | String(3) | repertato | Nie |
| Diagnostyczny | String(3) | diagnostico | Nie |
| RA | Integer | n_reperto | Nie |
| Rodzaj pojemnika | String(200) | tipo_contenitore | Nie |
| Struktura | String(200) | struttura | Nie |
| Rok | Integer | years | Nie |

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - Archaeological Data Management*
