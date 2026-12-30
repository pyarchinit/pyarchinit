# PyArchInit - StratiGraph: Panel synchronizacji

> Panel i okno pokoju działają w języku interfejsu QGIS; poniżej przyciski są cytowane tak, jak wyglądają po polsku.

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Otwieranie panelu](#otwieranie-panelu)
3. [Poznaj interfejs](#poznaj-interfejs)
4. [Eksport pakietów](#eksport-pakietów)
5. [Synchronizacja](#synchronizacja)
6. [Zarządzanie kolejką](#zarządzanie-kolejką)
7. [Wysyłanie stanowiska do pokoju StratiGraph](#wysyłanie-stanowiska-do-pokoju-stratigraph)
8. [Konfiguracja](#konfiguracja)
9. [Rozwiązywanie problemów](#rozwiązywanie-problemów)
10. [Najczęściej zadawane pytania](#najczęściej-zadawane-pytania)

---

## Wprowadzenie

Od wersji **5.0.2-alpha** PyArchInit zawiera panel **StratiGraph Sync**, który umożliwia synchronizację danych z grafem wiedzy (Knowledge Graph) StratiGraph w trybie offline-first. Panel jest częścią europejskiego projektu **StratiGraph** (Horizon Europe) i realizuje przepływ pracy offline-first: pracujesz lokalnie bez internetu, eksportujesz pakiety (bundle), gdy jesteś gotowy, a system synchronizuje się automatycznie po przywróceniu łączności.

<!-- VIDEO: Introduzione a StratiGraph Sync -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do StratiGraph Sync]

### Przegląd przepływu pracy

```
1. Praca offline        2. Eksport pakietu     3. Synchronizacja
   (OFFLINE_EDITING)       (LOCAL_EXPORT)        (QUEUED_FOR_SYNC)
        |                      |                      |
   Zwykłe wprowadzanie   Eksport + walidacja    Wysyłka po połączeniu
   danych w              + dodanie do kolejki   z automatycznym
   PyArchInit                                   ponawianiem
```

---

## Otwieranie panelu

Panel StratiGraph Sync jest domyślnie ukryty i można go włączyć przyciskiem na pasku narzędzi.

### Z paska narzędzi

1. Znajdź przycisk **StratiGraph Sync** na pasku narzędzi PyArchInit -- ma zieloną ikonę ze strzałkami synchronizacji i literą „S”
2. Kliknij przycisk, aby **pokazać** panel (to przycisk przełączający)
3. Kliknij ponownie, aby **ukryć** panel

Panel pojawia się jako **dokowany widżet po lewej stronie** interfejsu QGIS. Możesz go przeciągać i przestawiać jak każdy inny panel QGIS.

<!-- IMAGE: Pulsante nella barra degli strumenti per StratiGraph Sync -->
> **Rys. 1**: Przycisk StratiGraph Sync na pasku narzędzi (zielona ikona ze strzałkami synchronizacji i „S”)

<!-- IMAGE: Pannello agganciato sul lato sinistro di QGIS -->
> **Rys. 2**: Panel StratiGraph Sync zadokowany po lewej stronie okna QGIS

---

## Poznaj interfejs

> **Od wersji 5.18.1 panel pokazuje tylko „Wyślij stanowisko do pokoju…” i dziennik.** Stan, połączenie, kolejka, „Eksportuj pakiet”, „Synchronizuj teraz” i „Kolejka…” są ukryte: należą do synchronizacji pakietami (bundle) z Fazy 2, a węzeł StratiGraph wymienia **pokoje i operacje**, a nie pakiety. Kolejne sekcje, aż do „Wysyłanie stanowiska do pokoju StratiGraph”, opisują ten mechanizm: wrócą albo zostaną usunięte, gdy zapadnie decyzja w sprawie synchronizacji między węzłami.

Panel StratiGraph Sync jest podzielony na kilka sekcji, od góry do dołu.

### Wskaźnik stanu

**Wskaźnik stanu** w górnej części panelu pokazuje bieżący stan synchronizacji danych. Możliwe stany to:

| Stan | Ikona | Opis |
|-------|-------|-------------|
| **OFFLINE_EDITING** | Ołówek | Pracujesz lokalnie, normalnie edytując dane |
| **LOCAL_EXPORT** | Paczka | Z danych lokalnych eksportowany jest pakiet |
| **LOCAL_VALIDATION** | Ptaszek | Wyeksportowany pakiet jest walidowany |
| **QUEUED_FOR_SYNC** | Zegar | Pakiet przeszedł walidację i czeka na wysłanie |
| **SYNC_SUCCESS** | Zielone kółko | Ostatnia synchronizacja zakończyła się powodzeniem |
| **SYNC_FAILED** | Czerwone kółko | Ostatnia próba synchronizacji nie powiodła się |

### Wskaźnik połączenia

Pod wskaźnikiem stanu **wskaźnik połączenia** pokazuje, czy system może połączyć się z serwerem StratiGraph:

| Stan | Znaczenie |
|-------|-------------|
| **Online** | Punkt końcowy health check jest osiągalny; automatyczna synchronizacja jest aktywna |
| **Offline** | Punkt końcowy health check jest nieosiągalny; pakiety trafią do kolejki |

System automatycznie sprawdza łączność co **30 sekund** (wartość konfigurowalna).

### Licznik kolejki

**Licznik kolejki** wyświetla dwie liczby:

- **Pakiety oczekujące**: liczba pakietów czekających na wysłanie
- **Pakiety nieudane**: liczba pakietów, których wysłanie się nie powiodło (zostaną automatycznie ponowione)

### Ostatnia synchronizacja

Pokazuje **znacznik czasu** i **wynik** (powodzenie lub niepowodzenie) ostatniej próby synchronizacji.

### Przyciski akcji

| Przycisk | Działanie |
|----------|--------|
| **Eksportuj pakiet** | Tworzy pakiet z danych lokalnych, waliduje go i dodaje do kolejki synchronizacji |
| **Synchronizuj teraz** | Wymusza natychmiastową próbę synchronizacji (dostępne tylko online) |
| **Kolejka...** | Otwiera okno zarządzania kolejką ze wszystkimi elementami |
| **Wyślij stanowisko do pokoju...** | Loguje się do węzła StratiGraph i przenosi stanowisko do pokoju (patrz niżej) |

### Dziennik aktywności

W dolnej części panelu przewijany **dziennik aktywności** pokazuje wpisy ze znacznikami czasu dotyczące ostatnich działań, w tym zmian stanu, eksportów, walidacji i prób synchronizacji.

<!-- IMAGE: Pannello completo con tutte le sezioni annotate -->
> **Rys. 3**: Kompletny panel StratiGraph Sync z opisanymi wszystkimi sekcjami

---

## Eksport pakietów

Eksport pakietu pakuje lokalne dane archeologiczne do ustrukturyzowanego formatu gotowego do wysłania do grafu wiedzy StratiGraph.

### Procedura krok po kroku

1. Upewnij się, że cała bieżąca praca w PyArchInit jest zapisana
2. Otwórz panel StratiGraph Sync (jeśli nie jest jeszcze widoczny)
3. Kliknij przycisk **Eksportuj pakiet**
4. System automatycznie wykonuje trzy operacje:
   - **Eksport**: dane lokalne są pakowane do pliku pakietu
   - **Walidacja**: pakiet jest sprawdzany pod kątem kompletności i integralności danych
   - **Dodanie do kolejki**: zwalidowany pakiet jest dodawany do kolejki synchronizacji
5. Obserwuj, jak **wskaźnik stanu** przechodzi przez: `LOCAL_EXPORT` -> `LOCAL_VALIDATION` -> `QUEUED_FOR_SYNC`
6. **Dziennik aktywności** zapisuje każdy krok ze znacznikiem czasu

### Co zawiera pakiet

Pakiet zawiera wszystkie encje archeologiczne, które mają UUID (szczegóły dotyczące UUID znajdziesz w Samouczku 31). Każda encja jest identyfikowana przez swój `entity_uuid`, dzięki czemu ten sam rekord jest zawsze rozpoznawany na serwerze.

<!-- IMAGE: Pulsante Esporta pacchetto e transizione di stato -->
> **Rys. 4**: Kliknięcie „Eksportuj pakiet” i obserwowanie zmian stanu w panelu

---

## Synchronizacja

### Synchronizacja automatyczna

Gdy system wykryje, że jesteś **online** (health check się powiódł), automatycznie wysyła wszystkie oczekujące pakiety z kolejki. Nie musisz nic robić ręcznie.

Proces automatycznej synchronizacji:

1. Sprawdzenie łączności kończy się sukcesem (punkt końcowy health check odpowiada)
2. Wskaźnik połączenia zmienia się na **Online**
3. Oczekujące pakiety z kolejki są wysyłane jeden po drugim
4. Pakiety wysłane pomyślnie są oznaczane jako `SYNC_SUCCESS`
5. Znacznik czasu i wynik **ostatniej synchronizacji** zostają zaktualizowane

### Synchronizacja ręczna

Jeśli chcesz wymusić natychmiastową próbę synchronizacji:

1. Upewnij się, że wskaźnik połączenia pokazuje **Online**
2. Kliknij przycisk **Synchronizuj teraz**
3. System natychmiast próbuje wysłać wszystkie oczekujące pakiety

Przycisk **Synchronizuj teraz** działa tylko wtedy, gdy system jest online.

### Automatyczne ponawianie z wykładniczym odstępem (backoff)

Jeśli wysyłka się nie powiedzie, system się **nie** poddaje. Zamiast tego automatycznie ponawia próbę z rosnącymi opóźnieniami:

| Próba | Opóźnienie |
|-----------|---------|
| 1. ponowienie | 30 sekund |
| 2. ponowienie | 60 sekund |
| 3. ponowienie | 120 sekund |
| 4. ponowienie | 5 minut |
| 5. ponowienie | 15 minut |

Dzięki temu serwer nie jest przeciążany, gdy jest chwilowo niedostępny, a dane i tak ostatecznie zostaną dostarczone.

<!-- IMAGE: Pulsante Sincronizza ora e indicatore di connessione -->
> **Rys. 5**: Przycisk „Synchronizuj teraz” i wskaźnik stanu połączenia

---

## Zarządzanie kolejką

Przycisk **Kolejka...** otwiera szczegółowe okno dialogowe, w którym możesz przejrzeć wszystkie pakiety w kolejce synchronizacji.

### Kolumny okna kolejki

| Kolumna | Opis |
|---------|-------------|
| **ID** | Unikalny identyfikator elementu w kolejce |
| **Status** | Bieżący stan elementu (pending, syncing, success, failed) |
| **Attempts** | Liczba wykonanych prób wysłania |
| **Created** | Znacznik czasu dodania pakietu do kolejki |
| **Last Error** | Komunikat błędu z ostatniej nieudanej próby (pusty, jeśli nie było błędu) |
| **Bundle path** | Ścieżka do pliku pakietu w systemie plików |

### Jak czytać elementy kolejki

- Elementy **Pending** czekają na wysłanie
- Elementy **Success** zostały wysłane i potwierdzone przez serwer
- Elementy **Failed** zostaną automatycznie ponowione; szczegóły znajdziesz w kolumnie **Last Error**
- Licznik **Attempts** pomaga zrozumieć, ile razy system próbował wysłać dany pakiet

### Przechowywanie kolejki

Baza danych kolejki jest zapisana jako plik SQLite w:

```
$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite
```

Ten plik przetrwa między sesjami QGIS, więc oczekujące pakiety nie zginą, gdy zamkniesz QGIS.

<!-- IMAGE: Finestra di dialogo della coda con diversi elementi -->
> **Rys. 6**: Okno zarządzania kolejką z elementami pakietów

---

## Wysyłanie stanowiska do pokoju StratiGraph

Od wersji **5.14.0-alpha** przycisk **Wyślij stanowisko do pokoju...** przenosi stanowisko do *pokoju* węzła StratiGraph (StratiGraph Server). Graf stanowiska staje się zawartością pokoju, gdzie EMStudio, EM Tools i inne narzędzia projektu mogą go zobaczyć i nad nim pracować.

![Panel StratiGraph Sync](images/32_stratigraph_sync/06_sync_panel_send_button.png)

> **Rys. 7**: Panel StratiGraph Sync z przyciskiem **Wyślij stanowisko do pokoju...**

### Procedura krok po kroku

1. W panelu **StratiGraph Sync** naciśnij **Wyślij stanowisko do pokoju...**
2. **Węzeł**: adres węzła, na przykład `https://nodo.example.org/em`. Jest zapamiętywany między sesjami. **Sprawdź węzeł** sprawdza adres przed zalogowaniem: podaje wersję i rodzaj węzła (terenowy lub instytucjonalny), czy mówi tym samym językiem co ten pyArchInit (format em.json i model danych; jeśli nie, trzeba zaktualizować tego, kto jest w tyle), czy można się zalogować i jakie usługi oferuje (Katalog, obrazy…).
3. **Stanowisko**: wybierz stanowisko. **Id pokoju** i **Tytuł pokoju** wypełniają się na podstawie nazwy stanowiska i można je zmienić; id pokoju to jedno słowo, bez spacji.
4. Naciśnij **Zaloguj się...**: w przeglądarce otworzy się strona logowania węzła. Zaloguj się swoim kontem i wróć do QGIS: wiersz **Tożsamość** pokazuje Twoje imię i nazwisko oraz to, czy możesz tworzyć pokoje. Jeśli węzeł ma klienta Keycloak przeznaczonego dla pyArchInit, jego nazwę wpisz w ustawieniu QGIS `pyArchInit/stratigraph/client_id`; w przeciwnym razie używany jest klient wskazany przez węzeł.
5. Opcjonalnie: **Tylko plan** pokazuje, co zostałoby wysłane, nie zapisując niczego na węźle.
6. Naciśnij **Wyślij stanowisko**: dziennik podaje wyeksportowane węzły i krawędzie oraz wynik wysyłki.

![Okno Wyślij stanowisko do pokoju](images/32_stratigraph_sync/07_send_site_dialog.png)

> **Rys. 8**: Okno po zalogowaniu i wysłaniu przykładowego stanowiska do węzła deweloperskiego: 745 operacji zastosowanych, 0 odrzuconych, baza danych zachowana jako odniesienie

### Co jest wysyłane

- Graf całego stanowiska, jako jeden graf także wtedy, gdy stanowisko ma kilka sondaży: dzięki temu relacje między jednostkami z różnych sondaży podróżują razem z resztą.
- Pliki, do których odwołuje się graf, są przesyłane tylko raz. Ponowne wysłanie tego samego stanowiska niczego nie duplikuje.
- **Pliki baz danych nigdy nie są przesyłane** (sqlite, spatialite, gpkg): w pokoju zostaje tylko odwołanie. Dzięki temu pozostałe stanowiska z bazy danych zostają na Twoim komputerze.
- Hasło nie przechodzi przez pyArchInit: wpisujesz je tylko na stronie węzła. Token dostępu pozostaje w pamięci i znika po zamknięciu okna.

### Z wiersza poleceń

Ta sama wysyłka, bez QGIS (bez `--dry-run` naprawdę zapisuje; bez `--token` otwiera przeglądarkę do logowania):

```bash
python scripts/stratigraph_send_site.py --db ~/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite \
    --site "Scavo archeologico" --node https://nodo.example.org/em --room scavo-2026 --dry-run
```

### Praca z pokojem, który ma już dane

Gdy w pokoju pracują też inni (EMStudio, StratiField, EM Tools), po zalogowaniu:

1. **Porównaj z pokojem** porównuje stanowisko z pokojem w obu kierunkach, niczego nie zapisując: co nowego ma pokój dla pyArchInit (nowe jednostki, zmienione definicje, relacje) i co pyArchInit dodaje do pokoju.
2. **Wyślij zmiany** wysyła do pokoju pracę wykonaną tutaj: nowe jednostki i relacje, pola zmienione tutaj, relacje usunięte tutaj. To, co zmieniło się tylko w pokoju, nie jest ruszane; pole zmienione po obu stronach jest konfliktem i jest tylko pokazywane (patrz „Synchronizacja z pamięcią”).
3. **Pobierz z pokoju** przenosi pokój do kart pyArchInit (JS, definicje, periodyzacja, relacje), rozpoznając każdą kartę po jej identyfikatorze. Jeśli pobranie miałoby usunąć lokalne relacje, których pokój nie zna, okno je wymienia i prosi o potwierdzenie.

Za pomocą **Pobierz z pokoju** możesz też odtworzyć stanowisko w bazie danych, która go nie zawiera: jednostki wracają z numerem, typem, definicjami i periodyzacją. Jednostki ciągłości (CON) nie podróżują: pyArchInit generuje je ponownie przyciskiem **Generuj ciągłość**.

Pokój otrzymuje całą kartę JS, a nie tylko pola grafu: opis, interpretację, kolor, konsystencję, wysokości, wymiary, sondaż, pomieszczenie, ar, sektor, pola JSM. Karta odtworzona z pokoju jest identyczna z oryginałem; relacje różnią się tylko zapisem (z obszarem i stanowiskiem). Pokój wysłany wcześniejszą wersją pyArchInit ma tylko pola grafu: porównanie pokazuje wiele różniących się pól; wystarczy ponowne **Wyślij stanowisko**, aby go uzupełnić.

**Od wersji 5.34.0-alpha** pola karty trafiają do nowych pokojów jako węzły grafu, zgodnie z wymaganiami Extended Matrix; pokój wypełniony wcześniejszą wersją zachowuje swoją postać i nadal można z niego korzystać. Relacje wracają w języku stanowiska także do pustej bazy danych: wcześniej zmieniały się na włoskie. **Wszyscy pracujący w tym samym pokoju muszą używać tej samej wersji, 5.34.0-alpha lub nowszej**: w 5.33.5 nie widać na przykład notatki dokumentacyjnej takiej jak „Tabl. 77”. Do pustej bazy danych nie trafiają znaczniki dokumentacji wierszy DOC, Extractor i Combinar.

Wszystko to działa zarówno w SQLite, jak i w PostgreSQL. Do odtworzenia stanowiska wystarczy utworzona i pusta baza danych pyArchInit, otwarta w pyArchInit: **Pobierz z pokoju** ją wypełni (stanowisko, karty, periodyzacja, relacje, media). Relacje mają zawsze cztery elementy: typ, JS, obszar, stanowisko.

![Porównanie z pokojem](images/32_stratigraph_sync/08_compare_with_room.png)

> **Rys. 9**: Porównanie z pokojem, w którym pracowano również w EMStudio: nowa JS i poprawiona definicja w pokoju, nowa JS z pyArchInit do wysłania

### Zdjęcia i media w pokoju

Zdjęcia, filmy, modele 3D i dokumenty powiązane z kartami JS podróżują razem ze stanowiskiem, w obu kierunkach. Ortofotomapy i inne rastry zostają poza tym: to warstwy QGIS, a nie media pyArchInit.

- **Wyślij stanowisko** i **Wyślij zmiany** przesyłają każdy plik do magazynu pokoju tylko raz: plik, który pokój już ma (ta sama zawartość), nie jest wysyłany ponownie. Jeśli oryginału nie ma już na dysku, używana jest kopia z folderu Resize.
- **Pobierz z pokoju** pobiera nowe media do folderu `stratigraph_media/<stanza>` w katalogu domowym pyArchInit, tworzy miniaturę i kopię tak jak przy wczytywaniu pliku z karty i łączy je z ich JS, wraz z opisem i tagami. Medium, które baza danych już ma (rozpoznane po identyfikatorze), nie jest pobierane ponownie: sprawdzane jest tylko powiązanie.
- Media zabytków, ceramiki, grobów i struktur na razie pozostają lokalne: okno je zlicza.

![Nowe zdjęcie wysłane do pokoju](images/32_stratigraph_sync/09_room_media.png)

> **Rys. 10**: Zdjęcie dodane do JS 3 po wysłaniu stanowiska: porównanie je znajduje, a Wyślij zmiany przesyła plik i jego powiązanie

### Pochodzenie mediów: autor, licencja, data

Każdy plik trafia do pokoju ze swoją kartą pochodzenia (profil `em-bucket-dtc/1`): kto go wykonał, na jakiej licencji, kiedy. Nie wypełniasz jej dla każdego medium osobno: ustawiasz ją raz dla stanowiska, a przeciąganie i upuszczanie działa jak zawsze.

1. W **karcie stanowiska** (lub w oknie pokoju) naciśnij **Pochodzenie mediów…** i podaj **domyślnego fotografa** (z ORCID, jeśli jest) oraz **licencję** stanowiska, na przykład `CC-BY-4.0`. **Zastosuj teraz do mediów bez wartości** od razu zapisuje je w mediach, które ich nie mają.
2. Przy wysyłce każde medium bez własnych wartości przejmuje wartości stanowiska. **Autor** i **data** zapisane przez aparat (EXIF) mają pierwszeństwo; jeśli zdjęcie nie ma daty, używana jest data karty JS, a karta pochodzenia to deklaruje. Użyte wartości są zapisywane w medium, więc licencja zmieniona później nie zmienia licencji plików już zdeponowanych.
3. Wyjątki (zdjęcie kolegi, obrazy archiwalne) poprawiasz w **Media Managerze**: zaznacz miniatury, prawy przycisk myszy, **Pochodzenie mediów…**. Zapisywane są tylko wypełnione pola. Dla pobranego obrazu podaj URL lub DOI: zostanie zadeklarowany jako „download”.
4. Plany wykopaliskowe wychodzą jako rysunki wykopaliskowe, z licencją stanowiska i datą planu (lub karty JS).

Jeśli stanowisko nie ma licencji, **Wyślij stanowisko** mówi o tym przed rozpoczęciem: bez licencji węzeł nie przyjmuje karty pochodzenia, a te pliki docierają bez pochodzenia. **Pobierz z pokoju** odczytuje z węzła autora, licencję i datę nowych mediów i zapisuje je w bazie danych. Na węźle z s3dgraphy 1.6.0.dev195 lub nowszym autor bez ORCID jest rejestrowany z imienia i nazwiska; na starszym węźle zostaje jako nazwisko w notatce partii.

**Popraw pochodzenie na węźle** (okno pokoju, po zalogowaniu): to, co węzeł już otrzymał, nie zmienia się, jeśli ponownie wyślesz ten sam plik. Jeśli w bazie danych zmienisz licencję lub autora już zdeponowanego medium albo dodasz ORCID, ten przycisk porównuje bazę danych z węzłem, pokazuje dla każdego medium, co by się zmieniło, i jeśli potwierdzisz, wysyła akt atrybucji podpisany przez Ciebie z dzisiejszą datą. Poprawiane są tylko wypełnione pola: puste pole niczego nie usuwa na węźle. Na węźle starszym niż dev195 autora bez ORCID nie da się poprawić, a okno o tym informuje.

### Synchronizacja z pamięcią

Po pierwszym **Pobierz z pokoju** (lub pierwszym **Wyślij stanowisko**) pyArchInit zapamiętuje pokój w stanie z tamtej chwili: to wspólna *baza*, zapisana w folderze `stratigraph_rooms` w katalogu domowym pyArchInit, osobna dla każdej bazy danych, stanowiska i pokoju. Od tej pory:

- porównanie odczytuje z pokoju **tylko nowości**, które pojawiły się po ostatniej synchronizacji, a nie cały dokument;
- każda różnica ma autora: **zmienione tutaj** (wysyłasz), **zmienione w pokoju** (przynosi to pobranie), **zmienione po obu stronach** (konflikt, pokazany z obiema wartościami), **usunięte w pokoju** (pobranie usuwa to również tutaj), **usunięte tutaj** (wysyłasz);
- **Pobierz z pokoju** nigdy po cichu nie nadpisuje pracy, która nie została jeszcze wysłana: jeśli są zmiany lokalne, konflikty, relacje usunięte tutaj, okno je wymienia i radzi najpierw je wysłać. W potwierdzonym konflikcie wygrywa wartość z pokoju.
- **pola obliczane** przez pyArchInit (porządek stratygraficzny, kod okresu, datowanie) nigdy nie są zmianami ani konfliktami: po zakończeniu pobierania pyArchInit sam je przelicza, tak jak przyciski karty JS;
- **relacje są zbiorem**: te dodane tutaj i jeszcze niewysłane zostają także po pobraniu, razem z tymi, które inni dodali w pokoju;
- jeśli potwierdzisz pobranie, które zastępuje wartości lokalne, te wartości **nie giną**: **Przywróć zastąpione wartości** przywraca je i znów stają się zmianami do wysłania.

Jednostki, których pobranie celowo nie przenosi (wygenerowane ciągłości CON i ich media), zostają w pokoju i nie liczą się jako usunięcia. Działa to tak samo w SQLite i PostgreSQL.

![Porównanie trójstronne](images/32_stratigraph_sync/10_three_way_compare.png)

> **Rys. 11**: Porównanie po synchronizacji: pole zmienione tutaj do wysłania, pole zmienione w pokoju do pobrania, konflikt w tym samym polu


### Co się zmieniło w pokoju

Przycisk **Co się zmieniło w pokoju** (okno pokoju, po zalogowaniu) pokazuje zmiany, które pojawiły się w pokoju **po Twoim ostatnim „Wyślij stanowisko” lub „Pobierz z pokoju”**, zapisane tak jak w karcie:

- u góry: ile **zmian**, w ilu **jednostkach**, od ilu **osób**, i kto pisał (Ty albo imię i nazwisko kolegi, jeśli węzeł je zna, w przeciwnym razie jego ORCID) wraz z godziną ostatniej zmiany;
- **karta dla każdej jednostki** (JS 2 · obszar 1): dla każdego pola nazwa z karty JS, **poprzednia wartość przekreślona → nowa wartość pogrubiona**, kto i kiedy; relacje jako pozycje karty („＋ JS 6 przykrywa JS 8”); dodane zdjęcia; nowe jednostki;
- dla każdej zmiany kolorowy stan: **Do pobrania** (tutaj jest jeszcze poprzednia wartość), **Już w Twojej bazie danych**, **Zmienione także przez Ciebie** (tutaj jest trzecia wartość, pokazana poniżej: „u Ciebie teraz: …”).

Okno tylko odczytuje: niczego nie zapisuje ani tutaj, ani na węźle. Aby przenieść zmiany do bazy danych: **Porównaj z pokojem**, a potem **Pobierz z pokoju**. Techniczne zmiany grafu (miejsca, akty, plany, powiązania) są zliczone na dole, ale nie wymienione. Jeśli węzeł nie przechowuje już operacji od tamtej chwili, okno o tym informuje: wtedy obowiązuje pełne porównanie.

![Co się zmieniło w pokoju](images/32_stratigraph_sync/11_room_changes.png)

> **Rys. 12**: Okno „Co się zmieniło w pokoju”: trzy jednostki, konflikt dotyczący koloru, dodana relacja

### Wynik wysyłki, rekord po rekordzie

Po **Wyślij stanowisko** lub **Wyślij zmiany** dziennik podaje, ile operacji przyjął pokój. Jeśli coś poszło inaczej niż oczekiwano, osobno otwiera się tabela **Wynik wysyłki, rekord po rekordzie**: każdy wiersz podaje rekord (JS 12), co (pole, relacja, nowy rekord), wynik i powód. Na przykład: *pokój ma nowszą wartość*, *rekordu nie ma już w pokoju*, *nieprawidłowy język*, *twój profil nie może tego zapisać w pokoju*. Pokazuje też pola, w których **twoja wartość zastąpiła wartość współpracownika**, z informacją kto, kiedy i jaka wartość zniknęła. Operacje, które pokój już miał, są tylko liczone. **Kopiuj tabelę** umieszcza ją w schowku, do wklejenia w arkusz lub wiadomość.

To, czego pokój nie przyjął, pozostaje lokalną zmianą: pojawi się ponownie przy następnym **Porównaj z pokojem**.

### Bez sieci lub po wygaśnięciu dostępu

Praca jest zawsze w bazie danych; pokój to tylko miejsce docelowe. Jeśli węzeł nie odpowiada (brak sieci, węzeł wyłączony), okno o tym informuje, zachowuje dostęp i oznacza pokój jako **oczekujący**: można dalej rejestrować. Jeśli węzeł nie przyjmuje już dostępu, okno kończy sesję i prosi o ponowne zalogowanie. W obu przypadkach nic nie przepada i niczego nie trzeba powtarzać: gdy sieć wróci, **Porównaj z pokojem** znajdzie zmiany do wysłania.

Panel StratiGraph wymienia pod swoim przyciskiem oczekujące pokoje, a gdy połączenie wraca, zapisuje to w dzienniku aktywności. Oznaczenie znika przy pierwszej udanej wymianie z pokojem.

### Wyszukiwanie w Katalogu węzła

**Katalog** to lista badań opublikowanych w węźle StratiGraph. W oknie pokoju **Szukaj w Katalogu…** otwiera okno, które od razu szuka nazwy stanowiska; można zmienić tekst (tytuły, autorzy i miejsca), licencję, rodzaj (stanowisko lub krajobraz) i widok (lista albo **według cyfrowego bliźniaka**: kampania obok kampanii na tym samym zabytku). Dla każdego badania tabela pokazuje kod, tytuł, miejsce, daty, autorów z ORCID, licencję i **kto je widzi**.

- **Czytaj w przeglądarce** otwiera badanie jako opowieść na stronie Katalogu.
- **Pobierz em.json…** zapisuje badanie, plik, który otwierają EMStudio, EM Tools i pyArchInit.
- **Importuj do pyArchInit…** pobiera je i otwiera import em.json w pyArchInit z tym plikiem i zaproponowaną nazwą stanowiska: **Anteprima** (podgląd), potem **Applica** (zastosuj). Zdjęcia i modele 3D zostają w węźle.

**Cyfrowe bliźniaki** pyta rejestr Katalogu: czy istnieje już cyfrowy bliźniak tego, co wykopujesz? Rejestr podpowiada, nigdy nie zmusza, i mówi, które rejestry zapytał. Po zalogowaniu okno pokoju pyta samo i, jeśli Katalog zna bliźniaka podobnego do stanowiska, zapisuje to w dzienniku.

Kto widzi co, decyduje Katalog. Bez logowania widać tylko badania publiczne; po **Zaloguj się** w oknie pokoju widać też karty badań z ograniczonym dostępem, ale treść badania niepublicznego otwiera się tylko osobom z rolą w jego pokoju. Okno mówi, który z dwóch przypadków zachodzi.

### Geometrie: stanowisko, sondaże, obszary i wkopy

Razem ze stanowiskiem podróżują też rysunki z warstw GIS pyArchInit, jako obrysy w ich własnym układzie odniesienia: poligon **stanowiska** (`pyarchinit_siti_polygonal`), **sondaże** (`pyarchinit_sondaggi`), **obszary i sektory** (`pyarchinit_ripartizioni_spaziali`) oraz **wkopy**, czyli JS negatywowe (`pyunitastratigrafiche`). Wychodzą zarówno z SQLite, jak i z PostGIS.

**Pobierz z pokoju** zapisuje je z powrotem w warstwach, w SpatiaLite lub PostGIS, w układzie odniesienia warstwy: brakujący element jest dodawany, identyczny nie jest ruszany, a element **narysowany tutaj inaczej pozostaje bez zmian** i jest zgłaszany: pobranie nigdy nie nadpisuje lokalnego rysunku.

Ortofotomapy i rastry zostają w QGIS.

### Plany wykopaliskowe: poligony JS pozytywowych

Poligony JS pozytywowych nie są geometrią jednostki (dla Extended Matrix jest nią model 3D), lecz jej **dokumentacją**: podróżują jako **plany wykopaliskowe**, w formie uzgodnionej z zespołem s3dgraphy.

- Stanowisko ma **jeden dokument**, „Plany wykopaliskowe · *stanowisko*”, który pozostaje otwarty, dopóki trwają wykopaliska.
- Każdy **plan** to zbiór poligonów narysowanych dla jednej JS w danym dniu, w warstwie JS lub w warstwie JSM. W pokoju jest to model reprezentacji dokumentu (RMDoc), powiązany ze swoją JS.
- Geometria to **plik GeoJSON** z własnym układem odniesienia, jeden na plan, przesyłany do archiwum pokoju tak jak zdjęcia. Graf zawiera tylko węzeł, jego powiązania i adres pliku.

**Wyślij stanowisko** wysyła plany razem z kartami. **Pobierz z pokoju** pobiera te, których tutaj brakuje, i zapisuje je w warstwach `pyunitastratigrafiche` i `pyunitastratigrafiche_usm`, z ich kolumnami (typ, rysownik, data…). Plan, który tutaj już istnieje, identyczny lub inny, nigdy nie jest ruszany: ten inny jest zgłaszany w dzienniku. Poligon narysowany dla JS, której nie ma w kartach, zostaje pominięty, a dziennik o tym informuje.

Plany są dokumentacją, a nie kartami: nie pojawiają się wśród zmian do wysłania. Nowy plan narysowany tutaj trafia do pokoju przy kolejnym **Wyślij stanowisko**.

### Częste problemy

| Komunikat | Co zrobić |
|-----------|-----------|
| `401` lub wygasłe logowanie | Sesja odnawia się sama podczas pracy; jeśli wygasła całkowicie (wiele godzin bez używania), naciśnij ponownie **Zaloguj się...** |
| ⚠ „Numer … należy do kilku jednostek” | W tym samym obszarze dwie jednostki mają ten sam numer i różny typ: relacje wskazują jednostkę tylko numerem, obszarem i stanowiskiem, więc w pokoju trafiają do obu. Przed wysłaniem zmień numer jednej z nich |
| `403` / *may create rooms: False* | Konto nie ma roli w pokoju lub nie może tworzyć pokoi: zwróć się do administratora węzła |
| `CERTIFICATE_VERIFY_FAILED` | Węzeł używa lokalnego certyfikatu (węzeł deweloperski lub terenowy): zainstaluj jego CA na komputerze albo w wierszu poleceń użyj `--ca-file` |
| `409 ... already declared` | Pokój istnieje i należy do innego użytkownika: wybierz inne id |

---

## Konfiguracja

### URL health check

System używa adresu URL health check, aby ustalić, czy jest połączenie z serwerem StratiGraph. Możesz go skonfigurować w ustawieniach QGIS:

| Ustawienie | Klucz | Domyślnie |
|-------------|--------|-------------|
| URL health check | `pyArchInit/stratigraph/health_check_url` | `http://localhost:8080/health` |

Aby zmienić URL health check:

1. Otwórz **QGIS** -> **Ustawienia** -> **Opcje** (lub użyj konsoli Pythona QGIS)
2. Przejdź do ustawień PyArchInit albo ustaw wartość tak:

```python
from qgis.core import QgsSettings
s = QgsSettings()
s.setValue("pyArchInit/stratigraph/health_check_url", "https://il-tuo-server.esempio.com/health")
```

### Interwał sprawdzania

Domyślny interwał sprawdzania łączności wynosi **30 sekund**. Ten parametr również można skonfigurować przez QgsSettings.

---

## Rozwiązywanie problemów

### Panel się nie pojawia

- Upewnij się, że używasz PyArchInit w wersji **5.0.2-alpha** lub nowszej
- Sprawdź, czy przycisk StratiGraph Sync jest widoczny na pasku narzędzi
- Spróbuj wyłączyć i ponownie włączyć przycisk
- Sprawdź w QGIS **Widok** -> **Panele**, czy dokowany widżet jest na liście

### Wskaźnik połączenia zawsze pokazuje „Offline”

- Sprawdź, czy serwer StratiGraph działa i jest osiągalny
- Sprawdź URL health check w ustawieniach (domyślnie: `http://localhost:8080/health`)
- Przetestuj URL ręcznie w przeglądarce lub za pomocą `curl`:

```bash
curl http://localhost:8080/health
```

- Jeśli serwer znajduje się na innym komputerze, upewnij się, że żadne reguły zapory sieciowej nie blokują połączenia

### Eksport pakietu kończy się błędem

- Upewnij się, że baza danych jest połączona i dostępna
- Sprawdź, czy rekordy mają prawidłowe UUID (Samouczek 31)
- Przejrzyj dziennik aktywności w poszukiwaniu konkretnych komunikatów błędów
- Upewnij się, że na dysku jest wystarczająco dużo miejsca na plik pakietu

### Synchronizacja wielokrotnie się nie udaje

- Sprawdź szczegóły w kolumnie **Last Error** w oknie kolejki
- Częste przyczyny:
  - Serwer jest chwilowo niedostępny (system automatycznie ponowi próbę)
  - Problemy z łącznością sieciową
  - Serwer odrzucił pakiet (sprawdź logi serwera)
- Jeśli pakiet stale kończy się błędem po wielu próbach, rozważ jego ponowny eksport

### Problemy z bazą danych kolejki

- Baza danych kolejki znajduje się w `$PYARCHINIT_HOME/stratigraph_sync_queue.sqlite`
- Jeśli jest uszkodzona, możesz ją bezpiecznie usunąć -- oczekujące pakiety zostaną utracone, ale można je ponownie wyeksportować
- Zrób kopię zapasową tego pliku, jeśli musisz zachować stan kolejki

---

## Najczęściej zadawane pytania

### Czy potrzebuję internetu, aby używać PyArchInit?

**Nie.** PyArchInit działa w pełni offline. Panel StratiGraph Sync obsługuje tylko synchronizację z serwerem StratiGraph. Możesz pracować całkowicie offline i eksportować/synchronizować, gdy będziesz gotowy.

### Co się stanie, jeśli zamknę QGIS z oczekującymi pakietami?

Oczekujące pakiety są zapisane w bazie danych kolejki i będą dostępne po ponownym uruchomieniu QGIS. System automatycznie wznowi synchronizację po przywróceniu łączności.

### Czy mogę wyeksportować wiele pakietów?

Tak. Za każdym kliknięciem „Eksportuj pakiet” tworzony jest nowy pakiet i dodawany do kolejki. W kolejce może czekać wiele pakietów, które zostaną wysłane po kolei.

### Skąd mam wiedzieć, czy moje dane zostały zsynchronizowane?

Sprawdź wskaźnik **ostatniej synchronizacji** w panelu, aby zobaczyć najnowszy wynik. Możesz też otworzyć okno **Kolejka...**, aby zobaczyć stan każdego pakietu.

### Czy StratiGraph Sync działa zarówno z PostgreSQL, jak i z SQLite?

Tak. System synchronizacji działa z oboma backendami baz danych obsługiwanymi przez PyArchInit. Pakiety są eksportowane w formacie niezależnym od bazy danych.

### Jaki jest związek między UUID a synchronizacją?

UUID (Samouczek 31) zapewniają stabilne identyfikatory, które umożliwiają synchronizację. Każda encja w pakiecie jest identyfikowana przez swój UUID, co pozwala serwerowi prawidłowo dopasować, utworzyć lub zaktualizować rekordy.

---

*Dokumentacja PyArchInit - StratiGraph Sync*
*Wersja: 5.0.2-alpha*
*Ostatnia aktualizacja: luty 2026*

---

## Animacja interaktywna

Poznaj interaktywną animację, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/stratigraph_sync_animation.html)
