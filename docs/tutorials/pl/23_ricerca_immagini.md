# Samouczek 23: Wyszukiwanie obrazów

## Wprowadzenie

Funkcja **Wyszukiwanie obrazów** pozwala szybko wyszukiwać obrazy w bazie danych PyArchInit, filtrując według stanowiska, typu obiektu i innych kryteriów. Jest to narzędzie uzupełniające Media Manager w zakresie wyszukiwania globalnego.

## Dostęp

### Z menu
**PyArchInit** → **Wyszukiwanie obrazów**

## Interfejs

### Panel wyszukiwania

```
+--------------------------------------------------------------+
| Wyszukiwanie obrazów                                         |
+--------------------------------------------------------------+
| Filtry wyszukiwania                                          |
|   Szukaj tekstu: [..................]                        |
|   Typ obiektu: [-- Wszystkie -- | JS | Ceramika | ... | UT]  |
|   [ ] Tylko bez tagów   [x] Wyszukiwanie częściowe           |
|   Stanowisko: [....]  Obszar: [....]                         |
|   JS: [....]  Nr inwentarza: [....]                          |
|   [Szukaj]  [Wyczyść filtry]                                 |
+--------------------------------------------------------------+
| Wyniki: Znaleziono 3 obrazy                                  |
|  +------+  +------+  +------+                                |
|  | img  |  | img  |  | img  |                                |
|  +------+  +------+  +------+                                |
+--------------------------------------------------------------+
| Szczegóły zaznaczonego obrazu                                |
|   Nazwa pliku: ...                                           |
|   Powiązany obiekt: ...                                      |
|   Stanowisko: ...                                            |
|   Obszar/JS: ...                                             |
|   [Przejdź do rekordu] [Otwórz obraz]                        |
|   [Otwórz w Media Managerze] [Eksportuj obraz]               |
+--------------------------------------------------------------+
```

Okno używa języka QGIS: etykiety, typy obiektów i komunikaty są w ustawionym języku.

### Dostępne filtry

| Filtr | Opis |
|--------|-------------|
| Szukaj tekstu | Część nazwy pliku (przy „Tylko bez tagów” także opis) |
| Typ obiektu | Rodzaj karty, z którą powiązany jest obraz |
| Tylko bez tagów | Tylko obrazy niepowiązane z żadnym rekordem |
| Wyszukiwanie częściowe | Dopasowanie częściowe dla stanowiska, obszaru, JS i numeru inwentarza |
| Stanowisko | Stanowisko (dla UT: projekt) |
| Obszar | Obszar |
| JS | Numer JS |
| Nr inwentarza | Numer inwentarza (tylko dla zabytków) |

### Typy obiektów

| Typ | Opis |
|------|-------------|
| -- Wszystkie -- | Wszystkie obiekty |
| JS | Jednostki stratygraficzne |
| Ceramika | Karta Pottery (ceramika) |
| Zabytki | Inwentarz zabytków |
| Grób | Groby |
| Struktura | Struktury |
| UT | Jednostki topograficzne: filtr „Stanowisko” przeszukuje projekt UT |

## Funkcje

### Wyszukiwanie podstawowe

1. Wybierz potrzebne filtry
2. Kliknij **„Szukaj”**
3. Przeglądaj wyniki w siatce

### Działania na wynikach

| Przycisk | Funkcja |
|----------|----------|
| Przejdź do rekordu | Otwiera kartę powiązanego rekordu (przy „-- Wszystkie --” najpierw wybierz typ) |
| Otwórz obraz | Otwiera obraz (pomniejszoną kopię lub, gdy jej brak, oryginał) |
| Otwórz w Media Managerze | Otwiera Media Manager |
| Eksportuj obraz | Zapisuje kopię obrazu |

### Menu kontekstowe (prawy przycisk myszy)

- **Otwórz obraz**
- **Eksportuj obraz...**
- **Przejdź do rekordu**

### Wyszukiwanie obrazów bez tagów

Pole wyboru **„Tylko bez tagów”**:
- Znajduje w bazie danych obrazy bez powiązań
- Przydatne do porządkowania i organizacji
- Pozwala zidentyfikować obrazy do skatalogowania

## Typowy przepływ pracy

### 1. Znajdowanie obrazów stanowiska

```
1. Wybierz stanowisko z listy rozwijanej (ComboBox)
2. Pozostaw „-- Wszystkie --” jako typ obiektu
3. Kliknij Szukaj
4. Przeglądaj wyniki
```

### 2. Znajdowanie obrazów konkretnych JS

```
1. Wybierz stanowisko
2. Wybierz „JS” jako typ obiektu
3. Kliknij Szukaj
4. Kliknij dwukrotnie, aby otworzyć obraz
```

### 3. Identyfikowanie nieskatalogowanych obrazów

```
1. Wybierz stanowisko (lub wszystkie)
2. Zaznacz „Tylko bez tagów”
3. Kliknij Szukaj
4. Dla każdego wyniku:
   - Otwórz obraz
   - Rozpoznaj zawartość
   - Połącz za pomocą Media Managera
```

## Eksport

### Eksport pojedynczego obrazu

1. Zaznacz obraz w wynikach
2. Kliknij **„Eksportuj obraz”** lub użyj menu kontekstowego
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
