# PyArchInit – StratiGraph: identyfikatory UUID

## Spis treści
1. [Wprowadzenie](#wprowadzenie)
2. [Czym są UUID](#czym-są-uuid)
3. [Dlaczego StratiGraph potrzebuje UUID](#dlaczego-stratigraph-potrzebuje-uuid)
4. [Jak działają w PyArchInit](#jak-działają-w-pyarchinit)
5. [Tabele z UUID](#tabele-z-uuid)
6. [Najczęściej zadawane pytania](#najczęściej-zadawane-pytania)

---

## Wprowadzenie

Od wersji **5.0.1-alpha** PyArchInit zawiera system **uniwersalnych identyfikatorów (UUID)** dla wszystkich encji archeologicznych. Ta funkcja jest częścią europejskiego projektu **StratiGraph** (Horizon Europe) i gwarantuje, że każdy rekord w bazie danych ma stabilny identyfikator, unikalny w skali globalnej.

<!-- VIDEO: Introduzione agli UUID in StratiGraph -->
> **Samouczek wideo**: [Tu wstaw link do filmu wprowadzającego o UUID]

---

## Czym są UUID

**UUID** (Universally Unique Identifier) to 128-bitowy kod alfanumeryczny, który jednoznacznie identyfikuje encję. PyArchInit używa wersji 4 (UUID v4), generowanej losowo.

### Przykład UUID

```
a3f7b2c1-8d4e-4f5a-9b6c-1234567890ab
```

### Cechy UUID

| Cecha | Opis |
|---------------|-------------|
| **Format** | 32 znaki szesnastkowe rozdzielone łącznikami (8-4-4-4-12) |
| **Unikalność** | Prawdopodobieństwo kolizji jest statystycznie pomijalne (~1 na 2^122) |
| **Niezależność** | Nie zależy od bazy danych, serwera ani momentu utworzenia |
| **Trwałość** | Raz nadany, nigdy się nie zmienia |
| **Wersja** | UUID v4 (generowany losowo) |

### Różnica w porównaniu z tradycyjnymi identyfikatorami

| Typ ID | Przykład | Stabilny między bazami? | Unikalny globalnie? |
|---------|---------|-----------------|---------------------|
| Autoinkrementacja (id_us) | `1`, `2`, `3`... | Nie | Nie |
| Ograniczenie złożone | `Sito1-Area1-US100` | Tak (semantycznie) | Zależy |
| **UUID** | `a3f7b2c1-8d4e-...` | **Tak** | **Tak** |

Identyfikatory autoinkrementowane (`id_us`, `id_invmat` itd.) zmieniają się przy kopiowaniu bazy danych lub imporcie danych. UUID natomiast pozostają **zawsze takie same**, niezależnie od tego, gdzie znajdują się dane.

---

## Dlaczego StratiGraph potrzebuje UUID

Projekt StratiGraph wymaga, aby dane archeologiczne można było:

### 1. Eksportować do grafu wiedzy (Knowledge Graph)

Dane PyArchInit są eksportowane jako **pakiety** (bundle, czyli ustrukturyzowane paczki) do centralnego grafu wiedzy (Knowledge Graph). Każda encja musi mieć stabilny identyfikator, aby została rozpoznana w grafie.

```
Encja lokalna (PyArchInit)  -->  UUID  -->  Knowledge Graph (StratiGraph)
     JS 100                   a3f7b2c1...        E18 Physical Thing
```

### 2. Synchronizować między urządzeniami

Gdy pracujesz w terenie bez połączenia z internetem, dane są zapisywane lokalnie. Po przywróceniu połączenia dane są synchronizowane. UUID gwarantują, że ten sam rekord zostanie rozpoznany i zaktualizowany (a nie zduplikowany).

### 3. Mapować na CIDOC-CRM

Ontologia CIDOC-CRM wymaga **trwałych URI** dla każdej encji. Do budowy tych URI używa się UUID:

```
http://pyarchinit.org/entity/a3f7b2c1-8d4e-4f5a-9b6c-1234567890ab
```

### 4. Śledzić w czasie

Każda zmiana, eksport czy synchronizacja odwołuje się do tego samego UUID. Dzięki temu można:
- odtworzyć historię rekordu,
- zweryfikować pochodzenie danych,
- łączyć dane z różnych projektów.

---

## Jak działają w PyArchInit

### Automatyczne generowanie

UUID są generowane **automatycznie** w dwóch momentach:

| Moment | Opis |
|---------|-------------|
| **Utworzenie nowego rekordu** | Gdy wprowadzasz nowy rekord (np. nową JS), automatycznie generowany jest UUID v4 |
| **Migracja istniejącej bazy danych** | Przy pierwszym uruchomieniu po aktualizacji wszystkie istniejące rekordy bez UUID otrzymują wygenerowany UUID |

**Nie musisz nic robić**: UUID są w całości zarządzane przez system.

### Gdzie znajduje się UUID

Każda główna tabela bazy danych ma kolumnę `entity_uuid` typu TEXT. Pole jest widoczne w bazie danych, ale nie pojawia się w kartach do wypełniania, ponieważ jest zarządzane wewnętrznie.

### Automatyczna migracja

Gdy aktualizujesz PyArchInit do wersji 5.0.1-alpha (lub nowszej):

1. **Przy pierwszym uruchomieniu** system sprawdza, czy tabele mają kolumnę `entity_uuid`.
2. Jeśli jej brakuje, kolumna jest **dodawana automatycznie**.
3. Istniejące rekordy bez UUID otrzymują **wygenerowany UUID**.
4. Ta operacja odbywa się **tylko raz** na sesję QGIS.

Proces jest przezroczysty i nie wymaga ręcznej interwencji. Działa zarówno z **PostgreSQL**, jak i z **SQLite**.

---

## Tabele z UUID

Kolumna `entity_uuid` występuje w następujących 19 tabelach:

| Tabela | Zawartość |
|---------|-----------|
| `site_table` | Stanowiska archeologiczne |
| `us_table` | Jednostki stratygraficzne (JS/JSM) |
| `inventario_materiali_table` | Inwentarz zabytków |
| `tomba_table` | Groby |
| `periodizzazione_table` | Periodyzacja i fazy |
| `struttura_table` | Struktury |
| `campioni_table` | Próbki |
| `individui_table` | Osobniki (antropologia) |
| `pottery_table` | Ceramika |
| `media_table` | Pliki multimedialne |
| `media_thumb_table` | Miniatury mediów |
| `media_to_entity_table` | Powiązania media–encja |
| `fauna_table` | Dane archeozoologiczne (Fauna) |
| `ut_table` | Jednostki topograficzne (UT) |
| `tma_materiali_archeologici` | TMA – materiały archeologiczne |
| `tma_materiali_ripetibili` | TMA – materiały powtarzalne |
| `archeozoology_table` | Archeozoologia |
| `documentazione_table` | Dokumentacja |
| `inventario_lapidei_table` | Inwentarz zabytków kamiennych |

---

## Najczęściej zadawane pytania

### Czy muszę ręcznie wpisywać UUID?

**Nie.** UUID są generowane automatycznie przez system. Nie trzeba (ani nie zaleca się) zmieniać ich ręcznie.

### Co się stanie, jeśli skopiuję bazę danych?

UUID są kopiowane razem z bazą danych. To zamierzone zachowanie: ten sam rekord zachowuje ten sam UUID także w różnych kopiach bazy danych.

### Czy mogę zobaczyć UUID w kartach?

Obecnie UUID nie są widoczne w kartach do wypełniania. Można je zobaczyć bezpośrednio w bazie danych (np. za pomocą DB Managera w QGIS) w kolumnie `entity_uuid` każdej tabeli.

### Czy UUID spowalniają bazę danych?

Nie. UUID to zwykłe pole TEXT i nie ma istotnego wpływu na wydajność bazy danych.

### Co dzieje się z istniejącymi bazami danych?

Istniejące bazy danych są aktualizowane automatycznie przy pierwszym uruchomieniu: dodawana jest kolumna `entity_uuid`, a wszystkie istniejące rekordy otrzymują wygenerowany UUID.

### Czy UUID działają zarówno z PostgreSQL, jak i z SQLite?

Tak. System jest zgodny z oboma typami baz danych obsługiwanymi przez PyArchInit.

---

*Dokumentacja PyArchInit – StratiGraph UUID*
*Wersja: 5.0.1-alpha*
*Ostatnia aktualizacja: luty 2026*
