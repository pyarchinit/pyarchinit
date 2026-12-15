# Tutorial 23: Búsqueda de Imágenes

## Introducción

La función **Búsqueda de Imágenes** permite buscar rápidamente imágenes en la base de datos PyArchInit filtrando por sitio, tipo de entidad y otros criterios. Es una herramienta complementaria al Media Manager para la búsqueda global.

## Acceso

### Desde el Menú
**PyArchInit** → **Búsqueda de Imágenes**

## Interfaz

### Panel de Búsqueda

```
+--------------------------------------------------------------+
| Búsqueda de imágenes                                         |
+--------------------------------------------------------------+
| Filtros de búsqueda                                          |
|   Buscar texto: [..................]                         |
|   Tipo de entidad: [-- Todos -- | UE | Cerámica | ... | UT]  |
|   [ ] Solo sin etiquetar   [x] Búsqueda parcial              |
|   Sitio: [....]  Área: [....]                                |
|   UE: [....]  N.º de inventario: [....]                      |
|   [Buscar]  [Limpiar filtros]                                |
+--------------------------------------------------------------+
| Resultados: 3 imágenes encontradas                           |
|  +------+  +------+  +------+                                |
|  | img  |  | img  |  | img  |                                |
|  +------+  +------+  +------+                                |
+--------------------------------------------------------------+
| Detalles de la imagen seleccionada                           |
|   Nombre del archivo: ...                                    |
|   Entidad asociada: ...                                      |
|   Sitio: ...                                                 |
|   Área/UE: ...                                               |
|   [Ir a la ficha] [Abrir imagen]                             |
|   [Abrir en el Media Manager] [Exportar imagen]              |
+--------------------------------------------------------------+
```

La ventana usa el idioma de QGIS: etiquetas, tipos de entidad y mensajes siguen el idioma configurado.

### Filtros Disponibles

| Filtro | Descripción |
|--------|-------------|
| Buscar texto | Parte del nombre del archivo (con "Solo sin etiquetar" también la descripción) |
| Tipo de entidad | Tipo de ficha a la que está asociada la imagen |
| Solo sin etiquetar | Solo imágenes no asociadas a ningún registro |
| Búsqueda parcial | Coincidencia parcial para sitio, área, UE y número de inventario |
| Sitio | Sitio (para UT: el proyecto) |
| Área | Área |
| UE | Número de UE |
| N.º de inventario | Número de inventario (solo para Materiales) |

### Tipos de Entidad

| Tipo | Descripción |
|------|-------------|
| -- Todos -- | Todas las entidades |
| UE | Unidades estratigráficas |
| Cerámica | Ficha Pottery (cerámica) |
| Materiales | Inventario de materiales |
| Tumba | Sepulturas |
| Estructura | Estructuras |
| UT | Unidades topográficas: el filtro "Sitio" busca en el proyecto de la UT |

## Funcionalidades

### Búsqueda Básica

1. Seleccionar los filtros deseados
2. Hacer clic en **"Buscar"**
3. Ver los resultados en la cuadrícula

### Acciones sobre Resultados

| Botón | Función |
|-------|---------|
| Ir a la ficha | Abre la ficha del registro asociado (con "-- Todos --" elegir antes un tipo) |
| Abrir imagen | Abre la imagen (copia redimensionada o, si falta, el original) |
| Abrir en el Media Manager | Abre el Media Manager |
| Exportar imagen | Guarda una copia de la imagen |

### Menú Contextual (Clic derecho)

- **Abrir imagen**
- **Exportar imagen...**
- **Ir a la ficha**

### Búsqueda de Imágenes Sin Etiquetar

Casilla **"Solo sin etiquetar"**:
- Encuentra imágenes en la base de datos sin conexiones
- Útil para limpieza y organización
- Permite identificar imágenes por catalogar

## Workflow Típico

### 1. Encontrar Imágenes de un Sitio

```
1. Seleccionar sitio del ComboBox
2. Dejar "-- Todos --" para tipo de entidad
3. Hacer clic en Buscar
4. Navegar por los resultados
```

### 2. Encontrar Imágenes de UE Específicas

```
1. Seleccionar sitio
2. Seleccionar "UE" como tipo de entidad
3. Hacer clic en Buscar
4. Doble clic para abrir imagen
```

### 3. Identificar Imágenes No Catalogadas

```
1. Seleccionar sitio (o todos)
2. Activar "Solo sin etiquetar"
3. Hacer clic en Buscar
4. Para cada resultado:
   - Abrir imagen
   - Identificar contenido
   - Conectar mediante Media Manager
```

## Exportación

### Export de Imagen Individual

1. Seleccionar imagen en los resultados
2. Hacer clic en **"Exportar imagen"** o menú contextual
3. Seleccionar destino
4. Guardar

### Export Múltiple

Para exportar varias imágenes, usar la función **Exportar Imágenes** dedicada (Tutorial 24).

## Buenas Prácticas

### 1. Búsqueda Eficiente

- Usar filtros específicos para resultados precisos
- Empezar con filtros amplios, luego restringir
- Usar la búsqueda sin etiquetar periódicamente

### 2. Organización

- Catalogar imágenes sin etiquetar regularmente
- Verificar conexiones después de importación
- Mantener nomenclatura consistente

## Resolución de Problemas

### Sin Resultados

**Causas**:
- Filtros demasiado restrictivos
- Ninguna imagen para los criterios

**Soluciones**:
- Ampliar los filtros
- Verificar existencia de datos

### Imagen No Visualizable

**Causas**:
- Archivo no encontrado
- Formato no soportado

**Soluciones**:
- Verificar ruta del archivo
- Controlar formato de imagen

## Referencias

### Archivos Fuente
- `tabs/Image_search.py` - Interfaz de búsqueda
- `gui/ui/pyarchinit_image_search_dialog.ui` - Layout UI

### Base de Datos
- `media_table` - Datos media
- `media_to_entity_table` - Conexiones

---

## Video Tutorial

### Búsqueda de Imágenes
`[Placeholder: video_busqueda_imagenes.mp4]`

**Contenidos**:
- Uso de filtros
- Búsqueda avanzada
- Export de resultados

**Duración prevista**: 8-10 minutos

---

*Última actualización: Enero 2026*
