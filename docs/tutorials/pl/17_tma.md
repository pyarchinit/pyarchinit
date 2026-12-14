# Tutorial 17: TMA - Tabela materiałów archeologicznych

## Wprowadzenie

**Karta TMA** (Tabella Materiali Archeologici — tabela materiałów archeologicznych) to zaawansowany moduł PyArchInit do zarządzania materiałami z wykopalisk zgodnie z włoskimi standardami ministerialnymi. Pozwala na szczegółową katalogację zgodną z normami ICCD (Istituto Centrale per il Catalogo e la Documentazione — Centralny Instytut Katalogu i Dokumentacji).

### Główne cechy

- Katalogacja zgodna ze standardem ICCD
- Zarządzanie materiałami według skrzynek/pojemników
- Szczegółowe pola chronologiczne
- Tabela powiązanych materiałów
- Zintegrowane zarządzanie mediami
- Eksport etykiet i kart PDF

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta TMA**

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **TMA**

---

## Przegląd interfejsu

Karta ma rozbudowany interfejs z wieloma polami.

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | Pola identyfikacyjne | Stanowisko, obszar, JS, skrzynka |
| 3 | Pola lokalizacji | Miejsce przechowywania, pomieszczenie, sondaż |
| 4 | Pola chronologiczne | Przedział, podokres, chronologie |
| 5 | Tabela materiałów | Szczegóły powiązanych materiałów |
| 6 | Zakładka Media | Obrazy i dokumenty |

---

## Pola identyfikacyjne

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Stanowisko archeologiczne (SCAN - nazwa wykopalisk wg ICCD).

### Obszar

**Pole**: `comboBox_area`
**Baza danych**: `area`

Obszar wykopalisk.

### JS (DSCU)

**Pole**: `comboBox_us`
**Baza danych**: `dscu`

Jednostka stratygraficzna, z której pochodzą materiały (DSCU = Descrizione Scavo Unita — opis jednostki wykopaliskowej).

### Sektor

**Pole**: `comboBox_settore`
**Baza danych**: `settore`

Sektor wykopalisk.

### Inwentarz

**Pole**: `lineEdit_inventario`
**Baza danych**: `inventario`

Numer inwentarzowy.

### Skrzynka

**Pole**: `lineEdit_cassetta`
**Baza danych**: `cassetta`

Numer skrzynki/pojemnika.

---

## Pola lokalizacji ICCD

### LDCT - Typ miejsca przechowywania

**Pole**: `comboBox_ldct`
**Baza danych**: `ldct`

Typ miejsca przechowywania.

**Wartości ICCD:**
- museo (muzeum)
- soprintendenza (urząd konserwatorski)
- deposito (magazyn)
- laboratorio (laboratorium)
- altro (inne)

### LDCN - Nazwa miejsca przechowywania

**Pole**: `lineEdit_ldcn`
**Baza danych**: `ldcn`

Konkretna nazwa miejsca przechowywania.

### Poprzednie miejsce przechowywania

**Pole**: `lineEdit_vecchia_coll`
**Baza danych**: `vecchia_collocazione`

Ewentualne wcześniejsze miejsce przechowywania.

### SCAN - Nazwa wykopalisk

**Pole**: `lineEdit_scan`
**Baza danych**: `scan`

Oficjalna nazwa wykopalisk/badań.

### Sondaż

**Pole**: `comboBox_saggio`
**Baza danych**: `saggio`

Sondaż/wykop, którego dotyczą materiały.

### Pomieszczenie/Locus

**Pole**: `lineEdit_vano`
**Baza danych**: `vano_locus`

Pomieszczenie lub locus, z którego pochodzą materiały.

---

## Pola chronologiczne

### DTZG - Przedział chronologiczny

**Pole**: `comboBox_dtzg`
**Baza danych**: `dtzg`

Ogólny okres chronologiczny.

**Przykłady ICCD:**
- eta del bronzo (epoka brązu)
- eta del ferro (epoka żelaza)
- eta romana (okres rzymski)
- eta medievale (średniowiecze)

### DTZS - Podokres chronologiczny

**Pole**: `comboBox_dtzs`
**Baza danych**: `dtzs`

Podział okresu.

**Przykłady:**
- antico/a (wczesny/a)
- medio/a (środkowy/a)
- tardo/a (późny/a)
- finale (schyłkowy)

### Chronologie

**Pole**: `tableWidget_cronologie`
**Baza danych**: `cronologie`

Tabela dla chronologii wielokrotnych lub szczegółowych.

---

## Pola pozyskania

### AINT - Typ pozyskania

**Pole**: `comboBox_aint`
**Baza danych**: `aint`

Sposób pozyskania materiałów.

**Wartości ICCD:**
- scavo (wykopaliska)
- ricognizione (prospekcja)
- acquisto (zakup)
- donazione (darowizna)
- sequestro (konfiskata)

### AIND - Data pozyskania

**Pole**: `dateEdit_aind`
**Baza danych**: `aind`

Data pozyskania.

### RCGD - Data prospekcji

**Pole**: `dateEdit_rcgd`
**Baza danych**: `rcgd`

Data prospekcji (jeśli dotyczy).

### RCGZ - Szczegóły prospekcji

**Pole**: `textEdit_rcgz`
**Baza danych**: `rcgz`

Uwagi dotyczące prospekcji.

---

## Pola materiałów

### OGTM - Materiał

**Pole**: `comboBox_ogtm`
**Baza danych**: `ogtm`

Materiał główny (Oggetto Tipo Materiale — typ materiału obiektu).

**Wartości ICCD:**
- ceramica (ceramika)
- vetro (szkło)
- metallo (metal)
- osso (kość)
- pietra (kamień)
- laterizio (ceramika budowlana)

### Liczba zabytków

**Pole**: `spinBox_n_reperti`
**Baza danych**: `n_reperti`

Łączna liczba zabytków.

### Waga

**Pole**: `doubleSpinBox_peso`
**Baza danych**: `peso`

Łączna waga w gramach.

### DESO - Wskazanie obiektów

**Pole**: `textEdit_deso`
**Baza danych**: `deso`

Zwięzły opis obiektów.

---

## Szczegółowa tabela materiałów

**Widżet**: `tableWidget_materiali`
**Powiązana tabela**: `tma_materiali`

Pozwala zarejestrować poszczególne materiały znajdujące się w skrzynce.

### Kolumny

| Pole ICCD | Opis |
|------------|-------------|
| MADI | Inwentarz materiału |
| MACC | Kategoria |
| MACL | Klasa |
| MACP | Doprecyzowanie typologiczne |
| MACD | Definicja |
| Cronologia | Datowanie szczegółowe |
| MACQ | Ilość |

### Zarządzanie wierszami

| Przycisk | Funkcja |
|----------|----------|
| + | Dodaj materiał |
| - | Usuń materiał |

---

## Pola dokumentacji

### FTAP - Typ fotografii

**Pole**: `comboBox_ftap`
**Baza danych**: `ftap`

Typ dokumentacji fotograficznej.

### FTAN - Kod fotografii

**Pole**: `lineEdit_ftan`
**Baza danych**: `ftan`

Kod identyfikacyjny fotografii.

### DRAT - Typ rysunku

**Pole**: `comboBox_drat`
**Baza danych**: `drat`

Typ dokumentacji rysunkowej.

### DRAN - Kod rysunku

**Pole**: `lineEdit_dran`
**Baza danych**: `dran`

Kod identyfikacyjny rysunku.

### DRAA - Autor rysunku

**Pole**: `lineEdit_draa`
**Baza danych**: `draa`

Autor rysunku.

---

## Zakładka Media

Zarządzanie obrazami powiązanymi ze skrzynką/TMA.

### Funkcje

- Wyświetlanie miniatur
- Przeciągnij i upuść, aby dodać obrazy
- Dwukrotne kliknięcie, aby wyświetlić
- Powiązanie z bazą danych mediów

---

## Zakładka Table View

Widok tabelaryczny wszystkich rekordów TMA do szybkiego przeglądania.

### Funkcje

- Widok siatki
- Sortowanie według kolumny
- Szybkie filtry
- Zaznaczanie wielu rekordów

---

## Eksport i druk

### Eksport PDF

| Opcja | Opis |
|---------|-------------|
| Karta TMA | Pełna karta |
| Etykiety | Etykiety na skrzynki |

### Etykiety skrzynek

Automatyczne generowanie etykiet do:
- Identyfikacji skrzynek
- Zwięzłego opisu zawartości
- Danych o pochodzeniu
- Kodu kreskowego (opcjonalnie)

---

## Procedura pracy

### Rejestrowanie nowej TMA

1. **Otwarcie karty**
   - Z menu lub z paska narzędzi

2. **Nowy rekord**
   - Kliknij „Nowy rekord”

3. **Dane identyfikacyjne**
   ```
   Sito: Villa Romana
   Area: 1000
   US: 150
   Cassetta: C-001
   ```

4. **Lokalizacja**
   ```
   LDCT: deposito
   LDCN: Deposito Soprintendenza Roma
   SCAN: Scavi Villa Romana 2024
   ```

5. **Chronologia**
   ```
   DTZG: eta romana
   DTZS: imperiale
   ```

6. **Materiały** (tabela)
   ```
   | Inv | Cat | Classe | Def | Q.ta |
   |-----|-----|--------|-----|------|
   | 001 | ceramica | comune | olla | 5 |
   | 002 | ceramica | sigillata | piatto | 3 |
   | 003 | vetro | - | unguentario | 1 |
   ```

7. **Zapisywanie**
   - Kliknij „Zapisz”

---

## Dobre praktyki

### Standard ICCD

- Używaj słowników kontrolowanych ICCD
- Przestrzegaj oficjalnych skrótów
- Zachowuj spójność terminologiczną

### Organizacja skrzynek

- Unikalna, kolejna numeracja
- Jedna TMA na fizyczną skrzynkę
- W miarę możliwości rozdzielaj według JS

### Dokumentacja

- Zawsze łącz fotografie i rysunki
- Używaj unikalnych kodów dla mediów
- Zapisuj autora i datę

---

## Rozwiązywanie problemów

### Problem: słowniki ICCD niedostępne

**Przyczyna**: tezaurus nie jest skonfigurowany.

**Rozwiązanie**:
1. Zaimportuj standardowe słowniki ICCD
2. Sprawdź konfigurację tezaurusa

### Problem: materiały nie zostały zapisane

**Przyczyna**: tabela materiałów nie jest zsynchronizowana.

**Rozwiązanie**:
1. Sprawdź, czy wszystkie pola obowiązkowe są wypełnione
2. Zapisz kartę główną przed dodaniem materiałów

---

## Odniesienia

### Baza danych

- **Tabela główna**: `tma_materiali_archeologici`
- **Tabela szczegółowa**: `tma_materiali`
- **Klasa mapper**: `TMA`, `TMA_MATERIALI`
- **ID**: `id`

### Pliki źródłowe

- **UI**: `gui/ui/Tma.ui`
- **Kontroler**: `tabs/Tma.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Tmasheet_pdf.py`
- **Etykiety**: `modules/utility/pyarchinit_tma_label_pdf.py`

---

## Samouczek wideo

### Katalogacja TMA
**Czas trwania**: 15–18 minut
- Standard ICCD
- Pełne wypełnianie karty
- Zarządzanie materiałami

[Placeholder video: video_tma_catalogazione.mp4]

### Generowanie etykiet
**Czas trwania**: 5–6 minut
- Konfiguracja etykiet
- Druk seryjny
- Dostosowywanie

[Placeholder video: video_tma_etichette.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
