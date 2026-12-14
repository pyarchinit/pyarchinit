# Samouczek 37: Analiza palimpsestów (palimpsestr / SEF)

## Wprowadzenie

PyArchInit integruje **palimpsestr**, bibliotekę R, która stosuje model
**SEF — Stratigraphic Entanglement Field** do *probabilistycznej dekompozycji
palimpsestów*: na podstawie statystyki rozdziela zabytki ze złożonego nawarstwienia
na ukryte **fazy**, szacując dla każdej jednostki stratygraficznej (JS) fazę,
do której należy, rezydualność i ewentualne **intruzje**.

Karta **palimpsestr** (ikona z kolorowymi warstwami na pasku narzędzi
pyArchInit) pozwala:

- **Fit SEF**: oszacować fazy i wygenerować warstwy wektorowe (fazy, połączenia)
  oraz tabelę diagnostyczną;
- **Intruzje**: wskazać zabytki/JS chronologicznie nie na swoim miejscu;
- **Raport narracyjny (PDF/DOCX)**: sprawozdanie interpretacyjne z tekstem, wykresami
  diagnostycznymi i tabelami;
- **Raport AI**: sprawozdanie opisowe generowane przez wyspecjalizowanych agentów AI,
  w dowolnym języku pyArchInit;
- pracować zarówno na **SQLite/Spatialite**, jak i na **PostgreSQL/PostGIS**;
- używać **chronologii bezwzględnej** (daty kalibrowane w OxCal) zamiast
  datowania tekstowego.

> Wymaga palimpsestr **≥ 0.22.0** zainstalowanego w bibliotece R używanej przez
> *Processing R Provider* w QGIS.

---

## 1. Wymagania wstępne

- Zainstalowany **R** i aktywna wtyczka **Processing R Provider** w QGIS.
- Pakiet R **palimpsestr ≥ 0.22.0** (≥ 0.22.1 dla wskaźnika taf;
  ≥ 0.23.0 dla punktowych współrzędnych zabytków) (oraz zależności: `sf`, `DBI`,
  `RSQLite`; `RPostgres` dla PostgreSQL).
- Do **raportu PDF/DOCX**: **pandoc** i silnik **LaTeX** (np. TinyTeX). Jeśli
  ich brakuje, i tak powstaje narracja w Markdown `.md` + rysunki PNG.
- Do **chronologii OxCal**: pakiet R **oxcAAR** i **Java** (silnik OxCal
  jest pobierany automatycznie przy pierwszym użyciu przez `oxcAAR::quickSetupOxcal()`).
- Do **raportu AI**: skonfigurowany dostawca LLM (OpenAI, Anthropic, PCSS, Ollama lub
  LM Studio) wybrany w selektorze dostawcy AI.

Skrypty R (`.rsx`) są **dołączone do wtyczki** i instalowane automatycznie
przy otwarciu karty; przycisk *Install/update R scripts* instaluje je
ponownie ręcznie.

---

## 2. Otwieranie karty

1. Pasek narzędzi pyArchInit → menu analiz → **palimpsestr - Analiza
   palimpsestów**.
2. Karta pokazuje aktywną bazę danych (SQLite lub PostgreSQL) i parametry.

---

## 3. Parametry analizy

| Parametr | Znaczenie |
|---|---|
| **Liczba faz (K)** | ile ukrytych faz oszacować (2–12) |
| **Model klasy** | `multinomiale` (zalecany) lub `gaussiano` (starszy) |
| **Składnik szumu/wartości odstających** | włącza szacowanie intruzji/rezydualności |
| **Próg intruzji** | minimalne prawdopodobieństwo a posteriori, by uznać zabytek za intruzję |
| **Zabytki (source)** | **Oba** / **Materiały** / **Ceramika** |
| **Stanowisko (filtr)** | ogranicza analizę do jednego stanowiska (puste = wszystkie) |

Selektor **Zabytki** jest wspólny dla Fit, Intruzji i Raportu: wszystkie respektują
ten sam wybór zabytków.

---

## 4. Fit SEF i intruzje

- **Fit SEF model**: wykonuje dekompozycję i wczytuje do projektu warstwy
  *SEF phases* (punkty pokolorowane według fazy) i *SEF links*, a także tabelę
  diagnostyczną.
- **Detect intrusions**: wczytuje warstwę punktową z `intrusion_prob`,
  `direction` i `intrusion_type`.

---

## 5. Raport narracyjny (PDF/DOCX)

1. Ustaw **Język raportu** (Italiano/English) i **Format** (PDF+DOCX / PDF /
   DOCX).
2. Naciśnij **Generuj raport (PDF/DOCX)**.
3. **Panel wyników** pokazuje narrację, odczytując plik `.md`, który
   jest **zawsze** zapisywany obok wyników.
4. Przyciski **Otwórz PDF / Otwórz DOCX / Otwórz folder** stają się aktywne zależnie
   od faktycznie wygenerowanych plików.

> Jeśli pojawia się tylko narracja `.md` i rysunki (bez PDF/DOCX), brakuje
> pandoc/LaTeX: karta próbuje automatycznie dodać je do `PATH`; jeśli to się nie uda,
> zainstaluj je (w R: `tinytex::install_tinytex()`).

---

## 6. PostgreSQL / PostGIS

Analizy działają także na aktywnym połączeniu **PostgreSQL** pyArchInit,
nie tylko na SQLite. Karta automatycznie przekształca URL
połączenia w DSN libpq i przekazuje go algorytmom (parametr
`PG_connection`); przy aktywnym PostgreSQL nie jest potrzebny żaden plik SQLite.

---

## 7. Chronologia bezwzględna (OxCal)

Opcjonalna tabela **`palimpsest_chronology`** dostarcza **kalibrowane daty dla
każdej JS** (lata kalendarzowe, p.n.e. ujemne), których palimpsestr używa **zamiast**
tekstowego pola `datazione`.

1. Naciśnij **Chronologia bezwzględna (OxCal)…**.
2. **Utwórz/aktualizuj tabelę**: tworzy `palimpsest_chronology` w aktywnym backendzie
   (SQLite lub PostgreSQL), w sposób idempotentny.
3. **Kalibracja na żywo**: wpisz dla każdej JS daty radiowęglowe
   (BP ± błąd, kod laboratorium) i naciśnij **Kalibruj i zapisz (OxCal)**: sterownik R
   (`oxcAAR::oxcalCalibrate` + `palimpsestr::chronology_from_oxcal`) oblicza
   przedziały kalendarzowe i zapisuje je jako `start`/`end`.
4. **Import CSV**: alternatywnie zaimportuj już skalibrowany plik CSV z kolumnami
   `sito, area, us, start, end, lab_code, source`.

Przykładowe dane znajdują się w `docs/examples/`:
`palimpsest_oxcal_samples_villa_romana.csv` (próbki C14 do kalibracji) i
`palimpsest_chronology_villa_romana.csv` (już skalibrowane przedziały).

> Po wypełnieniu tabela jest wykrywana **automatycznie**: nie musisz
> niczego zmieniać w algorytmach.

---

## 8. Raport AI (analiza opisowa)

Przycisk **Raport AI (analiza opisowa)…** generuje sprawozdanie
**opisowe i dydaktyczne** za pomocą potoku **wyspecjalizowanych agentów AI**:

1. **Metodolog** — wyjaśnia dokonane wybory: model (multinomiale vs gaussiano),
   wartość **K** i uzasadniające ją przesłanki diagnostyczne,
   składnik szumu i **próg**, wybór zabytków i użycie
   chronologii OxCal; wskazuje ograniczenia i zastrzeżenia.
2. **Analityk** — interpretuje fazy, chronologię (z datami bezwzględnymi, jeśli
   są), rezydualność/intruzje i wzorce przestrzenne.
3. **Redaktor** — składa jeden spójny raport, odwołując się do rysunków.

Procedura:

1. Wybierz **dostawcę AI** i model w selektorze.
2. Wybierz **Język raportu** (wszystkie języki pyArchInit:
   it, en, de, es, fr, pt, ca, ro, el, pl, ar).
3. Naciśnij **Generuj raport AI**: tekst pojawia się na bieżąco.
4. Zapisz jako **DOCX** (z osadzonymi rysunkami) lub **Markdown**.

Raport wprost wyjaśnia, **dlaczego** wybrano dany model, K i
próg, oraz interpretuje wyniki w zrozumiały sposób — idealnie do
sprawozdania z wykopalisk.

> **Dostawca AI i zgodność.** Raport AI palimpsestu używa skonfigurowanego dostawcy
> LLM (OpenAI, Anthropic, PCSS, Ollama lub LM Studio) przez
> `LLMProviderManager`; błędy dostawcy/SDK są teraz pokazywane jako **czytelny
> komunikat** zamiast niejasnego wyjątku. Raport AI działa
> zarówno w **QGIS 3.x** (Python 3.9), jak i w **QGIS 4.x** (Python ≥ 3.10), z
> automatyczną instalacją zależności.
>
> **Zapytania do bazy danych z AI (RAG / Text2SQL)** to funkcja **odrębna**
> od palimpsestu (patrz *Samouczek 30 — AI Query Database*): w QGIS 4.x używa
> langchain 1.x i stała się zgodna w wersji **5.13.5-alpha**. Jeśli
> funkcja AI przerywa się błędem importu langchain (np.
> `No module named 'langchain.text_splitter'` albo `cannot import name 'Tool'
> from 'langchain.agents'`), zaktualizuj wtyczkę i zainstaluj ponownie zależności.

---

## 9. Edycja dat, wykres OxCal, PDF i uwaga o taf

- **Edytor dla JS (Chronologia i tafonomia)**: okno wczytuje z góry **wszystkie JS
  stanowiska** z dwiema kolumnami informacyjnymi **Okres** i **Liczba zabytków**, dzięki czemu
  przypisujesz **taf** każdej JS (nie tylko tym datowanym). Taf jest uwzględniany przez
  Fit, Intrusions, Report i raport AI: **JS przemieszczone wtórnie lub
  naruszone ważą mniej**. Zapisywane są tylko wypełnione JS (z taf i/lub datą).
- **Zapisane daty można edytować**: okno *Chronologia bezwzględna* **wczytuje
  przy otwarciu** daty już obecne w `palimpsest_chronology` (przycisk
  *Wczytaj ponownie z bazy*). Możesz ręcznie zmienić kolumny **start/end** i nacisnąć
  **Zapisz zmiany (start/end)**; albo wpisać nowe daty C14 i nacisnąć
  *Kalibruj i zapisz*. Daty **pozostają** w bazie danych: nie trzeba ich wpisywać
  za każdym razem.
- **Wykres kalibracji**: po *Kalibruj i zapisz* przyciski **Pokaż
  wykres OxCal** / **Eksportuj wykres (PNG)** pokazują panel dla każdej JS z
  krzywą prawdopodobieństwa, pasmem 95% HPD i przedziałem kalendarzowym.
- **Raport AI w PDF**: oprócz DOCX i Markdown raport AI można zapisać
  w **PDF** (przycisk *Zapisz PDF…*), z osadzonymi tabelami i rysunkami.
- **Wskaźnik tafonomiczny (taf)**: to wartość **interpretacyjna** z przedziału `[0,1]`
  (0 = zabytek całkowicie naruszony/przemieszczony, 1 = nienaruszony in situ), która waży
  zabytki w oszacowaniu. **Nie jest obliczana automatycznie**: nadaje ją
  archeolog na podstawie kontekstu depozycyjnego (np. 1.0 nawarstwienia in situ;
  0.5–0.7 nasypy/niwelacje; 0.3 wypełniska wyraźnie wtórnie przemieszczone).
- **Punktowe współrzędne zabytków (piece-plotting)** *(palimpsestr ≥ 0.23.0)*:
  jeśli zabytek jest narysowany jako **punkt** w `pyarchinit_reperti` (powiązany z
  `inventario_materiali_table` przez widok `pyarchinit_reperti_view`, czyli
  stanowisko + numer inwentarzowy = `id_rep`), analiza używa **jego** współrzędnych
  x, y (i z z pola `quota` punktu) **zamiast centroidu JS**.
  Zabytki bez punktu nadal korzystają z centroidu JS. Tam, gdzie
  piece-plotting jest dostępny, daje to **rozdzielczość przestrzenną na poziomie
  zabytku** i łagodzi ograniczenie centroidu opisane poniżej. Nie musisz
  niczego konfigurować: karta sama wykrywa i wykorzystuje punkty.
- **Ograniczenia, o których warto pamiętać** (raport AI deklaruje je automatycznie): model
  zakłada **poziomą stratygrafię** (z jako zastępczy wskaźnik chronologii; ostrożnie z
  wypełniskami wkopów, rumowiskami, tarasowaniami); **rozdzielczość jest ograniczona
  danymi**: przy współrzędnych centroidu JS i datach przypisanych do JS PDI≈1 i
  entropia≈0 odzwierciedlają **sposób rejestracji**, a nie idealnie
  rozdzieloną sekwencję (piece-plotting zabytków, jeśli jest dostępny, poprawia
  rozdzielczość przestrzenną).

---

*Dokumentacja PyArchInit — czerwiec 2026*
