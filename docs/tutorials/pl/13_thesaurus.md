# Tutorial 13: Zarządzanie tezaurusem

## Wprowadzenie

**Tezaurus** PyArchInit to scentralizowany system zarządzania słownikami kontrolowanymi. Pozwala definiować i utrzymywać listy wartości używane we wszystkich kartach wtyczki, zapewniając spójność terminologiczną i ułatwiając wyszukiwanie.

### Główne funkcje

- Zarządzanie słownikami dla każdej karty
- Obsługa wielu języków
- Skróty i rozwinięte opisy
- Integracja z GPT do podpowiedzi
- Import/eksport z plików CSV

---

## Otwieranie tezaurusa

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Tezaurus** (lub **Thesaurus form**)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Tezaurus** (książka/słownik)

---

## Przegląd interfejsu

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | Wybór tabeli | Wybór karty do skonfigurowania |
| 3 | Pola skrótu | Kod, rozwinięcie, typologia |
| 4 | Opis | Szczegółowy opis terminu |
| 5 | Język | Wybór języka |
| 6 | Narzędzia | Import CSV, podpowiedzi GPT |

---

## Pola tezaurusa

### Nazwa tabeli

**Pole**: `comboBox_nome_tabella`
**Baza danych**: `nome_tabella`

Wybiera kartę, dla której definiujesz wartości.

**Dostępne tabele:**
| Tabela | Opis |
|---------|-------------|
| `us_table` | Karta JS/JSM |
| `site_table` | Karta stanowiska |
| `periodizzazione_table` | Periodyzacja |
| `inventario_materiali_table` | Inwentarz zabytków |
| `pottery_table` | Karta ceramiki |
| `campioni_table` | Karta próbek |
| `documentazione_table` | Dokumentacja |
| `tomba_table` | Karta grobu |
| `individui_table` | Karta osobników |
| `fauna_table` | Archeozoologia |
| `ut_table` | Karta UT |

### Skrót

**Pole**: `comboBox_sigla`
**Baza danych**: `sigla`

Krótki kod/skrót terminu.

**Przykłady:**
- `MR` dla muru (Muro)
- `US` dla jednostki stratygraficznej (Unita Stratigrafica)
- `CR` dla ceramiki (Ceramica)

### Rozwinięcie skrótu

**Pole**: `comboBox_sigla_estesa`
**Baza danych**: `sigla_estesa`

Pełna forma terminu.

**Przykłady:**
- `Muro perimetrale`
- `Unita Stratigrafica`
- `Ceramica comune`

### Opis

**Pole**: `textEdit_descrizione_sigla`
**Baza danych**: `descrizione`

Szczegółowy opis terminu, definicja, uwagi dotyczące użycia.

### Typologia skrótu

**Pole**: `comboBox_tipologia_sigla`
**Baza danych**: `tipologia_sigla`

Kod liczbowy identyfikujący pole docelowe.

**Struktura kodów:**
```
X.Y, gdzie:
X = numer karty (1 Stanowisko, 2 JS/JSM, 3 Inwentarz zabytków, 4 Próbki, 6 Struktura,
    7 Grób, 8 Osobniki, 9 Dokumentacja, 10 TMA, 11 Ceramika, 12 UT, 13 Fauna)
Y = numer pola
```

**Przykłady dla us_table:**
| Kod | Pole |
|--------|-------|
| 2.1 | Sektor |
| 2.3 | Definicja stratygraficzna |
| 2.4 | Definicja interpretacyjna |

### Język

**Pole**: `comboBox_lingua`
**Baza danych**: `lingua`

Język terminu.

**Obsługiwane języki:**
- IT (włoski)
- EN_US (angielski)
- DE (niemiecki)
- FR (francuski)
- ES (hiszpański)
- AR (arabski)
- CA (kataloński)
- RO (rumuński)
- PT (portugalski)
- EL (grecki)
- PL (polski)

---

## Pola hierarchii

### ID Parent

**Pole**: `comboBox_id_parent`
**Baza danych**: `id_parent`

ID terminu nadrzędnego (dla struktur hierarchicznych).

### Parent Sigla

**Pole**: `comboBox_parent_sigla`
**Baza danych**: `parent_sigla`

Skrót terminu nadrzędnego.

### Hierarchy Level

**Pole**: `spinBox_hierarchy`
**Baza danych**: `hierarchy_level`

Poziom w hierarchii (0 = korzeń, 1 = pierwszy poziom itd.).

---

## Funkcje specjalne

### Własny tezaurus i inne języki

Tezaurus należy do projektu. Nowa baza danych jest na początku **pusta**; hasła przykładowe, w 11 językach, znajdują się tylko w przykładowej bazie danych (`resources/dbfiles/pyarchinit_db.sqlite`): można ich używać, uzupełniać je, zmieniać albo usunąć wszystkie i zacząć od nowa. Wtyczka nigdy sama nie dodaje haseł.

**Terminy zapisane w innym języku.** Listy rozwijane pokazują najpierw hasła w języku QGIS, a potem te, które istnieją tylko w innym języku, oznaczone jego kodem: `Strato di cenere (it)`. Oznaczenie widać tylko na ekranie: w rekordzie zapisuje się `Strato di cenere`.

**Dodaj tłumaczenie.** Otwórz hasło, naciśnij przycisk, wybierz język i wpisz termin oraz opis: nowe hasło ma ten sam **skrót**, który łączy tłumaczenia. Dla haseł przykładowych tłumaczenie jest już podpowiedziane. Przy zmianie skrótu lub usuwaniu hasła karta pyta, czy zrobić to samo z jego tłumaczeniami.

**Jeden skrót na termin.** Jeśli dwa terminy na tej samej liście mają ten sam skrót, ich tłumaczeń nie da się powiązać.

### Importuj z SKOS

Przycisk **Importuj z SKOS** przenosi do Twojego tezaurusa terminy pyArchInit opublikowane w repozytorium słowników Extended Matrix. Przydaje się w nowej bazie danych, która na początku jest pusta.

1. Wybierz kartę i naciśnij **Pobierz z repozytorium** albo otwórz plik `.ttl` przyciskiem **Otwórz plik…**.
2. Wybierz listy i języki. Obok każdego języka widać, ile terminów ma źródło.
3. Sprawdź podgląd i odznacz to, czego nie chcesz.
4. Naciśnij **Importuj** i potwierdź.

Do czasu potwierdzenia nic nie jest zapisywane, a Twoje hasła pozostają bez zmian. **Inne niż Twoje**: hasło nie jest zaznaczone; jeśli je zaznaczysz, tekst źródła zastąpi Twój. **Niejednoznaczny skrót**: skrót oznacza kilka terminów i hasło nie jest importowane. Tłumaczenia otrzymują skrót, którego już używasz. Usunięte hasło zostanie ponownie zaproponowane jako nowe. Hasła wycofane ze słownika nie są proponowane; te, które już są w Twoim tezaurusie, pozostają.

### Podpowiedzi GPT

Przycisk „Podpowiedzi” korzysta z OpenAI GPT, aby:
- Generować opisy automatycznie
- Podawać odnośniki do Wikipedii
- Proponować definicje w kontekście archeologicznym

**Użycie:**
1. Wybierz lub wpisz termin w polu „Rozwinięcie skrótu”
2. Kliknij „Podpowiedzi”
3. Wybierz model GPT
4. Poczekaj na wygenerowanie
5. Przejrzyj i zapisz

**Uwaga:** wymaga skonfigurowanego klucza API OpenAI.

### Import CSV

W przypadku baz danych SQLite możesz importować słowniki z plików CSV.

**Wymagany format CSV:**
```text
nome_tabella,sigla,sigla_estesa,descrizione,tipologia_sigla,lingua
us_table,MR,Muro,Struttura muraria,2.4,IT
us_table,PV,Pavimento,Superficie di calpestio,2.4,IT
```

**Procedura:**
1. Kliknij „Importuj CSV”
2. Wybierz plik
3. Potwierdź import
4. Sprawdź zaimportowane dane

---

## Procedura pracy

### Dodawanie nowego terminu

1. **Otwarcie tezaurusa**
   - Z menu lub z paska narzędzi

2. **Nowy rekord**
   - Kliknij „Nowy rekord”

3. **Wybór tabeli**
   ```
   Nome tabella: us_table
   ```

4. **Definicja terminu**
   ```
   Sigla: PZ
   Sigla estesa: Pozzo
   Tipologia sigla: 2.4
   Lingua: IT
   ```

5. **Opis**
   ```
   Struttura scavata nel terreno per
   l'approvvigionamento idrico.
   Generalmente di forma circolare
   con rivestimento in pietra o laterizi.
   ```

6. **Zapisywanie**
   - Kliknij „Zapisz”

### Wyszukiwanie terminów

1. Kliknij „Nowe wyszukiwanie”
2. Wypełnij kryteria:
   - Nazwa tabeli
   - Skrót lub rozwinięcie skrótu
   - Język
3. Kliknij „Szukaj”
4. Przeglądaj wyniki

### Modyfikowanie istniejącego terminu

1. Wyszukaj termin do zmiany
2. Zmień potrzebne pola
3. Kliknij „Zapisz”

---

## Organizacja kodów typologii

### Kody kart

Kodów się nie wybiera: każda lista rozwijana w karcie odczytuje swój własny, stały kod. Kilka przykładów — pełną listę, karta po karcie, otworzysz z okna tezaurusa przyciskiem **Zobacz listę kodów**:

**site_table (1.x):**
| Kod | Pole |
|--------|-------|
| 1.1 | Definicja stanowiska |
| 1.2 | Państwo |
| 1.3 | Region |
| 1.4 | Prowincja |
| 1.5 | Gmina |

**us_table (2.x):**
| Kod | Pole |
|--------|-------|
| 2.1 | Sektor |
| 2.3 | Definicja stratygraficzna |
| 2.4 | Definicja interpretacyjna |
| 2.8 | Metoda eksploracji |

**inventario_materiali_table (3.x):**
| Kod | Pole |
|--------|-------|
| 3.1 | Typ zabytku |
| 3.2 | Klasa materiału |
| 3.3 | Definicja |

**pottery_table (11.x):**
| Kod | Pole |
|--------|-------|
| 11.1 | Fabric (masa ceramiczna) |
| 11.4 | Forma |
| 11.6 | Ware (grupa technologiczna) |

---

## Dobre praktyki

### Spójność terminologiczna

- Zawsze używaj tych samych terminów dla tych samych pojęć
- Unikaj nieudokumentowanych synonimów
- Dokumentuj przyjęte konwencje

### Wielojęzyczność

- Twórz terminy we wszystkich potrzebnych językach
- Utrzymuj odpowiedniości między językami
- Używaj oficjalnych tłumaczeń, jeśli są dostępne

### Hierarchia

- Używaj struktury hierarchicznej dla terminów powiązanych
- Jasno definiuj poziomy
- Dokumentuj relacje

### Utrzymanie

- Okresowo przeglądaj słowniki
- Usuwaj przestarzałe terminy
- Aktualizuj opisy

---

## Rozwiązywanie problemów

### Problem: termin nie jest widoczny na listach rozwijanych

**Przyczyna:** błędny kod typologii lub niezgodny język.

**Rozwiązanie:**
1. Sprawdź kod tipologia_sigla
2. Sprawdź ustawiony język
3. Sprawdź, czy rekord został zapisany

### Problem: import CSV nie powiódł się

**Przyczyna:** nieprawidłowy format pliku.

**Rozwiązanie:**
1. Sprawdź strukturę pliku CSV
2. Sprawdź separatory (przecinek)
3. Sprawdź kodowanie (UTF-8)

### Problem: podpowiedzi GPT nie działają

**Przyczyna:** brak klucza API lub klucz nieprawidłowy.

**Rozwiązanie:**
1. Sprawdź konfigurację klucza API
2. Sprawdź połączenie z internetem
3. Sprawdź saldo konta OpenAI

---

## Odniesienia

### Baza danych

- **Tabela**: `pyarchinit_thesaurus_sigle`
- **Klasa mapper**: `PYARCHINIT_THESAURUS_SIGLE`
- **ID**: `id_thesaurus_sigle`

### Pliki źródłowe

- **UI**: `gui/ui/Thesaurus.ui`
- **Kontroler**: `tabs/Thesaurus.py`

---

## Samouczek wideo

### Zarządzanie słownikami
**Czas trwania**: 10–12 minut
- Struktura tezaurusa
- Dodawanie terminów
- Organizacja kodów

[Placeholder video: video_thesaurus_gestione.mp4]

### Wielojęzyczność i import
**Czas trwania**: 8–10 minut
- Konfiguracja języków
- Import z CSV
- Podpowiedzi GPT

[Placeholder video: video_thesaurus_avanzato.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*

---

## Animacja interaktywna

Zapoznaj się z animacją interaktywną, aby lepiej zrozumieć ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_thesaurus_animation.html)
