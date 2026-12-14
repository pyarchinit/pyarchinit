# Samouczek 14: GIS i kartografia

## Wprowadzenie

PyArchInit jest głęboko zintegrowany z **QGIS** i wykorzystuje wszystkie jego funkcje GIS do przestrzennego zarządzania danymi archeologicznymi. Ten samouczek omawia integrację kartograficzną, predefiniowane warstwy i funkcje zaawansowane, takie jak **automatyczna segmentacja SAM**.

### Główne funkcje GIS

- Wyświetlanie JS na mapie
- Predefiniowane warstwy wektorowe
- Własna stylizacja QML
- Rzędne i pomiary GIS
- Automatyczna segmentacja (SAM)
- Eksport kartograficzny

## Predefiniowane warstwy PyArchInit

### Główne warstwy wektorowe

| Warstwa | Geometria | Opis |
|-------|-----------|-------------|
| `pyunitastratigrafiche` | MultiPolygon | JS warstw (depozytów) |
| `pyunitastratigrafiche_usm` | MultiPolygon | JS murów |
| `pyarchinit_quote` | Point | Punkty wysokościowe (rzędne) |
| `pyarchinit_siti` | Point | Lokalizacja stanowisk |
| `pyarchinit_ripartizioni_spaziali` | Polygon | Obszary wykopu |
| `pyarchinit_strutture_ipotesi` | Polygon | Struktury hipotetyczne |
| `pyarchinit_documentazione` | Point | Odniesienia do dokumentacji |

### Atrybuty warstwy JS

| Pole | Typ | Opis |
|-------|------|-------------|
| `gid` | Integer | Unikalny identyfikator |
| `scavo_s` | Text | Nazwa stanowiska |
| `area_s` | Text | Numer obszaru |
| `us_s` | Text | Numer JS |
| `stratigraph_index_us` | Integer | Indeks stratygraficzny |
| `tipo_us_s` | Text | Typ JS |
| `rilievo_originale` | Text | Rysunek źródłowy |
| `disegnatore` | Text | Autor rysunku |
| `data` | Date | Data rysunku |

## Wyświetlanie JS na mapie

### Z zakładki „Map” w Karcie JS

1. Otwórz Kartę JS
2. Wybierz zakładkę **Map**
3. Dostępne funkcje:

| Przycisk | Funkcja |
|----------|----------|
| View US | Wyświetla bieżącą JS na mapie |
| View All | Wyświetla wszystkie JS obszaru |
| New Record | Tworzy nową geometrię |
| Pan to | Centruje mapę na JS |

### Wyświetlanie z wyszukiwania

1. Wykonaj wyszukiwanie JS
2. Przycisk **„View Record”** → wyświetla pojedynczy rekord
3. Przycisk **„View All”** → wyświetla wszystkie wyniki

### Wybór stylu (JS i JSM)

Od wersji **5.13.112-alpha** opisane poniżej okno **Wybór stylu** pojawia się **tylko wtedy, gdy dla widoku nie zapisano żadnego stylu domyślnego**: gdy istnieje styl domyślny (dla stanowiska lub dla wszystkich stanowisk), karta wczytuje widok, stosuje go i o nic nie pyta. Style domyślne tworzy się w oknie **Style widoków** (sekcja «Style widoków», niżej).

Gdy JS lub JSM z wyników wyszukiwania są wczytywane na mapę, pojawia się okno **Wybór stylu** („Jak chcesz zarządzać stylem warstwy?”):

| Przycisk | Efekt |
|----------|---------|
| **Zapisz nowy styl** | Tworzy styl na podstawie wybranego pola i zapisuje go w bazie danych pod nazwą |
| **Wczytaj istniejący styl** | Używa jako wzorca gotowego stylu wybranego z listy (zobacz niżej) i tworzy styl na podstawie wybranego pola bez zapisywania go w bazie danych |
| **Użyj stylu tymczasowego** | Tworzy styl na podstawie wybranego pola bez zapisywania go w bazie danych |
| **Symbol pojedynczy (tylko obrys)** | Rysuje tylko obrys geometrii, bez wypełnienia |

Od wersji 5.13.19-alpha **Wczytaj istniejący styl** otwiera okno **Istniejący styl** („Wybierz styl, który posłuży za wzorzec:”) z listą dostępnych stylów: style zapisane w bazie danych (*Baza danych: nazwa*), style QML dostarczane z pyArchInit (`us_*.qml`, wymienione jako *pyArchInit: …*) oraz **Inny plik QML…**, który pozwala wybrać dowolny plik `.qml`. Wybrany styl zostaje wczytany na warstwę (przezroczystość i tryb mieszania przychodzą razem z nim; etykiety nie: na widokach poligonów JS i JSM są to od wersji 5.13.110-alpha etykiety z akapitu **Etykiety** poniżej, czyli numer jednostki w kółku, niezależnie od tego, co mówi styl wzorcowy) i służy jako **wzorzec**: po wybraniu pola kategoryzacji wartości, które styl już ma, zachowują jego kolor i symbol, a pozostałe otrzymują kopię jego symbolu z własnym kolorem. Jeśli anulujesz wybór, działa to jak **Użyj stylu tymczasowego**. Wcześniej szukał tylko wśród stylów w bazie danych, a gdy żadnego nie znalazł, przechodził od razu do okna kategoryzacji.

Przy **Zapisz nowy styl**, **Wczytaj istniejący styl** i **Użyj stylu tymczasowego** wybierasz następnie pole kategoryzacji (okno **Wybór pola do kategoryzacji**): **Definicja stratygraficzna**, **Typ JS**, **Definicja interpretacyjna** lub **Okres/Faza (cont_per)** (od wersji 5.13.19-alpha), a od wersji 5.13.116-alpha także **Numer JS** (jedna kategoria na jednostkę, w legendzie «US 12»), jedna pozycja na jednostkę niezależnie od typu JS; każda wartość pola otrzymuje własny kolor, który od wersji 5.13.19-alpha pozostaje taki sam przy każdym wczytaniu warstwy. Przy **Okres/Faza (cont_per)** pozycja legendy każdego kodu pokazuje też datowanie okresu/fazy pobrane z periodyzacji. Pojawiają się tylko pola obecne w warstwie.

**Kolejność rysowania.** Od wersji 5.13.19-alpha jednostki są rysowane w kolejności używanej przez Time Manager, tak jak w macierzy: najpierw jednostki bez okresu, potem według chronologii okresu (z periodyzacji okresu/fazy początkowej JS albo z `cont_per`), potem według `order_layer` (0 = najstarsza), dzięki czemu najmłodsze jednostki są na wierzchu; w obrębie tej samej jednostki (od wersji 5.13.117-alpha) rysunki z indeksem stratygraficznym 2, czyli warstwa, oraz rysunki bez indeksu są pod spodem, a te z indeksem 1, czyli obiekt, na wierzchu. Dotyczy to wszystkich opcji stylu, także **Symbol pojedynczy (tylko obrys)**. Gdy warstwy są wczytywane okres po okresie, o styl pyta się tylko raz i stosuje go do wszystkich okresów. Od wersji 5.13.114-alpha także **legenda** warstwy w panelu warstw QGIS jest uporządkowana jak macierz, od najmłodszej do najstarszej — dla kategorii według okresu rok początkowy z periodyzacji, potem `order_layer`, malejąco; pozycje bez `order_layer` na końcu — a przy równości obiekt (indeks 1) nad warstwą (indeks 2); dzięki temu, odznaczając pozycje od góry, odsłaniasz to, co leży pod spodem.

**Etykiety.** Od wersji 5.13.110-alpha, przy wybranym stylu, widok JS (i JSM) otrzymuje też **etykiety**: numer jednostki **pogrubiony, wewnątrz białego koła z ciemnoczerwonym obrysem**, **jedną na jednostkę**, na jej największym rysunku, jeśli jest widoczny (nie w całości przykryty przez rysunek wyższego poziomu), według tej samej receptury co plansze atlasu Time Managera (samouczek 25). Gdy dwa numery by się nakładały, jeden zostaje przesunięty, a linia odnośnika łączy go z jego rysunkiem. Dotyczy to JS i JSM, z SQLite i z PostgreSQL, oraz wszystkich opcji stylu, także **Symbol pojedynczy (tylko obrys)**; jeśli styl wczytany przez **Wczytaj istniejący styl** miał już etykiety, numer w kółku zajmuje ich miejsce. Warstwy punktowe nie otrzymują numeru w kółku. Od wersji 5.13.111-alpha jednak **widok rzędnych** (punkty wysokościowe, «Quote view»), zaraz po wczytaniu z karty JS, ma **etykietę z wartością rzędnej** (dwa miejsca po przecinku, na przykład «12,35»), umieszczoną **nad poziomą linią symbolu**, według tej samej receptury co plansze atlasu Time Managera. Dotyczy to wszystkich poleceń, które go wczytują, z SQLite i z PostgreSQL, i nie zależy od wybranego stylu; warstwy, które nie są punktowe albo nie mają pola rzędnej, nie otrzymują tej etykiety. Od wersji 5.13.112-alpha numer w kółku i rzędna są **ustawieniami początkowymi** etykiet: w zakładce **Etykiety** okna **Style widoków** (sekcja o tej samej nazwie, niżej) możesz je zmienić i zapisać jako styl domyślny, który przy wczytywaniu zajmie ich miejsce. pyArchInit nigdy nie zapisuje etykiet w hektarach: jeśli je widzisz («0,00 ha»), pochodzą z innej warstwy projektu lub z adnotacji, a od wersji 5.13.116-alpha przy wczytywaniu widoku pasek komunikatów QGIS podaje, która warstwa je ma i z jakim wyrażeniem, dzięki czemu wyłączysz je we właściwościach tej warstwy. Jeśli warstwy nazywają się «pyarchinit_us_view», pochodzą z zakładki **Map preview** karty JS i są zarejestrowane w projekcie poza panelem warstw (do wersji 5.13.116-alpha pozostawały tam po każdym otwarciu): od wersji 5.13.117-alpha pyArchInit sam je usuwa przy następnym otwarciu Map preview.

Od wersji 5.13.18-alpha wybrany styl (i pole kategoryzacji) jest respektowany także w bazach danych SQLite, zarówno dla JS, jak i dla JSM; wcześniej mapa zawsze pokazywała jeden kolor na każdą JS.

## Style widoków

Od wersji **5.13.112-alpha** jedno okno, **Style widoków**, służy do komponowania stylu — **symbolizacji i etykiet** — każdego widoku pyArchInit: widoków JS i JSM, rzędnych, dokumentacji, struktur i grobów, UT, stanowisk, zabytków, przekrojów. Styl widać od razu na **podglądzie** z danymi stanowiska, zapisuje się go pod nazwą w bazie danych i można go ustawić jako **domyślny** dla jednego stanowiska lub dla wszystkich: od tej chwili karty, które wczytują widok, stosują go same, o nic nie pytając.

<!-- IMMAGINE: Screenshot della finestra «Stili delle viste»: a sinistra l'elenco delle viste e degli stili salvati con i loro bottoni; a destra l'anteprima e i tab Simbologia ed Etichette; in basso Applica ai layer caricati, Salva, Salva come… e Chiudi -->
![Okno Style widoków](images/14_gis_cartografia/01_stili_delle_viste.png)
*Rycina 1: Okno «Style widoków»*

Teksty okna są po włosku, jeśli QGIS jest po włosku, a po angielsku we wszystkich pozostałych językach.

### Skąd się je otwiera

Okno nie jest modalne: pozostaje otwarte podczas pracy na mapie. Otwiera się je na cztery sposoby.

- **Z paska narzędzi pyArchInit** (od wersji 5.13.113-alpha): **czwarty przycisk**, z ikoną palety, tuż za przyciskiem GPT («AI Query Database»). Jeśli aktywna warstwa jest widokiem pyArchInit, okno otwiera się od razu na tym widoku, w przeciwnym razie na widoku JS.
- **Z menu wtyczki**: **Wtyczki → pyArchInit - Archaeological GIS Tools → Style widoków…** («Stili delle viste…» przy QGIS po włosku, «View styles…» w pozostałych językach). Jeśli aktywna warstwa jest widokiem pyArchInit, okno otwiera się od razu na tym widoku, w przeciwnym razie na widoku JS.
- **Z menu warstwy**: prawy przycisk myszy na warstwie wektorowej w panelu warstw QGIS → **Style widoków…**. To ta sama pozycja, z tą samą nazwą i tą samą regułą: jeśli warstwa jest widokiem pyArchInit, okno otwiera się od razu na nim.
- **Z karty JS**: przycisk **Styl…** (*Style…* przy QGIS w języku innym niż włoski), obok przycisku wczytującego warstwy. Otwiera okno na widoku JS, ze stanowiskiem z karty.

Podgląd pokazuje geometrie jednego **stanowiska**: tego z karty, jeśli okno otwiera się przyciskiem «Styl…», w przeciwnym razie **aktywnego stanowiska** ustawionego w konfiguracji pyArchInit (samouczek 01). Bez aktywnego stanowiska pokazuje wszystkie stanowiska.

### Widoki i zapisane style

Lewa kolumna zawiera dwie listy.

**Widoki.** Widoki pyArchInit, w grupach:

| Grupa | Widoki |
|--------|-------|
| Jednostki stratygraficzne | JS, JSM, JS negatywne |
| Rzędne | rzędne JS, rzędne JSM |
| Dokumentacja | dokumentacja (dwa widoki) |
| Struktury i groby | struktury, groby, osobniki |
| Jednostki topograficzne | UT punktowe, liniowe, poligonowe |
| Stanowiska | stanowiska punktowe, stanowiska poligonowe |
| Zabytki | zabytki |
| Przekroje | przekroje wykopu |

Także widoki, które dotąd wczytywały się bez stylu (dokumentacja, struktury i groby, UT, stanowiska, zabytki, przekroje), mają tu swój styl. Widok, którego nie ma w bazie danych, staje się **szary**, gdy go wybierzesz, a wiersz stanu mówi «Widoku nie ma w tej bazie danych.».

**Zapisane style.** Poniżej znajdują się style zapisane dla wybranego widoku, po jednym w wierszu: *nazwa · stanowisko (lub «wszystkie stanowiska») · «✓ domyślny»*. Kliknięcie stylu wczytuje go do podglądu i paneli, aby go obejrzeć lub poprawić. Style, które QGIS zapisał w bazie danych dla tej warstwy, pojawiają się jako *nazwa · Zapisany przez QGIS*: można je wczytać, ale pyArchInit ich nie nadpisuje; aby zachować ich kopię wśród własnych stylów, użyj **Zapisz jako…**. Przyciski pod listą:

| Przycisk | Co robi |
|---------|-------------|
| **Nowy** | Zaczyna od stylu do skomponowania: tylko obrys, z początkowymi etykietami widoku. O nazwę pyta przy pierwszym **Zapisz** |
| **Duplikuj** | Kopiuje wybrany styl z nazwą «… (2)»; kopia nie jest domyślna |
| **Zmień nazwę…** | Zmienia nazwę wybranego stylu |
| **Usuń** | Usuwa wybrany styl, po potwierdzeniu |
| **Domyślny dla tego stanowiska** | Wybrany styl staje się tym, który jest stosowany przy wczytywaniu widoku dla bieżącego stanowiska (jeśli styl dotyczy «wszystkich stanowisk», tworzy jego kopię dla bieżącego stanowiska i to kopię ustawia jako domyślną; oryginał pozostaje bez zmian) |
| **Domyślny dla wszystkich stanowisk** | Staje się tym, który jest stosowany do stanowisk bez własnego stylu domyślnego (jeśli styl dotyczy jednego stanowiska, tworzy jego kopię dla wszystkich stanowisk i to kopię ustawia jako domyślną; oryginał pozostaje bez zmian) |
| **Eksportuj QML…**, **Importuj QML…** | Zobacz «Eksport i import» |

Dla każdego widoku istnieje tylko jeden styl domyślny dla każdego stanowiska i tylko jeden dla wszystkich stanowisk: ustawienie innego jako domyślny usuwa znacznik «✓ domyślny» z poprzedniego. Duplikuj, Zmień nazwę, Usuń i oba przyciski Domyślny działają na stylu wybranym na liście; jeśli żaden nie jest wybrany, pojawia się ostrzeżenie «Najpierw wybierz zapisany styl.».

### Podgląd, symbolizacja i etykiety

**Podgląd.** W prawym górnym rogu mapa pokazuje wybrany widok, odczytany z bazy danych i przefiltrowany do bieżącego stanowiska: każdą zmianę stylu widać od razu. **Dopasuj** (*Zoom to data*) przenosi mapę na wszystkie geometrie. Wiersz stanu pod mapą podaje ich liczbę (*482 geometrie stanowiska «Scavo 2026».*) albo, jeśli stanowisko nie ma żadnych w tym widoku, «Brak geometrii dla bieżącego stanowiska.»: styl i tak można skomponować. Podgląd jest osobną warstwą, **niedodaną do projektu**: warstwy projektu QGIS nie zmieniają się, dopóki nie naciśniesz **Zastosuj do wczytanych warstw**. Gdy wybierasz widok, podgląd zaczyna od tego, co pyArchInit zastosowałby w tej chwili przy wczytywaniu (zobacz «Style domyślne i wczytywanie»).

Pod mapą są dwie zakładki: **Symbolizacja** i **Etykiety**.

**Zakładka Symbolizacja.** U góry lista rozwijana **Ustawienie początkowe**:

| Ustawienie | Efekt |
|--------|---------|
| *— pozostaw bez zmian —* | Niczego nie zmienia |
| *Tylko obrys* | Poligony bez wypełnienia, z ciemnoszarym obrysem, cienkie linie, punkty jako puste kółka |
| *Styl dostarczony z pyArchInit* | Plik QML dołączony do wtyczki: istnieje dla widoków JS i JSM oraz dla rzędnych |
| *Kategorie według «pola»* | Jedna kategoria, z własnym kolorem, dla każdej wartości pola. Jest po jednej pozycji dla każdego z sensownych dla danego widoku pól, które warstwa posiada: dla jednostek `d_stratigrafica`, `tipo_us_s`, `d_interpretativa`, `cont_per` i `us` (jedna kategoria na jednostkę); dla innych widoków na przykład `tipo_doc`, `tipologia_struttura` lub `tipo_reperto` |

Pod listą rozwijaną znajduje się **edytor symbolizacji QGIS**, ten sam co we właściwościach warstwy (symbol pojedynczy, kategoryzowany, stopniowany, oparty na regułach…): ustawienie początkowe jest punktem wyjścia, a dalej możesz poprawić wszystko; każdą zmianę widać od razu na podglądzie.

**Zakładka Etykiety.**

| Element | Co robi |
|-----------|-------------|
| **Etykiety włączone** | Włącza i wyłącza etykiety widoku |
| **Co wypisać** | *Brak etykiety*; *Numer jednostki w kółku* (numer pogrubiony wewnątrz białego koła z ciemnoczerwonym obrysem, jak na planszach atlasu Time Managera, samouczek 25); *Rzędna nad symbolem* (wartość rzędnej nad poziomą linią symbolu); *Pole lub wyrażenie* |
| **Pole**, **Wyrażenie** | Dla ostatniej pozycji: pole widoku do wypisania lub wyrażenie QGIS (jeśli jest wpisane, ma pierwszeństwo przed polem) |
| **Położenie**, **Przesunięcie (mm)** | Dla ostatniej pozycji: *Na środku*, *Wokół punktu* lub *Nad symbolem*; przesunięcie podnosi etykietę o podaną liczbę milimetrów i dotyczy *Nad symbolem* |
| **Jedna etykieta na jednostkę (na największym widocznym rysunku)** | Dla numeru jednostki: tylko jedna etykieta na jednostkę, na jej największym widocznym rysunku (nie w całości przykrytym przez rysunek wyższego poziomu); po wyłączeniu każdy rysunek ma własną |
| **Czcionka i tło** | Czcionka, **Rozmiar (mm)**, **Pogrubienie**, **Kolor…** tekstu, **Biała obwódka**, **Tło w kółku** z **Wypełnieniem…** i **Obrysem…** |

Numer jednostki w kółku jest ustawieniem początkowym widoków JS i JSM, a rzędna nad symbolem — widoków rzędnych: to etykiety z akapitu **Etykiety** sekcji «Wybór stylu (JS i JSM)» (wyżej), które tutaj można zmienić. Pozostałe widoki domyślnie nie mają etykiet. Panel jest panelem pyArchInit, prostszym niż edytor etykiet QGIS (oparty na regułach itd.), którego nie da się otworzyć poza właściwościami warstwy.

### Style domyślne i wczytywanie

Na dole znajdują się cztery przyciski:

| Przycisk | Co robi |
|---------|-------------|
| **Zastosuj do wczytanych warstw** | Stosuje styl widoczny na podglądzie — symbolizację i etykiety — do warstw projektu QGIS pochodzących z tego widoku; wiersz stanu mówi «Styl zastosowano do N warstw projektu.» albo «Brak warstw tego widoku w projekcie.». Niczego nie zapisuje w bazie danych |
| **Zapisz** | Zapisuje do bieżącego stylu (wybranego na liście); jeśli żaden nie jest wybrany, pyta o nazwę i tworzy nowy styl |
| **Zapisz jako…** | Pyta o nazwę i zapisuje nowy styl dla wszystkich stanowisk: *Styl «nazwa» zapisany.* |
| **Zamknij** | Zamyka okno |

Aby styl stał się tym, który widzisz przy każdym wczytaniu: (1) wybierz widok; (2) skomponuj symbolizację i etykiety, obserwując podgląd; (3) **Zapisz jako…** z nazwą; (4) **Domyślny dla tego stanowiska** albo **Domyślny dla wszystkich stanowisk**; (5) jeśli warstwy są już w projekcie, **Zastosuj do wczytanych warstw**.

**Przy wczytywaniu decyduje styl domyślny.** Gdy karta pyArchInit (na przykład Karta JS) wczytuje widok, stosuje kolejno:

1. styl **domyślny stanowiska, dla którego wczytuje się widok** (jeśli istnieje): Karta JS przekazuje stanowisko z karty, mechanizmy wczytywania według okresów (Time Manager) — stanowisko, które właśnie rysują; tam, gdzie mechanizm wczytywania nie zna stanowiska, obowiązuje aktywne stanowisko z konfiguracji pyArchInit (samouczek 01);
2. w przeciwnym razie styl **domyślny dla wszystkich stanowisk**;
3. w przeciwnym razie, dla widoków JS, JSM i rzędnych, styl dostarczony z pyArchInit z numerem w kółku lub rzędną nad symbolem (jak od wersji 5.13.110-alpha i 5.13.111-alpha); pozostałe widoki wczytują się jak dotąd, bez stylu.

Trzyetapowe okno **Wybór stylu** (akapit «Wybór stylu (JS i JSM)», wyżej) pojawia się **tylko wtedy, gdy dla danego widoku nie zapisano żadnego stylu domyślnego**; gdy styl domyślny istnieje, Karta JS po prostu wczytuje widok, a ręcznie wybrany styl go nie nadpisuje. «Jedna etykieta na jednostkę» jest przeliczana przy każdym wczytaniu, na rysunkach z bieżącego filtra: nie zależy od tego, z czym styl został zapisany. Także zakładka **Map preview** Karty JS respektuje zapisany styl domyślny (z SQLite od wersji 5.13.113-alpha, wcześniej zgłaszała błąd; z PostgreSQL już od wersji 5.13.112-alpha); bez stylu domyślnego pokazuje jak dawniej swoją automatyczną symbolizację, i tam także poligony zachowują kolejność stratygraficzną.

**Kolejność rysowania jest zawsze stratygraficzna** (od wersji 5.13.113-alpha). Na widokach jednostek (JS, JSM, JS negatywne) poligony rysuje się od najstarszego, na spodzie, do najmłodszego, na wierzchu, tak jak w macierzy: najpierw okresy według chronologii, jeśli periodyzację stanowiska da się odczytać (jednostki bez okresu jako pierwsze), potem `order_layer` rosnąco (0 = najstarsza, rysowana jako pierwsza), a w obrębie tej samej jednostki indeks stratygraficzny (indeks 2, czyli warstwa, i brak indeksu pod spodem; indeks 1, czyli obiekt, na wierzchu), jak w Time Managerze (samouczek 25). Obowiązuje to niezależnie od stylu — zapisanego stylu domyślnego, dostarczonego QML, zaimportowanego QML, stylu skomponowanego na podglądzie — także w **Zastosuj do wczytanych warstw** i na podglądzie okna. Dzięki temu, odznaczając kategorię w legendzie QGIS, widzisz to, co leży pod spodem. Pozostałe widoki (rzędne, dokumentacja, struktury…) nie mają żadnej kolejności.

### Eksport i import

- **Eksportuj QML…** zapisuje do pliku `.qml` styl taki, jak widać go na podglądzie — symbolizację i etykiety —; proponowana nazwa to nazwa widoku (na przykład `pyarchinit_us_view.qml`). Służy do zachowania kopii lub użycia stylu w innej bazie danych albo w QGIS.
- **Importuj QML…** odczytuje plik `.qml`, pokazuje go na podglądzie i zapisuje jako nowy styl dla wszystkich stanowisk, z nazwą pliku. Jeśli pliku nie da się odczytać jako QML, ostrzeżenie podaje nazwę pliku (*Pliku «nazwa.qml» nie da się odczytać jako QML.*) i nic nie zostaje zapisane.
- Zapisane style znajdują się w **połączonej** z pyArchInit **bazie danych**, w tabeli `pyarchinit_view_styles`, która tworzy się sama, z SQLite i z PostgreSQL: z PostgreSQL widzą je wszyscy użytkownicy tej samej bazy danych. Aby przenieść je do innej bazy danych, eksportuje się je i importuje jako QML.
- Jeśli baza danych nie jest połączona (albo nie można utworzyć tabeli stylów, na przykład w PostgreSQL bez uprawnienia do tworzenia tabel), zapisane style nie są dostępne i można jedynie eksportować: wiersz stanu pod podglądem mówi to po liczbie geometrii, komunikatem «Baza danych nie jest połączona: style można tylko eksportować.» albo «W tej bazie danych nie można utworzyć tabeli stylów: style można tylko eksportować.» (po angielsku: “Database not connected: styles can only be exported.” / “The styles table cannot be created in this database: styles can only be exported.”).

## Stylizacja warstw

### Pliki QML

PyArchInit zawiera predefiniowane style w formacie QML:
```
pyarchinit/styles/
├── pyunitastratigrafiche.qml
├── pyunitastratigrafiche_usm.qml
├── pyarchinit_quote.qml
└── ...
```

### Stosowanie stylu

1. Zaznacz warstwę w legendzie
2. Prawy przycisk myszy → **Właściwości**
3. Zakładka **Styl**
4. **Wczytaj styl** → wybierz plik QML

### Dostosowywanie

Style można dostosować pod kątem:
- Kolorów według typu JS
- Etykiet z numerem JS
- Przezroczystości
- Obrysów i wypełnień

## Rzędne i pomiary

### Warstwa rzędnych

Warstwa `pyarchinit_quote` przechowuje:
- Współrzędne X, Y
- Rzędną Z (bezwzględną)
- Typ punktu wysokościowego
- JS odniesienia
- Obszar odniesienia

### Automatyczne obliczanie rzędnych

W Karcie JS rzędne min./maks. są obliczane w następujący sposób:
1. Zapytanie o punkty wysokościowe powiązane z JS
2. Wyodrębnienie wartości minimalnej i maksymalnej
3. Wyświetlenie w raporcie

### Wprowadzanie rzędnych

1. Warstwa rzędnych w trybie edycji
2. Narysuj punkt na mapie
3. Uzupełnij atrybuty:
   - `sito_q`
   - `area_q`
   - `us_q`
   - `quota`
   - `unita_misura_q`

## Automatyczna segmentacja SAM

### Czym jest SAM?

**SAM (Segment Anything Model)** to model sztucznej inteligencji firmy Meta, który dzieli obraz na obiekty. W pyArchInit okno SAM przekształca obraz w **poligony**, zaczynając od:

- **ortofotomapy** (pliku rastrowego: GeoTIFF, georeferencjonowany JPEG…);
- albo **warstwy kafli lub usługi** wczytanej w QGIS: XYZ, jak ESRI World Imagery lub Google, WMS, ArcGIS REST.

Nie tylko kamienie: także **budynki, drogi, pola, rzeki, mury**. Modele należą do dwóch rodzin:

- **SAM 2.1** (Meta) znajduje kontury obiektów — wszystkich albo tych, które wskażesz punktami, prostokątem lub poligonem — ale nie mówi, czym one są;
- **klasy tekstowe** (YOLOE-26 lokalnie, SAM 3 w chmurze) szukają rzeczy, które wpiszesz («building, road, river, field»), a każdy poligon niesie swoją etykietę.

Poligony trafiają do wybranej warstwy: warstw JS pyArchInit, dowolnej warstwy poligonowej projektu albo nowej warstwy tymczasowej.

### Dostęp do funkcji

1. Z paska narzędzi pyArchInit: przycisk rozwijany **Narzędzia analizy** (Analysis Tools) → «SAM - Segmentacja (kamienie, budynki, drogi, pola…)». To domyślna akcja przycisku: kliknięcie ikony od razu otwiera okno.
2. Albo z menu **pyArchInit** → «SAM - Segmentacja (kamienie, budynki, drogi, pola…)».

Okno nosi tytuł «SAM — Segmentacja (kamienie, budynki, drogi, pola, rzeki…)». Jego etykiety są po włosku, jeśli QGIS jest po włosku, a po angielsku we wszystkich pozostałych językach.

### Interfejs SAM

```
┌─────────────────────────────────────────────────────────────────┐
│ SAM — Segmentacja (kamienie, budynki, drogi, pola, rzeki…)      │
├─────────────────────────────────────────────────────────────────┤
│ Segmentacja automatyczna — z ortofotomapy lub warstwy kafli     │
│ (ESRI, Google, WMS) do poligonów, za pomocą SAM 2.1 (Meta) lub  │
│ klas tekstowych.                                                │
├─ Środowisko lokalne ────────────────────────────────────────────┤
│ gotowe — ultralytics 8.4.x, torch 2.x, mps                      │
│                     [Zainstaluj / aktualizuj]  [Pokaż dziennik] │
├─ Obraz ─────────────────────────────────────────────────────────┤
│ Warstwa rastrowa: [ortofoto.tif                             v]  │
│                   ortofoto.tif — 12000 × 9000 px                │
│ Obszar:           (o) bieżący widok   ( ) cały raster           │
│ Rozdzielczość (jedn. mapy/px): [0,100000]                       │
│ Maksymalny bok (px):           [2048]                           │
├─ Co segmentować ────────────────────────────────────────────────┤
│ (o) Wszystko automatycznie (każdy obiekt)                       │
│ ( ) Punkty: kliknij obiekty na mapie                            │
│ ( ) Prostokąt: narysuj prostokąt                                │
│ ( ) Poligon: narysuj obszar                                     │
│ ( ) Poligon z warstwy: [warstwa poligonowa                 v]   │
│ ( ) Klasy tekstowe:    [building, road, river, field        ]   │
│ Próg: [0,30]                                                    │
├─ Model ─────────────────────────────────────────────────────────┤
│ Model: [Lokalny: SAM 2.1 Tiny — ~78 MB                      v]  │
│        wagi obecne ✓                          [Pobierz wagi]    │
│ Klucz API: [••••••••]                         Klucz Replicate   │
├─ Miejsce docelowe ──────────────────────────────────────────────┤
│ Warstwa: [pyunitastratigrafiche                             v]  │
│ Stanowisko: [Scavo 2026]          Obszar: [1]                   │
│ Indeks stratygraficzny: [1]       Typ JS: [pietra         v]    │
│ Pole etykiety: [label                                       v]  │
├─────────────────────────────────────────────────────────────────┤
│ Gotowe                                                          │
│                                  [Uruchom]  [Anuluj]  [Zamknij] │
└─────────────────────────────────────────────────────────────────┘
```

Pięć grup do wypełnienia od góry do dołu: «Środowisko lokalne», «Obraz», «Co segmentować», «Model», «Miejsce docelowe». Pod nimi są wiersz stanu («Gotowe»), w którym przewijają się też komunikaty bieżącej pracy, oraz przyciski «Uruchom», «Anuluj» (pojawia się tylko w trakcie pracy) i «Zamknij». Niektóre wiersze pojawiają się tylko wtedy, gdy są potrzebne: «Klucz API:» zamiast stanu wag dla modeli w chmurze; «Stanowisko:», «Obszar:», «Indeks stratygraficzny:» i «Typ JS:» dla warstw JS; «Pole etykiety:» dla pozostałych warstw. Okno zapamiętuje ostatni obszar JS, klasy, maksymalny bok, wybrany model i klucze API.

#### Środowisko lokalne

Modele lokalne (SAM 2.1 i YOLOE) nie działają w Pythonie QGIS, lecz w **osobnym Pythonie**, który okno samo tworzy i kontroluje. Po otwarciu grupa wyświetla «sprawdzanie…», a potem:

- na zielono «gotowe — ultralytics …, torch …, mps»: środowisko istnieje; ostatnie słowo to urządzenie obliczeniowe (`mps`, `cuda` lub `cpu`);
- na pomarańczowo «nie zainstalowano: potrzebne dla modeli lokalnych (SAM 2.1, YOLOE). Systemowy Python 3.10–3.13, ~1.5 GB pakietów.».

«Zainstaluj / aktualizuj» tworzy środowisko lub aktualizuje jego pakiety (zobacz niżej «Lokalna instalacja SAM»); «Pokaż dziennik» otwiera i zamyka dziennik instalacji z wyjściem pip wiersz po wierszu. Modele w chmurze nie potrzebują środowiska.

#### Obraz

- «Warstwa rastrowa:» obraz do segmentacji, wybierany spośród rastrów projektu: ortofotomapa (plik) albo warstwa kafli/usługa. Pod spodem, na szaro, jest napisane, który z tych dwóch to jest: nazwa pliku i wymiary w pikselach (`ortofoto.tif — 12000 × 9000 px`) albo typ usługi renderowanej z widoku (`tile / WMS (reso dalla vista)`, `ArcGIS REST (reso dalla vista)`).
- «Obszar:» «bieżący widok» (to, co widać na mapie) albo «cały raster». «cały raster» można wybrać tylko dla plików: usługa kafli nie ma granic, zawsze pracuje się na widoku (albo na prostokącie lub poligonie).
- «Rozdzielczość (jedn. mapy/px):» tylko dla kafli: ile jednostek mapy (metrów albo stopni, jeśli mapa jest we współrzędnych geograficznych) przypada na każdy piksel renderowanego obrazu. Proponowana wartość to wartość widoku w chwili otwarcia okna lub wyboru warstwy: jeśli potem zmienisz powiększenie, popraw ją ręcznie. Im mniejsza, tym więcej szczegółów.
- «Maksymalny bok (px):» najdłuższy bok obrazu przekazywanego do modelu: domyślnie 2048, od 512 do 8192. Powyżej tej długości obraz jest pomniejszany; SAM i tak pracuje wewnętrznie na 1024 px.

### Tryby segmentacji

Grupa «Co segmentować» oferuje sześć trybów. Wybór trybu zmienia listę modeli (zobacz «Dostępne modele»), a pod spodem pojawia się, na niebiesko, instrukcja dla danego trybu.

#### 1. Wszystko automatycznie

«Wszystko automatycznie (każdy obiekt)»: SAM 2.1 segmentuje każdy obiekt, który znajdzie w wybranym «Obszarze:» («bieżący widok» lub «cały raster»). Poligony nie mają klasy: w warstwie tymczasowej otrzymują etykietę «segmento». Zaczynasz przyciskiem «Uruchom».

#### 2. Punkty

«Punkty: kliknij obiekty na mapie»: naciśnij «Rozpocznij wybieranie»; okno się ukrywa, a pasek komunikatów QGIS przypomina polecenia. Klikaj obiekty jeden po drugim: każde kliknięcie to jeden obiekt. Prawy przycisk myszy lub Enter kończy, Backspace usuwa ostatni punkt, Esc anuluje. Okno pojawia się ponownie, a segmentacja rusza na wybranym «Obszarze:», jeden obiekt na punkt; punkty poza obrazem są ignorowane.

#### 3. Prostokąt

«Prostokąt: narysuj prostokąt»: naciśnij «Rozpocznij wybieranie» i przeciągnij prostokąt na mapie (Esc lub prawy przycisk myszy anuluje). Obraz zostaje przycięty do prostokąta, a wszystko, co jest w środku, zostaje posegmentowane.

#### 4. Poligon

«Poligon: narysuj obszar»: naciśnij «Rozpocznij wybieranie» i klikaj wierzchołki; prawy przycisk myszy, Enter lub dwukrotne kliknięcie zamykają poligon (potrzebne są co najmniej trzy wierzchołki), Backspace usuwa ostatni wierzchołek, Esc anuluje. Segmentacja odbywa się tylko wewnątrz poligonu.

#### 5. Poligon z warstwy

«Poligon z warstwy:» wybierz warstwę poligonową z listy rozwijanej obok. Używana jest geometria zaznaczona w warstwie albo wszystkie, jeśli żadna nie jest zaznaczona (kilka geometrii zostaje połączonych w jedną). Tak jak w przypadku narysowanego poligonu, segmentacja odbywa się tylko wewnątrz: przydatne do pracy w obrębie sondażu, obszaru wykopu lub już narysowanej granicy. Zaczynasz przyciskiem «Uruchom».

#### 6. Klasy tekstowe

«Klasy tekstowe:» wpisz w polu obok, czego szukać: słowa **angielskie** oddzielone przecinkami (domyślnie «building, road, river, field»; inne przykłady: stone, wall). Każda klasa staje się etykietą na poligonach. Działa z YOLOE-26 lokalnie albo z SAM 3 firmy Roboflow w chmurze, na wybranym «Obszarze:». Zaczynasz przyciskiem «Uruchom».

**«Próg:»** (domyślnie 0,30, od 0,05 do 0,95) to minimalna pewność, przy której wynik zostaje zachowany: niższy daje więcej poligonów, także niepewnych; wyższy daje ich mniej, ale pewniejszych. Model w chmurze Replicate z niego nie korzysta.

### Dostępne modele

Grupa «Model» ma listę rozwijaną «Model:», której zawartość zależy od wybranego trybu:

| Model | Typ | Wymagania | Tryby |
|---------|------|-----------|------|
| SAM 2.1 Tiny | Lokalny | środowisko lokalne + wagi ~78 MB | wszystkie oprócz klas tekstowych; najlżejszy i najszybszy |
| SAM 2.1 Small | Lokalny | środowisko lokalne + wagi ~92 MB | wszystkie oprócz klas tekstowych |
| SAM 2.1 Base+ | Lokalny | środowisko lokalne + wagi ~162 MB | wszystkie oprócz klas tekstowych |
| SAM 2.1 Large | Lokalny | środowisko lokalne + wagi ~449 MB | wszystkie oprócz klas tekstowych; najdokładniejszy i najwolniejszy |
| Cloud: Replicate SAM-2 | Chmura | klucz API Replicate | tylko segmentacja automatyczna (w trybie «Punkty» kliknięcia są ignorowane, z ostrzeżeniem) |
| YOLOE-26 S | Lokalny | środowisko lokalne + wagi ~31 MB + MobileCLIP2 254 MB (jednorazowo) | klasy tekstowe |
| YOLOE-26 M | Lokalny | środowisko lokalne + wagi ~70 MB + MobileCLIP2 254 MB (jednorazowo) | klasy tekstowe |
| YOLOE-26 L | Lokalny | środowisko lokalne + wagi ~79 MB + MobileCLIP2 254 MB (jednorazowo) | klasy tekstowe |
| Cloud: Roboflow SAM 3 | Chmura | klucz API Roboflow | klasy tekstowe |

Na liście rozwijanej pozycje wyglądają tak: «Lokalny: SAM 2.1 Tiny — ~78 MB», «Lokalny: YOLOE-26 S (klasy tekstowe) — ~31 MB + MobileCLIP2 254 MB», «Chmura: Replicate SAM-2 (tylko automatyczny, klucz API)», «Chmura: Roboflow SAM 3 (klasy tekstowe, klucz API)».

**Wagi.** Dla modelu lokalnego pod listą rozwijaną widać stan wag: «wagi obecne ✓» (na zielono) albo «brak wag (~N MB)» (na pomarańczowo), z przyciskiem «Pobierz wagi». Pobieranie, z paskiem postępu, ściąga pliki z publicznych zasobów ultralytics w serwisie GitHub (konto nie jest potrzebne). Dla YOLOE pobierany jest też koder tekstu MobileCLIP2 (254 MB), tylko raz dla S, M i L. Wagi znajdują się w `~/pyarchinit_5/bin/models/sam/`.

**Klucz API.** Dla modelu w chmurze zamiast stanu wag pojawiają się pole «Klucz API:» i link do jego uzyskania (zobacz «Konfiguracja API»).

### SAM-3 z promptem tekstowym

W trybie «Klasy tekstowe» nie prosisz «podziel wszystko», lecz «znajdź te rzeczy»:

- wpisujesz jedną lub więcej klas po angielsku, oddzielonych przecinkami: `building, road, river, field` albo `stone, wall`…;
- **YOLOE-26** (lokalny, S/M/L) rozumie słowa dzięki koderowi tekstu MobileCLIP2; **SAM 3** firmy Roboflow (w chmurze) otrzymuje te same klasy jako prompty tekstowe (najwyżej 16);
- każdy poligon niesie klasę, która go znalazła: w warstwie tymczasowej w polu `label`, w twojej warstwie w polu wskazanym w «Pole etykiety:». W warstwach JS pyArchInit klasa nie jest zapisywana.

SAM 2.1 w trybie «Wszystko automatycznie» nie przypisuje natomiast klas: znajduje kontury, a nie nazwy.

### Konfiguracja API

Klucze są potrzebne tylko dla modeli w chmurze. Wybierz model w chmurze na liście rozwijanej, wklej klucz w polu «Klucz API:» (tekst pozostaje ukryty) i naciśnij «Uruchom»: klucz zostaje zapisany w ustawieniach QGIS i zaproponowany następnym razem. Przy modelach w chmurze przygotowany obraz jest wysyłany do usługi.

#### Replicate API (SAM-2)
1. Załóż konto w [replicate.com](https://replicate.com)
2. Utwórz token w [replicate.com/account/api-tokens](https://replicate.com/account/api-tokens) (link «Klucz Replicate» obok pola otwiera tę samą stronę)
3. Wklej go w «Klucz API:» z modelem «Chmura: Replicate SAM-2»

#### Roboflow API (SAM-3)
1. Załóż konto w [roboflow.com](https://roboflow.com)
2. Skopiuj klucz z [app.roboflow.com/settings/api](https://app.roboflow.com/settings/api) (link «Klucz Roboflow» obok pola)
3. Wklej go w «Klucz API:» z modelem «Chmura: Roboflow SAM 3»

### Lokalna instalacja SAM

Żadne polecenie w terminalu nie jest potrzebne: środowisko dla modeli lokalnych instaluje się z okna.

1. Potrzebny jest **systemowy Python 3.10–3.13**: pakiety nie są instalowane w Pythonie QGIS, aby nie ryzykować jego uszkodzenia. Okno samo go szuka: w systemie **macOS** Pythona z [python.org](https://www.python.org/downloads/) lub z Homebrew, w systemie **Windows** programu uruchamiającego `py` Pythona z python.org, w systemie **Linux** systemowego `python3.10`…`python3.13` lub `python3`.
2. Naciśnij «Zainstaluj / aktualizuj» w grupie «Środowisko lokalne»: zostaje utworzone środowisko wirtualne `~/pyarchinit_5/bin/sam_venv`, a w nim instalowane są `ultralytics` (który pociąga za sobą torch, torchvision, OpenCV, numpy) i `requests`: około **1,5 GB** pakietów, tylko raz. W systemie Linux bez karty NVIDIA instalowany jest torch dla CPU, znacznie lżejszy.
3. «Pokaż dziennik» pokazuje pracę pip. Na koniec stan zmienia się na zielony: «gotowe — ultralytics …, torch …, mps».
4. Pobierz wagi modelu, którego chcesz używać, przyciskiem «Pobierz wagi» (grupa «Model»).

Ponowne naciśnięcie «Zainstaluj / aktualizuj» aktualizuje pakiety. Urządzenie obliczeniowe wybiera się samo: **MPS** na komputerach Mac z Apple Silicon, **CUDA** z kartą NVIDIA, w przeciwnym razie **CPU** (działa, ale wolniej). Jeśli MPS lub CUDA zawiodą, praca sama rusza ponownie na CPU.

| Co | Gdzie |
|----------|------|
| Środowisko Pythona | `~/pyarchinit_5/bin/sam_venv` |
| Wagi modeli | `~/pyarchinit_5/bin/models/sam/` |
| Klucze API | ustawienia QGIS |

`~/pyarchinit_5` to folder danych pyArchInit (albo folder wskazany przez zmienną `PYARCHINIT_HOME`).

### Miejsce docelowe i atrybuty

Grupa «Miejsce docelowe» decyduje, dokąd trafiają poligony. Lista rozwijana «Warstwa:» wymienia warstwy poligonowe projektu oraz «— nowa warstwa tymczasowa —»; jeśli `pyunitastratigrafiche` jest wczytana, proponowana jest właśnie ona.

| Miejsce docelowe | Co zostaje zapisane |
|--------------|------------------------|
| «— nowa warstwa tymczasowa —» | warstwa w pamięci `SAM_<raster>_<data_ora>`, w CRS obrazu, z polami `label` (klasa albo «segmento»), `score` (pewność), `area`, `source` (model) i `created` (data i godzina) |
| `pyunitastratigrafiche` / `pyunitastratigrafiche_usm` | `scavo_s` = «Stanowisko:» (z konfiguracji, nieedytowalne), `area_s` = «Obszar:» (obowiązkowe), `stratigraph_index_us` = «Indeks stratygraficzny:» (1 = kamienie/obiekty, 2 = warstwa/obszar), `tipo_us_s` = «Typ JS:» (pietra, layer, accumulo, taglio, struttura), `disegnatore` = `SAM <modello>` (np. `SAM sam2.1_t.pt`), `data` = dzisiaj; `us_s` pozostaje puste |
| inna warstwa poligonowa | klasa w «Pole etykiety:», polu tekstowym (proponowane jest `label`, `etichetta`, `classe`, `class`, `tipo` lub `nome`, jeśli istnieje; puste = nie zapisuj); jeśli warstwa ma pola `score`, `area`, `source` lub `created`, one również są wypełniane |

- W warstwach JS numer JS przypisuje się później, w tabeli atrybutów: przypomina o tym komunikat końcowy («Następnie przypisz numery JS w tabeli atrybutów.»).
- Poligony są przeliczane do CRS warstwy docelowej i od razu zapisywane w warstwie (jeśli warstwa była już w trybie edycji, zapisywane są też oczekujące zmiany).
- Warstwa tymczasowa istnieje tylko do zamknięcia QGIS: aby ją zachować, wyeksportuj ją do pliku (prawy przycisk myszy na warstwie → Eksportuj).

### Jak to działa

1. **Obraz.** W przypadku pliku obszar jest przycinany i w razie potrzeby pomniejszany za pomocą GDAL: piksele są prawdziwymi pikselami pliku, a nie tymi narysowanymi na mapie (styl warstwy nie ma znaczenia; rastry inne niż 8-bitowe są sprowadzane do zakresu 0–255). Dla kafli i usług nie ma pliku: QGIS renderuje widok swoim silnikiem rysowania, w wybranej rozdzielczości — tylko tę warstwę, bez pozostałych warstw mapy — i segmentowany jest wynik renderowania.
2. **Obszar.** Przy poligonie (narysowanym lub z warstwy) bierze się prostokąt, który go zawiera, wybiela wszystko, co leży na zewnątrz, a na końcu wyniki są przycinane do poligonu.
3. **Model.** Pracę wykonuje `scripts/sam_worker.py`, działający poza QGIS z Pythonem z `sam_venv` (albo wywołujący usługę w chmurze): QGIS się nie blokuje. Jego komunikaty o postępie (wiersze `[sam] …` procesu roboczego) pojawiają się w wierszu stanu: model i urządzenie, potem ile poligonów w ile sekund. Poligony poniżej 20 pikseli są odrzucane, a kontury upraszczane.
4. **Powrót na mapę.** Proces roboczy zwraca poligony w pikselach; pyArchInit przelicza je na współrzędne na podstawie georeferencji obrazu, naprawia nieprawidłowe geometrie i przelicza je do CRS warstwy docelowej.

### Przepływ pracy SAM

**1. Przygotowanie**
- Wczytaj ortofotomapę albo warstwę kafli (np. ESRI World Imagery jako XYZ Tiles)
- Sprawdź układ odniesienia projektu
- Aby zapisywać do JS: wczytaj `pyunitastratigrafiche` (lub `pyunitastratigrafiche_usm`) i sprawdź stanowisko w konfiguracji
- Za pierwszym razem, dla modeli lokalnych: «Zainstaluj / aktualizuj», potem «Pobierz wagi»

**2. Konfiguracja**
- «Obraz»: warstwa rastrowa, obszar, rozdzielczość (dla kafli) i maksymalny bok
- «Co segmentować»: tryb, próg oraz, dla klas tekstowych, klasy
- «Model»: model lokalny z obecnymi wagami albo model w chmurze z jego kluczem
- «Miejsce docelowe»: warstwa i jej atrybuty

**3. Wykonanie**
- «Uruchom» albo «Rozpocznij wybieranie», a potem punkty, prostokąt lub poligon na mapie
- Śledź wiersz stanu; «Anuluj» przerywa pracę
- Na koniec pojawia się `Fatto: N poligoni aggiunti a «layer» (modello).`

**4. Obróbka końcowa**
- Sprawdź poligony; ewentualne ostrzeżenia pojawiają się na pasku komunikatów QGIS
- Warstwa JS: przypisz numery JS (`us_s`) w tabeli atrybutów
- Popraw, połącz lub usuń błędne poligony narzędziami edycji QGIS
- Warstwa tymczasowa: wyeksportuj ją, jeśli ma zostać zachowana

## Integracja kartograficzna

### Eksport danych GIS

Z Karty JS, zakładka Map:
- **Export GeoPackage**: warstwa jako GPKG
- **Export Shapefile**: warstwa jako SHP
- **Export GeoJSON**: warstwa jako JSON

### Import danych GIS

Import istniejących geometrii:
1. Wczytaj warstwę w QGIS
2. Zaznacz obiekty
3. Użyj funkcji importu

### Geoprzetwarzanie

Dostępne operacje przestrzenne:
- Bufor
- Przecięcie
- Suma
- Różnica
- Centroidy

## Dobre praktyki

### 1. Ortofotomapy

- Minimalna rozdzielczość: 1–2 cm/piksel
- Format: georeferencjonowany GeoTIFF
- Układ odniesienia: spójny z projektem

### 2. Digitalizacja

- Używaj przyciągania dla precyzji
- Sprawdzaj topologię
- Dbaj o spójność atrybutów

### 3. Segmentacja SAM

- Ortofotomapa dobrej jakości, równomierne oświetlenie, dobry kontrast między obiektami a tłem
- **Duże ortofotomapy**: pracuj na widoku lub prostokącie, a nie na «cały raster». SAM pracuje wewnętrznie na 1024 px, a powyżej «Maksymalny bok (px):» obraz jest pomniejszany: na zbyt dużym obszarze małe obiekty giną
- **Kafle**: wybierz poziom powiększenia, przy którym obiekty da się rozpoznać gołym okiem (np. 0,3–0,6 m/px dla budynków i dróg). «Rozdzielczość (jedn. mapy/px):» proponuje wartość z widoku; jeśli obszar jest duży, obraz zostaje pomniejszony do maksymalnego boku i rzeczywista rozdzielczość się pogarsza
- **Klasy tekstowe**: proste angielskie nazwy (building, road, river, field, stone, wall)
- Klasy pochodzą tylko z YOLOE lub z SAM 3: SAM 2.1 w trybie «Wszystko automatycznie» znajduje kontury, ale nie przypisuje klas
- **Sprzęt**: na komputerach Mac z Apple Silicon używany jest MPS, z kartą NVIDIA CUDA, w przeciwnym razie CPU, wolniejszy (wtedy lepiej SAM 2.1 Tiny lub Small, YOLOE-26 S i małe obszary)
- Weryfikacja po fakcie jest zawsze konieczna

### 4. Organizacja warstw

- Grupuj według typu
- Używaj spójnych stylów
- Utrzymuj porządek w legendzie

## Rozwiązywanie problemów

### Warstwy się nie wyświetlają

**Możliwe przyczyny**:
- Błędny zasięg
- Inny układ odniesienia
- Aktywny filtr

**Rozwiązania**:
- Powiększ do warstwy
- Sprawdź CRS
- Usuń filtry

### SAM nie działa

| Komunikat lub objaw | Co zrobić |
|---------------------|---------------|
| «Środowisko lokalne» na pomarańczowo «nie zainstalowano…», albo `L'ambiente locale non è installato: premi «Installa / aggiorna» (o scegli un modello cloud).` | Naciśnij «Zainstaluj / aktualizuj». Potrzebny jest systemowy Python 3.10–3.13; jeśli go nie ma, pojawia się `Installazione non riuscita: Nessun Python 3.10–3.13 trovato: installa Python da python.org (o Homebrew) e riprova.` Jeśli pip zawiedzie, błąd jest w «Pokaż dziennik». W systemie Linux bez karty NVIDIA instalowany jest torch dla CPU |
| «brak wag (~N MB)», albo `I pesi del modello mancano: premi «Scarica pesi».` | Naciśnij «Pobierz wagi» (potrzebne jest połączenie z internetem) |
| `Serve la chiave API del servizio.` | Przy modelu w chmurze wklej klucz w «Klucz API:» (zobacz «Konfiguracja API») |
| `Nessun poligono trovato: prova un'area più piccola, una soglia più bassa o un altro modello.` | Mniejszy obszar, niższy «Próg:», inny model (większy SAM 2.1 lub klasy tekstowe); dla kafli drobniejsza rozdzielczość |
| `l'area scelta non copre il raster` | Widok, prostokąt lub poligon wypadają poza rastrem: pokaż raster w oknie mapy i spróbuj ponownie |
| `Compila l'area per il layer US.` | Wpisz «Obszar:» w grupie «Miejsce docelowe» |
| `raster ruotato: non supportato (riproiettalo prima)` | Przelicz raster za pomocą gdalwarp (menu Raster w QGIS) i użyj nowego pliku |
| «Segmentacja nie powiodła się» z ostatnimi wierszami procesu roboczego | Przeczytaj wiersze w komunikacie; spróbuj ponownie z mniejszym obszarem lub mniejszym «Maksymalny bok (px):» albo z mniejszym modelem |

### Uszkodzone geometrie

**Możliwe przyczyny**:
- Błędy digitalizacji
- Problematyczny import

**Rozwiązania**:
- Użyj „Fix Geometries” (Napraw geometrie)
- Narysuj element ponownie

### Warstwa wczytana, ale geometrie niewidoczne (SQLite)

**Objaw**:
- Warstwa pyArchInit z bazy danych SQLite/SpatiaLite (np. JS `pyunitastratigrafiche`, JSM, zabytki, JS negatywne) wczytuje się, a tabela atrybutów pokazuje rekordy, ale na mapie nic się nie pojawia i „Powiększ do warstwy” nie działa

**Przyczyna**:
- Indeks przestrzenny (R*Tree) warstwy nie jest aktualny: jego wyzwalacze zostały utracone, gdy tabela była tworzona od nowa (np. przez stare skrypty aktualizacji schematu), albo dane zaimportowano z ich pominięciem
- QGIS wybiera obiekty do narysowania za pomocą tego indeksu, więc pozostają one niewidoczne
- Dotyczy to także baz danych utworzonych z szablonu SQLite między październikiem 2025 a wrześniem 2026

**Rozwiązanie (automatyczne)**:
- Przy połączeniu z bazą danych SQLite pyArchInit sprawdza wszystkie indeksy przestrzenne (kilka chwil; jeśli baza danych jest zdrowa, niczego nie zapisuje) i automatycznie odbudowuje uszkodzone
- Od wersji 5.13.16-alpha ta sama kontrola naprawia także **widoki przestrzenne** (`pyarchinit_us_view`, `pyarchinit_quote_view`, struktury, zabytki, widoki UT itd.):
  - każdy widok zostaje powiązany z ROWID swojej tabeli geometrycznej
  - rejestracje widoków, które już nie istnieją, są usuwane
  - brakujące widoki standardowe są tworzone ponownie
  - widoki UT są rejestrowane jako widoki przestrzenne
  - tabele geometryczne bez indeksu przestrzennego otrzymują go: jest to potrzebne, gdy GDAL dostarczony z QGIS nie ma funkcji SpatiaLite (np. QGIS w systemie macOS), gdzie bez indeksu te warstwy niczego nie rysowały
- Przed jakąkolwiek zmianą zapisuje JEDNĄ kopię zapasową obok bazy danych: `<database>.sqlite.pre_spatial_index_repair_<data-ora UTC>`
- Wynik jest zapisywany w panelu dziennika QGIS (Widok → Panele → Komunikaty, zakładka „PyArchInit”)

**Co zrobić**:
- Niczego nie trzeba uruchamiać ręcznie: kontrola startuje automatycznie przy PIERWSZYM połączeniu z każdą bazą danych w każdej sesji QGIS (a więc po aktualizacji wtyczki lub po ponownym uruchomieniu QGIS)
- Jeśli warstwy były już wczytane, usuń je i dodaj ponownie (albo otwórz ponownie projekt) po naprawie
- Jeśli dziennik „PyArchInit” zgłasza, że indeks NIE został naprawiony (np. nie da się wczytać SpatiaLite), usuń przyczynę i uruchom ponownie QGIS: kontrola jest powtarzana tylko w nowej sesji
- Plik kopii zapasowej można usunąć po sprawdzeniu warstw
- Aby powtórzyć kontrolę (np. po przywróceniu kopii zapasowej), uruchom ponownie QGIS
- Uwaga: w `inventario_materiali_view` punkt stanowiska jest powtarzany dla każdego zabytku, więc „Identyfikuj” na tym punkcie pokazuje jeden z zabytków

## Źródła

### Pliki źródłowe
- `modules/gis/pyarchinit_pyqgis.py` - Integracja GIS
- `tabs/Sam_Segmentation_Dialog.py` - Okno SAM: grupy, tryby, miejsce docelowe
- `modules/utility/sam_environment.py` - Osobne środowisko Pythona, pakiety i wagi
- `modules/gis/sam_raster_source.py` - Obraz do segmentacji (przycięcie GDAL lub renderowanie widoku) i georeferencja
- `modules/gis/sam_map_tools.py` - Narzędzia mapy dla punktów, prostokąta i poligonu
- `scripts/sam_worker.py` - Proces roboczy poza QGIS: SAM 2.1, YOLOE, Replicate, Roboflow

### Warstwy
- `pyunitastratigrafiche` - JS warstw (depozytów)
- `pyunitastratigrafiche_usm` - JS murów
- `pyarchinit_quote` - Rzędne

---

## Samouczek wideo

### Integracja GIS
`[Placeholder: video_gis_integration.mp4]`

**Zawartość**:
- Predefiniowane warstwy
- Wyświetlanie JS
- Stylizacja i etykiety
- Eksport kartograficzny

**Przewidywany czas trwania**: 15–18 minut

### Segmentacja SAM
`[Placeholder: video_sam_segmentation.mp4]`

**Zawartość**:
- Konfiguracja SAM
- Tryby segmentacji
- Obróbka końcowa
- Dobre praktyki

**Przewidywany czas trwania**: 12–15 minut

---

*Ostatnia aktualizacja: październik 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_image_classification_animation.html)
