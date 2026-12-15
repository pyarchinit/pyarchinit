# Tutorial 23: Cautarea imaginilor

## Introducere

Functia **Cautare imagini** va permite sa cautati rapid imagini in baza de date PyArchInit filtrand dupa sit, tip de entitate si alte criterii. Este un instrument complementar Managerului Media pentru cautarea globala.

## Acces

### Din meniu
**PyArchInit** > **Cautare imagini**

## Interfata

### Panoul de cautare

```
+--------------------------------------------------------------+
| Căutare imagini                                              |
+--------------------------------------------------------------+
| Filtre de căutare                                            |
|   Caută text: [..................]                           |
|   Tip de entitate: [-- Toate -- | US | Ceramică | ... | UT]  |
|   [ ] Doar neetichetate   [x] Căutare parțială               |
|   Sit: [....]  Zonă: [....]                                  |
|   US: [....]  Nr. inventar: [....]                           |
|   [Caută]  [Golește filtrele]                                |
+--------------------------------------------------------------+
| Rezultate: 3 imagini găsite                                  |
|  +------+  +------+  +------+                                |
|  | img  |  | img  |  | img  |                                |
|  +------+  +------+  +------+                                |
+--------------------------------------------------------------+
| Detaliile imaginii selectate                                 |
|   Nume fișier: ...                                           |
|   Entitate asociată: ...                                     |
|   Sit: ...                                                   |
|   Zonă/US: ...                                               |
|   [Deschide fișa] [Deschide imaginea]                        |
|   [Deschide în Media Manager] [Exportă imaginea]             |
+--------------------------------------------------------------+
```

Fereastra folosește limba QGIS: etichetele, tipurile de entitate și mesajele urmează limba setată.

### Filtre disponibile

| Filtru | Descriere |
|--------|-----------|
| Caută text | Parte din numele fișierului (cu "Doar neetichetate" și descrierea) |
| Tip de entitate | Tipul fișei de care este legată imaginea |
| Doar neetichetate | Doar imaginile care nu sunt legate de nicio înregistrare |
| Căutare parțială | Potrivire parțială pentru sit, zonă, US și număr de inventar |
| Sit | Sit (pentru UT: proiectul) |
| Zonă | Zonă |
| US | Numărul US |
| Nr. inventar | Număr de inventar (doar pentru Materiale) |

### Tipuri de entitati

| Tip | Descriere |
|-----|-----------|
| -- Toate -- | Toate entitățile |
| US | Unități stratigrafice |
| Ceramică | Fișa Ceramică (Pottery) |
| Materiale | Inventarul materialelor |
| Mormânt | Înmormântări |
| Structură | Structuri |
| UT | Unități topografice: filtrul "Sit" caută în proiectul UT |

## Functionalitati

### Cautare de baza

1. Selectați filtrele dorite
2. Faceți clic pe **"Caută"**
3. Vizualizați rezultatele în grilă

### Actiuni pe rezultate

| Buton | Functie |
|-------|---------|
| Deschide fișa | Deschide fișa înregistrării legate (cu "-- Toate --" alegeți mai întâi un tip) |
| Deschide imaginea | Deschide imaginea (copia redimensionată sau, dacă lipsește, originalul) |
| Deschide în Media Manager | Deschide Media Manager |
| Exportă imaginea | Salvează o copie a imaginii |

### Meniu contextual (clic dreapta)

- **Deschide imaginea**
- **Exportă imaginea...**
- **Deschide fișa**

### Cautarea imaginilor neetichetate

Caseta **"Doar neetichetate"**:
- Gaseste imaginile din baza de date fara legaturi
- Utila pentru curatare si organizare
- Permite identificarea imaginilor de catalogat

## Flux de lucru tipic

### 1. Gasirea imaginilor unui sit

```
1. Selectati situl din ComboBox
2. Lasati "-- Toate --" pentru tipul entitatii
3. Faceți clic pe Caută
4. Navigati prin rezultate
```

### 2. Gasirea imaginilor unei US specifice

```
1. Selectati situl
2. Selectati "US" ca tip de entitate
3. Faceți clic pe Caută
4. Dublu clic pentru deschiderea imaginii
```

### 3. Identificarea imaginilor necatalogate

```
1. Selectati situl (sau toate)
2. Activati "Doar neetichetate"
3. Faceți clic pe Caută
4. Pentru fiecare rezultat:
   - Deschideti imaginea
   - Identificati continutul
   - Legati prin Manager Media
```

## Export

### Export imagine individuala

1. Selectati imaginea in rezultate
2. Faceti clic pe **"Exportă imaginea"** sau meniu contextual
3. Selectati destinatia
4. Salvati

### Export multiplu

Pentru exportul mai multor imagini, utilizati functia dedicata **Export imagini** (Tutorial 24).

## Bune practici

### 1. Cautare eficienta

- Utilizati filtre specifice pentru rezultate tintite
- Incepeti cu filtre largi, apoi restrangeti
- Utilizati periodic cautarea imaginilor neetichetate

### 2. Organizare

- Catalogati regulat imaginile neetichetate
- Verificati legaturile dupa import
- Mentineti o denumire consistenta

## Depanare

### Fara rezultate

**Cauze**:
- Filtre prea restrictive
- Nu exista imagini pentru criteriile alese

**Solutii**:
- Largiti filtrele
- Verificati ca datele exista

### Imaginea nu poate fi vizualizata

**Cauze**:
- Fisier negasit
- Format nesuportat

**Solutii**:
- Verificati calea fisierului
- Verificati formatul imaginii

## Referinte

### Fisiere sursa
- `tabs/Image_search.py` - Interfata de cautare
- `gui/ui/pyarchinit_image_search_dialog.ui` - Macheta UI

### Baza de date
- `media_table` - Date media
- `media_to_entity_table` - Legaturi

---

## Tutorial video

### Cautarea imaginilor
`[Placeholder: video_ricerca_immagini.mp4]`

**Continut**:
- Utilizarea filtrelor
- Cautare avansata
- Exportul rezultatelor

**Durata estimata**: 8-10 minute

---

*Ultima actualizare: ianuarie 2026*
