# Tutorial 23: Cerca Imatges

## Introducció

La funció **Cerca Imatges** permet cercar ràpidament imatges a la base de dades PyArchInit filtrant per lloc, tipus d'entitat i altres criteris. És una eina complementària al Gestor Media per a la cerca global.

## Accés

### Des del Menú
**PyArchInit** → **Cerca Imatges**

## Interfície

### Panell de Cerca

```
+-------------------------------------------------------------+
| Cerca d'imatges                                             |
+-------------------------------------------------------------+
| Filtres de cerca                                            |
|   Cerca text: [..................]                          |
|   Tipus d'entitat: [-- Tots -- | UE | Ceràmica | ... | UT]  |
|   [ ] Només sense etiquetar   [x] Cerca parcial             |
|   Jaciment: [....]  Àrea: [....]                            |
|   UE: [....]  Núm. d'inventari: [....]                      |
|   [Cerca]  [Neteja els filtres]                             |
+-------------------------------------------------------------+
| Resultats: 3 imatges trobades                               |
|  +------+  +------+  +------+                               |
|  | img  |  | img  |  | img  |                               |
|  +------+  +------+  +------+                               |
+-------------------------------------------------------------+
| Detalls de la imatge seleccionada                           |
|   Nom del fitxer: ...                                       |
|   Entitat associada: ...                                    |
|   Jaciment: ...                                             |
|   Àrea/UE: ...                                              |
|   [Vés a la fitxa] [Obre la imatge]                         |
|   [Obre al Media Manager] [Exporta la imatge]               |
+-------------------------------------------------------------+
```

La finestra fa servir la llengua de QGIS: etiquetes, tipus d'entitat i missatges segueixen la llengua configurada.

### Filtres Disponibles

| Filtre | Descripció |
|--------|------------|
| Cerca text | Part del nom del fitxer (amb "Només sense etiquetar" també la descripció) |
| Tipus d'entitat | Tipus de fitxa a la qual està associada la imatge |
| Només sense etiquetar | Només imatges no associades a cap registre |
| Cerca parcial | Coincidència parcial per a jaciment, àrea, UE i número d'inventari |
| Jaciment | Jaciment (per a UT: el projecte) |
| Àrea | Àrea |
| UE | Número d'UE |
| Núm. d'inventari | Número d'inventari (només per a Materials) |

### Tipus d'Entitat

| Tipus | Descripció |
|-------|------------|
| -- Tots -- | Totes les entitats |
| UE | Unitats estratigràfiques |
| Ceràmica | Fitxa Pottery (ceràmica) |
| Materials | Inventari de materials |
| Tomba | Sepultures |
| Estructura | Estructures |
| UT | Unitats topogràfiques: el filtre "Jaciment" cerca en el projecte de la UT |

## Funcionalitats

### Cerca Bàsica

1. Seleccionar els filtres desitjats
2. Fer clic a **"Cerca"**
3. Veure els resultats a la graella

### Accions sobre els Resultats

| Botó | Funció |
|------|--------|
| Vés a la fitxa | Obre la fitxa del registre associat (amb "-- Tots --" cal triar abans un tipus) |
| Obre la imatge | Obre la imatge (còpia redimensionada o, si no n'hi ha, l'original) |
| Obre al Media Manager | Obre el Media Manager |
| Exporta la imatge | Desa una còpia de la imatge |

### Menú Contextual (Botó dret)

- **Obre la imatge**
- **Exporta la imatge...**
- **Vés a la fitxa**

### Cerca Imatges No Etiquetades

Casella **"Només sense etiquetar"**:
- Troba imatges a la base de dades sense connexions
- Útil per neteja i organització
- Permet identificar imatges a catalogar

## Flux de Treball Típic

### 1. Trobar Imatges d'un Lloc

```
1. Seleccionar lloc del ComboBox
2. Deixar "-- Tots --" per tipus entitat
3. Fer clic a Cerca
4. Explorar resultats
```

### 2. Trobar Imatges US Específiques

```
1. Seleccionar lloc
2. Seleccionar "UE" com a tipus entitat
3. Fer clic a Cerca
4. Doble-clic per obrir imatge
```

### 3. Identificar Imatges No Catalogades

```
1. Seleccionar lloc (o tots)
2. Activar "Només sense etiquetar"
3. Fer clic a Cerca
4. Per a cada resultat:
   - Obrir imatge
   - Identificar contingut
   - Connectar mitjançant Gestor Media
```

## Exportació

### Export Imatge Individual

1. Seleccionar imatge als resultats
2. Fer clic **"Exporta la imatge"** o menú contextual
3. Seleccionar destinació
4. Desar

### Export Múltiple

Per exportar diverses imatges, usar la funció **Exporta Imatges** dedicada (Tutorial 24).

## Bones Pràctiques

### 1. Cerca Eficient

- Usar filtres específics per resultats dirigits
- Començar amb filtres amplis, després restringir
- Usar la cerca no etiquetades periòdicament

### 2. Organització

- Catalogar imatges no etiquetades regularment
- Verificar connexions després d'import
- Mantenir naming consistent

## Resolució de Problemes

### Cap Resultat

**Causes**:
- Filtres massa restrictius
- Cap imatge per als criteris

**Solucions**:
- Ampliar els filtres
- Verificar existència dades

### Imatge No Visualitzable

**Causes**:
- Fitxer no trobat
- Format no suportat

**Solucions**:
- Verificar ruta fitxer
- Controlar format imatge

## Referències

### Fitxers Font
- `tabs/Image_search.py` - Interfície cerca
- `gui/ui/pyarchinit_image_search_dialog.ui` - Layout UI

### Base de Dades
- `media_table` - Dades media
- `media_to_entity_table` - Connexions

---

## Vídeo Tutorial

### Cerca Imatges
`[Placeholder: video_cerca_imatges.mp4]`

**Continguts**:
- Ús filtres
- Cerca avançada
- Export resultats

**Durada prevista**: 8-10 minuts

---

*Última actualització: Gener 2026*
