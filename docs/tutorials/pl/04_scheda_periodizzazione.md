# Samouczek 04: Karta periodyzacji

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Otwieranie karty](#otwieranie-karty)
3. [Interfejs użytkownika](#interfejs-użytkownika)
4. [Podstawowe pojęcia](#podstawowe-pojęcia)
5. [Pola karty](#pola-karty)
6. [Pasek narzędzi DBMS](#pasek-narzędzi-dbms)
7. [Funkcje GIS](#funkcje-gis)
8. [Eksport PDF](#eksport-pdf)
9. [Integracja z AI](#integracja-z-ai)
10. [Przepływ pracy](#przepływ-pracy)
11. [Dobre praktyki](#dobre-praktyki)
12. [Rozwiązywanie problemów](#rozwiązywanie-problemów)

---

## Wprowadzenie

**Karta periodyzacji** to podstawowe narzędzie do zarządzania fazami chronologicznymi wykopalisk archeologicznych. Pozwala zdefiniować okresy i fazy charakteryzujące sekwencję stratygraficzną stanowiska, przypisując każdej parze okres/faza datowanie chronologiczne i opis.

### Cel karty

- Zdefiniowanie sekwencji chronologicznej wykopalisk
- Przypisanie okresów i faz do jednostek stratygraficznych
- Zarządzanie chronologią bezwzględną (lata) i względną (okresy historyczne)
- Wyświetlanie JS według okresu/fazy na mapie GIS
- Generowanie raportów PDF z periodyzacją

### Związek z innymi kartami

Karta periodyzacji jest ściśle powiązana z:
- **Kartą JS/JSM**: każda JS jest przypisana do okresu i fazy
- **Kartą stanowiska**: okresy są właściwe dla danego stanowiska
- **Macierzą Harrisa**: okresy kolorują macierz według faz chronologicznych

![Panoramica Scheda Periodizzazione](images/04_scheda_periodizzazione/01_panoramica.png)
*Rycina 1: Ogólny widok karty periodyzacji*

---

## Otwieranie karty

### Z menu

1. Otwórz QGIS z aktywną wtyczką PyArchInit
2. Menu **PyArchInit** → **Archaeological record management** → **Excavation - Loss of use calculation** → **Period and Phase**

![Menu Periodizzazione](images/04_scheda_periodizzazione/02_menu_accesso.png)
*Rycina 2: Otwieranie karty z menu*

### Z paska narzędzi

1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Periodyzacja** (ikona stanowiska z zegarem)

![Toolbar Periodizzazione](images/04_scheda_periodizzazione/03_toolbar_accesso.png)
*Rycina 3: Ikona na pasku narzędzi*

---

## Interfejs użytkownika

Interfejs karty periodyzacji jest zorganizowany w prosty i przejrzysty sposób:

![Interfaccia Completa](images/04_scheda_periodizzazione/04_interfaccia_completa.png)
*Rycina 4: Pełny układ interfejsu*

### Główne obszary

| Obszar | Opis |
|------|-------------|
| **1. Pasek narzędzi DBMS** | Pasek narzędzi do nawigacji i zarządzania rekordami |
| **2. Wskaźniki stanu** | DB Info, Status, Sortowanie |
| **3. Dane identyfikacyjne** | Stanowisko, Okres, Faza, Kod okresu |
| **4. Dane opisowe** | Tekstowy opis okresu |
| **5. Chronologia** | Rok początkowy i końcowy |
| **6. Datowanie rozszerzone** | Wybór ze słownika epok historycznych |

---

## Podstawowe pojęcia

### Okres i faza

System periodyzacji w PyArchInit opiera się na dwupoziomowej strukturze hierarchicznej:

#### Okres
**Okres** to makrofaza chronologiczna wykopalisk. Jest oznaczony liczbą całkowitą (1, 2, 3, ...) i odpowiada głównym podziałom sekwencji stratygraficznej.

Przykłady okresów:
- Okres 1: epoka współczesna
- Okres 2: średniowiecze
- Okres 3: okres rzymski cesarski
- Okres 4: okres rzymski republikański

#### Faza
**Faza** to wewnętrzny podział okresu. Również jest oznaczona liczbą całkowitą i pozwala bardziej szczegółowo opisać sekwencję.

Przykłady faz w Okresie 3 (okres rzymski cesarski):
- Faza 1: III-IV wiek n.e.
- Faza 2: II wiek n.e.
- Faza 3: I wiek n.e.

### Kod okresu

**Kod okresu** to unikalny identyfikator liczbowy, który łączy parę okres/faza z JS. Gdy w karcie JS przypisujesz okres/fazę do JS, używany jest właśnie ten kod.

> **Ważne**: Kod okresu musi być unikalny dla każdej kombinacji stanowisko/okres/faza.

Przy imporcie pliku em.json (samouczek 36) okresy, które nie mają kodu, otrzymują go kolejno — 1, 2, 3… w kolejności okresu i fazy — a JS otrzymują swój kod okresu (od wersji 5.13.125-alpha).

### Schemat pojęciowy

```
Stanowisko
└── Okres 1 (epoka współczesna)
│   ├── Faza 1 → Kod 101
│   └── Faza 2 → Kod 102
├── Okres 2 (średniowiecze)
│   ├── Faza 1 → Kod 201
│   ├── Faza 2 → Kod 202
│   └── Faza 3 → Kod 203
└── Okres 3 (okres rzymski)
    ├── Faza 1 → Kod 301
    └── Faza 2 → Kod 302
```

---

## Pola karty

### Pola identyfikacyjne

#### Stanowisko
- **Typ**: ComboBox (tylko do odczytu w trybie przeglądania)
- **Obowiązkowe**: Tak
- **Opis**: Wybiera stanowisko archeologiczne, do którego należy periodyzacja
- **Uwagi**: Jeśli w konfiguracji ustawiono domyślne stanowisko, to pole będzie wypełnione z góry i nie da się go zmienić

![Campo Sito](images/04_scheda_periodizzazione/05_campo_sito.png)
*Rycina 5: Pole wyboru stanowiska*

#### Okres
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Tak
- **Wartości**: liczby całkowite od 1 do 15 (predefiniowane) lub wartości własne
- **Opis**: Numer okresu chronologicznego
- **Uwagi**: Niskie numery oznaczają okresy najmłodsze, wysokie numery — okresy najstarsze

#### Faza
- **Typ**: edytowalny ComboBox
- **Obowiązkowe**: Tak
- **Wartości**: liczby całkowite od 1 do 15 (predefiniowane) lub wartości własne
- **Opis**: Numer fazy w obrębie okresu

![Campi Periodo e Fase](images/04_scheda_periodizzazione/06_campi_periodo_fase.png)
*Rycina 6: Pola Okres i Faza*

#### Kod okresu
- **Typ**: LineEdit (tekst)
- **Obowiązkowe**: Nie (ale zdecydowanie zalecane)
- **Opis**: Unikalny kod liczbowy identyfikujący parę okres/faza
- **Wskazówka**: Stosuj konwencję w rodzaju `[okres][faza]` (np. 101, 102, 201, 301)

![Campo Codice Periodo](images/04_scheda_periodizzazione/07_codice_periodo.png)
*Rycina 7: Pole Kod okresu*

### Pola opisowe

#### Opis
- **Typ**: TextEdit (wielowierszowy)
- **Obowiązkowe**: Nie
- **Opis**: Tekstowy opis okresu/fazy
- **Sugerowana treść**:
  - Ogólna charakterystyka okresu
  - Powiązane wydarzenia historyczne
  - Spodziewane typy struktur/materiałów
  - Odniesienia bibliograficzne

![Campo Descrizione](images/04_scheda_periodizzazione/08_campo_descrizione.png)
*Rycina 8: Pole opisu*

### Pola chronologiczne

#### Chronologia początkowa
- **Typ**: LineEdit (liczbowy)
- **Obowiązkowe**: Nie
- **Format**: rok jako liczba
- **Uwagi**:
  - Wartości dodatnie = n.e.
  - Wartości ujemne = p.n.e.
  - Przykład: `-100` dla 100 p.n.e., `200` dla 200 n.e.

#### Chronologia końcowa
- **Typ**: LineEdit (liczbowy)
- **Obowiązkowe**: Nie
- **Format**: rok jako liczba (te same konwencje co dla Chronologii początkowej)

> **Uwaga**: jeśli daty p.n.e. wpiszesz jako liczby dodatnie (np. `1650` zamiast `-1650`), okres zostanie uporządkowany jak daty n.e., a kolejność okresów w eksportach macierzy Harrisa i Extended Matrix będzie błędna (etykiety „n.e.” zamiast „p.n.e.”). Wtyczka ostrzega teraz podczas eksportu, gdy Chronologia początkowa jest większa od końcowej.

![Campi Cronologia](images/04_scheda_periodizzazione/09_campi_cronologia.png)
*Rycina 9: Pola Chronologia początkowa i końcowa*

#### Datowanie rozszerzone (epoki historyczne)
- **Typ**: edytowalny ComboBox z wczytanym słownikiem
- **Obowiązkowe**: Nie
- **Opis**: Wybór ze słownika predefiniowanych epok historycznych
- **Funkcja automatyczna**: po wybraniu epoki pola Chronologia początkowa i końcowa wypełniają się automatycznie
- **Wartości spoza listy**: datowanie, którego nie ma wśród wczytanych epok (na przykład „II A.D.” z pliku em.json z EMStudio), jest widoczne i zapisywane bez zmian. Przed wersją 5.13.125-alpha pierwszy rekord wyświetlany po otwarciu karty przyjmował pierwszą epokę z listy („Eta Contemporanea - XXI secolo”), a jego zapisanie utrwalało ją w bazie.

![Datazione Estesa](images/04_scheda_periodizzazione/10_datazione_estesa.png)
*Rycina 10: ComboBox Datowanie rozszerzone z wczytanymi epokami*

### Słownik epok historycznych

Słownik obejmuje szeroki zakres okresów historycznych:

| Kategoria | Przykłady |
|-----------|--------|
| **Epoka współczesna** | XXI wiek, XX wiek |
| **Epoka nowożytna** | XIX-XVI wiek |
| **Średniowiecze** | XV-VIII wiek |
| **Starożytność** | VII-I wiek |
| **Cesarstwo rzymskie** | Konkretne okresy (julijsko-klaudyjski, flawijski itd.) |
| **Cesarstwo bizantyjskie** | Konkretne okresy |
| **Pradzieje** | paleolit, mezolit, neolit, epoka brązu, epoka żelaza |

---

## Pasek narzędzi DBMS

Pasek narzędzi DBMS umożliwia pełne zarządzanie rekordami:

![Toolbar DBMS](images/04_scheda_periodizzazione/11_toolbar_dbms.png)
*Rycina 11: Pełny pasek narzędzi DBMS*

### Przyciski nawigacji

| Ikona | Nazwa | Funkcja | Skrót |
|-------|------|----------|-------------|
| ![First](images/icons/first.png) | First | Przejdź do pierwszego rekordu | - |
| ![Prev](images/icons/prev.png) | Prev | Przejdź do poprzedniego rekordu | - |
| ![Next](images/icons/next.png) | Next | Przejdź do następnego rekordu | - |
| ![Last](images/icons/last.png) | Last | Przejdź do ostatniego rekordu | - |

### Przyciski zarządzania rekordami

| Ikona | Nazwa | Funkcja |
|-------|------|----------|
| ![New](images/icons/new.png) | New record | Tworzy nowy rekord |
| ![Save](images/icons/save.png) | Save | Zapisuje zmiany |
| ![Delete](images/icons/delete.png) | Delete | Usuwa bieżący rekord |
| ![View All](images/icons/view_all.png) | View all | Wyświetla rekordy bieżącego stanowiska |

### Przyciski wyszukiwania

| Ikona | Nazwa | Funkcja |
|-------|------|----------|
| ![New Search](images/icons/new_search.png) | New search | Włącza tryb wyszukiwania |
| ![Search](images/icons/search.png) | Search!!! | Wykonuje wyszukiwanie |
| ![Sort](images/icons/sort.png) | Order by | Sortuje rekordy |

### Wskaźniki stanu

![Indicatori Stato](images/04_scheda_periodizzazione/12_indicatori_stato.png)
*Rycina 12: Wskaźniki stanu*

| Wskaźnik | Opis |
|------------|-------------|
| **Status** | Bieżący tryb: „Przeglądaj” (browse), „Szukaj” (wyszukiwanie), „Nowy rekord” |
| **Sortowanie** | „Nieposortowane” lub „Posortowane” |
| **record n.** | Numer bieżącego rekordu |
| **record tot.** | Łączna liczba rekordów |

---

## Funkcje GIS

Karta periodyzacji oferuje rozbudowane funkcje wizualizacji GIS, które pozwalają zobaczyć JS przypisane do każdego okresu/fazy.

### Przyciski GIS

![Pulsanti GIS](images/04_scheda_periodizzazione/13_pulsanti_gis.png)
*Rycina 13: Przyciski wizualizacji GIS*

#### Pokaż pojedynczy okres (ikona GIS)
- **Funkcja**: Wczytuje na mapę QGIS wszystkie JS przypisane do bieżącego okresu/fazy
- **Wymaganie**: Pole Kod okresu musi być wypełnione
- **Wczytane warstwy**: JS i JSM przefiltrowane według kodu okresu

#### Pokaż wszystkie okresy - JS (ikona wielu warstw)
- **Funkcja**: Wczytuje na mapę wszystkie okresy jako osobne warstwy (tylko JS)
- **Wynik**: Jedna warstwa dla każdej kombinacji okres/faza

#### Pokaż wszystkie okresy - JSM (ikona GIS3)
- **Funkcja**: Wczytuje na mapę wszystkie okresy jako osobne warstwy (tylko JSM)
- **Wynik**: Jedna warstwa dla każdej kombinacji okres/faza dla jednostek murów

### Wizualizacja na mapie

![Mappa con Periodi](images/04_scheda_periodizzazione/14_mappa_periodi.png)
*Rycina 14: JS wyświetlone według okresu na mapie QGIS*

Gdy wczytujesz warstwy według okresu:
- Każdy okres/faza ma wyróżniający się kolor
- JS są filtrowane według przypisanego kodu okresu
- Możesz włączać/wyłączać poszczególne warstwy

---

## Eksport PDF

Karta oferuje dwa tryby eksportu do PDF:

### Eksport pojedynczej karty

![Pulsante PDF Scheda](images/04_scheda_periodizzazione/15_pulsante_pdf_scheda.png)
*Rycina 15: Przycisk eksportu karty do PDF*

- **Ikona**: PDF
- **Funkcja**: Generuje PDF z danymi bieżącego okresu/fazy
- **Zawartość**:
  - Informacje identyfikacyjne (Stanowisko, Okres, Faza)
  - Chronologia (początkowa, końcowa, datowanie rozszerzone)
  - Pełny opis

### Eksport listy periodyzacji

![Pulsante PDF Lista](images/04_scheda_periodizzazione/16_pulsante_pdf_lista.png)
*Rycina 16: Przycisk eksportu listy do PDF*

- **Ikona**: Arkusz/Sheet
- **Funkcja**: Generuje PDF z listą wszystkich okresów/faz stanowiska
- **Zawartość**: Tabela zbiorcza ze wszystkimi okresami

### Przykład wygenerowanego PDF

![Esempio PDF](images/04_scheda_periodizzazione/17_esempio_pdf.png)
*Rycina 17: Przykład wygenerowanego PDF*

---

## Integracja z AI

Karta periodyzacji ma integrację z GPT, która podsuwa automatyczne propozycje opisu okresów historycznych.

### Przycisk Sugestie

![Pulsante Suggerimenti](images/04_scheda_periodizzazione/18_pulsante_suggerimenti.png)
*Rycina 18: Przycisk Sugestie AI*

### Jak to działa

1. Wybierz epokę historyczną w polu **Datowanie rozszerzone**
2. Kliknij przycisk **Sugestie**
3. Wybierz model GPT (gpt-4o lub gpt-4)
4. System automatycznie generuje:
   - Opis okresu historycznego
   - 3 trafne linki do Wikipedii
5. Wygenerowany tekst możesz wstawić do pola Opis

### Konfiguracja klucza API

Aby korzystać z tej funkcji:
1. Uzyskaj klucz API od OpenAI
2. Przy pierwszym użyciu system poprosi o wpisanie klucza
3. Klucz zostanie zapisany w `PYARCHINIT_HOME/bin/gpt_api_key.txt`

> **Uwaga**: Ta funkcja wymaga połączenia z internetem i konta OpenAI z dostępnymi środkami.

---

## Przepływ pracy

### Tworzenie nowej periodyzacji

#### Krok 1: Otwarcie karty
1. Otwórz kartę periodyzacji z menu lub z paska narzędzi
2. Sprawdź połączenie z bazą danych (wskaźnik Status)

![Workflow Step 1](images/04_scheda_periodizzazione/19_workflow_step1.png)
*Rycina 19: Otwarcie karty*

#### Krok 2: Nowy rekord
1. Kliknij przycisk **New record**
2. Status zmienia się na „Nowy rekord”
3. Pola stają się edytowalne

![Workflow Step 2](images/04_scheda_periodizzazione/20_workflow_step2.png)
*Rycina 20: Kliknięcie New record*

#### Krok 3: Wybór stanowiska
1. Jeśli nie jest ustawione z góry, wybierz **Stanowisko** z listy rozwijanej
2. Stanowisko musi już istnieć w karcie stanowiska

![Workflow Step 3](images/04_scheda_periodizzazione/21_workflow_step3.png)
*Rycina 21: Wybór stanowiska*

#### Krok 4: Określenie okresu i fazy
1. Wybierz lub wpisz numer **Okresu**
2. Wybierz lub wpisz numer **Fazy**
3. Wpisz unikalny **Kod okresu**

![Workflow Step 4](images/04_scheda_periodizzazione/22_workflow_step4.png)
*Rycina 22: Określenie okresu i fazy*

#### Krok 5: Chronologia
1. Wybierz **Datowanie rozszerzone** ze słownika epok
2. Pola Chronologia początkowa i końcowa wypełnią się automatycznie
3. Możesz też wpisać lata ręcznie

![Workflow Step 5](images/04_scheda_periodizzazione/23_workflow_step5.png)
*Rycina 23: Ustawianie chronologii*

#### Krok 6: Opis
1. Wypełnij pole **Opis** informacjami o okresie
2. Opcjonalnie: użyj przycisku **Sugestie**, aby uzyskać tekst od AI

![Workflow Step 6](images/04_scheda_periodizzazione/24_workflow_step6.png)
*Rycina 24: Wypełnianie opisu*

#### Krok 7: Zapisywanie
1. Kliknij przycisk **Save**
2. Rekord zostanie zapisany w bazie danych
3. Status wraca do „Przeglądaj”

![Workflow Step 7](images/04_scheda_periodizzazione/25_workflow_step7.png)
*Rycina 25: Zapisywanie*

### Zalecany schemat periodyzacji

Dla typowych wykopalisk zaleca się utworzenie periodyzacji według tego schematu:

| Okres | Faza | Kod | Opis |
|---------|------|--------|-------------|
| 1 | 1 | 101 | Epoka współczesna - warstwa orna |
| 1 | 2 | 102 | Epoka współczesna - porzucenie |
| 2 | 1 | 201 | Średniowiecze - faza późna |
| 2 | 2 | 202 | Średniowiecze - faza środkowa |
| 2 | 3 | 203 | Średniowiecze - faza wczesna |
| 3 | 1 | 301 | Okres rzymski - faza cesarska |
| 3 | 2 | 302 | Okres rzymski - faza republikańska |
| 4 | 1 | 401 | Okres przedrzymski |

---

## Poprawianie chronologii z panelu „Sprawdzanie relacji”

Lata okresu lub fazy (**Chronologia początkowa** i **Chronologia końcowa**, czyli `cron_iniziale` i `cron_finale`) możesz poprawić bezpośrednio z panelu **„Sprawdzanie relacji”** (zakładka okna importu/eksportu s3dgraphy; patrz samouczek 36, Extended Matrix i most s3dgraphy). Panel zgłasza **fazy z nakładającymi się przedziałami**, periodyzacje z **początkiem po końcu** (poprawka **nie** jest automatyczna: to zapewne daty p.n.e. bez znaku minus, a panel proponuje zapisać oba lata jako ujemne — `-1650` zamiast `1650`) oraz fazy **bez lat**, które pozostają tylko zgłoszone, bo nie ma skąd ich przejąć. Przed każdą poprawką tworzona jest automatyczna kopia zapasowa, a **Cofnij ostatnią poprawkę** wycofuje także zmiany zapisane w tej tabeli. Sprawdzanie dotyczy jednego stanowiska naraz: tego wybranego w panelu.

---

## Dobre praktyki

### Konwencje numeracji

1. **Okresy**: numeruj od najmłodszego (1) do najstarszego
2. **Fazy**: numeruj od najmłodszej (1) do najstarszej w obrębie okresu
3. **Kody**: stosuj wzór `[okres * 100 + faza]`, aby uzyskać unikalne kody

### Skuteczne opisy

Dobry opis okresu powinien zawierać:
- Ramy chronologiczne
- Główne cechy okresu
- Spodziewane typy struktur/materiałów
- Porównania z innymi współczesnymi stanowiskami
- Odniesienia bibliograficzne

### Zarządzanie chronologią

- Zawsze używaj lat liczbowych w chronologiach
- Dla dat p.n.e. używaj liczb ujemnych
- Sprawdzaj spójność: chronologia końcowa musi być >= początkowej (w wartości bezwzględnej dla p.n.e.)

### Powiązanie z JS

Po utworzeniu periodyzacji:
1. Otwórz kartę JS
2. W zakładce **Periodyzacja** przypisz okres początkowy/końcowy i fazę początkową/końcową
3. System automatycznie powiąże JS z periodyzacją

---

## Rozwiązywanie problemów

### Częste problemy

#### „Period code not add”
- **Przyczyna**: Pole Kod okresu jest puste
- **Rozwiązanie**: Wypełnij pole Kod okresu, zanim użyjesz funkcji GIS

#### Chronologia nie wypełnia się automatycznie
- **Przyczyna**: Wybrana epoka nie ma powiązanych danych
- **Rozwiązanie**: Sprawdź, czy epoka znajduje się w pliku CSV epok historycznych

#### Błąd przy zapisie: zduplikowany rekord
- **Przyczyna**: Istnieje już rekord z tą samą kombinacją Stanowisko/Okres/Faza
- **Rozwiązanie**: Sprawdź wartości i użyj unikalnej kombinacji

#### JS nie pojawiają się w wizualizacji GIS
- **Przyczyna**: JS nie mają przypisanego kodu okresu
- **Rozwiązanie**:
  1. Sprawdź w karcie JS, czy pola Okres/Faza są wypełnione
  2. Sprawdź, czy Kod okresu się zgadza

#### Sugestie AI nie działają
- **Przyczyna**: Brak klucza API lub klucz nieprawidłowy
- **Rozwiązanie**:
  1. Sprawdź połączenie z internetem
  2. Sprawdź ważność klucza API
  3. Zainstaluj ponownie biblioteki: `pip install --upgrade openai pydantic`

---

## Samouczki wideo

### Wideo 1: Przegląd karty periodyzacji
*Czas trwania: 3-4 minuty*

[Miejsce na samouczek wideo]

**Zawartość:**
- Otwieranie karty
- Opis interfejsu
- Nawigacja po rekordach

### Wideo 2: Tworzenie pełnej periodyzacji
*Czas trwania: 5-6 minut*

[Miejsce na samouczek wideo]

**Zawartość:**
- Tworzenie nowej periodyzacji
- Wypełnianie wszystkich pól
- Korzystanie ze słownika epok
- Zapisywanie

### Wideo 3: Wizualizacja GIS według okresu
*Czas trwania: 3-4 minuty*

[Miejsce na samouczek wideo]

**Zawartość:**
- Korzystanie z przycisków GIS
- Wyświetlanie JS według okresu
- Zarządzanie wczytanymi warstwami

---

## Podsumowanie pól

| Pole | Typ | Obowiązkowe | Baza danych |
|-------|------|--------------|----------|
| Stanowisko | ComboBox | Tak | sito |
| Okres | ComboBox | Tak | periodo |
| Faza | ComboBox | Tak | fase |
| Kod okresu | LineEdit | Nie | cont_per |
| Opis | TextEdit | Nie | descrizione |
| Chronologia początkowa | LineEdit | Nie | cron_iniziale |
| Chronologia końcowa | LineEdit | Nie | cron_finale |
| Datowanie rozszerzone | ComboBox | Nie | datazione_estesa |

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - Sketches of Sketches*
