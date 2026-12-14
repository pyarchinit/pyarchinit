# Samouczek 30: AI Query Database (Text2SQL)

## Wprowadzenie

**AI Query Database** to zaawansowana funkcja PyArchInit, która pozwala odpytywać archeologiczną bazę danych w **języku naturalnym**. Dzięki sztucznej inteligencji system automatycznie zamienia pytania na zapytania SQL.

### Jak to działa

1. Wpisujesz pytanie po włosku/angielsku.
2. AI analizuje prośbę.
3. Generuje odpowiadające jej zapytanie SQL.
4. Wykonuje zapytanie na bazie danych.
5. Zwraca wyniki.

### Przykładowe pytania

- *„Znajdź wszystkie zabytki ceramiczne ze stanowiska Villa Romana”*
- *„Pokaż JS z okresu rzymskiego w obszarze 1000”*
- *„Ile osobników znaleziono w grobach?”*
- *„Wypisz struktury datowane na średniowiecze”*

## Dostęp

### Z Karty JS/Zabytków
Osobna zakładka **„AI Query”** lub **„Text2SQL”**

### Z menu
**PyArchInit** → **AI Query Database**

## Interfejs

### Panel zapytań

```
+--------------------------------------------------+
|         Generowanie SQL za pomocą AI              |
+--------------------------------------------------+
| Tryb generowania:                                 |
|   (o) OpenAI GPT-4 (API już skonfigurowane)      |
|   ( ) Ollama (model lokalny)                     |
|   ( ) Darmowe API (jeśli dostępne)               |
+--------------------------------------------------+
| Model Ollama: [llama3.2 v] [Sprawdź Ollamę]      |
+--------------------------------------------------+
| Wejście:                                          |
|   Typ bazy danych: [sqlite | postgresql]         |
|                                                  |
|   Opisz zapytanie:                               |
|   +--------------------------------------------+ |
|   | Znajdź wszystkie zabytki ceramiczne ze     | |
|   | stanowiska Villa Romana datowane na I–II w.| |
|   +--------------------------------------------+ |
+--------------------------------------------------+
| [Generuj SQL]  [Wyczyść]                         |
+--------------------------------------------------+
| Wygenerowane zapytanie SQL:                       |
|   +--------------------------------------------+ |
|   | SELECT * FROM inventario_materiali_table   | |
|   | WHERE sito = 'Villa Romana'                | |
|   | AND tipo_reperto LIKE '%ceramic%'          | |
|   +--------------------------------------------+ |
| [Wyjaśnij zapytanie] [Kopiuj zapytanie] [Użyj zapytania] |
+--------------------------------------------------+
| Wyjaśnienie:                                      |
|   Zapytanie wybiera wszystkie pola z...          |
+--------------------------------------------------+
```

## Tryby generowania

### 1. OpenAI GPT-4

- **Wymagania**: skonfigurowany klucz API OpenAI
- **Jakość**: doskonała
- **Koszt**: według zużycia (API)
- **Szybkość**: szybko

### 2. Ollama (lokalnie)

- **Wymagania**: zainstalowana i uruchomiona Ollama
- **Jakość**: dobra–bardzo dobra (zależy od modelu)
- **Koszt**: bezpłatnie
- **Szybkość**: zależy od sprzętu

### 3. Darmowe API

- **Wymagania**: połączenie z internetem
- **Jakość**: zmienna
- **Koszt**: bezpłatnie
- **Ograniczenia**: możliwe limity liczby zapytań (rate limiting)

## PCSS i język odpowiedzi

### PCSS – LLM as a service (StratiGraph)

W polu wyboru „Dostawca AI” wybierz **PCSS – LLM as a service (Cloud)**, czyli usługę poznańskiego centrum obliczeniowego dla StratiGraph, i wpisz klucz w polu „Klucz API”. Klucz OpenAI nie jest potrzebny. „Odśwież modele” pokazuje tylko modele czatu udostępniane dla twojego klucza. Do przeszukiwania danych przez asystenta AI Query pyArchInit sam używa modelu embeddingów tej usługi (Qwen3-Embedding-0.6B).

14 grudnia 2026 r. zadaliśmy te same pytania wszystkim modelom usługi:
- **AI Query (RAG) i Text2SQL**: gpt-oss_120b, gemma-4-26B-A4B-it i MiMo-V2.6-Flash-MOPD odpowiadają poprawnie w kilka sekund. Modele, które „rozumują” (GLM-5.3, Qwen3.5, Qwen3.8), są znacznie wolniejsze.
- **Zdjęcia i tekst na obrazach (OCR)**: okna obrazów wymieniają modele, które usługa deklaruje jako zdolne do odczytu obrazów. Qwen3-VL-235B-A22B-Instruct-FP8, gemma-4-26B-A4B-it i Qwen4-35B-A3B dobrze opisały zdjęcie i przepisały cały plan; Nanonets-OCR-s nadaje się tylko do tekstu.

### Język odpowiedzi

AI odpowiada w języku, w którym piszesz pytanie, niezależnie od języka QGIS: pyArchInit go rozpoznaje i przekazuje modelowi. Dotyczy to także polskiego, który od wersji 5.25.0 jest jedenastym językiem interfejsu. Gdy nie ma napisanego pytania, na przykład w wyjaśnieniu zapytania, używany jest język QGIS.

### Raport

W „Generatorze raportów” Karty JS język wybierasz z listy rozwijanej. Teraz są tam także kataloński, rumuński i polski, a tytuły sekcji są w wybranym języku. Raport korzysta tylko z kart stanowiska otwartego w Karcie JS, a zakres „Od/Do” porównuje numery JS jako liczby.

## Konfiguracja

### OpenAI

1. Uzyskaj klucz API w [OpenAI](https://platform.openai.com/).
2. Skonfiguruj go w **PyArchInit** → **Konfiguracja** → **Klucze API**.
3. Wybierz tryb „OpenAI GPT-4”.

### Ollama

1. Zainstaluj Ollamę ze strony [ollama.ai](https://ollama.ai/).
2. Uruchom Ollamę: `ollama serve`
3. Pobierz model: `ollama pull llama3.2`
4. Wybierz „Ollama” i sprawdź połączenie.

### Zalecane modele Ollama

| Model | Rozmiar | Jakość SQL |
|---------|------------|-------------|
| llama3.2 | 2GB | Dobra |
| mistral | 4GB | Bardzo dobra |
| codellama | 7GB | Doskonała do SQL |
| qwen2.5-coder | 4GB | Bardzo dobra do kodu |

## Użycie

### 1. Napisz pytanie

W polu wejściowym opisz, czego szukasz:
- używaj języka naturalnego,
- bądź możliwie konkretny,
- wymieniaj tabele/pola, jeśli je znasz.

### 2. Wygeneruj SQL

1. Kliknij **„Generuj SQL”**.
2. Poczekaj na przetworzenie.
3. Obejrzyj wygenerowane zapytanie.

### 3. Sprawdź zapytanie

- Przeczytaj wygenerowane zapytanie SQL.
- Kliknij **„Wyjaśnij zapytanie”**, aby je zrozumieć.
- Sprawdź jego poprawność logiczną.

### 4. Wykonaj zapytanie

- **„Kopiuj zapytanie”**: kopiuje do schowka.
- **„Użyj zapytania”**: wykonuje je bezpośrednio w systemie.

## Schemat bazy danych

### Główne tabele

System zna schemat PyArchInit:

| Tabela | Opis |
|---------|-------------|
| site_table | Stanowiska archeologiczne |
| us_table | Jednostki stratygraficzne |
| inventario_materiali_table | Zabytki |
| pottery_table | Ceramika |
| tomba_table | Groby |
| individui_table | Osobniki |
| struttura_table | Struktury |
| periodizzazione_table | Periodyzacja |
| campioni_table | Próbki |
| documentazione_table | Dokumentacja |

### Wspólne pola

AI zna główne pola:
- `sito` – nazwa stanowiska
- `area` – numer obszaru
- `us` – numer JS
- `periodo_iniziale` / `fase_iniziale`
- `datazione_estesa`
- `descrizione` / `interpretazione`

## Przykładowe zapytania

### Wyszukiwanie zabytków

**Pytanie**: *„Znajdź wszystkie zabytki z brązu ze stanowiska Roma Antica”*

```sql
SELECT * FROM inventario_materiali_table
WHERE sito = 'Roma Antica'
AND (tipo_reperto LIKE '%bronzo%' OR definizione LIKE '%bronzo%')
```

### Liczenie JS

**Pytanie**: *„Ile JS przypada na każdy okres na stanowisku Villa Adriana?”*

```sql
SELECT periodo_iniziale, COUNT(*) as num_us
FROM us_table
WHERE sito = 'Villa Adriana'
GROUP BY periodo_iniziale
```

### Wyszukiwanie przestrzenne

**Pytanie**: *„Pokaż JS z obszaru 1000 o rzędnych poniżej 10 metrów”*

```sql
SELECT * FROM us_table
WHERE area = '1000'
AND quota_min_usm < 10
```

## Dobre praktyki

### 1. Skuteczne pytania

- Bądź konkretny: nazwy stanowisk, numery, daty.
- Wskaż, czego chcesz: listy, liczby, szczegółów.
- Wymień potrzebne filtry.

### 2. Weryfikacja wyników

- Zawsze sprawdzaj wygenerowane zapytanie.
- Używaj „Wyjaśnij zapytanie”, jeśli coś jest niejasne.
- Przed złożonymi zapytaniami testuj na podzbiorze danych.

### 3. Iteracja

- Jeśli wynik jest niepoprawny, przeformułuj pytanie.
- Dodaj szczegóły, jeśli zapytanie jest zbyt szerokie.
- Uprość, jeśli zapytanie jest zbyt złożone.

## Rozwiązywanie problemów

### Zapytanie nie zostało wygenerowane

**Przyczyny**:
- API nie jest skonfigurowane,
- brak połączenia,
- pytanie jest niezrozumiałe.

**Rozwiązania**:
- Sprawdź konfigurację API.
- Sprawdź połączenie.
- Przeformułuj pytanie.

### Błędne wyniki

**Przyczyny**:
- niejednoznaczne pytanie,
- pole/tabela nie istnieje.

**Rozwiązania**:
- Bądź bardziej konkretny.
- Sprawdź nazwy tabel/pól.

### Ollama nie odpowiada

**Przyczyny**:
- Ollama nie jest uruchomiona,
- model nie został pobrany.

**Rozwiązania**:
- Uruchom `ollama serve`.
- Pobierz wymagany model.

### Błąd importu langchain (QGIS 4.x / Windows)

**Objaw**:
- `Error importing AI libraries: No module named 'langchain.text_splitter'`
  przy uruchamianiu zapytania AI (RAG)
- `cannot import name 'Tool' from 'langchain.agents'` podczas generowania
  raportu

**Przyczyna**: w **QGIS 4.x / Python ≥ 3.10** wtyczka instaluje linię
**langchain 1.x**, która usunęła stare ścieżki importu używane przez
funkcje AI (RAG i raport). W QGIS 3.x (Python 3.9, langchain 0.3.x)
problem nie występuje.

**Rozwiązania**:
- Zaktualizuj wtyczkę do wersji **5.13.5-alpha** lub nowszej (importy wskazują teraz
  kanoniczne ścieżki `langchain_core` / `langchain_text_splitters`, z
  awaryjnym powrotem do starych ścieżek).
- Zainstaluj ponownie zależności (ponowne uruchomienie wtyczki albo
  `python scripts/modules_installer.py`): w Pythonie ≥ 3.10 instalator pobiera
  także **`langchain-classic`**, niezbędny dla `RetrievalQA` i pamięci
  konwersacji raportu.

## Źródła

### Pliki źródłowe
- `modules/utility/textTosql.py` – klasa MakeSQL
- `modules/utility/database_schema.py` – schemat bazy danych

### Zewnętrzne API
- [OpenAI API](https://platform.openai.com/)
- [Ollama](https://ollama.ai/)

---

## Samouczek wideo

### AI Query Database
`[Placeholder: video_ai_query.mp4]`

**Zawartość**:
- konfiguracja API,
- pisanie skutecznych pytań,
- interpretacja wyników,
- dobre praktyki.

**Przewidywany czas trwania**: 15–18 minut

---

*Ostatnia aktualizacja: czerwiec 2026*
