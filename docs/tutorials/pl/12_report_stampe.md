# Tutorial 12: Raporty i wydruki PDF

## Wprowadzenie

PyArchInit oferuje kompletny system generowania **raportów PDF** dla wszystkich kart archeologicznych. Ta funkcja pozwala eksportować dokumentację w formie gotowej do druku, zgodnej ze standardami ministerialnymi i gotowej do archiwizacji.

### Dostępne rodzaje raportów

| Typ | Opis | Karta źródłowa |
|------|-------------|----------------|
| Karty JS | Pełne raporty JS/JSM | Karta JS |
| Indeks JS | Zwięzły wykaz JS | Karta JS |
| Karty periodyzacji | Raporty okresów/faz | Karta periodyzacji |
| Karty struktur | Raporty struktur | Karta struktury |
| Karty zabytków | Raporty inwentarza zabytków | Karta inwentarza |
| Karty grobów | Raporty pochówków | Karta grobu |
| Karty próbek | Raporty próbek | Karta próbek |
| Karty osobników | Raporty antropologiczne | Karta osobników |

## Otwieranie funkcji

### Z menu głównego
1. **PyArchInit** na pasku menu
2. Wybierz **Eksport PDF**

### Z paska narzędzi
Kliknij ikonę **PDF** na pasku narzędzi PyArchInit

## Interfejs eksportu

### Przegląd okna

Okno eksportu PDF zawiera:

```
+------------------------------------------+
|        PyArchInit - Eksport PDF           |
+------------------------------------------+
| Stanowisko: [Lista wyboru]         [v]   |
+------------------------------------------+
| Karty do eksportu:                        |
| [x] Karty JS                              |
| [x] Karty periodyzacji                    |
| [x] Karty struktur                        |
| [x] Karty zabytków                        |
| [x] Karty grobów                          |
| [x] Karty próbek                          |
| [x] Karty osobników                       |
+------------------------------------------+
| [Otwórz folder] [Eksportuj PDF] [Anuluj]  |
+------------------------------------------+
```

### Wybór stanowiska

| Pole | Opis |
|-------|-------------|
| Lista Stanowisko | Lista wszystkich stanowisk w bazie danych |

**Uwaga**: eksport odbywa się dla jednego stanowiska naraz. Aby wyeksportować kilka stanowisk, powtórz operację.

### Pola wyboru kart

Każde pole wyboru włącza eksport określonego typu:

| Pole wyboru | Generuje |
|----------|--------|
| Karty JS | Pełne karty + indeks JS |
| Karty periodyzacji | Karty okresów + indeks |
| Karty struktur | Karty struktur + indeks |
| Karty zabytków | Karty zabytków + indeks |
| Karty grobów | Karty pochówków + indeks |
| Karty próbek | Karty próbek + indeks |
| Karty osobników | Karty antropologiczne + indeks |

## Proces eksportu

### Krok 1: wybór danych

```python
# Dla każdego wybranego typu system wykonuje:
1. Zapytanie do bazy danych dla wybranego stanowiska
2. Sortowanie danych (według numeru, obszaru itd.)
3. Przygotowanie listy do generowania
```

### Krok 2: generowanie PDF

Dla każdego typu karty:
1. **Karta pojedyncza**: szczegółowy PDF dla każdego rekordu
2. **Indeks**: zbiorczy PDF ze wszystkimi rekordami

### Krok 3: zapisywanie

Wynik trafia do folderu:
```
~/pyarchinit/pyarchinit_PDF_folder/
```

## Zawartość raportów

### Karta JS

Zawarte informacje:
- **Dane identyfikacyjne**: stanowisko, obszar, numer JS, typ jednostki
- **Definicje**: stratygraficzna, interpretacyjna
- **Opis**: pełny tekst opisowy
- **Interpretacja**: analiza interpretacyjna
- **Periodyzacja**: okres/faza początkowa i końcowa
- **Cechy fizyczne**: kolor, konsystencja, sposób powstania
- **Wymiary**: rzędne min./maks., wymiary
- **Relacje**: wykaz relacji stratygraficznych
- **Dokumentacja**: odniesienia do rysunków i fotografii
- **Dane JSM**: (jeśli dotyczy) technika budowy muru, materiały

### Indeks JS

Tabela zbiorcza z kolumnami:
| Stanowisko | Obszar | JS | Def. stratygraficzna | Def. interpretacyjna | Okres |

### Karta periodyzacji

- Stanowisko
- Numer okresu
- Numer fazy
- Chronologia początkowa/końcowa
- Datowanie rozszerzone
- Opis okresu

### Karta struktury

- Dane identyfikacyjne (stanowisko, skrót, numer)
- Kategoria, typologia, definicja
- Opis i interpretacja
- Periodyzacja
- Użyte materiały
- Elementy konstrukcyjne
- Relacje struktury
- Wymiary i rzędne

### Karta zabytku

- Stanowisko, numer inwentarzowy
- Typ zabytku, definicja
- Opis
- Pochodzenie (obszar, JS)
- Stan zachowania
- Datowanie
- Elementy i pomiary
- Bibliografia

### Karta grobu

- Dane identyfikacyjne
- Obrządek (inhumacja/kremacja)
- Typ pochówku i depozycji
- Opis i interpretacja
- Wyposażenie grobowe (obecność, typ, opis)
- Periodyzacja
- Rzędne struktury i osobnika
- Powiązane JS

### Karta próbek

- Stanowisko, numer próbki
- Typ próbki
- Opis
- Pochodzenie (obszar, JS)
- Miejsce przechowywania
- Numer skrzyni

### Karta osobników

- Dane identyfikacyjne
- Płeć, wiek (min./maks.), klasy wieku
- Ułożenie szkieletu
- Orientacja (oś, azymut)
- Stan zachowania
- Obserwacje

## Puste karty do wypełnienia ręcznie

Każdą kartę drukowaną do PDF można wydrukować także **pustą**, aby wypełnić ją ręcznie w terenie. Przycisk **„Pusta karta”** znajduje się obok przycisku eksportu PDF karty (JS/JSM, Periodyzacja, Struktura, Grób, Osobniki, Zabytki, Próbki, Dokumentacja, Zabytki kamienne, Archeozoologia, JT, TMA).

- Karta jest w języku interfejsu, ze wszystkimi etykietami i bez wartości.
- Pola tekstu swobodnego (opis, interpretacja, uwagi…) sięgają do dołu każdej strony; krótkie pola mają co najmniej jedną linię do pisania.
- Karta JS daje dwa pliki: kartę stratygraficzną i kartę murów. Karta Zabytków daje kartę i kartę inwentarzową A5.
- Nazwa pliku to nazwa zwykłej karty z „_pusta”: pusta karta nigdy nie zastępuje wypełnionej.

## Obsługiwane języki

System generuje raporty zgodnie z językiem systemu:

| Język | Kod | Szablon |
|--------|--------|----------|
| Włoski | IT | `build_*_sheets()` |
| Niemiecki | DE | `build_*_sheets_de()` |
| Angielski | EN | `build_*_sheets_en()` |

Język jest wykrywany automatycznie na podstawie ustawień QGIS.

## Folder wyjściowy

### Ścieżka standardowa
```
~/pyarchinit/pyarchinit_PDF_folder/
```

### Struktura wygenerowanych plików

```
pyarchinit_PDF_folder/
├── US_[sito]_schede.pdf           # Pełne karty JS
├── US_[sito]_indice.pdf           # Indeks JS
├── Periodizzazione_[sito].pdf     # Karty periodyzacji
├── Struttura_[sito]_schede.pdf    # Karty struktur
├── Struttura_[sito]_indice.pdf    # Indeks struktur
├── Reperti_[sito]_schede.pdf      # Karty zabytków
├── Reperti_[sito]_indice.pdf      # Indeks zabytków
├── Tomba_[sito]_schede.pdf        # Karty grobów
├── Campioni_[sito]_schede.pdf     # Karty próbek
├── Individui_[sito]_schede.pdf    # Karty osobników
└── ...
```

### Otwieranie folderu

Przycisk **„Otwórz folder”** otwiera katalog wyjściowy bezpośrednio w menedżerze plików systemu.

## Dostosowywanie raportów

### Szablony PDF

Szablony są zdefiniowane w modułach:
- `modules/utility/pyarchinit_exp_USsheet_pdf.py`
- `modules/utility/pyarchinit_exp_Findssheet_pdf.py`
- `modules/utility/pyarchinit_exp_Periodizzazionesheet_pdf.py`
- `modules/utility/pyarchinit_exp_Individui_pdf.py`
- `modules/utility/pyarchinit_exp_Strutturasheet_pdf.py`
- `modules/utility/pyarchinit_exp_Tombasheet_pdf.py`
- `modules/utility/pyarchinit_exp_Campsheet_pdf.py`

### Używana biblioteka

Pliki PDF są generowane za pomocą **ReportLab**, który pozwala na:
- Konfigurowalne układy
- Wstawianie obrazów
- Sformatowane tabele
- Nagłówki/stopki

### Wymagane czcionki

System używa określonych czcionek:
- **Cambria** (czcionka główna)
- Automatyczna instalacja przy pierwszym uruchomieniu wtyczki

## Zalecana procedura

### 1. Przygotowanie danych

```
1. Uzupełnij wszystkie karty stanowiska
2. Sprawdź kompletność danych
3. Sprawdź periodyzację
4. Sprawdź relacje stratygraficzne
```

### 2. Eksport

```
1. Otwórz Eksport PDF
2. Wybierz stanowisko
3. Wybierz rodzaje kart
4. Kliknij „Eksportuj PDF”
5. Poczekaj na zakończenie
```

### 3. Weryfikacja

```
1. Otwórz folder wyjściowy
2. Sprawdź wygenerowane pliki PDF
3. Sprawdź formatowanie
4. Wydrukuj lub zarchiwizuj
```

## Rozwiązywanie problemów

### Błąd: "No form to print"

**Przyczyna**: nie znaleziono żadnego rekordu dla wybranego typu

**Rozwiązanie**:
- Sprawdź, czy istnieją dane dla wybranego stanowiska
- Sprawdź bazę danych

### Puste lub niekompletne pliki PDF

**Możliwe przyczyny**:
1. Niewypełnione pola obowiązkowe
2. Problemy z kodowaniem znaków
3. Brakujące czcionki

**Rozwiązania**:
- Uzupełnij pola obowiązkowe
- Sprawdź instalację czcionki Cambria

### Błąd czcionki

**Przyczyna**: czcionka Cambria nie jest zainstalowana

**Rozwiązanie**:
- Wtyczka próbuje zainstalować ją automatycznie
- W razie problemów zainstaluj ją ręcznie

### Powolny eksport

**Przyczyna**: dużo rekordów do wyeksportowania

**Rozwiązanie**:
- Eksportuj każdy typ osobno
- Poczekaj na zakończenie

## Dobre praktyki

### 1. Organizacja

- Eksportuj regularnie w trakcie wykopalisk
- Twórz kopie zapasowe wygenerowanych plików PDF
- Porządkuj według sezonu/roku

### 2. Kompletność danych

- Wypełnij wszystkie pola przed eksportem
- Sprawdź rzędne pochodzące z pomiarów GIS
- Sprawdź relacje stratygraficzne

### 3. Archiwizacja

- Zapisuj pliki PDF w bezpiecznym magazynie danych
- Dołącz je do dokumentacji końcowej
- Załącz je do sprawozdania z wykopalisk

### 4. Druk

- Do archiwizacji używaj papieru bezkwasowego
- Drukuj w formacie A4
- Oprawiaj według sezonów

## Integracja z innymi funkcjami

### Rzędne z GIS

System automatycznie pobiera:
- Rzędne minimalne i maksymalne z geometrii
- Odniesienia do planów GIS

### Dokumentacja fotograficzna

Raporty mogą zawierać odniesienia do:
- Powiązanych fotografii
- Rysunków i pomiarów

### Periodyzacja

Raporty JS automatycznie zawierają:
- Datowanie rozszerzone z przypisanego okresu/fazy
- Odniesienia chronologiczne

## Odniesienia

### Pliki źródłowe
- `tabs/Pdf_export.py` - Interfejs eksportu
- `modules/utility/pyarchinit_exp_*_pdf.py` - Generatory PDF

### Zależności
- ReportLab (generowanie PDF)
- Czcionka Cambria

---

## Samouczek wideo

### Pełny eksport PDF
`[Placeholder: video_export_pdf.mp4]`

**Zawartość**:
- Wybór stanowiska i kart
- Proces eksportu
- Weryfikacja wyników
- Porządkowanie archiwum

**Przewidywany czas trwania**: 10–12 minut

---

*Ostatnia aktualizacja: styczeń 2026*
