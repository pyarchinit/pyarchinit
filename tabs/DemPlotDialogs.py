# -*- coding: utf-8 -*-
"""
Matplotlib-based plot dialogs for the PyArchInit Site Dashboard
Computo Metrico feature.

- ``DemSectionViewerDialog``: classical archaeological section view built
  from two DEMs (pre / post) and their difference raster. Shows a 2D
  heat-map of the difference with the intervention polygon overlay,
  a longitudinal and a transverse cross-section (pre in blue, post in
  red, the excavated volume filled in between) and a histogram of the
  cut/fill values.

- ``DemMatplotlib3dDialog``: a matplotlib ``mpl_toolkits.mplot3d`` 3D
  surface view of the pre and post DEMs with adjustable vertical
  exaggeration. Used as the fall-back when ``qgis._3d`` is unavailable.

Both dialogs work with Qt5 and Qt6, use the ``backend_qtagg`` matplotlib
backend (auto-detects the Qt binding) and degrade gracefully when
matplotlib / GDAL are missing.

Author: Enzo Cocca
"""
from __future__ import absolute_import

import os

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QDoubleSpinBox, QFileDialog, QComboBox, QSizePolicy, QMessageBox,
    QSpinBox,
)


# --------------------------------------------------------------------------- #
#                              Qt5 / Qt6 helpers                              #
# --------------------------------------------------------------------------- #

def _align_center():
    try:
        return Qt.AlignmentFlag.AlignCenter
    except AttributeError:
        return Qt.AlignCenter


def _sp_expanding():
    try:
        return QSizePolicy.Policy.Expanding
    except AttributeError:
        return QSizePolicy.Expanding


def _import_qt_figure_canvas():
    """Import matplotlib's Qt-agnostic canvas + toolbar (Qt5 or Qt6)."""
    try:
        from matplotlib.backends.backend_qtagg import (
            FigureCanvasQTAgg, NavigationToolbar2QT,
        )
        return FigureCanvasQTAgg, NavigationToolbar2QT
    except ImportError:
        from matplotlib.backends.backend_qt5agg import (
            FigureCanvasQTAgg, NavigationToolbar2QT,
        )
        return FigureCanvasQTAgg, NavigationToolbar2QT


# --------------------------------------------------------------------------- #
#                             Raster I/O helpers                              #
# --------------------------------------------------------------------------- #

def _read_raster(layer_or_path):
    """
    Return (array, nodata, geotransform, extent_tuple) for a raster layer
    or path. Uses GDAL for speed and numpy conversion.

    ``extent_tuple`` = (xmin, xmax, ymin, ymax) in map CRS — use directly
    with matplotlib's ``imshow(extent=..., origin='upper')``.
    """
    try:
        from osgeo import gdal
    except ImportError:
        try:
            import gdal  # older layouts
        except ImportError:
            return None, None, None, None

    import numpy as np
    try:
        path = layer_or_path if isinstance(layer_or_path, str) \
            else layer_or_path.source()
    except Exception:
        return None, None, None, None

    ds = gdal.Open(path)
    if ds is None:
        return None, None, None, None

    band = ds.GetRasterBand(1)
    arr = band.ReadAsArray().astype('float64')
    nodata = band.GetNoDataValue()
    if nodata is not None:
        arr = np.where(arr == nodata, np.nan, arr)

    gt = ds.GetGeoTransform()  # (x0, pw, 0, y0, 0, -ph)
    n_cols = ds.RasterXSize
    n_rows = ds.RasterYSize
    x0 = gt[0]
    y0 = gt[3]
    pw = gt[1]
    ph = -gt[5]
    extent = (x0, x0 + pw * n_cols, y0 - ph * n_rows, y0)
    return arr, nodata, gt, extent


# --------------------------------------------------------------------------- #
#                          i18n                                               #
# --------------------------------------------------------------------------- #

_I18N = {
    'it': {
        'section_title': 'Sezioni DEM - Computo Metrico',
        'heat_title': 'Differenza DEM (pre - post)',
        'elev_heat_title': 'Quota DEM (m s.l.m.)',
        'elev_hist_title': 'Distribuzione quote',
        'hist_title': 'Distribuzione cut / fill',
        'long_section': 'Sezione longitudinale (E-W)',
        'trans_section': 'Sezione trasversale (N-S)',
        'axis_dist_m': 'Distanza (m)',
        'axis_z_m': 'Quota (m)',
        'axis_pixel_count': '# pixel',
        'axis_diff': 'Differenza (m)',
        'pre': 'DEM pre',
        'post': 'DEM post',
        'fill_label': 'Volume scavato',
        'legend_cut': 'Scavo',
        'legend_fill': 'Riporto',
        'save_png': 'Salva PNG',
        'close': 'Chiudi',
        'no_mpl': 'matplotlib non disponibile. Installalo per usare le sezioni.',
        'no_gdal': 'GDAL non disponibile. Impossibile leggere i raster.',
        'no_data': 'Nessun raster caricato. Esegui prima "Calcola".',
        'long_pos_lbl': 'Riga (0 = nord):',
        'trans_pos_lbl': 'Colonna (0 = ovest):',
        'exag_lbl': 'Esagerazione Z:',
        'view3d_title': 'Vista 3D DEM - Computo Metrico',
        'view3d_mode': 'Modalit\u00e0:',
        'mode_pre_post': 'Pre + Post',
        'mode_diff': 'Solo differenza',
        'mode_pre': 'Solo DEM pre',
        'rendering': 'Calcolo superficie in corso...',
        'saved': 'Salvato: {path}',
        'error': 'Errore',
        'render_failed': 'Resa 3D non riuscita: {err}',
        'mean': 'media {v} m',
    },
    'en': {
        'section_title': 'DEM Sections - Quantity Surveying',
        'heat_title': 'DEM difference (pre - post)',
        'elev_heat_title': 'DEM elevation (m a.s.l.)',
        'elev_hist_title': 'Elevation distribution',
        'hist_title': 'Cut / fill distribution',
        'long_section': 'Longitudinal section (E-W)',
        'trans_section': 'Transverse section (N-S)',
        'axis_dist_m': 'Distance (m)',
        'axis_z_m': 'Elevation (m)',
        'axis_pixel_count': '# pixels',
        'axis_diff': 'Difference (m)',
        'pre': 'Pre-DEM',
        'post': 'Post-DEM',
        'fill_label': 'Excavated volume',
        'legend_cut': 'Cut',
        'legend_fill': 'Fill',
        'save_png': 'Save PNG',
        'close': 'Close',
        'no_mpl': 'matplotlib not available. Install it to use the section view.',
        'no_gdal': 'GDAL not available. Cannot read raster data.',
        'no_data': 'No raster loaded. Run "Calculate" first.',
        'long_pos_lbl': 'Row (0 = north):',
        'trans_pos_lbl': 'Column (0 = west):',
        'exag_lbl': 'Vertical exaggeration:',
        'view3d_title': '3D DEM View - Quantity Surveying',
        'view3d_mode': 'Mode:',
        'mode_pre_post': 'Pre + Post',
        'mode_diff': 'Difference only',
        'mode_pre': 'Pre-DEM only',
        'rendering': 'Building surface...',
        'saved': 'Saved: {path}',
        'error': 'Error',
        'render_failed': '3D render failed: {err}',
        'mean': 'mean {v} m',
    },
    'de': {
        'section_title': 'DGM-Schnitte - Mengenermittlung',
        'heat_title': 'DGM-Differenz (vorher - nachher)',
        'elev_heat_title': 'DGM-Höhe (m ü. NN)',
        'elev_hist_title': 'Höhenverteilung',
        'hist_title': 'Verteilung Abtrag / Auftrag',
        'long_section': 'Längsschnitt (O-W)',
        'trans_section': 'Querschnitt (N-S)',
        'axis_dist_m': 'Entfernung (m)',
        'axis_z_m': 'Höhe (m)',
        'axis_pixel_count': '# Pixel',
        'axis_diff': 'Differenz (m)',
        'pre': 'DGM vorher',
        'post': 'DGM nachher',
        'fill_label': 'Ausgehobenes Volumen',
        'legend_cut': 'Abtrag',
        'legend_fill': 'Auftrag',
        'save_png': 'PNG speichern',
        'close': 'Schließen',
        'no_mpl': 'matplotlib nicht verfügbar. Installieren Sie es, um die Schnitte zu nutzen.',
        'no_gdal': 'GDAL nicht verfügbar. Raster können nicht gelesen werden.',
        'no_data': 'Kein Raster geladen. Zuerst „Berechnen“ ausführen.',
        'long_pos_lbl': 'Zeile (0 = Nord):',
        'trans_pos_lbl': 'Spalte (0 = West):',
        'exag_lbl': 'Überhöhung Z:',
        'view3d_title': '3D-DGM-Ansicht - Mengenermittlung',
        'view3d_mode': 'Modus:',
        'mode_pre_post': 'Vorher + Nachher',
        'mode_diff': 'Nur Differenz',
        'mode_pre': 'Nur DGM vorher',
        'rendering': 'Oberfläche wird berechnet...',
        'saved': 'Gespeichert: {path}',
        'error': 'Fehler',
        'render_failed': '3D-Darstellung fehlgeschlagen: {err}',
        'mean': 'Mittel {v} m',
    },
    'es': {
        'section_title': 'Secciones DEM - Mediciones',
        'heat_title': 'Diferencia DEM (previo - posterior)',
        'elev_heat_title': 'Cota DEM (m s.n.m.)',
        'elev_hist_title': 'Distribución de cotas',
        'hist_title': 'Distribución desmonte / relleno',
        'long_section': 'Sección longitudinal (E-O)',
        'trans_section': 'Sección transversal (N-S)',
        'axis_dist_m': 'Distancia (m)',
        'axis_z_m': 'Cota (m)',
        'axis_pixel_count': '# píxeles',
        'axis_diff': 'Diferencia (m)',
        'pre': 'DEM previo',
        'post': 'DEM posterior',
        'fill_label': 'Volumen excavado',
        'legend_cut': 'Desmonte',
        'legend_fill': 'Relleno',
        'save_png': 'Guardar PNG',
        'close': 'Cerrar',
        'no_mpl': 'matplotlib no disponible. Instálelo para usar las secciones.',
        'no_gdal': 'GDAL no disponible. No se pueden leer los ráster.',
        'no_data': 'Ningún ráster cargado. Ejecute antes «Calcular».',
        'long_pos_lbl': 'Fila (0 = norte):',
        'trans_pos_lbl': 'Columna (0 = oeste):',
        'exag_lbl': 'Exageración Z:',
        'view3d_title': 'Vista 3D DEM - Mediciones',
        'view3d_mode': 'Modo:',
        'mode_pre_post': 'Previo + Posterior',
        'mode_diff': 'Solo diferencia',
        'mode_pre': 'Solo DEM previo',
        'rendering': 'Calculando superficie...',
        'saved': 'Guardado: {path}',
        'error': 'Error',
        'render_failed': 'Falló la vista 3D: {err}',
        'mean': 'media {v} m',
    },
    'fr': {
        'section_title': 'Coupes MNT - Métré',
        'heat_title': 'Différence MNT (avant - après)',
        'elev_heat_title': 'Altitude MNT (m)',
        'elev_hist_title': 'Distribution des altitudes',
        'hist_title': 'Distribution déblai / remblai',
        'long_section': 'Coupe longitudinale (E-O)',
        'trans_section': 'Coupe transversale (N-S)',
        'axis_dist_m': 'Distance (m)',
        'axis_z_m': 'Altitude (m)',
        'axis_pixel_count': '# pixels',
        'axis_diff': 'Différence (m)',
        'pre': 'MNT avant',
        'post': 'MNT après',
        'fill_label': 'Volume excavé',
        'legend_cut': 'Déblai',
        'legend_fill': 'Remblai',
        'save_png': 'Enregistrer PNG',
        'close': 'Fermer',
        'no_mpl': "matplotlib n'est pas disponible. Installez-le pour utiliser les coupes.",
        'no_gdal': 'GDAL non disponible. Impossible de lire les rasters.',
        'no_data': 'Aucun raster chargé. Lancez d’abord « Calculer ».',
        'long_pos_lbl': 'Ligne (0 = nord) :',
        'trans_pos_lbl': 'Colonne (0 = ouest) :',
        'exag_lbl': 'Exagération Z :',
        'view3d_title': 'Vue 3D MNT - Métré',
        'view3d_mode': 'Mode :',
        'mode_pre_post': 'Avant + Après',
        'mode_diff': 'Différence seule',
        'mode_pre': 'MNT avant seul',
        'rendering': 'Calcul de la surface...',
        'saved': 'Enregistré : {path}',
        'error': 'Erreur',
        'render_failed': 'Échec du rendu 3D : {err}',
        'mean': 'moyenne {v} m',
    },
    'ar': {
        'section_title': 'مقاطع نموذج الارتفاع - حساب الكميات',
        'heat_title': 'فرق نموذج الارتفاع (قبل - بعد)',
        'elev_heat_title': 'ارتفاع النموذج (م فوق سطح البحر)',
        'elev_hist_title': 'توزيع الارتفاعات',
        'hist_title': 'توزيع الحفر / الردم',
        'long_section': 'مقطع طولي (شرق-غرب)',
        'trans_section': 'مقطع عرضي (شمال-جنوب)',
        'axis_dist_m': 'المسافة (م)',
        'axis_z_m': 'الارتفاع (م)',
        'axis_pixel_count': 'عدد البكسلات',
        'axis_diff': 'الفرق (م)',
        'pre': 'النموذج قبل',
        'post': 'النموذج بعد',
        'fill_label': 'الحجم المحفور',
        'legend_cut': 'حفر',
        'legend_fill': 'ردم',
        'save_png': 'حفظ PNG',
        'close': 'إغلاق',
        'no_mpl': 'مكتبة matplotlib غير متوفرة. ثبّتها لاستخدام المقاطع.',
        'no_gdal': 'GDAL غير متوفرة. لا يمكن قراءة البيانات النقطية.',
        'no_data': 'لم يتم تحميل أي طبقة نقطية. شغّل «احسب» أولاً.',
        'long_pos_lbl': 'الصف (0 = الشمال):',
        'trans_pos_lbl': 'العمود (0 = الغرب):',
        'exag_lbl': 'المبالغة الرأسية:',
        'view3d_title': 'عرض ثلاثي الأبعاد - حساب الكميات',
        'view3d_mode': 'الوضع:',
        'mode_pre_post': 'قبل + بعد',
        'mode_diff': 'الفرق فقط',
        'mode_pre': 'النموذج قبل فقط',
        'rendering': 'جارٍ حساب السطح...',
        'saved': 'تم الحفظ: {path}',
        'error': 'خطأ',
        'render_failed': 'فشل العرض ثلاثي الأبعاد: {err}',
        'mean': 'المتوسط {v} م',
    },
    'ca': {
        'section_title': 'Seccions DEM - Amidament',
        'heat_title': 'Diferència DEM (previ - posterior)',
        'elev_heat_title': 'Cota DEM (m s.n.m.)',
        'elev_hist_title': 'Distribució de cotes',
        'hist_title': 'Distribució desmunt / reblert',
        'long_section': 'Secció longitudinal (E-O)',
        'trans_section': 'Secció transversal (N-S)',
        'axis_dist_m': 'Distància (m)',
        'axis_z_m': 'Cota (m)',
        'axis_pixel_count': '# píxels',
        'axis_diff': 'Diferència (m)',
        'pre': 'DEM previ',
        'post': 'DEM posterior',
        'fill_label': 'Volum excavat',
        'legend_cut': 'Desmunt',
        'legend_fill': 'Reblert',
        'save_png': 'Desa PNG',
        'close': 'Tanca',
        'no_mpl': 'matplotlib no està disponible. Instal·leu-lo per fer servir les seccions.',
        'no_gdal': 'GDAL no disponible. No es poden llegir els ràsters.',
        'no_data': 'Cap ràster carregat. Executeu abans «Calcular».',
        'long_pos_lbl': 'Fila (0 = nord):',
        'trans_pos_lbl': 'Columna (0 = oest):',
        'exag_lbl': 'Exageració Z:',
        'view3d_title': 'Vista 3D DEM - Amidament',
        'view3d_mode': 'Mode:',
        'mode_pre_post': 'Previ + Posterior',
        'mode_diff': 'Només diferència',
        'mode_pre': 'Només DEM previ',
        'rendering': 'Calculant la superfície...',
        'saved': 'Desat: {path}',
        'error': 'Error',
        'render_failed': 'Ha fallat la vista 3D: {err}',
        'mean': 'mitjana {v} m',
    },
    'ro': {
        'section_title': 'Secțiuni DEM - Măsurători',
        'heat_title': 'Diferență DEM (inițial - final)',
        'elev_heat_title': 'Altitudine DEM (m)',
        'elev_hist_title': 'Distribuția altitudinilor',
        'hist_title': 'Distribuție săpătură / umplutură',
        'long_section': 'Secțiune longitudinală (E-V)',
        'trans_section': 'Secțiune transversală (N-S)',
        'axis_dist_m': 'Distanță (m)',
        'axis_z_m': 'Altitudine (m)',
        'axis_pixel_count': '# pixeli',
        'axis_diff': 'Diferență (m)',
        'pre': 'DEM inițial',
        'post': 'DEM final',
        'fill_label': 'Volum excavat',
        'legend_cut': 'Săpătură',
        'legend_fill': 'Umplutură',
        'save_png': 'Salvează PNG',
        'close': 'Închide',
        'no_mpl': 'matplotlib nu este disponibil. Instalați-l pentru a folosi secțiunile.',
        'no_gdal': 'GDAL nu este disponibil. Rasterele nu pot fi citite.',
        'no_data': 'Niciun raster încărcat. Rulați mai întâi „Calculează”.',
        'long_pos_lbl': 'Rând (0 = nord):',
        'trans_pos_lbl': 'Coloană (0 = vest):',
        'exag_lbl': 'Exagerare Z:',
        'view3d_title': 'Vizualizare 3D DEM - Măsurători',
        'view3d_mode': 'Mod:',
        'mode_pre_post': 'Inițial + Final',
        'mode_diff': 'Doar diferența',
        'mode_pre': 'Doar DEM inițial',
        'rendering': 'Se calculează suprafața...',
        'saved': 'Salvat: {path}',
        'error': 'Eroare',
        'render_failed': 'Redarea 3D a eșuat: {err}',
        'mean': 'media {v} m',
    },
    'pt': {
        'section_title': 'Secções DEM - Medição',
        'heat_title': 'Diferença DEM (anterior - posterior)',
        'elev_heat_title': 'Cota DEM (m)',
        'elev_hist_title': 'Distribuição de cotas',
        'hist_title': 'Distribuição escavação / aterro',
        'long_section': 'Secção longitudinal (E-O)',
        'trans_section': 'Secção transversal (N-S)',
        'axis_dist_m': 'Distância (m)',
        'axis_z_m': 'Cota (m)',
        'axis_pixel_count': '# píxeis',
        'axis_diff': 'Diferença (m)',
        'pre': 'DEM anterior',
        'post': 'DEM posterior',
        'fill_label': 'Volume escavado',
        'legend_cut': 'Escavação',
        'legend_fill': 'Aterro',
        'save_png': 'Guardar PNG',
        'close': 'Fechar',
        'no_mpl': 'matplotlib não disponível. Instale-o para usar as secções.',
        'no_gdal': 'GDAL não disponível. Não é possível ler os rasters.',
        'no_data': 'Nenhum raster carregado. Execute primeiro «Calcular».',
        'long_pos_lbl': 'Linha (0 = norte):',
        'trans_pos_lbl': 'Coluna (0 = oeste):',
        'exag_lbl': 'Exagero Z:',
        'view3d_title': 'Vista 3D DEM - Medição',
        'view3d_mode': 'Modo:',
        'mode_pre_post': 'Anterior + Posterior',
        'mode_diff': 'Só diferença',
        'mode_pre': 'Só DEM anterior',
        'rendering': 'A calcular a superfície...',
        'saved': 'Guardado: {path}',
        'error': 'Erro',
        'render_failed': 'Falha na vista 3D: {err}',
        'mean': 'média {v} m',
    },
    'el': {
        'section_title': 'Τομές DEM - Επιμετρήσεις',
        'heat_title': 'Διαφορά DEM (πριν - μετά)',
        'elev_heat_title': 'Υψόμετρο DEM (m)',
        'elev_hist_title': 'Κατανομή υψομέτρων',
        'hist_title': 'Κατανομή εκσκαφής / επίχωσης',
        'long_section': 'Κατά μήκος τομή (Α-Δ)',
        'trans_section': 'Εγκάρσια τομή (Β-Ν)',
        'axis_dist_m': 'Απόσταση (m)',
        'axis_z_m': 'Υψόμετρο (m)',
        'axis_pixel_count': '# εικονοστοιχεία',
        'axis_diff': 'Διαφορά (m)',
        'pre': 'DEM πριν',
        'post': 'DEM μετά',
        'fill_label': 'Όγκος εκσκαφής',
        'legend_cut': 'Εκσκαφή',
        'legend_fill': 'Επίχωση',
        'save_png': 'Αποθήκευση PNG',
        'close': 'Κλείσιμο',
        'no_mpl': 'Το matplotlib δεν είναι διαθέσιμο. Εγκαταστήστε το για τις τομές.',
        'no_gdal': 'Το GDAL δεν είναι διαθέσιμο. Δεν είναι δυνατή η ανάγνωση των raster.',
        'no_data': 'Δεν φορτώθηκε raster. Εκτελέστε πρώτα «Υπολογισμός».',
        'long_pos_lbl': 'Γραμμή (0 = βορράς):',
        'trans_pos_lbl': 'Στήλη (0 = δύση):',
        'exag_lbl': 'Υπερύψωση Z:',
        'view3d_title': 'Προβολή 3D DEM - Επιμετρήσεις',
        'view3d_mode': 'Λειτουργία:',
        'mode_pre_post': 'Πριν + Μετά',
        'mode_diff': 'Μόνο διαφορά',
        'mode_pre': 'Μόνο DEM πριν',
        'rendering': 'Υπολογισμός επιφάνειας...',
        'saved': 'Αποθηκεύτηκε: {path}',
        'error': 'Σφάλμα',
        'render_failed': 'Η τρισδιάστατη απόδοση απέτυχε: {err}',
        'mean': 'μέσος όρος {v} m',
    },
    'pl': {
        'section_title': 'Przekroje DEM - Obmiar',
        'heat_title': 'Różnica DEM (przed - po)',
        'elev_heat_title': 'Wysokość DEM (m n.p.m.)',
        'elev_hist_title': 'Rozkład wysokości',
        'hist_title': 'Rozkład wykop / nasyp',
        'long_section': 'Przekrój podłużny (W-Z)',
        'trans_section': 'Przekrój poprzeczny (N-S)',
        'axis_dist_m': 'Odległość (m)',
        'axis_z_m': 'Wysokość (m)',
        'axis_pixel_count': '# pikseli',
        'axis_diff': 'Różnica (m)',
        'pre': 'DEM przed',
        'post': 'DEM po',
        'fill_label': 'Objętość wykopu',
        'legend_cut': 'Wykop',
        'legend_fill': 'Nasyp',
        'save_png': 'Zapisz PNG',
        'close': 'Zamknij',
        'no_mpl': 'matplotlib niedostępny. Zainstaluj go, aby korzystać z przekrojów.',
        'no_gdal': 'GDAL niedostępny. Nie można odczytać rastrów.',
        'no_data': 'Nie wczytano rastra. Najpierw uruchom „Oblicz”.',
        'long_pos_lbl': 'Wiersz (0 = północ):',
        'trans_pos_lbl': 'Kolumna (0 = zachód):',
        'exag_lbl': 'Przewyższenie Z:',
        'view3d_title': 'Widok 3D DEM - Obmiar',
        'view3d_mode': 'Tryb:',
        'mode_pre_post': 'Przed + Po',
        'mode_diff': 'Tylko różnica',
        'mode_pre': 'Tylko DEM przed',
        'rendering': 'Obliczanie powierzchni...',
        'saved': 'Zapisano: {path}',
        'error': 'Błąd',
        'render_failed': 'Renderowanie 3D nie powiodło się: {err}',
        'mean': 'średnia {v} m',
    },
}


def _t(lang, key):
    return _I18N.get(lang, _I18N['en']).get(key, _I18N['en'].get(key, key))


# --------------------------------------------------------------------------- #
#                    Section viewer (2D) - matplotlib                         #
# --------------------------------------------------------------------------- #

class DemSectionViewerDialog(QDialog):
    """
    Archaeological section viewer built from two DEMs and their
    difference raster. Interactive row/column selector drives the
    longitudinal and transverse sections.
    """

    def __init__(self, parent, dem_pre_layer, dem_post_layer=None,
                 diff_raster_path=None, lang='en'):
        super().__init__(parent)
        self.lang = lang if lang in _I18N else 'en'
        self.setWindowTitle(_t(self.lang, 'section_title'))
        self.resize(1100, 780)

        self.dem_pre_layer = dem_pre_layer
        self.dem_post_layer = dem_post_layer
        self.diff_raster_path = diff_raster_path

        self._pre_arr = None
        self._post_arr = None
        self._diff_arr = None
        self._extent = None
        self._gt = None

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(4)

        # Try to import matplotlib up-front
        try:
            from matplotlib.figure import Figure
            FigureCanvas, NavigationToolbar = _import_qt_figure_canvas()
        except Exception:
            err = QLabel(_t(self.lang, 'no_mpl'))
            err.setStyleSheet('color:#c62828; padding:40px;')
            err.setAlignment(_align_center())
            root.addWidget(err)
            self._add_close_button(root)
            return

        # Load rasters
        self._load_rasters()
        if self._pre_arr is None and self._diff_arr is None:
            err = QLabel(_t(self.lang, 'no_data'))
            err.setStyleSheet('color:#c62828; padding:40px;')
            err.setAlignment(_align_center())
            root.addWidget(err)
            self._add_close_button(root)
            return

        # Build figure with 2x2 subplots
        self.fig = Figure(figsize=(11, 7.5), tight_layout=True)
        gs = self.fig.add_gridspec(2, 2, width_ratios=[1.3, 1], height_ratios=[1, 1])
        self.ax_heat = self.fig.add_subplot(gs[0, 0])
        self.ax_hist = self.fig.add_subplot(gs[0, 1])
        self.ax_long = self.fig.add_subplot(gs[1, 0])
        self.ax_trans = self.fig.add_subplot(gs[1, 1])

        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(_sp_expanding(), _sp_expanding())

        # Controls row: row / col selectors, save / close buttons
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel(_t(self.lang, 'long_pos_lbl')))
        self.row_spin = QSpinBox()
        self.row_spin.setRange(0, 0)
        self.row_spin.valueChanged.connect(self._update_sections)
        ctrl.addWidget(self.row_spin)
        ctrl.addSpacing(12)
        ctrl.addWidget(QLabel(_t(self.lang, 'trans_pos_lbl')))
        self.col_spin = QSpinBox()
        self.col_spin.setRange(0, 0)
        self.col_spin.valueChanged.connect(self._update_sections)
        ctrl.addWidget(self.col_spin)
        ctrl.addStretch(1)

        btn_save = QPushButton(_t(self.lang, 'save_png'))
        btn_save.clicked.connect(self._save_png)
        ctrl.addWidget(btn_save)
        btn_close = QPushButton(_t(self.lang, 'close'))
        btn_close.clicked.connect(self.accept)
        ctrl.addWidget(btn_close)

        toolbar = NavigationToolbar(self.canvas, self)
        root.addWidget(toolbar)
        root.addWidget(self.canvas, 1)
        root.addLayout(ctrl)

        self._draw_static()
        self._update_sections()

    def _add_close_button(self, root):
        btn = QPushButton(_t(self.lang, 'close'))
        btn.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(btn)
        root.addLayout(row)

    # -------------------------------------------------------------- data --

    def _load_rasters(self):
        if self.dem_pre_layer is not None:
            self._pre_arr, _, self._gt, self._extent = _read_raster(
                self.dem_pre_layer)
        if self.dem_post_layer is not None:
            self._post_arr, _, _, _ = _read_raster(self.dem_post_layer)
        if self.diff_raster_path:
            diff_arr, _, diff_gt, diff_extent = _read_raster(self.diff_raster_path)
            self._diff_arr = diff_arr
            # If we do not yet have an extent, take it from the diff raster
            if self._extent is None:
                self._extent = diff_extent
                self._gt = diff_gt

        # If we have pre + post but no diff, compute it on the fly
        if (self._diff_arr is None and self._pre_arr is not None
                and self._post_arr is not None):
            try:
                if self._post_arr.shape == self._pre_arr.shape:
                    self._diff_arr = self._pre_arr - self._post_arr
            except Exception:
                pass

        # Range spin boxes
        ref = self._pre_arr if self._pre_arr is not None else self._diff_arr
        if ref is not None:
            n_rows, n_cols = ref.shape
            self.__n_rows = n_rows
            self.__n_cols = n_cols

    # -------------------------------------------------------------- draw --

    def _draw_static(self):
        """Draw the heat map + histogram once (they do not depend on row/col)."""
        import numpy as np

        # Pre-fill spin ranges
        if hasattr(self, '_DemSectionViewerDialog__n_rows'):
            n_rows = self.__n_rows
            n_cols = self.__n_cols
            self.row_spin.blockSignals(True)
            self.col_spin.blockSignals(True)
            self.row_spin.setRange(0, max(0, n_rows - 1))
            self.col_spin.setRange(0, max(0, n_cols - 1))
            self.row_spin.setValue(n_rows // 2)
            self.col_spin.setValue(n_cols // 2)
            self.row_spin.blockSignals(False)
            self.col_spin.blockSignals(False)

        # Decide which array drives the heatmap + histogram
        # - Diff mode: use the (pre-post) diff array with RdBu_r diverging
        #   colormap and a cut/fill histogram.
        # - Single-DEM mode (polygon mode, no post): fall back to the
        #   pre-DEM array with a terrain colormap and an elevation
        #   histogram. This is what the user sees when running the
        #   "DEM su Poligono" mode.
        single_mode = self._diff_arr is None and self._pre_arr is not None
        self._single_mode = single_mode

        # ----- Heatmap
        self.ax_heat.clear()
        if self._diff_arr is not None:
            arr = self._diff_arr
            max_abs = float(np.nanmax(np.abs(arr))) or 1.0
            im = self.ax_heat.imshow(
                arr,
                cmap='RdBu_r', vmin=-max_abs, vmax=max_abs,
                extent=self._extent if self._extent else None,
                origin='upper', aspect='equal', interpolation='nearest',
            )
            self.fig.colorbar(im, ax=self.ax_heat, fraction=0.035, pad=0.02)
            self.ax_heat.set_title(_t(self.lang, 'heat_title'), fontsize=10)
        elif single_mode:
            arr = self._pre_arr
            vmin = float(np.nanmin(arr))
            vmax = float(np.nanmax(arr))
            im = self.ax_heat.imshow(
                arr,
                cmap='terrain', vmin=vmin, vmax=vmax,
                extent=self._extent if self._extent else None,
                origin='upper', aspect='equal', interpolation='nearest',
            )
            self.fig.colorbar(im, ax=self.ax_heat, fraction=0.035, pad=0.02)
            self.ax_heat.set_title(
                _t(self.lang, 'elev_heat_title'), fontsize=10)
        else:
            self.ax_heat.set_title(_t(self.lang, 'heat_title'), fontsize=10)
        self.ax_heat.grid(True, alpha=0.3, linestyle=':')

        # Rubber-band style guides (redrawn in _update_sections)
        self._hline = None
        self._vline = None

        # ----- Histogram
        self.ax_hist.clear()
        if self._diff_arr is not None:
            flat = self._diff_arr[~np.isnan(self._diff_arr)]
            if flat.size > 0:
                self.ax_hist.hist(
                    flat, bins=50, color='#90a4ae', edgecolor='#455a64',
                    linewidth=0.5,
                )
                self.ax_hist.axvline(0, color='black', linewidth=0.8, linestyle='--')
                self.ax_hist.axvspan(
                    0, float(np.nanmax(flat)),
                    alpha=0.12, color='#b2182b',
                    label=_t(self.lang, 'legend_cut'),
                )
                self.ax_hist.axvspan(
                    float(np.nanmin(flat)), 0,
                    alpha=0.12, color='#2166ac',
                    label=_t(self.lang, 'legend_fill'),
                )
                self.ax_hist.legend(fontsize=7, loc='upper right')
            self.ax_hist.set_title(_t(self.lang, 'hist_title'), fontsize=10)
            self.ax_hist.set_xlabel(_t(self.lang, 'axis_diff'), fontsize=8)
        elif single_mode:
            flat = self._pre_arr[~np.isnan(self._pre_arr)]
            if flat.size > 0:
                self.ax_hist.hist(
                    flat, bins=50, color='#8d6e63', edgecolor='#4e342e',
                    linewidth=0.5,
                )
                mean_v = float(np.mean(flat))
                self.ax_hist.axvline(
                    mean_v, color='#1b5e20', linewidth=1.0, linestyle='--',
                    label=_t(self.lang, 'mean').format(v='%.2f' % mean_v),
                )
                self.ax_hist.legend(fontsize=7, loc='upper right')
            self.ax_hist.set_title(_t(self.lang, 'elev_hist_title'), fontsize=10)
            self.ax_hist.set_xlabel(_t(self.lang, 'axis_z_m'), fontsize=8)
        else:
            self.ax_hist.set_title(_t(self.lang, 'hist_title'), fontsize=10)
            self.ax_hist.set_xlabel(_t(self.lang, 'axis_diff'), fontsize=8)
        self.ax_hist.set_ylabel(_t(self.lang, 'axis_pixel_count'), fontsize=8)
        self.ax_hist.grid(True, alpha=0.3, linestyle=':')

    def _update_sections(self):
        import numpy as np

        row = self.row_spin.value()
        col = self.col_spin.value()

        # Redraw horizontal/vertical guides on the heatmap
        if self._extent is not None and self._diff_arr is not None:
            x_min, x_max, y_min, y_max = self._extent
            n_rows, n_cols = self._diff_arr.shape
            y_pos = y_max - (row + 0.5) * (y_max - y_min) / n_rows
            x_pos = x_min + (col + 0.5) * (x_max - x_min) / n_cols

            if self._hline is not None:
                try:
                    self._hline.remove()
                except Exception:
                    pass
            if self._vline is not None:
                try:
                    self._vline.remove()
                except Exception:
                    pass
            self._hline = self.ax_heat.axhline(
                y_pos, color='#1b5e20', linewidth=1.2, linestyle='-')
            self._vline = self.ax_heat.axvline(
                x_pos, color='#4a148c', linewidth=1.2, linestyle='--')

        # ----- Longitudinal section (row across columns)
        self.ax_long.clear()
        if self._pre_arr is not None:
            xs = self._axis_coords('x')
            pre_row = self._pre_arr[row, :] if row < self._pre_arr.shape[0] else None
            post_row = None
            if self._post_arr is not None and self._post_arr.shape == self._pre_arr.shape:
                post_row = self._post_arr[row, :]
            self._plot_section(self.ax_long, xs, pre_row, post_row,
                               title=_t(self.lang, 'long_section') + f"  (row={row})")
        elif self._diff_arr is not None:
            xs = self._axis_coords('x')
            diff_row = self._diff_arr[row, :] if row < self._diff_arr.shape[0] else None
            self._plot_diff_only(self.ax_long, xs, diff_row,
                                 title=_t(self.lang, 'long_section') + f"  (row={row})")

        # ----- Transverse section (col across rows)
        self.ax_trans.clear()
        if self._pre_arr is not None:
            ys = self._axis_coords('y')
            pre_col = self._pre_arr[:, col] if col < self._pre_arr.shape[1] else None
            post_col = None
            if self._post_arr is not None and self._post_arr.shape == self._pre_arr.shape:
                post_col = self._post_arr[:, col]
            self._plot_section(self.ax_trans, ys, pre_col, post_col,
                               title=_t(self.lang, 'trans_section') + f"  (col={col})")
        elif self._diff_arr is not None:
            ys = self._axis_coords('y')
            diff_col = self._diff_arr[:, col] if col < self._diff_arr.shape[1] else None
            self._plot_diff_only(self.ax_trans, ys, diff_col,
                                 title=_t(self.lang, 'trans_section') + f"  (col={col})")

        self.canvas.draw_idle()

    def _axis_coords(self, direction):
        """Return physical coordinates (m) along the X or Y axis of the raster."""
        import numpy as np
        if self._extent is None:
            return None
        x_min, x_max, y_min, y_max = self._extent
        ref = self._pre_arr if self._pre_arr is not None else self._diff_arr
        if ref is None:
            return None
        if direction == 'x':
            return np.linspace(x_min, x_max, ref.shape[1])
        return np.linspace(y_max, y_min, ref.shape[0])

    def _plot_section(self, ax, axis, pre_row, post_row, title=''):
        import numpy as np
        if pre_row is None:
            return
        ax.plot(axis, pre_row, color='#1565c0', linewidth=1.5,
                label=_t(self.lang, 'pre'))
        if post_row is not None:
            ax.plot(axis, post_row, color='#c62828', linewidth=1.5,
                    label=_t(self.lang, 'post'))
            # Fill between the two curves (volume removed)
            above = np.where(pre_row > post_row, pre_row, post_row)
            below = np.where(pre_row > post_row, post_row, pre_row)
            ax.fill_between(axis, below, above,
                            where=~(np.isnan(above) | np.isnan(below)),
                            facecolor='#ef9a9a', alpha=0.5,
                            edgecolor='#b71c1c', linewidth=0.4,
                            label=_t(self.lang, 'fill_label'))
        ax.set_title(title, fontsize=9)
        ax.set_xlabel(_t(self.lang, 'axis_dist_m'), fontsize=8)
        ax.set_ylabel(_t(self.lang, 'axis_z_m'), fontsize=8)
        ax.grid(True, alpha=0.3, linestyle=':')
        ax.legend(fontsize=7, loc='best')

    def _plot_diff_only(self, ax, axis, diff_row, title=''):
        """When no pre/post pair is available, plot only the diff as a line."""
        import numpy as np
        if diff_row is None:
            return
        ax.plot(axis, diff_row, color='#6a1b9a', linewidth=1.5,
                label=_t(self.lang, 'axis_diff'))
        ax.axhline(0, color='#455a64', linewidth=0.6, linestyle='--')
        ax.fill_between(axis, 0, diff_row, where=diff_row > 0,
                        facecolor='#ef9a9a', alpha=0.5,
                        label=_t(self.lang, 'legend_cut'))
        ax.fill_between(axis, 0, diff_row, where=diff_row < 0,
                        facecolor='#90caf9', alpha=0.5,
                        label=_t(self.lang, 'legend_fill'))
        ax.set_title(title, fontsize=9)
        ax.set_xlabel(_t(self.lang, 'axis_dist_m'), fontsize=8)
        ax.set_ylabel(_t(self.lang, 'axis_diff'), fontsize=8)
        ax.grid(True, alpha=0.3, linestyle=':')
        ax.legend(fontsize=7, loc='best')

    def _save_png(self):
        home = os.environ.get('PYARCHINIT_HOME', os.path.expanduser('~'))
        path, _ = QFileDialog.getSaveFileName(
            self, _t(self.lang, 'save_png'),
            os.path.join(home, 'dem_section.png'),
            'PNG (*.png)')
        if not path:
            return
        try:
            self.fig.savefig(path, dpi=200, bbox_inches='tight')
            QMessageBox.information(self, 'OK', _t(self.lang, 'saved').format(path=path))
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'), str(ex))


# --------------------------------------------------------------------------- #
#                     PyVista 3D viewer (primary, native VTK)                 #
# --------------------------------------------------------------------------- #

class DemPyVista3dDialog(QDialog):
    """
    Native VTK-based 3D viewer using ``pyvista`` and ``pyvistaqt``.

    This is the highest-quality option of the four 3D backends in the
    plugin (PyVista > Plotly > Qgs3DMapCanvas > matplotlib). PyVista
    uses VTK directly, so:

      - **NaN handling is perfect** — clipped polygon edges are crisp,
        no spike artefacts
      - **Real shading / lighting** with directional + ambient lights
      - **Interactive rotation / pan / zoom** in a native Qt widget
      - **Fast** — VTK is GPU-accelerated where available
      - **Walls visible** — small vertical features are clearly
        rendered against the trench floor

    Both ``pyvista`` and ``pyvistaqt`` are listed in PyArchInit's
    ``requirements.txt`` and shipped via ``ext_libs/`` so the dialog
    is normally available out of the box.
    """

    def __init__(self, parent, dem_pre_layer, dem_post_layer=None,
                 diff_raster_path=None, lang='en'):
        super().__init__(parent)
        self.lang = lang if lang in _I18N else 'en'
        self.setWindowTitle(_t(self.lang, 'view3d_title'))
        self.resize(1100, 780)
        self.dem_pre_layer = dem_pre_layer
        self.dem_post_layer = dem_post_layer
        self.diff_raster_path = diff_raster_path
        self._pre_arr = None
        self._post_arr = None
        self._diff_arr = None
        self._extent = None
        self._plotter = None

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(4)

        try:
            import pyvista as pv  # noqa: F401
            from pyvistaqt import QtInteractor
        except Exception as ex:
            self._show_error(root,
                             f'pyvista / pyvistaqt not available: {ex}')
            return

        self._load_rasters()
        if self._pre_arr is None:
            self._show_error(root, _t(self.lang, 'no_data'))
            return

        # --- Controls row ---
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel(_t(self.lang, 'view3d_mode')))
        self.mode_combo = QComboBox()
        self.mode_combo.addItem(_t(self.lang, 'mode_pre_post'), 'prepost')
        self.mode_combo.addItem(_t(self.lang, 'mode_diff'), 'diff')
        self.mode_combo.addItem(_t(self.lang, 'mode_pre'), 'pre')
        self.mode_combo.currentIndexChanged.connect(self._rebuild)
        ctrl.addWidget(self.mode_combo)

        ctrl.addSpacing(12)
        ctrl.addWidget(QLabel(_t(self.lang, 'exag_lbl')))
        self.exag_spin = QDoubleSpinBox()
        self.exag_spin.setRange(0.1, 20.0)
        self.exag_spin.setSingleStep(0.5)
        self.exag_spin.setDecimals(1)
        self.exag_spin.setValue(2.0)
        self.exag_spin.valueChanged.connect(self._rebuild)
        ctrl.addWidget(self.exag_spin)

        ctrl.addStretch(1)

        btn_save = QPushButton(_t(self.lang, 'save_png'))
        btn_save.clicked.connect(self._save_png)
        ctrl.addWidget(btn_save)
        btn_close = QPushButton(_t(self.lang, 'close'))
        btn_close.clicked.connect(self.accept)
        ctrl.addWidget(btn_close)
        root.addLayout(ctrl)

        # --- VTK plotter ---
        self._plotter = QtInteractor(self)
        self._plotter.set_background('#1a1a2e')
        try:
            self._plotter.add_axes()
        except Exception:
            pass
        self._plotter.setSizePolicy(_sp_expanding(), _sp_expanding())
        root.addWidget(self._plotter.interactor, 1)

        self._rebuild()

    def _show_error(self, root_layout, msg):
        err = QLabel(msg)
        err.setAlignment(_align_center())
        err.setWordWrap(True)
        err.setStyleSheet('color:#c62828; padding:40px; font-size:13px;')
        root_layout.addWidget(err)
        btn = QPushButton(_t(self.lang, 'close'))
        btn.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(btn)
        root_layout.addLayout(row)

    def _load_rasters(self):
        if self.dem_pre_layer is not None:
            self._pre_arr, _, _, self._extent = _read_raster(
                self.dem_pre_layer)
        if self.dem_post_layer is not None:
            self._post_arr, _, _, _ = _read_raster(self.dem_post_layer)
        if self.diff_raster_path:
            diff_arr, _, _, diff_extent = _read_raster(self.diff_raster_path)
            self._diff_arr = diff_arr
            if self._extent is None:
                self._extent = diff_extent

    def _make_structured_grid(self, arr, exag):
        """
        Build a ``pyvista.StructuredGrid`` from a 2D elevation array.
        Cells with NaN are kept in the grid but their elevation values
        are masked so PyVista renders them as transparent.
        """
        import numpy as np
        import pyvista as pv

        n_rows, n_cols = arr.shape
        if self._extent is not None:
            x_min, x_max, y_min, y_max = self._extent
            xs = np.linspace(x_min, x_max, n_cols)
            ys = np.linspace(y_max, y_min, n_rows)
        else:
            xs = np.arange(n_cols, dtype='float64')
            ys = np.arange(n_rows, dtype='float64')

        X, Y = np.meshgrid(xs, ys)
        Z = arr.astype('float64') * exag

        grid = pv.StructuredGrid(X, Y, Z)
        # Add the elevation as a scalar field for coloring + threshold
        flat_z = Z.flatten(order='F')  # PyVista uses Fortran order
        grid['elevation'] = flat_z
        return grid

    def _rebuild(self):
        if self._plotter is None:
            return
        try:
            import numpy as np
            import pyvista as pv  # noqa: F401

            mode = self.mode_combo.currentData()
            exag = float(self.exag_spin.value())

            self._plotter.clear()
            self._plotter.set_background('#1a1a2e')
            try:
                self._plotter.add_axes()
            except Exception:
                pass

            def _add_surface(arr, cmap, opacity, scalar_name, show_bar=True):
                if arr is None:
                    return
                grid = self._make_structured_grid(arr, exag)
                # Threshold to remove cells with NaN elevation
                try:
                    valid = grid.threshold(
                        value=[float(np.nanmin(arr) * exag) - 1e6,
                               float(np.nanmax(arr) * exag) + 1e6],
                        scalars='elevation',
                    )
                    surf = valid.extract_surface()
                except Exception:
                    surf = grid.extract_surface()
                self._plotter.add_mesh(
                    surf,
                    scalars='elevation',
                    cmap=cmap,
                    opacity=opacity,
                    show_scalar_bar=show_bar,
                    scalar_bar_args={'title': scalar_name,
                                     'vertical': True} if show_bar else None,
                    smooth_shading=True,
                    specular=0.3,
                    specular_power=15,
                    ambient=0.4,
                    diffuse=0.8,
                )

            if mode == 'diff' and self._diff_arr is not None:
                _add_surface(self._diff_arr, 'RdBu_r', 1.0, 'Δ (m)')
            elif mode == 'pre' or self._post_arr is None:
                _add_surface(self._pre_arr, 'gist_earth', 1.0,
                             _t(self.lang, 'pre'))
            else:
                # Pre + Post overlay
                _add_surface(self._pre_arr, 'gist_earth', 0.85,
                             _t(self.lang, 'pre'))
                if self._post_arr is not None:
                    _add_surface(self._post_arr, 'autumn', 0.7,
                                 _t(self.lang, 'post'))

            # Lighting
            try:
                self._plotter.enable_eye_dome_lighting()
            except Exception:
                pass
            self._plotter.reset_camera()
            self._plotter.camera_position = 'iso'
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'),
                                _t(self.lang, 'render_failed').format(err=ex))

    def _save_png(self):
        home = os.environ.get('PYARCHINIT_HOME', os.path.expanduser('~'))
        path, _ = QFileDialog.getSaveFileName(
            self, _t(self.lang, 'save_png'),
            os.path.join(home, 'dem_3d.png'),
            'PNG (*.png)')
        if not path:
            return
        try:
            self._plotter.screenshot(path)
            QMessageBox.information(self, 'OK', _t(self.lang, 'saved').format(path=path))
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'), str(ex))

    def closeEvent(self, event):
        try:
            if self._plotter is not None:
                self._plotter.close()
        except Exception:
            pass
        super().closeEvent(event)


# --------------------------------------------------------------------------- #
#                     Plotly 3D viewer (primary, QWebEngineView)              #
# --------------------------------------------------------------------------- #

def _import_qt_webengine():
    """Return a QWebEngineView class compatible with Qt5 / Qt6, or None."""
    for mod_name in (
        'qgis.PyQt.QtWebEngineWidgets',
        'PyQt5.QtWebEngineWidgets',
        'PyQt6.QtWebEngineWidgets',
    ):
        try:
            mod = __import__(mod_name, fromlist=['QWebEngineView'])
            return getattr(mod, 'QWebEngineView')
        except Exception:
            continue
    return None


class DemPlotly3dDialog(QDialog):
    """
    Plotly-based 3D viewer, rendered inside a ``QWebEngineView``.

    Uses ``plotly.graph_objects.Surface`` which handles NaN cells
    transparently — no more vertical "spike" artefacts at the clip
    polygon edges that the matplotlib ``plot_surface`` path produces.
    The scene has directional lighting, hover tooltips with the real
    elevation values and interactive rotation / pan / zoom.

    If Plotly is not installed the dialog shows a clear message so
    the caller can fall back to :class:`DemMatplotlib3dDialog`.
    """

    def __init__(self, parent, dem_pre_layer, dem_post_layer=None,
                 diff_raster_path=None, lang='en'):
        super().__init__(parent)
        self.lang = lang if lang in _I18N else 'en'
        self.setWindowTitle(_t(self.lang, 'view3d_title'))
        self.resize(1100, 780)
        self.dem_pre_layer = dem_pre_layer
        self.dem_post_layer = dem_post_layer
        self.diff_raster_path = diff_raster_path
        self._pre_arr = None
        self._post_arr = None
        self._diff_arr = None
        self._extent = None
        self._html = None

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(4)

        # --- Dependency checks ---
        try:
            import plotly.graph_objects as go  # noqa: F401
        except Exception:
            self._show_error(root,
                             'plotly not installed. Run '
                             '"pip install plotly" or use the '
                             'matplotlib 3D fallback.')
            return

        WebView = _import_qt_webengine()
        if WebView is None:
            self._show_error(root,
                             'QWebEngineView not available. '
                             'Using the matplotlib 3D fallback.')
            return

        self._load_rasters()
        if self._pre_arr is None:
            self._show_error(root, _t(self.lang, 'no_data'))
            return

        # --- Controls row ---
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel(_t(self.lang, 'view3d_mode')))
        self.mode_combo = QComboBox()
        self.mode_combo.addItem(_t(self.lang, 'mode_pre_post'), 'prepost')
        self.mode_combo.addItem(_t(self.lang, 'mode_diff'), 'diff')
        self.mode_combo.addItem(_t(self.lang, 'mode_pre'), 'pre')
        self.mode_combo.currentIndexChanged.connect(self._rebuild)
        ctrl.addWidget(self.mode_combo)
        ctrl.addSpacing(12)
        ctrl.addWidget(QLabel(_t(self.lang, 'exag_lbl')))
        self.exag_spin = QDoubleSpinBox()
        self.exag_spin.setRange(0.1, 20.0)
        self.exag_spin.setSingleStep(0.5)
        self.exag_spin.setDecimals(1)
        self.exag_spin.setValue(2.0)
        self.exag_spin.valueChanged.connect(self._rebuild)
        ctrl.addWidget(self.exag_spin)
        ctrl.addStretch(1)
        btn_save = QPushButton(_t(self.lang, 'save_png'))
        btn_save.setText(btn_save.text().replace('PNG', 'HTML'))
        btn_save.clicked.connect(self._save_html)
        ctrl.addWidget(btn_save)
        btn_close = QPushButton(_t(self.lang, 'close'))
        btn_close.clicked.connect(self.accept)
        ctrl.addWidget(btn_close)
        root.addLayout(ctrl)

        # --- Web view ---
        self.web_view = WebView(self)
        self.web_view.setSizePolicy(_sp_expanding(), _sp_expanding())
        self.web_view.setMinimumHeight(580)
        root.addWidget(self.web_view, 1)

        self._rebuild()

    def _show_error(self, root_layout, msg):
        err = QLabel(msg)
        err.setAlignment(_align_center())
        err.setWordWrap(True)
        err.setStyleSheet('color:#c62828; padding:40px; font-size:13px;')
        root_layout.addWidget(err)
        btn = QPushButton(_t(self.lang, 'close'))
        btn.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(btn)
        root_layout.addLayout(row)

    def _load_rasters(self):
        if self.dem_pre_layer is not None:
            self._pre_arr, _, _, self._extent = _read_raster(
                self.dem_pre_layer)
        if self.dem_post_layer is not None:
            self._post_arr, _, _, _ = _read_raster(self.dem_post_layer)
        if self.diff_raster_path:
            diff_arr, _, _, diff_extent = _read_raster(self.diff_raster_path)
            self._diff_arr = diff_arr
            if self._extent is None:
                self._extent = diff_extent

    # ---------- scene construction ----------

    def _meshgrid_axes(self, arr):
        import numpy as np
        n_rows, n_cols = arr.shape
        if self._extent is None:
            return (np.arange(n_cols, dtype='float64'),
                    np.arange(n_rows, dtype='float64'))
        x_min, x_max, y_min, y_max = self._extent
        xs = np.linspace(x_min, x_max, n_cols)
        ys = np.linspace(y_max, y_min, n_rows)
        return xs, ys

    def _downsample(self, arr, max_cells=60000):
        """Return a coarser array if arr exceeds ``max_cells`` cells."""
        import math
        import numpy as np
        if arr is None:
            return None, 1
        n = arr.size
        if n <= max_cells:
            return arr, 1
        factor = int(math.ceil(math.sqrt(n / float(max_cells))))
        return arr[::factor, ::factor], factor

    def _rebuild(self):
        try:
            import numpy as np
            import plotly.graph_objects as go
        except Exception:
            return

        mode = self.mode_combo.currentData()
        exag = float(self.exag_spin.value())

        fig = go.Figure()
        title = ''

        if mode == 'diff' and self._diff_arr is not None:
            arr, factor = self._downsample(self._diff_arr)
            xs, ys = self._meshgrid_axes(arr)
            z = arr * exag
            fig.add_trace(go.Surface(
                x=xs, y=ys, z=z,
                colorscale='RdBu_r',
                cmid=0,
                name=_t(self.lang, 'heat_title'),
                showscale=True,
                lighting=dict(ambient=0.55, diffuse=0.8, specular=0.15,
                              roughness=0.5, fresnel=0.1),
                lightposition=dict(x=100, y=200, z=0),
                connectgaps=False,
                hovertemplate='X %{x:.2f}<br>Y %{y:.2f}<br>'
                              'Δ %{z:.3f} m<extra></extra>',
            ))
            title = _t(self.lang, 'heat_title')
        elif mode == 'pre' or self._post_arr is None:
            arr, factor = self._downsample(self._pre_arr)
            xs, ys = self._meshgrid_axes(arr)
            z = arr * exag
            fig.add_trace(go.Surface(
                x=xs, y=ys, z=z,
                colorscale='Earth',
                name=_t(self.lang, 'pre'),
                showscale=True,
                lighting=dict(ambient=0.55, diffuse=0.85, specular=0.2,
                              roughness=0.5, fresnel=0.15),
                lightposition=dict(x=100, y=200, z=0),
                connectgaps=False,
                hovertemplate='X %{x:.2f}<br>Y %{y:.2f}<br>'
                              'Z %{z:.3f} m<extra></extra>',
            ))
            title = _t(self.lang, 'pre')
        else:
            # Pre + Post overlay — use two Surface traces
            pre, factor = self._downsample(self._pre_arr)
            xs, ys = self._meshgrid_axes(pre)
            fig.add_trace(go.Surface(
                x=xs, y=ys, z=pre * exag,
                colorscale='Earth', opacity=0.85, showscale=True,
                colorbar=dict(title=_t(self.lang, 'pre'), x=1.02, len=0.45,
                              y=0.78),
                name=_t(self.lang, 'pre'),
                lighting=dict(ambient=0.55, diffuse=0.85, specular=0.2,
                              roughness=0.5, fresnel=0.15),
                lightposition=dict(x=100, y=200, z=0),
                connectgaps=False,
                hovertemplate='PRE<br>X %{x:.2f}<br>Y %{y:.2f}<br>'
                              'Z %{z:.3f} m<extra></extra>',
            ))
            if self._post_arr is not None:
                post_small = self._post_arr[::factor, ::factor]
                if post_small.shape == pre.shape:
                    fig.add_trace(go.Surface(
                        x=xs, y=ys, z=post_small * exag,
                        colorscale='YlOrRd', opacity=0.7, showscale=True,
                        colorbar=dict(title=_t(self.lang, 'post'),
                                      x=1.13, len=0.45, y=0.26),
                        name=_t(self.lang, 'post'),
                        lighting=dict(ambient=0.55, diffuse=0.85,
                                      specular=0.2, roughness=0.5,
                                      fresnel=0.15),
                        lightposition=dict(x=100, y=200, z=0),
                        connectgaps=False,
                        hovertemplate='POST<br>X %{x:.2f}<br>Y %{y:.2f}<br>'
                                      'Z %{z:.3f} m<extra></extra>',
                    ))
            title = f"{_t(self.lang, 'pre')} + {_t(self.lang, 'post')}"

        fig.update_layout(
            title=dict(text=title, x=0.5, xanchor='center', font=dict(size=13)),
            margin=dict(l=0, r=0, t=36, b=0),
            paper_bgcolor='#eceff1',
            scene=dict(
                xaxis=dict(title='X (m)', backgroundcolor='#f5f5f5',
                           gridcolor='#bdbdbd', showbackground=True),
                yaxis=dict(title='Y (m)', backgroundcolor='#f5f5f5',
                           gridcolor='#bdbdbd', showbackground=True),
                zaxis=dict(title=_t(self.lang, 'axis_z_m'),
                           backgroundcolor='#f5f5f5',
                           gridcolor='#bdbdbd', showbackground=True),
                aspectmode='data',
                camera=dict(
                    up=dict(x=0, y=0, z=1),
                    eye=dict(x=1.5, y=-1.5, z=1.2),
                ),
            ),
        )

        self._html = fig.to_html(
            include_plotlyjs='cdn',
            full_html=True,
            config={'displayModeBar': True, 'responsive': True},
        )
        # Inject a viewport meta + body style so the plot fills the widget
        self._html = self._html.replace(
            '<head>',
            '<head><meta name="viewport" '
            'content="width=device-width, initial-scale=1">'
            '<style>html,body{margin:0;padding:0;height:100%;overflow:hidden;}'
            '.plotly-graph-div{width:100%!important;height:100%!important;}'
            '</style>',
        )
        self.web_view.setHtml(self._html)

    def _save_html(self):
        home = os.environ.get('PYARCHINIT_HOME', os.path.expanduser('~'))
        path, _ = QFileDialog.getSaveFileName(
            self, _t(self.lang, 'save_png'),
            os.path.join(home, 'dem_3d.html'),
            'HTML (*.html)')
        if not path:
            return
        if not self._html:
            return
        try:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(self._html)
            QMessageBox.information(self, 'OK', _t(self.lang, 'saved').format(path=path))
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'), str(ex))


# --------------------------------------------------------------------------- #
#                 Matplotlib 3D surface fallback viewer                       #
# --------------------------------------------------------------------------- #

class DemMatplotlib3dDialog(QDialog):
    """
    Fallback 3D viewer based on ``mpl_toolkits.mplot3d``. Always works
    (matplotlib is bundled with the plugin) but provides a lower-quality
    view than the native Qgs3DMapCanvas.
    """

    def __init__(self, parent, dem_pre_layer, dem_post_layer=None,
                 diff_raster_path=None, lang='en'):
        super().__init__(parent)
        self.lang = lang if lang in _I18N else 'en'
        self.setWindowTitle(_t(self.lang, 'view3d_title'))
        self.resize(1000, 740)
        self.dem_pre_layer = dem_pre_layer
        self.dem_post_layer = dem_post_layer
        self.diff_raster_path = diff_raster_path

        self._pre_arr = None
        self._post_arr = None
        self._diff_arr = None
        self._extent = None

        root = QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(4)

        try:
            from matplotlib.figure import Figure  # noqa: F401
            from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
            FigureCanvas, NavigationToolbar = _import_qt_figure_canvas()
        except Exception:
            err = QLabel(_t(self.lang, 'no_mpl'))
            err.setStyleSheet('color:#c62828; padding:40px;')
            err.setAlignment(_align_center())
            root.addWidget(err)
            return

        self._load_rasters()
        if self._pre_arr is None:
            err = QLabel(_t(self.lang, 'no_data'))
            err.setStyleSheet('color:#c62828; padding:40px;')
            err.setAlignment(_align_center())
            root.addWidget(err)
            return

        from matplotlib.figure import Figure
        self.fig = Figure(figsize=(10, 7), tight_layout=True)
        self.ax = self.fig.add_subplot(111, projection='3d')
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(_sp_expanding(), _sp_expanding())

        # Controls
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel(_t(self.lang, 'view3d_mode')))
        self.mode_combo = QComboBox()
        self.mode_combo.addItem(_t(self.lang, 'mode_pre_post'), 'prepost')
        self.mode_combo.addItem(_t(self.lang, 'mode_diff'), 'diff')
        self.mode_combo.addItem(_t(self.lang, 'mode_pre'), 'pre')
        self.mode_combo.currentIndexChanged.connect(self._redraw)
        ctrl.addWidget(self.mode_combo)

        ctrl.addSpacing(12)
        ctrl.addWidget(QLabel(_t(self.lang, 'exag_lbl')))
        self.exag_spin = QDoubleSpinBox()
        self.exag_spin.setRange(0.1, 20.0)
        self.exag_spin.setSingleStep(0.5)
        self.exag_spin.setDecimals(1)
        self.exag_spin.setValue(2.0)
        self.exag_spin.valueChanged.connect(self._redraw)
        ctrl.addWidget(self.exag_spin)
        ctrl.addStretch(1)

        btn_save = QPushButton(_t(self.lang, 'save_png'))
        btn_save.clicked.connect(self._save_png)
        ctrl.addWidget(btn_save)
        btn_close = QPushButton(_t(self.lang, 'close'))
        btn_close.clicked.connect(self.accept)
        ctrl.addWidget(btn_close)

        toolbar = NavigationToolbar(self.canvas, self)
        root.addWidget(toolbar)
        root.addWidget(self.canvas, 1)
        root.addLayout(ctrl)

        self._redraw()

    def _load_rasters(self):
        if self.dem_pre_layer is not None:
            self._pre_arr, _, _, self._extent = _read_raster(self.dem_pre_layer)
        if self.dem_post_layer is not None:
            self._post_arr, _, _, _ = _read_raster(self.dem_post_layer)
        if self.diff_raster_path:
            diff_arr, _, _, diff_extent = _read_raster(self.diff_raster_path)
            self._diff_arr = diff_arr
            if self._extent is None:
                self._extent = diff_extent

    def _downsample(self, arr, max_cells=20000):
        """Return a coarser array keeping at most ``max_cells`` cells."""
        import numpy as np
        if arr is None:
            return None, 1
        n_rows, n_cols = arr.shape
        cells = n_rows * n_cols
        if cells <= max_cells:
            return arr, 1
        import math
        factor = int(math.ceil(math.sqrt(cells / float(max_cells))))
        return arr[::factor, ::factor], factor

    def _meshgrid(self, arr_shape, factor):
        import numpy as np
        if self._extent is None:
            n_rows, n_cols = arr_shape
            return np.meshgrid(np.arange(n_cols), np.arange(n_rows))
        x_min, x_max, y_min, y_max = self._extent
        n_rows, n_cols = arr_shape
        xs = np.linspace(x_min, x_max, n_cols)
        ys = np.linspace(y_max, y_min, n_rows)
        return np.meshgrid(xs, ys)

    def _redraw(self):
        try:
            import numpy as np
            mode = self.mode_combo.currentData()
            exag = float(self.exag_spin.value())
            self.ax.clear()

            def _clean(arr):
                """Return a copy with NaN kept (matplotlib skips NaN in
                plot_surface) and an autoscale-friendly version for
                setting the z axis limits."""
                return np.where(np.isfinite(arr), arr, np.nan)

            def _zlim(arr):
                """Tight z limits so small vertical features (walls,
                trench bottoms) are not visually flattened by the auto
                aspect."""
                valid = arr[np.isfinite(arr)]
                if valid.size == 0:
                    return None
                mn, mx = float(valid.min()), float(valid.max())
                if mx - mn < 0.5:
                    mid = (mn + mx) / 2
                    mn, mx = mid - 0.25, mid + 0.25
                pad = (mx - mn) * 0.05
                return (mn - pad) * exag, (mx + pad) * exag

            if mode == 'diff' and self._diff_arr is not None:
                arr, factor = self._downsample(self._diff_arr)
                arr = _clean(arr)
                X, Y = self._meshgrid(arr.shape, factor)
                Z = arr * exag
                self.ax.plot_surface(
                    X, Y, Z, cmap='RdBu_r', linewidth=0,
                    antialiased=True, rstride=1, cstride=1,
                    vmin=-np.nanmax(np.abs(arr)),
                    vmax=np.nanmax(np.abs(arr)),
                )
                zl = _zlim(arr)
                if zl:
                    self.ax.set_zlim(*zl)
                self.ax.set_title(_t(self.lang, 'heat_title'), fontsize=10)
            elif mode == 'pre' or self._post_arr is None:
                arr, factor = self._downsample(self._pre_arr)
                arr = _clean(arr)
                X, Y = self._meshgrid(arr.shape, factor)
                Z = arr * exag
                self.ax.plot_surface(
                    X, Y, Z, cmap='terrain',
                    linewidth=0, antialiased=True,
                    rstride=1, cstride=1)
                zl = _zlim(arr)
                if zl:
                    self.ax.set_zlim(*zl)
                self.ax.set_title(_t(self.lang, 'pre'), fontsize=10)
            else:
                # Pre + Post overlay
                pre, factor = self._downsample(self._pre_arr)
                pre = _clean(pre)
                X, Y = self._meshgrid(pre.shape, factor)
                self.ax.plot_surface(
                    X, Y, pre * exag, cmap='terrain', alpha=0.70,
                    linewidth=0, antialiased=True, rstride=1, cstride=1)
                post_clean = None
                if self._post_arr is not None:
                    post_small = self._post_arr[::factor, ::factor]
                    if post_small.shape == pre.shape:
                        post_clean = _clean(post_small)
                        self.ax.plot_surface(
                            X, Y, post_clean * exag, cmap='YlOrRd',
                            alpha=0.55,
                            linewidth=0, antialiased=True,
                            rstride=1, cstride=1)
                # Tight z-limits: use union of pre and post
                stacked = pre if post_clean is None else np.vstack(
                    [pre[np.isfinite(pre)],
                     post_clean[np.isfinite(post_clean)]])
                try:
                    zl = _zlim(stacked)
                    if zl:
                        self.ax.set_zlim(*zl)
                except Exception:
                    pass
                self.ax.set_title(
                    f"{_t(self.lang, 'pre')} + {_t(self.lang, 'post')}",
                    fontsize=10)

            self.ax.set_xlabel('X (m)', fontsize=8)
            self.ax.set_ylabel('Y (m)', fontsize=8)
            self.ax.set_zlabel(_t(self.lang, 'axis_z_m'), fontsize=8)
            self.canvas.draw_idle()
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'),
                                _t(self.lang, 'render_failed').format(err=ex))

    def _save_png(self):
        home = os.environ.get('PYARCHINIT_HOME', os.path.expanduser('~'))
        path, _ = QFileDialog.getSaveFileName(
            self, _t(self.lang, 'save_png'),
            os.path.join(home, 'dem_3d.png'),
            'PNG (*.png)')
        if not path:
            return
        try:
            self.fig.savefig(path, dpi=200, bbox_inches='tight')
            QMessageBox.information(self, 'OK', _t(self.lang, 'saved').format(path=path))
        except Exception as ex:
            QMessageBox.warning(self, _t(self.lang, 'error'), str(ex))
