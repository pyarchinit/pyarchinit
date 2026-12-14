# Samouczek 20: Publikacja w sieci z Lizmap

## Wprowadzenie

PyArchInit obsługuje **publikację w sieci** danych archeologicznych za pomocą **Lizmap** — aplikacji, która pozwala przekształcić projekty QGIS w interaktywne aplikacje internetowe.

### Czym jest Lizmap?

Lizmap składa się z:
- **Wtyczki QGIS**: do konfigurowania publikacji
- **Lizmap Web Client**: aplikacji internetowej do wyświetlania map
- **QGIS Server**: zaplecza serwującego mapy

### Zalety publikacji w sieci

| Aspekt | Opis |
|---------|-------------|
| Dostępność | Dane dostępne z przeglądarki |
| Udostępnianie | Łatwa dystrybucja do interesariuszy |
| Interaktywność | Powiększanie, przesuwanie, zapytania, okna podręczne |
| Aktualizacja | Synchronizacja z bazą danych |
| Urządzenia mobilne | Dostęp ze smartfona/tabletu |

## Wymagania wstępne

### Serwer

1. Zainstalowany **QGIS Server**
2. Skonfigurowany **Lizmap Web Client**
3. Serwer WWW (Apache/Nginx)
4. PHP 7.4+
5. PostgreSQL/PostGIS (zalecane)

### Klient

1. **QGIS Desktop** z wtyczką Lizmap
2. Skonfigurowany **PyArchInit**
3. Zapisany projekt QGIS

## Instalacja wtyczki Lizmap

### Z poziomu QGIS

1. **Wtyczki** → **Zarządzaj wtyczkami**
2. Wyszukaj „Lizmap”
3. Zainstaluj **Lizmap**
4. Uruchom ponownie QGIS

## Przygotowanie projektu

### 1. Organizacja warstw

Zalecana struktura:
```
Progetto QGIS
├── Gruppo: Base
│   ├── Ortofoto
│   └── CTR/Catastale
├── Gruppo: Scavo
│   ├── pyunitastratigrafiche
│   ├── pyunitastratigrafiche_usm
│   └── pyarchinit_quote
├── Gruppo: Documentazione
│   ├── Foto georeferenziate
│   └── Rilievi
└── Gruppo: Analisi
    └── Matrix Harris (immagine)
```

### 2. Stylizacja warstw

Dla każdej warstwy:
1. Zastosuj odpowiedni styl
2. Skonfiguruj etykiety
3. Ustaw zakres skali widoczności

### 3. Okna podręczne i atrybuty

Skonfiguruj okna podręczne (popup) dla każdej warstwy:
1. Kliknij prawym przyciskiem myszy warstwę → **Właściwości**
2. Zakładka **Wyświetlanie**
3. Skonfiguruj **HTML Map Tip**

Przykład okna podręcznego JS:
```html
<h3>US [% "us_s" %]</h3>
<p><b>Area:</b> [% "area_s" %]</p>
<p><b>Tipo:</b> [% "tipo_us_s" %]</p>
<p><b>Definizione:</b> [% "definizione" %]</p>
```

### 4. Zapisywanie projektu

1. Zapisz projekt (.qgz) w folderze Lizmap
2. Używaj ścieżek względnych do danych
3. Sprawdź, czy wszystkie warstwy są dostępne

## Konfiguracja Lizmap

### Otwieranie wtyczki

1. **Web** → **Lizmap** → **Lizmap**

### Zakładka Ogólne

| Pole | Opis | Wartość |
|-------|-------------|--------|
| Tytuł mapy | Wyświetlana nazwa | "Scavo Via Roma" |
| Abstrakt | Opis | "Documentazione archeologica..." |
| Obraz | Miniatura projektu | project_thumb.png |
| Repozytorium | Folder na serwerze | /var/www/lizmap/projects |

### Zakładka Warstwy

Dla każdej warstwy skonfiguruj:

| Opcja | Opis |
|---------|-------------|
| Włączona | Warstwa widoczna w Lizmap |
| Warstwa bazowa | Warstwa tła (ortofotomapa itp.) |
| Okno podręczne | Włącza okno podręczne po kliknięciu |
| Edycja | Umożliwia edycję online |
| Filtr | Filtry użytkownika |

### Zakładka Mapy bazowe

Skonfiguruj podkłady:
- OpenStreetMap
- Google Maps (wymaga klucza API)
- Bing Maps
- Własna ortofotomapa

### Zakładka Lokalizacja

Wyszukiwanie według miejscowości:
- Skonfiguruj warstwę do wyszukiwania
- Pola do przeszukiwania
- Format wyświetlania

### Zakładka Edycja (opcjonalnie)

Aby umożliwić edycję online:
1. Wybierz edytowalne warstwy
2. Skonfiguruj edytowalne pola
3. Ustaw uprawnienia

### Zakładka Narzędzia

Włącz/wyłącz:
- Drukowanie
- Pomiary
- Zaznaczanie
- Permalink
- itd.

### Zapisywanie konfiguracji

Kliknij **Zapisz**, aby wygenerować plik `.qgs.cfg`

## Publikacja

### Przesyłanie na serwer

1. Skopiuj pliki `.qgz` i `.qgz.cfg` na serwer
2. Sprawdź uprawnienia plików
3. Skonfiguruj QGIS Server

### Struktura serwera

```
/var/www/lizmap/
├── lizmap/           # Aplikacja Lizmap
├── projects/         # Projekty QGIS
│   ├── scavo_roma.qgz
│   └── scavo_roma.qgz.cfg
└── var/              # Dane aplikacji
```

### Konfiguracja QGIS Server

Plik `/etc/apache2/sites-available/lizmap.conf`:
```apache
<VirtualHost *:80>
    ServerName lizmap.example.com
    DocumentRoot /var/www/lizmap/lizmap/www

    <Directory /var/www/lizmap/lizmap/www>
        AllowOverride All
        Require all granted
    </Directory>

    # QGIS Server
    ScriptAlias /cgi-bin/ /usr/lib/cgi-bin/
    <Directory "/usr/lib/cgi-bin">
        AllowOverride All
        Require all granted
    </Directory>

    FcgidInitialEnv QGIS_SERVER_LOG_FILE /var/log/qgis/qgis_server.log
    FcgidInitialEnv QGIS_SERVER_LOG_LEVEL 0
</VirtualHost>
```

## Dostęp przez sieć

### Adres URL aplikacji

```
http://lizmap.example.com/
```

### Nawigacja

1. Wybór projektu na stronie głównej
2. Wyświetlenie interaktywnej mapy
3. Narzędzia na pasku narzędzi

### Funkcje dla użytkownika

| Funkcja | Opis |
|----------|-------------|
| Powiększanie | Kółko myszy, przyciski +/- |
| Przesuwanie | Przeciąganie mapy |
| Okno podręczne | Kliknięcie obiektu |
| Wyszukiwanie | Pasek wyszukiwania |
| Drukowanie | Eksport do PDF |
| Permalink | Adres URL do udostępnienia |

## Integracja z PyArchInit

### Dane w czasie rzeczywistym

Z PostgreSQL:
- Dane są zawsze aktualne
- Zmiany w PyArchInit są widoczne natychmiast
- Brak ręcznej synchronizacji

### Zalecane warstwy

| Warstwa PyArchInit | Publikacja |
|------------------|---------------|
| pyunitastratigrafiche | Tak, z oknem podręcznym |
| pyunitastratigrafiche_usm | Tak, z oknem podręcznym |
| pyarchinit_quote | Tak |
| pyarchinit_siti | Tak, jako przegląd |
| Macierz Harrisa | Jako obraz statyczny |

### Konfiguracja okna podręcznego JS

Zaawansowany szablon HTML:
```html
<div class="us-popup">
    <h3 style="color:#2c3e50;">US [% "us_s" %]</h3>
    <table>
        <tr><td><b>Sito:</b></td><td>[% "scavo_s" %]</td></tr>
        <tr><td><b>Area:</b></td><td>[% "area_s" %]</td></tr>
        <tr><td><b>Tipo:</b></td><td>[% "tipo_us_s" %]</td></tr>
        <tr><td><b>Definizione:</b></td><td>[% "definizione" %]</td></tr>
        <tr><td><b>Periodo:</b></td><td>[% "periodo" %]</td></tr>
    </table>
    [% if "foto_url" %]
    <img src="[% "foto_url" %]" style="max-width:200px;"/>
    [% end %]
</div>
```

## Bezpieczeństwo

### Uwierzytelnianie

Lizmap obsługuje:
- Użytkowników lokalnych
- LDAP
- OAuth2

### Konfiguracja użytkowników

W panelu administracyjnym Lizmap:
1. Utwórz grupy (admin, archeolog, publiczność)
2. Utwórz użytkowników
3. Przypisz uprawnienia do projektów

### Uprawnienia do warstw

| Grupa | Wyświetlanie | Edycja | Drukowanie |
|--------|------------|-------|--------|
| Administrator | Wszystkie | Wszystkie | Tak |
| Archeolog | Wszystkie | Niektóre | Tak |
| Publiczność | Tylko bazowe | Nie | Nie |

## Utrzymanie

### Aktualizacja projektów

1. Zmodyfikuj projekt w QGIS Desktop
2. Wygeneruj ponownie konfigurację Lizmap
3. Prześlij na serwer

### Pamięć podręczna

Zarządzanie pamięcią podręczną kafli:
```bash
# Wyczyść pamięć podręczną
lizmap-cache-clearer.php -project scavo_roma

# Wygeneruj ponownie kafle
lizmap-tiles-seeder.php -project scavo_roma -bbox xmin,ymin,xmax,ymax
```

### Dzienniki i debugowanie

```bash
# Dziennik QGIS Server
tail -f /var/log/qgis/qgis_server.log

# Dziennik Lizmap
tail -f /var/www/lizmap/var/log/messages.log
```

## Dobre praktyki

### 1. Optymalizacja wydajności

- Używaj wcześniej pociętych na kafle warstw rastrowych
- Ograniczaj liczbę obiektów na warstwę
- Konfiguruj skale widoczności
- Używaj indeksów przestrzennych

### 2. Doświadczenie użytkownika

- Okna podręczne informacyjne, ale zwięzłe
- Czytelne i przejrzyste style
- Logiczna organizacja warstw
- Dokumentacja dla użytkowników

### 3. Bezpieczeństwo

- Obowiązkowy HTTPS
- Regularne aktualizacje
- Kopie zapasowe konfiguracji
- Monitorowanie dostępu

### 4. Kopia zapasowa

- Kopia zapasowa plików `.qgz` i `.cfg`
- Kopia zapasowa bazy danych PostgreSQL
- Wersjonowanie konfiguracji

## Rozwiązywanie problemów

### Mapa się nie wyświetla

**Przyczyny**:
- QGIS Server nie jest skonfigurowany
- Błędne ścieżki plików
- Niewystarczające uprawnienia

**Rozwiązania**:
- Sprawdź dziennik QGIS Server
- Sprawdź ścieżki w projekcie
- Sprawdź uprawnienia plików

### Okna podręczne nie działają

**Przyczyny**:
- Warstwa nie jest skonfigurowana dla okien podręcznych
- Błędny HTML w szablonie

**Rozwiązania**:
- Włącz okna podręczne w Lizmap
- Sprawdź składnię HTML

### Niska wydajność

**Przyczyny**:
- Zbyt dużo danych
- Nieskonfigurowana pamięć podręczna
- Zbyt słaby serwer

**Rozwiązania**:
- Ogranicz widoczne dane
- Skonfiguruj pamięć podręczną kafli
- Zwiększ zasoby serwera

## Źródła

### Oprogramowanie
- [Lizmap](https://www.lizmap.com/)
- [QGIS Server](https://docs.qgis.org/latest/en/docs/server_manual/)

### Dokumentacja
- [Lizmap Documentation](https://docs.lizmap.com/)
- [QGIS Server Documentation](https://docs.qgis.org/latest/en/docs/server_manual/)

---

## Samouczek wideo

### Konfiguracja Lizmap
`[Placeholder: video_lizmap_setup.mp4]`

**Zawartość**:
- Instalacja wtyczki
- Konfiguracja projektu
- Publikacja

**Przewidywany czas trwania**: 20–25 minut

### Dostosowywanie strony internetowej
`[Placeholder: video_lizmap_custom.mp4]`

**Zawartość**:
- Zaawansowane okna podręczne
- Style niestandardowe
- Zarządzanie użytkownikami

**Przewidywany czas trwania**: 15–18 minut

---

*Ostatnia aktualizacja: styczeń 2026*
