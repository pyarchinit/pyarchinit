# Tutorial 15: Karta archeozoologiczna (Fauna)

## Wprowadzenie

**Karta archeozoologiczna/Fauna** (SCHEDA FR - Fauna Record) to moduł PyArchInit przeznaczony do analizy i dokumentowania szczątków fauny. Pozwala rejestrować szczegółowe dane archeozoologiczne do badań nad dawnymi gospodarkami utrzymania.

### Pojęcia podstawowe

**Archeozoologia:**
- Badanie szczątków zwierzęcych z kontekstów archeologicznych
- Analiza relacji człowiek–zwierzę w przeszłości
- Rekonstrukcja diety, hodowli, łowiectwa

**Rejestrowane dane:**
- Identyfikacja taksonomiczna (gatunek)
- Obecne elementy szkieletu
- MNI (minimalna liczba osobników; wł. NMI)
- Stan zachowania
- Ślady tafonomiczne
- Ślady rozbioru (ubojowe)

---

## Otwieranie karty

### Z menu
1. Menu **PyArchInit** na pasku menu QGIS
2. Wybierz **Karta fauny** (lub **Fauna form**)

### Z paska narzędzi
1. Znajdź pasek narzędzi PyArchInit
2. Kliknij ikonę **Fauna** (stylizowana kość)

---

## Przegląd interfejsu

Karta jest podzielona na zakładki tematyczne:

### Główne zakładki

| # | Zakładka | Zawartość |
|---|-----|-----------|
| 1 | Dane identyfikacyjne | Stanowisko, obszar, JS, kontekst |
| 2 | Dane archeozoologiczne | Gatunek, MNI, elementy szkieletu |
| 3 | Dane tafonomiczne | Zachowanie, fragmentacja, ślady |
| 4 | Dane kontekstowe | Kontekst depozycyjny, asocjacje |
| 5 | Statystyki | Wykresy i kwantyfikacje |

---

## Pasek narzędzi

Pasek narzędzi udostępnia standardowe funkcje:

| Ikona | Funkcja |
|-------|----------|
| First/Prev/Next/Last | Nawigacja między rekordami |
| New | Nowy rekord |
| Save | Zapisz |
| Delete | Usuń |
| Search | Wyszukiwanie |
| View All | Wyświetl rekordy bieżącego stanowiska |
| PDF | Eksport PDF |

---

## Zakładka Dane identyfikacyjne

### Wybór JS

**Pole**: `comboBox_us_select`

Wybiera JS, z której pochodzą szczątki. Pokazuje dostępne JS w formacie „Stanowisko - Obszar - JS”.

### Stanowisko

**Pole**: `comboBox_sito`
**Baza danych**: `sito`

Stanowisko archeologiczne.

### Obszar

**Pole**: `comboBox_area`
**Baza danych**: `area`

Obszar wykopalisk.

### Sondaż

**Pole**: `comboBox_saggio`
**Baza danych**: `saggio`

Sondaż/wykop, z którego pochodzą szczątki.

### JS

**Pole**: `comboBox_us`
**Baza danych**: `us`

Jednostka stratygraficzna.

### Datowanie JS

**Pole**: `lineEdit_datazione`
**Baza danych**: `datazione_us`

Ramy chronologiczne JS.

### Osoba odpowiedzialna

**Pole**: `comboBox_responsabile`
**Baza danych**: `responsabile_scheda`

Autor karty.

### Data wypełnienia

**Pole**: `dateEdit_data`
**Baza danych**: `data_compilazione`

Data wypełnienia karty.

---

## Zakładka Dane archeozoologiczne

### Kontekst

**Pole**: `comboBox_contesto`
**Baza danych**: `contesto`

Typ kontekstu depozycyjnego.

**Wartości:**
- Osada
- Zrzut/wysypisko
- Wypełnisko
- Poziom użytkowy
- Pochówek
- Rytualny

### Gatunek

**Pole**: `comboBox_specie`
**Baza danych**: `specie`

Identyfikacja taksonomiczna.

**Gatunki często spotykane w archeozoologii:**
| Gatunek | Nazwa naukowa |
|--------|------------------|
| Bydło | Bos taurus |
| Owca | Ovis aries |
| Koza | Capra hircus |
| Świnia | Sus domesticus |
| Koń | Equus caballus |
| Jeleń | Cervus elaphus |
| Dzik | Sus scrofa |
| Zając | Lepus europaeus |
| Pies | Canis familiaris |
| Kot | Felis catus |
| Drób | Gallus gallus |

### Minimalna liczba osobników (MNI)

**Pole**: `spinBox_nmi`
**Baza danych**: `numero_minimo_individui`

Szacunek minimalnej liczby reprezentowanych osobników.

### Elementy szkieletu

**Pole**: `tableWidget_parti`
**Baza danych**: `parti_scheletriche`

Tabela do rejestrowania obecnych części anatomicznych.

**Kolumny:**
| Kolumna | Opis |
|---------|-------------|
| Element | Kość/część anatomiczna |
| Strona | P/L/osiowa |
| Ilość | Liczba fragmentów |
| MNI | Wkład w MNI |

### Pomiary kości

**Pole**: `tableWidget_misure`
**Baza danych**: `misure_ossa`

Standardowe pomiary osteometryczne.

---

## Zakładka Dane tafonomiczne

### Stopień fragmentacji

**Pole**: `comboBox_frammentazione`
**Baza danych**: `stato_frammentazione`

Stopień rozdrobnienia szczątków.

**Wartości:**
- Całe
- Słabo rozdrobnione
- Rozdrobnione
- Silnie rozdrobnione

### Stan zachowania

**Pole**: `comboBox_conservazione`
**Baza danych**: `stato_conservazione`

Ogólny stan zachowania.

**Wartości:**
- Bardzo dobry
- Dobry
- Średni
- Zły
- Bardzo zły

### Ślady spalenia

**Pole**: `comboBox_combustione`
**Baza danych**: `tracce_combustione`

Obecność śladów działania ognia.

**Wartości:**
- Brak
- Okopcenie
- Zwęglenie
- Kalcynacja

### Ślady tafonomiczne

**Pole**: `comboBox_segni_tafo`
**Baza danych**: `segni_tafonomici_evidenti`

Ślady przekształceń podepozycyjnych.

**Typy:**
- Weathering (czynniki atmosferyczne)
- Root marks (korzenie)
- Gnawing (obgryzienia)
- Trampling (wydeptanie)

### Zmiany morfologiczne

**Pole**: `textEdit_alterazioni`
**Baza danych**: `alterazioni_morfologiche`

Szczegółowy opis zaobserwowanych zmian.

---

## Zakładka Dane kontekstowe

### Metoda pozyskania

**Pole**: `comboBox_metodologia`
**Baza danych**: `metodologia_recupero`

Metoda zbierania szczątków.

**Wartości:**
- Ręcznie (wzrokowo)
- Przesiewanie na sucho
- Flotacja
- Przesiewanie na mokro

### Szczątki w układzie anatomicznym

**Pole**: `checkBox_connessione`
**Baza danych**: `resti_connessione_anatomica`

Obecność części w układzie anatomicznym.

### Klasy zabytków w asocjacji

**Pole**: `textEdit_associazioni`
**Baza danych**: `classi_reperti_associazione`

Inne materiały towarzyszące szczątkom fauny.

### Obserwacje

**Pole**: `textEdit_osservazioni`
**Baza danych**: `osservazioni`

Uwagi ogólne.

### Interpretacja

**Pole**: `textEdit_interpretazione`
**Baza danych**: `interpretazione`

Interpretacja kontekstu faunistycznego.

---

## Zakładka Statystyki

Udostępnia narzędzia do:
- Wykresów rozkładu według gatunków
- Obliczania łącznego MNI
- Porównań między JS/fazami
- Eksportu danych statystycznych

---

## Procedura pracy

### Opisywanie szczątków fauny

1. **Otwarcie karty**
   - Z menu lub z paska narzędzi

2. **Nowy rekord**
   - Kliknij „Nowy rekord”

3. **Dane identyfikacyjne**
   ```
   Sito: Villa Romana
   Area: 1000
   US: 150
   Responsabile: G. Verdi
   Data: 20/07/2024
   ```

4. **Dane archeozoologiczne** (zakładka 2)
   ```
   Contesto: Scarico/Discarica
   Specie: Bos taurus
   NMI: 3

   Parti scheletriche:
   - Omero / Dx / 2 / 1
   - Tibia / Sx / 3 / 2
   - Metapodio / - / 5 / 1
   ```

5. **Dane tafonomiczne** (zakładka 3)
   ```
   Frammentazione: Frammentato
   Conservazione: Buono
   Combustione: Assenti
   Segni tafonomici: Root marks
   ```

6. **Interpretacja**
   ```
   Scarico di rifiuti alimentari.
   Presenza di tracce di macellazione
   su alcune ossa lunghe.
   ```

7. **Zapisywanie**
   - Kliknij „Zapisz”

---

## Dobre praktyki

### Identyfikacja

- Korzystaj z kolekcji porównawczych
- Podawaj stopień pewności identyfikacji
- Rejestruj także szczątki nieoznaczalne

### MNI

- Obliczaj osobno dla każdego gatunku
- Uwzględniaj stronę i wiek szczątków
- Dokumentuj metodę obliczeń

### Tafonomia

- Systematycznie oglądaj każdy okaz
- Dokumentuj ślady przed myciem
- Fotografuj istotne przypadki

### Kontekst

- Zawsze łącz szczątki z JS, z której pochodzą
- Rejestruj metodę pozyskania
- Odnotowuj istotne asocjacje

---

## Eksport do PDF

Karta pozwala wygenerować:
- Szczegółowe karty pojedyncze
- Wykazy według JS lub fazy
- Raporty statystyczne

---

## Rozwiązywanie problemów

### Problem: gatunek niedostępny

**Przyczyna**: niekompletna lista gatunków.

**Rozwiązanie**:
1. Sprawdź tezaurus fauny
2. Dodaj brakujące gatunki
3. Skontaktuj się z administratorem

### Problem: MNI nie zostało obliczone

**Przyczyna**: nie zarejestrowano elementów szkieletu.

**Rozwiązanie**:
1. Wypełnij tabelę elementów szkieletu
2. Podaj stronę i ilość
3. System obliczy wartość automatycznie

---

## Odniesienia

### Baza danych

- **Tabela**: `fauna_table`
- **Klasa mapper**: `FAUNA`
- **ID**: `id_fauna`

### Pliki źródłowe

- **Kontroler**: `tabs/Fauna.py`
- **Eksport PDF**: `modules/utility/pyarchinit_exp_Faunasheet_pdf.py`

---

## Samouczek wideo

### Opis archeozoologiczny
**Czas trwania**: 12–15 minut
- Identyfikacja taksonomiczna
- Rejestrowanie elementów szkieletu
- Analiza tafonomiczna

[Placeholder video: video_archeozoologia.mp4]

### Statystyki faunistyczne
**Czas trwania**: 8–10 minut
- Obliczanie MNI
- Wykresy rozkładu
- Eksport danych

[Placeholder video: video_fauna_statistiche.mp4]

---

*Ostatnia aktualizacja: styczeń 2026*
*PyArchInit - System zarządzania danymi archeologicznymi*
