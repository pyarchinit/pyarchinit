# Samouczek 11: Macierz Harrisa

## Wprowadzenie

**Macierz Harrisa** (diagram stratygraficzny) to podstawowe narzędzie archeologii do graficznego przedstawiania relacji stratygraficznych między poszczególnymi jednostkami stratygraficznymi (JS). PyArchInit automatycznie generuje macierz Harrisa na podstawie relacji stratygraficznych wpisanych w kartach JS.

### Czym jest macierz Harrisa?

Macierz Harrisa to diagram, który przedstawia:
- **Sekwencję czasową** JS (od najmłodszej na górze do najstarszej na dole)
- **Relacje fizyczne** między JS (przykrywa/przykryty przez, przecina/przecięty przez, wiąże się z)
- **Periodyzację** wykopalisk (grupowanie według okresów i faz)

### Rodzaje przedstawianych relacji

| Relacja | Znaczenie | Przedstawienie |
|-----------|-------------|------------------|
| Przykrywa/Covered by | Fizyczna nadległość | Linia ciągła w dół |
| Przecina/Cuts | Działanie negatywowe (interfejs) | Linia przerywana |
| Wiąże się z/Same as | Współczesność | Pozioma linia dwukierunkowa |
| Wypełnia/Fills | Wypełnienie wkopu | Linia ciągła |
| Opiera się o/Abuts | Oparcie konstrukcyjne | Linia ciągła |

## Dostęp do funkcji

### Z menu głównego
1. **PyArchInit** na pasku menu
2. Wybierz **Macierz Harrisa**

### Z karty JS
1. Otwórz kartę JS
2. Zakładka **Map**
3. Przycisk **„Eksportuj macierz”** lub **„View Matrix”**

### Wymagania wstępne
- Prawidłowo podłączona baza danych
- JS z wypełnionymi relacjami stratygraficznymi
- Zdefiniowana periodyzacja (opcjonalnie, ale zalecane)
- Graphviz zainstalowany w systemie

## Konfiguracja macierzy

### Okno ustawień (Setting_Matrix)

Przed wygenerowaniem pojawia się okno konfiguracji:

#### Zakładka Ogólne

| Pole | Opis | Zalecana wartość |
|-------|-------------|-------------------|
| DPI | Rozdzielczość obrazu | 150-300 |
| Pokaż okresy | Grupuje JS według okresu/fazy | Tak |
| Pokaż legendę | Dołącza legendę do wykresu | Tak |
| PDF poster | Generuje też wielostronicowy PDF-plakat do drukowania macierzy szerszych niż jeden arkusz: arkusze zachodzą na siebie o 2 cm, a każdy arkusz ma etykietę „arkusz n/N - wiersz r/R, kolumna c/C - A0 skala 1:x”. Dla bardzo dużych macierzy (gdy DPI pliku JPG trzeba obniżyć) plakat jest tworzony zawsze, nawet jeśli pole nie jest zaznaczone | Tak (do druku) |
| Format | Format arkuszy plakatu: A0, A1, A2, A3 | A0 |
| Skala | Skala plakatu: „Dopasuj do wysokości” (jeden rząd arkuszy, wysokość macierzy wypełnia arkusz), „Dopasuj do strony” (jeden arkusz z całą macierzą), 1:1, 1:2, 1:3 (stała skala, więcej arkuszy). Rysunek nigdy nie jest powiększany; orientacja (pionowa/pozioma) jest wybierana automatycznie tak, by zużyć jak najmniej arkuszy | Dopasuj do wysokości |

Elementy **PDF poster**, **Format** i **Skala** znajdują się w drugim wierszu okna.

#### Zakładka Węzły „Ante/Post” (relacje zwykłe)

| Parametr | Opis | Opcje |
|-----------|-------------|---------|
| Kształt węzła | Kształt geometryczny | box, ellipse, diamond |
| Kolor wypełnienia | Kolor wnętrza | white, lightblue, itp. |
| Styl | Wygląd obramowania | solid, dashed |
| Grubość linii | Szerokość obramowania | 0.5 - 2.0 |
| Typ strzałki | Grot strzałki | normal, diamond, none |
| Rozmiar strzałki | Wielkość grotu | 0.5 - 1.5 |

#### Zakładka Węzły „Negative” (wkopy)

| Parametr | Opis | Opcje |
|-----------|-------------|---------|
| Kształt węzła | Kształt geometryczny | box, ellipse, diamond |
| Kolor wypełnienia | Kolor wyróżniający | gray, lightcoral |
| Styl linii | Wygląd połączenia | dashed (przerywana) |

#### Zakładka Węzły „Contemporaneo” (współczesne)

| Parametr | Opis | Opcje |
|-----------|-------------|---------|
| Kształt węzła | Kształt geometryczny | box, ellipse |
| Kolor wypełnienia | Kolor wyróżniający | lightyellow, white |
| Styl linii | Wygląd połączenia | solid |
| Strzałka | Rodzaj połączenia | none (dwukierunkowe) |

#### Zakładka Połączenia specjalne („>”, „>>”)

Dla specjalnych relacji stratygraficznych lub połączeń dokumentacyjnych:

| Parametr | Opis |
|-----------|-------------|
| Kształt | box, ellipse |
| Kolor | lightgreen, itp. |
| Styl | solid, dashed |

## Rodzaje eksportu

### 1. Eksport macierzy standardowej

Generuje podstawową macierz z:
- Wszystkimi relacjami stratygraficznymi
- Grupowaniem według okresu/fazy
- Układem pionowym (TB - Top to Bottom)

**Wynik**: `pyarchinit_Matrix_folder/Harris_matrix.jpg`

### 2. Eksport macierzy 2ED (rozszerzonej)

Wersja rozszerzona z:
- Dodatkowymi informacjami w węzłach (JS + definicja + datowanie)
- Połączeniami specjalnymi (>, >>)
- Eksportem także do formatu GraphML

**Wynik**: `pyarchinit_Matrix_folder/Harris_matrix2ED.jpg`

### 3. View Matrix (szybki podgląd)

Do szybkiego podglądu bez opcji konfiguracji:
- Używa ustawień domyślnych
- Szybsze generowanie
- Idealne do szybkich kontroli

### 4. Pokaż macierz (Extended Matrix w QGIS)

Z menu **pyArchInit → Extended Matrix → Pokaż macierz…** macierz stanowiska jest rysowana w panelu zadokowanym po prawej stronie okna QGIS, bez użycia Graphviz:
- poziomy pas dla każdego okresu/fazy, najmłodszy na górze
- każda jednostka z symboliką Extended Matrix (prostokąt dla JS, niebieski równoległobok dla USVs, zielony sześciokąt dla USVn, oliwkowy ośmiokąt dla SF, czarny romb dla ciągłości)
- kółko myszy do powiększania, dwukrotne kliknięcie, aby zobaczyć całość, kliknięcie jednostki, aby przeczytać jej kartę
- pod kartą **podglądy mediów** powiązanych z tą JS
- **Przybliż do geometrii**: pokazuje na mapie plan jednostki, jeśli jest narysowany we wczytanej warstwie
- strzałka, która **pnie się w górę** przez pasy, jest rysowana na **czerwono**: tam stratygrafia przeczy chronologii (to, co przykrywa, należy do starszej epoki niż to, co jest przykryte)
- **Zapisz SVG…** / **Zapisz PNG…**, aby wyeksportować rysunek

Nie potrzebujesz EMStudio, węzła StratiGraph ani internetu. Szczegóły w Samouczku 01, w punkcie „Pokaż macierz w QGIS”.

## Proces generowania

### Krok 1: Zbieranie danych

System automatycznie zbiera:
```
Dla każdej JS w wybranym stanowisku/obszarze:
  - Numer JS
  - Typ jednostki (US/USM)
  - Relacje stratygraficzne
  - Okres i faza początkowa
  - Definicja interpretacyjna
```

### Krok 2: Budowa grafu

Tworzenie relacji:
```
Sekwencja (Ante/Post):
  US1 -> US2 (US1 przykrywa US2)

Negatyw (wkopy):
  US3 -> US4 (US3 przecina US4)

Współczesne:
  US5 <-> US6 (US5 wiąże się z US6)
```

### Krok 3: Grupowanie według okresów

Grupowanie hierarchiczne:
```
Stanowisko
  └── Obszar
      └── Okres 1 : Faza 1 : "Okres rzymski"
          ├── US101
          ├── US102
          └── US103
      └── Okres 1 : Faza 2 : "Późny antyk"
          ├── US201
          └── US202
```

### Krok 4: Redukcja przechodnia (tred)

Polecenie `tred` z Graphviz usuwa nadmiarowe relacje:
- Jeśli US1 -> US2 i US2 -> US3, usuwa US1 -> US3
- Upraszcza diagram
- Zachowuje tylko relacje bezpośrednie

### Krok 5: Renderowanie końcowe

Generowanie obrazu w wielu formatach:
- DOT (źródło Graphviz)
- JPG (obraz skompresowany)
- PNG (obraz bezstratny)

## Interpretacja macierzy

### Odczyt w pionie

```
     [JS najmłodsze]
           ↓
        US 001
           ↓
        US 002
           ↓
        US 003
           ↓
     [JS najstarsze]
```

### Odczyt klastrów

Kolorowe ramki przedstawiają okresy/fazy:
- **Jasnoniebieski**: klaster okresu
- **Żółty**: klaster fazy
- **Szary**: tło stanowiska

### Rodzaje połączeń

```
─────────→  Linia ciągła = Przykrywa/Wypełnia/Opiera się o
- - - - →  Linia przerywana = Przecina
←────────→  Dwukierunkowa = Współczesne/Równy
```

### Kolory węzłów

| Kolor | Typowe znaczenie |
|--------|-------------------|
| Biały | Zwykła JS nawarstwienia |
| Szary | JS negatywowa (wkop) |
| Żółty | JS współczesne |
| Niebieski | JS z relacjami specjalnymi |

## Rozwiązywanie problemów

### Błąd: „Loop Detected”

**Przyczyna**: W relacjach występują cykle (A przykrywa B, B przykrywa A)

**Rozwiązanie**:
1. Otwórz kartę JS
2. Sprawdź relacje wskazanych JS
3. Popraw relacje cykliczne
4. Wygeneruj macierz ponownie

### Błąd: „tred command not found”

**Przyczyna**: Graphviz nie jest zainstalowany

**Rozwiązanie**:
- **Windows**: zainstaluj Graphviz ze strony graphviz.org
- **macOS**: `brew install graphviz`
- **Linux**: `sudo apt install graphviz`

### Macierz nie została wygenerowana

**Możliwe przyczyny**:
1. Nie wpisano żadnych relacji stratygraficznych
2. JS bez przypisanego okresu/fazy
3. Problemy z uprawnieniami w folderze wyjściowym

**Sprawdzenie**:
1. Sprawdź, czy JS mają relacje
2. Sprawdź periodyzację
3. Sprawdź uprawnienia folderu `pyarchinit_Matrix_folder`

### Macierz zbyt duża

**Problem**: Obraz nieczytelny przy wielu JS

**Rozwiązania**:
1. Zmniejsz DPI (100-150)
2. Filtruj według konkretnego obszaru
3. Używaj View Matrix dla pojedynczych obszarów
4. Eksportuj do formatu wektorowego (DOT) i otwórz w yEd

### Macierze o dużych rozmiarach

Przy bardzo dużych macierzach (np. 1300 JS i około 2000 relacji) eksport z połączeniami ortogonalnymi mógł trwać ponad 25 minut i dawać pusty plik JPG (0 bajtów). Od tego wydania **Eksportuj macierz** i **View Matrix** dostosowują się automatycznie:

| Sytuacja | Co się dzieje |
|------------|--------------|
| Ponad **600** relacji | Połączenia automatycznie zmieniają się z ortogonalnych (`ortho`) na proste linie łamane z ciaśniejszymi odstępami: ta sama macierz jest układana w około sekundę. Poniżej progu styl ortogonalny pozostaje bez zmian |
| Obraz przekracza limit renderera bitmap (32 767 px na bok) | DPI plików JPG/PNG jest automatycznie obniżane (wartość ustawiona w Setting_Matrix jest maksimum), a obok obrazu, w `pyarchinit_Matrix_folder`, zapisywane są kopie wektorowe `.svg` i `.pdf` (`Harris_matrix_tred.dot.svg/.pdf`; dla View Matrix `Harris_matrix_viewtred.dot.svg/.pdf`) |
| Ostrzeżenie „Bardzo duża macierz: obraz JPG został wygenerowany w N dpi … użyj plików .svg / .pdf” | Otwórz plik `.svg` lub `.pdf` (przeglądarka, Inkscape, czytnik PDF), aby uzyskać czytelną wersję, którą można powiększać bez utraty jakości |

Pliki `.dot` są tworzone tak jak wcześniej.

**Eksport z periodyzacją** (pole wyboru okresów w Setting_Matrix):

- Eksport nie przerywa się już błędem `Errore durante il rendering del file DOT: 'NoneType' object has no attribute 'write'`, który pojawiał się, gdy Graphviz zgłaszał ostrzeżenie, a QGIS nie miał otwartej konsoli Pythona (typowe w Windows). Ostrzeżenia Graphviz są teraz zapisywane w konsoli Pythona / w dzienniku QGIS zamiast blokować eksport.
- W dużych bazach danych eksport z okresami jest dużo szybszy (ta sama baza z 1311 JS skróciła czas z około 25–45 s i pliku DOT 51 MB do około 3 s), a każda faza dostaje własny niewidoczny klaster, więc Graphviz po cichu nie pomija żadnej fazy.
- Dla bardzo szerokich macierzy z okresami plik JPG może teraz w razie potrzeby powstać nawet poniżej 12 dpi (dla porównania: macierz z 1311 JS z okresami wychodzi w 49 dpi): to tylko podgląd ogólny; czytelną wersję dają kopie `.svg` / `.pdf` zapisane obok.

**Kopie wektorowe i drukowanie plakatu**:

- Kopie `.pdf` / `.svg` mieszczą się teraz zawsze w 200 calach (14 400 pt) na bok — limicie, powyżej którego Acrobat i Podgląd pokazują tylko część strony: cała macierz jest więc widoczna i można ją powiększać (wektorowo, bez utraty jakości). Dla bazy z 1311 JS z okresami PDF ma wymiary 14 400 × 2 591 pt.
- Do druku użyj PDF-plakatu (pole **PDF poster** w Setting_Matrix): dla tej samej bazy A0 z „Dopasuj do wysokości” daje 5 poziomych arkuszy A0 w skali 1:3,4 (tekst ≈ 4 pt: czytelny na ploterze; użyj A0 „1:2” lub „1:1”, aby uzyskać większy tekst i więcej arkuszy). Pojedynczy arkusz A0 („Dopasuj do strony”) to tylko podgląd ogólny.

### JS niepogrupowane według okresów

**Przyczyna**: Brak periodyzacji lub nie jest ona włączona

**Rozwiązanie**:
1. Wypełnij kartę periodyzacji
2. Przypisz JS okres/fazę początkową
3. Włącz „Pokaż okresy” w ustawieniach

### Ostrzeżenie „Periodyzacja: chronologia początkowa większa od końcowej”

**Kiedy się pojawia**: przy eksporcie z włączoną opcją **Print Periodizzazione**, jeśli w co najmniej jednym okresie/fazie Chronologia początkowa jest większa od Chronologii końcowej (np. `Periodo 6 Fase 1: 1650 → 1450`). Eksport i tak jest kontynuowany.

**Przyczyna**: prawie zawsze daty p.n.e. wpisane bez znaku minus (konwencja pyArchInit: p.n.e. = lata ujemne). Okres jest porządkowany jak daty n.e.: epoka brązu ląduje nad fazami rzymskimi, a etykiety klastrów pokazują „1650 n.e.” zamiast „1650 p.n.e.”.

**Rozwiązanie**:
1. Otwórz kartę periodyzacji i popraw okresy wymienione w ostrzeżeniu, wpisując lata p.n.e. jako liczby ujemne (np. `-1650` → `-1450`)
2. Wygeneruj macierz ponownie

### Błąd „list index out of range” przy eksporcie macierzy

**Kiedy się pojawiał**: po naciśnięciu **Eksportuj macierz** (eksport standardowy lub 2ED) w bazie danych, w której relacje są zapisane w **formacie krótkim** — `[tipo, US]` zamiast `[tipo, US, area, sito]`. W przykładowej bazie danych dostarczanej z wtyczką wszystkie wpisy są w formacie krótkim, więc macierz w ogóle się nie generowała.

**Przyczyna**: eksporter zawsze odczytywał trzecie i czwarte pole każdej relacji, których w formacie krótkim nie ma.

**Rozwiązanie**: naprawione od tej wersji. Teraz odczytywane są oba formaty, a ucięty lub nieczytelny wpis jest pomijany, zamiast przerywać cały eksport. Nie musisz poprawiać danych: wystarczy zaktualizować wtyczkę i wygenerować macierz ponownie.

## Wyniki i wygenerowane pliki

### Folder wyjściowy

```
~/pyarchinit/pyarchinit_Matrix_folder/
├── Harris_matrix.dot           # Źródło Graphviz
├── Harris_matrix_tred.dot      # Po redukcji przechodniej
├── Harris_matrix_tred.dot.jpg  # Końcowy obraz JPG
├── Harris_matrix_tred.dot.png  # Końcowy obraz PNG
├── Harris_matrix_tred.dot.svg  # Wektorowy (tylko duże macierze)
├── Harris_matrix_tred.dot.pdf  # Wektorowy (tylko duże macierze)
├── Harris_matrix_poster_A0.pdf # Wielostronicowy PDF-plakat do druku
├── Harris_matrix2ED.dot        # Wersja rozszerzona
├── Harris_matrix2ED_graphml.dot # Do eksportu GraphML
└── matrix_error.txt            # Dziennik błędów
```

### Zastosowanie plików

| Plik | Zastosowanie |
|------|----------|
| *.jpg/*.png | Wstawianie do sprawozdań |
| *.dot | Edycja w edytorze Graphviz |
| _graphml.dot | Import do yEd w celu zaawansowanej edycji |
| *.svg/*.pdf | Wersja wektorowa do powiększania (duże macierze) |
| _poster_A0.pdf | Wielostronicowy PDF-plakat do druku; nazwa odpowiada wybranemu formatowi (np. `_poster_A3.pdf`), dla eksportu macierzy 2ED prefiksem jest `Harris_matrix2ED` |

## Dobre praktyki

### 1. Przed generowaniem

- Sprawdź kompletność relacji stratygraficznych
- Upewnij się, że nie ma cykli
- Przypisz okres/fazę wszystkim JS
- Wypełnij definicję interpretacyjną

### 2. Podczas wypełniania kart JS

- Wpisuj poprawne relacje dwukierunkowe
- Używaj spójnej terminologii
- Sprawdzaj poprawność obszaru w relacjach

### 3. Optymalizacja wyniku

- Do druku: DPI 300
- Na ekran: DPI 150
- Przy złożonych wykopaliskach: dziel na obszary

### 4. Kontrola jakości

- Porównuj macierz z dokumentacją wykopaliskową
- Sprawdzaj logikę sekwencji
- Kontroluj grupowanie według okresów

## Pełny przepływ pracy

### 1. Przygotowanie danych

```
1. Uzupełnij karty JS o wszystkie relacje
2. Wypełnij kartę periodyzacji
3. Przypisz okres/fazę do JS
4. Sprawdź spójność danych
```

### 2. Generowanie macierzy

```
1. Menu PyArchInit → Macierz Harrisa
2. Skonfiguruj ustawienia (DPI, kolory)
3. Włącz klastry dla okresów
4. Wygeneruj macierz
```

### 3. Sprawdzenie i poprawki

```
1. Sprawdź wygenerowaną macierz
2. Znajdź ewentualne błędy
3. Popraw relacje w kartach JS
4. W razie potrzeby wygeneruj ponownie
```

### 4. Wykorzystanie końcowe

```
1. Wstaw do sprawozdania z wykopalisk
2. Wyeksportuj do publikacji
3. Zarchiwizuj razem z dokumentacją
```

## Integracja z innymi narzędziami

### Eksport do yEd

Plik `_graphml.dot` można otworzyć w yEd, aby:
- Ręcznie edytować układ
- Dodawać adnotacje
- Eksportować do innych formatów

### Eksport do s3egraph

PyArchInit obsługuje eksport do systemu s3egraph:
- Zgodny format
- Zachowuje relacje stratygraficzne
- Obsługa wizualizacji 3D

## Odniesienia

### Pliki źródłowe
- `tabs/Interactive_matrix.py` - Interfejs interaktywny
- `modules/utility/pyarchinit_matrix_exp.py` - Klasy HarrisMatrix i ViewHarrisMatrix

### Baza danych
- `us_table` - Dane JS i relacje
- `periodizzazione_table` - Okresy i fazy

### Zależności
- Graphviz (dot, tred)
- Biblioteka Pythona graphviz

---

## Samouczki wideo

### Macierz Harrisa - pełne generowanie
`[Placeholder: video_matrix_harris.mp4]`

**Zawartość**:
- Konfiguracja ustawień
- Generowanie macierzy
- Interpretacja wyników
- Rozwiązywanie częstych problemów

**Przewidywany czas trwania**: 15-20 minut

### Macierz Harrisa - zaawansowana edycja w yEd
`[Placeholder: video_matrix_yed.mp4]`

**Zawartość**:
- Eksport do yEd
- Zmiana układu
- Dodawanie adnotacji
- Ponowny eksport

**Przewidywany czas trwania**: 10-12 minut

---

*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj interaktywną animację, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/harris_matrix_animation.html)
