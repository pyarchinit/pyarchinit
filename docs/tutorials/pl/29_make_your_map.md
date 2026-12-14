# Samouczek 29: Make Your Map

## Wprowadzenie

**Make Your Map** to funkcja PyArchInit do tworzenia profesjonalnych map i układów wydruku bezpośrednio z bieżącego widoku QGIS. Korzysta z gotowych szablonów układu, aby tworzyć ujednolicone opracowania kartograficzne.

### Funkcje

- Szybkie tworzenie map z bieżącego widoku
- Gotowe szablony dla różnych formatów
- Dostosowywanie nagłówków i legend
- Eksport do PDF, PNG, SVG

## Dostęp

### Z paska narzędzi
Ikona **„Make your Map”** (drukarka) na pasku narzędzi PyArchInit

### Z menu
**PyArchInit** → **Make your Map**

## Podstawowe użycie

### Szybkie tworzenie

1. Ustaw w QGIS potrzebny widok mapy.
2. Ustaw właściwe powiększenie i zasięg.
3. Kliknij **„Make your Map”**.
4. Wybierz odpowiedni szablon.
5. Wpisz tytuł i informacje.
6. Wygeneruj mapę.

## Dostępne szablony

### Formaty standardowe

| Szablon | Format | Orientacja | Zastosowanie |
|----------|---------|--------------|----------|
| A4 Portrait | A4 | Pionowa | Standardowa dokumentacja |
| A4 Landscape | A4 | Pozioma | Rozległe widoki |
| A3 Portrait | A3 | Pionowa | Szczegółowe plansze |
| A3 Landscape | A3 | Pozioma | Plany sytuacyjne |

### Elementy szablonu

Każdy szablon zawiera:
- **Obszar mapy** – widok główny
- **Nagłówek** – tytuł i informacje o projekcie
- **Skala** – graficzna podziałka liniowa
- **Północ** – strzałka północy
- **Legenda** – symbole warstw
- **Metryczka** – informacje techniczne

## Dostosowywanie

### Informacje do wpisania

| Pole | Opis |
|-------|-------------|
| Tytuł | Nazwa mapy |
| Podtytuł | Dodatkowy opis |
| Stanowisko | Nazwa stanowiska archeologicznego |
| Obszar | Numer obszaru |
| Data | Data utworzenia |
| Autor | Imię i nazwisko autora |
| Skala | Skala odwzorowania |

### Styl mapy

Przed wygenerowaniem:
1. Skonfiguruj style warstw w QGIS.
2. Włącz lub wyłącz potrzebne warstwy.
3. Ustaw etykiety.
4. Sprawdź legendę.

## Eksport

### Dostępne formaty

| Format | Zastosowanie | Jakość |
|---------|----------|---------|
| PDF | Druk, archiwum | Wektorowa |
| PNG | Internet, prezentacje | Rastrowa |
| SVG | Edycja, publikacja | Wektorowa |
| JPG | Internet, podgląd | Rastrowa skompresowana |

### Rozdzielczość

| DPI | Zastosowanie |
|-----|----------|
| 96 | Ekran/podgląd |
| 150 | Publikacja w internecie |
| 300 | Druk standardowy |
| 600 | Druk wysokiej jakości |

## Integracja z Time Managerem

### Tworzenie sekwencji

W połączeniu z Time Managerem:
1. Skonfiguruj Time Manager.
2. Dla każdego poziomu stratygraficznego:
   - ustaw poziom,
   - wygeneruj mapę,
   - zapisz ją z kolejnym numerem w nazwie.

### Wynik w postaci animacji

Seria map do:
- prezentacji,
- filmów poklatkowych (time-lapse),
- dokumentacji kolejnych etapów.

## Typowy przebieg pracy

### 1. Przygotowanie

```
1. Wczytaj potrzebne warstwy
2. Skonfiguruj odpowiednie style
3. Ustaw układ odniesienia
4. Określ zasięg mapy
```

### 2. Konfiguracja widoku

```
1. Przybliż obszar zainteresowania
2. Włącz/wyłącz warstwy
3. Sprawdź etykiety
4. Skontroluj legendę
```

### 3. Generowanie

```
1. Kliknij Make your Map
2. Wybierz szablon
3. Uzupełnij informacje
4. Wybierz format eksportu
5. Zapisz
```

## Dobre praktyki

### 1. Przed generowaniem

- Sprawdź kompletność danych.
- Sprawdź style warstw.
- Ustaw odpowiednią skalę.

### 2. Szablony

- Używaj spójnych szablonów w całym projekcie.
- Dostosuj nagłówki do swojej instytucji.
- Przestrzegaj standardów kartograficznych.

### 3. Wynik

- Do druku zapisuj w wysokiej rozdzielczości.
- Przechowuj kopię PDF w archiwum.
- Nadawaj opisowe nazwy.

## Dostosowywanie szablonów

### Edycja szablonu

Szablony QGIS można modyfikować:
1. Otwórz Menedżer układów w QGIS.
2. Zmodyfikuj istniejący szablon.
3. Zapisz go jako nowy szablon.
4. Będzie dostępny w Make your Map.

### Tworzenie szablonu

1. Utwórz nowy układ w QGIS.
2. Dodaj potrzebne elementy.
3. Skonfiguruj zmienne dla pól dynamicznych.
4. Zapisz w folderze szablonów (templates).

## Rozwiązywanie problemów

### Pusta mapa

**Przyczyny**:
- brak aktywnych warstw,
- błędny zasięg.

**Rozwiązania**:
- Włącz widoczne warstwy.
- Przybliż obszar zawierający dane.

### Niepełna legenda

**Przyczyna**: warstwy nie są poprawnie skonfigurowane.

**Rozwiązanie**: sprawdź właściwości warstw w QGIS.

### Eksport nie powiódł się

**Przyczyny**:
- brak uprawnień zapisu w ścieżce,
- nieobsługiwany format.

**Rozwiązania**:
- Sprawdź uprawnienia folderu.
- Wybierz inny format.

## Źródła

### Pliki źródłowe
- `pyarchinitPlugin.py` – funkcja runPrint
- Szablony w folderze `resources/templates/`

### QGIS
- Menedżer układów (Layout Manager)
- Print Composer

---

## Samouczek wideo

### Make Your Map
`[Placeholder: video_make_map.mp4]`

**Zawartość**:
- przygotowanie widoku,
- korzystanie z szablonów,
- dostosowywanie,
- eksport do różnych formatów.

**Przewidywany czas trwania**: 10–12 minut

---

*Ostatnia aktualizacja: styczeń 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby lepiej zrozumieć ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_create_map_animation.html)
