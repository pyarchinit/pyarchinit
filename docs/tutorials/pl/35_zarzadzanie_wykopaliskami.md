# PyArchInit - Zarządzanie wykopaliskami

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Dostęp do modułu](#dostęp-do-modułu)
3. [Panel wykopalisk](#panel-wykopalisk)
4. [Personel](#personel)
5. [Obecności](#obecności)
6. [Sprzęt](#sprzęt)
7. [Budżet](#budżet)
8. [Obmiar i obliczenia DEM](#obmiar-i-obliczenia-dem)
9. [Wizualizacja 2D i 3D obmiaru](#wizualizacja-2d-i-3d-obmiaru)
10. [Eksport panelu do PDF i CSV](#eksport-panelu-do-pdf-i-csv)
11. [Zalecany przepływ pracy](#zalecany-przepływ-pracy)
12. [Rozwiązywanie problemów](#rozwiązywanie-problemów)
13. [Najczęściej zadawane pytania](#najczęściej-zadawane-pytania)

---

## Wprowadzenie

Moduł **Zarządzanie wykopaliskami** gromadzi narzędzia do operacyjnej i administracyjnej części wykopalisk: personel, dzienne obecności, sprzęt, budżet oraz obmiar objętości wydobytej ziemi na podstawie dwóch DEM. Dane znajdują się w bazie danych PyArchInit (PostgreSQL lub SQLite) razem z danymi z wykopalisk, a każdy rekord należy do **stanowiska**.

<!-- VIDEO: Introduzione al modulo Gestione Cantiere -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do Zarządzania wykopaliskami]

### Składniki modułu

Moduł składa się z pięciu okien:

| Okno | Opis | Tabela |
|------|------|--------|
| **Panel wykopalisk** | Podsumowanie budżetu, personelu i sprzętu, obmiar, eksport PDF/CSV | `budget_table`, `presenze_table`, `attrezzature_table`, `computo_metrico_table` (odczyt i historia) |
| **Personel** | Dane osobowe i umowy osób pracujących na wykopaliskach | `personale_table` |
| **Obecności** | Dzienny rejestr obecności, urlopów, zwolnień lekarskich i przepracowanych godzin | `presenze_table` |
| **Sprzęt** | Inwentarz sprzętu ze stanem, przypisaniem i przeglądami | `attrezzature_table` |
| **Budżet** | Pozycje wydatków według roku z kwotami planowanymi i rzeczywistymi, plus zakładka analizy | `budget_table` |

### Słowniki (tezaurus)

Główne listy rozwijane w kartach wypełniane są z **Tezaurusa** kodami **14.1–14.7**. Nowa baza danych nie ma haseł: przykładowe, w 11 językach, znajdują się tylko w przykładowej bazie danych `pyarchinit_db.sqlite`, a każdy projekt używa ich, zmienia je lub zapisuje własne. Karta pokazuje hasła w języku QGIS, a potem te, które istnieją tylko w innym języku. Listy rozwijane są edytowalne: wartość można też wpisać ręcznie.

| Kod | Pole | Wartości domyślne (po polsku) |
|-----|------|-------------------------------|
| **14.1** | Personel › Rola | Kierownik, Kierownik obszaru, Archeolog, Technik, Robotnik, Konserwator, Geodeta, Rysownik, Fotograf, Student |
| **14.2** | Personel › Typ umowy | Umowa na czas nieokreślony, Umowa na czas określony, Współpraca, Samozatrudnienie, Wolontariusz, Staż/Praktyka |
| **14.3** | Obecności › Typ dnia | Dzień roboczy, Urlop, Zwolnienie lekarskie, Zwolnienie od pracy, Odpoczynek, Delegacja |
| **14.4** | Sprzęt › Kategoria | Maszyny, Instrument pomiarowy, Sprzęt fotograficzny, Narzędzie ręczne, Sprzęt ochronny, Sprzęt laboratoryjny, Pojazd |
| **14.5** | Sprzęt › Stan | W użyciu, W serwisie, Niesprawny, Dostępny |
| **14.6** | Sprzęt › Własność | Własny, Wynajęty, Użyczenie (bezpłatne), Wypożyczony |
| **14.7** | Budżet › Kategoria | Personel, Materiały, Sprzęt, Logistyka, Dokumentacja, Laboratorium, Inne |

---

## Dostęp do modułu

### Z paska narzędzi

Moduł ma własny pasek narzędzi, **„pyArchInit - Gestione Cantiere”**, z pięcioma ikonami (podzielonymi na trzy grupy). Nazwy ikon wyświetlane są po polsku:

1. **„Panel wykopalisk”** -- otwiera panel podsumowania
2. **„Personel”** -- otwiera kartę personelu
3. **„Obecności”** -- otwiera kartę obecności
4. **„Sprzęt”** -- otwiera kartę sprzętu
5. **„Budżet”** -- otwiera kartę budżetu

<!-- IMAGE: Barra degli strumenti Gestione Cantiere con le 5 icone -->
> **Rys. 1**: Pięć ikon paska „pyArchInit - Gestione Cantiere”

### Z menu

Te same pięć pozycji znajduje się w menu **Wtyczki › pyArchInit - Archaeological GIS Tools**.

### Uprawnienia

Przy bazie danych **SQLite** dostęp jest zawsze wolny. Przy **PostgreSQL**, jeśli istnieje tabela użytkowników pyArchInit (`pyarchinit_users`), pięć okien otwiera się tylko aktywnym użytkownikom z rolą **admin** lub **responsabile** oraz superużytkownikowi `postgres`; pozostałym wyświetla się komunikat **„Odmowa dostępu”**. Użytkownik, którego nie ma w tabeli, albo baza danych bez tej tabeli, ma wolny dostęp.

---

## Panel wykopalisk

**Panel wykopalisk** (kontroler: `Cantiere.py`) to pulpit modułu. Niczego się w nim nie wypełnia: odczytuje on dane z pozostałych kart.

### Nagłówek: Stanowisko, Rok, Odśwież

Na górze, zawsze widoczne, znajdują się:

| Kontrolka | Działanie |
|-----------|-----------|
| **Stanowisko** | Lista stanowisk z karty Stanowisko. Jeśli w konfiguracji ustawiono stanowisko robocze, jest ono wybierane przy otwarciu |
| **Rok** | Bieżący rok i dziewięć poprzednich. Dotyczy **tylko budżetu**: personel, sprzęt i historia obmiarów nie zależą od roku |
| **Odśwież** | Ponownie wczytuje dane z bazy danych |

Po zmianie stanowiska lub roku panel odświeża się sam.

### Trzy zakładki

| Zakładka | Zawartość |
|----------|-----------|
| **Podsumowanie** | Na górze **Podsumowanie budżetu**; pod nim, obok siebie, podsumowania **Personel** i **Sprzęt** |
| **Obmiar** | Wybór DEM i poligonów, **Oblicz**, powierzchnia i objętość, **Zapisz**, ramka **Analiza kosztów**, przyciski **Pokaż 2D**, **Pokaż 3D**, **Eksportuj 2DM + 3D** oraz tabela historii obmiarów |
| **Eksport** | Przyciski **Eksportuj PDF** i **Eksportuj CSV** |

<!-- IMAGE: Linguette Riepilogo / Computo Metrico / Esportazione della Dashboard Cantiere -->
> **Rys. 2**: Panel wykopalisk z nagłówkiem Stanowisko / Rok / Odśwież i trzema zakładkami

### Podsumowanie budżetu

Uwzględnia pozycje budżetu wybranego stanowiska i roku:

- **Planowane**: suma kwot planowanych
- **Wydane**: suma kwot rzeczywistych
- **Pasek postępu**: procent wydanych środków względem planowanych (zatrzymuje się na 100%; zero, jeśli nie ma kwoty planowanej)
- **Wykres kołowy „Budżet według kategorii”**: kwoty **rzeczywiste** pogrupowane według kategorii (Plotly, jeśli jest dostępny, w przeciwnym razie matplotlib). Pozycje bez kategorii trafiają do „Other”. Jeśli żadna pozycja nie ma kwoty rzeczywistej, wykres nie jest rysowany

<!-- IMAGE: Riepilogo budget con barra di avanzamento e grafico a torta -->
> **Rys. 3**: Podsumowanie budżetu z paskiem postępu i wykresem według kategorii

### Podsumowanie personelu

Odczytuje kartę Obecności stanowiska:

| Wskaźnik | Sposób obliczania |
|----------|-------------------|
| **Obecni** | Wiersze z typem dnia przepracowanego: „Dzień roboczy” lub „Delegacja” (oraz ich odpowiedniki w innych językach, a także wartości z poprzednich wersji, takie jak „Ordinaria”, „Mezza giornata”, „Formazione”) |
| **Urlop** | Wiersze z typem dnia „Urlop” |
| **Chorobowe** | Wiersze z typem dnia „Zwolnienie lekarskie” |
| **Suma godzin** | Suma godzin zwykłych i nadgodzin z bieżącego miesiąca |
| **Koszt całkowity** | Suma kosztów dnia z bieżącego miesiąca |

Porównanie nie rozróżnia wielkości liter. „Zwolnienie od pracy” i „Odpoczynek” nie wchodzą do żadnego licznika. Uwaga na dwa rozwiązania zastępcze:

- **Obecni / Urlop / Chorobowe** liczą obecności **z dzisiaj**; jeśli dzisiaj nie ma żadnego wpisu, liczą **wszystkie** wpisy stanowiska.
- **Suma godzin / Koszt całkowity** sumują **bieżący miesiąc**; jeśli w miesiącu nic nie ma, sumują **wszystkie** wpisy stanowiska.

<!-- IMAGE: Riepilogo personale della dashboard -->
> **Rys. 4**: Podsumowanie personelu w Panelu wykopalisk

### Podsumowanie sprzętu

| Wskaźnik | Sposób obliczania |
|----------|-------------------|
| **Razem** | Cały sprzęt stanowiska |
| **W użyciu** | Stan „W użyciu” (oraz odpowiedniki w innych językach) |
| **W konserwacji** | Stan „W serwisie” |
| **Alert przeglądu** | Na czerwono **„⚠ N zaległych przeglądów!”**, jeśli istnieje sprzęt z datą **Następny przegląd** wcześniejszą niż dzisiaj; w przeciwnym razie na zielono **„Brak zaległości”** |

Sprzęt **wycofany** („Niesprawny” oraz wartości z poprzednich wersji „Dismessa”, „Fuori uso”) nie generuje alertu. Stany „Niesprawny” i „Dostępny” nie mają własnego licznika: wchodzą tylko do **Razem**.

<!-- IMAGE: Riepilogo attrezzature con avviso di manutenzione scaduta -->
> **Rys. 5**: Podsumowanie sprzętu z alertem o zaległych przeglądach

### Historia obmiarów

Na dole zakładki **Obmiar** tabela wymienia **zapisane** obmiary stanowiska, z kolumnami **Data**, **Typ**, **Powierzchnia (m²)**, **Objętość (m³)** i **Uwagi**. Obliczenie i zapis opisano w sekcji [Obmiar i obliczenia DEM](#obmiar-i-obliczenia-dem).

---

## Personel

Karta **Personel** (kontroler: `Personale.py`) to ewidencja osób pracujących na wykopaliskach. Ma standardowy pasek narzędzi DBMS PyArchInit (nawigacja, nowy rekord, zapisz, usuń, szukaj, sortuj, pokaż wszystkie).

### Pola karty

| Sekcja | Pole | Opis |
|--------|------|------|
| Nagłówek | **Stanowisko** | Stanowisko wykopalisk. **Obowiązkowe** |
| Dane osobowe | **Imię**, **Nazwisko** | **Obowiązkowe** |
| Dane osobowe | **Rola** | Lista rozwijana z tezaurusa 14.1 |
| Dane osobowe | **Kwalifikacje** | Tytuł zawodowy, tekst dowolny |
| Dane osobowe | **NIP/PESEL** | Razem ze stanowiskiem tworzy klucz unikalny: na tym samym stanowisku nie mogą być dwie osoby z tym samym numerem |
| Dane osobowe | **Email**, **Telefon**, **Adres** | Kontakt |
| Dane osobowe | **Data urodzenia** | Kalendarz |
| Umowa | **Typ umowy** | Lista rozwijana z tezaurusa 14.2 |
| Umowa | **Data rozpoczęcia**, **Data zakończenia** | Okres umowy |
| Umowa | **Stawka godzinowa** | Euro za godzinę; karta Obecności oblicza z niej koszt dnia |
| Umowa | **Stawka dzienna** | Euro za dzień; karta Obecności używa jej (÷ 8 godzin), gdy brak stawki godzinowej; pojawia się na liście personelu w eksportach Panelu |
| Umowa | **IBAN** | Dane administracyjne |
| Stan | **Aktywny** | Pole wyboru: zaznaczone = w służbie. To tylko informacja, nie filtruje pozostałych kart |
| Na dole | **Uwagi** | Tekst dowolny |

Daty, których się nie ustawi, pozostają na **01/01/2000** i tak są zapisywane. Kwoty wpisuje się z kropką dziesiętną; wartość nieliczbowa jest odrzucana.

<!-- IMAGE: Scheda Personale con i campi compilati -->
> **Rys. 6**: Karta Personel

---

## Obecności

Karta **Obecności** (kontroler: `Presenze.py`) to dzienny rejestr. Każdy wiersz jest unikalny dla **stanowiska, osoby, daty i zmiany**: dozwolone są dwie różne zmiany tej samej osoby tego samego dnia.

### Pola karty

| Pole | Opis |
|------|------|
| **Stanowisko** | **Obowiązkowe** |
| **Personel** | Lista rozwijana z osobami stanowiska w postaci „id - Imię Nazwisko”; w bazie danych zapisywany jest numer `id_personale` |
| **Data** | **Obowiązkowa**: przy domyślnej dacie 01/01/2000 zapis jest blokowany |
| **Godzina wejścia**, **Godzina wyjścia** | Format hh:mm; gdy wpisane są obie, karta oblicza godziny |
| **Godziny zwykłe**, **Nadgodziny** | Obliczane z godzin: do 8 godzin zwykłych, reszta to nadgodziny. Nadgodziny można poprawić ręcznie (kropka dziesiętna) |
| **Typ dnia** | Lista rozwijana z tezaurusa 14.3 |
| **Zmiana** | Tekst dowolny (np. „Rano”, „Popołudnie”) |
| **Obszar pracy** | Tekst dowolny |
| **Koszt dnia** | W euro, obliczany ze stawki osoby (patrz niżej) |
| **Uwagi** | Tekst dowolny |

Jak karta oblicza godziny i koszt:

- **Godziny** są przeliczane, gdy **zmieni się** Godzinę wejścia lub Godzinę wyjścia i opuści pole (Enter lub Tab). Wyjście wcześniejsze niż wejście oznacza zmianę przechodzącą przez północ. Karta nie ma pola przerwy: liczy się cały odstęp, więc przerwę odejmuje się, poprawiając godzinę
- **Koszt** to (godziny zwykłe + nadgodziny × 1,25) × **Stawka godzinowa** osoby (karta Personel); jeśli osoba ma tylko **Stawkę dzienną**, stawka godzinowa to dzienna ÷ 8. Jest przeliczany, gdy zmieniają się godziny, gdy poprawia się nadgodziny i gdy wybiera się osobę
- Jeśli osoba nie ma żadnej stawki, koszt pozostaje bez zmian
- Przeglądanie rekordów **niczego nie** przelicza: zapisane godziny i koszt, także z poprzednich wersji, pozostają, dopóki nie zmieni się godziny, nadgodzin albo osoby

### Przyciski szybkie

| Przycisk | Działanie |
|----------|-----------|
| **Zarejestruj dziś** | Dzisiejsza data, **Typ dnia = „Dzień roboczy”**, godzina wejścia = bieżąca godzina, 8 godzin zwykłych, 0 nadgodzin, **Zmiana = „Rano”**; jeśli osoba jest już wybrana, koszt z jej stawki |
| **Urlop** / **Zwolnienie lekarskie** / **Dzień wolny** | Dzisiejsza data, odpowiedni typ dnia („Urlop” / „Zwolnienie lekarskie” / „Zwolnienie od pracy”), godziny wyczyszczone, godziny i koszt na 0 |

Typ dnia pobierany jest z tezaurusa w używanym języku („Working”, „Arbeitstag”… po angielsku, po niemiecku…); jeśli tezaurus jest pusty, używana jest ta sama wartość domyślna. Jeśli przeglądany był rekord, przycisk najpierw przechodzi do **nowego rekordu**, a dopiero potem go wypełnia, więc przeglądany rekord się nie zmienia; cztery przyciski działają tak samo, niezależnie od tego, czy zaczyna się od nowego, czy od przeglądanego rekordu. Rekord trzeba następnie zapisać przyciskiem **Zapisz**.

### Eksport

- **Eksportuj PDF**: raport A4 poziomy z bieżących rekordów (pokazanych po wyszukiwaniu albo wszystkich), z imieniem i nazwiskiem zamiast numeru osoby
- **Eksportuj Excel**: plik **CSV** lub **Excel (.xlsx)** z bieżących rekordów; osoba pojawia się jako numer `id_personale`

<!-- IMAGE: Scheda Presenze con i pulsanti rapidi -->
> **Rys. 7**: Karta Obecności z przyciskami Zarejestruj dziś, Urlop, Zwolnienie lekarskie, Dzień wolny

---

## Sprzęt

Karta **Sprzęt** (kontroler: `Attrezzature.py`) to inwentarz wykopalisk. Każdy sprzęt jest unikalny dla **stanowiska i kodu inwentarzowego**.

### Pola karty

| Sekcja | Pole | Opis |
|--------|------|------|
| Nagłówek | **Stanowisko** | **Obowiązkowe** |
| Identyfikacja | **Kod inwentarzowy** | Razem ze stanowiskiem tworzy klucz unikalny |
| Identyfikacja | **Nazwa** | **Obowiązkowa**, wpisywana ręcznie |
| Identyfikacja | **Kategoria** | Lista rozwijana z tezaurusa 14.4 |
| Identyfikacja | **Marka**, **Model**, **Numer seryjny** | Tekst dowolny |
| Własność i koszty | **Własność** | Lista rozwijana z tezaurusa 14.6 |
| Własność i koszty | **Data zakupu**, **Koszt zakupu**, **Koszt wynajmu/dzień** | Daty i kwoty w euro |
| Stan i przypisanie | **Stan** | Lista rozwijana z tezaurusa 14.5 |
| Stan i przypisanie | **Przypisano do** | Numer identyfikacyjny osoby (id z karty Personel); przyjmuje tylko liczby, puste, jeśli sprzęt nie jest przypisany |
| Konserwacja | **Ostatni przegląd**, **Następny przegląd** | Kalendarz |
| Na dole | **Uwagi** | Tekst dowolny |

### Wartości stanu

| Wartość | Skutek w Panelu |
|---------|-----------------|
| **W użyciu** | Liczony w „W użyciu” |
| **W serwisie** | Liczony w „W konserwacji” |
| **Niesprawny** | Uznany za wycofany: brak alertu przeglądu |
| **Dostępny** | Tylko w sumie |

### Alert przeglądu

Przy otwarciu rekordu, jeśli **Następny przegląd** przypada **dzisiaj lub już minął**, karta wyświetla ostrzeżenie „Sprzęt '…' wymaga przeglądu!”, z wyjątkiem sprzętu niesprawnego. Panel natomiast liczy daty **wcześniejsze niż dzisiaj**.

Uwaga: **Następny przegląd**, który nigdy nie został ustawiony, pozostaje na 01/01/2000 i dlatego wychodzi jako zaległy. Po każdej interwencji należy zaktualizować zarówno ostatni, jak i następny przegląd.

<!-- IMAGE: Scheda Attrezzature con i campi compilati -->
> **Rys. 8**: Karta Sprzęt

---

## Budżet

Karta **Budżet** (kontroler: `Budget.py`) ma dwie zakładki: **Dane** i **Analiza**.

### Zakładka Dane

| Sekcja | Pole | Opis |
|--------|------|------|
| Nagłówek | **Stanowisko** | **Obowiązkowe** |
| Nagłówek | **Rok** | **Obowiązkowy** i liczbowy |
| Pozycja wydatków | **Kategoria** | Lista rozwijana z tezaurusa 14.7; sumy i wykresy grupują według tej wartości |
| Pozycja wydatków | **Opis** | Tekst dowolny |
| Pozycja wydatków | **Dostawca**, **Numer faktury** | Tekst dowolny |
| Pozycja wydatków | **Data wydatku** | Używana przez wykres miesięczny w Analizie |
| Pozycja wydatków | **Data rejestracji** | Odniesienie administracyjne |
| Kwoty | **Kwota planowana**, **Kwota rzeczywista** | Euro, z kropką dziesiętną |
| Na dole | **Uwagi** | Tekst dowolny |

Wiele pozycji może mieć tę samą kategorię.

### Zakładka Analiza

Odświeża się po jej otwarciu lub przyciskiem **Odśwież analizę**; filtr **Rok** (puste = wszystkie lata) zawęża pozycje stanowiska.

- Cztery ramki: **Suma planowana**, **Suma rzeczywista**, **Odchylenie** (planowane − rzeczywiste: zielone, jeśli dodatnie, czerwone, jeśli ujemne) i **Wykorzystanie budżetu** (pasek zielony do 100%, czerwony powyżej)
- Tabela według kategorii: planowane, rzeczywiste, odchylenie, procent i stan **Poniżej budżetu** / **Zgodnie z budżetem** / **Powyżej budżetu**, z wierszem sum
- Wykresy **Wydatki według kategorii**, **Miesięczny trend wydatków** (według miesiąca Daty wydatku) i **Odchylenie według kategorii**
- **Eksportuj analizę do PDF**: PDF podsumowania

### Przykładowa struktura budżetu

| Kategoria | Opis | Kwota planowana | Kwota rzeczywista |
|-----------|------|:---------------:|:-----------------:|
| Personel | Wynagrodzenia archeologów | 15000.00 | 12350.00 |
| Personel | Wynagrodzenia robotników | 8000.00 | 7200.00 |
| Sprzęt | Wynajem tachimetru | 3000.00 | 3000.00 |
| Materiały | Plandeki ochronne | 500.00 | 480.00 |
| Logistyka | Paliwo | 2000.00 | 1800.00 |
| Dokumentacja | Woreczki, etykiety, karty | 300.00 | 250.00 |

<!-- IMAGE: Linguetta Analisi della scheda Budget -->
> **Rys. 9**: Zakładka Analiza karty Budżet

---

## Obmiar i obliczenia DEM

Obmiar wykonuje się w zakładce **Obmiar** Panelu i porównuje **dwa DEM** tych samych wykopalisk: jeden **przed** i jeden **po**.

### Kontrolki

| Kontrolka | Zastosowanie |
|-----------|--------------|
| **DEM przed** | Raster terenu przed wykopaliskami |
| **DEM po** | Raster terenu po wykopaliskach |
| **Warstwa poligonów** | Opcjonalnie: poligon obszaru prac, używany jako **maska przycinania** |
| **Mury / Struktury** | Opcjonalnie: poligony murów i struktur, które należy **wyłączyć** z objętości |
| **Oblicz** | Wykonuje obliczenie |
| **Powierzchnia (m²)**, **Objętość (m³)** | Wyniki |
| **Zapisz** | Zapisuje wynik w historii |

Listy rozwijane wymieniają warstwy rastrowe i poligonowe projektu QGIS i są **przeładowywane przy każdym kliknięciu Oblicz**: warstwa dodana po otwarciu panelu jest od razu dostępna.

### Procedura

1. Wczytaj do QGIS oba DEM (w tym samym układzie odniesienia)
2. Otwórz **Panel wykopalisk**, zakładkę **Obmiar**
3. Wybierz **DEM przed** i **DEM po**: muszą to być dwa **różne** rastry (także jako pliki na dysku), w przeciwnym razie obliczenie zatrzymuje się z ostrzeżeniem
4. Opcjonalnie: wybierz **Warstwa poligonów** i/lub **Mury / Struktury**
5. Naciśnij **Oblicz**
6. Odczytaj powierzchnię i objętość; naciśnij **Zapisz**, aby zachować je w historii

### Co jest obliczane

- Różnica to **DEM pre − DEM post** na siatce DEM pre: wartości **dodatnie** = usunięta ziemia (wykop), **ujemne** = dodana ziemia (nasyp)
- **Objętość (m³)**: suma wartości bezwzględnych różnicy pomnożona przez powierzchnię piksela, czyli łączne przemieszczenie ziemi (wykop + nasyp)
- **Powierzchnia (m²)**: powierzchnia komórek, w których różnica przekracza **1 cm**

### Poligon przycinania

Po wybraniu **Warstwa poligonów** oba DEM są przycinane do poligonu **przed** obliczeniem różnicy, na tej samej siatce pikseli co DEM pre (dzięki temu oba wycinki pozostają wyrównane). Przycięte DEM są dodawane do projektu. Wynik przycinania (zapisane pliki albo przyczyna niepowodzenia: inny CRS, brak przecięcia, nieczytelny plik) pojawia się na **pasku komunikatów QGIS**.

### Mury i struktury

Z warstwą w **Mury / Struktury** komórki pokryte poligonami murów stają się NODATA w rastrze różnicy i nie wchodzą do objętości. Pasek komunikatów to potwierdza (np. `walls masked: muri_trincea_42`).

### Zapis w historii

Obliczenie **nie** zapisuje się samo: robi to przycisk **Zapisz**, który rejestruje stanowisko, nazwę „Calcolo RRRR-MM-DD gg:mm”, typ `differenza_dem`, nazwy DEM i poligonu, powierzchnię, objętość i datę. Historia odświeża się od razu. Obmiary typu `dem_poligono` zapisane w poprzednich wersjach pozostają widoczne w historii, ale tego trybu nie można już wybrać: poligon służy tylko do przycinania.

### Analiza kosztów

Ramka **Analiza kosztów**, pod przyciskiem **Zapisz**, ma dwie wartości do ustawienia:

- **Koszt jednostkowy** (€/m³)
- **Wydajność** (m³ dziennie)

oraz trzy wyniki obliczane dla bieżącej objętości: **Koszt całkowity** (objętość × koszt jednostkowy), **Szacowana liczba dni** (objętość ÷ wydajność) i **Koszt dzienny** (koszt jednostkowy × wydajność). Obie wartości są zapamiętywane **dla każdego stanowiska** w ustawieniach QGIS (`pyArchInit/site_dashboard/costs/<sito>/…`) i wczytywane ponownie po powrocie do tego stanowiska.

### Zastosowania praktyczne

- **Objętości wykopu**: porównując DEM z dwóch sezonów, otrzymuje się przemieszczoną objętość
- **Sektory**: z poligonem przycinania obliczenie ogranicza się do jednego wykopu lub obszaru
- **Struktury**: po wyłączeniu murów objętość dotyczy wyłącznie ziemi
- **Dokumentacja postępu**: historia rejestruje postęp w czasie

<!-- IMAGE: Linguetta Computo Metrico dopo un calcolo -->
> **Rys. 10**: Zakładka Obmiar po obliczeniu, z powierzchnią, objętością i Analizą kosztów

---

## Wizualizacja 2D i 3D obmiaru

### Co się dzieje po naciśnięciu „Oblicz”

1. Raster różnicy jest zapisywany jako GeoTIFF w `<PYARCHINIT_HOME>/site_dashboard/<nazwa stanowiska>/`, gdzie pozostają też wycinki, poligon obszaru i pliki 2DM
2. Jest dodawany do projektu w grupie **„Panel wykopalisk - Obmiar”**
3. Otrzymuje rozbieżną rampę kolorów wyśrodkowaną na zerze: **czerwony** dla wykopu (wartości dodatnie), **niebieski** dla nasypu (wartości ujemne), prawie biały wokół zera
4. Komórki ze zmianą powyżej 1 cm stają się warstwą poligonową **„Cut area - <stanowisko>”** (GeoPackage) z półprzezroczystym czerwonym wypełnieniem, w tej samej grupie
5. Mapa przybliża się do zasięgu obliczenia
6. Aktywują się przyciski **Pokaż 2D**, **Pokaż 3D** i **Eksportuj 2DM + 3D**

### Pokaż 2D

Otwiera okno **„Przekroje DEM - Obmiar”** (matplotlib):

| Panel | Opis |
|-------|------|
| **„Różnica DEM (przed - po)”** | Mapa ciepła różnicy |
| **„Rozkład wykop / nasyp”** | Histogram głębokości wykopu i wysokości nasypu |
| **„Przekrój podłużny (W-Z)”** | DEM pre i DEM post wzdłuż wiersza, z wykopaną objętością wypełnioną między dwiema liniami |
| **„Przekrój poprzeczny (N-S)”** | To samo wzdłuż kolumny |
| **„Wiersz (0 = północ)”** / **„Kolumna (0 = zachód)”** | Przesuwają oba przekroje po rastrze |
| **„Zapisz PNG”** | Zapisuje całą figurę jako obraz |

Jeśli okna nie można otworzyć, przycisk jedynie przybliża mapę do rastra różnicy.

<!-- IMAGE: Finestra Sezioni DEM con mappa di calore, istogramma e sezioni -->
> **Rys. 11**: Okno Pokaż 2D z mapą ciepła, histogramem i dwoma przekrojami

### Pokaż 3D

Otwiera **„Widok 3D DEM - Obmiar”**, wybierając pierwszy dostępny silnik, w kolejności:

1. **PyVista** (VTK)
2. **Plotly** w widoku webowym (wymaga Qt WebEngine)
3. **Widok 3D QGIS** (`Qgs3DMapCanvas`), z DEM pre jako terenem i nałożoną różnicą
4. **matplotlib**, który działa zawsze (na krawędziach wycinka mogą pojawić się kolce)

Użyty silnik albo przyczyna pominięcia któregoś z nich pojawia się na pasku komunikatów QGIS. W oknach PyVista, Plotly i matplotlib dostępne są:

| Kontrolka | Opis |
|-----------|------|
| **„Tryb”** | **„Przed + Po”**, **„Tylko różnica”**, **„Tylko DEM przed”** |
| **„Przewyższenie Z”** | Od 0,1 do 20 (domyślnie 2) |
| **„Zapisz PNG”** / **„Zamknij”** | Zapisuje obraz / zamyka |

<!-- IMAGE: Vista 3D in modalità Pre + Post -->
> **Rys. 12**: Widok 3D obmiaru w trybie Pre + Post

### Eksportuj 2DM + 3D

Zapisuje na dysku, w folderze stanowiska, plik **2DM** dla DEM pre i drugi dla DEM post (regularna siatka czworokątów; powyżej około **15 000 komórek** DEM jest przepróbkowywany, komórki NODATA są pomijane, a siatka podąża za przycięciem). Następnie otwiera widok 3D (PyVista, w przeciwnym razie Plotly, w przeciwnym razie matplotlib). Pliki 2DM **nie** są wczytywane do projektu QGIS: służą do programów zewnętrznych.

---

## Eksport panelu do PDF i CSV

Przyciski znajdują się w zakładce **Eksport**. Potrzebne jest wybrane stanowisko. Proponowany plik to `site_dashboard_<stanowisko>_<rok>` w folderze PyArchInit.

### Eksport PDF

Raport A4 zawierający:

- **Stronę tytułową** ze stanowiskiem, rokiem i datą wygenerowania
- **Podsumowanie budżetu** stanowiska i roku: tabela Kategoria / Opis / Planowane / Rzeczywiste / Różnica z sumą i wykresem słupkowym według kategorii
- **Personel**: lista osób stanowiska (Imię, Nazwisko, Rola, Umowa, E-mail, Stawka dzienna)
- **Inwentarz sprzętu**: Kod, Nazwa, Kategoria, Marka, Model, Stan
- **Obmiar**: wszystkie zapisane obmiary stanowiska, z łączną powierzchnią i objętością
- **Analiza kosztów**: ustawiony koszt jednostkowy i wydajność, a dla każdego obmiaru objętość, koszt, dni i koszt dzienny, z sumami
- **Statystyki**: personel razem, sprzęt razem, planowane, rzeczywiste, odchylenie, liczba obmiarów, łączna powierzchnia i objętość, wykop i nasyp, koszt całkowity i dni

W statystykach **Wykop** sumuje objętości obmiarów `differenza_dem`, a **Nasyp** objętości pozostałych typów (starych `dem_poligono`). PDF używa czcionek Unicode, dzięki czemu poprawnie wyświetla litery z akcentami, grekę, arabski, rumuński i polski.

### Eksport CSV

- Kodowanie **UTF-8 z BOM** i separator **`;`**, aby Excel otwierał plik poprawnie
- Sekcje (w języku QGIS): `=== METADANE ===`, `=== BUDŻET ===`, `=== PERSONEL ===`, `=== SPRZĘT ===`, `=== OBMIAR ===`, `=== ANALIZA KOSZTÓW ===`, `=== PODSUMOWANIE ===`
- Budżet obejmuje dostawcę, fakturę i datę; personel także telefon; sprzęt także własność
- Nagłówki są w języku QGIS (wszystkie 11 języków, także polski)

<!-- IMAGE: PDF esportato dal Cruscotto -->
> **Rys. 13**: Przykład PDF wyeksportowanego z Panelu wykopalisk

---

## Zalecany przepływ pracy

### Etap początkowy (przed wykopaliskami)

1. **Skonfiguruj stanowisko** w karcie Stanowisko PyArchInit (jeśli jeszcze nie istnieje)
2. **Wprowadź personel** z rolą, umową i stawkami
3. **Wprowadź sprzęt** ze stanem i datami przeglądów
4. **Zdefiniuj budżet**: pozycje planowane na sezon, z rokiem i kwotą planowaną

### Etap operacyjny (w trakcie wykopalisk)

1. **Rejestruj obecności codziennie** (Zarejestruj dziś, potem Zapisz)
2. **Aktualizuj kwoty rzeczywiste** budżetu w miarę wydatków
3. **Aktualizuj stan sprzętu** i wykonane przeglądy
4. **Sprawdzaj Panel**, aby śledzić postęp

### Etap zamknięcia (koniec wykopalisk)

1. **Oblicz objętości** obmiarem i zapisz je przyciskiem **Zapisz**
2. **Sprawdź budżet końcowy** w zakładce Analiza
3. **Zamknij umowy**: Data zakończenia i pole „Attivo” w karcie Personel
4. **Wyeksportuj** PDF lub CSV z Panelu

```
Początek sezonu         W trakcie wykopalisk       Koniec sezonu
 +-----------+          +----------------+         +-----------+
 | Personel  |   --->   | Obecności      |   --->  | Obmiar    |
 | Sprzęt    |          | (codzienne)    |         |           |
 | Budżet    |          | Budżet         |         | Budżet    |
 | (plan)    |          | (rzeczywisty)  |         | (końcowy) |
 +-----------+          +----------------+         +-----------+
                              |
                        Panel wykopalisk
                        (stałe monitorowanie)
```

---

## Rozwiązywanie problemów

### Panel nie pokazuje danych

- Sprawdź wybrane **stanowisko** i naciśnij **Odśwież**
- W przypadku budżetu sprawdź też **rok**: podsumowanie uwzględnia tylko pozycje z tego roku
- W PostgreSQL, jeśli pojawia się „Odmowa dostępu”, potrzebna jest rola admin lub responsabile

### „Obecni” pozostaje na zerze

- Typ dnia musi być „Dzień roboczy” lub „Delegacja” (albo odpowiednik w innych językach); inna wartość wpisana ręcznie nie jest liczona
- „Zwolnienie od pracy” i „Odpoczynek” nie są liczone jako obecności

### Wykres kołowy budżetu jest pusty

- Wykres używa **kwot rzeczywistych**: potrzebna jest co najmniej jedna pozycja stanowiska i roku z kwotą rzeczywistą większą od zera

### Nieoczekiwane alerty przeglądów

- **Następny przegląd**, który nigdy nie został ustawiony, pozostaje na 01/01/2000 i wychodzi jako zaległy: ustaw prawdziwą datę
- Dla sprzętu, który nie jest już używany, ustaw stan **Niesprawny**

### Obliczenie DEM się zatrzymuje

- „Select both DEM layers”: wybierz oba DEM
- „DEM przed” i „DEM po” to ta sama warstwa lub ten sam plik: wybierz dwa różne rastry
- Przycięcie nie jest stosowane: odczytaj przyczynę na pasku komunikatów QGIS (CRS inny niż DEM, poligon, który nie styka się z rastrami)

### Osoba nie pojawia się na liście Personel w Obecnościach

- Lista pokazuje tylko osoby **stanowiska** wybranego w karcie Obecności

---

## Najczęściej zadawane pytania

### Czy moduł działa zarówno z PostgreSQL, jak i z SQLite?

**Tak.** Tabele i wartości tezaurusa są tworzone przez aktualizację bazy danych w obu przypadkach. W PostgreSQL dostęp może być ograniczony według roli (zob. [Dostęp do modułu](#dostęp-do-modułu)).

### Czy mogę zarządzać wieloma wykopaliskami?

**Tak.** Każdy rekord należy do stanowiska; Panel pokazuje wybrane stanowisko.

### Czy budżet jest powiązany z kosztami personelu?

Nie. Budżet pochodzi z karty Budżet, koszt personelu z sumy kosztów dnia w Obecnościach. Aby je porównać, warto utworzyć pozycję budżetu z kategorii „Personel”.

### Czy kategorie budżetu można dostosować?

**Tak.** Można dodać wartości do tezaurusa 14.7 albo wpisać kategorię ręcznie. Używanie zawsze tych samych terminów sprawia, że sumy i wykresy są czytelne.

### Czy obliczenia obmiaru giną po zamknięciu QGIS?

Obmiary zapisane przyciskiem **Zapisz** pozostają w bazie danych; rastry i poligony pozostają w folderze `site_dashboard` stanowiska. Niezapisane obliczenie nie pojawia się w historii.

### Czy mogę usunąć obmiar z historii?

Nie z poziomu Panelu. Obmiary to wiersze tabeli `computo_metrico_table` i można je usunąć zapytaniem SQL.

---

*Dokumentacja PyArchInit - Zarządzanie wykopaliskami*
*Wersja: 5.31*
*Ostatnia aktualizacja: grudzień 2026*
