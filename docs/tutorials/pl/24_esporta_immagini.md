# Samouczek 24: Eksport obrazów

## Wprowadzenie

Funkcja **Eksport obrazów** pozwala masowo eksportować obrazy powiązane z rekordami archeologicznymi, automatycznie porządkując je w folderach według okresu, fazy i typu obiektu.

## Dostęp

### Z menu
**PyArchInit** → **Eksport obrazów**

## Interfejs

### Panel eksportu

```
+--------------------------------------------------+
|           Eksport obrazów                         |
+--------------------------------------------------+
| Stanowisko: [ComboBox wyboru stanowiska]         |
| Rok: [ComboBox roku wykopalisk]                  |
+--------------------------------------------------+
| Typ eksportu:                                     |
|   [o] Wszystkie obrazy                           |
|   [ ] Tylko JS                                   |
|   [ ] Tylko zabytki                              |
|   [ ] Tylko ceramika                             |
+--------------------------------------------------+
| [Otwórz folder]           [Eksportuj]            |
+--------------------------------------------------+
```

### Opcje eksportu

| Opcja | Opis |
|---------|-------------|
| Wszystkie obrazy | Eksportuje cały materiał fotograficzny |
| Tylko JS | Eksportuje tylko obrazy powiązane z JS |
| Tylko zabytki | Eksportuje tylko obrazy zabytków |
| Tylko ceramika | Eksportuje tylko obrazy ceramiki |

## Struktura wyników

### Organizacja folderów

Eksport tworzy strukturę hierarchiczną:

```
pyarchinit_image_export/
└── [Nome Sito] - Tutte le immagini/
    ├── Periodo - 1/
    │   ├── Fase - 1/
    │   │   ├── US_001/
    │   │   │   ├── foto_001.jpg
    │   │   │   └── foto_002.jpg
    │   │   └── US_002/
    │   │       └── foto_003.jpg
    │   └── Fase - 2/
    │       └── US_003/
    │           └── foto_004.jpg
    └── Periodo - 2/
        └── ...
```

### Konwencja nazewnictwa

Pliki zachowują oryginalną nazwę i są porządkowane według:
1. **Okresu** - początkowy okres chronologiczny
2. **Fazy** - początkowa faza chronologiczna
3. **Obiektu** - JS, zabytek itd.

## Proces eksportu

### Krok 1: Wybór parametrów

1. Wybierz **stanowisko** z listy rozwijanej
2. Wybierz **rok** (opcjonalnie)
3. Wybierz **typ eksportu**

### Krok 2: Wykonanie

1. Kliknij **„Eksportuj”**
2. Poczekaj na zakończenie
3. Komunikat potwierdzający

### Krok 3: Weryfikacja

1. Kliknij **„Otwórz folder”**
2. Sprawdź utworzoną strukturę
3. Sprawdź kompletność

## Folder wynikowy

### Standardowa ścieżka

```
~/pyarchinit/pyarchinit_image_export/
```

### Zawartość

- Foldery uporządkowane według stanowisk
- Podfoldery według okresu/fazy
- Obrazy oryginalne (bez zmiany rozmiaru)

## Filtr według roku

Lista rozwijana **Rok** pozwala:
- Eksportować tylko obrazy z konkretnego sezonu
- Porządkować eksport według roku wykopalisk
- Zmniejszyć rozmiar eksportu

## Dobre praktyki

### 1. Przed eksportem

- Sprawdź powiązania obraz–obiekt
- Sprawdź periodyzację JS
- Upewnij się, że masz wystarczająco miejsca na dysku

### 2. W trakcie eksportu

- Nie przerywaj procesu
- Poczekaj na komunikat o zakończeniu

### 3. Po eksporcie

- Sprawdź strukturę folderów
- Sprawdź kompletność obrazów
- W razie potrzeby utwórz kopię zapasową

## Typowe zastosowania

### Przygotowanie sprawozdania

```
1. Wybierz stanowisko
2. Wyeksportuj wszystkie obrazy
3. Wykorzystaj strukturę do rozdziałów sprawozdania
```

### Przekazanie do urzędu ochrony zabytków (Soprintendenza)

```
1. Wybierz stanowisko i rok
2. Wyeksportuj według wymaganej kategorii
3. Uporządkuj zgodnie ze standardami ministerialnymi
```

### Kopia zapasowa sezonu

```
1. Na koniec sezonu wyeksportuj wszystko
2. Zarchiwizuj na zewnętrznym nośniku
3. Sprawdź integralność
```

## Rozwiązywanie problemów

### Niekompletny eksport

**Przyczyny**:
- Niepowiązane obrazy
- Błędne ścieżki plików

**Rozwiązania**:
- Sprawdź powiązania w Media Managerze
- Sprawdź, czy pliki źródłowe istnieją

### Nieprawidłowa struktura

**Przyczyny**:
- Brak periodyzacji
- JS bez okresu/fazy

**Rozwiązania**:
- Uzupełnij periodyzację JS
- Przypisz okres/fazę wszystkim JS

## Źródła

### Pliki źródłowe
- `tabs/Images_directory_export.py` - Interfejs eksportu
- `gui/ui/Images_directory_export.ui` - Układ interfejsu

### Foldery
- `~/pyarchinit/pyarchinit_image_export/` - Wyniki eksportu

---

## Samouczek wideo

### Eksport obrazów
`[Placeholder: video_export_immagini.mp4]`

**Zawartość**:
- Konfiguracja eksportu
- Struktura wyników
- Organizacja archiwum

**Przewidywany czas trwania**: 10–12 minut

---

*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_image_export_animation.html)
