# Tutorial 09: Karta próbek

## Wprowadzenie

**Karta próbek** to moduł PyArchInit przeznaczony do zarządzania próbkami archeologicznymi. Pozwala rejestrować i śledzić wszystkie rodzaje próbek pobranych w trakcie wykopalisk: ziemię, węgle drzewne, nasiona, kości, zaprawy, metale i inne materiały przeznaczone do analiz specjalistycznych.

### Rodzaje próbek

Próbki archeologiczne obejmują:
- **Osady**: do analiz sedymentologicznych i granulometrycznych
- **Węgle drzewne**: do datowania radiometrycznego (C14)
- **Nasiona/Pyłki**: do analiz archeobotanicznych
- **Kości**: do analiz archeozoologicznych, izotopowych, DNA
- **Zaprawy/Tynki**: do analiz archeometrycznych
- **Metale/Żużle**: do analiz metalurgicznych
- **Ceramika**: do analiz masy ceramicznej i pochodzenia

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta próbek** (lub **Samples form**)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Próbki**

---

## Przegląd interfejsu

Karta ma uproszczony układ, pozwalający szybko zarządzać próbkami.

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | DB Info | Stan rekordu, sortowanie, licznik |
| 3 | Pola identyfikacyjne | Stanowisko, nr próbki, typ |
| 4 | Pola opisowe | Opis, uwagi |
| 5 | Pola przechowywania | Skrzynia, miejsce |

---

## Pasek narzędzi DBMS

### Przyciski nawigacji

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| First rec | Przejdź do pierwszego rekordu |
| Prev rec | Przejdź do poprzedniego rekordu |
| Next rec | Przejdź do następnego rekordu |
| Last rec | Przejdź do ostatniego rekordu |

### Przyciski CRUD

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| New record | Utwórz nowy rekord próbki |
| Save | Zapisz zmiany |
| Delete | Usuń bieżący rekord |

### Przyciski wyszukiwania

| Ikona | Funkcja | Opis |
|-------|----------|-------------|
| New search | Rozpocznij nowe wyszukiwanie |
| Search!!! | Wykonaj wyszukiwanie |
| Order by | Sortuj wyniki |
| View all | Wyświetl rekordy bieżącego stanowiska |

---

## Pola karty

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Wybiera stanowisko archeologiczne, do którego należy próbka.

### Numer próbki

**Pole**: `lineEdit_nr_campione`
**Baza danych**: `nr_campione`

Kolejny numer identyfikacyjny próbki.

### Typ próbki

**Pole**: `comboBox_tipo_campione`
**Baza danych**: `tipo_campione`

Klasyfikacja typologiczna próbki. Wartości pochodzą z tezaurusa.

**Najczęstsze typy:**
| Typ | Opis |
|------|-------------|
| Osad | Próbka ziemi |
| Węgiel drzewny | Do datowania C14 |
| Nasiona | Szczątki karpologiczne |
| Kości | Szczątki fauny |
| Zaprawa | Spoiwa budowlane |
| Ceramika | Do analiz masy ceramicznej |
| Metal | Do analiz metalurgicznych |
| Pyłek | Do analiz palinologicznych |

### Opis

**Pole**: `textEdit_descrizione`
**Baza danych**: `descrizione`

Szczegółowy opis próbki.

**Zalecana zawartość:**
- Cechy fizyczne próbki
- Pobrana ilość
- Sposób pobrania
- Powód pobrania próbki
- Planowane analizy

### Obszar

**Pole**: `comboBox_area`
**Baza danych**: `area`

Obszar wykopalisk, z którego pochodzi próbka.

### JS

**Pole**: `comboBox_us`
**Baza danych**: `us`

Jednostka stratygraficzna, z której pochodzi próbka.

### Numer inwentarzowy zabytku

**Pole**: `lineEdit_nr_inv_mat`
**Baza danych**: `numero_inventario_materiale`

Jeśli próbka jest powiązana z zainwentaryzowanym zabytkiem, podaj jego numer inwentarzowy.

### Numer skrzyni

**Pole**: `lineEdit_nr_cassa`
**Baza danych**: `nr_cassa`

Skrzynia lub pojemnik, w którym przechowywana jest próbka.

### Miejsce przechowywania

**Pole**: `comboBox_luogo_conservazione`
**Baza danych**: `luogo_conservazione`

Gdzie przechowywana jest próbka.

**Przykłady:**
- Laboratorium wykopaliskowe
- Magazyn muzeum
- Zewnętrzne laboratorium analityczne
- Uniwersytet

---

## Procedura pracy

### Tworzenie nowej próbki

1. **Otwarcie karty**
   - Z menu lub z paska narzędzi

2. **Nowy rekord**
   - Kliknij „Nowy rekord”

3. **Dane identyfikacyjne**
   ```
   Sito: Villa Romana di Settefinestre
   Nr. Campione: C-2024-001
   Tipo campione: Carbone
   ```

4. **Pochodzenie**
   ```
   Area: 1000
   US: 150
   ```

5. **Opis**
   ```
   Campione di carbone prelevato dalla
   superficie di concotto US 150.
   Quantita: 50 gr circa.
   Prelevato per datazione C14.
   ```

6. **Przechowywanie**
   ```
   Nr. Cassa: Camp-1
   Luogo: Laboratorio scavo
   ```

7. **Zapisywanie**
   - Kliknij „Zapisz”

### Wyszukiwanie próbek

1. Kliknij „Nowe wyszukiwanie”
2. Wypełnij kryteria:
   - Stanowisko
   - Typ próbki
   - JS
3. Kliknij „Szukaj”
4. Przeglądaj wyniki

---

## Eksport do PDF

Karta obsługuje eksport do PDF dla:
- Wykazu próbek
- Pojedynczych kart szczegółowych

---

## Dobre praktyki

### Nazewnictwo

- Używaj unikalnych i czytelnych kodów
- Zalecany format: `STANOWISKO-ROK-NUMER`
- Przykład: `VRS-2024-C001`

### Pobieranie

- Zawsze dokumentuj współrzędne miejsca pobrania
- Fotografuj miejsce pobrania
- Zapisuj głębokość i kontekst

### Przechowywanie

- Używaj pojemników odpowiednich do typu próbki
- Wyraźnie etykietuj każdą próbkę
- Zapewnij odpowiednie warunki

### Dokumentacja

- Zawsze łącz próbkę z JS, z której pochodzi
- Podawaj planowane analizy
- Rejestruj wysyłkę do laboratoriów zewnętrznych

---

## Rozwiązywanie problemów

### Problem: typ próbki niedostępny

**Przyczyna**: tezaurus nie jest skonfigurowany.

**Rozwiązanie**:
1. Otwórz Kartę tezaurusa
2. Dodaj brakujący typ dla `campioni_table`
3. Zapisz i ponownie otwórz Kartę próbek

### Problem: JS nie jest wyświetlana

**Przyczyna**: JS nie została zarejestrowana dla wybranego stanowiska.

**Rozwiązanie**:
1. Sprawdź, czy JS istnieje w Karcie JS
2. Sprawdź, czy należy do tego samego stanowiska

---

## Odniesienia

### Baza danych

- **Tabela**: `campioni_table`
- **Klasa mapper**: `CAMPIONI`
- **ID**: `id_campione`

### Pliki źródłowe

- **UI**: `gui/ui/Campioni.ui`
- **Kontroler**: `tabs/Campioni.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Campsheet_pdf.py`

---

## Samouczek wideo

### Zarządzanie próbkami
**Czas trwania**: 5–6 minut
- Tworzenie nowej próbki
- Wypełnianie pól
- Wyszukiwanie i eksport

[Placeholder video: video_campioni.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
