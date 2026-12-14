# Samouczek 22: Media Manager

## Wprowadzenie

**Media Manager** to centralne narzędzie PyArchInit do zarządzania zdjęciami i treściami multimedialnymi powiązanymi z rekordami archeologicznymi. Pozwala połączyć zdjęcia, rysunki, filmy i inne media z JS, zabytkami, grobami, strukturami i innymi obiektami.

### Główne funkcje

- Scentralizowane zarządzanie wszystkimi mediami
- Łączenie z obiektami archeologicznymi (JS, zabytki, ceramika, groby, struktury, UT)
- Wyświetlanie miniatur i obrazów w oryginalnym rozmiarze
- Tagowanie i kategoryzacja
- Wyszukiwanie zaawansowane
- Integracja z GPT do analizy obrazów

## Dostęp

### Z menu
**PyArchInit** → **Media Manager**

### Z paska narzędzi
Ikona **Media Manager** na pasku narzędzi PyArchInit

## Interfejs

### Panel główny

```
+----------------------------------------------------------+
|                    Media Manager                          |
+----------------------------------------------------------+
| Stanowisko: [ComboBox]  Obszar: [ComboBox]  JS: [ComboBox]|
+----------------------------------------------------------+
| [Siatka miniatur obrazów]                                 |
|  +------+  +------+  +------+  +------+                  |
|  | img1 |  | img2 |  | img3 |  | img4 |                  |
|  +------+  +------+  +------+  +------+                  |
|  +------+  +------+  +------+  +------+                  |
|  | img5 |  | img6 |  | img7 |  | img8 |                  |
|  +------+  +------+  +------+  +------+                  |
+----------------------------------------------------------+
| Tagi: [Lista powiązanych tagów]                           |
+----------------------------------------------------------+
| [Nawigacja] << < Rekord X z Y > >>                        |
+----------------------------------------------------------+
```

### Filtry wyszukiwania

| Pole | Opis |
|-------|-------------|
| Stanowisko | Filtruje według stanowiska archeologicznego |
| Obszar | Filtruje według obszaru wykopu |
| JS | Filtruje według jednostki stratygraficznej |
| Symbol struktury | Filtruje według symbolu struktury |
| Nr struktury | Filtruje według numeru struktury |

### Sterowanie miniaturami

| Element | Funkcja |
|-----------|----------|
| Suwak rozmiaru | Reguluje wielkość miniatur |
| Dwukrotne kliknięcie | Otwiera obraz w oryginalnym rozmiarze |
| Zaznaczanie wielokrotne | Ctrl+kliknięcie, aby zaznaczyć wiele obrazów |

## Zarządzanie mediami

### Dodawanie nowych obrazów

1. Otwórz Media Manager
2. Wybierz stanowisko docelowe
3. Kliknij **„Nowy rekord”** lub użyj menu kontekstowego
4. Wybierz obrazy do dodania
5. Uzupełnij metadane

### Łączenie mediów z obiektami

1. Zaznacz obraz w siatce
2. W panelu Tagi wybierz:
   - **Typ obiektu**: JS, zabytek, ceramika, grób, struktura, UT
   - **Identyfikator**: numer/kod obiektu
3. Kliknij **„Połącz”**

### Obsługiwane typy obiektów

| Typ | Tabela bazy danych | Opis |
|------|------------|-------------|
| US | us_table | Jednostki stratygraficzne |
| REPERTO | inventario_materiali_table | Zabytki/materiały |
| CERAMICA | pottery_table | Ceramika |
| TOMBA | tomba_table | Pochówki |
| STRUTTURA | struttura_table | Struktury |
| UT | ut_table | Jednostki topograficzne |

### Wyświetlanie obrazu oryginalnego

- **Dwukrotne kliknięcie** miniatury
- Otwiera się przeglądarka z funkcjami:
  - Powiększanie (kółko myszy)
  - Przesuwanie (przeciąganie)
  - Obracanie
  - Pomiar

## Funkcje zaawansowane

### Wyszukiwanie zaawansowane

Media Manager obsługuje wyszukiwanie według:
- Nazwy pliku
- Daty wprowadzenia
- Powiązanego obiektu
- Tagów/kategorii

### Integracja z GPT

Przycisk **„GPT Sketch”** służy do:
- Automatycznej analizy obrazu
- Generowania opisu
- Podpowiedzi klasyfikacyjnych

### Wczytywanie zdalne

Obsługa obrazów na serwerach zdalnych:
- Bezpośrednie adresy URL
- Serwery FTP
- Przestrzeń w chmurze

## Baza danych

### Używane tabele

| Tabela | Opis |
|---------|-------------|
| `media_table` | Metadane mediów |
| `media_thumb_table` | Miniatury |
| `media_to_entity_table` | Powiązania z obiektami |

### Klasy mapujące

- `MEDIA` - Główny obiekt mediów
- `MEDIA_THUMB` - Miniatura
- `MEDIATOENTITY` - Relacja media–obiekt

## Dobre praktyki

### 1. Organizacja plików

- Używaj opisowych nazw plików
- Porządkuj według stanowiska/obszaru/roku
- Przechowuj kopie zapasowe oryginałów

### 2. Metadane

- Zawsze uzupełniaj stanowisko i obszar
- Dodawaj znaczące opisy
- Używaj spójnych tagów

### 3. Jakość obrazów

- Zalecana minimalna rozdzielczość: 1920x1080
- Format: JPG dla zdjęć, PNG dla rysunków
- Umiarkowana kompresja

### 4. Powiązania

- Łącz każdy obraz z odpowiednimi obiektami
- Sprawdzaj powiązania po masowym imporcie
- Korzystaj z wyszukiwania niepowiązanych obrazów

## Rozwiązywanie problemów

### Miniatury się nie wyświetlają

**Przyczyny**:
- Błędna ścieżka obrazu
- Brakujący plik
- Problemy z uprawnieniami

**Rozwiązania**:
- Sprawdź ścieżkę w bazie danych
- Sprawdź, czy plik istnieje
- Sprawdź uprawnienia folderu

### Nie można powiązać obrazu

**Przyczyny**:
- Obiekt nie istnieje
- Błędny typ obiektu

**Rozwiązania**:
- Sprawdź, czy rekord istnieje
- Sprawdź wybrany typ obiektu

## Źródła

### Pliki źródłowe
- `tabs/Image_viewer.py` - Główny interfejs
- `modules/utility/pyarchinit_media_utility.py` - Narzędzia do mediów

### Baza danych
- `media_table` - Dane mediów
- `media_to_entity_table` - Powiązania

---

## Samouczek wideo

### Media Manager — pełny przegląd
`[Placeholder: video_media_manager.mp4]`

**Zawartość**:
- Dodawanie obrazów
- Łączenie z obiektami
- Wyszukiwanie i filtry
- Funkcje zaawansowane

**Przewidywany czas trwania**: 15–18 minut

---

*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby zgłębić ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_media_manager_animation.html)
