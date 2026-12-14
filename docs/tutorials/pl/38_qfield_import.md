# Samouczek 38: Import z QField (GPKG)

## Wprowadzenie

Funkcja **Importuj z QField (GPKG)** przenosi do pyArchInit dane zebrane w
terenie w **QField** za pomocą towarzyszącej wtyczki **pyarchinit-qfield**.
Polecenie odczytuje pliki GeoPackage (`.gpkg`) projektu QField i zdjęcia wykonane
w terenie, a następnie **dopisuje** rekordy do bazy danych pyArchInit, nie duplikując
już istniejących JS i zabytków: w istniejących rekordach wypełnia **tylko puste pola**,
nigdy nie nadpisując wartości już wprowadzonych.

Przebieg jest pomyślany tak, aby był **bezpieczny**: najpierw uruchamiasz **Podgląd
(dry-run)**, który symuluje wszystko, niczego nie zapisując, a potem — dopiero po
potwierdzeniu — uruchamiasz właściwy **Import** w jednej transakcji.

> Warunek wstępny: dane muszą być zebrane w terenie w **QField**
> z użyciem towarzyszącej wtyczki **pyarchinit-qfield**.

---

## 1. Wymagania wstępne

- Dane zebrane w terenie w **QField** za pomocą wtyczki **pyarchinit-qfield**.
- Folder projektu QField zawiera pliki **`.gpkg`** oraz zdjęcia
  w **`DCIM/pyarchinit`**.
- Skonfigurowana baza danych pyArchInit (SQLite/Spatialite lub PostgreSQL/PostGIS):
  baza jest **ustalana automatycznie** na podstawie konfiguracji wtyczki.

---

## 2. Otwieranie okna

Polecenie jest dostępne na **dwa sposoby**:

1. **Menu**: **Wtyczki → pyArchInit - Archaeological GIS Tools → Importuj z
   QField (GPKG)**.
2. **Pasek narzędzi** (nowość): na pasku narzędzi pyArchInit otwórz
   **rozwijany przycisk narzędzi analitycznych** — ten sam, który grupuje
   GeoArchaeo, MoveCost, Palimpsest i inne narzędzia — i wybierz **Importuj z
   QField (GPKG)**. Pozycję rozpoznasz po **nowej, dedykowanej ikonie**:
   zaokrąglonym zielonym kafelku w stylu QField z białą pinezką,
   która opada do tacki importu.

W obu przypadkach otwiera się okno *Importuj z QField*: QGIS **nie zawiesza
się** podczas operacji, ponieważ kopiowanie zdjęć i dostęp do WebDAV
działają w osobnym wątku.

---

## 3. Wybór źródła: folder lub archiwum ZIP

1. Naciśnij **Przeglądaj…** i wybierz **folder projektu QField** albo
   naciśnij **Archiwum ZIP…** i wybierz archiwum **`.zip`** projektu
   QField (okno wyboru pliku filtruje `*.zip`). W obu przypadkach
   wybrana ścieżka pojawia się w tym samym polu źródła.
2. Jeśli wybierzesz folder, okno **skanuje pliki GeoPackage** i automatycznie
   wypełnia listę rozwijaną **Stanowisko** znalezionymi stanowiskami.
3. Jeśli wybierzesz archiwum ZIP, archiwum jest **automatycznie rozpakowywane**
   do folderu tymczasowego, a lista **Stanowisko** wraca do **Wszystkie
   stanowiska** (dla pliku zip nie jest wykonywane wstępne skanowanie stanowisk):
   import (Podgląd/dry-run lub Importuj, łącznie ze zdjęciami i miniaturami)
   działa na rozpakowanym drzewie, a folder tymczasowy jest **usuwany
   automatycznie** po zakończeniu operacji, także w przypadku błędu.
4. Wybierz konkretne stanowisko albo zostaw **Wszystkie stanowiska**, aby zaimportować
   wszystko.

> Podczas trwającego importu zarówno **Przeglądaj…**, jak i **Archiwum ZIP…**
> są **wyłączone**, podobnie jak wszystkie inne elementy okna.

> Jeśli wybrane archiwum jest **uszkodzone lub nieprawidłowe**, pojawia się błąd
> **„Nieprawidłowe lub uszkodzone archiwum ZIP: …”**. Jeśli plik zip nie zawiera żadnego
> pliku **`.gpkg`**, pojawia się zwykły błąd „nie znaleziono żadnej warstwy”.

---

## 4. Opcje importu

| Opcja | Znaczenie |
|---|---|
| **SRID (puste = z GPKG)** | układ odniesienia; zostaw puste, aby odczytać go z GeoPackage |
| **Miejsce docelowe zdjęć** | wypełnione z góry skonfigurowanym folderem mediów (lokalnym lub WebDAV) |
| **Deduplikuj geometrie** | zapobiega ponownemu wstawianiu identycznych, już istniejących geometrii |
| **Kopiuj zdjęcia** | kopiuje zdjęcia do backendu mediów |
| **Generuj miniatury** | automatycznie tworzy miniatury zdjęć |

Trzy pola wyboru są **domyślnie zaznaczone**.

---

## 5. Podgląd (dry-run)

Naciśnij **Podgląd (dry-run)**: cały import jest wykonywany w trybie
**symulacji**, **bez zapisywania czegokolwiek** w bazie danych. Dziennik pokazuje:

- ile **JS**, **zabytków**, **geometrii**, **punktów wysokościowych**, **zdjęć** i
  **powiązań** zostałoby zaimportowanych;
- dokładnie, **które puste pola** istniejących rekordów zostałyby wypełnione.

Ten krok warto wykonywać zawsze, aby sprawdzić wynik przed zapisem.

---

## 6. Importuj

Naciśnij **Importuj** (pojawi się prośba o **potwierdzenie**). Operacja:

- **dopisuje** rekordy w **jednej transakcji**;
- **nie duplikuje** już istniejących JS i zabytków: wypełnia w nich **tylko puste
  pola**, nigdy nie nadpisując wartości już obecnych;
- **kopiuje zdjęcia** do backendu mediów i automatycznie **generuje ich
  miniatury**;
- nadaje importowanym rekordom **`node_uuid`** i oznacza je jako
  **`created_by = 'qfield_import'`**;
- w PostgreSQL na końcu wyrównuje **liczniki id** (sekwencje):
  poligony, które później narysujesz w QGIS, i nowe rekordy nie
  dostaną już użytego id. Jeśli baza danych nie pozwala ich przestawić (uprawnienia),
  podsumowanie o tym informuje.

---

## 7. Po imporcie

Sprawdź **relacje stratygraficzne** zaimportowanych JS: **nie są one
wywnioskowywane automatycznie** i trzeba je uzupełnić ręcznie w karcie JS.

---

## 8. Alternatywa z wiersza poleceń (CLI)

Do zastosowań zaawansowanych lub bez interfejsu graficznego dostępny jest skrypt CLI. **Dry-run jest
domyślnym zachowaniem**; dodaj `--apply`, aby naprawdę zapisać dane.
Parametr `--qfield-dir` przyjmuje zarówno **folder projektu**, jak i
**archiwum `.zip`**: jeśli wskazuje na plik zip, jest on automatycznie rozpakowywany do
folderu tymczasowego, usuwanego po zakończeniu działania. Nieistniejące źródło
kończy się błędem **„Nie znaleziono źródła (folder lub
archiwum .zip): …”**.

```bash
# Podgląd (dry-run, domyślnie) z folderu
python3 scripts/import_qfield.py --qfield-dir <cartella>

# Podgląd (dry-run, domyślnie) z archiwum ZIP
python3 scripts/import_qfield.py --qfield-dir <archivio.zip>

# Rzeczywisty import
python3 scripts/import_qfield.py --qfield-dir <cartella> --apply
```

---

*Dokumentacja PyArchInit — lipiec 2026*
