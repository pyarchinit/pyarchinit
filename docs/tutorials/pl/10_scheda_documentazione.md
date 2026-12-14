# Tutorial 10: Karta dokumentacji

## Wprowadzenie

**Karta dokumentacji** to moduł PyArchInit służący do zarządzania dokumentacją rysunkową wykopalisk: planami, przekrojami, widokami (elewacjami), pomiarami i wszelkimi innymi opracowaniami graficznymi powstałymi w trakcie prac archeologicznych.

### Rodzaje dokumentacji

- **Plany**: plany warstw, faz, plany ogólne
- **Przekroje**: przekroje stratygraficzne
- **Widoki (elewacje)**: lica murów, ściany wykopu
- **Pomiary**: pomiary topograficzne, fotogrametryczne
- **Ortofotografie**: opracowania z drona/fotogrametrii
- **Rysunki zabytków**: ceramika, metale itd.

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta dokumentacji** (lub **Documentation form**)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Dokumentacja**

---

## Przegląd interfejsu

### Główne obszary

| # | Obszar | Opis |
|---|------|-------------|
| 1 | Pasek narzędzi DBMS | Nawigacja, wyszukiwanie, zapisywanie |
| 2 | DB Info | Stan rekordu, sortowanie, licznik |
| 3 | Pola identyfikacyjne | Stanowisko, nazwa, data |
| 4 | Pola typologiczne | Typ, źródło, skala |
| 5 | Pola opisowe | Rysownik, uwagi |

---

## Pasek narzędzi DBMS

### Przyciski standardowe

| Funkcja | Opis |
|----------|-------------|
| First/Prev/Next/Last rec | Nawigacja między rekordami |
| New record | Utwórz nowy rekord |
| Save | Zapisz zmiany |
| Delete | Usuń rekord |
| New search / Search | Funkcje wyszukiwania |
| Order by | Sortuj wyniki |
| View all | Wyświetl rekordy bieżącego stanowiska |

---

## Pola karty

### Stanowisko

**Pole**: `comboBox_sito_doc`
**Baza danych**: `sito`

Stanowisko archeologiczne, którego dotyczy dokument.

### Nazwa dokumentacji

**Pole**: `lineEdit_nome_doc`
**Baza danych**: `nome_doc`

Nazwa identyfikująca dokument.

**Konwencje nazewnictwa:**
- `P` = Plan (np. P001)
- `S` = Przekrój (np. S001)
- `PR` = Widok/elewacja (np. PR001)
- `R` = Pomiar (np. R001)

### Data

**Pole**: `dateEdit_data`
**Baza danych**: `data`

Data wykonania rysunku/pomiaru.

### Typ dokumentacji

**Pole**: `comboBox_tipo_doc`
**Baza danych**: `tipo_documentazione`

Typ dokumentu.

**Typowe wartości:**
| Typ | Opis |
|------|-------------|
| Plan warstwy | Pojedyncza JS |
| Plan fazy | Kilka współczesnych JS |
| Plan ogólny | Widok całości |
| Przekrój stratygraficzny | Profil pionowy |
| Widok (elewacja) | Lico muru |
| Pomiar topograficzny | Plan sytuacyjny |
| Ortofotografia | Z fotogrametrii |
| Rysunek zabytku | Ceramika, metal itd. |

### Źródło

**Pole**: `comboBox_sorgente`
**Baza danych**: `sorgente`

Źródło/metoda wykonania.

**Wartości:**
- Pomiar bezpośredni
- Fotogrametria
- Skaner laserowy
- GPS/tachimetr
- Digitalizacja CAD
- Ortofotografia z drona

### Skala

**Pole**: `comboBox_scala`
**Baza danych**: `scala`

Skala przedstawienia.

**Najczęstsze skale:**
| Skala | Typowe zastosowanie |
|-------|-----------|
| 1:1 | Rysunki zabytków |
| 1:5 | Detale |
| 1:10 | Przekroje, detale |
| 1:20 | Plany warstw |
| 1:50 | Plany ogólne |
| 1:100 | Plany sytuacyjne |
| 1:200+ | Mapy topograficzne |

### Rysownik

**Pole**: `comboBox_disegnatore`
**Baza danych**: `disegnatore`

Autor rysunku/pomiaru.

### Uwagi

**Pole**: `textEdit_note`
**Baza danych**: `note`

Dodatkowe uwagi dotyczące dokumentu.

---

## Procedura pracy

### Rejestrowanie nowej dokumentacji

1. **Otwarcie karty**
   - Z menu lub z paska narzędzi

2. **Nowy rekord**
   - Kliknij „Nowy rekord”

3. **Dane identyfikacyjne**
   ```
   Sito: Villa Romana di Settefinestre
   Nome: P025
   Data: 15/06/2024
   ```

4. **Klasyfikacja**
   ```
   Tipo: Pianta di strato
   Sorgente: Rilievo diretto
   Scala: 1:20
   ```

5. **Autor i uwagi**
   ```
   Disegnatore: M. Rossi
   Note: Pianta US 150. Evidenzia
   limiti del battuto pavimentale.
   ```

6. **Zapisywanie**
   - Kliknij „Zapisz”

### Wyszukiwanie dokumentacji

1. Kliknij „Nowe wyszukiwanie”
2. Wypełnij kryteria:
   - Stanowisko
   - Typ dokumentacji
   - Skala
   - Rysownik
3. Kliknij „Szukaj”
4. Przeglądaj wyniki

---

## Eksport do PDF

Karta obsługuje eksport do PDF dla:
- Wykazu dokumentacji
- Kart szczegółowych

---

## Dobre praktyki

### Nazewnictwo

- Używaj spójnych kodów w całym projekcie
- Numeruj kolejno w obrębie każdego typu
- Dokumentuj przyjęte konwencje

### Organizacja

- Zawsze łącz dokument ze stanowiskiem, którego dotyczy
- Podawaj rzeczywistą skalę
- Zapisuj datę i autora

### Archiwizacja

- Łącz pliki cyfrowe przez zarządzanie mediami
- Przechowuj kopie zapasowe
- Używaj formatów standardowych (PDF, TIFF)

---

## Rozwiązywanie problemów

### Problem: typ dokumentacji niedostępny

**Przyczyna**: tezaurus nie jest skonfigurowany.

**Rozwiązanie**:
1. Otwórz Kartę tezaurusa
2. Dodaj brakujące typy dla `documentazione_table`

### Problem: plik nie jest wyświetlany

**Przyczyna**: nieprawidłowa ścieżka lub brakujący plik.

**Rozwiązanie**:
1. Sprawdź, czy plik istnieje
2. Sprawdź ścieżkę w konfiguracji mediów

---

## Odniesienia

### Baza danych

- **Tabela**: `documentazione_table`
- **Klasa mapper**: `DOCUMENTAZIONE`
- **ID**: `id_documentazione`

### Pliki źródłowe

- **UI**: `gui/ui/Documentazione.ui`
- **Kontroler**: `tabs/Documentazione.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Documentazionesheet_pdf.py`

---

## Samouczek wideo

### Zarządzanie dokumentacją rysunkową
**Czas trwania**: 6–8 minut
- Rejestrowanie nowej dokumentacji
- Klasyfikacja i metadane
- Wyszukiwanie i przeglądanie

[Placeholder video: video_documentazione.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
