# PyArchInit - Karta stanowiska

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Otwieranie karty](#otwieranie-karty)
3. [Interfejs użytkownika](#interfejs-użytkownika)
4. [Dane opisowe stanowiska](#dane-opisowe-stanowiska)
5. [Pasek narzędzi DBMS](#pasek-narzędzi-dbms)
6. [Funkcje GIS](#funkcje-gis)
7. [Generowanie kart JS](#generowanie-kart-js)
8. [Narzędzia analityczne](#narzędzia-analityczne)
9. [Eksport raportów](#eksport-raportów)
10. [Przepływ pracy](#przepływ-pracy)

---

## Wprowadzenie

**Karta stanowiska** to punkt wyjścia dokumentacji wykopalisk archeologicznych w PyArchInit. Każdy projekt archeologiczny zaczyna się od utworzenia stanowiska, które pełni rolę głównego kontenera na wszystkie pozostałe informacje (jednostki stratygraficzne, struktury, zabytki itd.).

**Stanowisko archeologiczne** w PyArchInit to określony obszar geograficzny, na którym prowadzone są badania archeologiczne. Może to być wykop, obszar badań powierzchniowych (survey), zabytek itp.

<!-- VIDEO: Introduzione alla Scheda Sito -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do karty stanowiska]

---

## Otwieranie karty

Aby otworzyć kartę stanowiska:

1. Menu **PyArchInit** → **Archaeological record management** → **Site**
2. Albo na pasku narzędzi PyArchInit kliknij ikonę **Stanowisko**

<!-- IMMAGINE: Screenshot menu accesso scheda sito -->
![Accesso Scheda Sito](images/02_scheda_sito/01_menu_scheda_sito.png)
*Rycina 1: Otwieranie karty stanowiska z menu PyArchInit*

<!-- IMMAGINE: Screenshot toolbar con icona sito -->
![Toolbar Sito](images/02_scheda_sito/02_toolbar_sito.png)
*Rycina 2: Ikona karty stanowiska na pasku narzędzi*

---

## Interfejs użytkownika

Karta stanowiska jest podzielona na kilka obszarów funkcjonalnych:

<!-- IMMAGINE: Screenshot completo scheda sito con aree numerate -->
![Interfaccia Scheda Sito](images/02_scheda_sito/03_interfaccia_completa.png)
*Rycina 3: Pełny interfejs karty stanowiska*

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | **Pasek narzędzi DBMS** | Pasek narzędzi do nawigacji i zarządzania rekordami |
| 2 | **Dane opisowe** | Pola do wprowadzania informacji o stanowisku |
| 3 | **Generator JS** | Narzędzie do tworzenia kart JS seriami |
| 4 | **GIS Viewer** | Elementy sterujące wyświetlaniem kartograficznym |
| 5 | **Narzędzia analityczne** | Dostępne z paska narzędzi (MoveCost, GeoArchaeo, SAM itd.) |
| 6 | **Pomoc** | Dokumentacja i samouczki wideo |

---

## Dane opisowe stanowiska

### Zakładka Dane opisowe

<!-- IMMAGINE: Screenshot tab dati descrittivi -->
![Tab Dati Descrittivi](images/02_scheda_sito/04_tab_dati_descrittivi.png)
*Rycina 4: Zakładka Dane opisowe*

#### Pola obowiązkowe

| Pole | Opis | Uwagi |
|-------|-------------|------|
| **Stanowisko** | Nazwa identyfikująca stanowisko | Pole obowiązkowe, musi być unikalne |

#### Pola geograficzne

| Pole | Opis | Przykład |
|-------|-------------|---------|
| **Państwo** | Państwo, w którym leży stanowisko | Italia |
| **Region** | Region administracyjny | Lazio |
| **Prowincja** | Prowincja | Roma |
| **Gmina** | Gmina | Roma |

Pozycje tych czterech list rozwijanych pochodzą z **tezaurusa** (karta stanowiska, kody 1.2 Państwo, 1.3 Region, 1.4 Prowincja, 1.5 Gmina), podobnie jak pozycje Definicji (1.1), i dodaje się je w karcie Tezaurus. Przykładowa baza danych ma już Włochy, 20 regionów i prowincje włoskie; jeśli tezaurus nie ma pozycji dla danego kodu, w języku włoskim karta pokazuje dotychczasowe regiony i prowincje. Wartość nadal można wpisać ręcznie (od wersji 5.13.125-alpha).

<!-- IMMAGINE: Screenshot campi geografici compilati -->
![Campi Geografici](images/02_scheda_sito/05_campi_geografici.png)
*Rycina 5: Przykład wypełnienia pól geograficznych*

#### Pola opisowe

| Pole | Opis |
|-------|-------------|
| **Nazwa** | Pełna/opisowa nazwa stanowiska |
| **Definicja** | Typ stanowiska (z tezaurusa) |
| **Opis** | Dowolne pole tekstowe na szczegółowy opis |
| **Folder** | Ścieżka do lokalnego folderu projektu |

<!-- IMMAGINE: Screenshot campo descrizione -->
![Campo Descrizione](images/02_scheda_sito/06_campo_descrizione.png)
*Rycina 6: Pole tekstowe opisu*

### Definicja stanowiska (tezaurus)

Pole **Definicja** korzysta ze słownika kontrolowanego (tezaurusa). Dostępne opcje obejmują:

| Definicja | Opis |
|-------------|-------------|
| Obszar wykopaliskowy | Strefa objęta badaniami stratygraficznymi |
| Obszar badań powierzchniowych | Obszar prospekcji powierzchniowej (survey) |
| Stanowisko archeologiczne | Miejsce ze śladami archeologicznymi |
| Zabytek | Pojedyncza struktura monumentalna |
| Nekropola | Obszar grzebalny |
| Osada | Obszar mieszkalny |
| Sanktuarium | Obszar sakralny/kultowy |
| ... | Inne definicje z tezaurusa |

<!-- IMMAGINE: Screenshot dropdown definizione sito -->
![Definizione Sito](images/02_scheda_sito/07_definizione_sito.png)
*Rycina 7: Wybór definicji stanowiska z tezaurusa*

### Folder projektu

Pole **Folder** pozwala powiązać ze stanowiskiem lokalny katalog, w którym uporządkujesz pliki projektu.

<!-- IMMAGINE: Screenshot selezione cartella -->
![Selezione Cartella](images/02_scheda_sito/08_selezione_cartella.png)
*Rycina 8: Wybór folderu projektu*

| Przycisk | Funkcja |
|---------|----------|
| **...** | Przeglądaj, aby wybrać folder |
| **Otwórz** | Otwiera folder w menedżerze plików |

---

## Pasek narzędzi DBMS

Pasek narzędzi DBMS zawiera wszystkie elementy sterujące do zarządzania rekordami.

<!-- IMMAGINE: Screenshot toolbar DBMS -->
![Toolbar DBMS](images/02_scheda_sito/09_toolbar_dbms.png)
*Rycina 9: Pasek narzędzi DBMS*

### Wskaźniki stanu

| Wskaźnik | Opis |
|------------|-------------|
| **DB Info** | Pokazuje typ podłączonej bazy danych (SQLite/PostgreSQL) |
| **Status** | Bieżący stan: `Przeglądaj` (browse), `Szukaj` (search), `Nowy rekord` |
| **Sortowanie** | Wskazuje, czy rekordy są posortowane |
| **record n.** | Numer bieżącego rekordu |
| **record tot.** | Łączna liczba rekordów |

<!-- IMMAGINE: Screenshot indicatori stato -->
![Indicatori Stato](images/02_scheda_sito/10_indicatori_stato.png)
*Rycina 10: Wskaźniki stanu*

### Nawigacja po rekordach

| Przycisk | Ikona | Funkcja | Skrót |
|----------|-------|----------|----------|
| **First rec** | |< | Przejdź do pierwszego rekordu | - |
| **Prev rec** | < | Przejdź do poprzedniego rekordu | - |
| **Next rec** | > | Przejdź do następnego rekordu | - |
| **Last rec** | >| | Przejdź do ostatniego rekordu | - |

<!-- IMMAGINE: Screenshot bottoni navigazione -->
![Navigazione](images/02_scheda_sito/11_navigazione_record.png)
*Rycina 11: Przyciski nawigacji*

### Zarządzanie rekordami

| Przycisk | Funkcja | Opis |
|---------|----------|-------------|
| **New record** | Utwórz nowy | Przygotowuje formularz do wprowadzenia nowego stanowiska |
| **Save** | Zapisz | Zapisuje zmiany lub nowy rekord |
| **Delete record** | Usuń | Usuwa bieżący rekord (z potwierdzeniem) |
| **View all records** | Pokaż wszystkie | Pokazuje wszystkie rekordy w bazie danych |

<!-- IMMAGINE: Screenshot bottoni gestione -->
![Gestione Record](images/02_scheda_sito/12_gestione_record.png)
*Rycina 12: Przyciski zarządzania rekordami*

### Wyszukiwanie i sortowanie

| Przycisk | Funkcja | Opis |
|---------|----------|-------------|
| **new search** | Nowe wyszukiwanie | Włącza tryb wyszukiwania |
| **search !!!** | Wykonaj wyszukiwanie | Wykonuje wyszukiwanie według wprowadzonych kryteriów |
| **Order by** | Sortuj | Otwiera panel sortowania |

<!-- IMMAGINE: Screenshot ricerca -->
![Ricerca](images/02_scheda_sito/13_ricerca.png)
*Rycina 13: Funkcje wyszukiwania*

#### Jak wyszukiwać

1. Kliknij **new search** - stan zmienia się na „Szukaj”
2. Wypełnij pola kryteriami wyszukiwania
3. Kliknij **search !!!**, aby wykonać wyszukiwanie
4. Wyniki zostaną wyświetlone i możesz się między nimi przemieszczać

<!-- IMMAGINE: Screenshot esempio ricerca -->
![Esempio Ricerca](images/02_scheda_sito/14_esempio_ricerca.png)
*Rycina 14: Przykład wyszukiwania według regionu*

<!-- VIDEO: Come effettuare ricerche -->
> **Samouczek wideo**: [Wstaw link do wideo o wyszukiwaniu]

#### Panel sortowania

Kliknięcie **Order by** otwiera panel do sortowania rekordów:

<!-- IMMAGINE: Screenshot pannello ordinamento -->
![Pannello Ordinamento](images/02_scheda_sito/15_pannello_ordinamento.png)
*Rycina 15: Panel sortowania*

| Opcja | Opis |
|---------|-------------|
| **Pole** | Wybiera pole, według którego sortujesz |
| **Rosnąco** | Kolejność A-Z, 0-9 |
| **Malejąco** | Kolejność Z-A, 9-0 |

---

## Funkcje GIS

Karta stanowiska oferuje kilka funkcji integracji z GIS.

<!-- IMMAGINE: Screenshot sezione GIS -->
![Sezione GIS](images/02_scheda_sito/16_sezione_gis.png)
*Rycina 16: Sekcja funkcji GIS*

### Wczytywanie warstw

| Przycisk | Funkcja |
|---------|----------|
| **GIS viewer** | Wczytuje wszystkie warstwy do wprowadzania geometrii |
| **Wczytaj warstwy stanowiska** (ikona globu) | Wczytuje tylko warstwy bieżącego stanowiska |
| **Wczytaj wszystkie stanowiska** (ikona wielu globów) | Wczytuje warstwy wszystkich stanowisk |

<!-- IMMAGINE: Screenshot bottoni GIS -->
![Bottoni GIS](images/02_scheda_sito/17_bottoni_gis.png)
*Rycina 17: Przyciski wczytywania warstw GIS*

### Geokodowanie - wyszukiwanie adresu

Funkcja geokodowania pozwala zlokalizować adres na mapie.

<!-- IMMAGINE: Screenshot geocoding -->
![Geocoding](images/02_scheda_sito/18_geocoding.png)
*Rycina 18: Pole wyszukiwania adresu*

1. Wpisz adres w polu tekstowym
2. Kliknij **Zoom on**
3. Mapa wyśrodkuje się na znalezionym położeniu

| Pole | Opis |
|-------|-------------|
| **Adres** | Wpisz ulicę, miasto, państwo |
| **Zoom on** | Wyśrodkowuje mapę na adresie |

### Aktywny tryb GIS

Przełącznik **Włącz wczytywanie wyników wyszukiwania** włącza/wyłącza automatyczne wyświetlanie wyników wyszukiwania na mapie.

<!-- IMMAGINE: Screenshot toggle GIS -->
![Toggle GIS](images/02_scheda_sito/19_toggle_gis.png)
*Rycina 19: Przełącznik trybu GIS*

- **Włączony**: wyniki wyszukiwania są automatycznie wyświetlane na mapie
- **Wyłączony**: wyszukiwania nie zmieniają widoku mapy

### WMS ograniczeń archeologicznych

Przycisk WMS wczytuje warstwę ograniczeń (stref ochrony) archeologicznych z włoskiego Ministerstwa Kultury.

<!-- IMMAGINE: Screenshot WMS vincoli -->
![WMS Vincoli](images/02_scheda_sito/20_wms_vincoli.png)
*Rycina 20: Warstwa WMS ograniczeń archeologicznych*

### Mapy bazowe

Przycisk Base Maps pozwala wczytać mapy bazowe (Google Maps, OpenStreetMap itd.).

<!-- IMMAGINE: Screenshot base maps -->
![Base Maps](images/02_scheda_sito/21_base_maps.png)
*Rycina 21: Wybór map bazowych*

---

## Generowanie kart JS

Ta funkcja pozwala automatycznie utworzyć dowolną liczbę kart JS dla bieżącego stanowiska.

<!-- IMMAGINE: Screenshot generatore US -->
![Generatore US](images/02_scheda_sito/22_generatore_us.png)
*Rycina 22: Sekcja generowania kart JS*

### Parametry

| Pole | Opis | Przykład |
|-------|-------------|---------|
| **Numer obszaru** | Numer obszaru wykopaliskowego | 1 |
| **Numer karty JS, od której zacząć** | Początkowy numer JS | 1 |
| **Liczba kart do utworzenia** | Ile JS wygenerować | 100 |
| **Typ** | US lub USM | US |

### Procedura

1. Upewnij się, że jesteś na właściwym stanowisku
2. Wpisz numer obszaru
3. Wpisz początkowy numer JS
4. Wpisz, ile kart utworzyć
5. Wybierz typ (US lub USM)
6. Kliknij **Generuj JS**

<!-- IMMAGINE: Screenshot esempio generazione -->
![Esempio Generazione](images/02_scheda_sito/23_esempio_generazione.png)
*Rycina 23: Przykład wygenerowania 50 JS, zaczynając od JS 101*

<!-- VIDEO: Come generare schede US in batch -->
> **Samouczek wideo**: [Wstaw link do wideo o generowaniu JS]

---

## Narzędzia analityczne

Zaawansowane narzędzia analityczne są teraz dostępne jako niezależne okna dialogowe, które otwierasz przyciskiem **Narzędzia analityczne** na pasku narzędzi PyArchInit:

- **MoveCost** - analiza ścieżek najmniejszego kosztu (patrz [Samouczek MoveCost](34_movecost.md))
- **GeoArchaeo** - analiza geostatystyczna w badaniach archeologicznych (patrz [Samouczek GeoArchaeo](33_geoarchaeo.md))
- **SAM Segmentation** - segmentacja obrazów z użyciem AI
- **Pottery Tools** - narzędzia do ceramiki
- **TOPS** - import danych z tachimetru (stacji totalnej)
- **Image Search** - wyszukiwanie obrazów

---

## Eksport raportów

### Eksport sprawozdania z wykopalisk

Przycisk **Eksportuj** generuje plik PDF ze sprawozdaniem z wykopalisk dla bieżącego stanowiska.

<!-- IMMAGINE: Screenshot esportazione -->
![Esportazione](images/02_scheda_sito/26_esportazione.png)
*Rycina 26: Przycisk eksportu sprawozdania*

**Uwaga**: Ta funkcja jest w wersji rozwojowej i może zawierać błędy.

Raport zawiera:
- Dane identyfikacyjne stanowiska
- Wykaz JS
- Sekwencję stratygraficzną
- Macierz Harrisa (jeśli jest dostępna)

<!-- IMMAGINE: Screenshot esempio PDF -->
![Esempio PDF](images/02_scheda_sito/27_esempio_pdf.png)
*Rycina 27: Przykład wygenerowanego sprawozdania PDF*

---

## Przepływ pracy

### Tworzenie nowego stanowiska

<!-- VIDEO: Workflow creazione nuovo sito -->
> **Samouczek wideo**: [Wstaw link do wideo o tworzeniu nowego stanowiska]

#### Krok 1: Otwórz kartę stanowiska
<!-- IMMAGINE: Step 1 -->
![Workflow Step 1](images/02_scheda_sito/28_workflow_step1.png)
*Rycina 28: Krok 1 - Otwarcie karty*

#### Krok 2: Kliknij „New record”
Stan zmienia się na „Nowy rekord”, a pola zostają wyczyszczone.

<!-- IMMAGINE: Step 2 -->
![Workflow Step 2](images/02_scheda_sito/29_workflow_step2.png)
*Rycina 29: Krok 2 - Nowy rekord*

#### Krok 3: Wypełnij dane obowiązkowe
Wpisz co najmniej nazwę stanowiska (pole obowiązkowe).

<!-- IMMAGINE: Step 3 -->
![Workflow Step 3](images/02_scheda_sito/30_workflow_step3.png)
*Rycina 30: Krok 3 - Wypełnianie danych*

#### Krok 4: Wypełnij dane geograficzne
Wpisz państwo, region, prowincję, gminę.

<!-- IMMAGINE: Step 4 -->
![Workflow Step 4](images/02_scheda_sito/31_workflow_step4.png)
*Rycina 31: Krok 4 - Dane geograficzne*

#### Krok 5: Wybierz definicję
Wybierz typ stanowiska z tezaurusa.

<!-- IMMAGINE: Step 5 -->
![Workflow Step 5](images/02_scheda_sito/32_workflow_step5.png)
*Rycina 32: Krok 5 - Definicja stanowiska*

#### Krok 6: Dodaj opis
Wypełnij pole opisu szczegółowymi informacjami.

<!-- IMMAGINE: Step 6 -->
![Workflow Step 6](images/02_scheda_sito/33_workflow_step6.png)
*Rycina 33: Krok 6 - Opis*

#### Krok 7: Zapisz
Kliknij **Save**, aby zapisać nowe stanowisko.

<!-- IMMAGINE: Step 7 -->
![Workflow Step 7](images/02_scheda_sito/34_workflow_step7.png)
*Rycina 34: Krok 7 - Zapisywanie*

#### Krok 8: Sprawdź
Stanowisko zostało utworzone, stan wraca do „Przeglądaj”.

<!-- IMMAGINE: Step 8 -->
![Workflow Step 8](images/02_scheda_sito/35_workflow_step8.png)
*Rycina 35: Krok 8 - Sprawdzenie utworzenia*

### Edycja istniejącego stanowiska

1. Przejdź do stanowiska, które chcesz zmienić
2. Zmień wybrane pola
3. Kliknij **Save**
4. Potwierdź zapisanie zmian

### Usuwanie stanowiska

**Uwaga**: Usunięcie stanowiska NIE usuwa automatycznie powiązanych JS, struktur i zabytków.

1. Przejdź do stanowiska, które chcesz usunąć
2. Kliknij **Delete record**
3. Potwierdź usunięcie

<!-- IMMAGINE: Screenshot conferma eliminazione -->
![Conferma Eliminazione](images/02_scheda_sito/36_conferma_eliminazione.png)
*Rycina 36: Okno potwierdzenia usunięcia*

---

## Zakładka Pomoc

Zakładka Pomoc daje szybki dostęp do dokumentacji.

<!-- IMMAGINE: Screenshot tab help -->
![Tab Help](images/02_scheda_sito/37_tab_help.png)
*Rycina 37: Zakładka Pomoc*

| Zasób | Link |
|---------|------|
| Samouczki wideo | YouTube |
| Dokumentacja | pyarchinit.github.io |
| Społeczność | Facebook UnaQuantum |

---

## Obsługa współbieżności (PostgreSQL)

Gdy używasz PostgreSQL w środowisku wieloużytkownikowym, system automatycznie obsługuje konflikty edycji:

- **Wskaźnik blokady**: pokazuje, czy rekord jest edytowany przez innego użytkownika
- **Kontrola wersji**: wykrywa równoczesne zmiany
- **Rozwiązywanie konfliktów**: pozwala wybrać, którą wersję zachować

<!-- IMMAGINE: Screenshot indicatore concorrenza -->
![Concorrenza](images/02_scheda_sito/38_concorrenza.png)
*Rycina 38: Wskaźnik zablokowanego rekordu*

---

## Rozwiązywanie problemów

### Stanowisko nie zostaje zapisane
- Sprawdź, czy pole „Stanowisko” jest wypełnione
- Sprawdź, czy nazwa nie istnieje już w bazie danych

### Warstwy GIS się nie wczytują
- Sprawdź połączenie z bazą danych
- Sprawdź, czy istnieją geometrie powiązane ze stanowiskiem

### Błąd geokodowania
- Sprawdź połączenie z internetem
- Sprawdź, czy adres jest wpisany poprawnie

### Narzędzia analityczne
- W przypadku problemów z MoveCost, GeoArchaeo i innymi narzędziami analitycznymi zajrzyj do odpowiednich samouczków.

---

## Uwagi techniczne

- **Tabela bazy danych**: `site_table`
- **Pola bazy danych**: sito, nazione, regione, comune, descrizione, provincia, definizione_sito, sito_path
- **Powiązane warstwy GIS**: PYSITO_POLYGON, PYSITO_POINT
- **Tezaurus**: tipologia_sigla = '1.1'

---

## Lista obrazów do wstawienia

| Nazwa pliku | Opis |
|-----------|-------------|
| `01_menu_scheda_sito.png` | Menu otwierania karty stanowiska |
| `02_toolbar_sito.png` | Pasek narzędzi z ikoną stanowiska |
| `03_interfaccia_completa.png` | Pełny interfejs z ponumerowanymi obszarami |
| `04_tab_dati_descrittivi.png` | Zakładka danych opisowych |
| `05_campi_geografici.png` | Wypełnione pola geograficzne |
| `06_campo_descrizione.png` | Pole opisu |
| `07_definizione_sito.png` | Lista rozwijana definicji stanowiska |
| `08_selezione_cartella.png` | Wybór folderu projektu |
| `09_toolbar_dbms.png` | Pełny pasek narzędzi DBMS |
| `10_indicatori_stato.png` | Wskaźniki stanu |
| `11_navigazione_record.png` | Przyciski nawigacji |
| `12_gestione_record.png` | Przyciski zarządzania rekordami |
| `13_ricerca.png` | Funkcje wyszukiwania |
| `14_esempio_ricerca.png` | Przykład wyszukiwania |
| `15_pannello_ordinamento.png` | Panel sortowania |
| `16_sezione_gis.png` | Sekcja GIS |
| `17_bottoni_gis.png` | Przyciski GIS |
| `18_geocoding.png` | Pole geokodowania |
| `19_toggle_gis.png` | Przełącznik trybu GIS |
| `20_wms_vincoli.png` | WMS ograniczeń |
| `21_base_maps.png` | Mapy bazowe |
| `22_generatore_us.png` | Generator JS |
| `23_esempio_generazione.png` | Przykład generowania |
| `24_movecost_sezione.png` | Sekcja MoveCost |
| `25_esempio_movecost.png` | Wynik MoveCost |
| `26_esportazione.png` | Przycisk eksportu |
| `27_esempio_pdf.png` | Wygenerowany PDF |
| `28_workflow_step1.png` - `35_workflow_step8.png` | Kroki przepływu pracy |
| `36_conferma_eliminazione.png` | Potwierdzenie usunięcia |
| `37_tab_help.png` | Zakładka Pomoc |
| `38_concorrenza.png` | Wskaźnik współbieżności |

## Lista filmów do wstawienia

| Symbol zastępczy | Opis |
|-------------|-------------|
| Wideo wprowadzające do karty stanowiska | Przegląd karty |
| Wideo o wyszukiwaniu | Jak wyszukiwać |
| Wideo o generowaniu JS | Jak generować JS seriami |
| Wideo o narzędziach analitycznych | Przegląd narzędzi |
| Wideo o przepływie pracy dla nowego stanowiska | Tworzenie nowego stanowiska krok po kroku |

---

*Dokumentacja PyArchInit - Karta stanowiska*
*Wersja: 4.9.x*
*Ostatnia aktualizacja: styczeń 2026*
