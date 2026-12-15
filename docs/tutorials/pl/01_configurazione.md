# PyArchInit - Przewodnik po konfiguracji

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Dostęp do konfiguracji](#dostęp-do-konfiguracji)
3. [Zakładka Parametry połączenia](#zakładka-parametry-połączenia)
4. [Zakładka Instalacja bazy danych](#zakładka-instalacja-bazy-danych)
5. [Zakładka Narzędzia importu](#zakładka-narzędzia-importu)
6. [Zakładka Graphviz](#zakładka-graphviz)
7. [Zakładka PostgreSQL](#zakładka-postgresql)
8. [Zakładka Pomoc](#zakładka-pomoc)
9. [Zakładka FTP to Lizmap](#zakładka-ftp-to-lizmap)
10. [Przestrzeń robocza paradanych (tylko PostgreSQL)](#przestrzeń-robocza-paradanych-tylko-postgresql)

---

## Wprowadzenie

Okno konfiguracji PyArchInit pozwala ustawić wszystkie parametry potrzebne do prawidłowego działania wtyczki. Zanim zaczniesz dokumentować wykopaliska archeologiczne, musisz poprawnie skonfigurować połączenie z bazą danych i ścieżki do zasobów.

<!-- VIDEO: Introduzione alla configurazione di PyArchInit -->
<!-- Inserire link YouTube o percorso video locale -->
> **Samouczek wideo**: [Wstaw link do wideo wprowadzającego do konfiguracji]

---

## Dostęp do konfiguracji

Aby otworzyć konfigurację:
1. Otwórz QGIS
2. Menu **PyArchInit** → **Config**

Możesz też kliknąć ikonę **Ustawienia** na pasku narzędzi PyArchInit.

<!-- IMMAGINE: Screenshot menu accesso configurazione -->
![Accesso alla configurazione](images/01_configurazione/01_menu_config.png)
*Rycina 1: Otwieranie okna konfiguracji z menu PyArchInit*

<!-- IMMAGINE: Screenshot toolbar PyArchInit -->
![Toolbar PyArchInit](images/01_configurazione/02_toolbar_config.png)
*Rycina 2: Ikona konfiguracji na pasku narzędzi*

---

## Zakładka Parametry połączenia

To główna zakładka służąca do konfigurowania połączenia z bazą danych.

<!-- IMMAGINE: Screenshot completo tab Parametri di Connessione -->
![Tab Parametri di Connessione](images/01_configurazione/03_tab_parametri_connessione.png)
*Rycina 3: Zakładka Parametry połączenia - widok pełny*

### Sekcja DB Settings

| Pole | Opis |
|-------|-------------|
| **Database** | Wybierz typ bazy danych: `sqlite` (lokalna) lub `postgres` (serwer) |
| **Host** | Adres serwera PostgreSQL (np. `localhost` lub IP serwera) |
| **DBname** | Nazwa bazy danych (np. `pyarchinit`) |
| **Port** | Port połączenia (domyślnie: `5432` dla PostgreSQL) |
| **User** | Nazwa użytkownika do połączenia |
| **Password** | Hasło użytkownika |
| **SSL Mode** | Tryb SSL dla PostgreSQL: `allow`, `prefer`, `require`, `disable` |

<!-- IMMAGINE: Screenshot sezione DB Settings -->
![DB Settings](images/01_configurazione/04_db_settings.png)
*Rycina 4: Sekcja DB Settings*

#### Wybór bazy danych

**SQLite/Spatialite** (zalecana do pracy jednego użytkownika):
- Lokalna baza danych, serwer nie jest potrzebny
- Idealna do projektów indywidualnych lub niewielkich
- Plik `.sqlite` jest zapisywany w folderze `pyarchinit_DB_folder`

<!-- IMMAGINE: Screenshot configurazione SQLite -->
![Configurazione SQLite](images/01_configurazione/05_config_sqlite.png)
*Rycina 5: Przykładowa konfiguracja dla SQLite*

**PostgreSQL/PostGIS** (zalecana dla zespołów):
- Baza danych na serwerze, dostęp wieloużytkownikowy
- Wymaga zainstalowanego PostgreSQL z rozszerzeniem PostGIS
- Obsługuje zarządzanie użytkownikami i uprawnieniami
- Idealna do dużych projektów z wieloma operatorami

**Jeśli serwer nie odpowiada** (wyłączony, awaria sieci lub VPN), pyArchInit czeka najwyżej **10 sekund**, a potem informuje, że połączenie się nie powiodło, zamiast blokować QGIS. W przypadku wolnej sieci możesz wydłużyć ten czas: w QGIS, **Ustawienia → Opcje → System → Środowisko**, dodaj zmienną `PGCONNECT_TIMEOUT` z liczbą sekund (na przykład `30`) i uruchom ponownie QGIS.

<!-- IMMAGINE: Screenshot configurazione PostgreSQL -->
![Configurazione PostgreSQL](images/01_configurazione/06_config_postgres.png)
*Rycina 6: Przykładowa konfiguracja dla PostgreSQL*

<!-- VIDEO: Come configurare la connessione al database -->
> **Samouczek wideo**: [Wstaw link do wideo o konfiguracji bazy danych]

### Sekcja Path Settings

| Pole | Opis | Przycisk |
|-------|-------------|---------|
| **Thumbnail path** | Ścieżka, w której zapisywane są miniatury obrazów | `...` aby przeglądać |
| **Image resize** | Ścieżka dla obrazów o zmienionym rozmiarze | `...` aby przeglądać |
| **Logo path** | Ścieżka własnego logo do raportów | `...` aby przeglądać |

> **Przy pierwszym uruchomieniu obie ścieżki wypełniają się same.** pyArchInit tworzy
> `pyarchinit_Thumbnails_folder` (miniatury) i `pyarchinit_Resize_folder`
> (obrazy o zmienionym rozmiarze) w folderze danych, wpisuje obie
> ścieżki do powyższych pól i rysuje w nich obrazy mediów z
> przykładowej bazy danych: **po trzy na rekord** dla JS, ceramiki, zabytków, grobów,
> struktur i UT. To obrazy zastępcze i jest to na nich napisane — służą do pokazania,
> jak karta wyświetla media, nie są fotografiami z wykopalisk. **Jeśli oba
> pola zostały już przez ciebie wypełnione, nie są ruszane**, nawet jeśli wskazują
> na `webdav://`.

<!-- IMMAGINE: Screenshot sezione Path Settings -->
![Path Settings](images/01_configurazione/07_path_settings.png)
*Rycina 7: Sekcja Path Settings*

#### Obsługiwane ścieżki zdalne

PyArchInit obsługuje także zdalne przechowywanie danych:
- **Google Drive**: `gdrive://folder/path/`
- **Dropbox**: `dropbox://folder/path/`
- **Amazon S3**: `s3://bucket/path/`
- **Cloudinary**: `cloudinary://cloud_name/folder/`
- **WebDAV**: `webdav://server/path/`
- **HTTP/HTTPS**: `https://server/path/`

<!-- IMMAGINE: Screenshot configurazione storage remoto -->
![Storage Remoto](images/01_configurazione/08_remote_storage.png)
*Rycina 8: Przykładowa konfiguracja zdalnego przechowywania*

> **Konfiguracja mediów na WebDAV.** Aby używać serwera WebDAV jako magazynu obrazów:
>
> 1. **Dane logowania** — okno **Remote Storage Config**, zakładka **WebDAV**: wpisz *Username* i *Password*.
> 2. **Verify SSL** (w tej samej zakładce) — jeśli serwer używa **certyfikatu z podpisem własnym** (typowe dla serwerów pod samym adresem IP lub na niestandardowym porcie HTTPS), ustaw **„Verify SSL” → No (Self-signed certificates)**: przy włączonej weryfikacji na serwerze z certyfikatem z podpisem własnym połączenie kończy się niepowodzeniem bez żadnego komunikatu. W przypadku serwerów z ważnym certyfikatem (np. Nextcloud/ownCloud) pozostaw **Yes (Verify certificates)**, czyli wartość domyślną.
> 3. **Ścieżki** — w polach **Thumbnail path** i **Thumbnail resize** użyj formatu `webdav://server:porta/cartella/` (np. `webdav://192.0.2.10:5006/pyarchinit_media/thumb_resize/`).
> 4. **Uruchom ponownie QGIS** po zapisaniu, aby nowe ustawienia przechowywania zostały zastosowane.

### Folder danych pyArchInit 5 (`~/pyarchinit_5`)

pyArchInit 5 przechowuje wszystkie swoje dane robocze — `config.cfg`, bazy danych, eksporty, kopie zapasowe, paradane i folder `bin/` z narzędziami AI — w osobnym folderze w katalogu domowym użytkownika: **`~/pyarchinit_5/`**.

Jest on oddzielony od klasycznego pyArchInit, który nadal korzysta z **`~/pyarchinit/`**. Obie wersje **nie** współdzielą więc danych, co oznacza, że możesz uruchamiać pyArchInit 5, a poprzednia instalacja i jej bazy danych pozostają nienaruszone.

**Pierwsze uruchomienie — kopiowanie istniejących danych.** Gdy pyArchInit 5 uruchamia się po raz pierwszy, a `~/pyarchinit_5` jeszcze nie istnieje, natomiast istnieje wcześniejsza instalacja `~/pyarchinit`, pojawia się okno dialogowe z pytaniem, czy skopiować konfigurację i bazy danych do nowego folderu:

- Wybierz **Tak**, aby skopiować `pyarchinit_DB_folder` (czyli `config.cfg` i bazy danych SQLite) do `~/pyarchinit_5` i od razu kontynuować pracę z istniejącymi danymi.
- **Folder `bin/` nie jest kopiowany**, ponieważ zawiera duże zasoby AI (środowiska wirtualne SAM i pottery, modele CLIP, indeksy FAISS, pliki z kluczami API). Odtwórz je, uruchamiając ponownie odpowiednie funkcje AI, albo skopiuj ręcznie `~/pyarchinit/bin` do `~/pyarchinit_5/bin`.
- Jeśli wybierzesz **Nie**, pyArchInit 5 po prostu utworzy nową, pustą strukturę folderów, jak przy czystej instalacji.

> **Nowość w 5.13.16-alpha — czytelniejsze pierwsze uruchomienie.**
> - Pytanie „skopiować konfigurację i bazy danych do nowego folderu `~/pyarchinit_5`?” pojawia się teraz zawsze na wierzchu, przed wszystkimi oknami. Wcześniej, zwłaszcza w systemie Windows, mogło pozostać ukryte za QGIS lub za ekranem powitalnym i uruchamianie wydawało się zawieszone. Odpowiedz **Tak** lub **Nie**, aby kontynuować.
> - Podczas instalacji brakujących pakietów Pythona ekran powitalny pyArchInit pozostaje na wierzchu z paskiem postępu, który pokazuje pakiet n z N, procent i czas, jaki upłynął. Instalacja może potrwać kilka minut: nie zamykaj QGIS. W systemie Windows podczas instalacji nie otwierają się okna konsoli.

> **Nowość w 5.13.17-alpha — QGIS 4 i kilka wersji QGIS na tym samym komputerze.**
> - Pakiety Pythona pyArchInit są instalowane za pomocą Pythona tej wersji QGIS, której używasz (na przykład Python 3.12 w QGIS 4). Wcześniej, gdy QGIS 3 i QGIS 4 były zainstalowane razem w systemie macOS, pakiety instalowały się dla Pythona QGIS 3, a QGIS 4 zatrzymywał się z błędem `No module named 'psycopg2._psycopg'`.
> - Jeśli folder wtyczki zawiera pakiety zainstalowane dla innego Pythona (na przykład profil QGIS 3 skopiowany do QGIS 4), przy uruchomieniu pyArchInit przenosi je do folderu `ext_libs_cp39` (nazwa wskazuje wersję Pythona) i instaluje ponownie te, które są potrzebne: za pierwszym razem może to potrwać kilka minut, a postęp widać na ekranie powitalnym. Komunikat pojawia się w panelu dziennika QGIS, w zakładce „PyArchInit”.
> - Foldery `ext_libs_cp…` można usunąć. Jeśli używasz tej samej wtyczki z dwóch wersji QGIS, pyArchInit przywraca na miejsce właściwy folder zamiast instalować pakiety ponownie.

**Własna lokalizacja (zaawansowane).** Aby użyć innego folderu danych, ustaw zmienną środowiskową `PYARCHINIT_HOME` przed uruchomieniem QGIS; gdy jest ustawiona, zastępuje domyślną ścieżkę `~/pyarchinit_5`.

### Sekcja Experimental

| Pole | Opis |
|-------|-------------|
| **Experimental** | Włącza funkcje eksperymentalne (`Si`/`No`) |

### Sekcja Aktywacja stanowiska

| Pole | Opis |
|-------|-------------|
| **Aktywuj zapytanie stanowiska** | Wybiera aktywne stanowisko, aby filtrować dane w kartach |

Ta opcja jest kluczowa, gdy pracujesz z wieloma stanowiskami archeologicznymi w tej samej bazie danych. Po wybraniu stanowiska wszystkie karty będą pokazywać tylko dane dotyczące tego stanowiska.

<!-- IMMAGINE: Screenshot selezione sito attivo -->
![Selezione Sito](images/01_configurazione/09_selezione_sito.png)
*Rycina 9: Wybór aktywnego stanowiska*

### Przyciski akcji

| Przycisk | Funkcja |
|---------|----------|
| **Zapisz parametry** | Zapisuje wszystkie skonfigurowane ustawienia |
| **Aktualizuj bazę danych** | Aktualizuje schemat istniejącej bazy danych bez utraty danych |

### Funkcje wyrównywania bazy danych

| Przycisk | Opis |
|---------|-------------|
| **Wyrównaj Postgres** | Wyrównuje i aktualizuje strukturę bazy danych PostgreSQL |
| **Wyrównaj Spatialite** | Wyrównuje i aktualizuje strukturę bazy danych SQLite |
| **EPSG code** | Wpisz kod EPSG układu odniesienia bazy danych |

<!-- IMMAGINE: Screenshot bottoni allineamento -->
![Allineamento Database](images/01_configurazione/10_allineamento_db.png)
*Rycina 10: Przyciski wyrównywania bazy danych*

### Summary (podsumowanie)

Sekcja Summary pokazuje podsumowanie bieżących ustawień w formacie HTML.

<!-- IMMAGINE: Screenshot sezione Summary -->
![Summary](images/01_configurazione/11_summary.png)
*Rycina 11: Sekcja Summary z podsumowaniem konfiguracji*

---

## Zakładka Instalacja bazy danych

Ta zakładka pozwala utworzyć nową bazę danych od zera.

<!-- IMMAGINE: Screenshot completo tab Installazione DB -->
![Tab Installazione DB](images/01_configurazione/12_tab_installazione_db.png)
*Rycina 12: Zakładka Instalacja bazy danych - widok pełny*

<!-- VIDEO: Come installare un nuovo database -->
> **Samouczek wideo**: [Wstaw link do wideo o instalacji bazy danych]

### Zainstaluj bazę danych (PostgreSQL/PostGIS)

| Pole | Opis |
|-------|-------------|
| **host** | Adres serwera (domyślnie: `localhost`) |
| **port (5432)** | Port serwera PostgreSQL |
| **user** | Użytkownik z uprawnieniami do tworzenia baz danych (np. `postgres`) |
| **password** | Hasło użytkownika |
| **db name** | Nazwa nowej bazy danych (domyślnie: `pyarchinit`) |
| **Wybierz SRID** | Przestrzenny układ odniesienia (np. `4326` dla WGS84, `32632` dla UTM 32N) |

<!-- IMMAGINE: Screenshot installazione PostgreSQL -->
![Installazione PostgreSQL](images/01_configurazione/13_install_postgres.png)
*Rycina 13: Formularz instalacji bazy danych PostgreSQL*

**Przycisk Zainstaluj**: tworzy bazę danych ze wszystkimi potrzebnymi tabelami.

### Zainstaluj bazę danych (SpatiaLite)

| Pole | Opis |
|-------|-------------|
| **db name** | Nazwa pliku bazy danych (domyślnie: `pyarchinit`) |
| **Wybierz SRID** | Przestrzenny układ odniesienia |

<!-- IMMAGINE: Screenshot installazione SQLite -->
![Installazione SQLite](images/01_configurazione/14_install_sqlite.png)
*Rycina 14: Formularz instalacji bazy danych SQLite*

**Przycisk Zainstaluj**: tworzy lokalną bazę danych SQLite.

### Popularne SRID we Włoszech

| SRID | Opis |
|------|-------------|
| 4326 | WGS 84 (współrzędne geograficzne) |
| 32632 | WGS 84 / UTM zone 32N (północne Włochy) |
| 32633 | WGS 84 / UTM zone 33N (środkowe i południowe Włochy) |
| 3003 | Monte Mario / Italy zone 1 (Gauss-Boaga zachód) |
| 3004 | Monte Mario / Italy zone 2 (Gauss-Boaga wschód) |

<!-- IMMAGINE: Mappa zone UTM Italia -->
![Zone UTM Italia](images/01_configurazione/15_zone_utm_italia.png)
*Rycina 15: Mapa stref UTM we Włoszech*

---

## Zakładka Narzędzia importu

Ta zakładka pozwala importować dane z innych baz danych lub plików CSV.

<!-- IMMAGINE: Screenshot completo tab Tool di Importazione -->
![Tab Tool Importazione](images/01_configurazione/16_tab_importazione.png)
*Rycina 16: Zakładka Narzędzia importu - widok pełny*

<!-- VIDEO: Come importare dati da un altro database -->
> **Samouczek wideo**: [Wstaw link do wideo o imporcie danych]

### Sekcja Import danych

#### Źródłowa baza danych (zasób)

| Pole | Opis |
|-------|-------------|
| **Database** | Typ źródłowej bazy danych (`sqlite` lub `postgres`) |
| **Host/Port/Username/Password** | Dane logowania do źródłowej bazy PostgreSQL |
| **...** | Wybiera źródłowy plik SQLite |

<!-- IMMAGINE: Screenshot database sorgente -->
![Database Sorgente](images/01_configurazione/17_db_sorgente.png)
*Rycina 17: Konfiguracja źródłowej bazy danych*

#### Docelowa baza danych

| Pole | Opis |
|-------|-------------|
| **Database** | Typ docelowej bazy danych |
| **Host/Port/Username/Password** | Dane logowania do docelowej bazy PostgreSQL |
| **...** | Wybiera docelowy plik SQLite |

<!-- IMMAGINE: Screenshot database destinazione -->
![Database Destinazione](images/01_configurazione/18_db_destinazione.png)
*Rycina 18: Konfiguracja docelowej bazy danych*

### Tabele dostępne do importu

| Tabela | Opis |
|---------|-------------|
| SITE | Stanowiska archeologiczne |
| US | Jednostki stratygraficzne |
| PERIODIZZAZIONE | Periodyzacja i fazy |
| INVENTARIO_MATERIALI | Inwentarz zabytków |
| TMA | Tabele materiałów archeologicznych |
| TMA_MATERIALI | Materiały TMA |
| POTTERY | Ceramika |
| STRUTTURA | Struktury |
| TOMBA | Groby |
| PYARCHINIT_THESAURUS_SIGLE | Tezaurus skrótów |
| SCHEDAIND | Karty osobników antropologicznych |
| DETSESSO | Określanie płci |
| DETETA | Określanie wieku |
| ARCHEOZOOLOGY | Dane archeozoologiczne |
| CAMPIONI | Próbki |
| DOCUMENTAZIONE | Dokumentacja |
| MEDIA | Pliki multimedialne |
| MEDIA_THUMB | Miniatury mediów |
| MEDIATOENTITY | Relacje media–obiekt |
| UT | Jednostki topograficzne |
| INVENTARIO_LAPIDEI | Inwentarz zabytków kamiennych |
| PDF_ADMINISTRATOR | Administracja PDF |
| FAUNA | Fauna |
| PERSONALE | Personel wykopalisk |
| PRESENZE | Obecności |
| ATTREZZATURE | Sprzęt |
| BUDGET | Budżet |
| COMPUTO_METRICO | Przedmiar |
| ALL | **Cała baza danych**: wszystkie tabele i wszystkie geometrie za jednym razem |

### Opcje importu

| Opcja | Opis |
|---------|-------------|
| **Replace** | Zastępuje istniejące rekordy |
| **Ignore** | Ignoruje duplikaty |
| **Abort** | Przerywa w razie błędu |
| **Apply Constraints** | Stosuje ograniczenia unikalności do tezaurusa |

<!-- IMMAGINE: Screenshot opzioni import -->
![Opzioni Import](images/01_configurazione/19_opzioni_import.png)
*Rycina 19: Opcje importu*

### Eksport stanowiska do em.json (Extended Matrix)

Z menu **pyArchInit → Extended Matrix → Eksportuj stanowisko do em.json…** przenosisz całe stanowisko do roboczego formatu Extended Matrix, tego, który **EMStudio** otwiera natywnie.

Czego się spodziewać:

- pyArchInit wyświetla listę stanowisk z bazy danych: wybierasz **jedno**;
- plik powstaje w `pyarchinit_EM_folder` w folderze danych wtyczki, z nazwą stanowiska (w dowolnym alfabecie: `Al-Khutm.em.json`, `Scavo_archeologico.em.json`);
- zanim go przekaże, pyArchInit **ponownie odczytuje plik**: eksport, który po ponownym odczycie nie jest identyczny, nie zostaje przekazany;
- na koniec pyta, czy **od razu otworzyć go w EMStudio**; jeśli EMStudio nie jest zainstalowane, pyArchInit podaje, gdzie jest plik, i **proponuje instalację od razu** (zobacz następny akapit).

W pliku jest tylko wybrane stanowisko, a każda jednostka trafia do niego jako to, czym jest:

- **tylko wiersze tego stanowiska**: w bazie danych z wieloma stanowiskami dokumentacja i okresy innych stanowisk nie trafiają już do eksportu;
- **każda jednostka z typem, który deklaruje**: jednostki wirtualne pozostają wirtualne, special find i ciągłości pozostają sobą, dzięki czemu EMStudio rysuje właściwy symbol, zamiast robić ze wszystkiego warstwę;
- **paradane podróżują jako paradane**, a nie jako jednostki stratygraficzne;
- **pusta kolumna** karty nie staje się już pustą właściwością w grafie.

To, co rysuje panel **«Pokaż macierz»**, jest dokładnie tym, co jest w pliku: obejrzenie go to najszybszy sposób na sprawdzenie eksportu, zanim wyślesz go do EMStudio lub do pokoju.

> **Uwaga**: GraphML pozostaje tylko jako **jednorazowy import z yEd**; do oglądania i walidacji macierzy służy format em.json.

### Instalowanie EMStudio z menu

**EMStudio** to przeglądarka Extended Matrix: osobny program projektu Extended Matrix (licencja GPL-3). pyArchInit go nie zawiera — **pobiera go i uruchamia**, kiedy go o to poprosisz.

Za pomocą **pyArchInit → Extended Matrix → Zainstaluj EMStudio…**:

1. pyArchInit odczytuje oficjalne wydania EMStudio i **wybiera pakiet dla tego komputera** (macOS Apple Silicon, Windows, Linux);
2. przed pobraniem pokazuje okno z **wersją, nazwą pliku, rozmiarem, adresem, z którego pobiera, i folderem docelowym** — `<folder danych pyArchInit>/tools/EMStudio` — i czeka na zgodę;
3. po zakończeniu pobierania **sprawdza skrót sha256** zadeklarowany w wydaniu: plik, który się nie zgadza, nie zostaje zainstalowany;
4. w systemie macOS **zdjęcie kwarantanny** jest częścią instalacji: kompilacja nie jest podpisana przez Apple i bez tego kroku system stwierdziłby, że aplikacja jest «uszkodzona»;
5. na koniec wskazuje, gdzie program został zainstalowany. Jeśli EMStudio już było, pyta, czy pobrać ponownie najnowszą wersję.

Jeśli eksport do em.json nie znajdzie EMStudio, **proponuje jego instalację od ręki**, a potem otwiera plik.

> **Znane ograniczenie**: obecne wydanie nie publikuje pakietu dla **komputerów Mac z procesorem Intel**. W takim przypadku pyArchInit to zgłasza i wskazuje stronę wydań (github.com/ExtendedMatrix/EMStudio/releases), z której możesz pobrać program ręcznie.

### Oglądanie macierzy w QGIS

Z menu **pyArchInit → Extended Matrix → Pokaż macierz…** macierz stanowiska rysuje się w **panelu zadokowanym po prawej stronie** okna QGIS. Nie potrzebujesz EMStudio, węzła StratiGraph, logowania ani internetu: pyArchInit eksportuje em.json stanowiska do `pyarchinit_EM_folder` — ten sam plik co «Eksportuj stanowisko do em.json…» i EMStudio — i go rysuje. Od wersji 5.13.106-alpha ramka po prawej ma dwie zakładki, **Jednostki** i **Narracja**: druga pozwala AI napisać historię stanowiska (zobacz Samouczek 36, §10).

Czego się spodziewać:

- wybierasz **stanowisko** z listy; panel otwiera się z macierzą już dopasowaną do okna, a u góry wiersz podaje, **ile jednostek, ile epok i ile relacji** zostało narysowanych;
- rysunek ma **poziomy pas dla każdego okresu/fazy**, **najmłodszy na górze**, każdy z własną nazwą, latami i kolorem;
- każda jednostka znajduje się w pasie okresu, w którym powstała, a wewnątrz pasa poziom wyznacza stratygrafia: **to, co przykrywa, jest nad tym, co jest przykryte**;
- każda jednostka jest narysowana w **symbolice Extended Matrix**, zgodnej z regułami s3dgraphy (zobacz tabelę);
- **kółko myszy** powiększa i pomniejsza, **dwukrotne kliknięcie** dopasowuje całą macierz do okna (jak przycisk **Dopasuj**), **kliknięcie jednostki** pokazuje jej kartę w ramce po prawej: definicję, interpretację, okres i fazę, datowanie, obszar, strukturę;
- pod kartą pojawiają się **media powiązane z tą JS**: podglądy zdjęć z ich nazwami. Jeśli obrazy są w zdalnym archiwum, podglądy nie pobierają się same — przycisk **Wczytaj podglądy** je pobiera, bo każdy z nich to żądanie sieciowe;
- przycisk **Powiększ do geometrii** pokazuje na mapie plan jednostki. Jest aktywny tylko dla jednostek, które są wierszami karty JS (węzeł ciągłości ani dokument nie mają geometrii), i szuka wśród **już wczytanych warstw**, nie dodając nowych. Od wersji 5.13.110-alpha spośród warstw, które potrafią rozpoznać jednostkę, wygrywa najpierw **precyzja pól** (`id_us` widoku JS, potem pola `sito`/`area`/`us` karty, potem pola rysunków `scavo_s`/`area_s`/`us_s`), przy tych samych polach **najpełniejsza geometria** (poligony, potem linie, potem punkty: dzięki temu widok rzędnych, który ma te same pola co widok JS, nie wygrywa, nawet jeśli jest na górze legendy), a dopiero przy pełnej równości — kolejność w legendzie. Jeśli żadna wczytana warstwa nie ma pól pozwalających rozpoznać jednostkę albo plan nie został narysowany, panel to zgłasza, zamiast nic nie robić.

| Jednostka | Symbol |
|---|---|
| US — jednostka stratygraficzna | prostokąt |
| USVs — wirtualna jednostka strukturalna | niebieski równoległobok |
| USVn — wirtualna jednostka niestrukturalna | zielony sześciokąt |
| SF — zabytek szczególny (special find) | oliwkowy ośmiokąt |
| BR / CON — ciągłość | czarny romb |
| Ekstraktor | pięciokąt |
| Kombinator | przerywany sześciokąt |
| Dokument | elipsa |
| Właściwość | przerywane koło |

**Zapisz SVG…** i **Zapisz PNG…** zapisują rysunek w wybranym miejscu. **SVG jest wektorowy**: otworzysz go w przeglądarce lub w Inkscape, powiększysz dowolnie bez rozmycia i wydrukujesz w dowolnym formacie, także jako plakat.

Tę samą macierz można też otworzyć z okna **«Export Extended Matrix»** Karty JS: przycisk **«Pokaż macierz»**, obok **«Otwórz w EMStudio»**, włącza się po udanym eksporcie em.json i rysuje właśnie wyeksportowany plik.

> **Uwaga**: przy bardzo dużym stanowisku panel sam to zgłasza ostrzeżeniem na pasku komunikatów QGIS i radzi **zapisać SVG i oglądać go poza QGIS**: nawigowanie na ekranie po rysunku z tysiącami jednostek jest powolne.

> **Uwaga**: macierz rysuje się także wtedy, gdy wykopaliska nie są uporządkowane. Relacje wskazujące na paradane pozostają na rysunku, a jednostki, których poziomu nie da się ustalić, bo relacje zawierają zamknięty cykl, są i tak rysowane: panel nie odrzuca prawdziwych wykopalisk.

### Przekazywanie stanowiska do pokoju StratiGraph

Z menu **pyArchInit → Extended Matrix → Przekaż stanowisko do pokoju…** JS stanowiska trafiają do **pokoju** węzła StratiGraph (REST, jedno przekazanie naraz — nie musisz pozostawać połączony).

Czego się spodziewać:

- wybierasz **stanowisko**, a potem okno pyta o **węzeł** (np. `http://127.0.0.1:8020`; dla węzła instytucjonalnego `https://nodo.ente.it/em` — jeśli wpiszesz adres główny, `/em` zostanie znalezione samo), **pokój** i, tylko jeśli węzeł tego wymaga, **token** (najlepiej w zmiennej środowiskowej `STRATIGRAPH_TOKEN`: nigdy nie jest zapisywany);
- wynik to jedno zdanie: *«zastosowano 129 z 129»* przy pierwszym przekazaniu; przy drugim *«zastosowano 44 z 129, 85 już obecnych»* — **powtórzenia niczego nie duplikują**: węzły się scalają, znane już krawędzie wracają jako «już obecne»;
- wiersze, które nie mogą stać się jednostkami pokoju (dokumenty, ekstraktory, właściwości), są wymienione w *Pokaż szczegóły*, nigdy nie są wymyślane;
- **podpisuje ten, kto przekazuje**: autora zapisuje węzeł na podstawie zweryfikowanej tożsamości, a nie ładunku danych.

Za pomocą **Extended Matrix → Otwórz węzeł (pokoje)…** pokój otwiera się **wewnątrz pyArchInit** (panel boczny): używany jest Qt WebEngine, jeśli profil QGIS go ma, a w przeciwnym razie Qt WebKit, który QGIS 3 nadal dostarcza — dzięki temu panel pozostaje w QGIS nawet tam, gdzie brakuje WebEngine, a zewnętrzna przeglądarka jest ostatecznością. Gdy pokój jest skonfigurowany, otwiera się bezpośrednio jego strona; bez niego otwiera się strona startowa węzła ze wszystkimi pokojami.

### Migracja całej bazy danych za jednym razem

Aby przenieść całą bazę danych do innej — z SQLite do PostgreSQL, z PostgreSQL do SQLite albo między dwiema bazami tego samego typu — nie musisz powtarzać operacji tabela po tabeli: wystarczy wybrać **ALL** na liście tabel i nacisnąć **Import**.

Kopiowane są **44 tabele**: wszystkie karty (w tym budżet, personel, obecności, sprzęt, przedmiar, inwentarz zabytków kamiennych, archeozoologia, określanie płci i wieku) **oraz wszystkie geometrie** (JS, JSM, rzędne, stanowiska, przekroje, dokumentacja, zabytki, osobniki, próbki, groby, struktury, linie odniesienia, podziały przestrzenne).

Czego się spodziewać:

- **Przed rozpoczęciem**, jeśli docelowa baza danych zawiera już dane, pyArchInit to zgłasza i pokazuje, które tabele i ile wierszy: tam, gdzie nie ma ograniczenia unikalności, rekordy zostałyby dodane do istniejących. Możesz anulować.
- **W trakcie** pasek postępu pokazuje bieżącą tabelę.
- **Na końcu** jedno okno podsumowuje, ile wierszy przeszło dla każdej tabeli; przycisk *Pokaż szczegóły* wymienia też to, co nie przeszło, i dlaczego.

Kilka środków ostrożności, które program podejmuje sam:

- świeżo utworzona z szablonu baza danych SQLite rejestruje geometrie bez układu odniesienia i odrzuciłaby je wszystkie: jeśli tabela docelowa jest pusta, kolumna zostaje zarejestrowana z SRID przychodzących danych;
- pozostawione puste pola liczbowe stają się wartościami null, ponieważ PostgreSQL nie przyjmuje pustego ciągu znaków w kolumnie liczbowej;
- **w pustej docelowej bazie danych identyfikatory rekordów zostają zachowane**, dzięki czemu powiązania (miniatury, media, relacje z JS) nadal działają.

> **Uwaga**: użytkownicy, role, uprawnienia i rejestry dostępu **nie** są migrowane: należą do instalacji i zawierają hasła.

### Import geometrii

| Warstwa | Opis |
|-------|-------------|
| PYSITO_POLYGON | Poligony stanowisk |
| PYSITO_POINT | Punkty stanowisk |
| PYUS | Jednostki stratygraficzne |
| PYUSM | Jednostki stratygraficzne murów |
| PYQUOTE | Rzędne |
| PYQUOTEUSM | Rzędne JSM |
| PYUS_NEGATIVE | JS negatywne |
| PYSTRUTTURE | Struktury |
| PYREPERTI | Zabytki |
| PYINDIVIDUI | Osobniki |
| PYCAMPIONI | Próbki |
| PYTOMBA | Groby |
| PYSEZIONI | Przekroje |
| PYDOCUMENTAZIONE | Dokumentacja |
| PYLINEERIFERIMENTO | Linie odniesienia |
| PYRIPARTIZIONI_SPAZIALI | Podziały przestrzenne |

<!-- IMMAGINE: Screenshot import geometrie -->
![Import Geometrie](images/01_configurazione/20_import_geometrie.png)
*Rycina 20: Wybór warstw do importu geometrii*

### Przyciski

| Przycisk | Funkcja |
|---------|----------|
| **Import Table** | Importuje dane wybranej tabeli |
| **Import Geometry** | Importuje wybrane geometrie |
| **Converti db to spatialite** | Konwertuje z PostgreSQL do SQLite |
| **Converti db to postgres** | Konwertuje z SQLite do PostgreSQL |

---

## Zakładka Graphviz

Graphviz jest potrzebny do generowania diagramów macierzy Harrisa.

<!-- IMMAGINE: Screenshot tab Graphviz -->
![Tab Graphviz](images/01_configurazione/21_tab_graphviz.png)
*Rycina 21: Zakładka Graphviz*

### Konfiguracja

| Pole | Opis |
|-------|-------------|
| **Ścieżka bin** | Ścieżka do folderu `/bin` programu Graphviz |
| **...** | Przeglądaj, aby wybrać folder |
| **Zapisz** | Zapisuje ścieżkę w zmiennej środowiskowej PATH |

### Instalacja Graphviz

**Windows**: Pobierz z https://graphviz.org/download/ i zainstaluj

<!-- IMMAGINE: Screenshot download Graphviz Windows -->
![Download Graphviz](images/01_configurazione/22_graphviz_download.png)
*Rycina 22: Strona pobierania Graphviz*

**macOS**:
```bash
brew install graphviz
```

**Linux (Ubuntu/Debian)**:
```bash
sudo apt-get install graphviz
```

Jeśli Graphviz jest już poprawnie zainstalowany w systemowej zmiennej PATH, pola zostaną automatycznie wyłączone.

<!-- VIDEO: Installazione e configurazione Graphviz -->
> **Samouczek wideo**: [Wstaw link do wideo o Graphviz]

---

## Zakładka PostgreSQL

Konfiguracja ścieżki PostgreSQL do operacji zaawansowanych.

<!-- IMMAGINE: Screenshot tab PostgreSQL -->
![Tab PostgreSQL](images/01_configurazione/23_tab_postgresql.png)
*Rycina 23: Zakładka PostgreSQL*

| Pole | Opis |
|-------|-------------|
| **Ścieżka bin** | Ścieżka do folderu `/bin` PostgreSQL |
| **...** | Przeglądaj, aby wybrać folder |
| **Zapisz** | Zapisuje ścieżkę w zmiennej środowiskowej PATH |

Potrzebna do operacji takich jak zrzut/przywracanie (dump/restore) bazy danych.

---

## Zakładka Pomoc

Zawiera zasoby pomocy i dokumentację.

<!-- IMMAGINE: Screenshot tab Help -->
![Tab Help](images/01_configurazione/24_tab_help.png)
*Rycina 24: Zakładka Pomoc*

### Przydatne linki

| Zasób | Opis |
|---------|-------------|
| **Samouczki wideo** | Linki do samouczków wideo w serwisie YouTube |
| **Dokumentacja online** | https://pyarchinit.github.io/pyarchinit_doc/index.html |
| **Facebook** | Strona UnaQuantum |

### WebView

Obszar do wyświetlania treści pomocy bezpośrednio we wtyczce.

---

## Zakładka FTP to Lizmap

Pozwala publikować dane na serwerze Lizmap w celu wyświetlania w sieci.

<!-- IMMAGINE: Screenshot tab FTP to Lizmap -->
![Tab FTP Lizmap](images/01_configurazione/25_tab_ftp_lizmap.png)
*Rycina 25: Zakładka FTP to Lizmap*

<!-- VIDEO: Come pubblicare su Lizmap -->
> **Samouczek wideo**: [Wstaw link do wideo o Lizmap]

### Parametry połączenia FTP

| Pole | Opis |
|-------|-------------|
| **ip address** | Adres IP serwera FTP |
| **Port** | Port FTP (domyślnie: 21) |
| **User** | Nazwa użytkownika FTP |
| **Password** | Hasło FTP |

### Dostępne operacje

| Przycisk | Funkcja |
|---------|----------|
| **Connect** | Łączy z serwerem FTP |
| **Disconnect** | Rozłącza z serwerem |
| **Change directory** | Zmienia bieżący katalog |
| **Create Directory** | Tworzy nowy katalog |
| **Upload file** | Przesyła plik na serwer |
| **Download file** | Pobiera plik z serwera |
| **Delete file** | Usuwa plik |
| **Delete directory** | Usuwa katalog |

### Status

| Pole | Opis |
|-------|-------------|
| **Status connection** | Stan bieżącego połączenia |
| **Dialog List** | Lista plików/katalogów w bieżącej lokalizacji |
| **Input** | Pole do wpisywania nazw plików/katalogów |

---

## Zakładka Rust Acceleration

pyArchInit zawiera natywny moduł napisany w Rust (`pyarchinit_core`), który przyspiesza dwa obliczenia:

- **mapy cieplne UT**: interpolacja IDW jest od 5 do 30 razy szybsza;
- **eksport macierzy Harrisa**: redukcja przechodnia odbywa się w QGIS, bez uruchamiania `tred` z Graphviz (10 000 JS w kilka setnych sekundy).

Moduł jest już dołączony do wtyczki dla Windows, Linux (x86_64 i ARM) oraz macOS (Intel i Apple Silicon): nie trzeba niczego instalować. Zakładka pokazuje stan (**Installed** z używanym plikiem albo **Not installed** z przyczyną) oraz platformę. Pole **Enable Rust acceleration** włącza go lub wyłącza, ze skutkiem natychmiastowym.

Bez Rust wtyczka używa równoważnego kodu Python i daje te same wyniki, tylko wolniej. Kolejność stratygraficzna zawsze pozostaje w Pythonie: tam jest szybsza niż Rust.

---

## Przestrzeń robocza paradanych (tylko PostgreSQL)

W **zakładce DB Sync** okna konfiguracji dostępna jest sekcja **Paradata Workspace**, która pozwala wskazać własny katalog, w którym zapisywane są pliki `paradata_<sito>.graphml` i `groups_<sito>.graphml` podczas pracy z bazą danych PostgreSQL.

> **Tylko PostgreSQL**: to ustawienie nie dotyczy użytkowników SQLite. W przypadku SQLite pliki paradanych są zawsze zapisywane obok pliku `.sqlite` (zachowanie dotychczasowe, identyczne co do bajtu).

### Ścieżka domyślna

Bez nadpisania używana jest ścieżka:

```
~/pyarchinit_5/pyarchinit_DB_folder/<host>_<port>_<dbname>/<sito>/
```

Przykład: `~/pyarchinit_5/pyarchinit_DB_folder/localhost_5432_pyarchinit/Volterra/`

To folder danych pyArchInit 5; puste pole pokazuje go jako podpowiedź.

### Własna ścieżka

- **Browse...** otwiera okno wyboru pliku, w którym wybierasz katalog. Ścieżka jest natychmiast zapisywana w QSettings QGIS.
- Możesz też **wpisać** ścieżkę bezpośrednio w polu tekstowym: wartość zostaje zapisana, gdy opuścisz pole (sygnał `editingFinished`). Pozostawienie pustego pola usuwa nadpisanie.
- **Reset** czyści pole, usuwa klucz z QSettings i przywraca ścieżkę domyślną, `~/pyarchinit_5/pyarchinit_DB_folder` (przed wersją 5.13.124-alpha przez pomyłkę wracał do folderu pyArchInit 4, `~/pyarchinit`).

### Łańcuch rozstrzygania (co wygrywa)

W QGIS rzeczywista ścieżka jest ustalana tak:

1. **Paradata Workspace** z tej sekcji (QSettings `pyarchinit/paradata_workspace`), jeśli jest ustawiony.
2. **Zmienna środowiskowa `PYARCHINIT_WORKSPACE_DIR`**, jeśli była już ustawiona przed uruchomieniem QGIS (przydatne dla skryptów CI/testów).
3. **Wartość domyślna** `~/pyarchinit_5/pyarchinit_DB_folder/`, która podąża za folderem danych (`PYARCHINIT_HOME`, jeśli jest ustawiona).

Poza QGIS (skrypty, testy, wiersz poleceń) liczy się tylko zmienna środowiskowa, a skrypty pyArchInit same ustawiają ją na folder danych. Puste wartości są pomijane.

### Kiedy zmiana zaczyna działać

Zmiany działają **natychmiast**: następny dostęp do ParadataStore / GroupStore (np. zapis paradanych na karcie JS lub eksport macierzy) korzysta z nowej ścieżki. **Nie musisz ponownie uruchamiać QGIS.**

### Przypadki użycia

- **Współdzielony dysk sieciowy**: wskaż przestrzeń roboczą na ścieżkę sieciową (np. `/Volumes/team/pyarchinit_workspace`), aby współdzielić paradane między użytkownikami na scentralizowanym PostgreSQL.
- **Osobna kopia zapasowa**: trzymaj pliki paradanych poza katalogiem domowym, aby ułatwić dedykowane kopie zapasowe.
- **Izolowane testy**: używaj `PYARCHINIT_WORKSPACE_DIR` w skryptach testowych, aby nie zaśmiecać domyślnej przestrzeni roboczej.

---

## Funkcje administratora (tylko PostgreSQL)

Jeśli jesteś połączony jako administrator, pojawia się dodatkowa sekcja:

<!-- IMMAGINE: Screenshot funzioni amministratore -->
![Funzioni Admin](images/01_configurazione/26_funzioni_admin.png)
*Rycina 26: Sekcja Funkcje administratora*

### Zarządzanie użytkownikami i uprawnieniami
Pozwala tworzyć, edytować i usuwać użytkowników o różnych poziomach dostępu.

<!-- IMMAGINE: Screenshot gestione utenti -->
![Gestione Utenti](images/01_configurazione/27_gestione_utenti.png)
*Rycina 27: Okno zarządzania użytkownikami*

### Monitor aktywności w czasie rzeczywistym
Wyświetla w czasie rzeczywistym aktywność w bazie danych i połączonych użytkowników.

<!-- IMMAGINE: Screenshot monitor attivita -->
![Monitor Attivita](images/01_configurazione/28_monitor_attivita.png)
*Rycina 28: Monitor aktywności w czasie rzeczywistym*

### Aktualizuj schemat bazy danych
Stosuje aktualizacje schematu bez utraty danych.

### Zastosuj system współbieżności
Dodaje system kontroli współbieżności, aby uniknąć konfliktów edycji.

---

## Advance Setting (porównywanie baz danych)

W górnej części głównej zakładki znajduje się sekcja do porównywania baz danych SQLite:

<!-- IMMAGINE: Screenshot advance settings -->
![Advance Settings](images/01_configurazione/29_advance_settings.png)
*Rycina 29: Sekcja Advance Settings*

| Opcja | Opis |
|---------|-------------|
| **--schema** | Porównuje tylko schemat |
| **--summary** | Pokazuje podsumowanie |
| **--changeset FILE** | Generuje plik ze zmianami |

| Przycisk | Funkcja |
|---------|----------|
| **Convert** | Konwertuje do Spatialite v5 |
| **Konwertuj do Spatialite v5** | Aktualizuje format bazy danych |
| **Porównaj bazy danych** | Porównuje dwie bazy danych |

---

## Zalecany przepływ pracy dla nowego projektu

<!-- VIDEO: Workflow completo configurazione nuovo progetto -->
> **Samouczek wideo**: [Wstaw link do wideo z pełnym przepływem pracy]

1. **Otwórz konfigurację** z menu PyArchInit

<!-- IMMAGINE: Step 1 -->
![Workflow Step 1](images/01_configurazione/30_workflow_step1.png)
*Rycina 30: Krok 1 - Otwieranie konfiguracji*

2. **Wybierz typ bazy danych** (SQLite do pracy jednego użytkownika, PostgreSQL dla zespołów)

<!-- IMMAGINE: Step 2 -->
![Workflow Step 2](images/01_configurazione/31_workflow_step2.png)
*Rycina 31: Krok 2 - Wybór typu bazy danych*

3. **Zakładka Instalacja bazy danych**: utwórz nową bazę danych z odpowiednim SRID

<!-- IMMAGINE: Step 3 -->
![Workflow Step 3](images/01_configurazione/32_workflow_step3.png)
*Rycina 32: Krok 3 - Instalacja bazy danych*

4. **Zakładka Parametry połączenia**: skonfiguruj parametry połączenia

<!-- IMMAGINE: Step 4 -->
![Workflow Step 4](images/01_configurazione/33_workflow_step4.png)
*Rycina 33: Krok 4 - Konfiguracja parametrów*

5. **Ustaw ścieżki** dla miniatur, obrazów o zmienionym rozmiarze i logo

<!-- IMMAGINE: Step 5 -->
![Workflow Step 5](images/01_configurazione/34_workflow_step5.png)
*Rycina 34: Krok 5 - Ustawianie ścieżek*

6. **Zapisz parametry**

<!-- IMMAGINE: Step 6 -->
![Workflow Step 6](images/01_configurazione/35_workflow_step6.png)
*Rycina 35: Krok 6 - Zapisywanie parametrów*

7. **Przetestuj połączenie**, otwierając dowolną kartę (np. Stanowisko)

<!-- IMMAGINE: Step 7 -->
![Workflow Step 7](images/01_configurazione/36_workflow_step7.png)
*Rycina 36: Krok 7 - Test połączenia za pomocą Karty stanowiska*

---

## Rozwiązywanie typowych problemów

### Błąd połączenia z PostgreSQL

<!-- IMMAGINE: Screenshot errore connessione -->
![Errore Connessione](images/01_configurazione/37_errore_connessione.png)
*Rycina 37: Przykładowy błąd połączenia*

- Sprawdź, czy serwer PostgreSQL jest uruchomiony
- Sprawdź host, port i dane logowania
- Sprawdź, czy rozszerzenie PostGIS jest zainstalowane

### Nie znaleziono bazy danych SQLite
- Sprawdź, czy plik istnieje w folderze `pyarchinit_DB_folder`
- Sprawdź uprawnienia do odczytu/zapisu

### Graphviz nie działa
- Sprawdź instalację Graphviz
- Ustaw ręcznie ścieżkę w zakładce Graphviz
- Uruchom ponownie QGIS po konfiguracji

### Obrazy się nie wyświetlają
- Sprawdź ścieżki Thumbnail path i Image resize
- Sprawdź, czy foldery istnieją i są dostępne

---

## Uwagi techniczne

- Ustawienia są zapisywane w QgsSettings QGIS
- Domyślna baza danych to `Home/pyarchinit_5/pyarchinit_DB_folder/pyarchinit_db.sqlite`
- Dzienniki debugowania są zapisywane w `[TEMP]/pyarchinit_debug.log`
- Zmienna środowiskowa `PYARCHINIT_HOME` wskazuje folder `pyarchinit` zainstalowany w katalogu domowym użytkownika

---

## Lista obrazów do wstawienia

Aby uzupełnić tę dokumentację, umieść następujące obrazy w folderze `images/01_configurazione/`:

| Nazwa pliku | Opis |
|-----------|-------------|
| `01_menu_config.png` | Zrzut ekranu menu otwierania konfiguracji |
| `02_toolbar_config.png` | Zrzut ekranu paska narzędzi PyArchInit |
| `03_tab_parametri_connessione.png` | Pełna zakładka Parametry połączenia |
| `04_db_settings.png` | Sekcja DB Settings |
| `05_config_sqlite.png` | Przykładowa konfiguracja SQLite |
| `06_config_postgres.png` | Przykładowa konfiguracja PostgreSQL |
| `07_path_settings.png` | Sekcja Path Settings |
| `08_remote_storage.png` | Konfiguracja zdalnego przechowywania |
| `09_selezione_sito.png` | Wybór aktywnego stanowiska |
| `10_allineamento_db.png` | Przyciski wyrównywania bazy danych |
| `11_summary.png` | Sekcja Summary |
| `12_tab_installazione_db.png` | Pełna zakładka Instalacja bazy danych |
| `13_install_postgres.png` | Formularz instalacji PostgreSQL |
| `14_install_sqlite.png` | Formularz instalacji SQLite |
| `15_zone_utm_italia.png` | Mapa stref UTM we Włoszech |
| `16_tab_importazione.png` | Pełna zakładka Narzędzia importu |
| `17_db_sorgente.png` | Konfiguracja źródłowej bazy danych |
| `18_db_destinazione.png` | Konfiguracja docelowej bazy danych |
| `19_opzioni_import.png` | Opcje importu |
| `20_import_geometrie.png` | Wybór warstw do importu geometrii |
| `21_tab_graphviz.png` | Zakładka Graphviz |
| `22_graphviz_download.png` | Strona pobierania Graphviz |
| `23_tab_postgresql.png` | Zakładka PostgreSQL |
| `24_tab_help.png` | Zakładka Pomoc |
| `25_tab_ftp_lizmap.png` | Zakładka FTP to Lizmap |
| `26_funzioni_admin.png` | Sekcja Funkcje administratora |
| `27_gestione_utenti.png` | Okno zarządzania użytkownikami |
| `28_monitor_attivita.png` | Monitor aktywności |
| `29_advance_settings.png` | Sekcja Advance Settings |
| `30_workflow_step1.png` | Przepływ pracy, krok 1 |
| `31_workflow_step2.png` | Przepływ pracy, krok 2 |
| `32_workflow_step3.png` | Przepływ pracy, krok 3 |
| `33_workflow_step4.png` | Przepływ pracy, krok 4 |
| `34_workflow_step5.png` | Przepływ pracy, krok 5 |
| `35_workflow_step6.png` | Przepływ pracy, krok 6 |
| `36_workflow_step7.png` | Przepływ pracy, krok 7 |
| `37_errore_connessione.png` | Przykładowy błąd połączenia |

## Lista filmów do wstawienia

| Symbol zastępczy | Opis |
|-------------|-------------|
| Wideo wprowadzające do konfiguracji | Ogólny przegląd konfiguracji |
| Wideo o konfiguracji bazy danych | Jak skonfigurować SQLite i PostgreSQL |
| Wideo o instalacji bazy danych | Jak utworzyć nową bazę danych |
| Wideo o imporcie danych | Jak importować dane z innych baz danych |
| Wideo o Graphviz | Instalacja i konfiguracja Graphviz |
| Wideo o Lizmap | Jak publikować w Lizmap |
| Wideo z pełnym przepływem pracy | Pełna konfiguracja krok po kroku |

---

*Dokumentacja PyArchInit - Karta konfiguracji*
*Wersja: 4.9.x*
*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby lepiej zrozumieć proces instalacji i konfiguracji.

[Otwórz animację instalacji](../../animations/pyarchinit_installation_animation.html)

Poznaj animację interaktywną dotyczącą zarządzania zdalnym przechowywaniem.

[Otwórz animację zdalnego przechowywania](../../animations/pyarchinit_remote_storage_animation.html)
