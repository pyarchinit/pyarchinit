# Samouczek 19: Praca wieloużytkownikowa z PostgreSQL

## Wprowadzenie

PyArchInit obsługuje pracę **wieloużytkownikową** dzięki wykorzystaniu **PostgreSQL/PostGIS** jako zaplecza bazy danych. Taka konfiguracja pozwala wielu operatorom pracować jednocześnie nad tym samym projektem archeologicznym z różnych stanowisk komputerowych.

### Zalety pracy wieloużytkownikowej

| Aspekt | SQLite | PostgreSQL wieloużytkownikowy |
|---------|--------|------------------------|
| Jednocześni użytkownicy | 1 | Bez ograniczeń |
| Dostęp zdalny | Nie | Tak |
| Zarządzanie uprawnieniami | Nie | Tak |
| Scentralizowana kopia zapasowa | Ręczna | Możliwa do zautomatyzowania |
| Wydajność | Dobra | Bardzo dobra |
| Skalowalność | Ograniczona | Wysoka |

## Wymagania wstępne

### Serwer PostgreSQL

1. **PostgreSQL** 12 lub nowszy
2. **PostGIS** 3.0 lub nowszy
3. Serwer dostępny w sieci (LAN lub Internet)

### Klient

1. QGIS z zainstalowanym PyArchInit
2. Połączenie sieciowe z serwerem
3. Dane logowania

## Konfiguracja serwera

### Instalacja PostgreSQL

#### Ubuntu/Debian
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib postgis
```

#### Windows
- Pobierz instalator z [postgresql.org](https://www.postgresql.org/download/windows/)
- Zainstaluj PostGIS za pomocą Stack Builder

#### macOS
```bash
brew install postgresql postgis
brew services start postgresql
```

### Tworzenie bazy danych

```sql
-- Połącz się jako superużytkownik
sudo -u postgres psql

-- Utwórz bazę danych
CREATE DATABASE pyarchinit_db;

-- Włącz PostGIS
\c pyarchinit_db
CREATE EXTENSION postgis;
CREATE EXTENSION postgis_topology;

-- Utwórz użytkownika aplikacji
CREATE USER pyarchinit WITH PASSWORD 'password_sicura';
GRANT ALL PRIVILEGES ON DATABASE pyarchinit_db TO pyarchinit;
```

### Konfiguracja dostępu sieciowego

Zmodyfikuj `pg_hba.conf`:
```
# Zezwól na połączenia z sieci lokalnej
host    pyarchinit_db    pyarchinit    192.168.1.0/24    md5

# Lub z dowolnego IP (mniej bezpieczne)
host    pyarchinit_db    pyarchinit    0.0.0.0/0    md5
```

Zmodyfikuj `postgresql.conf`:
```
listen_addresses = '*'
```

Uruchom ponownie PostgreSQL:
```bash
sudo systemctl restart postgresql
```

## Konfiguracja klienta PyArchInit

### Konfiguracja początkowa

1. **PyArchInit** → **Konfiguracja**
2. Zakładka **Baza danych**
3. Wybierz **PostgreSQL**
4. Wypełnij pola:

| Pole | Wartość |
|-------|--------|
| Serwer | Adres IP lub nazwa hosta |
| Port | 5432 (domyślny) |
| Baza danych | pyarchinit_db |
| Użytkownik | pyarchinit |
| Hasło | password_sicura |

### Test połączenia

1. Kliknij **Testuj połączenie**
2. Sprawdź komunikat o powodzeniu
3. Zapisz konfigurację

### Tworzenie schematu

Jeśli baza danych jest nowa:
1. Kliknij **Utwórz schemat**
2. Poczekaj na utworzenie tabel
3. Sprawdź strukturę

## Zarządzanie użytkownikami

### Tworzenie dodatkowych użytkowników

```sql
-- Użytkownik z pełnym dostępem
CREATE USER archeologo1 WITH PASSWORD 'password1';
GRANT ALL ON ALL TABLES IN SCHEMA public TO archeologo1;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO archeologo1;

-- Użytkownik tylko do odczytu
CREATE USER consulente1 WITH PASSWORD 'password2';
GRANT SELECT ON ALL TABLES IN SCHEMA public TO consulente1;
```

### Sugerowane poziomy dostępu

| Rola | Uprawnienia | Zastosowanie |
|-------|----------|----------|
| Administrator | ALL | Konfiguracja, zarządzanie |
| Archeolog | SELECT, INSERT, UPDATE, DELETE | Codzienna praca |
| Specjalista | SELECT, INSERT, UPDATE (wybrane tabele) | Wprowadzanie danych specjalistycznych |
| Konsultant | SELECT | Przeglądanie danych |
| Kopia zapasowa | SELECT | Skrypty kopii zapasowych |

### Zarządzanie rolami

```sql
-- Utwórz rolę grupową
CREATE ROLE archeologi;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO archeologi;

-- Przypisz użytkowników do grupy
GRANT archeologi TO archeologo1;
GRANT archeologi TO archeologo2;
```

## Przepływ pracy wieloużytkownikowej

### Organizacja pracy

#### Według obszaru
- Przydziel różne obszary różnym operatorom
- Unikaj nakładania się

#### Według typu
- Jeden operator: JS warstw (depozytów)
- Drugi operator: JS murów
- Kolejny operator: zabytki

#### Według stanowiska
- Różne stanowiska dla różnych zespołów

### Zarządzanie konfliktami

#### Blokowanie rekordu (zalecane)
1. Przed edycją sprawdź, czy nikt nie pracuje nad tym samym rekordem
2. Komunikuj się z zespołem

#### Rozwiązywanie konfliktów
W przypadku równoczesnych zmian:
1. Ostatnia zmiana wygrywa
2. Sprawdzaj dane po każdej sesji
3. Używaj pola „data modyfikacji” do śledzenia zmian

### Synchronizacja

Z PostgreSQL synchronizacja jest automatyczna:
- Każda zmiana jest natychmiast widoczna dla innych
- Ręczna synchronizacja nie jest potrzebna
- Odśwież kartę, aby zobaczyć aktualizacje

## Kopia zapasowa i bezpieczeństwo

### Automatyczna kopia zapasowa

Skrypt codziennej kopii zapasowej:
```bash
#!/bin/bash
# backup_pyarchinit.sh
DATE=$(date +%Y%m%d)
BACKUP_DIR=/var/backups/pyarchinit
pg_dump -U pyarchinit -h localhost pyarchinit_db > $BACKUP_DIR/backup_$DATE.sql
gzip $BACKUP_DIR/backup_$DATE.sql

# Zachowaj tylko ostatnie 30 dni
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete
```

Zaplanuj za pomocą cron:
```bash
# crontab -e
0 2 * * * /path/to/backup_pyarchinit.sh
```

### Przywracanie

```bash
# Przywracanie z kopii zapasowej
gunzip backup_20260114.sql.gz
psql -U pyarchinit -h localhost pyarchinit_db < backup_20260114.sql
```

### Bezpieczeństwo

1. **Silne hasła**: co najmniej 12 znaków, wielkie i małe litery oraz cyfry
2. **Połączenia SSL**: włącz SSL dla połączeń zdalnych
3. **Zapora sieciowa**: ogranicz dostęp do portu 5432
4. **Aktualizacje**: utrzymuj PostgreSQL w aktualnej wersji
5. **Dziennik audytu**: włącz rejestrowanie połączeń

### SSL dla połączeń zdalnych

W `postgresql.conf`:
```
ssl = on
ssl_cert_file = 'server.crt'
ssl_key_file = 'server.key'
```

W `pg_hba.conf`:
```
hostssl    pyarchinit_db    pyarchinit    0.0.0.0/0    md5
```

## Monitorowanie

### Aktywne połączenia

```sql
SELECT
    usename,
    client_addr,
    state,
    query_start,
    query
FROM pg_stat_activity
WHERE datname = 'pyarchinit_db';
```

### Rozmiar bazy danych

```sql
SELECT pg_size_pretty(pg_database_size('pyarchinit_db'));
```

### Aktywne blokady

```sql
SELECT
    l.locktype,
    l.relation::regclass,
    l.mode,
    l.granted,
    a.usename,
    a.query
FROM pg_locks l
JOIN pg_stat_activity a ON l.pid = a.pid
WHERE l.database = (SELECT oid FROM pg_database WHERE datname = 'pyarchinit_db');
```

## Migracja z SQLite

### Eksport z SQLite

1. Otwórz PyArchInit z bazą danych SQLite
2. **PyArchInit** → **Narzędzia** → **Eksportuj bazę danych**
3. Wyeksportuj w formacie SQL

### Import do PostgreSQL

1. Skonfiguruj połączenie PostgreSQL
2. Utwórz pusty schemat
3. Zaimportuj wyeksportowane dane

### Skrypt migracji

```python
# Przykład koncepcyjny
# Użyj specjalnych narzędzi do migracji
from sqlalchemy import create_engine

sqlite_engine = create_engine('sqlite:///pyarchinit.db')
pg_engine = create_engine('postgresql://user:pass@server/pyarchinit_db')

# Kopiowanie tabel
for table in tables:
    data = sqlite_engine.execute(f"SELECT * FROM {table}")
    pg_engine.execute(f"INSERT INTO {table} VALUES ...")
```

## Dobre praktyki

### 1. Planowanie

- Określ role i zakresy odpowiedzialności
- Ustal konwencje pracy
- Dokumentuj procedury

### 2. Komunikacja

- Kanał komunikacji zespołu (czat, e-mail)
- Zgłaszaj rozpoczęcie/zakończenie sesji pracy
- Informuj, które obszary edytujesz

### 3. Kopia zapasowa

- Automatyczne codzienne kopie zapasowe
- Okresowe testy przywracania
- Kopie zapasowe poza siedzibą

### 4. Szkolenie

- Szkolenie z wieloużytkownikowego przepływu pracy
- Dokumentacja procedur
- Dostępne wsparcie techniczne

## Rozwiązywanie problemów

### Połączenie odrzucone

**Przyczyny**:
- Serwer nieosiągalny
- Blokada przez zaporę sieciową
- Błędne dane logowania

**Rozwiązania**:
- Sprawdź łączność sieciową
- Sprawdź reguły zapory sieciowej
- Sprawdź dane logowania

### Przekroczony czas połączenia

**Przyczyny**:
- Wolna sieć
- Przeciążony serwer
- Zbyt wiele połączeń

**Rozwiązania**:
- Zoptymalizuj sieć
- Zwiększ zasoby serwera
- Ogranicz liczbę jednoczesnych połączeń

### Blokada bazy danych

**Przyczyna**: Niezakończone transakcje

**Rozwiązanie**:
```sql
-- Zidentyfikuj procesy blokujące
SELECT * FROM pg_locks WHERE NOT granted;

-- Zakończ proces (ostrożnie)
SELECT pg_terminate_backend(pid);
```

## Źródła

### Konfiguracja
- `modules/db/pyarchinit_conn_strings.py` - Ciągi połączenia
- `gui/pyarchinit_Setting.py` - Interfejs konfiguracji

### Dokumentacja zewnętrzna
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [PostGIS Documentation](https://postgis.net/documentation/)

---

## Samouczek wideo

### Konfiguracja wieloużytkownikowa
`[Placeholder: video_multiutente_setup.mp4]`

**Zawartość**:
- Instalacja PostgreSQL
- Konfiguracja serwera
- Konfiguracja klienta
- Zarządzanie użytkownikami

**Przewidywany czas trwania**: 20–25 minut

### Wspólny przepływ pracy
`[Placeholder: video_multiutente_workflow.mp4]`

**Zawartość**:
- Organizacja pracy
- Zarządzanie konfliktami
- Dobre praktyki

**Przewidywany czas trwania**: 12–15 minut

---

*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_concurrency_animation.html)
