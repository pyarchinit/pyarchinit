# PyArchInit - Zarządzanie wykopaliskami

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Dostęp do modułu](#dostęp-do-modułu)
3. [Pulpit wykopalisk](#pulpit-wykopalisk)
4. [Personel](#personel)
5. [Obecności](#obecności)
6. [Sprzęt](#sprzęt)
7. [Budżet](#budżet)
8. [Przedmiar i obliczenia DEM](#przedmiar-i-obliczenia-dem)
9. [Wizualizacja 2D i 3D przedmiaru](#wizualizacja-2d-i-3d-przedmiaru)
10. [Eksport pulpitu do PDF i CSV](#eksport-pulpitu-do-pdf-i-csv)
11. [Zalecany przepływ pracy](#zalecany-przepływ-pracy)
12. [Rozwiązywanie problemów](#rozwiązywanie-problemów)
13. [Najczęściej zadawane pytania](#najczęściej-zadawane-pytania)

---

## Wprowadzenie

Moduł **Zarządzanie wykopaliskami** to zestaw narzędzi wprowadzonych od wersji **5.1** PyArchInit do operacyjnego i administracyjnego zarządzania wykopaliskami archeologicznymi. Moduł pozwala na bieżąco monitorować budżet, personel, obecności, sprzęt i obliczenia objętości (przedmiar) bezpośrednio w środowisku QGIS.

Tradycyjnie informacje te są prowadzone w zewnętrznych arkuszach kalkulacyjnych i osobnych narzędziach. Dzięki modułowi Zarządzanie wykopaliskami wszystko jest scentralizowane w bazie danych PyArchInit (PostgreSQL lub SQLite), co zapewnia spójność, identyfikowalność i bezpośrednią integrację z danymi z wykopalisk.

<!-- VIDEO: Introduzione al modulo Gestione Cantiere -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do Zarządzania wykopaliskami]

### Składniki modułu

Moduł składa się z pięciu podmodułów, z których każdy ma własne okno:

| Podmoduł | Opis |
|--------------|-------------|
| **Pulpit wykopalisk** | Centralny panel podsumowania z wykresami i wskaźnikami |
| **Personel** | Ewidencja personelu zatrudnionego przy wykopaliskach |
| **Obecności** | Dzienny rejestr obecności, urlopów, chorób i przepracowanych godzin |
| **Sprzęt** | Inwentarz sprzętu ze stanem i przeglądami |
| **Budżet** | Zarządzanie budżetem według kategorii i pozycji wydatków |

---

## Dostęp do modułu

Moduł Zarządzanie wykopaliskami jest dostępny z **dedykowanego paska narzędzi** PyArchInit.

### Z paska narzędzi

Na pasku narzędzi PyArchInit znajduje się grupa **5 ikon** przeznaczonych dla Zarządzania wykopaliskami:

1. **Pulpit** -- Otwiera panel podsumowania wykopalisk
2. **Personel** -- Otwiera kartę CRUD do zarządzania personelem
3. **Obecności** -- Otwiera kartę CRUD do rejestrowania obecności
4. **Sprzęt** -- Otwiera kartę CRUD do zarządzania sprzętem
5. **Budżet** -- Otwiera kartę CRUD do zarządzania budżetem

<!-- IMAGE: Barra degli strumenti Gestione Cantiere con le 5 icone -->
> **Ryc. 1**: Pięć ikon modułu Zarządzanie wykopaliskami na pasku narzędzi PyArchInit

<!-- IMAGE: Menu di accesso al modulo Gestione Cantiere -->
> **Ryc. 2**: Dostęp do modułu Zarządzanie wykopaliskami z menu głównego

---

## Pulpit wykopalisk

**Pulpit wykopalisk** (kontroler: `Cantiere.py`) to centralny panel sterowania modułu. Daje natychmiastowy przegląd stanu wykopalisk za pomocą podsumowań liczbowych, wykresów i tabel.

### Wybór stanowiska i roku

W górnej części pulpitu znajdują się dwa selektory:

| Element | Widżet | Działanie |
|-----------|--------|---------------|
| **Stanowisko** | `comboBox_sito` | Lista stanowisk obecnych w bazie danych. Jeśli w ustawieniach PyArchInit skonfigurowano stanowisko domyślne, jest ono wybierane automatycznie przy otwarciu |
| **Rok** | `comboBox_anno` | Rok, którego dotyczą dane wyświetlane na pulpicie |

Po zmianie stanowiska lub roku wszystkie podsumowania i wykresy pulpitu są aktualizowane automatycznie.

<!-- IMAGE: Selettori sito e anno nella dashboard -->
> **Ryc. 3**: Selektory stanowiska i roku w górnej części Pulpitu wykopalisk

### Podsumowanie budżetu

Sekcja budżetu na pulpicie pokazuje:

- **Łączna kwota planowana**: suma wszystkich kwot planowanych dla wybranego stanowiska i roku
- **Łączna kwota rzeczywista**: suma wszystkich faktycznie wydanych kwot
- **Pasek postępu**: wizualny wskaźnik procentu wykorzystanego budżetu w stosunku do planu
- **Wykres kołowy**: rozkład rzeczywistych wydatków według kategorii budżetu

Pasek postępu zmienia kolor w zależności od procentu:

| Procent | Kolor | Znaczenie |
|-------------|--------|-------------|
| 0% -- 70% | Zielony | Wydatki w normie |
| 70% -- 90% | Żółty | Uwaga, zbliżasz się do limitu |
| 90% -- 100% | Czerwony | Budżet prawie wyczerpany lub przekroczony |

<!-- IMAGE: Sezione budget della dashboard con barra di progresso e grafico a torta -->
> **Ryc. 4**: Podsumowanie budżetu z paskiem postępu i wykresem kołowym rozkładu według kategorii

### Podsumowanie personelu

Sekcja personelu pokazuje statystyki aktualne na bieżący dzień:

| Wskaźnik | Opis |
|------------|-------------|
| **Obecni dzisiaj** | Liczba osób z tipo_giornata = "lavorativa" w dniu dzisiejszym |
| **Na urlopie** | Liczba osób z tipo_giornata = "ferie" |
| **Na zwolnieniu lekarskim** | Liczba osób z tipo_giornata = "malattia" |
| **Łączne godziny w miesiącu** | Suma godzin zwykłych i nadliczbowych w bieżącym miesiącu |
| **Koszt miesięczny** | Suma kosztów dziennych w bieżącym miesiącu |

<!-- IMAGE: Sezione personale della dashboard con indicatori -->
> **Ryc. 5**: Podsumowanie personelu na Pulpicie wykopalisk

### Podsumowanie sprzętu

Sekcja sprzętu pokazuje przegląd stanu inwentarza:

| Wskaźnik | Opis |
|------------|-------------|
| **Sprzęt łącznie** | Łączna liczba sprzętu zarejestrowanego dla stanowiska |
| **W użyciu** | Sprzęt ze stanem = "in_uso" |
| **W przeglądzie** | Sprzęt ze stanem = "manutenzione" |
| **Wycofany z użytku** | Sprzęt ze stanem = "fuori_uso" |
| **Zaległe przeglądy** | Sprzęt, którego data_prossima_manutenzione jest wcześniejsza niż dzisiejsza data |

**Zaległe przeglądy** są wyróżniane ikoną ostrzeżenia, aby zwrócić uwagę operatora.

<!-- IMAGE: Sezione attrezzature della dashboard con alert manutenzione -->
> **Ryc. 6**: Podsumowanie sprzętu z wyróżnieniem zaległych przeglądów

### Przedmiar (Quantity Surveying)

Sekcja przedmiaru na pulpicie pozwala wykonywać obliczenia objętości bezpośrednio z danych GIS. Dostępne są dwa tryby obliczeń:

1. **Różnica DEM**: oblicza różnicę objętości między dwoma numerycznymi modelami terenu (DEM) -- przydatne do określenia objętości ziemi usuniętej między dwoma sezonami wykopalisk
2. **DEM + poligon**: oblicza objętość wewnątrz wskazanego poligonu względem referencyjnego DEM -- przydatne do oszacowania objętości konkretnego sektora wykopu

Wyniki obliczeń są **automatycznie zapisywane w bazie danych** i wyświetlane w **tabeli historii przedmiarów** w dolnej części pulpitu.

Od wersji 5.1 obok przycisku **Oblicz** dostępne są także przyciski **Pokaż 2D**, **Pokaż 3D** i **Utwórz siatkę 3D**, służące do wyświetlenia wyniku przedmiaru bezpośrednio na mapie i w interaktywnym widoku trójwymiarowym. Szczegóły znajdziesz w sekcji [Wizualizacja 2D i 3D przedmiaru](#wizualizacja-2d-i-3d-przedmiaru).

<!-- IMAGE: Sezione computo metrico con i pulsanti di calcolo e visualizzazione 2D/3D -->
> **Ryc. 7**: Sekcja Przedmiar na pulpicie z opcjami obliczeń DEM i nowymi przyciskami wizualizacji 2D / 3D

### Tabela historii przedmiarów

W dolnej części pulpitu znajduje się tabela, która wymienia wszystkie obliczenia przedmiaru wykonane w czasie dla wybranego stanowiska. Dla każdego obliczenia pokazywane są:

- Data i godzina obliczenia
- Typ obliczenia (różnica DEM / DEM + poligon)
- Obliczona objętość
- Dodatkowe uwagi

Ta tabela pozwala śledzić zmiany objętości wykopu w czasie.

<!-- IMAGE: Tabella storico dei computi metrici -->
> **Ryc. 8**: Tabela z historią obliczeń przedmiaru

### Nowy układ zakładek Pulpitu wykopalisk

Od bieżącej wersji okno **Pulpit wykopalisk** zostało przeorganizowane w **trzy zakładki**, aby zrobić miejsce na nowy panel **Analizy kosztów** bez przeciążania widoku. Nagłówek ze **Stanowiskiem**, **Rokiem** i przyciskiem **Odśwież** pozostaje widoczny nad zakładkami, dzięki czemu w każdej chwili możesz zmienić stanowisko lub rok: wszystkie zakładki są aktualizowane automatycznie.

| Zakładka | Zawartość |
|--------|-----------|
| **Podsumowanie** | To widok pokazywany przy otwarciu pulpitu. U góry, na całą szerokość, **Podsumowanie budżetu** (pasek postępu i wykres kołowy); poniżej, obok siebie, podsumowania **Personel** i **Sprzęt** |
| **Przedmiar** | Gromadzi cały przepływ obliczeń DEM: listy rozwijane **DEM Pre**, **DEM Post** i **Poligon**, przyciski opcji **Różnica DEM** / **DEM na poligonie**, przycisk **Oblicz**, etykiety **powierzchni** i **objętości**, nową grupę **Analiza kosztów** (EUR/m3, m3/dzień -> koszt łączny, szacowana liczba dni, koszt dzienny), przycisk **Zapisz rekord**, przyciski **Pokaż 2D** / **Pokaż 3D** / **Eksportuj 2DM + 3D** oraz **tabelę historii** przedmiarów na dole |
| **Eksport** | Przyciski **eksportu PDF** i **CSV** danych pulpitu wraz z krótkim opisem |

<!-- IMAGE: Nuovo layout a schede del Cruscotto Cantiere (Riepilogo / Computo Metrico / Esportazione) -->
> **Ryc. 8a**: Nowy układ zakładek Pulpitu wykopalisk z zawsze widocznym nagłówkiem Stanowisko / Rok / Odśwież

**Poprawka**: DEM-y nie znikają już po naciśnięciu **Oblicz** (regresja z wersji 5.0.13-alpha, w której automatyczne odświeżanie list rozwijanych resetowało bieżący wybór).

---

## Personel

Karta **Personel** (kontroler: `Personale.py`) pozwala zarządzać ewidencją personelu zatrudnionego przy wykopaliskach. Jak wszystkie karty CRUD PyArchInit ma standardowy pasek narzędzi DBMS do nawigacji i zarządzania rekordami.

### Pola karty

| Pole | Typ | Opis | Obowiązkowe |
|-------|------|-------------|:------------:|
| **Stanowisko** | Tekst | Stanowisko, którego dotyczy rekord | Tak |
| **Imię** | Tekst | Imię członka personelu | Tak |
| **Nazwisko** | Tekst | Nazwisko członka personelu | Tak |
| **Kwalifikacje** | Tekst | Kwalifikacje zawodowe (np. archeolog, robotnik, konserwator) | Nie |
| **Rola** | Tekst | Rola na wykopaliskach (np. kierownik, kierownik sektora, kopacz) | Nie |
| **Data zatrudnienia** | Data | Data rozpoczęcia pracy na wykopaliskach | Nie |
| **Data zakończenia** | Data | Data zakończenia pracy na wykopaliskach | Nie |
| **Koszt dzienny** | Liczba | Koszt dzienny w euro | Nie |
| **Uwagi** | Długi tekst | Dowolne notatki | Nie |

### Główne operacje

- **Dodawanie**: wypełnij pola i kliknij **Zapisz** (ikona dyskietki) na pasku narzędzi DBMS
- **Edycja**: przejdź do wybranego rekordu, zmień pola i kliknij **Aktualizuj**
- **Usuwanie**: przejdź do rekordu i kliknij **Usuń** -- pojawi się prośba o potwierdzenie
- **Wyszukiwanie**: wypełnij jedno lub więcej pól i kliknij **Szukaj**, aby przefiltrować rekordy

<!-- IMAGE: Scheda Personale con i campi compilati -->
> **Ryc. 9**: Karta Personel z przykładowym wypełnionym rekordem

<!-- IMAGE: Toolbar DBMS della scheda Personale -->
> **Ryc. 10**: Pasek narzędzi DBMS do nawigacji i zarządzania rekordami personelu

---

## Obecności

Karta **Obecności** (kontroler: `Presenze.py`) obsługuje dzienny rejestr obecności personelu. Jest powiązana z kartą Personel przez pole `id_personale`.

### Pola karty

| Pole | Typ | Opis | Obowiązkowe |
|-------|------|-------------|:------------:|
| **Stanowisko** | Tekst | Stanowisko, którego dotyczy rekord | Tak |
| **ID personelu** | Liczba | Identyfikator członka personelu (powiązanie z kartą Personel) | Tak |
| **Data** | Data | Data obecności | Tak |
| **Typ dnia** | Wybór | Typ zarejestrowanego dnia | Tak |
| **Godziny zwykłe** | Liczba | Godziny pracy zwykłej | Nie |
| **Godziny nadliczbowe** | Liczba | Godziny pracy nadliczbowej | Nie |
| **Koszt dnia** | Liczba | Obliczony koszt dnia w euro | Nie |
| **Uwagi** | Długi tekst | Dowolne notatki | Nie |

### Typy dnia

Pole **Typ dnia** obsługuje następujące wartości:

| Wartość | Opis |
|--------|-------------|
| **lavorativa** | Zwykły dzień pracy |
| **ferie** | Dzień urlopu |
| **malattia** | Nieobecność z powodu choroby |
| **permesso** | Nieobecność usprawiedliwiona (urlop okolicznościowy) |

### Wskazówki praktyczne

- Rejestruj obecności **codziennie**, aby pulpit był aktualny
- Pole **Koszt dnia** można wypełnić ręcznie albo obliczyć na podstawie kosztu dziennego zdefiniowanego w karcie Personel
- Możesz wyszukać wszystkie obecności jednego członka personelu, wpisując jego ID w polu wyszukiwania

<!-- IMAGE: Scheda Presenze con un esempio di registrazione -->
> **Ryc. 11**: Karta Obecności z przykładowym wpisem dziennym

---

## Sprzęt

Karta **Sprzęt** (kontroler: `Attrezzature.py`) pozwala zarządzać inwentarzem sprzętu na wykopaliskach, monitorując jego stan i terminy przeglądów.

### Pola karty

| Pole | Typ | Opis | Obowiązkowe |
|-------|------|-------------|:------------:|
| **Stanowisko** | Tekst | Stanowisko, którego dotyczy rekord | Tak |
| **Nazwa** | Tekst | Nazwa lub oznaczenie sprzętu | Tak |
| **Typ** | Tekst | Rodzaj (np. instrument geodezyjny, maszyna do robót ziemnych, narzędzie ręczne) | Nie |
| **Marka** | Tekst | Marka producenta | Nie |
| **Model** | Tekst | Konkretny model | Nie |
| **Stan** | Wybór | Bieżący stan operacyjny | Tak |
| **Data zakupu** | Data | Data zakupu sprzętu | Nie |
| **Koszt zakupu** | Liczba | Koszt zakupu w euro | Nie |
| **Data ostatniego przeglądu** | Data | Data ostatniego wykonanego przeglądu | Nie |
| **Data następnego przeglądu** | Data | Planowana data następnego przeglądu | Nie |
| **Uwagi** | Długi tekst | Dowolne notatki | Nie |

### Wartości stanu

| Wartość | Opis |
|--------|-------------|
| **in_uso** | Sprzęt jest sprawny i obecnie używany |
| **manutenzione** | Sprzęt jest w przeglądzie lub naprawie |
| **fuori_uso** | Sprzęt jest wycofany lub nie nadaje się już do użytku |

### Zarządzanie przeglądami

Pole **Data następnego przeglądu** jest szczególnie ważne: pulpit porównuje tę datę z dzisiejszą i sygnalizuje zaległe przeglądy. Zalecamy:

1. Zawsze wypełniać datę następnego przeglądu przy wprowadzaniu sprzętu lub po każdym wykonanym przeglądzie
2. Regularnie sprawdzać pulpit pod kątem ewentualnych ostrzeżeń
3. Po wykonaniu przeglądu aktualizować zarówno datę ostatniego, jak i następnego przeglądu

<!-- IMAGE: Scheda Attrezzature con i campi compilati -->
> **Ryc. 12**: Karta Sprzęt z przykładowym zarejestrowanym sprzętem

---

## Budżet

Karta **Budżet** (kontroler: `Budget.py`) pozwala planować i monitorować budżet wykopalisk, uporządkowany według roku, kategorii i pozycji wydatków.

### Pola karty

| Pole | Typ | Opis | Obowiązkowe |
|-------|------|-------------|:------------:|
| **Stanowisko** | Tekst | Stanowisko, którego dotyczy rekord | Tak |
| **Rok** | Liczba | Rok, którego dotyczy budżet | Tak |
| **Kategoria** | Tekst | Kategoria wydatków (np. personel, sprzęt, transport, materiały eksploatacyjne) | Tak |
| **Pozycja wydatków** | Tekst | Szczegółowy opis pozycji (np. wynajem koparki, zakup plandek, diety personelu) | Tak |
| **Kwota planowana** | Liczba | Planowana kwota w euro dla pozycji wydatków | Nie |
| **Kwota rzeczywista** | Liczba | Kwota faktycznie wydana w euro | Nie |
| **Uwagi** | Długi tekst | Dowolne notatki | Nie |

### Wskazówki dotyczące wypełniania

- Twórz pozycje budżetu **na początku sezonu wykopalisk** z kwotą planowaną
- Aktualizuj **kwotę rzeczywistą** w miarę ponoszenia wydatków
- Używaj spójnych kategorii, aby wykres kołowy na pulpicie był czytelny
- Dla tej samej kategorii możesz mieć wiele pozycji wydatków

### Przykładowa struktura budżetu

| Kategoria | Pozycja wydatków | Kwota planowana | Kwota rzeczywista |
|-----------|---------------|:----------------:|:-----------------:|
| Personel | Diety archeologów | 15.000,00 | 12.350,00 |
| Personel | Diety robotników | 8.000,00 | 7.200,00 |
| Sprzęt | Wynajem tachimetru | 3.000,00 | 3.000,00 |
| Sprzęt | Zakup plandek | 500,00 | 480,00 |
| Transport | Paliwo | 2.000,00 | 1.800,00 |
| Materiały | Woreczki, etykiety, karty | 300,00 | 250,00 |

<!-- IMAGE: Scheda Budget con voci di spesa compilate -->
> **Ryc. 13**: Karta Budżet z przykładowymi pozycjami wydatków

---

## Przedmiar i obliczenia DEM

Moduł Zarządzanie wykopaliskami integruje narzędzia **Quantity Surveying** (przedmiar) oparte na analizie numerycznych modeli terenu (DEM). Funkcja jest dostępna bezpośrednio z Pulpitu wykopalisk.

### Różnica DEM

Obliczenie **różnicy DEM** porównuje dwa rastry DEM (na przykład DEM przed sezonem wykopalisk i po nim), aby określić objętość usuniętej lub dodanej ziemi.

#### Procedura

1. Otwórz **Pulpit wykopalisk**
2. W sekcji **Przedmiar** wybierz tryb **Różnica DEM**
3. Wybierz **DEM początkowy** (wcześniejszy stan terenu)
4. Wybierz **DEM końcowy** (obecny stan terenu)
5. Kliknij **Oblicz**
6. Wynik (objętość w metrach sześciennych) zostaje wyświetlony i automatycznie zapisany w bazie danych
7. Obliczenie pojawia się w **tabeli historii przedmiarów**

### DEM + poligon

Obliczenie **DEM + poligon** wyznacza objętość terenu wewnątrz zdefiniowanego przez użytkownika obszaru poligonowego, względem płaszczyzny odniesienia wyprowadzonej z DEM.

#### Procedura

1. Otwórz **Pulpit wykopalisk**
2. W sekcji **Przedmiar** wybierz tryb **DEM + poligon**
3. Wybierz **referencyjny DEM**
4. Wybierz **warstwę poligonową** wyznaczającą obszar zainteresowania
5. Kliknij **Oblicz**
6. Wynik zostaje wyświetlony i zapisany w bazie danych
7. Obliczenie pojawia się w **tabeli historii przedmiarów**

### Zastosowania praktyczne

- **Szacowanie objętości wykopu**: porównując DEM-y z kolejnych sezonów, uzyskujesz łączną wykopaną objętość
- **Planowanie usuwania ziemi**: oszacuj pozostałą do wykopania objętość w konkretnym sektorze
- **Dokumentacja postępu**: historia obliczeń zapewnia chronologiczny zapis postępu prac

<!-- IMAGE: Risultato di un calcolo di differenza DEM nella dashboard -->
> **Ryc. 14**: Przykładowy wynik obliczenia różnicy DEM z obliczoną objętością

---

## Wizualizacja 2D i 3D przedmiaru

Od wersji 5.1, po naciśnięciu przycisku **Oblicz** w panelu Przedmiar, Pulpit wykopalisk nie ogranicza się już do pokazania wartości liczbowych (powierzchni i objętości), lecz automatycznie tworzy zestaw warstw kartograficznych i udostępnia interaktywny widok 3D.

### Co się dzieje po naciśnięciu „Oblicz”

Po zakończeniu obliczania różnicy DEM pulpit automatycznie wykonuje następujące operacje:

1. **Trwały zapis rastra różnicy**: wynikowy raster (DEM post - DEM pre) jest trwale zapisywany w folderze `<PYARCHINIT_HOME>/site_dashboard/<nome sito>/` jako plik GeoTIFF. Dzięki temu raster nie ginie po zamknięciu QGIS i można go ponownie wykorzystać w dowolnym momencie.
2. **Dodanie do projektu QGIS**: raster jest dodawany do panelu warstw w osobnej grupie o nazwie **„Pulpit wykopalisk - Przedmiary”**, aby wszystkie wykonane obliczenia były uporządkowane.
3. **Automatyczny styl**: do rastra stosowana jest **rozbieżna rampa kolorów**:
   - **Czerwony** dla stref wykopu (wartości ujemne, usunięta ziemia)
   - **Niebieski** dla stref nasypu (wartości dodatnie, dodana ziemia)
   - **Przezroczysty / neutralny** dla stref o pomijalnej zmianie (|diff| <= 1 cm)
4. **Poligonizacja obszaru robót**: komórki rastra, w których zmiana wysokości przekracza 1 cm, są przekształcane w warstwę wektorową typu poligon, również dodawaną do grupy „Pulpit wykopalisk - Przedmiary” z wyróżniającym stylem, aby od razu pokazać łączny zasięg robót.
5. **Automatyczne powiększenie**: główny widok mapy QGIS zostaje automatycznie dopasowany do zasięgu obliczenia.

### Wymagania wstępne

Aby korzystać z nowych wizualizacji 2D / 3D przedmiaru, musisz:

- Mieć **dwie rastrowe warstwy DEM** wczytane w projekcie QGIS (zwykle DEM **przed** wykopaliskami i DEM **po** wykopaliskach)
- Poprawnie wybrać je na listach rozwijanych **DEM Pre** i **DEM Post** w sekcji Przedmiar
- Układ odniesienia (CRS) obu rastrów musi być spójny

### Nowe przyciski

Obok przycisku **Oblicz** dostępne są teraz trzy nowe przyciski:

| Przycisk | Opis |
|----------|-------------|
| **Pokaż 2D** | Ponownie centruje mapę QGIS na zasięgu ostatniego wykonanego obliczenia. Przydatne po pracy na innych obszarach, aby szybko wrócić do aktywnego przedmiaru. |
| **Pokaż 3D** | Otwiera interaktywne okno dialogowe 3D, które używa DEM pre jako terenu, z nałożonym rastrem różnicy („drape”). Zawiera: pole liczbowe **przewyższenia pionowego**, pola wyboru do włączania / wyłączania poszczególnych warstw i przycisk **resetowania widoku**. |
| **Utwórz siatkę 3D** | Buduje siatki TIN na podstawie DEM pre i post (za pomocą algorytmów QGIS Processing). Siatki można oglądać w przeglądarce 3D, co pozwala wizualnie ocenić obie powierzchnie i objętość zawartą między nimi. |

<!-- IMAGE: I tre nuovi pulsanti Mostra 2D, Mostra 3D, Crea mesh 3D accanto al pulsante Calcola -->
> **Ryc. 15**: Nowe przyciski **Pokaż 2D**, **Pokaż 3D** i **Utwórz siatkę 3D** obok przycisku **Oblicz** w panelu Przedmiar

<!-- IMAGE: Finestra di dialogo 3D con il DEM pre come terreno e il raster di differenza drappeggiato -->
> **Ryc. 16**: Interaktywne okno 3D przedmiaru z przewyższeniem pionowym i sterowaniem warstwami

### Typowy przepływ pracy

1. Wczytaj do projektu QGIS dwa rastry DEM (przed wykopaliskami i po nich)
2. Otwórz **Pulpit wykopalisk**
3. W sekcji **Przedmiar** wybierz oba DEM-y na listach rozwijanych **DEM Pre** i **DEM Post**
4. Naciśnij **Oblicz**: raster różnicy i poligon obszaru robót zostają utworzone automatycznie, a mapa zostaje dopasowana do ich zasięgu
5. Odczytaj wartości liczbowe (powierzchnia, objętość, wykop, nasyp) bezpośrednio w panelu
6. Naciśnij **Pokaż 3D**, aby otworzyć wizualizację trójwymiarową
7. (Opcjonalnie) Naciśnij **Utwórz siatkę 3D**, aby wygenerować i wyświetlić siatki TIN obu DEM-ów
8. Zapisz wynik w historii przyciskiem **Zapisz przedmiar**

### Organizacja plików na dysku

Wszystkie wygenerowane rastry i warstwy są zapisywane w:

```
<PYARCHINIT_HOME>/site_dashboard/<nome sito>/
```

gdzie `<PYARCHINIT_HOME>` to folder roboczy skonfigurowany w ustawieniach PyArchInit, a `<nome sito>` to nazwa stanowiska wybranego na pulpicie. Pozwala to zachować fizyczną historię przedmiarów i wykorzystywać je także w innych projektach QGIS.

### Aktualizacja: „Pokaż 2D” -- przekrój analityczny

Od kolejnego wydania przycisk **Pokaż 2D** w panelu Przedmiar nie ogranicza się już do ponownego wycentrowania mapy na ostatnim obliczeniu: otwiera analityczne okno dialogowe oparte na **matplotlib**, które jednym rzutem oka pokazuje wyniki wykopalisk w formie klasycznego przekroju archeologicznego.

Okno jest dostępne **tylko wtedy, gdy obliczenie wykonano w trybie „Różnica DEM”** (z DEM pre i DEM post). Jeśli użyłeś trybu **DEM + poligon**, przycisk działa jak dawniej i jedynie powiększa mapę QGIS do zasięgu obliczenia.

Gdy jest dostępne, okno zawiera następujące panele:

| Panel | Opis |
|----------|-------------|
| **Mapa cieplna różnicy DEM** | Dwuwymiarowa mapa cieplna rastra różnicy z rozbieżną rampą kolorów (wykop / nasyp) |
| **Histogram** | Rozkład głębokości **wykopu** i wysokości **nasypu**, aby od razu mieć statystykę przemieszczonych objętości |
| **Przekrój podłużny (E-W)** | Klasyczny przekrój archeologiczny: **DEM pre** jest rysowany na **niebiesko**, **DEM post** na **czerwono**, a usunięta objętość jest **wypełniona** między obiema liniami |
| **Przekrój poprzeczny (N-S)** | Ta sama logika co przekrój E-W, ale w kierunku północ-południe |
| **Pola liczbowe wiersz / kolumna** | Pozwalają przesuwać położenie obu przekrojów na rastrze, aby interaktywnie zbadać cały wykop |
| **Przycisk „Zapisz PNG”** | Eksportuje całą rycinę (mapa cieplna, histogram i dwa przekroje) jako obraz PNG, gotowy do włączenia do sprawozdania z wykopalisk |

<!-- IMMAGINE: Finestra analitica di Mostra 2D con heat-map, istogramma e sezioni E-W / N-S -->
> **Ryc. 17**: Nowe okno analityczne **Pokaż 2D** z mapą cieplną różnicy DEM, histogramem wykopu / nasypu oraz dwoma przekrojami, podłużnym i poprzecznym (DEM pre na niebiesko, DEM post na czerwono, usunięta objętość wypełniona między liniami)

### Aktualizacja: „Pokaż 3D” -- rozwiązanie zastępcze matplotlib

Przycisk **Pokaż 3D** obsługuje teraz automatycznie dwa scenariusze, zależnie od typu zainstalowanej kompilacji QGIS:

1. **QGIS z natywnym modułem 3D (dostępny Qt3D)**: jak dawniej otwiera się osadzone okno `Qgs3DMapCanvas`, z terenem opartym na DEM pre, przewyższeniem pionowym i sterowaniem warstwami.
2. **QGIS bez modułu 3D (błąd „QGIS 3D module not available”)**: pulpit automatycznie **przełącza się na przeglądarkę 3D opartą na matplotlib**, która należy do zależności już zainstalowanych przez wtyczkę, więc działa zawsze -- także w minimalnych wersjach QGIS lub skompilowanych bez obsługi 3D.

Zastępcza przeglądarka oferuje:

| Element | Opis |
|-----------|-------------|
| **Tryb wyświetlania** | Trzy tryby do wyboru: **Pre + Post** (obie powierzchnie nałożone), **Różnica** (tylko powierzchnia wykopu / nasypu), **Tylko Pre** (DEM pre jako powierzchnia odniesienia) |
| **Przewyższenie pionowe** | Suwak do uwypuklenia różnicy wysokości między obiema powierzchniami, przydatny, gdy wykop ma niewielką miąższość |
| **Interaktywny obrót** | Przeciągając myszą, możesz obracać scenę 3D w czasie rzeczywistym, aby oglądać wykop z dowolnego kąta |

<!-- IMMAGINE: Visualizzatore 3D matplotlib di fallback in modalita Pre + Post -->
> **Ryc. 18**: Zastępcza przeglądarka 3D matplotlib, gdy QGIS nie ma modułu Qt3D: pokazuje powierzchnię pre i powierzchnię post z regulowanym przewyższeniem pionowym

### Aktualizacja: „Utwórz siatkę 3D” -- automatyczny styl terenu

Przycisk **Utwórz siatkę 3D** stosuje teraz automatycznie **rampę kolorów typu teren** do *dataset group* wysokości siatki (`Bed Elevation`). Siatka przechodzi więc od koloru domyślnego (często płaskiej, mało czytelnej szarości) do prawdziwej mapy wysokości:

- **Zielony** dla najniższych wysokości
- **Pomarańczowy** dla wysokości pośrednich
- **Brązowy** dla najwyższych wysokości

Dzięki temu siatka jest od razu widoczna i czytelna w oknie mapy QGIS, jeszcze przed otwarciem widoku 3D. Po jej zbudowaniu wystarczy nacisnąć **Pokaż 3D**, aby zobaczyć ją jako powierzchnię trójwymiarową, zarówno w natywnym module 3D QGIS, jak i w opisanej wyżej zastępczej przeglądarce matplotlib.

<!-- IMMAGINE: Mesh 3D con la nuova rampa terreno verde / arancione / marrone -->
> **Ryc. 19**: Siatka 3D z nową rampą kolorów typu teren zastosowaną automatycznie do dataset group wysokości

### Aktualizacja: poligon jako maska przycinania

Jeśli w panelu Przedmiar oprócz dwóch DEM-ów wybierzesz także warstwę wektorową na liście rozwijanej **Warstwa poligonowa**, pozostawiając aktywny tryb **Różnica DEM**, poligon jest teraz używany jako **maska przycinania**: oba DEM-y są przycinane do poligonu przed obliczeniem różnicy, dzięki czemu analityczny przekrój 2D, zastępcza przeglądarka 3D matplotlib i siatka TIN działają wyłącznie na obszarze robót. Typowy przepływ pracy to: narysuj poligon wokół wykopu, wybierz DEM pre i post, wybierz poligon na liście **Warstwa poligonowa** i naciśnij **Oblicz**. Dwa przycięte rastry są automatycznie dodawane do grupy **„Pulpit wykopalisk - Przedmiary”** w panelu warstw, gotowe do ponownego użycia.

### Aktualizacja: „Utwórz siatkę 3D” -- koniec z awariami

Wcześniejsze wersje mogły na niektórych kompilacjach powodować awarię QGIS z powodu wewnętrznego błędu segmentacji C++ w algorytmach Processing używanych do budowy siatki. Generowanie zostało przepisane w **czystym Pythonie**: pulpit odczytuje DEM za pomocą GDAL i zapisuje bezpośrednio plik 2DM z **siatką czworokątów na regularnej siatce**, bez zależności od natywnych algorytmów. Wynik jest bezpieczny w każdej wersji QGIS. Siatki mające więcej niż około **15 000 komórek** są automatycznie przepróbkowywane, aby budowa była szybka, a plik lekki, natomiast komórki z wartością nodata są pomijane: jeśli aktywna jest poligonowa maska przycinania, siatka dokładnie odwzorowuje kształt obszaru robót. W rzadkim przypadku, gdy generowanie nie powiedzie się z innych powodów (pełny dysk, uprawnienia), okno dialogowe podpowiada teraz, aby od razu otworzyć **Pokaż 3D**, które korzysta z zastępczej przeglądarki matplotlib i nie wymaga żadnej warstwy siatki.

### Aktualizacja: automatyczne odświeżanie list rozwijanych po kliknięciu „Oblicz”

Panel Przedmiar **automatycznie aktualizuje listy DEM i poligonów przy każdym kliknięciu „Oblicz”**: nie trzeba już zamykać i ponownie otwierać pulpitu po wczytaniu nowego rastra lub narysowaniu nowego poligonu w projekcie. Wystarczy wczytać warstwę w QGIS, wrócić do panelu i nacisnąć **Oblicz** -- listy rozwijane **DEM Pre**, **DEM Post** i **Warstwa poligonowa** są na bieżąco wypełniane zgodnie z aktualnym stanem projektu. Ewentualna diagnostyka przycinania (powodzenie, niezgodny CRS, puste przecięcie) jest pokazywana na **pasku komunikatów QGIS**, dzięki czemu zawsze wiadomo, które warstwy zostały faktycznie użyte w obliczeniu.

### Aktualizacja: przycisk przemianowany na „Eksportuj 2DM + 3D”

Przycisk wcześniej nazwany **Utwórz siatkę 3D** został przemianowany na **Eksportuj 2DM + 3D**, aby odzwierciedlić jego nowe działanie: **nie** wczytuje już siatki jako warstwy do projektu QGIS (natywne API siatek może powodować awarie w niektórych kompilacjach QGIS) i ogranicza się do dwóch bezpiecznych i uzupełniających się operacji. Zapisuje na dysku pliki **2DM** na podstawie DEM pre i post (przydatne do importu w zewnętrznym oprogramowaniu do dalszego przetwarzania) i od razu otwiera **widok 3D matplotlib** na przyciętych DEM-ach, aby można było natychmiast wizualnie ocenić wynik. W ten sposób ryzyko awarii zostało całkowicie wyeliminowane, ponieważ API siatek QGIS nie jest w ogóle używane.

### Aktualizacja: przycinanie do poligonu z widoczną diagnostyką

Gdy wybierzesz warstwę na liście **Warstwa poligonowa** razem z dwoma DEM-ami, przycinanie rastrów do poligonu jest teraz **raportowane na pasku komunikatów QGIS**: w razie powodzenia pojawia się lista przyciętych plików zapisanych na dysku, a w razie niepowodzenia podawana jest konkretna przyczyna (na przykład poligon w innym CRS niż DEM-y, brak przecięcia geometrycznego między poligonem a rastrem, nieznaleziony lub nieczytelny plik źródłowy). Dzięki temu od razu wiadomo, dlaczego przycinanie nie zostało zastosowane i co poprawić (przeliczyć poligon do innego układu, przesunąć go nad obszar DEM-ów, sprawdzić ścieżkę pliku), bez konieczności otwierania dzienników czy konsoli Pythona.

### Aktualizacja: przycinanie do poligonu także w trybie „DEM na poligonie”

Przycinanie do poligonu działa teraz także po wybraniu przycisku opcji **DEM na poligonie** (tryb statystyk strefowych z jednym DEM): raster jest przycinany do zasięgu poligonu **zanim** zostanie przekazany do przeglądarek **Pokaż 2D**, **Pokaż 3D** i **Eksportuj 2DM + 3D**, dzięki czemu przekrój i widok 3D pokazują wyłącznie obszar robót, a nie cały DEM, jak to było wcześniej. Komunikat diagnostyczny przycinania pojawia się na **pasku komunikatów QGIS** dokładnie tak jak w trybie Różnica DEM. W tym scenariuszu z jednym DEM przeglądarka **Pokaż 2D** dostosowuje się automatycznie: mapa cieplna pokazuje wysokości z rampą **terrain**, histogram przedstawia rozkład wysokości z linią średniej, a oba przekroje, podłużny i poprzeczny, rysują tylko jedną linię wysokości (bez wypełnienia między pre a post, bo post nie istnieje).

### Aktualizacja: analiza kosztów przedmiaru

W panelu Przedmiar Pulpitu wykopalisk dodano nową ramkę **Analiza kosztów** z dwoma parametrami wejściowymi: **Koszt jednostkowy** (w euro/m3) i **Wydajność** (w m3/dzień). Przy każdym naciśnięciu przycisku **Oblicz** panel automatycznie aktualizuje trzy pochodne wartości widoczne na pierwszy rzut oka: **Koszt łączny** (objętość x koszt jednostkowy), **Szacowana liczba dni** (objętość / wydajność) i **Koszt dzienny** (koszt jednostkowy x wydajność). Oba parametry są automatycznie zapisywane **dla każdego stanowiska** w ustawieniach QGIS (klucze `pyArchInit/site_dashboard/costs/<sito>/...`), więc wystarczy wpisać je raz dla każdych wykopalisk: po zmianie stanowiska wartości są wczytywane ponownie bez konieczności ich ponownego wpisywania, a trzy sumy są przeliczane na bieżąco przy każdym nowym przedmiarze.

### Aktualizacja: wyrównane przycinanie pre/post

Obliczenie różnicy DEM wymaga, aby oba DEM-y (pre i post) były dokładnie wyrównane na tej samej siatce pikseli. We wcześniejszych wersjach, przy użyciu poligonu przycinania, dwa przycięte DEM-y mogły trafić na nieco różne siatki, a obliczenie `pre - post` dawało błędny lub pusty wynik. Teraz oba przycięcia używają jako odniesienia **natywnej rozdzielczości DEM pre** (ten sam `xRes` / `yRes` i to samo wyrównanie siatki), dzięki czemu oba przycięte rastry są zawsze idealnie zgodne co do piksela, a różnica daje prawidłowy wynik. Nawet minimalne wykopy, z których usunięto tylko „10 wiader ziemi” (około 1 m3), są teraz poprawnie uwzględniane w przedmiarze.

### Aktualizacja: nowa lista rozwijana „Mury / Struktury”

W panelu Przedmiar dodano drugą listę rozwijaną **Mury / Struktury**, która pozwala wybrać warstwę poligonów przedstawiających mury, struktury naziemne, filary lub inne części zbudowane, które **nie powinny być liczone** w obliczeniu metrów sześciennych wykopu. Po naciśnięciu **Oblicz** poligony murów są rasteryzowane jako NODATA na przyciętym rastrze różnicy, a ich komórki są wyłączane z sumy objętości; diagnostyka jest pokazywana na pasku komunikatów QGIS (na przykład `walls masked: muri_trincea_42`). Typowy archeologiczny przepływ pracy to: wczytaj DEM pre + DEM post + poligon obszaru wykopu + poligon odsłoniętych murów, wybierz oba na dwóch listach rozwijanych i naciśnij **Oblicz** -- wykopana objętość automatycznie pomija objętość struktur.

---

## Eksport pulpitu do PDF i CSV

Pulpit wykopalisk pozwala wyeksportować pełne podsumowanie danych zarządczych w dwóch formatach: **PDF** (dokument z układem stron, idealny do przekazania zleceniodawcy lub archiwizacji papierowej) i **CSV** (idealny do dalszych analiz w programie Excel lub innych arkuszach kalkulacyjnych).

### Eksport PDF

Przycisk **Eksportuj PDF** na Pulpicie wykopalisk generuje pełny raport o stanie wykopalisk. Od wersji 5.1 plik PDF zawiera:

- **Odnowioną stronę tytułową** z nazwą stanowiska, rokiem, którego dotyczy, i datą wygenerowania
- **Podsumowanie budżetu** ze szczegółowymi tabelami według kategorii i sumami (planowane a rzeczywiste)
- **Podsumowanie personelu** ze statystykami obecności, przepracowanymi godzinami i kosztami
- **Podsumowanie sprzętu** ze stanem inwentarza i zaległymi przeglądami
- **Nową sekcję „Przedmiar”** zawierającą:
  - Szczegółową tabelę wszystkich zapisanych obliczeń
  - **Sumy**: łączną powierzchnię (m2) i łączną objętość (m3)
  - **Statystyki**: objętość wykopu, objętość nasypu, powierzchnię objętą robotami
- **Nową sekcję „Analiza kosztów”** (umieszczoną między **Przedmiarem** a **Statystykami**) z kartą parametrów ustawionych wartości (koszt jednostkowy w euro/m3 i wydajność w m3/dzień), szczegółową tabelą dla każdego rekordu (data, typ, objętość, koszt, szacowana liczba dni, koszt dzienny) i wierszem **sum** na końcu tabeli; blok **Statystyki** został rozszerzony o **koszt łączny** i **łączną liczbę dni** wykopalisk
- **Pełną obsługę znaków specjalnych**: renderowanie plików PDF zostało poprawione dla wszystkich obsługiwanych języków, w tym liter ze znakami diakrytycznymi języka rumuńskiego (**ă**, **â**, **î**, **ș**, **ț**), znaków **greckich**, **arabskich**, **portugalskich** i **katalońskich**.

### Eksport CSV

Przycisk **Eksportuj CSV** generuje plik CSV zgodny z popularnymi arkuszami kalkulacyjnymi. Od wersji 5.1:

- **Kodowanie UTF-8 z BOM**: gwarantuje, że Excel (zwłaszcza wersja europejska) poprawnie otworzy plik bez uszkadzania liter ze znakami diakrytycznymi i znaków specjalnych
- **Separator `;`** (średnik): zgodny z europejskimi ustawieniami regionalnymi programu Excel
- **Sekcja COMPUTO METRICO**: zawiera wszystkie dane przedmiaru, z typem, powierzchnią, objętością i uwagami każdego obliczenia
- **Nowa sekcja `=== ANALISI COSTI ===`**: na początku podaje oba parametry (koszt jednostkowy w euro/m3 i wydajność w m3/dzień), a następnie szczegółową tabelę dla każdego rekordu (data, typ, objętość, koszt, szacowana liczba dni, koszt dzienny), gotową do filtrowania lub agregowania w programie Excel
- **Rozszerzony końcowy blok SUMMARY**: zbiorcze podsumowanie z sumami i statystykami, przydatne do szybkich analiz bez tworzenia formuł; teraz zawiera także **Koszt łączny** i **Łączną liczbę dni** obliczone na podstawie nowej analizy kosztów

<!-- IMAGE: Esempio di PDF esportato dal Cruscotto con la nuova sezione Computo Metrico -->
> **Ryc. 17**: Przykładowy wyeksportowany plik PDF z nową sekcją **Przedmiar** zawierającą tabelę, sumy i statystyki

<!-- IMAGE: Esempio di CSV esportato aperto in Excel con la sezione COMPUTO METRICO e il blocco SUMMARY -->
> **Ryc. 18**: Przykładowy wyeksportowany plik CSV otwarty w programie Excel z sekcją **COMPUTO METRICO** i końcowym blokiem **SUMMARY**

---

## Zalecany przepływ pracy

Aby w pełni wykorzystać moduł Zarządzanie wykopaliskami, zalecamy następujący przepływ pracy:

### Etap początkowy (przed wykopaliskami)

1. **Skonfiguruj stanowisko** w Karcie stanowiska PyArchInit (jeśli jeszcze nie istnieje)
2. **Wprowadź personel**: zarejestruj wszystkich członków zespołu w karcie Personel z kwalifikacjami, rolą i kosztem dziennym
3. **Wprowadź sprzęt**: zarejestruj cały posiadany sprzęt ze stanem i datami przeglądów
4. **Zdefiniuj budżet**: utwórz wszystkie przewidywane na sezon pozycje wydatków z planowanymi kwotami

### Etap operacyjny (w trakcie wykopalisk)

1. **Rejestruj obecności codziennie**: każdego dnia wypełniaj kartę Obecności dla każdego członka personelu
2. **Aktualizuj budżet**: w miarę ponoszenia wydatków aktualizuj kwoty rzeczywiste
3. **Aktualizuj stan sprzętu**: rejestruj zmiany stanu (in_uso, manutenzione, fuori_uso) i wykonane przeglądy
4. **Sprawdzaj pulpit**: regularnie zaglądaj na pulpit, aby monitorować wykorzystanie budżetu i stan wykopalisk

### Etap zamknięcia (koniec wykopalisk)

1. **Wykonaj obliczenia objętości**: użyj przedmiaru, aby udokumentować wykopane objętości
2. **Sprawdź budżet końcowy**: porównaj kwoty planowane z rzeczywistymi
3. **Uzupełnij daty zakończenia**: wpisz datę zakończenia dla personelu, który już nie pracuje

```
Początek sezonu         W trakcie wykopalisk       Koniec sezonu
 +-----------+          +----------------+         +-----------+
 | Personel  |   --->   | Obecności      |   --->  | Przedmiar |
 | Sprzęt    |          | (codzienne)    |         |           |
 | Budżet    |          | Budżet         |         | Budżet    |
 | (planow.) |          | (rzeczywisty)  |         | (końcowy) |
 +-----------+          +----------------+         +-----------+
                              |
                        Pulpit wykopalisk
                        (ciągłe monitorowanie)
```

---

## Rozwiązywanie problemów

### Pulpit nie pokazuje danych

- Sprawdź, czy **stanowisko** i **rok** wybrane w selektorach są poprawne
- Sprawdź, czy w bazie danych są rekordy dla wybranego stanowiska i roku
- Upewnij się, że połączenie z bazą danych jest aktywne (sprawdź pasek stanu PyArchInit)

### Wykres kołowy budżetu jest pusty

- Wykres jest generowany tylko wtedy, gdy istnieją rekordy budżetu z **kwotą rzeczywistą** większą od zera dla wybranego stanowiska i roku
- Sprawdź, czy wprowadzono co najmniej jedną pozycję budżetu z wypełnioną kwotą rzeczywistą

### Zaległe przeglądy nie są sygnalizowane

- Upewnij się, że pole **Data następnego przeglądu** jest wypełnione w kartach Sprzęt
- Ostrzeżenie włącza się tylko wtedy, gdy data następnego przeglądu jest **wcześniejsza** niż dzisiejsza data

### Obliczenie DEM zwraca błąd

- Sprawdź, czy wybrane warstwy DEM są **prawidłowymi rastrami** wczytanymi w projekcie QGIS
- W przypadku obliczenia DEM + poligon upewnij się, że warstwa poligonowa jest **warstwą wektorową** z geometrią typu poligon
- Sprawdź, czy układy odniesienia (CRS) warstw są spójne

### Pole ID personelu w karcie Obecności nie pasuje

- ID personelu w karcie Obecności musi odpowiadać liczbowemu identyfikatorowi rekordu w karcie Personel
- Sprawdź prawidłowe ID w karcie Personel, przechodząc do wybranego rekordu

---

## Najczęściej zadawane pytania

### Czy moduł Zarządzanie wykopaliskami działa zarówno z PostgreSQL, jak i z SQLite?

**Tak.** Jak wszystkie moduły PyArchInit, Zarządzanie wykopaliskami działa z oboma obsługiwanymi typami baz danych. Tabele są tworzone automatycznie przy pierwszym połączeniu, jeśli jeszcze nie istnieją.

### Czy mogę zarządzać kilkoma wykopaliskami jednocześnie?

**Tak.** Każdy rekord jest powiązany z konkretnym stanowiskiem przez pole **Stanowisko**. Różnymi wykopaliskami zarządzasz, po prostu wybierając odpowiednie stanowisko w selektorach. Pulpit pokazuje dane dotyczące wybranego stanowiska.

### Czy budżet na pulpicie jest powiązany z kosztami personelu?

Pulpit pokazuje informacje o budżecie i personelu w osobnych sekcjach. Budżet jest obliczany na podstawie karty Budżet, a koszt personelu na podstawie karty Obecności (suma kosztów dziennych). Nie ma automatycznego powiązania między tymi sekcjami, ale zalecamy dodanie pozycji budżetu w kategorii „Personel”, aby porównać koszt planowany z rzeczywistym wynikającym z obecności.

### Jak mogę wyeksportować dane budżetu lub obecności?

Dane są przechowywane w tabelach bazy danych PyArchInit. Możesz je wyeksportować standardowymi narzędziami eksportu QGIS lub bezpośrednimi zapytaniami SQL do bazy danych.

### Czy można dostosować kategorie budżetu?

**Tak.** Pole **Kategoria** w karcie Budżet jest polem tekstowym. Możesz zdefiniować dowolną kategoryzację, jaką uznasz za właściwą dla swoich wykopalisk. Zalecamy jednak utrzymywanie spójnego nazewnictwa, aby wykresy na pulpicie były czytelne.

### Jak działa automatyczny wybór stanowiska na pulpicie?

Jeśli w ustawieniach PyArchInit skonfigurowano **stanowisko domyślne**, pulpit wybiera je automatycznie przy otwarciu. W przeciwnym razie pokazywane jest pierwsze dostępne stanowisko z listy. Zawsze możesz ręcznie zmienić stanowisko za pomocą selektora.

### Czy obliczenia przedmiaru przepadają po zamknięciu QGIS?

**Nie.** Wyniki obliczeń są zapisywane w bazie danych PyArchInit. Tabela historii przedmiarów na pulpicie pokazuje wszystkie obliczenia wykonane w czasie, także po zamknięciu i ponownym otwarciu QGIS.

### Czy mogę usunąć obliczenie przedmiaru z historii?

Obliczenia zapisane w historii są rekordami bazy danych. Obecnie nie ma możliwości bezpośredniego usuwania ich z pulpitu, ale w razie potrzeby możesz je usunąć zapytaniem SQL do bazy danych.

---

*Dokumentacja PyArchInit - Zarządzanie wykopaliskami*
*Wersja: 5.1*
*Ostatnia aktualizacja: kwiecień 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/gestione_cantiere_animation.html)
