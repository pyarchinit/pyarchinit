# Tutorial 36: Eksport Extended Matrix i most s3dgraphy

## Wprowadzenie

Od wersji **5.2.0-alpha** PyArchInit zawiera **dwukierunkowy most** do biblioteki **s3dgraphy** (model danych Extended Matrix autorstwa Emanuela Demetrescu). Most pozwala:

- **Eksportować** diagram stratygraficzny jako Extended Matrix do pliku **em.json**, formatu otwieranego przez EMStudio (dawny eksport GraphML został wycofany)
- **Ponownie importować** zmiany wprowadzone w yEd (przeniesienia JS między okresami/grupami), aktualizując bazę danych SQL pyarchinit
- **Dołączać paradane** (Author / License / Embargo) na poziomie stanowiska
- **Grupować** JS według wymiaru (struktura, obszar, działalność, sektor, pomieszczenie, sondaż, quad_par lub grupy ad hoc)

Bieżący tag: `narrativa-3d-rifiniture-5.13.133-alpha` (2026-10-17).

---

## 1. Wymagania wstępne

- Baza danych SQLite/Spatialite **lub PostgreSQL/PostGIS**: eksport do em.json działa tak samo na obu silnikach (używane jest połączenie projektu; `export_site` przyjmuje `sqlite://` i `postgresql://`)
- Migracja **Phase 1 node_uuid** stosowana automatycznie przy otwarciu bazy
- **EMStudio** do otwierania em.json (instalujesz go z **Extended Matrix → Zainstaluj EMStudio…**) albo panel **Pokaż macierz…** w QGIS, który niczego więcej nie potrzebuje. **yEd** (https://www.yworks.com/products/yed) jest potrzebny tylko wtedy, gdy importujesz narysowane w nim pliki GraphML (§5)

> ⚠️ W bazach sprzed 5.2.0-alpha migracja może wymagać ponownego uruchomienia QGIS.

---

## 2. Eksportuj Extended Matrix (zielony przycisk)

### 2.1 Otwieranie okna

1. Otwórz **Kartę JS** wybranego stanowiska
2. Kliknij zielony przycisk **„Eksportuj Extended Matrix”** (pod zakładką Relacje)

### 2.2 Zakładka „Export”

U góry okna opisano, do czego służy każdy format. Okno zawiera:

- **Formaty**: **DOT (Graphviz) — macierz Harrisa** i **em.json (Extended Matrix, dla EMStudio)**, zaznaczone domyślnie, oraz opcjonalną **Macierz według faz (analiza chronologiczna)**. GraphML nie jest już eksportowany: JSON z tego okna **to em.json**, ten sam plik, który tworzy menu **Extended Matrix → Eksportuj stanowisko do em.json…** — ten sam projektor, ta sama symbolika.
- **Opcje**: **Sprawdź sekwencję stratygraficzną i zgłoś problemy**. To jedyna pozostała opcja i rzeczywiście jest odczytywana: po odznaczeniu kontrola nie jest wykonywana. Dwa dawne pola, które dotyczyły yEd (podpowiedzi automatycznego układu, kolory według okresu), zniknęły razem z eksportem GraphML.
- **Extended Matrix**: cztery przyciski obok eksportu — **Otwórz w EMStudio** i **Pokaż macierz** (aktywują się po udanym eksporcie em.json; drugi rysuje macierz w QGIS, bez EMStudio), **Przekaż do pokoju…** i **Otwórz pokój**. To te same pozycje co w menu pyArchInit, pod ręką.

Po naciśnięciu **Eksportuj** zostaniesz poproszony o **folder docelowy**.

Autorami, licencjami, embargiem i grupami zarządzasz w oknie **„Manage paradata”** (§3).

### 2.2.1 Sondaże: jeden graf dla całego stanowiska

Od wersji **5.13.109-alpha** em.json zawiera **jeden graf** z jednostkami ze wszystkich sondaży: nie ma tu nic do wybierania. Okno „Eksportuj Extended Matrix” nie ma już grupy „Sondaże”, a pozycje menu **Eksportuj stanowisko do em.json…** i **Pokaż macierz…** pytają tylko o stanowisko.

Sondaż to pole **Sondaż** w karcie JS: pozostaje polem jak każde inne, którego można użyć jako wymiaru do grupowania jednostek (`saggio`, §4) i które trafia do *briefingu* narracji (§10.4), ale nie dzieli już pliku. Plik wyeksportowany w poprzednich wersjach (do 5.13.108-alpha), z jednym grafem na sondaż, nadal otwiera się w panelu macierzy (§10.8).

### 2.3 Kliknij „Eksportuj”

Pliki, które powstają, zależnie od zaznaczonych formatów:
- `<sito>.em.json` — Extended Matrix, do otwarcia w EMStudio lub przekazania do pokoju
- `Extended_Matrix_<sito>[_<area>].dot` — Graphviz DOT, dla klasycznej macierzy Harrisa
- `Extended_Matrix_<sito>[_<area>]_phased.json` — widok według epok

> **Miejsca podróżują w em.json.** Miejsce stanowiska, łańcuch toponimów oraz grupy obszarów, sektorów, sondaży i pomieszczeń wychodzą razem z jednostkami, połączone krawędziami `is_in_location` (§4).

Podsumowanie końcowe wymienia pliki, a dla em.json podaje, **ile węzłów i ile krawędzi** wyeksportowano, wraz z ewentualnymi ostrzeżeniami.

> **Od 5.13.122-alpha em.json jest czystszy.** Każda jednostka ma **tylko jedną** krawędź do epoki, w której powstaje (wcześniej miała dwie identyczne: biblioteka dodawała swoją po tym, jak już podpięła krawędź importera); **opis** węzła to definicja stratygraficzna lub — jeśli jest pusta — opis z karty (wcześniej pojawiało się słowo „None”); graf ma **nazwę**, czyli nazwę stanowiska (wcześniej EMStudio otwierał go jako „Untitled”); jednostka, która przetrwała do epoki późniejszej, ma krawędź `survive_in_epoch` do **każdej** epoki pośredniej, nie tylko do ostatniej. Dla stanowiska pochodzącego z em.json z EMStudio zobacz także §5.0, „em.json zostaje zapamiętany”.

> **GraphML nie jest już eksportowany**: macierz ogląda się i waliduje w EMStudio, który czyta em.json. Pasy czasowe (swimlane) dawnego GraphML zniknęły razem z nim. GraphML pozostaje tylko na **wejściu**, dla plików narysowanych w yEd (§5).

---

## 3. Okno „Manage paradata” (4 zakładki)

### 3.1 Otwieranie
Kliknij przycisk **„Manage paradata”** w karcie JS (obok zielonego przycisku eksportu).

### 3.2 Cztery zakładki

| Zakładka | Zawartość | Generowany plik |
|---|---|---|
| **Authors** | Dodaj autorów (imię i nazwisko + ORCID + rola) | `paradata_<sito>.graphml` |
| **Licenses** | Licencja zbioru danych (np. CC-BY-NC-4.0 + URL) | jw. |
| **Embargoes** | Daty embarga + uzasadnienie | jw. |
| **Groups** | Grupy ad hoc (nazwa + wybór JS członkowskich) | `groups_<sito>.graphml` |

Pliki są zapisywane obok bazy SQLite i można je **wersjonować w Git**.

---

## 4. Wymiary i typy grup w em.json

em.json eksportowany przez pyArchInit zawiera **grupy miejsc** (`LocationNodeGroup`) z karty JS, rozróżniane typem `kind`: `toponym` — łańcuch państwo → region → prowincja → gmina oraz miejsce stanowiska (§4.1); `study` — **obszary**, **sektory** i **sondaże**; `functional` — **pomieszczenia**. Każda jednostka jest połączona z grupami, do których należy, krawędziami `is_in_location`; identyfikator grupy mówi, z jakiego pola pochodzi (na przykład `loc::area::study::1`). Plik nie zawiera kolorów: decyduje o nich program, który go czyta — EMStudio swoim stylem, a panel macierzy w QGIS regułami wizualnymi biblioteki s3dgraphy. Dawny eksport GraphML kolorował grupy według wymiaru: ta paleta odeszła razem z nim. Biblioteka potrafi też grupować według **struktury**, **działalności**, **aru (kwadratu siatki)** i według grup ad hoc, z jedną przynależnością główną i pozostałymi drugorzędnymi (`is_primary`): pyArchInit dziś o to nie prosi, a w pliku ten atrybut pojawia się tylko na krawędziach łańcucha toponimów i zawsze ma wartość fałsz.

### 4.1 Łańcuch toponym (5.6.0-alpha)

Pola `site_table.{nazione, regione, provincia, comune}` są automatycznie emitowane jako rekurencyjny łańcuch `LocationNodeGroup(kind="toponym")` (rodzic: państwo → region → prowincja → gmina). Puste poziomy administracyjne są pomijane bez przerywania łańcucha. Deduplikacja między stanowiskami gwarantuje, że ta sama gmina występująca w 2 stanowiskach staje się w em.json **jednym wspólnym węzłem**.

---

## 4.2 Przynależność wielowymiarowa (5.6.0-alpha)

Jednostka może należeć jednocześnie do kilku grup — obszaru, sektora, sondażu, pomieszczenia, a do tego do miejsca stanowiska — i w pliku ma po jednej krawędzi `is_in_location` do każdej z nich, wszystkie na równych prawach. Przykład: JS z `area=1`, `settore=1` i `ambient=Ambiente 3` ma trzy krawędzie: do „1” (obszar, `study`), do „1” (sektor, `study`) i do „Ambiente 3” (`functional`), oraz krawędź do miejsca stanowiska, od którego biegnie w górę łańcuch toponimów. Rozróżnienie między przynależnością główną a drugorzędną (`is_primary`, ze `struttura` na pierwszym miejscu i `toponym` nigdy niegłównym) należy do modelu biblioteki, dla tych, którzy proszą ją o grupy według wymiaru: w em.json z pyArchInit go nie ma.

---

## 5. Round-trip (zakładka Import)

> **Co można importować**: zakładka Import czyta teraz także **em.json** — z EMStudio lub z węzła StratiGraph — i wybiera czytnik na podstawie rozszerzenia pliku; plik `.graphml` z yEd jest nadal akceptowany dla starszych plików. Poniższa procedura, czyli przenoszenie JS między grupami, dotyczy ścieżki yEd/GraphML.

### 5.0 Importowanie em.json z EMStudio (także do pustej bazy danych)

em.json zapisany przez **EMStudio** (a nie przez pyArchInit) można zaimportować do bazy danych pyArchInit **nawet wtedy, gdy baza jest pusta** (od 5.13.121-alpha): stanowisko, okresy, karty, relacje i media powstają z pliku, bez konieczności wcześniejszego tworzenia jakiegokolwiek stanowiska.

1. Otwórz menu **Wtyczki → pyArchInit - Archaeological GIS Tools** i wybierz pozycję **Extended Matrix → Importuj em.json…**: okno Extended Matrix otwiera się od razu na zakładce **Import**, nawet jeśli w bazie nie ma żadnego stanowiska. Z karty JS dojdziesz do tego samego miejsca: zielony przycisk **Eksportuj Extended Matrix** bez wybranego stanowiska otwiera to samo okno na zakładce Import, zamiast się zatrzymać (**eksport** natomiast nadal wymaga stanowiska).
2. Naciśnij **Browse…** i wybierz em.json.
3. Sprawdź pole **Stanowisko docelowe:**. Jeśli jest puste — tak jest w bazie bez stanowisk — proponowana jest nazwa grafu zapisana w em.json (na przykład „Temple”), a jeśli jej brak, nazwa pliku bez „.em.json”; możesz ją zmienić. Jeśli natomiast pole pokazuje już stanowisko (w bazie, która je ma: to z karty JS, od której zacząłeś, albo — z menu — pierwsze alfabetycznie), żadna nazwa nie jest proponowana: wpisz nazwę nowego stanowiska lub wybierz to, do którego chcesz importować. Pod spodem są dwa pola wyboru, domyślnie zaznaczone: **Utwórz brakujące okresy, jeśli ich nie ma** (jeśli je odznaczysz, a stanowisko nie ma już okresów z pliku, import zatrzyma się z błędem „MissingEpochError”) oraz **Importuj także przywołane media (obrazy, wideo, 3D, dokumenty)**. Niżej jest opcjonalne pole **Folder plików** z przyciskiem **Przeglądaj…**: przydaje się, gdy em.json został skopiowany sam, z dala od plików, do których się odwołuje — wskaż folder projektu EMStudio (ten z `EM/`, `DosCo`, `proxies`, `RB`…).
4. Naciśnij **Podgląd**: niczego nie zapisuje, a podaje, ile kart jest nowych, zaktualizowanych i niezmienionych, ile okresów jest nowych oraz — w wykazie — ile kart jakiego typu, ile węzłów pliku nie staje się kartami i ile jednostek ma swój **proxy 3D** (od 5.13.124-alpha; dla TempluMare „65 jednostek na 112 ma swój proxy 3D.”: tych samych 65, które pokazuje EMStudio, liczący 114 jednostek, bo uwzględnia także 2 węzły ciągłości).
5. Naciśnij **Zastosuj** (aktywny po podglądzie): importuje i pokazuje to samo podsumowanie oraz podsumowanie mediów.

Co się dzieje, w skrócie:

- **Co staje się kartą.** Tylko jednostki, których typ pyArchInit zna (US, USM, USD, USVs, USVn, serUSVn, SF, VSF, RSF, USN, USNt…), oraz paradane: właściwości (`property`), ekstraktory (`Extractor`), kombinatory (`Combinar`) i dokumenty (`DOC`). Zasoby, pliki, modele 3D, kształty semantyczne, procesy cyfrowego bliźniaka, grupy, epoki i narracja **nie** stają się kartami: przed 5.13.121-alpha wszystkie stawały się „US”.
- **Nazwy (pole JS).** Nazwa węzła bez prefiksu typu: USV105 → 105, D.05 → 05, D.05.02 → 05.02. Właściwości o tej samej nazwie (na przykład „height”, które występuje przy wielu jednostkach) dostają w nawiasie nazwę jednostki, do której należą: „height (105)”. Jeśli dwa różne typy dałyby ten sam numer — kombinator „C.10” i dokument „D.10”, JS „SU002” i USD „USD002” — silniejszy typ (JS, potem inne jednostki, potem dokumenty, ekstraktory, kombinatory) zachowuje numer, a drugi zachowuje pełną nazwę z EMStudio („C.10”, „USD002”), dzięki czemu relacje się nie mylą.
- **Relacje.** Między dwiema JS/JSM są to zwykłe relacje pyArchInit («Copre» (przykrywa), «Taglia» (przecina)…), a „następuje po” (`is_after`: jednostka jest młodsza od drugiej, bez stwierdzania, że się z nią styka) zapisuje się strzałką `>` (`A > B`: A jest młodsza od B), zarówno między dwiema JS, jak i między wszystkimi innymi typami: do 5.13.130-alpha między dwiema JS stawała się «Copre» (przykrywa), czyli kontaktem fizycznym, którego plik nie stwierdza, a eksport zamieniał ją z powrotem na `overlies` (dziewięć `is_after` w TempluMare). Między jednostkami różnych typów relacje fizyczne zapisuje się w pełnym brzmieniu («Taglia», «Si appoggia a» (opiera się o)), a łańcuch paradanych — jednostka → właściwość → ekstraktor lub kombinator → dokument, oraz zabytek „część” zabytku wirtualnego — za pomocą `>>`. Okresy, działalności, grupy i zasoby nie są relacjami. Przy eksporcie te znaki znów stają się krawędziami Extended Matrix (`is_after`, `has_property`, `has_data_provenance`, `extracted_from`, `combines`, `is_part_of`). Każda relacja jest zapisana na **obu** kartach, odwrócona na drugiej — «Copre»/«Coperto da», «Taglia»/«Tagliato da», `>`/`<`, `>>`/`<<` — tak jak wymaga tego weryfikacja relacji w karcie JS; karta bez relacji ma pustą listę, a nie puste pole. Przed 5.13.125-alpha weryfikacja zgłaszała „malformed node or string: None” i „Nie znaleziono relacji odwrotnej”.
- **Działalność i opis.** Działalność węzła (grupa ActivityNodeGroup) trafia do pola **Działalność** karty; opis węzła do pola **Opis**.
- **Periodyzacja.** Epoki EMStudio, które mają tylko nazwę i daty, są odnajdywane po nazwie w periodyzacji stanowiska; te, których nie ma, stają się nowymi okresami, od najstarszego, numerowanymi po ostatnim okresie stanowiska, w fazie 1, z datami początku i końca oraz nazwą jako datowaniem rozszerzonym. Każda jednostka dostaje okres i fazę początkową z epoki, w której powstaje, a końcową z ostatniej epoki, w której przetrwała (lub takie same jak początkowe). Okresy bez **kodu okresu** otrzymują go kolejno, 1, 2, 3…, w porządku okresu i fazy; każda jednostka dostaje **datowanie** swojego okresu początkowego i **kod okresu** w postaci, w jakiej zapisuje go „Utwórz kod okresu” (na przykład 1/2/3 dla jednostki istniejącej od okresu 1 do 3), jeśli jeszcze ich nie ma (od 5.13.125-alpha).
- **Karta stanowiska.** Jeśli stanowisko nie istnieje, zostaje utworzone. **Definicją** jest obiekt, o którym mówi badanie, jeśli em.json go deklaruje, w przeciwnym razie nazwa grafu (dla TempluMare „Temple”); **państwo, region, prowincja i gmina** pochodzą z łańcucha miejsc em.json, jeśli istnieje. Wszystkie pięć trafia także do **tezaurusa** (karta stanowiska, kody 1.1–1.5), z którego karta stanowiska je odczytuje. Opis pochodzi z grafu: nazwa, kod, autorzy i położenie (EPSG i punkt początkowy). Jeśli stanowisko już istnieje, wypełniane jest tylko to, co puste, a definicja „Extended Matrix”, zapisywana przez wersje sprzed 5.13.125-alpha, zostaje zastąpiona.
- **Media.** Podążając za powiązaniami em.json — karta → zasób → plik, karta → model 3D → zasób → plik oraz url dokumentu lub ekstraktora — przywołane pliki stają się mediami karty. Są wyszukiwane tak, jak szuka ich EMStudio: w folderze em.json i w drzewie jego projektu EM (`EM/`, `EM/DosCo`, `EM/proxies`, `RB`, `RM`, `SB`), a także w **Folderze plików**, jeśli go wskazałeś. Uwzględniane są obrazy, wideo, modele 3D (także **GLB** i **GLTF**) i dokumenty (**PDF, Word, Excel, ODT, ODS, RTF, CSV, TXT**). Medium wskazuje **plik oryginalny**, tak jak media dodane z karty; miniatura i kopia trafiają do folderów **Thumbnail path** i **Image resize** z konfiguracji (tutorial 01): modele 3D mają swój widok, pliki PDF pierwszą stronę, pozostałe dokumenty ikonę z typem. **Proxy 3D** jednostki — w grafie znajduje się przy jej właściwości „geometry” — trafia do karty jednostki. Jeśli właściwość jest wspólna dla kilku jednostek — USV dziedzicząca geometrię JS, którą uzupełnia — proxy trafia do jednostki, która ją utworzyła, tak jak w EMStudio (przed 5.13.124-alpha trafiało do pierwszej jednostki znalezionej w pliku). Podsumowanie podaje, ile mediów jest nowych i jakiego typu, ile już było, ile miniatur, ile przywołanych plików nie znaleziono (z radą, by wskazać folder projektu), ile kopii jest pustych (symbole zastępcze z chmury, do ponownego pobrania), ile odwołań zewnętrznych (sieć WWW, sieć lokalna, chmura) pozostaje adresami oraz które pliki nie są mediami (`.blend`, `.mtl`, `.zip`…). Plik zarchiwizowany w buckecie, który ma także kopię na dysku (w em.json kilka adresów dla tego samego zasobu), jest importowany z kopii na dysku; przed 5.13.124-alpha pozostawał odwołaniem zewnętrznym. Drugi import niczego nie duplikuje. Przed 5.13.122-alpha pliki były kopiowane do głównego folderu pyArchInit, GLB nie miały miniatury (a karta ich nie pokazywała), proxy były przy właściwości zamiast przy jednostce, a pliki PDF były pomijane. Od 5.13.127-alpha widoki modeli 3D są rysowane wszystkie razem w osobnym procesie Pythona, poza QGIS: wcześniej na macOS QGIS zamykał się sam przy zamykaniu podsumowania importu.
- **Ponowny import.** Ponowne zaimportowanie tego samego pliku nie duplikuje ani okresów, ani kart: te już obecne są oznaczane jako „niezmienione” lub „zaktualizowane”, a tam, gdzie baza i plik się różnią, wygrywa plik (podsumowanie liczy je jako „konflikty”). Podgląd liczy jako „zaktualizowane” także karty, do których import dodaje relacje, datowanie lub kod okresu (wcześniej były „niezmienione”). Ponowny import em.json do bazy zaimportowanej przed 5.13.125-alpha naprawia ją: definicję stanowiska, relacje na obu kartach, datowanie i kody okresów.
- **em.json zostaje zapamiętany.** pyArchInit przechowuje w swoich tabelach jednostki, paradane, relacje i epoki; cała reszta grafu — zasoby, pliki, modele, kształty semantyczne, procesy cyfrowego bliźniaka, grupy paradanych i działalności, autorzy, licencje, narracja — wraz z tytułem, **kodem badania** (na przykład GT16: to prefiks, za pomocą którego Blender ponownie podpina proxy), georeferencją (EPSG i przesunięcia) oraz nazwami z EMStudio, jest zapamiętywana przy imporcie (tabela `pyarchinit_em_sources`, jeden wiersz na stanowisko; wygrywa ostatni import). Przy **eksporcie** em.json stanowiska wszystko to wraca: oryginalne nazwy (SU006, D.07.08, height…) dla kart, które nadal mają numer nadany przy imporcie — karta przemianowana w pyArchInit zachowuje nową nazwę — dane węzłów (na przykład właściwość „geometry” z jej kształtem, na podstawie której EMStudio liczy proxy) oraz węzły niebędące kartami z ich krawędziami, podpięte do kart, które nadal istnieją: gałąź, która została bez karty (na przykład kształt usuniętej właściwości), nie wraca. Relacje, okresy i opisy zawsze pochodzą z bazy danych. Komunikat na końcu eksportu mówi, ile wróciło, na przykład „Z zaimportowanego em.json wraca 851 nazw, 1090 węzłów i 1969 krawędzi, kod badania GT16.”. Sprawdzone na TempluMare_v3.2 (1946 węzłów): żadna nazwa ani opis nie różnią się od oryginału, a w EMStudio 65 jednostek na 114 ma proxy i 2 epoki na 3 mają model, tak jak w oryginale. Różnią się nadal 9 relacji „następuje po” między dwiema JS, które pyArchInit zapisuje jako «Copre», oraz grupy miejsc stanowiska i obszaru z badaniem, które pyArchInit dodaje.
- **Karty DOC.** Od 5.19.3-alpha plik dokumentu powstałego w EMStudio trafia także do `doc_usv`, jak wymaga s3dgraphy dla karty DOC; wyzwalacze pyArchInit przenoszą go do `d_interpretativa`. Wcześniej pozostawał pusty przy imporcie i wypełniał się dopiero po powrocie z pokoju, a porównanie zgłaszało 37 różniących się kart TempluMare.
- **Gdzie jest stanowisko.** Od 5.19.4-alpha em.json stanowiska powstałego w pyArchInit podaje jego układ odniesienia (układ warstw GIS, jeśli jest metryczny) oraz punkt początkowy w środku jego rysunków, zaokrąglony do 10 m. Bez tego EMStudio wymieniał plany pokoju, ale nie rysował ich w widoku Space. em.json, który już to podaje (TempluMare, z EMStudio), pozostaje bez zmian.

### 5.0.1 Eksport projektu EM dla EMStudio razem z jego plikami

Od **5.13.131-alpha**. em.json, który pyArchInit zapisuje w `pyarchinit_EM_folder`, zawiera ścieżki plików (`proxies/SU002.glb`, `DosCo/D.05 ….pdf`, `../RB/…`), ale nie same pliki: otwarty stamtąd EMStudio nie znajduje ani proxy, ani dokumentów. Pozycja menu **Extended Matrix → Eksportuj projekt EM dla EMStudio…** tworzy folder kompletnego projektu EM, ze standardowym drzewem biblioteki s3dgraphy — tym, w którym EMStudio szuka plików:

```
<progetto>/
  EM/            em.json
    DosCo/       dokumenty (D.01, D.02.03 …)
    proxies/     proxy 3D jednostek (<unità>.glb)
  RB/            pomiar (LOD0, LOD1 …, tekstury, kafle)
  SB/            modele wyprowadzone ze źródeł
  RM/            modele reprezentacji
```

1. Wybierz **stanowisko**.
2. Wybierz **folder projektu**. Jeśli jest pusty albo jest już projektem EM (ma folder `EM/` lub jest jego folderem `EM/`), to on jest projektem; w przeciwnym razie — Pulpit, folder z innymi plikami — pyArchInit tworzy w nim nowy folder z nazwą stanowiska (na przykład `Temple/`). Wybrany folder jest zapamiętywany na następny raz.
3. pyArchInit eksportuje stanowisko tak jak **Eksportuj stanowisko do em.json…** — do folderu roboczego `pyarchinit_EM_folder`, a więc z narracją przygotowaną w panelu (§10.8) — i kopiuje em.json do `EM/`. Następnie kopiuje obok niego, pod ścieżkę zapisaną w em.json, **każdy przywołany plik znany bazie danych**: media zaimportowane razem z em.json (§5.0). Plik przywołany samą nazwą — url dokumentów i ekstraktorów, które EMStudio bierze z `DosCo` — trafia do `EM/DosCo/`. Jeśli oryginał jest niedostępny (odłączony dysk zewnętrzny), plik jest brany z folderu **Image resize**, gdy znajduje się tam ten sam plik (modele 3D i pliki PDF, skopiowane bez zmian); obraz nie: tam jest pomniejszony do PNG, więc nie jest już przywołanym plikiem. Pasek postępu liczy pliki.
4. Podsumowanie podaje, ile plików skopiowano i ile już było, **ile zasobów em.json EMStudio znajduje w projekcie** — liczy je resolver biblioteki, ten sam, którego używa EMStudio — pliki przywołane, których baza nie ma, według folderów, do ręcznego skopiowania z oryginalnego projektu, oraz skopiowane pliki, których **sha256** nie zgadza się z zapisanym w em.json. **Pokaż szczegóły…** wymienia je po kolei. Przyciski: **Otwórz w EMStudio** (otwiera em.json projektu), **Otwórz folder**, **Zamknij**.

Ponowny eksport do tego samego folderu nie kopiuje ponownie tego, co już jest, i **nie nadpisuje pliku projektu różniącego się** od pliku z bazy (może to być praca wykonana w EMStudio): podsumowanie to podaje („pozostawione bez zmian”); aby go zastąpić, usuń go i wyeksportuj ponownie. Poprzedni em.json, jeśli jest inny, zostaje obok jako `<sito>.em.json.bak`.

Na TempluMare (baza z importu opisanego w §5.0, z odłączonym dyskiem zewnętrznym): skopiowano 96 plików (238,7 MB: 65 proxy i 31 dokumentów, wszystkie z sha256 zapisanym w em.json); EMStudio znajduje w projekcie 96 z 536 zasobów; do ręcznego skopiowania pozostaje 343 plików, których baza nigdy nie miała — pomiar z `RB/` (158) i modele z `SB/` (175), które nie są mediami, w tym pliki `.blend` — oraz 10 zdjęć JPG z `DosCo`, które przy podłączonym dysku kopiują się z oryginałów.

### 5.0.2 Plany i widoki z modeli 3D

Od **5.13.134-alpha**. em.json z EMStudio nie zawiera geometrii GIS wykopalisk, ale ma **proxy 3D** jednostek (`EM/proxies/<unità>.glb`) i **położenie** sceny: EPSG i przesunięcia. Jeśli na zakładce **Import** włączysz pole **Wyprowadź plany i widoki z modeli 3D** (pod **Folderem plików**, domyślnie wyłączone), import wyprowadza z proxy dwie rzeczy.

- **Plan każdej jednostki**, w warstwie `pyunitastratigrafiche` („JS poziome”), w układzie em.json. To cień modelu widziany z góry, z otworami, uproszczony do 1 cm.
- **Rysunki pionowe**, w warstwie `pyunitastratigrafiche_usm` („JS pionowe”). Są to **widoki stanowiska** od północy, wschodu, południa i zachodu, ze wszystkimi jednostkami widocznymi z danej strony, oraz **widok każdej jednostki**. Jednostkę ogląda się od frontu jej dłuższego boku, od strony środka wykopu; jednostkę prawie kwadratową ogląda się od środka.

Rysunki pionowe są we współrzędnych rysunku: **X = metry wzdłuż widoku, Y = rzędna**. Leżą jeden obok drugiego, w odstępach 10 m. W widoku północnym patrzący stoi na północy, więc wschód jest po lewej.

1. Włącz pole. Przycisk **Wybierz…** otwiera okno **Geometrie z modeli 3D**, zawierające:
    - położenie odczytane z em.json;
    - **Przesunięcie Z** z wynikającymi z niego rzędnymi, aktualizowanymi w trakcie zmiany;
    - pola **Północ**, **Wschód**, **Południe**, **Zachód** dla widoków stanowiska;
    - tabelę jednostek z proxy, z kolumnami **Plan**, **Widok** i **Stan**. Stan może być: ok, nie znaleziono pliku, nieobsługiwany format, za duży, używa 3D innej jednostki, ma już plan lub rysunek pionowy wykonany ręcznie.

    **Wszystkie** i **Żadna** zaznaczają i odznaczają pola; **Potwierdź** zachowuje wybór. Jeśli nie otworzysz okna, obowiązuje wybór domyślny: wszystkie jednostki z czytelnym proxy, z planem i widokiem, z wyjątkiem tych, które mają już rysunek ręczny; cztery strony; przesunięcie Z z em.json.
2. **Podgląd** dodaje wiersz „Z 3D: … planów, … widoków stanowiska, … widoków jednostek (obliczane przy Zastosuj)”.
3. **Zastosuj** zapisuje karty, potem media, potem rysunki, z paskiem postępu. Podsumowanie dodaje wiersz „Z 3D: …” z pominiętymi jednostkami i powodem, w tym tymi, których modelu nie znaleziono lub nie da się odczytać.

**Układ odniesienia bazy danych.** Jeśli są geometrie do zapisania, pyArchInit przed zapisaniem czegokolwiek porównuje układ obu warstw z układem em.json:

| Warstwa bazy danych | Co się dzieje |
|---|---|
| ten sam EPSG co em.json | importuje |
| inny układ metryczny (na przykład 3004) | pyta „Przekonwertować plany do EPSG:3004 bazy danych?”, z przyciskami **Konwertuj** lub **Anuluj**. Widoki nigdy nie są konwertowane: są we współrzędnych rysunku |
| w stopniach (4326) lub bez układu (-1) | zatrzymuje się: utwórz bazę danych od nowa w układzie em.json albo odznacz pole i importuj tylko karty. Komunikat mówi, która warstwa się nie nadaje: jeśli tylko warstwa rysunków pionowych, możesz też wyłączyć widoki i strony w **Wybierz…** i importować same plany (i odwrotnie) |
| wycofany kod EPSG (TempluMare: 31700) | selektor QGIS go nie pokazuje: utwórz bazę w aktualnym kodzie (31700 → 3844, ten sam Stereo 70), a pyArchInit przekonwertuje. Komunikat o zatrzymaniu od 5.19.3-alpha proponuje aktualny kod; konwersja nie przesuwa współrzędnych (0,00 m na TempluMare) |

Anulowanie lub zatrzymanie pozostawiają bazę danych bez zmian. Bez zaznaczonego pola lub bez proxy do użycia nie ma żadnej kontroli i importowane są tylko karty, jak wcześniej.

**Dokumenty i powiązania.** Każdy rysunek jest dokumentem w karcie **Dokumentacja**, typu **Plan** lub **Widok** (pozycje tezaurusa w języku wtyczki; po włosku Planimetria i Prospetto), z nazwą kodową:
- `3D-PLA` dla planu;
- `3D-PRO-N`, `3D-PRO-E`, `3D-PRO-S`, `3D-PRO-W` dla stron stanowiska;
- `3D-PRO-<tipo><US>` dla jednostki, na przykład `3D-PRO-US002`.

Ten sam typ i ta sama nazwa są w poligonach (`tipo_doc`, `nome_doc`) i na liście **Dokumentacja** karty JS. Dzięki temu z karty Dokumentacja dokument wczytuje swoje „JS poziome” lub „JS pionowe”, a w karcie JS wiersz dokumentu robi to samo. Każdy poligon ma rysownika „pyArchInit 3D”, plik proxy w polu **rilievo originale** (pomiar oryginalny) i centroid w polu **coord**.

**Ponowny import.** Nowy import z włączonym polem zastępuje tylko wyprowadzone rysunki stanowiska, czyli te z rysownikiem „pyArchInit 3D” i nazwą zaczynającą się od `3D-`; rysunków wykonanych ręcznie nie dotyka. Jeśli poprawiłeś wyprowadzony poligon i chcesz go zachować, zmień mu rysownika. Aby dodać rysunki do już zaimportowanego stanowiska, wystarczy ponownie zaimportować ten sam em.json z włączonym polem: karty się nie zmieniają. em.json się nie zmienia: wyprowadzone rysunki i ich wiersze na liście Dokumentacja pozostają w pyArchInit i nie trafiają do eksportu.

**Widok USM.** Bazy SQLite utworzone z szablonu miały widok `pyarchinit_usm_view`, który pokazywał tylko jednostki typu USM. Pierwszy import zapisujący rysunki pionowe przywraca mu definicję pyArchInit, tę samą co w PostgreSQL, która pokazuje rysunki pionowe wszystkich jednostek, a podsumowanie o tym informuje. Mapa narracji (§10.10) bierze plany wszystkich jednostek z warstwy planów i nigdy nie używa wyprowadzonych widoków.

Na TempluMare, w nowej bazie w EPSG:31700 z 851 kartami, import wygenerował w około minutę:
- 65 planów: świątynia, 42 × 49 m, w okolicy X 327 285, Y 448 355;
- 4 widoki stanowiska i 64 widoki jednostek (USV105, która jest płaska, nie ma widoku);
- 69 dokumentów.

em.json każe dodać **500 m** do rzędnych 3D, więc rzędne wychodzą między 991 a 1004 m, podczas gdy świątynia leży na około 495 m. Przesunięcie Z z em.json trzeba więc sprawdzić; w oknie możesz ustawić je na 0.

### 5.0.3 Przekroje wzdłuż linii, z modeli 3D

Od **5.13.135-alpha**. Po imporcie (§5.0, z mediami albo z **Folderem plików**) linie przekrojów, które rysujesz w warstwie przekrojów (`pyarchinit_sezioni`) stanowiska, przecinają proxy 3D jednostek. Każda linia staje się **przekrojem** w warstwie rysunków pionowych `pyunitastratigrafiche_usm`, z przeciętym profilem każdej jednostki, przez którą linia przechodzi.

1. Narysuj jedną lub więcej linii w warstwie `pyarchinit_sezioni`, ze **stanowiskiem** (sito) i **id_sezione** (na przykład „A”). Linia może mieć kilka odcinków.
2. Wybierz **Extended Matrix → Przekroje z modeli 3D…** i stanowisko. Okno **Przekroje z modeli 3D** pokazuje:
    - położenie z em.json zapamiętanego przy imporcie;
    - **Przesunięcie Z** z wynikającymi z niego rzędnymi;
    - ile jednostek ma model 3D;
    - tabelę linii stanowiska: **Przetnij**, **Przekrój**, **Opis**, **Obszar**, **Odcinki**, **Długość (m)** oraz **Dokument**, którym się stanie.
3. **Przetnij** oblicza i zapisuje, z paskiem postępu; podsumowanie podaje, ile jednostek przeciął każdy przekrój, które jednostki pominięto i dlaczego, oraz linie, które miały już inny dokument.

**Jak czytać przekrój.** We współrzędnych rysunku: **X = metry wzdłuż linii od jej pierwszego punktu, Y = rzędna**. Pierwszy punkt (A) jest po lewej, więc dla linii narysowanej z zachodu na wschód patrzący stoi na południu; uwaga w dokumencie mówi, przy jakim X leży A. Kolumna **Długość (m)** jest zawsze w metrach, nawet jeśli warstwa przekrojów jest w stopniach. Profil jednostki to wszystko, co mieści się w jej przeciętym obrysie. Przekroje leżą na lewo od widoków (ujemne X), w odstępach 10 m.

**Dokumenty i powiązania.** Każdy przekrój jest dokumentem typu **Przekrój** (pozycja tezaurusa w języku wtyczki) o nazwie `3D-SEZ-<id_sezione>`, na przykład `3D-SEZ-A`. Ten sam typ i ta sama nazwa są:
- w poligonach;
- na liście **Dokumentacja** karty JS;
- a jeśli linia nie miała jeszcze dokumentu, także w linii przekroju. Dzięki temu karta Dokumentacja wczytuje razem linię i „JS pionowe” przekroju. Linii, która ma już inny dokument, się nie rusza: podsumowanie o tym informuje.

**Ponowne wykonanie przekroju.** Ponowne uruchomienie polecenia na tej samej linii zastępuje tylko ten przekrój i zostawia go na swoim miejscu w warstwie; jeśli w międzyczasie urósł tak, że dotyka innego przekroju, trafia na lewo od wszystkich. Przesunięta linia, która nie przecina już żadnej jednostki, traci poprzedni przekrój. Jeśli zmienia się nazwa (poprawione **id_sezione** albo druga linia z tym samym id, przez co nazwy stają się `3D-SEZ-A-<gid>`), przekrój ze starą nazwą znika, a linia dostaje nową. Ponowny import em.json z planami i widokami (§5.0.2) nie dotyka przekrojów.

**Układy.** Linie są przenoszone do układu em.json, jeśli warstwa przekrojów ma inny. Jeśli warstwa nie ma układu (`-1`, jak w szablonie SQLite), współrzędne są brane tak, jak są, a podsumowanie o tym informuje. Polecenie zatrzymuje się, jeśli stanowisko nie ma zaimportowanego em.json, jeśli em.json nie mówi, gdzie jest scena, jeśli nie wybrano żadnej linii, jeśli żadna jednostka nie ma dostępnego modelu 3D (zaimportuj em.json z mediami albo podłącz dysk z proxy) lub jeśli warstwa rysunków pionowych nie jest metryczna. Jednostka, przez którą przechodzi linia, ale której model nie jest zamknięty, jest pomijana, a podsumowanie podaje „przekrój się nie zamyka (otwarty model)”.

Na TempluMare linia z zachodu na wschód przez celę przecina 21 jednostek w około 3 sekundy: mury, fundamenty, stopnie, ołtarz i dach.

Ścieżka yEd/GraphML do przenoszenia jednostek między grupami jest opisana poniżej.

Aby zmodyfikować bazę danych SQL, przenosząc JS między grupami w GraphML:

1. Otwórz GraphML w **yEd**
2. Przeciągnij JS do innej grupy i zapisz
3. Wróć do okna → zakładka **„Import”**
4. **Zaznacz** pole *"Update SQL on import (struttura/area/...)"*
5. Wczytaj zmodyfikowany GraphML

System wykonuje transakcję atomową: jeśli coś się nie powiedzie, następuje **pełne wycofanie** (rollback; baza pozostaje bez zmian). Grupy `adhoc` nigdy nie zapisują do SQL — aktualizują tylko `groups_<sito>.graphml`.

Od 5.6.0-alpha walker importu jest **rekurencyjny** i obsługuje zagnieżdżone foldery (np. łańcuch toponym `nazione > regione > provincia > comune > US`). Jeśli w grafie folderów występują cykle, zgłaszany jest wyjątek `CycleDetectedError`, a import jest przerywany z wycofaniem zmian.

---

## 6. CLI (alternatywa dla okna)

Do skryptów / przetwarzania wsadowego:

```bash
# Eksport
python scripts/s3dgraphy_sync.py export \
    --db <path> --sito <nome> --mapping pyarchinit_us_mapping \
    --output <out.graphml> --group-by struttura

# Lista grup ad hoc
python scripts/s3dgraphy_sync.py paradata list-groups \
    --db <path> --sito <nome>

# Dodaj autora
python scripts/s3dgraphy_sync.py paradata add-author \
    --db <path> --sito <nome> --name "Marco Pacifico" \
    --orcid "0000-0002-1234-5678" --role curator
```

Kody wyjścia: 0 = sukces, 1 = błąd mostu, 2 = błąd argparse.

---

## 7. Rozwiązywanie problemów

| Objaw | Przyczyna | Rozwiązanie |
|---|---|---|
| "no such column: node_uuid" | Migracja Phase 1 nie została wykonana | Uruchom ponownie QGIS, otwórz bazę ponownie |
| Pusty GraphML | Baza bez relacji / zbyt wąski filtr obszaru | Sprawdź, czy us_table.rapporti jest wypełnione |
| "i campi rapporti devono essere TESTO" (pola relacji muszą być TEKSTEM) | Wpisałeś liczbę jako integer | Pola JS/Obszar są typu **TEXT**, nie integer |
| Błędna wielkość liter w relacjach | "copre" małą literą w bazie | Używaj "Copre", "Coperto da" z wielkiej litery |
| `DeprecationWarning` dla plików 5.5.x | Starszy plik `ActivityNodeGroup + group_kind` | Projektor promuje go w pamięci do `LocationNodeGroup`. Wyeksportuj ponownie, aby zmigrować plik na dysku. |
| Wiersze swimlane pokazują bardzo długi tekst | We wcześniejszych wersjach jako etykiety używano opisu periodyzacji | Zaktualizuj wtyczkę i wyeksportuj ponownie i/lub wypełnij **Datowanie rozszerzone** krótką nazwą |
| Epoki w swimlane są w złej kolejności (np. epoka brązu nad późnym antykiem) | Wiersze są sortowane według **Chronologii początkowej**; daty p.n.e. wpisane jako liczby dodatnie (1650 zamiast -1650) są sortowane jak n.e. | W karcie periodyzacji wpisuj lata p.n.e. jako liczby ujemne i wyeksportuj ponownie. Podsumowanie eksportu pokazuje teraz ostrzeżenie "⚠️ Periodyzacja: ..." z listą okresów do poprawienia |
| EMStudio otwiera wyeksportowany em.json, ale nie znajduje proxy 3D ani dokumentów | em.json z `pyarchinit_EM_folder` zawiera ścieżki plików, a nie pliki | Eksportuj przez **Extended Matrix → Eksportuj projekt EM dla EMStudio…** (§5.0.1) i otwórz em.json projektu |

---

## 8. Dokumentacja techniczna

Szczegóły dotyczące architektury, decyzji projektowych i planu rozwoju:

- Specyfikacje: `docs/superpowers/specs/2026-05-*-design.md`
- Plany: `docs/superpowers/plans/2026-05-*.md`
- Dziennik prac: `docs/superpowers/dev-log/T5.4_PyArchInit_Dev_Log.md`

Odłożone zadania:
- **AI08-F3**: heurystyki automatycznego układu (bin-packing podgrup) — nadal odłożone
- **AI09**: mapowanie TimeBranchNodeGroup — w przyszłości
- **Phase 3**: SyncEngine + REST API — w przyszłości
- **Phase 4**: GraphDBBackend + SPARQL — w przyszłości

Ukończone:
- **AI07** (5.6.0-alpha, 2026-05-10): migracja `LocationNodeGroup` z enum `kind` + łańcuch toponym + przynależności wielowymiarowe
- **AI08-F1** (połączone z AI07): natywne zagnieżdżanie hierarchiczne dzięki `is_primary`

---

## 5. Import yEd-aware — importowanie plików graphml edytowanych zewnętrznie (5.8.x)

Od **5.8.0-alpha** most jest **dwukierunkowy także dla plików graphml utworzonych bezpośrednio w yEd** (czyli bez wcześniejszego eksportu z pyarchinit). Pyarchinit automatycznie rozpoznaje pliki graphml typu „yEd-raw” — te, które nie mają kluczy danych `pyarchinit.*` — i importuje je osobną ścieżką, która mapuje prefiks etykiety węzła → typ stratygraficzny, rozpoznaje wiersze TableNode jako okresy, przechodzi foldery grup jako wymiary archeologiczne i wybiera politykę dla krawędzi dotykających folderów.

### 5.1 Wdrożenie w 6 kamieniach milowych

| Kamień milowy | Tag | Co dodaje |
|---|---|---|
| **yE-A** | `yed-import-foundation-5.7.5-alpha` | `yed_detector.py` — flaga odmiany `yed-raw` / `pyarchinit-projected` |
| **yE-B** | `yed-import-classifier-5.7.6-alpha` | `yed_classifier.py` — enum `ClassificationKind` z 13 wartościami (US/USV/SF/VSF/RSF/DOC/COMB/PROP/...) + regex zależny od kolejności `^USVs|^USV|^USM|^US|^VSF|^RSF|^SF|^D\.|^C\.|property-keywords` |
| **yE-C** | `yed-import-parsers-5.7.7-alpha` | `yed_table_parser.py` (PeriodCandidate z wierszy TableNode) + `yed_group_walker.py` (FolderCandidate z automatycznym wymiarem z prefiksu etykiety: VA01→attivita / AR01→area / itd.) |
| **yE-D** | `yed-import-pipeline-5.8.0-alpha` | `yed_import_pipeline.py` — orkiestrator `import_yed_raw()` + 5 funkcji zapisu + `FolderEdgePolicy` (SKIP/FAN_OUT/REPRESENTATIVE/SYNTHETIC) + paradane przez `ParadataStore` + wartownik `_DryRunRollback` + DbHandle PG+SQLite |
| **yE-E** | `yed-import-dialog-5.8.2-alpha` | `gui/yed_import_dialog.py` — `YedImportDialog(QWizard)` z 5 stronami (classifier / periods / folders / policy / preview) + dataclass `YedOverrides` + zapis w pliku pobocznym `<graphml>.yed_overrides.json` |
| **yE-Closure** | `yed-import-closure-5.8.3-alpha` | Niniejsza dokumentacja + dziennik prac + CHANGELOG. |

### 5.2 Jak to działa — przebieg dla użytkownika

1. **Otwórz graphml w QGIS przez menu Import GraphML** (ta sama ścieżka co istniejący przepływ pyarchinit-projected).
2. Pyarchinit automatycznie wykrywa, że plik jest yEd-raw (brak kluczy `pyarchinit.*`) → kieruje go do nowej gałęzi zamiast do starszej.
3. Otwiera się kreator `YedImportDialog` z **5 stronami**:
   - **1/5 Classifier** — tabela z 1 wierszem na węzeł liścia. W każdym wierszu widzisz `label` + `auto_kind` (np. `us_real` / `usv_virtual` / `property`) + listę rozwijaną `user_kind` do nadpisania. Przycisk **Akceptuj auto** usuwa nadpisania (przywraca `auto_kind` w każdym wierszu).
   - **2/5 Periods** — 1 wiersz na znaleziony wiersz TableNode, z edytowalnymi kolumnami `periodo` + `fase`. Daty (`datazione_iniziale`/`finale`) pozostają puste: graphml yEd-raw nie zawiera dat.
   - **3/5 Folders** — 1 wiersz na folder grupy. Lista rozwijana dla `dimension` (attivita / area / struttura / settore / ambient / saggio / quad_par / `skip`, aby wykluczyć). `value` edytowalne (domyślnie = `auto_value` wyprowadzone z prefiksu etykiety).
   - **4/5 Rapporti policy** — 4 przyciski opcji do wyboru sposobu traktowania krawędzi dotykających folderów:
     - **SKIP** (domyślnie): odrzuca krawędzie dotykające folderów. Krawędzie liść–liść przechodzą bez zmian.
     - **FAN_OUT**: krawędź `folder_A → folder_B` rozwija się w `N×M` par liści (iloczyn kartezjański członków).
     - **REPRESENTATIVE**: używa pierwszego członka folderu jako zastępcy.
     - **SYNTHETIC**: tworzy 1 wiersz us_table na folder (`unita_tipo='VA'`, virtual activity) + przepina krawędzie przez te kotwice.
   - **5/5 Preview** — przebieg próbny `import_yed_raw(overrides=..., dry_run=True)`. Pokazuje liczniki (us / inv / period / paradata) **bez zatwierdzania**. Kliknięcie **Finish** zatwierdza, **Cancel** porzuca.
4. Po **Finish** kreator zapisuje twoje nadpisania w **pliku pobocznym JSON** `<graphml>.yed_overrides.json` obok pliku. Ponowne otwarcie tego samego graphml wczytuje plik poboczny → widzisz swoje nadpisania już zastosowane.

### 5.3 Kierowanie do miejsc docelowych

Rozdział używa `_classify_destination` (w `yed_import_pipeline.py`) do przydzielenia każdego liścia:

| ClassificationKind | Miejsce docelowe | Uwagi |
|---|---|---|
| US_REAL | `us_table` (`unita_tipo='US'`) | z etykiety `^US\d+` |
| US_MASONRY | `us_table` (`unita_tipo='USM'`) | z `^USM|USR|USS` |
| US_DOCUMENTARY | `us_table` (`unita_tipo='USD'`) | z `^USD\d+` |
| USV_VIRTUAL | `us_table` (`unita_tipo='USV'`) | z `^USV\d+` |
| USV_FORMAL | `us_table` (`unita_tipo` z prefiksu etykiety: USVs/USVn/USVc) | z `^USVs|USVn\d*$` |
| **REUSED_SPECIAL_FIND** (RSF — **5.8.1**) | `us_table` (`unita_tipo='RSF'`) | z `^RSF\d+` (s3dgraphy 0.1.42, spolia) |
| SPECIAL_FIND | `inventario_materiali_table` | z `^SF\d+` |
| VIRTUAL_FIND | `paradata` (przez `ParadataStore`) | z `^VSF\d+` |
| DOCUMENT | `paradata` | z `^D\.\d+` |
| COMBINER | `paradata` | z `^C\.\d+` |
| PROPERTY | `paradata` | słowo kluczowe etykiety (`material`/`position`/`width`/...) |

**Decyzja użytkownika z 2026-05-13**: USV* (wirtualne) są „typami jednostek” i trafiają do `us_table`, a nie do paradanych. Tylko DOC/COMB/PROP/VIRTUAL_FIND pozostają paradanymi.

### 5.4 Plik poboczny JSON — format

Wersjonowany schemat, zapewniający zgodność w przód:

```json
{
  "version": 1,
  "saved_at": "2026-05-13T17:57:00+00:00",
  "graphml_path": "/path/assoluto/al/file.graphml",
  "classifier": {
    "n0::n0::n0": "us_real",
    "n0::n0::n2": "us_real"
  },
  "periods": {
    "p0": {"periodo": 5, "fase": 7}
  },
  "folders": {
    "f0": {"dimension": "struttura", "value": "S01"}
  },
  "policy": "fan_out"
}
```

Zapisywane są tylko pola ZMIENIONE przez użytkownika (diff). Nieznane wartości `ClassificationKind` (np. z przyszłych wydań s3dgraphy) są przy wczytywaniu po cichu pomijane.

### 5.5 CLI do importu skryptowego

Dla CI / ponownych przebiegów wsadowych:

```bash
python scripts/import_yed_graphml.py /path/to/file.graphml \
    --site Al-Khutm \
    --db /path/to/khutm2.sqlite \
    --policy skip \
    --overrides /path/to/file.graphml.yed_overrides.json \
    --dry-run
```

`--db` i `--conn-str` wykluczają się wzajemnie (backend SQLite lub PostgreSQL). `--overrides` jest opcjonalne (brak nadpisań = ustawienia domyślne yE-D). `--auto-defaults` nic nie robi (zgodność w przód).

### 5.6 Znane ograniczenia

- **Brak edycji dat w kreatorze**: graphml yEd-raw nie zawiera `datazione_iniziale`/`datazione_finale`. Strona Periods edytuje tylko `periodo` + `fase` (cele kluczy obcych).
- **Częściowe API ParadataStore**: metody `add_virtual_us`/`add_document`/`add_combiner`/`add_property` nie są jeszcze zaimplementowane w upstreamie. yE-D zapisuje w logu "skip — method missing" dla każdego liścia paradanych, ale liczy próby w podglądzie.
- **PropertyNode → ścieżka B (bez powiązania z JS)**: węzły PROPERTY są zapisywane bez docelowej JS. Kreator wyświetla ostrzeżenie. W przyszłości: kontynuacja yE-Closure, aby dodać w interfejsie „assign target”.
- **Wiele baz danych**: plik poboczny JSON jest przypisany do pliku graphml, a nie do bazy. Jeśli importujesz ten sam graphml do różnych baz, plik poboczny zawiera nadpisania stosowane do obu.

### 5.7 Końcowe pokrycie testami

| Zestaw | Test | Pokrycie |
|---|---|---|
| yE-A | `test_yed_detector.py` | wykrywanie odmiany |
| yE-B | `test_yed_classifier.py` | 13 ClassificationKind + regex zależny od kolejności |
| yE-C | `test_yed_table_parser.py` + `test_yed_group_walker.py` | parsowanie PeriodCandidate + FolderCandidate |
| yE-D | `test_yed_rapporti_policy.py` (7) + `test_yed_import_pipeline.py` (15) + `test_yed_pipeline_integration.py` (9, w tym 2 L1 overrides e2e) | polityki + funkcje zapisu + rozdział |
| yE-E | `test_yed_import_dialog.py` (5 sidecar JSON) + `test_import_yed_graphml_cli.py` (3) | zapis pliku pobocznego + CLI |

**Cały zestaw po wdrożeniu**: 354 passed / 42 skipped (PG-L1 wymaga psycopg2).

### 5.8 Aktualizacja 5.8.5-alpha (yed-fastfix)

Pakiet poprawek zachowania na bazie `5.8.3-alpha`, podnoszący jakość ponownego eksportu GraphML po imporcie yEd-aware. Zmiany istotne dla użytkownika końcowego:

- **Paradane w wielu folderach**: DOC / Combinar / Extractor / etykiety property współdzielone przez kilka folderów yEd (np. `material` przywoływany przez VA01 + VA04 + VA05) generują teraz JEDEN wiersz w `us_table` NA każde wystąpienie — przywrócono widoczność w wielu folderach w ponownie wyeksportowanym GraphML. Kompromis: deduplikacja według tożsamości (`D.01` / `D.01-2` / `D.01bis` scalane w jeden wiersz) nie dotyczy już drugiego/trzeciego wystąpienia.
- **Relacje odwrotne**: każda krawędź yEd `a → b` zapisuje relację prostą w wierszu `a` ORAZ odwrotną w wierszu `b` (`<<` / "Coperto da" / itd.). Dokumenty DOC pokazują teraz w Karcie JS wszystkie przychodzące połączenia z ekstraktorów.
- **Usuwanie prefiksu `us` z numeru**: `US100` → `us='100'` `unita_tipo='US'` (wcześniej `us='US100'`). SF/VSF/RSF zapisywane podwójnie: w `us_table` + `inventario_materiali`.
- **Automatyczne wypełnianie okresu/fazy**: przynależność wiersza TableNode yEd do okresu propaguje się do `us_table.periodo_iniziale`/`fase_iniziale` + `periodizzazione.cont_per`.
- **Klasyfikator świadomy BPMN**: `D.NN` (obiekt danych BPMN) → `DocumentNode`, `D.NN.MM` (zwykły) → `ExtractorNode` — zachowuje rozróżnienie semantyczne EM 1.5.
- **Idempotentny ponowny import**: ponowne wykonanie tego samego importu pomija już istniejące wiersze; brak wycofania z powodu kolizji UNIQUE przy drugim przebiegu.
- **Paleta USV**: węzły USV są teraz rysowane kanonicznym niebieskim równoległobokiem EM (wcześniej prostokąt z czerwoną ramką).

### 5.9 yE-F paradane w wielu folderach (5.9.0-alpha)

Strukturalna ewolucja `yed-fastfix-5.8.5-alpha`: kompromis błędu Bug R B1 (jeden wiersz `us_table` na wystąpienie, z `us='D.01_2'` / `us='D.01_3'`) został przezwyciężony. Teraz liść paradanych (DOC / Combinar / Extractor / property) współdzielony przez kilka folderów yEd tworzy **tylko jeden wiersz** w `us_table` na kanoniczną etykietę, a wielokrotna przynależność jest zachowana w nowym polu `other_locations`.

Zmiany widoczne dla użytkownika końcowego:

1. **Nowy widżet „Inne działalności” w Karcie JS/JSM**: na zakładce *Periodyzacja* pojawia się `QListWidget` z etykietą „Inne działalności” — widoczny **tylko** wtedy, gdy `unita_tipo` jest typem paradanych (`DOC`, `Combinar`, `Extractor`, `property`). Możesz wybrać kilka kodów działalności; wybór jest serializowany jako lista JSON w nowej kolumnie `other_locations`.
2. **Nowa pozycja menu QGIS**: `Wtyczki → pyArchInit → Migracje → Dodaj kolumnę other_locations (yE-F)`. Należy ją uruchomić **jeden raz** na każdej istniejącej wcześniej bazie, aby dodać nową kolumnę (bazy utworzone po 5.9 już ją mają).
3. **Ulepszony import yEd-aware**: liść paradanych występujący w N folderach yEd generuje **tylko 1** wiersz `us_table` (a nie N wierszy z przyrostkiem `_2`/`_3` jak w 5.8.5). Pierwszy napotkany folder staje się główną `attivita`; foldery drugorzędne są wymienione w `other_locations`. W **eksporcie** emitowanych jest N wizualnych kopii yEd (po jednej na folder), wszystkie z tym samym kanonicznym `node_uuid`, aby zagwarantować tożsamość w obiegu round-trip.

**Zgodność wsteczna**: dane wytworzone przez błąd Bug R B1 w 5.8.5-alpha (wiersze z przyrostkiem `_2`/`_3`) pozostają czytelne bez żadnej automatycznej konwersji. Nowa logika dotyczy nowych importów; starsze wiersze zachowują się jak dotąd.

Poprzednik: zobacz sekcję 5.8 (`yed-fastfix-5.8.5-alpha`), gdzie opisano zastąpione zachowanie.

---

## 6. Generuj ciągłość (karty CON)

W panelu **„Weryfikacja relacji”** — dostępnym jako zakładka w oknie importu/eksportu s3dgraphy — znajduje się przycisk **„Generuj ciągłość”**. Funkcja automatycznie tworzy, dla aktualnie wybranego stanowiska, **karty ciągłości** JS/JSM, które przechodzą przez więcej niż jeden okres.

Jeśli okno jest otwarte bez bazy danych, panel informuje o tym u góry i pozostawia przyciski nieaktywne, bez wyświetlania ostrzeżeń: otwórz bazę danych pyArchInit i ponownie otwórz okno. Panel wczytuje stanowiska, gdy otwierasz jego zakładkę; jeśli baza nie odpowiada (wyłączony serwer PostgreSQL), mówi o tym, podając przyczynę, i nie ponawia próby sam: gdy serwer znów działa, naciśnij **Ponów**.

### 6.1 Co robi

1. Przegląda wszystkie JS/JSM stanowiska, w których **okres początkowy ≠ okres końcowy** (czyli których istnienie obejmuje kilka okresów).
2. Dla każdej z nich tworzy lub aktualizuje kartę ciągłości o nazwie **`CON_<us>`** (np. `US5` → `CON_US5`).
3. Karta CON **dziedziczy** po jednostce macierzystej: stanowisko, obszar (wraz z obszarami drugorzędnymi), strukturę i cały zakres okresów (początkowy → końcowy). Opis jest generowany automatycznie.
4. Zapisuje **wzajemną relację ciągłości** po obu stronach: na karcie CON i na jednostce macierzystej.

> **Sama faza się nie liczy.** Reguła patrzy na **okres**: JSM, która trwa od **2/3 do 2/4** — ten sam okres, zmienia się tylko faza — niczego nie generuje. Jeśli twoje jednostki przetrwają z fazy na fazę w obrębie tego samego okresu, zaznacz **„także skoki fazy”** obok przycisku: wtedy liczą się również te skoki, pod warunkiem że **obie** fazy są wypełnione. Jednostka, która się nie zmienia — ten sam okres i ta sama faza — nigdy nie jest ciągłością. Pole jest domyślnie **odznaczone** i dotyczy jednocześnie podglądu i zapisu.

### 6.2 Idempotentność

Operacja jest **idempotentna**: ponowne uruchomienie nie duplikuje istniejących kart, ale aktualizuje istniejące `CON_<us>`, jeśli dane jednostki macierzystej się zmieniły.

### 6.3 Podgląd (dry-run) i kopia zapasowa

Przed zapisem wyświetlany jest **podgląd dry-run** z licznikami: ile kart do **utworzenia**, do **zaktualizowania**, **niezmienionych** i ile **osieroconych**. Zmiany są stosowane **dopiero po potwierdzeniu** (przycisk „Generuj”). W momencie zastosowania automatycznie wykonywana jest **kopia zapasowa bazy danych**.

Karta CON jest **osierocona**, gdy jednostka macierzysta nie przechodzi już przez kilka okresów (np. okres początkowy i końcowy zostały zrównane). Domyślnie osierocone karty są tylko **zgłaszane**; **pole wyboru** („Usuń także osierocone CON”) pozwala je usunąć.

**Ciągłość zapisana ręcznie zostaje rozpoznana.** Karta CON, która w swoich relacjach wymienia tylko jedną jednostkę — `> 12` albo «Continuità successiva a 12» (ciągłość późniejsza niż 12) — jest ciągłością tej jednostki, niezależnie od nazwy: generator ją **aktualizuje** (zakres okresów, etykieta kanoniczna), a nazwa pozostaje jej własna. Druga nie powstaje: ciągłość jest **jedna na jednostkę**. Jeśli istnieje już także `CON_<us>` o nazwie kanonicznej, wygrywa ona, a druga zostaje osierocona i trzeba o niej zdecydować ręcznie.

### 6.4 W eksporcie Extended Matrix

Tak wygenerowane karty `CON_<us>` pojawiają się w **em.json** Extended Matrix jako **elementy ciągłości** (wyjściowy GraphML został wycofany, §2.3).

---

## 7. Weryfikacja paradoksów czasowych (stratygraficznych)

W panelu **„Weryfikacja relacji”** (zakładka okna importu/eksportu s3dgraphy) weryfikacja zgłasza teraz także **paradoksy czasowe**: sytuacje, w których okres/faza przypisane jednostce przeczą zaobserwowanej stratygrafii. Stratygrafia jest daną odniesienia, więc poprawki automatyczne przesuwają **okresy**, a nie relacje.

### 7.1 Co wykrywa
- **Odwrócenie czasowe**: dwie datowane jednostki połączone relacją porządku (np. JS5 «przykrywa» JS7), w której jednostka młodsza w stratygrafii jest według okresu w całości **starsza**.
- **Niespójna współczesność**: jednostki zadeklarowane jako współczesne (fizyczna równość / wiązanie), ale z **rozłącznymi** przedziałami chronologicznymi.
- **Nie do oceny**: relacja porządku, w której co najmniej jedna z jednostek nie ma okresu dającego się datować (tylko zgłoszenie, bez poprawki).

Uwaga o granicy: dwa **sąsiednie okresy stykające się** w jednym punkcie chronologicznym są uznawane za nakładające się → **nie** są paradoksem (korzyść z wątpliwości).

### 7.2 Poprawka automatyczna i podpowiedzi
- Gdy jedno przesunięcie rozwiązuje konflikt, weryfikacja proponuje przesunięcie **jednookresowej** jednostki pozostającej w konflikcie z większością sąsiadów, wybierając okres wymagający najmniejszego przesunięcia; w przypadku współczesności z jednostką niedatowalną kopiuje okres datowanego sąsiada.
- W przypadkach niejednoznacznych — remis, jednostka **wielookresowa** (np. karty CON), brak prawidłowego okresu — nie poprawia automatycznie: podaje **podpowiedź „co + jak”** (np. „Przesuń JS5 do okresu ≥ 3 albo JS7 do okresu ≤ 1, albo sprawdź relację”).

### 7.3 Podgląd i kopia zapasowa
- **Podgląd** pokazuje proponowane zmiany okresów przed ich zastosowaniem.
- Przed zapisaniem okresów wykonywana jest **automatyczna kopia zapasowa bazy danych** (SQLite i PostgreSQL).
- Po zastosowaniu uruchom weryfikację ponownie, aby sprawdzić ewentualne pozostałe paradoksy.

---

## 8. Weryfikacja chronologii (periodyzacja i karty)

W tym samym panelu **„Weryfikacja relacji”** (zakładka okna importu/eksportu s3dgraphy), od wersji 5.13.64-alpha, weryfikacja znajduje i poprawia także problemy z **chronologią** wybranego stanowiska. Kontrola paradoksów czasowych (sekcja 7) porównuje okres jednostki ze stratygrafią; ta porównuje periodyzację samą ze sobą i z kartami JS, które ją kopiują.

### 8.1 Co wykrywa

Drzewo panelu grupuje problemy według typu. Obok grup relacji pojawiają się cztery nowe grupy:

| Grupa | Co zgłasza | Jak jest traktowana |
|--------|------------------|---------------------|
| **Fazy o nakładających się przedziałach** | Dwa wiersze periodyzacji, których przedziały lat się przecinają | Ręcznie: panel proponuje zawężenie przedziałów tylko wtedy, gdy po zawężeniu pozostaje użyteczny przedział |
| **Niezgodne datowanie karty** | Pole `datazione` karty JS mówi co innego niż `datazione_estesa` jej periodyzacji | Automatycznie: periodyzacja jest źródłem, karta jest kopią, więc kopia jest nadpisywana ze źródła. Puste pole wypełnia się w ten sam sposób. JS bez okresu jest pomijana, bo nie ma skąd kopiować |
| **Periodyzacja z początkiem po końcu** | `cron_iniziale` większe niż `cron_finale` | Ręcznie: prawdopodobnie daty p.n.e. bez znaku minus — panel proponuje zapisanie obu lat jako ujemnych (`-1650` zamiast `1650`); jeśli to literówka, zamień obie wartości ręcznie |
| **Faza bez lat** | Faza, której lat brakuje lub nie da się ich odczytać | Tylko zgłaszana: nie ma skąd ich odziedziczyć |

Przykład nakładania się. W przykładowej bazie danych są dwa takie przypadki i żaden nie ma propozycji: obie fazy mają **identyczne** przedziały, a każde zawężenie sprawiłoby, że faza kończyłaby się przed swoim początkiem. Panel ogranicza się do poinformowania o tym; decyzja (połączenie faz, poprawienie lat, pozostawienie bez zmian) należy do archeologa.

### 8.2 Poprawka automatyczna i podpowiedzi

**Poprawki automatyczne i propozycje.** Poprawki automatyczne są **już zaznaczone**; propozycje **nie są** i zostaną zastosowane tylko wtedy, gdy zaznaczysz pole. Wcześniej reguła była inna: problem, którego poprawka wymagała ludzkiej decyzji, można było tylko przeczytać. Teraz ma pole wyboru, pozostawione puste. Dotyczy to także dwóch starszych kategorii relacji, które oferują podpowiedź, czyli bezpośredniej sprzeczności i cyklu stratygraficznego.

Aby skorzystać z panelu:

1. Wybierz w panelu **stanowisko** do sprawdzenia. Weryfikacja odbywa się **dla stanowiska**: sprawdza tylko wybrane stanowisko i tylko je poprawia. W bazie z dziesięcioma stanowiskami ma to znaczenie, bo te same numery JS istnieją we wszystkich.
2. Przeczytaj **wiersz podsumowania** nad drzewem: podaje, ile jest problemów, ile da się poprawić automatycznie i **ile jest propozycji do ręcznego zaznaczenia**.
3. Rozwiń grupy i zaznacz problem, aby przeczytać jego szczegóły w panelu podglądu.
4. Sprawdź pola wyboru. Poprawki automatyczne są już zaznaczone: odznacz te, których nie chcesz zastosować. Zaznacz propozycje, z którymi się zgadzasz.
5. Zastosuj poprawki. Przed zapisaniem czegokolwiek tworzona jest **automatyczna kopia zapasowa** (kopia pliku SQLite albo `pg_dump` dla PostgreSQL w `~/pyarchinit_5/pyarchinit_DB_folder/_pga_backups`); kopia zapasowa, która istniała już dla poprawek pól okresu, obejmuje teraz także poprawki chronologiczne.
6. Jeśli wynik cię nie przekonuje, naciśnij **Cofnij ostatnią poprawkę**: cofnięcie przywraca także poprawki zapisane w tabeli periodyzacji.

### 8.3 Podgląd i kopia zapasowa

**Podgląd pokazuje obliczoną datę.** Dla każdej jednostki wymienionej w problemie panel podglądu podaje jej obliczoną datę, w wierszu takim jak ten:

`US 4 · 1500–1549 · epoca · has_first_epoch → epoch_2_2`

Wiersz podaje kolejno przedział lat, regułę, która go wyznaczyła, oraz relację, wzdłuż której przyszło ograniczenie, wraz z węzłem, z którego pochodzi. Gdy oba krańce przedziału pochodzą z różnych dróg, każdy jest oznaczony (`inizio …` i `fine …`), więc data nigdy nie zostanie przypisana niewłaściwej relacji. Dziś w zwykłej bazie każda jednostka bierze daty z własnego okresu: większość wierszy powie więc `epoca`. Sens tego wiersza nie polega na zaskakiwaniu, lecz na umożliwieniu zobaczenia, **skąd pochodzi** data.

### 8.4 Co poprawia się samo, a co nie

Panel **Weryfikacja relacji** łączy weryfikacje z sekcji 6–8. Poprawki, które mają tylko jedną właściwą odpowiedź, są już zaznaczone; pozostałe należą do tego, kto zna wykopaliska.

| Problem | Poprawka |
|---|---|
| jednostka w relacji sama ze sobą («JS 1 przykrywa JS 1») | **automatyczna**: wpis jest usuwany |
| brak relacji odwrotnej (A przykrywa B, ale B nie mówi «przykryta przez A») | **automatyczna**: zapisuje się ją na B |
| datowanie karty różne od datowania jej okresu | **automatyczna**: jest nadpisywane |
| bezpośrednia sprzeczność (A przykrywa B i B przykrywa A) | **ręczna**: wybierz, która relacja jest błędna |
| cykl stratygraficzny (A → B → C → A) | **ręczna**: przerwij pętlę |
| paradoks czasowy (odwrócenie okresu, współczesność bez nakładania się) | **ręczna**: przesuń okres lub sprawdź relację |
| nakładające się fazy, periodyzacja zaczynająca się po końcu | **ręczna**, z propozycją (na przykład znak minus dla lat p.n.e.) do zaznaczenia |
| nieprawidłowy typ relacji, faza bez lat | **tylko zgłoszenie** |

**Zastosuj wybrane poprawki** zapisuje zaznaczone poprawki po wykonaniu kopii zapasowej, a **Cofnij ostatnią poprawkę** je usuwa. Od 5.19.3-alpha jednostka w relacji sama ze sobą jest pętlą własną (self-loop), nawet gdy graf nie przechowuje jej krawędzi: wcześniej była brana za brakującą relację odwrotną, a poprawka automatyczna zapisywała drugą relację karty z samą sobą. Poprawka usuwa tylko wpis wskazujący ten wiersz, a nie JS o tym samym numerze z innego obszaru. Również od 5.19.3-alpha panel jest dostępny we wszystkich językach pyArchInit (11 od wersji 5.25.0), łącznie z przyciskami i objaśnieniami problemów.

---

## 9. Jak czytać krawędzie macierzy

Na rysunku macierzy niektóre rozwiązania mogą wydawać się dziwne, ale nie są błędami:

- **Strzałka nigdy nie przechodzi pod węzłem.** Gdy kolumna docelowa jest zajęta, strzałka wchodzi do pola **z boku**: to normalne.
- **Równość nie jest nakładaniem się.** Relacja «Uguale a» (równy) lub «Si lega a» (wiąże się z) umieszcza obie jednostki w **tym samym wierszu**, obok siebie, połączone **dwiema liniami poziomymi** (znak równości) **bez grotu strzałki**.
- **Krawędzie nadmiarowe nie są rysowane.** Jeśli JS 1 przykrywa 2, a 2 przykrywa 3, strzałka z 1 do 3 się nie pojawia, bo niczego nie dodaje. Wewnątrz **cyklu** natomiast zostają wszystkie krawędzie, bo cykl jest błędem, który trzeba zobaczyć.
- **Linie mówią, jaką są relacją.** Szara i ciągła: sekwencja (przykrywa, wypełnia, opiera się o). **Zielona kropkowana**: przecięcie (`Taglia` / `Tagliato da`), niezależnie od definicji stratygraficznej i od języka. **Gruba i czarna**: ciągłość — mały czarny romb bez nazwy nad nim (nazwa pojawia się po najechaniu myszą), w kolumnie swojej jednostki, dzięki czemu linia jest prosta. **Czerwona**: strzałka, która wraca w górę przez pasy, czyli sprzeczność między stratygrafią a chronologią; przecięcie, które wraca w górę, jest czerwone **i** pozostaje kropkowane.
- **Paradane nigdy nie są linią ciągłą.** Biorą kolor i styl linii z reguł Extended Matrix (`em_visual_rules.json`): brunatnoczerwona kropkowana „wyekstrahowane z”, pomarańczowa przerywana „pochodzenie danych”, złota przerywana „właściwość”, szara przerywana „połączenie ogólne”, pomidorowoczerwona przerywana „łączy” (w pliku byłaby ciągła: to jedyny wyjątek, bo krawędź do dokumentu nie może wyglądać jak nakładanie się).
- **Paradane są pod swoją jednostką.** Właściwości, ekstraktory, kombinatory i dokumenty jednostki są w jej **grupie**, przerywanej ramce pod jej polem, tak jak grupy paradanych w EMStudio: jeden wiersz na każdy krok łańcucha (właściwości, potem ekstraktory i kombinatory, potem dokumenty), i nie liczą się do poziomów stratygrafii. Dokument używany przez kilka jednostek pojawia się w grupie każdej z nich, tak jak w EMStudio, a linie paradanych pozostają wewnątrz grupy. Paradane, do których nie prowadzi żadna jednostka, mają własny pas na dole („Paradane bez jednostki”). Nagłówek panelu liczy je osobno: „114 jednostek · 739 paradanych · 3 epoki · 90 relacji” dla TempluMare (od 5.13.126-alpha; wcześniej paradane wchodziły do poziomów jak jednostki, a macierz stanowiska takiego jak TempluMare stawała się bezładną masą).
- **Brunatna ramka oznacza mur.** JSM — WSU, MSE, UEM, USZ, ΤΣΜ w innych językach — mają takie samo pole jak JS, z brunatną ramką zamiast czerwonej.

---

## 10. Narracja z AI

Od wersji **5.13.106-alpha** panel macierzy w QGIS (§2.2, „Pokaż macierz”) ma w prawej kolumnie dwie zakładki: **Unità** (*Units*, jednostki) — kartę wybranej jednostki, przybliżenie geometrii i media, jak dotąd — oraz nową **Narrativa** (*Narrative*, narracja). Zakładka Narracja zleca AI napisanie **historii stanowiska**, rozdział po rozdziale dla każdej epoki, a następnie pozwala ci ją przeczytać, dać do zatwierdzenia osobie i wyeksportować do HTML, DOCX lub PDF. Czyta i zapisuje **ten sam em.json**, który otwiera EMStudio, w formacie biblioteki s3dgraphy: narracja, którą tu widzisz, to ta sama, którą EMStudio pokazuje na swojej zakładce *Narrative*.

> **Żadnych nowych ustawień.** Zakładka nie ma okna konfiguracji: używa AI, którą już ustawiłeś w innym miejscu pyArchInit (§10.2).

> **AI pisze szkice, nie teksty ostateczne.** Każdy akapit napisany przez model pozostaje „szkicem AI”, dopóki nie zatwierdzi go osoba (§10.6), a w wyeksportowanych dokumentach jest oznaczony znakiem ⚠.

Nazwy zakładek i przycisków zakładki Narracja istnieją po włosku i po angielsku: **są po włosku, jeśli QGIS jest po włosku, a po angielsku przy każdym innym języku** — również po polsku widzisz więc etykiety angielskie. Tutaj zawsze znajdziesz obie wersje. Pozycje menu i okna dialogowe wtyczki (jak „Pokaż macierz…” lub trzy przyciski z §10.9) są natomiast tylko po włosku.

### 10.1 Otwieranie zakładki Narracja

1. Otwórz menu **Wtyczki → pyArchInit - Archaeological GIS Tools** i wybierz pozycję **Extended Matrix → Pokaż macierz…**
2. Wybierz **stanowisko**.
3. pyArchInit eksportuje stanowisko z bazy danych do `<home>/pyarchinit_EM_folder/<sito>.em.json` — `<home>` to `~/pyarchinit_5` lub folder wskazany przez zmienną środowiskową `PYARCHINIT_HOME` — i otwiera panel **„Macierz — `<sito>`”**, zadokowany po prawej stronie okna QGIS. Nazwa pliku to nazwa stanowiska, w której znaki specjalne zastąpiono „_” (na przykład „Scavo 1” staje się `Scavo_1.em.json`).
4. W prawej kolumnie panelu kliknij zakładkę **Narrativa** (*Narrative*).

<!-- IMMAGINE: Screenshot del menu Plugins → pyArchInit - Archaeological GIS Tools con la voce «Extended Matrix → Vedi la matrice…» -->
![Menu Pokaż macierz](images/36_extended_matrix_s3dgraphy/01_menu_vedi_matrice.png)
*Rycina 1: Pozycja „Extended Matrix → Pokaż macierz…” w menu wtyczki*

<!-- IMMAGINE: Screenshot del pannello della matrice agganciato a destra, con le schede Unità e Narrativa -->
![Panel z dwiema zakładkami](images/36_extended_matrix_s3dgraphy/03_pannello_due_schede.png)
*Rycina 2: Panel macierzy z zakładkami Unità (jednostki) i Narrativa (narracja)*

Plik jest **jeden dla stanowiska i pozostaje na dysku**: nie leży już w folderze tymczasowym. To plik, który otwiera EMStudio, i to w nim zapisywana jest narracja. Za każdym razem, gdy wybierasz „Pokaż macierz…”, stanowisko jest **eksportowane ponownie z bazy danych**, a plik jest nadpisywany; istniejąca narracja zostaje zachowana (§10.8).

Do zakładki dojdziesz także z dwóch innych miejsc:

- z pozycji **Extended Matrix → Eksportuj stanowisko do em.json…**, która na końcu oferuje przycisk „Narracja z AI” (§10.9);
- z przycisku **Pokaż macierz** w oknie „Eksportuj Extended Matrix” karty JS (§2.2): otwiera ten sam panel na właśnie wyeksportowanym pliku, w wybranym przez ciebie folderze.

### 10.2 Która AI jest używana

U góry zakładki Narracja wiersz mówi, której AI użyje: **„Model: `<model>` (`<where it comes from>`)”** (model i skąd pochodzi), a po nim przypomnienie dotyczące EMStudio. Jeśli żadnej nie znajdzie, wyświetla **„No AI configured: set it in the US form with “Report” (AI provider) or with “Query AI Database”.”** (nie ustawiono AI: ustaw ją w karcie JS przyciskiem „Report” (dostawca AI) lub „Query AI Database”), a przyciski **Generate with AI** i **Regenerate chapter** pozostają nieaktywne.

Zakładka odczytuje ustawienia AI **już zapisane** przez inne okna pyArchInit, w tej kolejności, i używa **pierwszego**, które ma model oraz — w przypadku dostawców sieciowych — klucz API:

| # | Gdzie jest ustawiona | Jak nazywa ją zakładka (it / en) |
|---|------------------|-------------------------------------|
| 1 | Karta JS, przycisk „Report” → okno „Generator raportów”, grupa „Dostawca AI” | Generatore di Report della scheda US / Report generator of the US form |
| 2 | Karta JS, przycisk „Query AI Database” | Query AI Database / Query AI Database |
| 3 | Okno palimpsestr, przycisk „Raport AI (analiza opisowa)…”, selektor „Dostawca AI” | Relazione Palimpsest / Palimpsest report |
| 4 | Okno „Generowanie SQL z AI” (tekst na SQL: zobacz tutorial 30) | Testo in SQL / Text to SQL |

Dostawcy to ci z selektorów „Dostawca AI”: **OpenAI**, **Anthropic (Claude)** i **PCSS** (usługa „LLM as a service” centrum obliczeniowego w Poznaniu dla StratiGraph: klucz tworzy się na pcss.plcloud.pl, dostępne modele pojawiają się po kliknięciu „Odśwież modele”) w sieci, z kluczem API do wpisania w polu „API key”; **Ollama** i **LM Studio** na twoim komputerze, bez klucza. Selektor zapisuje wybór natychmiast po zmianie. Jeśli chcesz innego modelu, zmień go w oknie, które zakładka wskazuje w nawiasie (lub w takim, które jest wcześniej na liście). Zakładka ponownie odczytuje ustawienia **przy otwarciu panelu**: po ich zmianie otwórz macierz ponownie.

### 10.3 Zakładka Narracja

```
┌─ Units ─┬─ Narrative ───────────────────────────────────────────────────────────────┐
│ Model: <model> (<where it comes from>) · If EMStudio has the                        │
│ file open, close it first: the last writer wins.                                    │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Presentation — to be written                                                        │
│ Early 15th century — AI draft                                                       │
│ 15th century — endorsed                                                             │
│ Modern age — AI draft, truncated                                                    │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Tekst wybranego rozdziału, z jednostkami przywołanymi z nazwy.                      │
├─────────────────────────────────────────────────────────────────────────────────────┤
│ Chapter 3 of 9 · 15th century  *                                                    │
│ Language of the prose: [Polski ▾]                                                   │
│ [Generate with AI]  [Regenerate chapter]  [Endorse…]                                │
│ [Prepare the chapters]  [Choose the media]  [Show on the map]  [Export…]            │
│ [Open in EMStudio]  [Cancel]*                                                       │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

\* Wiersz postępu i przycisk „Cancel” są widoczne tylko wtedy, gdy AI pisze. Na tym schemacie wiersze listy pochodzą z przykładowego stanowiska.

<!-- IMMAGINE: Screenshot della scheda Narrativa con l'elenco dei capitoli, il testo del capitolo scelto e gli otto pulsanti -->
![Zakładka Narracja](images/36_extended_matrix_s3dgraphy/04_scheda_narrativa.png)
*Rycina 3: Zakładka Narracja*

Od góry do dołu:

- **wiersz stanu**: używany model (§10.2) i przypomnienie *„If EMStudio has the file open, close it first: the last writer wins.”* (jeśli EMStudio ma otwarty plik, najpierw go zamknij: wygrywa ten, kto zapisze ostatni);
- **lista rozdziałów**, jeden wiersz na rozdział: *Tytuł — stan*. Plik z wcześniejszej wersji, podzielony według sondaży, pokazuje wszystkie grafy: każdy wiersz jest poprzedzony nazwą grafu w nawiasach kwadratowych, na przykład `[Saggio A] XV secolo — bozza AI`;
- **tekst wybranego rozdziału**: proza z jednostkami przywołanymi z nazwy — nazwy są **odnośnikami**: kliknięcie pokazuje jednostkę na mapie (§10.10); pod akapitem, w którym jednostka jest wymieniona po raz pierwszy, pojawiają się maksymalnie dwa jej zdjęcia (§10.11). Jeśli rozdział nie ma jeszcze prozy, widzisz jego symbol zastępczy „[da scrivere: …]” (do napisania);
- **wiersz postępu**, tylko podczas generowania: „Chapter 3 of 9 · 15th century”;
- **język prozy** (od 5.13.128-alpha): język, w którym AI pisze rozdziały i w którym powstają tytuły nowych rozdziałów (§10.4, „Język”);
- **przyciski**, w dwóch wierszach.

Wynik każdej operacji pojawia się na pasku komunikatów QGIS, z tytułem „Narrativa” (*Narrative*).

Gdy plik **nie ma jeszcze narracji**, lista jest pusta, a tekst mówi: *„No narrative in the file: “Prepare the chapters” builds the outline (N chapters over epochs and activities), “Generate with AI” writes it.”* (brak narracji w pliku: „Prepare the chapters” tworzy szkielet — N rozdziałów dla epok i działalności — a „Generate with AI” go pisze).

#### Stany rozdziału

| Stan (it / en) | Co oznacza |
|-----------------|--------------------|
| **da scrivere** / to be written | Rozdział ma tylko symbol zastępczy „[da scrivere: …]” (do napisania). |
| **bozza AI** / AI draft | Jest proza napisana przez model, której żadna osoba nie zatwierdziła. Wystarczy jeden akapit: jeśli rozdział ma choćby jeden niezatwierdzony, ma ten stan, nawet jeśli jest w nim inna proza. |
| **convalidato** / endorsed | Cała proza AI została zatwierdzona przez osobę. |
| **scritto** / written | Proza napisana przez osobę (w EMStudio). |
| **troncato** / truncated | Dodawany do stanu (na przykład „AI draft, truncated”): model zatrzymał się, bo osiągnął limit długości, i tekst urywa się w połowie. |

#### Przyciski

| Przycisk (it) | Po angielsku | Co robi |
|---------------|------------|-------------|
| **Genera con l'AI** | Generate with AI | Pisze, **po jednym**, wszystkie rozdziały wciąż „do napisania” — najpierw **Prezentację** (*Presentation*), potem rozdziały epok (i działalności); już napisanych nie dotyka. Jeśli narracji nie ma, najpierw tworzy szkielet. Pokazuje postęp i przycisk **Cancel**. Aktywny tylko przy otwartym pliku i ustawionej AI. W narracji, którą plik przynosi sam — na przykład w narracji TempluMare, napisanej w EMStudio — nie dodaje rozdziałów: pisze tylko rozdziały pyArchInit jeszcze do napisania, jeśli dodałeś je przez „Prepare the chapters” (do 5.13.127-alpha dodawał je sam). |
| **Rigenera capitolo** | Regenerate chapter | Pisze od nowa **rozdział wybrany** na liście: niezatwierdzony szkic AI zostaje zastąpiony — ale tylko wtedy, gdy model odpowiedział: jeśli wywołanie się nie powiedzie, poprzedni szkic zostaje — a bloki już zatwierdzone pozostają. Aktywuje się po wybraniu Prezentacji lub rozdziału epoki albo działalności, przy ustawionej AI; dla „Dove si trova” (*Where it is*, gdzie się znajduje) pozostaje nieaktywny. Prezentacja to ta z pyArchInit: pierwszy rozdział narracji z pliku (wstęp TempluMare) nią nie jest i nie jest regenerowany. |
| **Convalida…** | Endorse… | Otwiera menu z „This chapter” (ten rozdział) i „All chapters” (wszystkie rozdziały), a następnie pyta, kto zatwierdza (§10.6). Aktywny, gdy istnieje narracja. |
| **Prepara i capitoli** | Prepare the chapters | Tworzy **tylko szkielet** rozdziałów, bez AI: przydaje się także wtedy, gdy nie ustawiono żadnej AI, aby pisać ręcznie w EMStudio. Nie dotyka już napisanej prozy i dodaje rozdziały nowych epok. Wynik: „Chapters prepared: N.” Jeśli plik ma własną narrację, najpierw pyta: **Only the file's chapters** (tylko rozdziały z pliku; nic nie jest dodawane: „The file's N chapters stay: no chapter added.”), **Add pyArchInit's ones** (dodaj rozdziały pyArchInit: Prezentację, „Gdzie się znajduje”, rozdział dla każdej epoki i każdej działalności, która go nie ma, na końcu rozdziałów pliku, które pozostają nienaruszone) lub **Cancel**. Pyta za każdym razem, dopóki ich nie dodasz. Tytuły nowych rozdziałów są w **języku prozy**. |
| **Scegli i media** | Choose the media | Od 5.13.130-alpha. Dla każdego rozdziału wybiera spośród mediów jednostek, o których mówi — modeli 3D, obrazów i wideo z kart oraz z ich łańcucha dowodowego (obraz ekstraktora, tablica dokumentu); bez plików PDF, bo są źródłami — te, które mają trafić **do tekstu**, po akapicie, który o nich mówi, z podpisem w **języku prozy**. Przy ustawionej AI wybiera AI, z **temperaturą zero**, tylko spośród tych mediów, najwyżej cztery na rozdział; bez AI lub gdy odpowiedzi nie da się odczytać, wybór jest automatyczny: jedno medium na jednostkę, w kolejności, w jakiej tekst je wymienia, najwyżej trzy. Wybór **pozostaje w pliku** (w danych narracji), a eksport HTML zawsze używa go tak samo, dopóki znów nie naciśniesz przycisku. Potrzebna jest baza danych projektu z mediami kart (dla TempluMare — zaimportowanymi z em.json). Wynik: „Media chosen: N in M chapters (with AI)”. Aktywny, gdy istnieje narracja. |
| **Mostra sulla mappa** | Show on the map | Zaznacza i pokazuje na mapie, **wszystkie razem**, jednostki, o których mówi wybrany rozdział (§10.10): te przywołane w prozie albo, jeśli rozdział nie jest jeszcze napisany, wszystkie z jego pasa. Aktywny tylko wtedy, gdy co najmniej jedna z jednostek, o których mówi wybrany rozdział, jest wierszem karty JS. |
| **Esporta…** | Export… | Zapisuje narrację do HTML (z interaktywną mapą stanowiska, §10.7), DOCX lub PDF do druku (§10.7), ze zdjęciami przywołanych jednostek, jeśli są (§10.11). Aktywny, gdy istnieje narracja. |
| **Apri in EMStudio** | Open in EMStudio | Otwiera em.json w EMStudio. Jeśli EMStudio nie ma, pasek komunikatów odsyła do pozycji menu **Extended Matrix → Zainstaluj EMStudio…** |
| **Annulla** | Cancel | Pojawia się tylko podczas generowania: AI zatrzymuje się **po bieżącym rozdziale**, a to, co zostało napisane, jest zapisywane. |

Podczas generowania wszystkie przyciski są nieaktywne z wyjątkiem **Cancel**.

### 10.4 Co pisze AI

**Które rozdziały.** Szkielet pochodzi z biblioteki s3dgraphy (model „site_story”):

- Od **5.13.110-alpha** **Prezentacja** jest rozdziałem kanonicznym, który AI pisze tak jak pozostałe, na podstawie briefingu całego stanowiska (zobacz niżej „Briefing Prezentacji”); wcześniej pozostawała symbolem zastępczym. **Gdzie się znajduje** (*Where it is*) to drugi rozdział kanoniczny i pozostaje symbolem zastępczym „[da scrivere: …]” do ręcznego napisania w EMStudio: powstaje z położenia stanowiska, a mapę umieszcza w nim biblioteka. Istnieje tylko wtedy, gdy graf zawiera położenie geograficzne. AI go nie generuje.
- **Jeden rozdział dla każdej epoki** (okres/faza), która ma jednostki, od najstarszej do najmłodszej. Tytułem jest nazwa epoki, czyli „Datowanie rozszerzone” z periodyzacji; jeśli go brak, powstaje nazwa ogólna, taka jak „Period 8 Phase 1”: wypełnij je w karcie periodyzacji, aby mieć czytelne tytuły. Jednostka pojawia się w rozdziale epoki, w której powstaje, oraz w rozdziałach epok, w których przetrwała.
- **Jeden rozdział dla każdej działalności**, jeśli graf zawiera grupy działalności. Stanowisko wyeksportowane z bazy danych zwykle ich nie ma — pole Działalność karty JS podróżuje jako właściwość jednostki — i wtedy rozdziały dotyczą epok.

**Narracja z pliku.** em.json z EMStudio może przyjść z własną narracją: TempluMare zawiera 13 rozdziałów Emanuela Demetrescu, po angielsku, napisanych przez niego. pyArchInit zostawia ją bez zmian: jej rozdziałów się nie dotyka, a rozdziały modelu „site_story” dodaje się tylko przez **Prepare the chapters** → **Add pyArchInit's ones** (do 5.13.127-alpha dodawały je także „Generate with AI” i każdy ponowny eksport stanowiska). Rozdział z pliku zakotwiczony w działalności liczy się jako rozdział tej działalności: w TempluMare „Virtual Activity 2: colonnade” jest zakotwiczony w działalności VAct.03, a „Virtual Activity 4: Temple” w VAct.01, więc VAct.02 i VAct.04 zostają bez rozdziału i pyArchInit dodaje po jednym („VAct.02 Columnade”, „VAct.04 Temple”): to kotwice w pliku do poprawienia.

**Co otrzymuje model.** Dla każdego rozdziału epoki lub działalności *briefing* zawierający dla każdej jednostki: nazwę, typ i opis; wypełnione pola karty JS (definicja stratygraficzna i interpretacyjna, interpretacja, okres i faza, datowanie, działalność, struktura, sondaż, pomieszczenie, sektor, obszar); epoki; **relacje stratygraficzne** z innymi jednostkami (przykrywa, przecina, wypełnia, opiera się o, równy…) z nazwami; oraz, jeśli są, powiązane źródła dokumentacyjne. Jednostki są wymienione **od najstarszej do najmłodszej**, zgodnie z relacjami. Powyżej **80 jednostek** w rozdziale briefing jest przycinany do pierwszych 80. Ma też limit długości (około 25 000 znaków): powyżej niego skracane są długie teksty kart, usuwane powtarzające się relacje i łańcuchy dowodowe, a jeśli to nadal nie wystarcza, pomijane są najmłodsze jednostki. W obu przypadkach model jest informowany, ilu jednostek brakuje.

**Reguły.** Model otrzymuje pięć reguł biblioteki: pisać tylko to, co kontekst potwierdza (żadnych wymyślonych dat, materiałów, funkcji ani wydarzeń); zachowywać niepewność (jednostka wirtualna to hipoteza, nie fakt); nie przywoływać źródeł, których nie ma; pisać ciągłą prozę, bez list i nagłówków; otwarcie mówić, że kontekst jest zbyt ubogi, gdy tak jest. Prosi o jeden do trzech akapitów.

**Briefing Prezentacji.** Prezentacja nie ma własnych jednostek: model otrzymuje briefing **całego stanowiska**, wzięty z grafu, a nie z bazy danych, z nazwą stanowiska; łańcuchem toponimów (państwo → region → prowincja → gmina); miejscami z karty JS (obszary, sektory, sondaże, pomieszczenia); epokami od najstarszej do najmłodszej, każda z liczbą obecnych w niej jednostek (ta sama jednostka może być w kilku epokach, więc suma może przekroczyć całość); liczbą jednostek i ich typami oraz liczbą relacji stratygraficznych; dokumentami; osobami wymienionymi w kartach JS; tytułami rozdziałów opowieści. Instrukcje są instrukcjami Prezentacji, a nie pięcioma regułami powyżej: proszą o dwa do czterech akapitów, które powiedzą, czym jest stanowisko i gdzie się znajduje, jakie epoki obejmuje historia, jak czytać opowieść (rozdział na epokę i na działalność, z jednostkami przywołanymi z nazwy i szkicami oznaczonymi jako takie, dopóki osoba ich nie zatwierdzi) i na jakich źródłach się opiera; aby używać tylko briefingu, nie wymyślając dat ani faktów, i pomijać daną, która wydaje się dziwna, zamiast ją komentować. Proza trafia **na początek** rozdziału; karty źródeł (dokumenty) pozostają po niej, a symbole zastępcze „[da scrivere: presentazione di …]” i „[da scrivere: come si legge questo racconto…]” znikają.

**Język.** Od 5.13.128-alpha wybiera go piszący, na liście rozwijanej **Language of the prose** (język prozy) w zakładce: domyślnie jest to język narracji z pliku, jeśli plik ją ma (TempluMare: angielski), a w przeciwnym razie język QGIS. Dotyczy to prozy, którą AI pisze przez „Generate with AI” i „Regenerate chapter”, oraz tytułów nowych rozdziałów dodawanych przez „Prepare the chapters” („Presentation”, „Where it is”); rozdziały już napisane nie są tłumaczone, a ten sam stały rozdział w innym języku nie jest dodawany drugi raz. Instrukcje dla modelu istnieją po włosku i po angielsku: dla pozostałych języków (niemiecki, francuski, hiszpański, kataloński, portugalski, rumuński, grecki, arabski) model otrzymuje instrukcje angielskie z prośbą o pisanie w danym języku. Do 5.13.127-alpha proza zawsze powstawała w języku narracji: w przypadku TempluMare po angielsku, nawet przy QGIS po włosku.

**Jak jest zapisywana.** W formacie biblioteki, tym samym, który czyta EMStudio: węzeł narracji (`NarrativeNode`) z rozdziałami; każdy akapit napisany przez model jest blokiem „szkic AI” przypisanym do **autora AI** tego modelu; użyty **prompt** jest zarejestrowany jako ekstraktor powiązany ze źródłami, dzięki czemu można ustalić, o co poproszono. Jednostki przywołane w tekście są **wzmiankami** (`[[nome]]`): w pliku pozostają powiązane z węzłem jednostki, a w zakładce i w eksportach pojawiają się z jej nazwą. Wzmianka, która nie odpowiada żadnej jednostce grafu, zostaje zredukowana do zwykłych słów, bez nawiasów.

**Koszty i czas.** Model jest wywoływany **raz na rozdział**, łącznie z Prezentacją. U dostawcy sieciowego każde wywołanie ma swój koszt i czas oczekiwania (w testach z modelem sieciowym — kilkadziesiąt sekund na rozdział: stanowisko z około dziesięcioma epokami wymaga kilku minut); z Ollama lub LM Studio nic nie płacisz, ale czas zależy od komputera.

### 10.5 Krok po kroku

1. Otwórz macierz stanowiska (§10.1) i kliknij zakładkę **Narrativa** (*Narrative*). Sprawdź u góry, **którego modelu** użyje.
2. **Zamknij EMStudio**, jeśli ma otwarty plik: pyArchInit i EMStudio zapisują ten sam plik, a wygrywa ten, kto zapisze ostatni.
3. Opcjonalnie: **Prepare the chapters**, aby zobaczyć szkielet, bez AI.
4. Kliknij **Generate with AI**. Obserwuj postęp: Prezentacja, jeśli jest jeszcze „do napisania”, idzie pierwsza („Chapter 1 of 9 · Presentation”), potem rozdziały epok („Chapter 3 of 9 · …”); możesz dalej korzystać z QGIS. Na końcu pasek komunikatów mówi na przykład *„7 chapters generated, 1 failed: Modern age — …”* (z *„(cancelled)”*, jeśli przerwałeś), a lista się odświeża: napisane rozdziały mają stan „AI draft” (szkic AI).
5. **Czytaj**: wybieraj kolejne rozdziały i czytaj tekst pod listą. Sprawdzaj go ze stratygrafią: to szkic zbudowany z danych kart. Aby zobaczyć, gdzie leżą jednostki, o których mowa, kliknij ich nazwy lub użyj **Show on the map** (§10.10).
6. Jeśli rozdział cię nie przekonuje, wybierz jego wiersz i kliknij **Regenerate chapter**. Nowy szkic **zastępuje** poprzedni niezatwierdzony: jeśli chcesz zachować wcześniejszą wersję, najpierw ją wyeksportuj. Jeśli rozdział jest „truncated” (ucięty), wygeneruj go ponownie **przed** zatwierdzeniem.
7. Gdy rozdział jest w porządku, kliknij **Endorse…** (§10.6).
8. **Export…** do HTML, DOCX lub PDF (§10.7) albo **Open in EMStudio**, aby ręcznie napisać „Where it is” (gdzie się znajduje) i dopracować resztę.
9. Później możesz ponownie otworzyć macierz: narracja pozostaje (§10.8).

<!-- IMMAGINE: Screenshot della generazione in corso: riga di avanzamento «Capitolo 3 di 9 · …» e pulsante Annulla -->
![Generowanie w toku](images/36_extended_matrix_s3dgraphy/05_generazione_in_corso.png)
*Rycina 4: Generowanie w toku, z postępem i przyciskiem Cancel (Anuluj)*

Rozdział, którego nie udało się napisać, nie zatrzymuje pozostałych: podsumowanie mówi, które to były. Aby spróbować ponownie, wystarczy jeszcze raz kliknąć **Generate with AI**, który pisze tylko rozdziały wciąż „do napisania”.

### 10.6 Zatwierdzanie: kto podpisuje

Zatwierdzenie oznacza, że **osoba** bierze odpowiedzialność za tekst napisany przez model. Nigdy nie dzieje się samo: ani przy generowaniu, ani przy zapisywaniu.

1. Kliknij **Endorse…**. Otwiera się małe menu: **„This chapter”** (ten rozdział) — aktywne tylko wtedy, gdy wybrany rozdział jest w stanie „AI draft” — albo **„All chapters”** (wszystkie rozdziały), czyli wszystkie jeszcze niezatwierdzone szkice AI we wszystkich grafach pliku. Prezentację zatwierdza się jak każdy inny rozdział: wybierz ją na liście, a „This chapter” podpisze tylko ją.
2. Okno pyta **„Who endorses? Pick an author or type a new name.”** (kto zatwierdza? wybierz autora lub wpisz nowe nazwisko). Lista zawiera **autorów-ludzi już obecnych w grafie** — osoby wymienione w karcie JS jako autor karty, kierownik JS i osoba odpowiedzialna za JS — a ty możesz wpisać nowe nazwisko, które staje się nowym autorem grafu.
3. Pasek komunikatów mówi **„N blocks endorsed by `<name>`.”** (N bloków zatwierdzonych przez `<name>`) albo „Nothing to endorse.” (nic do zatwierdzenia). Plik zostaje zapisany.

<!-- IMMAGINE: Screenshot del menu Convalida… («Questo capitolo» / «Tutti i capitoli») e della finestra con la scelta dell'autore -->
![Zatwierdzanie](images/36_extended_matrix_s3dgraphy/06_convalida.png)
*Rycina 5: Zatwierdzanie: menu i wybór autora*

Bloki przechodzą ze stanu „AI draft” do „endorsed” (zatwierdzony). W wyeksportowanym dokumencie osoba pojawia się wśród odpowiedzialnych („a cura di” — pod redakcją), a model jako asystent („con l'assistenza di” — przy pomocy), i zatwierdzone akapity nie mają już znaku ⚠. Ponowne generowanie nie usuwa zatwierdzonych bloków: podpis jest aktem, który nie ginie przy przepisywaniu.

### 10.7 Eksport do HTML, DOCX lub PDF

Kliknij **Export…**: otwiera się okno zapisu z trzema formatami: „HTML page” (strona HTML, `.html`), „Word document” (dokument Word, `.docx`) i „Printable PDF” (PDF do druku, `.pdf`). Proponowana nazwa to `<sito>_narrativa`, bez rozszerzenia, w folderze em.json: rozszerzenie dodaje format wybrany w filtrze okna; rozszerzenie wpisane ręcznie (`.html`, `.docx` lub `.pdf`) ma pierwszeństwo przed filtrem. Pasek komunikatów potwierdza: „Narrative exported to `<path>`” (narrację wyeksportowano do `<path>`).

Dokument zawiera:

- tytuł narracji (na przykład „Scavo archeologico — the story of the site”), osoby odpowiedzialne („a cura di”) i model jako asystenta („con l'assistenza di”);
- **spis treści** (od 5.13.129-alpha), po tytule: rozdziały — pogrupowane według części, gdy tytuły ją wskazują, jak „Rilievo e analisi — Introduction” — pod każdym jego podtytuły, a na końcu Źródła. W HTML każda pozycja prowadzi do rozdziału; w PDF spis ma numery stron, a rozdziały są też zakładkami PDF; w Wordzie jest to prawdziwy spis treści (pole), z już wpisanymi tytułami, który Word aktualizuje o numery stron przy otwarciu pliku (odpowiedz „Tak”, gdy zapyta o aktualizację pól; w LibreOffice: prawy przycisk na spisie → Aktualizuj);
- dla każdego rozdziału prozę na początku, z jednostkami przywołanymi z nazwy, a potem listę jednostek rozdziału; dla przywołanych jednostek, które mają zdjęcia, zamiast ich wiersza jest pasek zdjęć (§10.11);
- **podtytuły** zapisane w prozie z „### ” (TempluMare ma ich dwanaście, od „Past researches”) stają się nagłówkami w HTML, w Wordzie i w PDF, a kursywa zapisana jako „\*…\*” jest kursywą także w Wordzie i w PDF (od 5.13.129-alpha; wcześniej drukowały się same znaki);
- na końcu każdego rozdziału wiersz **Źródła rozdziału** (od 5.13.129-alpha): dokumenty, na których opierają się jednostki, o których mówi rozdział — podąża się za paradanymi: jednostka → właściwość → ekstraktor (lub kombinator) → dokument — oraz te, które rozdział przywołuje sam. W HTML każde źródło jest **hotspotem**: po najechaniu myszą pojawia się karta z podglądem (pierwsza strona PDF lub obraz), typem i opisem; po kliknięciu otwiera się po prawej panel z plikiem — PDF czyta się tam, obraz widać w całości — z odnośnikiem „Open the file” (otwórz plik), ścieżką oryginału i **odczytami**, które z niego pochodzą (jednostka — właściwość, z ekstraktorem). Esc lub × zamykają panel. Plik trafia do strony, jeśli waży do 2 MB (łącznie 25 MB); powyżej tego karta i panel pokazują podgląd i odnośnik do oryginału, który otwiera się na komputerze, z którego wyeksportowano stronę. Pliki są wyszukiwane tak jak pliki karty: media wiersza dokumentu, oryginał lub jego kopia w folderze pomniejszonych; bez podłączonej bazy danych źródła mają tytuł, opis i odczyty, ale nie pliki. W Wordzie i w PDF wiersz wymienia źródła z ich opisem;
- **media wybrane** (od 5.13.130-alpha, w HTML) przyciskiem **Choose the media**: każde po swoim akapicie, z podpisem, a pod nim jednostką i nazwą pliku. Są hotspotami jak źródła: po najechaniu karta, po kliknięciu panel po prawej — obraz w całości, wideo z odtwarzaczem, a dla **modelu 3D** (GLB) **interaktywna przeglądarka**: obraca się myszą lub palcem i przybliża kółkiem. Przeglądarka używa three.js wbudowanego w stronę (od 5.13.133-alpha): działa także bez sieci; wcześniej był to model-viewer Google, wczytywany z internetu. Jeśli modelu nie da się otworzyć w przeglądarce, strona to mówi, a plik otwiera się przez „Open the file”. Duże widoki modeli są rysowane przy eksporcie, w osobnym procesie (kilka sekund dłużej); modele GLB i wideo trafiają do strony do 15 MB każde i łącznie 60 MB. W Wordzie i w PDF pozostają paski zdjęć przywołanych jednostek (§10.11);
- **jednostki rozdziału** (od 5.13.130-alpha, w HTML): zamiast kart biblioteki ułożonych jedna za drugą — jednostki, paradane, dokumenty i paski zdjęć, w rozdziale „II A.D.” TempluMare 367 notek jedna pod drugą, paradane bez informacji, do której jednostki należą — blok **Jednostki rozdziału** („104 units, 339 paradata”), z jednym wierszem na jednostkę — nazwa, typ, opis — który rozwija się w tabelę jej paradanych: właściwość, wartość i skąd pochodzi, po jednym dokumencie z jego ekstraktorami, dokument jako hotspot; oraz w zdjęcie lub widok modelu jednostki, jeśli istnieje. Dokumenty pozostają w wierszu źródeł rozdziału;
- **mapę stanowiska** (od 5.13.115-alpha, tylko w HTML), w stałej ramce: po prawej na szerokich ekranach, u góry na telefonie. Z mapą strona się poszerza (od 5.13.116-alpha), a tekst zachowuje czytelną kolumnę. W spoczynku pokazuje wszystkie jednostki grafu na jasnoszaro; po kliknięciu nazwy jednostki w tekście pokazuje **tylko jednostki okresu danego rozdziału** jako obrysy z numerem nad nimi, klikniętą **w kolorze**, i kadruje grupę; po kliknięciu tytułu rozdziału robi to samo, bez wyróżnionej jednostki. Wiersz pod mapą podaje okres i liczbę jednostek; „whole site” (całe stanowisko) wraca do pełnego widoku. Geometrie pochodzą z widoków JS i JSM bazy danych projektu w chwili eksportu (stanowisko grafu, jednostki powiązane według obszaru i numeru): przywołana jednostka bez rysunku ma odnośnik, ale nic na mapie; bez podłączonej bazy dokument nie ma mapy;
- **scenę 3D proxy** (od 5.13.132-alpha, tylko w HTML), w stałym panelu mapy: przy rysunkach i proxy — zakładki **Mapa** i **3D**; przy samych proxy — TempluMare — panel ma tylko 3D. Proxy to proxy jednostek, tak jak rysuje je EMStudio (jednostka → właściwość „geometry” → kształt → `proxies/<unità>.glb`), wzięte z bazy danych jak inne media; każde ma swoje położenie w scenie, a złożone razem pasują do siebie. W spoczynku mają kolory swoich materiałów, czyli kodowanie EM. Kliknięcie nazwy jednostki w tekście — teraz odnośnika także bez mapy — wyróżnia jej proxy, pełne i z pomarańczowym obrysem, czyni przezroczystymi proxy tego samego okresu, a pozostałe prawie niewidocznymi, i kadruje je; kliknięcie tytułu rozdziału pokazuje w pełni proxy jego okresu albo, w przypadku rozdziału zakotwiczonego w działalności, proxy jej jednostek; „whole site” wraca do całości. Obraca się myszą lub palcem i powiększa kółkiem lub dwoma palcami; po najechaniu na proxy widać jego nazwę, a kliknięcie zaznacza jego jednostkę, także na mapie. Podpis podaje okres, liczbę proxy i jednostkę („no 3D proxy” — bez proxy 3D — gdy go nie ma). Także z klawiatury (od 5.13.133-alpha): Tab przechodzi do sceny, strzałki przesuwają widok, + i − przybliżają i oddalają, Esc wraca do całego stanowiska. three.js jest w stronie: scena działa także bez sieci. Proxy trafia do strony do 15 MB, łącznie 40 MB; pominięte są liczone. Na TempluMare: 65 proxy, 2,4 MB;
- na końcu sekcję **Źródła**: dokumenty, na których opiera się opowieść, oraz pozycję „Prompt”, która przywołuje prompt zapisany w pliku. Od 5.13.129-alpha lista zawiera także źródła rozdziałów, każde z opisem, a w HTML są hotspotami jak te w rozdziałach; hotspotami są też karty „fonte” (źródło) w rozdziałach i dokumenty przywołane w tekście.

Kilka rzeczy, które warto wiedzieć:

- **niezatwierdzone szkice są uwzględniane**, każdy poprzedzony napisem „⚠︎ non validato da una persona” (niezatwierdzone przez osobę), a nagłówek podaje, ile bloków jest w tym stanie. Aby uzyskać dokument bez oznaczeń, najpierw zatwierdź (§10.6). W HTML szkic czyta się jak resztę tekstu, tą samą czcionką i na tym samym tle: nad akapitem jest wiersz ostrzeżenia, a po lewej bursztynowa linia. W Wordzie i w PDF ostrzeżenie stoi przed akapitem (w PDF w osobnym wierszu, bez znaku ⚠, §10.11);
- uwzględniane są **wszystkie rozdziały**, także te wciąż „do napisania”: ich symbol zastępczy „[da scrivere: …]” pozostaje w tekście;
- proza stoi **na początku** rozdziału, przed listą jednostek; w narracji napisanej we wcześniejszej wersji może nadal stać na końcu, co naprawia się, eksportując ponownie stanowisko (§10.8) lub przez **Prepare the chapters**;
- rysunki, które autor zaplanował w EMStudio (na przykład macierz epoki), nie są rysowane przez eksport pyArchInit: w dokumencie pozostaje symbol zastępczy;
- HTML to jeden samowystarczalny plik (także zdjęcia są osadzone, a mapa jest plikiem SVG wewnątrz pliku, bez bibliotek zewnętrznych: otwiera się także na telefonie bez sieci); DOCX otwiera się w Wordzie lub LibreOffice i wymaga pakietu `python-docx`, a PDF biblioteki ReportLab (§10.11): oba należą do wymagań wtyczki; od 5.13.129-alpha HTML zawiera w sobie także pliki źródeł, do 2 MB każdy i łącznie 25 MB: przy wielu plikach PDF strona waży więcej.
- polecenia LaTeX pozostawione w tekście — `\textit{…}`, `\emph{…}`, `\textbf{…}`, także z niezamkniętym nawiasem klamrowym, jak w jednym z tytułów TempluMare — stają się kursywą i pogrubieniem na stronie i w spisie treści (od 5.19.3-alpha); od 5.19.2-alpha mapa i scena 3D wracają także z s3dgraphy dev143+, gdzie karta w grafie zawiera tylko swój `node_uuid`;

<!-- IMMAGINE: Screenshot del documento HTML esportato: un capitolo con una bozza preceduta da «⚠︎ non validato da una persona» -->
![Wyeksportowany dokument HTML](images/36_extended_matrix_s3dgraphy/07_documento_html.png)
*Rycina 6: Wyeksportowany dokument HTML z oznaczonym niezatwierdzonym szkicem*

### 10.8 Ponowny eksport stanowiska: narracja pozostaje

Ponowny eksport stanowiska z bazy danych — przez **Pokaż macierz…**, przez **Eksportuj stanowisko do em.json…** lub w oknie „Eksportuj Extended Matrix” karty JS — **zachowuje narrację** istniejącą już w pliku docelowym: prozę, zatwierdzenia, autora AI i prompt. Epoki, które w międzyczasie powstały, dostają rozdział „do napisania”. Informuje o tym ostrzeżenie: **„Narrative kept from the previous file (N chapters).”** (zachowano narrację z poprzedniego pliku). Widzisz je na pasku komunikatów przy „Pokaż macierz…”, w podsumowaniu okna „Eksportuj Extended Matrix” oraz, przy „Eksportuj stanowisko do em.json…”, w szczegółach okna końcowego.

**Stanowisko zaimportowane z em.json** (§5) ma także narrację z zaimportowanego pliku, którą pamięć importu wstawia z powrotem do eksportu. Od 5.13.128-alpha wygrywa nowsza: jeśli plik roboczy został zapisany po imporcie — „Prepare the chapters”, „Generate with AI”, „Endorse…” albo EMStudio na tym samym pliku — przechodzi jego narracja, ze zwykłym ostrzeżeniem; jeśli em.json został zaimportowany później, pozostaje zaimportowana, a ostrzeżenie o tym mówi: *„The previous file's narrative was not kept: the em.json imported on … is newer, and its narrative wins. Backup copy of the previous file in ….”* (narracja poprzedniego pliku nie została zachowana: em.json zaimportowany … jest nowszy i obowiązuje jego narracja; kopia zapasowa poprzedniego pliku w …). Do 5.13.127-alpha zawsze wygrywała zaimportowana: rozdziały przygotowane i napisane w panelu znikały przy następnym ponownym eksporcie, a ostrzeżenie niesłusznie obwiniało postać pliku.

**Inne zmiany** wprowadzone w pliku w EMStudio — położenia węzłów, przepisane opisy — **nie przetrwają**, jak dotąd: plik jest generowany od nowa z bazy danych. Zachowywana jest tylko narracja.

Przed nadpisaniem pliku zawierającego narrację pyArchInit tworzy obok niego **kopię zapasową**: `<sito>.em.json.bak` (przy każdym ponownym eksporcie zastępuje poprzednią kopię).

Jeśli poprzedni plik był podzielony według sondaży (wersje do 5.13.108-alpha mogły eksportować jeden graf na sondaż), przy pierwszym ponownym eksporcie nowy plik ma **jeden graf** dla całego stanowiska: grafy mają różne nazwy i narracja **nie może przejść** do nowego pliku. Informuje o tym ostrzeżenie: *„The previous file's narrative (graphs: …) did not travel into the new file (graphs: …): the file shape changed. Backup copy in …”* (narracja poprzedniego pliku nie przeszła do nowego pliku: zmieniła się postać pliku; kopia zapasowa w …). Tekst nie jest stracony: jest w kopii `.bak`, która jednak zostanie zastąpiona przy następnym ponownym eksporcie pliku z narracją — zabezpiecz ją. Jeśli potrzebujesz starej narracji, otwórz tę kopię (zmieniając jej nazwę na plik `.em.json` o innej nazwie); w przeciwnym razie wygeneruj rozdziały ponownie w nowym pliku (§10.5). Od 5.13.109-alpha plik ma zawsze jeden graf, a narracja przechodzi z jednego ponownego eksportu do następnego.

Jeśli poprzedniego pliku nie da się odczytać (na przykład plik zapisany do połowy), eksport i tak przebiega dalej: nieczytelny plik zostaje **przemianowany** na `<sito>.em.json.broken`, a ostrzeżenie mówi *„The previous file cannot be read (…): its narrative, if any, was not kept.”* (poprzedniego pliku nie da się odczytać: jego narracja, jeśli była, nie została zachowana).

> **Narracja nie znajduje się w bazie danych pyArchInit: istnieje tylko w em.json.** Kopia zapasowa bazy jej nie obejmuje. Od czasu do czasu skopiuj folder `pyarchinit_EM_folder`.

### 10.9 Z pozycji „Eksportuj stanowisko do em.json…”

Pozycja **Extended Matrix → Eksportuj stanowisko do em.json…** zapisuje ten sam plik `<sito>.em.json` w `pyarchinit_EM_folder`. Na końcu pokazuje „Wyeksportowano `<percorso>`”, z liczbą węzłów, krawędzi i ostrzeżeń (treść ostrzeżeń jest w szczegółach okna), oraz **trzy przyciski**:

| Przycisk | Co robi |
|---------|-------------|
| **Otwórz w EMStudio** | Otwiera plik w EMStudio; jeśli nie jest zainstalowany, proponuje instalację. |
| **Narracja z AI** | Pojawia się **tylko wtedy, gdy ustawiono AI** (§10.2): otwiera panel macierzy od razu na zakładce Narracja. |
| **Zamknij** | Zamyka okno. |

<!-- IMMAGINE: Screenshot della finestra finale di «Esporta sito in em.json…» con i tre bottoni -->
![Eksportuj stanowisko do em.json: trzy przyciski](images/36_extended_matrix_s3dgraphy/08_esporta_tre_bottoni.png)
*Rycina 7: Okno końcowe „Eksportuj stanowisko do em.json…”*

### 10.10 Jednostki na mapie

Od wersji **5.13.108-alpha** zakładka Narracja przenosi na **mapę QGIS** jednostki, o których mówi rozdział, na dwa sposoby:

- **Jedna jednostka: kliknij jej nazwę.** W tekście wybranego rozdziału nazwy przywołanych jednostek są **odnośnikami**: kliknięcie zaznacza tę jednostkę na wczytanej warstwie JS i kadruje na niej mapę, z mignięciem. Niczego nie otwiera.
- **Wszystkie razem: „Show on the map”** (pokaż na mapie), w drugim rzędzie przycisków, między „Prepare the chapters” a „Export…”. Zaznacza i kadruje razem wszystkie jednostki, o których mówi wybrany rozdział: te przywołane w prozie albo, jeśli proza nie przywołuje żadnej (na przykład dlatego, że rozdział nie jest jeszcze napisany), wszystkie jednostki jego pasa (epoki). Zaznaczenie jest jedno na warstwę — zastępuje poprzednie — a kadr obejmuje wszystkie znalezione geometrie, które migają.

<!-- IMMAGINE: Screenshot di QGIS con le unità del capitolo selezionate sulla mappa e, in alto, la barra dei messaggi «Evidenziate 5 unità su 6 in «US view» (7 geometrie). Non disegnate: 1.US9.» -->
![Jednostki rozdziału na mapie](images/36_extended_matrix_s3dgraphy/09_unita_sulla_mappa.png)
*Rycina 8: Jednostki, o których mówi rozdział, zaznaczone na mapie, oraz pasek komunikatów*

Potrzebna jest warstwa z geometriami JS już wczytana do projektu, na przykład **widok JS** (US view) pyArchInit: zakładka szuka jej wśród wczytanych warstw, tak jak przycisk „Przybliż do geometrii” w zakładce Unità (tutorial 01), rozpoznając jednostki po polach `sito`, `area` i `us`. **Projekt nie jest modyfikowany**: nie dodaje się żadnej warstwy, zmieniają się tylko zaznaczenie i kadr mapy. Od **5.13.110-alpha**, jeśli kilka warstw ma te same pola — jak widok JS (poligony) i widok rzędnych (punkty) — zakładka najpierw próbuje najpełniejszej geometrii: poligonów, potem linii, potem punktów; kolejność warstw w legendzie liczy się tylko wtedy, gdy wszystko inne jest równe. Dotyczy to także przycisku „Przybliż do geometrii”: nie trzeba już umieszczać widoku JS na górze legendy.

Pasek komunikatów („Narrative”) mówi, co znaleziono, na przykład *„Highlighted 5 of 6 units in “US view” (7 geometries). Not drawn: 1.US9.”* (wyróżniono 5 z 6 jednostek w „US view” (7 geometrii); nienarysowane: 1.US9). W cudzysłowie jest warstwa, w której znaleziono jednostki, z nazwą, jaką ma w panelu warstw QGIS; jednostka może mieć więcej niż jedną geometrię, więc geometrii może być więcej niż jednostek. Szukane są tylko jednostki będące wierszami karty JS: dokument ani węzeł ciągłości nie mają geometrii i nie wchodzą do zliczenia. Jeśli nienarysowanych jednostek jest więcej niż pięć, nazwy kończą się na pierwszych pięciu, po których następuje „…” i suma.

Kliknięcie nazwy, która nie jest wierszem karty JS, niczego nie znajduje, a pasek o tym informuje. Jeśli żadna wczytana warstwa nie ma pól pozwalających rozpoznać jednostki, komunikat o tym mówi: wczytaj widok JS (§10.13).

### 10.11 Zdjęcia jednostek i PDF

Od wersji **5.13.108-alpha** narracja pokazuje także **zdjęcia** jednostek, o których mówi — w tekście zakładki i w eksportach — i można ją zapisać także jako **PDF do druku**.

**W tekście rozdziału.** Pod akapitem, w którym jednostka jest wymieniona po raz pierwszy, pojawiają się **maksymalnie dwie miniatury** jej mediów: są to te same, co w zakładce Unità, odczytane z folderu miniatur projektu, a pod nimi drobnym drukiem nazwa jednostki i mediów. Jeśli jednostka jest wymieniona ponownie w tym samym rozdziale, zdjęcia się nie powtarzają.

**W eksportach.** We wszystkich trzech formatach, dla każdej jednostki przywołanej w prozie, która ma obrazy na dysku, **pasek z jednym lub dwoma zdjęciami obok siebie** zastępuje wiersz tekstu jednostki, z nazwą jednostki jako podpisem: używana jest pomniejszona kopia, jeśli istnieje, a w przeciwnym razie miniatura. Jednostki nieprzywołane w prozie pozostają wierszem tekstu. Zdjęcia są osadzone w pliku: HTML i DOCX zapisuje biblioteka s3dgraphy, PDF — pyArchInit.

**PDF do druku.** To format A4 tworzony za pomocą ReportLab, czcionką Cambria jak inne pliki PDF wtyczki (jeśli pliku czcionki nie ma w folderze `bin` pyArchInit, używana jest Helvetica). Zawiera tytuł, osoby odpowiedzialne („a cura di”) i model jako asystenta („con l'assistenza di”); na początku, jeśli są niezatwierdzone szkice, pojawia się też ostrzeżenie z ich liczbą; następnie wszystkie rozdziały, jak w innych formatach, każdy z prozą — przywołane jednostki zapisane z nazwy, a przed każdym niezatwierdzonym akapitem wiersz „non validato da una persona” (niezatwierdzone przez osobę), bez znaku ⚠ — po której następują zdjęcia z podpisem i pozostałe jednostki drobnym drukiem; na końcu źródła. W stopce jest „Generated by pyArchInit on …” (wygenerowano przez pyArchInit dnia …) z datą i numerem strony.

<!-- IMMAGINE: Screenshot affiancati: il testo di un capitolo con le anteprime sotto la prima menzione di un'unità, e una pagina del PDF stampabile con la striscia di foto e la didascalia -->
![Zdjęcia jednostek w tekście i w PDF](images/36_extended_matrix_s3dgraphy/10_foto_e_pdf.png)
*Rycina 9: Zdjęcia jednostek w tekście rozdziału i na stronie PDF*

**Co jest potrzebne.** Zdjęć nie ma w em.json: są odczytywane z bazy danych projektu i jej folderów. Potrzebne są więc podłączona baza danych (macierz otwarta z projektu), ścieżki **Thumbnail path** i **Image resize** ustawione w konfiguracji (tutorial 01) i pliki obecne na dysku; dla tekstu wystarczy folder miniatur. Obrazy w archiwum zdalnym nie są używane. Jeśli czegoś brakuje, nie ma żadnego komunikatu: zdjęcia po prostu się nie pojawiają, a eksport i tak się udaje (§10.13).

### 10.12 Ostrzeżenia

- **Zamknij EMStudio przed generowaniem lub zatwierdzaniem.** Jeśli EMStudio ma otwarty plik, wygrywa ten, kto zapisze ostatni.
- **AI pisze tylko na podstawie tego, co znajdzie w grafie, i może się mylić.** Reguły ją hamują, ale nie czynią nieomylną: przeczytaj każdy rozdział przed zatwierdzeniem.
- **U dostawcy sieciowego dane opuszczają komputer.** Briefing każdego rozdziału (nazwy, definicje, opisy i relacje jednostek) oraz briefing Prezentacji (nazwa stanowiska, toponimy, miejsca, epoki, dokumenty i nazwiska osób wymienionych w kartach JS) są wysyłane do wybranej usługi; z Ollama lub LM Studio pozostają lokalnie.
- **Plik jest zapisywany na końcu.** Generowanie zapisuje po zakończeniu, nawet jeśli je przerwałeś: nie zamykaj QGIS, gdy AI pisze. Zapis jest bezpieczny: plik jest zapisywany obok, ponownie odczytywany i dopiero wtedy zastępuje właściwy; jeśli coś pójdzie nie tak, **poprzedni plik pozostaje bez zmian**.
- **Nie otwieraj ponownie macierzy, gdy AI pisze.** Zakładka pozostaje przy poprzednim pliku i ostrzega: *„Generation in progress: wait for it to finish, or press Cancel, before changing file.”* (trwa generowanie: przed zmianą pliku poczekaj na zakończenie lub naciśnij Cancel).
- **Tekst edytuje się w EMStudio**, a nie w pyArchInit.
- Narracja i węzły, które ją podtrzymują (autor AI, prompt), **nie pojawiają się na rysunku macierzy**.

### 10.13 Rozwiązywanie problemów

| Komunikat (it / en) | Przyczyna | Rozwiązanie |
|---------------------|-------|---------|
| «Nessuna AI impostata…» / “No AI configured…” | Żadne z czterech okien z §10.2 nie ma modelu (a w przypadku OpenAI i Anthropic — klucza API). | Ustaw dostawcę i model — oraz klucz — w jednym z tych okien, a następnie **otwórz macierz ponownie**: zakładka odczytuje ustawienia tylko przy otwarciu. Nawet bez AI możesz przygotować rozdziały, zatwierdzać, eksportować i otwierać EMStudio. |
| «Nessuna narrativa nel file…» / “No narrative in the file…” | Plik nie ma jeszcze narracji (to normalne za pierwszym razem). | Kliknij **Prepare the chapters** (szkielet) lub **Generate with AI** (szkielet i proza). Liczba N obejmuje rozdziały epok i działalności, które będzie miał szkielet (epoka bez jednostek nie ma rozdziału); komunikat „Chapters prepared” liczy także „Presentation” i ewentualnie „Where it is”. „Generate with AI” pisze także „Presentation”, której N nie liczy: postęp liczy o jeden rozdział więcej. |
| «EMStudio non risulta installato…» / “EMStudio is not installed…” | Programu nie znaleziono na komputerze. | Użyj pozycji menu **Extended Matrix → Zainstaluj EMStudio…** (pozycja ma tę nazwę w każdym języku QGIS). |
| «troncato» / “truncated” obok stanu | Model zatrzymał się na limicie długości i tekst urywa się w połowie. | Przed zatwierdzeniem użyj **Regenerate chapter**; jeśli się powtarza, dokończ rozdział w EMStudio. |
| «N capitoli generati, M falliti: `<titolo>` — `<motivo>`» / “N chapters generated, M failed: …” | Dostawca odrzucił żądanie (nieprawidłowy klucz, limit, niedostępny model) albo lokalny serwer nie odpowiada. „il modello non ha scritto niente” (model nic nie napisał) oznacza, że odpowiedź była pusta. | Usuń przyczynę i ponownie kliknij **Generate with AI**: napisze tylko rozdziały, które pozostały „do napisania”. |
| «Il file precedente non si legge (…)» / “The previous file cannot be read (…)” | Przy ponownym eksporcie istniejący plik nie był czytelnym em.json. | Eksport przebiegł dalej: nieczytelny plik zachowano obok jako `….broken`, a zawarta w nim narracja, jeśli była, nie przeszła do nowego pliku. Jeśli jej potrzebujesz, odzyskaj ją z tego pliku lub z kopii zapasowej. |
| «La narrativa del file precedente (grafi: …) non è passata nel file nuovo…» / “The previous file's narrative (graphs: …) did not travel into the new file…” | Poprzedni plik był podzielony według sondaży (wersje do 5.13.108-alpha): grafy mają różne nazwy i narracja nie może przejść. | Poprzedni plik jest w kopii `.bak`: otwórz ją, jeśli potrzebujesz starej narracji, albo wygeneruj rozdziały ponownie w nowym pliku. |
| «Non sono riuscito a scrivere … Il file precedente è intatto.» / “Could not write … The previous file is intact.” | Zapis się nie powiódł (pełny dysk, zablokowany plik, uprawnienia). | Usuń przyczynę i powtórz: rozdziały wygenerowane w tej sesji nie zostały zapisane. |
| «DocX export needs python-docx — install the extra: …» (zawsze po angielsku) | Pakiet `python-docx` nie jest zainstalowany w Pythonie QGIS: jest potrzebny tylko do DOCX. | Zainstaluj `python-docx` (należy do wymagań wtyczki) albo eksportuj do HTML, który niczego nie wymaga. |
| «Nessuno dei layer caricati porta i campi per riconoscere le unità…» / “None of the loaded layers has the fields to recognise the units…” | W otwartym projekcie nie ma żadnej warstwy z polami `sito`, `area` i `us` jednostek (na przykład widoku JS pyArchInit): zakładka szuka tylko wśród już wczytanych warstw. | **Wczytaj widok JS** pyArchInit (lub warstwę z tymi samymi polami) do projektu i ponownie kliknij nazwę lub **Show on the map**. Zakładka sama nie dodaje warstw. Od 5.13.110-alpha nie trzeba umieszczać go na górze legendy: przy takich samych polach zakładka najpierw próbuje poligonów (§10.10). Wczytany z karty JS z wybranym stylem (okno „Wybór stylu”, tutorial 14) widok JS pokazuje też numer jednostki w kółku. Od 5.13.111-alpha także widok rzędnych (punkty), wczytany z karty JS, pokazuje rzędną (dwa miejsca po przecinku) nad symbolem. Styl i etykiety widoku ustawia się w oknie „Style widoków” (tutorial 14); od 5.13.112-alpha zapisany tam styl domyślny decyduje przy wczytywaniu. |
| Brak komunikatu: zdjęcia nie pojawiają się ani w tekście rozdziału, ani w eksportach | Zdjęcia są odczytywane z bazy danych projektu i jej folderów, a czegoś brakuje: baza nie jest podłączona (macierz otwarto bez niej), ścieżka **Thumbnail path** nie istnieje na tym komputerze lub jest archiwum zdalnym, plików nie ma na dysku albo jednostka nie jest wierszem karty JS lub nie ma mediów. | Sprawdź w zakładce **Unità**: jeśli tam jednostka pokazuje swoje miniatury, znajdziesz je też tutaj. W przeciwnym razie otwórz macierz z projektu, sprawdź **Thumbnail path** i **Image resize** w konfiguracji (tutorial 01) oraz czy pliki są na komputerze: obrazy w archiwum zdalnym nie są uwzględniane. Eksport i tak się udaje, bez zdjęć. |

---

## Odniesienia

- Zgłoszenie upstream LocationNodeGroup: https://github.com/zalmoxes-laran/s3Dgraphy/issues/5
- Repozytorium pyarchinit: https://github.com/pyarchinit/pyarchinit
- yEd Graph Editor: https://www.yworks.com/products/yed
- Biblioteka s3dgraphy: https://github.com/zalmoxes-laran/s3Dgraphy
