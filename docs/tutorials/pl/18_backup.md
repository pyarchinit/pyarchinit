# Samouczek 18: Kopia zapasowa i przywracanie

## Wprowadzenie

Zarządzanie **kopiami zapasowymi** jest kluczowe dla bezpieczeństwa danych archeologicznych. PyArchInit oferuje narzędzia do wykonywania kopii zapasowych bazy danych i powiązanych plików, zarówno dla SQLite, jak i dla PostgreSQL.

### Znaczenie kopii zapasowej

- **Ochrona danych**: zabezpieczenie przed przypadkową utratą
- **Wersjonowanie**: możliwość powrotu do wcześniejszych stanów
- **Migracja**: przenoszenie między systemami
- **Archiwizacja**: przechowywanie zakończonych projektów

---

## Rodzaje kopii zapasowych

### Kopia zapasowa bazy danych SQLite

Dla baz danych SQLite (plik `.sqlite`):
- Bezpośrednia kopia pliku bazy danych
- Prosta i szybka
- Obejmuje wszystkie dane

### Kopia zapasowa bazy danych PostgreSQL

Dla baz danych PostgreSQL:
- Eksport za pomocą `pg_dump`
- Format SQL lub custom
- Może obejmować schemat i/lub dane

### Pełna kopia zapasowa

Obejmuje:
- Bazę danych
- Pliki multimedialne (zdjęcia, filmy)
- Pliki konfiguracyjne
- Wygenerowane raporty

---

## Dostęp do funkcji kopii zapasowej

### Przez panel konfiguracji

1. Menu **PyArchInit** > **Sketchy GPT** > **Settings** (lub bezpośrednio Settings)
2. W oknie konfiguracji
3. Zakładka lub sekcja poświęcona kopii zapasowej

### Przez system plików

W przypadku SQLite możesz bezpośrednio skopiować:
```
[PYARCHINIT_HOME]/pyarchinit_DB_folder/pyarchinit_db.sqlite
```

---

## Kopia zapasowa SQLite

### Procedura ręczna

1. **Zamknij** wszystkie otwarte karty PyArchInit
2. **Znajdź** plik bazy danych:
   ```
   ~/pyarchinit/pyarchinit_DB_folder/pyarchinit_db.sqlite
   ```
   W systemie Windows:
   ```
   C:\Users\[utente]\pyarchinit\pyarchinit_DB_folder\pyarchinit_db.sqlite
   ```

3. **Skopiuj** plik do folderu kopii zapasowych:
   ```
   pyarchinit_db_backup_2024-01-15.sqlite
   ```

4. **Sprawdź** integralność, otwierając kopię narzędziem SQLite

### Skrypt automatyczny (opcjonalnie)

Aby wykonywać kopie zapasowe automatycznie, utwórz skrypt:

**Linux/Mac (bash):**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
SOURCE=~/pyarchinit/pyarchinit_DB_folder/pyarchinit_db.sqlite
DEST=~/pyarchinit_backups/pyarchinit_db_$DATE.sqlite
cp "$SOURCE" "$DEST"
echo "Kopia zapasowa ukończona: $DEST"
```

**Windows (batch):**
```batch
@echo off
set DATE=%date:~-4%%date:~3,2%%date:~0,2%_%time:~0,2%%time:~3,2%
set SOURCE=%USERPROFILE%\pyarchinit\pyarchinit_DB_folder\pyarchinit_db.sqlite
set DEST=%USERPROFILE%\pyarchinit_backups\pyarchinit_db_%DATE%.sqlite
copy "%SOURCE%" "%DEST%"
echo Kopia zapasowa ukończona: %DEST%
```

---

## Kopia zapasowa PostgreSQL

### Za pomocą pg_dump

1. **Otwórz** terminal/wiersz poleceń

2. **Uruchom** pg_dump:
   ```bash
   pg_dump -h localhost -U postgres -d pyarchinit -F c -f backup_pyarchinit.dump
   ```

   Parametry:
   - `-h`: host bazy danych
   - `-U`: użytkownik
   - `-d`: nazwa bazy danych
   - `-F c`: format custom (skompresowany)
   - `-f`: plik wyjściowy

3. **Wpisz** hasło, gdy zostaniesz o nie poproszony

### Kopia zapasowa samych danych

```bash
pg_dump -h localhost -U postgres -d pyarchinit --data-only -f backup_dati.sql
```

### Kopia zapasowa samego schematu

```bash
pg_dump -h localhost -U postgres -d pyarchinit --schema-only -f backup_schema.sql
```

---

## Kopia zapasowa plików multimedialnych

### Folder mediów

Pliki multimedialne znajdują się w folderze:
```
[PYARCHINIT_HOME]/pyarchinit_image_folder/
```

### Procedura

1. **Znajdź** folder:
   ```
   ~/pyarchinit/pyarchinit_image_folder/
   ```

2. **Skopiuj** cały folder:
   ```bash
   cp -r ~/pyarchinit/pyarchinit_image_folder ~/backup/pyarchinit_media_backup/
   ```

3. **Skompresuj** (opcjonalnie):
   ```bash
   tar -czvf pyarchinit_media_backup.tar.gz ~/pyarchinit/pyarchinit_image_folder/
   ```

---

## Restore (przywracanie)

### Przywracanie SQLite

1. **Zamknij** QGIS i PyArchInit
2. **Zmień nazwę** bieżącej bazy danych (dla bezpieczeństwa):
   ```bash
   mv pyarchinit_db.sqlite pyarchinit_db_old.sqlite
   ```
3. **Skopiuj** kopię zapasową do oryginalnego folderu:
   ```bash
   cp backup/pyarchinit_db_backup.sqlite pyarchinit_DB_folder/pyarchinit_db.sqlite
   ```
4. **Uruchom ponownie** QGIS

### Przywracanie PostgreSQL

1. **Utwórz** pustą bazę danych (jeśli to konieczne):
   ```bash
   createdb -U postgres pyarchinit_restored
   ```

2. **Przywróć** kopię zapasową:
   ```bash
   pg_restore -h localhost -U postgres -d pyarchinit_restored backup_pyarchinit.dump
   ```

3. **Zaktualizuj** konfigurację PyArchInit, aby korzystała z nowej bazy danych

### Przywracanie plików multimedialnych

1. **Skopiuj** pliki kopii zapasowej do folderu mediów:
   ```bash
   cp -r backup/pyarchinit_media_backup/* ~/pyarchinit/pyarchinit_image_folder/
   ```

---

## Pełna kopia zapasowa projektu

### Co uwzględnić

| Element | Ścieżka |
|----------|----------|
| Baza danych SQLite | `pyarchinit_DB_folder/pyarchinit_db.sqlite` |
| Media | `pyarchinit_image_folder/` |
| Wygenerowane pliki PDF | `pyarchinit_PDF_folder/` |
| Raporty | `pyarchinit_Report_folder/` |
| Konfiguracja | `pyarchinit_Logo_folder/`, pliki .txt |

### Skrypt pełnej kopii zapasowej

**Linux/Mac:**
```bash
#!/bin/bash
DATE=$(date +%Y%m%d)
BACKUP_DIR=~/pyarchinit_backup_$DATE
mkdir -p "$BACKUP_DIR"

# Baza danych
cp ~/pyarchinit/pyarchinit_DB_folder/pyarchinit_db.sqlite "$BACKUP_DIR/"

# Media
cp -r ~/pyarchinit/pyarchinit_image_folder "$BACKUP_DIR/"

# PDF i raporty
cp -r ~/pyarchinit/pyarchinit_PDF_folder "$BACKUP_DIR/"
cp -r ~/pyarchinit/pyarchinit_Report_folder "$BACKUP_DIR/"

# Kompresja
tar -czvf "$BACKUP_DIR.tar.gz" "$BACKUP_DIR"

echo "Pełna kopia zapasowa: $BACKUP_DIR.tar.gz"
```

---

## Dobre praktyki

### Częstotliwość kopii zapasowych

| Rodzaj działań | Zalecana częstotliwość |
|---------------|----------------------|
| Trwające wykopaliska | Codziennie |
| Po wykopaliskach | Co tydzień |
| Archiwizacja | Przed każdą istotną zmianą |

### Przechowywanie

- Przechowuj co najmniej **3 kopie** w różnych miejscach
- Korzystaj z **przestrzeni w chmurze** dla redundancji
- **Okresowo sprawdzaj** integralność kopii zapasowych

### Nazewnictwo

Zalecany format:
```
[progetto]_[tipo]_[data]_[versione]
Esempio: villa_romana_db_20240115_v1.sqlite
```

### Dokumentacja

Prowadź dziennik kopii zapasowych:
```
Data: 2024-01-15
Tipo: Backup completo
File: villa_romana_backup_20240115.tar.gz
Dimensione: 2.5 GB
Note: Pre-chiusura campagna 2024
```

---

## Automatyzacja kopii zapasowych

### Cron Job (Linux/Mac)

Dodaj do crontab (`crontab -e`):
```
# Codzienna kopia zapasowa o 23:00
0 23 * * * /path/to/backup_script.sh
```

### Harmonogram zadań (Windows)

1. Otwórz **Harmonogram zadań**
2. Utwórz zadanie podstawowe
3. Ustaw wyzwalacz (codziennie)
4. Akcja: Uruchom program > skrypt batch

---

## Rozwiązywanie problemów

### Problem: Uszkodzona baza danych po przywróceniu

**Przyczyna**: Niekompletny lub uszkodzony plik kopii zapasowej.

**Rozwiązanie**:
1. Sprawdź integralność poleceniem `sqlite3 database.sqlite "PRAGMA integrity_check;"`
2. Użyj wcześniejszej kopii zapasowej
3. Spróbuj odzyskać dane narzędziami SQLite

### Problem: Zbyt duży rozmiar kopii zapasowej

**Przyczyna**: Wiele plików multimedialnych lub bardzo duża baza danych.

**Rozwiązanie**:
1. Kompresuj kopie zapasowe
2. Wykonaj VACUUM na bazie danych
3. Archiwizuj osobno starsze media

### Problem: pg_dump zgłasza błąd połączenia

**Przyczyna**: Nieprawidłowe parametry połączenia.

**Rozwiązanie**:
1. Sprawdź host, port, użytkownika
2. Sprawdź uprawnienia w pg_hba.conf
3. Przetestuj połączenie za pomocą psql

---

## Migracja między bazami danych

### Z SQLite do PostgreSQL

1. Wyeksportuj dane z SQLite
2. Utwórz schemat w PostgreSQL
3. Zaimportuj dane

PyArchInit obsługuje to za pomocą ustawień konfiguracji.

### Z PostgreSQL do SQLite

1. Wyeksportuj dane z PostgreSQL
2. Utwórz bazę danych SQLite
3. Zaimportuj dane

---

## Źródła

### Standardowe ścieżki

| System | Ścieżka bazowa |
|---------|---------------|
| Linux/Mac | `~/pyarchinit/` |
| Windows | `C:\Users\[utente]\pyarchinit\` |

### Przydatne narzędzia

- **SQLite Browser**: przeglądanie/edycja baz danych SQLite
- **pgAdmin**: zarządzanie PostgreSQL
- **7-Zip/tar**: kompresja kopii zapasowych
- **rsync**: synchronizacja przyrostowa

---

## Samouczek wideo

### Kopia zapasowa i bezpieczeństwo danych
**Czas trwania**: 10–12 minut
- Procedury tworzenia kopii zapasowych
- Przywracanie bazy danych
- Automatyzacja

[Placeholder video: video_backup_restore.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
