# Tutorial 23: Image Search

## Introduction

The **Image Search** function allows you to quickly search for images in the PyArchInit database by filtering by site, entity type, and other criteria. It's a complementary tool to the Media Manager for global searching.

## Access

### From Menu
**PyArchInit** → **Image Search**

## Interface

### Search Panel

```
+-------------------------------------------------------+
| Image Search                                          |
+-------------------------------------------------------+
| Search filters                                        |
|   Search text: [..................]                   |
|   Entity type: [-- All -- | SU | Pottery | ... | UT]  |
|   [ ] Untagged only   [x] Partial match               |
|   Site: [....]  Area: [....]                          |
|   SU: [....]  Inventory no.: [....]                   |
|   [Search]  [Clear filters]                           |
+-------------------------------------------------------+
| Results: 3 images found                               |
|  +------+  +------+  +------+                         |
|  | img  |  | img  |  | img  |                         |
|  +------+  +------+  +------+                         |
+-------------------------------------------------------+
| Selected image details                                |
|   File name: ...                                      |
|   Linked entity: ...                                  |
|   Site: ...                                           |
|   Area/SU: ...                                        |
|   [Go to record] [Open image]                         |
|   [Open in Media Manager] [Export image]              |
+-------------------------------------------------------+
```

The window uses the QGIS language: labels, entity types and messages follow the language set in QGIS.

### Available Filters

| Filter | Description |
|--------|-------------|
| Search text | Part of the file name (with "Untagged only" also the description) |
| Entity type | Type of record the image is linked to |
| Untagged only | Only images not linked to any record |
| Partial match | Partial match for site, area, SU and inventory number |
| Site | Site (for UT: the project) |
| Area | Area |
| SU | SU number |
| Inventory no. | Inventory number (Artefacts only) |

### Entity Types

| Type | Description |
|------|-------------|
| -- All -- | All entities |
| SU | Stratigraphic units |
| Pottery | Pottery form |
| Artefacts | Artefacts inventory |
| Grave | Graves |
| Structure | Structures |
| UT | Topographic units: the "Site" filter searches the UT project |

## Features

### Basic Search

1. Select the filters
2. Click **"Search"**
3. View the results in the grid

### Actions on Results

| Button | Function |
|--------|----------|
| Go to record | Opens the form of the linked record (with "-- All --" choose a type first) |
| Open image | Opens the image (resized copy or, if missing, the original) |
| Open in Media Manager | Opens the Media Manager |
| Export image | Saves a copy of the image |

### Context Menu (Right-click)

- **Open image**
- **Export image...**
- **Go to record**

### Untagged Image Search

**"Untagged only"** checkbox:
- Finds images in database without links
- Useful for cleanup and organization
- Allows identifying images to catalog

## Typical Workflow

### 1. Find Site Images

```
1. Select site from ComboBox
2. Leave "-- All --" for entity type
3. Click Search
4. Browse results
```

### 2. Find Specific SU Images

```
1. Select site
2. Select "SU" as entity type
3. Click Search
4. Double-click to open image
```

### 3. Identify Uncatalogued Images

```
1. Select site (or all)
2. Enable "Untagged only"
3. Click Search
4. For each result:
   - Open image
   - Identify content
   - Link via Media Manager
```

## Export

### Single Image Export

1. Select image in results
2. Click **"Export image"** or context menu
3. Select destination
4. Save

### Multiple Export

For exporting multiple images, use the dedicated **Export Images** function (Tutorial 24).

## Best Practices

### 1. Efficient Search

- Use specific filters for targeted results
- Start with broad filters, then narrow down
- Use untagged search periodically

### 2. Organization

- Catalog untagged images regularly
- Verify links after import
- Maintain consistent naming

## Troubleshooting

### No Results

**Causes**:
- Filters too restrictive
- No images for criteria

**Solutions**:
- Broaden filters
- Verify data exists

### Image Not Viewable

**Causes**:
- File not found
- Unsupported format

**Solutions**:
- Verify file path
- Check image format

## References

### Source Files
- `tabs/Image_search.py` - Search interface
- `gui/ui/pyarchinit_image_search_dialog.ui` - UI layout

### Database
- `media_table` - Media data
- `media_to_entity_table` - Links

---

## Video Tutorial

### Image Search
`[Placeholder: video_ricerca_immagini.mp4]`

**Contents**:
- Using filters
- Advanced search
- Results export

**Expected duration**: 8-10 minutes

---

*Last updated: January 2026*
