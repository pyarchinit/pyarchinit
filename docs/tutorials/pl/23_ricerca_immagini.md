# Samouczek 23: Wyszukiwanie obrazów

## Wprowadzenie

Funkcja **Wyszukiwanie obrazów** pozwala szybko wyszukiwać obrazy w bazie danych PyArchInit, filtrując według stanowiska, typu obiektu i innych kryteriów. Jest to narzędzie uzupełniające Media Manager w zakresie wyszukiwania globalnego.

## Dostęp

### Z menu
**PyArchInit** → **Wyszukiwanie obrazów**

## Interfejs

### Panel wyszukiwania

```
+--------------------------------------------------+
|           Wyszukiwanie obrazów                    |
+--------------------------------------------------+
| Filtry:                                           |
|   Stanowisko: [ComboBox]                         |
|   Typ obiektu: [-- Wszystkie -- | JS | Ceramika |...]|
|   [ ] Tylko obrazy bez tagów                     |
+--------------------------------------------------+
| [Szukaj]  [Wyczyść]                              |
+--------------------------------------------------+
| Wyniki:                                           |
|  +------+  +------+  +------+                    |
|  | img  |  | img  |  | img  |                    |
|  | info |  | info |  | info |                    |
|  +------+  +------+  +------+                    |
+--------------------------------------------------+
| [Otwórz obraz] [Eksportuj] [Przejdź do rekordu]  |
+--------------------------------------------------+
```

### Dostępne filtry

| Filtr | Opis |
|--------|-------------|
| Stanowisko | Wybiera konkretne stanowisko lub wszystkie |
| Typ obiektu | JS, ceramika, materiały, grób, struktura, UT |
| Tylko bez tagów | Pokazuje tylko obrazy bez powiązań |

### Typy obiektów

| Typ | Opis |
|------|-------------|
| -- Wszystkie -- | Wszystkie obiekty |
| JS | Jednostki stratygraficzne |
| Ceramika | Ceramika |
| Materiały | Zabytki/inwentarz |
| Grób | Pochówki |
| Struktura | Struktury |
| UT | Jednostki topograficzne |

## Funkcje

### Wyszukiwanie podstawowe

1. Wybierz odpowiednie filtry
2. Kliknij **„Szukaj”**
3. Przejrzyj wyniki w siatce

### Działania na wynikach

| Przycisk | Funkcja |
|----------|----------|
| Otwórz obraz | Wyświetla obraz w oryginalnym rozmiarze |
| Eksportuj | Eksportuje zaznaczony obraz |
| Przejdź do rekordu | Otwiera kartę powiązanego obiektu |
| Otwórz Media Manager | Otwiera Media Manager z zaznaczonym obrazem |

### Menu kontekstowe (prawy przycisk myszy)

- **Otwórz obraz**
- **Eksportuj obraz...**
- **Przejdź do rekordu**

### Wyszukiwanie obrazów bez tagów

Pole wyboru **„Tylko obrazy bez tagów”**:
- Znajduje w bazie danych obrazy bez powiązań
- Przydatne do porządkowania i organizacji
- Pozwala zidentyfikować obrazy do skatalogowania

## Typowy przepływ pracy

### 1. Znajdowanie obrazów stanowiska

```
1. Wybierz stanowisko z listy rozwijanej (ComboBox)
2. Pozostaw "-- Wszystkie --" jako typ obiektu
3. Kliknij Szukaj
4. Przeglądaj wyniki
```

### 2. Znajdowanie obrazów konkretnych JS

```
1. Wybierz stanowisko
2. Wybierz "JS" jako typ obiektu
3. Kliknij Szukaj
4. Kliknij dwukrotnie, aby otworzyć obraz
```

### 3. Identyfikowanie nieskatalogowanych obrazów

```
1. Wybierz stanowisko (lub wszystkie)
2. Zaznacz "Tylko obrazy bez tagów"
3. Kliknij Szukaj
4. Dla każdego wyniku:
   - Otwórz obraz
   - Rozpoznaj zawartość
   - Połącz za pomocą Media Managera
```

## Eksport

### Eksport pojedynczego obrazu

1. Zaznacz obraz w wynikach
2. Kliknij **„Eksportuj”** lub użyj menu kontekstowego
3. Wybierz miejsce docelowe
4. Zapisz

### Eksport wielu obrazów

Aby wyeksportować wiele obrazów, użyj osobnej funkcji **Eksport obrazów** (Samouczek 24).

## Dobre praktyki

### 1. Wydajne wyszukiwanie

- Używaj konkretnych filtrów, aby uzyskać trafne wyniki
- Zacznij od szerokich filtrów, potem je zawężaj
- Okresowo korzystaj z wyszukiwania obrazów bez tagów

### 2. Organizacja

- Regularnie kataloguj obrazy bez tagów
- Sprawdzaj powiązania po imporcie
- Utrzymuj spójne nazewnictwo

## Rozwiązywanie problemów

### Brak wyników

**Przyczyny**:
- Zbyt restrykcyjne filtry
- Brak obrazów spełniających kryteria

**Rozwiązania**:
- Poszerz filtry
- Sprawdź, czy dane istnieją

### Nie można wyświetlić obrazu

**Przyczyny**:
- Nie znaleziono pliku
- Nieobsługiwany format

**Rozwiązania**:
- Sprawdź ścieżkę pliku
- Sprawdź format obrazu

## Źródła

### Pliki źródłowe
- `tabs/Image_search.py` - Interfejs wyszukiwania
- `gui/ui/pyarchinit_image_search_dialog.ui` - Układ interfejsu

### Baza danych
- `media_table` - Dane mediów
- `media_to_entity_table` - Powiązania

---

## Samouczek wideo

### Wyszukiwanie obrazów
`[Placeholder: video_ricerca_immagini.mp4]`

**Zawartość**:
- Korzystanie z filtrów
- Wyszukiwanie zaawansowane
- Eksport wyników

**Przewidywany czas trwania**: 8–10 minut

---

*Ostatnia aktualizacja: styczeń 2026*
