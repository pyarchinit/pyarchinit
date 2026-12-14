# Samouczek 26: Pottery Tools

## Wprowadzenie

**Pottery Tools** to zaawansowany moduł do przetwarzania obrazów ceramiki. Udostępnia narzędzia do wyodrębniania obrazów z plików PDF, generowania układów tablic, przetwarzania rysunków za pomocą AI (PotteryInk) oraz inne funkcje wyspecjalizowane w dokumentacji ceramiki.

### Główne funkcje

- Wyodrębnianie obrazów z PDF
- Generowanie układów tablic ceramiki
- Przetwarzanie obrazów za pomocą AI
- Konwersja formatu rysunków
- Integracja z Kartą ceramiki (Pottery)

## Dostęp

### Z menu
**PyArchInit** → **Pottery Tools**

## Interfejs

### Panel główny

```
+--------------------------------------------------+
|              Pottery Tools                        |
+--------------------------------------------------+
| [Zakładka: Wyodrębnianie z PDF]                  |
| [Zakładka: Layout Generator]                     |
| [Zakładka: Image Processing]                     |
| [Zakładka: PotteryInk AI]                        |
+--------------------------------------------------+
| [Pasek postępu]                                  |
| [Komunikaty dziennika]                           |
+--------------------------------------------------+
```

## Zakładka Wyodrębnianie z PDF

### Funkcja

Automatycznie wyodrębnia obrazy z dokumentów PDF zawierających tablice ceramiki.

### Użycie

1. Wybierz źródłowy plik PDF.
2. Wskaż folder docelowy.
3. Kliknij **„Wyodrębnij”**.
4. Obrazy zostaną zapisane jako osobne pliki.

### Opcje

| Opcja | Opis |
|---------|-------------|
| DPI | Rozdzielczość wyodrębniania (150–600) |
| Format | PNG, JPG, TIFF |
| Strony | Wszystkie lub określony zakres |

## Zakładka Layout Generator

### Funkcja

Automatycznie generuje tablice ceramiki o ujednoliconym układzie.

### Typy układu

| Układ | Opis |
|--------|-------------|
| Siatka | Obrazy w regularnej siatce |
| Sekwencja | Obrazy w ponumerowanej kolejności |
| Porównanie | Układ do porównywania |
| Katalog | Format katalogowy z podpisami |

### Użycie

1. Wybierz obrazy do umieszczenia.
2. Wybierz typ układu.
3. Skonfiguruj parametry (wymiary, marginesy).
4. Wygeneruj tablicę.

### Parametry układu

| Parametr | Opis |
|-----------|-------------|
| Rozmiar strony | A4, A3, niestandardowy |
| Orientacja | Pionowa, pozioma |
| Marginesy | Odstęp od krawędzi |
| Odstępy | Odległość między obrazami |
| Podpisy | Tekst pod obrazami |

## Zakładka Image Processing

### Funkcja

Wsadowe przetwarzanie obrazów ceramiki.

### Dostępne operacje

| Operacja | Opis |
|------------|-------------|
| Zmień rozmiar | Skalowanie obrazów |
| Przytnij | Kadrowanie automatyczne/ręczne |
| Obróć | Obrót o zadany kąt |
| Konwertuj | Zmiana formatu |
| Optymalizuj | Kompresja jakości |

### Przetwarzanie wsadowe

1. Wybierz folder źródłowy.
2. Wybierz operacje do zastosowania.
3. Wskaż miejsce docelowe.
4. Uruchom przetwarzanie.

## Zakładka PotteryInk AI

### Funkcja

Wykorzystuje sztuczną inteligencję do:
- konwersji zdjęcia → rysunek techniczny,
- rozpoznawania form ceramicznych,
- podpowiedzi klasyfikacyjnych,
- automatycznych pomiarów.

### Wymagania

- Skonfigurowane środowisko wirtualne Python
- Pobrane modele AI (YOLO itp.)
- Zalecany procesor graficzny GPU (ale nie jest obowiązkowy)

### Modele AI

**Modele tuszowania (PotteryInk).** W zakładce **🏺 PotteryInk**, w grupie **Enhancement Settings**, lista rozwijana **Model:** zawiera modele PyPotteryInk 2.1.2; przycisk **Download** obok pobiera wybrany model z Hugging Face (`lrncrd/PyPotteryInk`) do folderu `~/pyarchinit_5/bin/models/` (jeśli plik już istnieje, pyta, czy pobrać go ponownie). Każdy model waży około 38 MB.

| Model (pozycja listy rozwijanej) | Plik | Zastosowanie |
|------------------------------|------|-----|
| 10k Model (General) | `model_10k.pkl` | Model ogólny do rysunków ceramiki |
| 6h-MCG Model (Bronze Age) | `6h-MCG.pkl` | Rysunki z epoki brązu |
| 6h-MC Model (Protohistoric) | `6h-MC.pkl` | Rysunki protohistoryczne i historyczne |
| 4h-PAINT Model (Historic/Painted) | `4h-PAINT.pkl` | Ceramika historyczna i malowana |
| 5h-PAPERGRID Model (Paper grid tables) | `5h_PAPERGRID.pkl` | Rysunki na papierze milimetrowym (tablice z siatką); nie obsługuje cieni |

**Detektor rysunków (YOLO).** Model `BasicModelv8_v01.pt` z PyPotteryLens, który rozpoznaje rysunki na stronach wyodrębnionych z plików PDF (opcja **Auto-detect pottery (ML)** i zakładka **2. Apply Model**), instaluje się przyciskiem **Download YOLO Model** w zakładce **PDF Extraction**: jeśli znajdzie lokalną kopię PyPotteryLens, kopiuje go z niej, w przeciwnym razie pobiera go z Hugging Face (`lrncrd/PyPotteryLens`, około 144 MB), a gdy pobieranie się nie powiedzie – awaryjnie z forka na GitHubie. Plik jest zapisywany w `~/pyarchinit_5/bin/`; nieudane pobieranie nie zostawia niekompletnych plików.

### Użycie

1. Wczytaj obraz ceramiki.
2. Wybierz rodzaj przetwarzania.
3. Poczekaj na przetworzenie przez AI.
4. Sprawdź i zapisz wynik.

### Rodzaje przetwarzania AI

| Rodzaj | Opis |
|------|-------------|
| Ink Conversion | Przekształca zdjęcie w rysunek techniczny |
| Shape Detection | Rozpoznaje kształt naczynia |
| Profile Extraction | Wyodrębnia profil ceramiki |
| Decoration Analysis | Analizuje zdobienia |

## Środowisko wirtualne

### Automatyczna konfiguracja

Przy pierwszym uruchomieniu Pottery Tools:
1. Tworzy środowisko wirtualne w `~/pyarchinit_5/bin/pottery_venv/`.
2. Instaluje potrzebne zależności.
3. Pobiera modele AI (jeśli są wymagane).

### Zależności

- PyTorch
- Ultralytics (YOLO)
- OpenCV
- Pillow

### Weryfikacja instalacji

Dziennik pokazuje stan:
```
✓ Virtual environment created
✓ Dependencies installed
✓ Models downloaded
✓ Pottery Tools initialized successfully!
```

## Integracja z bazą danych

### Powiązanie z Kartą ceramiki (Pottery)

Przetworzone obrazy mogą być:
- automatycznie powiązane z rekordami Pottery,
- zapisane z odpowiednimi metadanymi,
- uporządkowane według stanowiska/inwentarza.

## Dobre praktyki

### 1. Jakość obrazów wejściowych

- Minimalna rozdzielczość: 300 DPI
- Równomierne oświetlenie
- Neutralne tło (białe/szare)
- Widoczna skala metryczna

### 2. Przetwarzanie AI

- Zawsze sprawdzaj wyniki AI.
- W razie potrzeby poprawiaj je ręcznie.
- Zachowuj oryginały i wersje przetworzone.

### 3. Porządkowanie wyników

- Stosuj spójne nazewnictwo.
- Porządkuj według stanowiska/sezonu.
- Zachowuj identyfikowalność.

## Rozwiązywanie problemów

### Środowisko wirtualne nie zostało utworzone

**Przyczyny**:
- nie znaleziono Pythona,
- niewystarczające uprawnienia.

**Rozwiązania**:
- Sprawdź instalację Pythona.
- Sprawdź uprawnienia folderu.

### Powolne przetwarzanie AI

**Przyczyny**:
- brak dostępnego GPU,
- zbyt duże obrazy.

**Rozwiązania**:
- Zmniejsz rozmiar obrazów.
- Używaj CPU (wolniej, ale działa).

### Wyodrębnianie z PDF nie powiodło się

**Przyczyny**:
- chroniony plik PDF,
- nieobsługiwany format.

**Rozwiązania**:
- Sprawdź zabezpieczenia pliku PDF.
- Spróbuj w innym programie do PDF.

## Źródła

### Pliki źródłowe
- `tabs/Pottery_tools.py` – interfejs główny
- `modules/utility/pottery_utilities.py` – narzędzia przetwarzania
- `modules/utility/pottery_models.py` – rejestr modeli (PotteryInk i detektor YOLO)
- `gui/ui/Pottery_tools.ui` – układ interfejsu

### Foldery
- `~/pyarchinit_5/bin/pottery_venv/` – środowisko wirtualne
- `~/pyarchinit_5/bin/models/` – modele PotteryInk (`.pkl`)
- `~/pyarchinit_5/bin/BasicModelv8_v01.pt` – detektor YOLO

---

## Samouczek wideo

### Pottery Tools – pełny przegląd
`[Placeholder: video_pottery_tools.mp4]`

**Zawartość**:
- wyodrębnianie z PDF,
- generowanie układów,
- przetwarzanie AI,
- integracja z bazą danych.

**Przewidywany czas trwania**: 20–25 minut

---

*Ostatnia aktualizacja: październik 2026*
