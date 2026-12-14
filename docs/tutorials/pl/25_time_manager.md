# Samouczek 25: Time Manager (GIS Time Controller)

## Wprowadzenie

**Time Manager** (GIS Time Controller) to zaawansowane narzędzie do wizualizacji sekwencji stratygraficznej w czasie. Pozwala „przechodzić” przez kolejne poziomy stratygraficzne za pomocą regulatora czasu i stopniowo wyświetlać JS od najstarszej do najmłodszej (czyli formowanie się stanowiska).

### Główne funkcje

- Stopniowa wizualizacja poziomów stratygraficznych
- Sterowanie pokrętłem/suwakiem
- Tryb skumulowany lub pojedynczego poziomu
- Automatyczny wydruk plansz atlasu, po jednej na poziom
- Integracja z macierzą Harrisa

## Dostęp

### Z menu
**PyArchInit** → **Time Manager**

### Wymagania wstępne

- Warstwa z polem `order_layer` (indeks stratygraficzny)
- JS z wypełnionym order_layer
- Warstwy wczytane do QGIS

## Interfejs

### Panel główny

```
+--------------------------------------------------+
|         GIS Time Management                       |
+--------------------------------------------------+
| Dostępne warstwy:                                 |
| [ ] pyunitastratigrafiche                        |
| [ ] pyunitastratigrafiche_usm                    |
| [ ] inna_warstwa                                 |
+--------------------------------------------------+
|              [Pokrętło okrągłe]                  |
|                   /  \                           |
|                  /    \                          |
|                 /______\                         |
|                                                  |
|         Poziom: [SpinBox: 0-N]                  |
+--------------------------------------------------+
| [ ] Tryb skumulowany (pokazuje <= poziom)       |
+--------------------------------------------------+
| [ ] Pokaż macierz                                |
| [Atlas: drukuj plansze okresu]                   |
| [Zatrzymaj proces drukowania]                    |
+--------------------------------------------------+
| [Podgląd macierzy/obrazu]                        |
+--------------------------------------------------+
```

### Elementy sterujące

| Element | Funkcja |
|-----------|----------|
| Zakładki (u góry) | **System chronologii względnej** (lista warstw, pokrętło i poziom) oraz **System chronologii bezwzględnej** (wyszukiwanie według lat, zob. „Chronologia bezwzględna”) |
| Pola wyboru warstw | Wybór warstw do sterowania |
| Pokrętło | Przechodzenie między poziomami (obrót) |
| SpinBox | Bezpośrednie wpisanie poziomu |
| Tryb skumulowany | Pokazuje wszystkie poziomy aż do wybranego |
| Pokaż macierz | Wyświetla zsynchronizowaną macierz Harrisa |

## Pole order_layer

### Czym jest order_layer?

Pole `order_layer` określa stratygraficzną kolejność wyświetlania:
- **0** = poziom najstarszy (najgłębszy)
- **N** = poziom najmłodszy (przypowierzchniowy)

To konwencja **Porządku stratygraficznego** z włączoną opcją „Kolejność: od najstarszej → do najmłodszej” (ustawienie domyślne, zob. Samouczek 03): jeśli porządek został obliczony odwrotnie, Time Manager i mapa pokażą sekwencję odwróconą.

### Wypełnianie order_layer

W Karcie JS, w zakładce **Help** → **Tool Box**, przycisk **Porządek stratygraficzny** oblicza `order_layer` na podstawie relacji stratygraficznych (zob. Samouczek 03); wartość dla bieżącej JS pojawia się w polu pod przyciskiem. Zasady:
1. 0 dla najstarszych JS, wartości rosnące w stronę najmłodszych (przy powierzchni).
2. JS współczesne mogą mieć tę samą wartość.
3. Postępuj zgodnie z sekwencją macierzy.

### Przykład

| JS | order_layer | Opis |
|----|-------------|-------------|
| US001 | 4 | Humus powierzchniowy |
| US002 | 3 | Warstwa orna |
| US003 | 2 | Rumowisko (zawalisko) |
| US004 | 1 | Poziom użytkowy |
| US005 | 0 | Fundament |

Od wersji 5.13.19-alpha warstwy JS i JSM, które pyArchInit wczytuje na mapę (zob. Samouczek 14, *Wybór stylu*), są rysowane w tej samej kolejności, której używa Time Manager: według chronologii okresu, a następnie według `order_layer` (0 = najstarsza), dzięki czemu jednostki najmłodsze leżą na wierzchu.

## Tryby wyświetlania

### Tryb pojedynczego poziomu

Pole wyboru **NIE** jest zaznaczone:
- pokazuje TYLKO JS z wybranego poziomu,
- przydaje się do wyodrębnienia pojedynczych warstw,
- wizualizacja „w plastrach”.

### Tryb skumulowany

Pole wyboru jest **ZAZNACZONE**:
- pokazuje wszystkie JS od poziomu 0 (najstarszego) do wybranego,
- pokazuje formowanie się stanowiska, od najstarszych JS do najmłodszych,
- wizualizacja bardziej realistyczna.

### Chronologia bezwzględna

Druga zakładka okna, **System chronologii bezwzględnej**, operuje na latach zamiast na poziomach `order_layer`: wybierasz przedział czasu i wczytujesz na mapę JS z okresów, które nakładają się na ten przedział. Wymaga wypełnionej Periodyzacji (zob. Samouczek 04), z **Chronologią początkową** i **Chronologią końcową** każdego okresu i fazy: okres bez lat nie zostanie znaleziony.

**Elementy sterujące.**

- **Chronologia początkowa** i **Chronologia końcowa**: dwa pola liczbowe, które czyta się jako „Pokaż przedział czasu od roku: … do roku …”. Lata mieszczą się w zakresie od `-4.000.000` do `2100`: wartości ujemne oznaczają lata p.n.e. (268 p.n.e. = `-268`), dodatnie – n.e., bez znaku (1400 n.e. = `1400`). Starszy rok wpisz w Chronologię początkową.
- Przycisk **Pokaż**: uruchamia wyszukiwanie.

**Co robi przycisk Pokaż.**

1. Szuka w Periodyzacji (wszystkich stanowisk w bazie danych) okresów i faz, których datowanie **nakłada się** na przedział, czyli takich, które nie kończą się przed rokiem początkowym i nie zaczynają po roku końcowym. Jeśli żadnych nie znajdzie, wyświetla komunikat „Brak periodyzacji w tym przedziale czasu” i kończy działanie.
2. Bierze JS, których okres początkowy i faza początkowa odpowiadają znalezionym. Jeśli nie ma żadnej, wyświetla komunikat „Brak geometrii do wyświetlenia”.
3. Wczytuje na mapę warstwy tych JS, tym samym mechanizmem wczytywania co Karta JS (zob. Samouczek 03).
4. Aktualizuje podgląd macierzy, jeśli **Pokaż macierz** jest zaznaczone: podgląd podąża za zaznaczonymi warstwami i poziomem z zakładki chronologii względnej, a nie za przedziałem lat.

**Różnica w stosunku do zakładki chronologii względnej.** Pokrętło i tryb skumulowany **filtrują** warstwy już wczytane; **Pokaż** natomiast przy każdym kliknięciu **dodaje** do projektu nową grupę warstw (poprzednie pozostają w projekcie). Podobnie jak w Karcie JS, przy bazie danych PostgreSQL mechanizm wczytywania filtruje według stanowiska, a nie pojedynczej JS: warstwy pokazują całe stanowisko.

## Integracja z macierzą

### Zsynchronizowana wizualizacja

Gdy pole wyboru **„Pokaż macierz”** jest zaznaczone:
- macierz Harrisa pojawia się w panelu,
- aktualizuje się synchronicznie z poziomem,
- wyróżnia JS z bieżącego poziomu.

### Generowanie obrazów

Time Manager może wygenerować:
- planszę dla każdego poziomu, złożoną według wybranego szablonu układu (obraz JPG),
- macierz Harrisa danego poziomu wewnątrz planszy, jeśli **Pokaż macierz** jest zaznaczone.

## Drukowanie plansz

### Proces

1. Zaznacz warstwy do uwzględnienia.
2. Zaznacz **Pokaż macierz**, jeśli macierz ma się pojawić na planszach (w przeciwnym razie obraz macierzy z szablonu zostanie ukryty).
3. Kliknij **Atlas: drukuj plansze okresu**.
4. W oknie, które się otworzy, wybierz szablon układu (zob. uwagę „Który szablon wybrać” na końcu) i potwierdź.
5. Wybierz folder, w którym zostaną zapisane plansze.
6. Odpowiedz na pytanie, czy przed rozpoczęciem otworzyć Projektanta układu (Layout Designer), aby poprawić szablon.
7. Poczekaj: pasek postępu pokazuje przetwarzaną planszę, a po zakończeniu komunikat informuje, gdzie zostały zapisane.
8. Aby zatrzymać generowanie, kliknij **Zatrzymaj proces drukowania**: plansze już zapisane pozostają w folderze.

### Wynik

- Jeden plik `Tavola_N.jpg` dla każdego poziomu (N to wartość `order_layer`) w wybranym folderze: mapa na tym poziomie, w aktywnym trybie (skumulowanym lub pojedynczego poziomu).
- Tytuł „Tavola N” i obraz macierzy pojawiają się, jeśli przewiduje je szablon (macierz tylko przy zaznaczonym **Pokaż macierz**).
- Poziomy, na których żadna JS nie ma wypełnionego datowania, są pomijane: w sekwencji plików brakuje tych numerów.
- Przy szablonie dwustronicowym powstają dwa obrazy na poziom, drugi to `Tavola_N_2.jpg` (zob. uwagę „Dostosowanie dowolnego szablonu” na końcu).

**Etykiety planszy.** Podczas generowania plansz atlasu Time Manager nakłada na wybrane warstwy etykiety planszy — numer jednostki w kółku na JS, rzędną na punktach — a po zakończeniu generowania je usuwa, przywracając te, które były wcześniej. Od wersji 5.13.110-alpha usuwa je w każdym przypadku, nawet jeśli któraś plansza zostanie pominięta: wcześniej w takiej sytuacji zostawały na warstwach projektu i trafiały do pliku projektu przy jego zapisie.

## Typowy przebieg pracy

### 1. Przygotowanie

```
1. Otwórz projekt QGIS z warstwami JS
2. Sprawdź, czy order_layer jest wypełnione
3. Otwórz Time Manager
```

### 2. Wybór warstw

```
1. Zaznacz warstwy do sterowania
2. Zwykle: pyunitastratigrafiche i/lub _usm
```

### 3. Nawigacja

```
1. Użyj pokrętła lub pola SpinBox
2. Obserwuj zmiany wizualizacji
3. Włączaj/wyłączaj tryb skumulowany
```

### 4. Dokumentacja

```
1. Zaznacz "Pokaż macierz"
2. Wydrukuj plansze przyciskiem "Atlas: drukuj plansze okresu"
3. Sprawdź pliki Tavola_N.jpg w wybranym folderze
```

## Szablony układu

### Wczytywanie szablonu

Time Manager obsługuje szablony QGIS dla:
- własnych układów wydruku,
- nagłówków i legend,
- formatów standardowych.

### Dostępne szablony

Okno wyboru wyświetla pliki `.qpt` znalezione w folderze wtyczki, w `resources/dbfiles/` oraz w `~/pyarchinit_5/bin/profile/template/`:
- `layout_TimeManager`: szablon Time Managera, z tytułem „Tavola N” i obrazem macierzy,
- szablony wydruku z profilu pyArchInit (na przykład „Modello adArte…”),
- dowolny inny plik `.qpt` wybrany przyciskiem **Przeglądaj...**.

## Dobre praktyki

### 1. order_layer

- Wypełnij je PRZED użyciem Time Managera.
- Używaj kolejnych wartości.
- JS współczesne = ta sama wartość.

### 2. Wizualizacja

- Zaczynaj od poziomu 0 (najstarszego).
- Przechodź w kolejności rosnącej.
- W prezentacjach używaj trybu skumulowanego.

### 3. Dokumentacja

- Rób zrzuty ekranu na istotnych poziomach.
- Dokumentuj przejścia między fazami.
- Drukuj plansze do sprawozdań (po jednej na poziom).

## Rozwiązywanie problemów

### Warstwy niewidoczne na liście

**Przyczyna**: warstwa nie ma pola order_layer.

**Rozwiązanie**:
- Dodaj do warstwy pole order_layer.
- Wypełnij je odpowiednimi wartościami.

### Brak zmian na mapie

**Przyczyny**:
- order_layer nie jest wypełnione,
- filtr nie został zastosowany.

**Rozwiązania**:
- Sprawdź wartości order_layer w JS.
- Sprawdź, czy warstwa jest zaznaczona.

### Pokrętło nie reaguje

**Przyczyna**: nie zaznaczono żadnej warstwy.

**Rozwiązanie**: zaznacz co najmniej jedną warstwę na liście.

## Źródła

### Pliki źródłowe
- `tabs/Gis_Time_controller.py` – interfejs główny
- `gui/ui/Gis_Time_controller.ui` – układ interfejsu

### Pole bazy danych
- `us_table.order_layer` – indeks stratygraficzny

---

## Samouczek wideo

### Time Manager
`[Placeholder: video_time_manager.mp4]`

**Zawartość**:
- konfiguracja order_layer,
- nawigacja w czasie,
- drukowanie plansz,
- integracja z macierzą.

**Przewidywany czas trwania**: 15–18 minut

---

*Ostatnia aktualizacja: październik 2026*

---

## Animacja interaktywna

Poznaj animację interaktywną, aby lepiej zrozumieć ten temat.

[Otwórz animację interaktywną](../../animations/pyarchinit_timemanager_animation.html)

---

## Macierz od wersji 5.13.44

Macierz w Time Managerze nie korzysta już z Graphviz. Rysuje ją ten sam mechanizm układu co panel **Pokaż macierz**, wewnątrz QGIS i bez podprocesów.

Co się zmienia dla użytkownika:

- **Działa natychmiast.** Na przykładowym stanowisku (51 JS, 81 relacji) rysowanie trwa kilka milisekund zamiast około trzech dziesiątych sekundy i nie ma już procesów `dot` i `tred`, które czasem się zawieszały. Okresy stanowiska są odczytywane **tylko raz**: wcześniej odczytywano je ponownie, jednym zapytaniem na każdy obszar i każdy okres, przy każdym kliknięciu pokrętła.
- **W atlasie macierz jest wektorowa.** Obraz wstawiony do planszy to plik SVG o rozmiarze kilkudziesięciu KB zamiast JPEG-a o wielkości megabajtów: jest czytelny w każdej skali, a plansza waży mniej.
- **To ta sama macierz** co w panelu Extended Matrix: te same pasy okresów, ta sama symbolika, ta sama redukcja relacji nadmiarowych. Strzałki, które **wracają w górę** przez pasy — tam, gdzie stratygrafia przeczy chronologii — są rysowane na **czerwono**.
- Macierz zawiera tylko JS widoczne przy bieżącym położeniu kursora, tak jak wcześniej.

- JS, które **nie są widoczne** przy bieżącym położeniu, ale są przywołane w jakiejś relacji, i tak trafiają na rysunek, **wyblakłe**: bez nich sekwencja wyglądałaby na przerwaną, a narysowane tak jak pozostałe sprawiałyby wrażenie, że są na mapie.

> **Który szablon wybrać.** W oknie wyboru szablony są oznaczone: **✓** ma tytuł „Tavola N” i obraz macierzy (to szablon Time Managera, `layout_TimeManager`), **•** ma tylko mapę — plansze są uboższe, ale powstają — **✗** nie ma nawet mapy i nie da się go użyć. Wcześniej wybranie szablonu bez tych dwóch elementów sprawiało, że generator wycofywał się bez słowa, a plansz nie było widać.

> **Dostosowanie dowolnego szablonu.** Szablony ogólne można przygotować: skrypt `scripts/prepare_atlas_templates.py`, uruchomiony Pythonem z QGIS, zapisuje obok każdego z nich kopię z przyrostkiem « + Time Manager», która ma tytuł i obraz macierzy na **nowej stronie** — dzięki temu niczego, co już było, nie zasłania. Oryginałów nie zmienia. Każdy poziom daje wtedy dwa obrazy: `Tavola_N.jpg` z mapą i `Tavola_N_2.jpg` z macierzą.
