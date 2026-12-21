# -*- coding: utf-8 -*-
"""
Tutorial Viewer Dialog for PyArchInit
Displays built-in tutorials and documentation with multilingual support
"""

import os
import re
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QTextBrowser, QSplitter, QLineEdit, QPushButton, QLabel, QFrame,
    QComboBox, QStackedWidget
)
from qgis.PyQt.QtCore import Qt, QSize, QUrl
from qgis.PyQt.QtGui import QIcon, QFont

from qgis.core import QgsMessageLog, Qgis

def _log_info(msg):
    QgsMessageLog.logMessage(str(msg), 'TutorialViewer', Qgis.MessageLevel.Info)

# Web view import for animation playback — prefer QtWebKit (bundled with QGIS),
# fall back to QtWebEngine, then graceful degradation to system browser.
HAS_WEB_VIEW = False
_WebViewClass = None
_USE_WEBKIT = False
_QWebSettings = None

# Try QtWebKit first (available in most QGIS installations via qgis.PyQt)
try:
    from qgis.PyQt.QtWebKitWidgets import QWebView as _WebViewClass
    from qgis.PyQt.QtWebKit import QWebSettings as _QWebSettings
    HAS_WEB_VIEW = True
    _USE_WEBKIT = True
    _log_info("QWebView (QtWebKit) available — animation embedding enabled")
except (ImportError, AttributeError, RuntimeError):
    pass

# Fall back to QtWebEngine if QtWebKit not available
if not HAS_WEB_VIEW:
    try:
        from qgis.PyQt.QtWebEngineWidgets import QWebEngineView as _WebViewClass
        HAS_WEB_VIEW = True
        _log_info("QWebEngineView available — animation embedding enabled")
    except (ImportError, AttributeError, RuntimeError):
        pass

if not HAS_WEB_VIEW:
    _log_info("No web view available (QtWebKit/QtWebEngine) — animations will open in system browser")

from qgis.core import QgsSettings
from modules.utility.pyarchinit_theme_manager import ThemeManager
from modules.utility.tutorial_links import add_heading_anchors, follow_link, scroll_to_anchor
from modules.utility.tutorials_registry import TUTORIALS


class TutorialViewerDialog(QDialog):
    """Dialog for viewing PyArchInit tutorials with multilingual support"""

    # Supported languages
    SUPPORTED_LANGUAGES = {
        'it': 'Italiano',
        'en': 'English',
        'de': 'Deutsch',
        'fr': 'Français',
        'es': 'Español',
        'ar': 'العربية',
        'ca': 'Català',
        'ro': 'Română',
        'pt': 'Português',
        'el': 'Ελληνικά',
        'pl': 'Polski'
    }

    # Tutorial metadata per language - (filename, title, description)
    # l'elenco dei tutorial sta in modules/utility/tutorials_registry.py,
    # condiviso con il pannello laterale
    TUTORIALS_METADATA = TUTORIALS

    # UI Labels per language
    UI_LABELS = {
        'it': {
            'window_title': 'PyArchInit - Tutorial e Documentazione',
            'search': 'Cerca:',
            'search_placeholder': 'Cerca nei tutorial...',
            'available': 'Tutorial Disponibili:',
            'content': 'Contenuto:',
            'close': 'Chiudi',
            'back': 'Indietro',
            'language': 'Lingua:',
            'not_available': 'Tutorial non disponibile',
            'file_not_found': 'Il file non è stato trovato.',
            'path': 'Percorso',
            'load_error': 'Errore nel caricamento',
            'error_loading': 'Si è verificato un errore nel caricamento del tutorial:',
        },
        'en': {
            'window_title': 'PyArchInit - Tutorials & Documentation',
            'search': 'Search:',
            'search_placeholder': 'Search tutorials...',
            'available': 'Available Tutorials:',
            'content': 'Content:',
            'close': 'Close',
            'back': 'Back',
            'language': 'Language:',
            'not_available': 'Tutorial not available',
            'file_not_found': 'The file was not found.',
            'path': 'Path',
            'load_error': 'Loading error',
            'error_loading': 'An error occurred while loading the tutorial:',
        },
        'de': {
            'window_title': 'PyArchInit - Tutorials & Dokumentation',
            'search': 'Suchen:',
            'search_placeholder': 'Tutorials durchsuchen...',
            'available': 'Verfügbare Tutorials:',
            'content': 'Inhalt:',
            'close': 'Schließen',
            'back': 'Zurück',
            'language': 'Sprache:',
            'not_available': 'Tutorial nicht verfügbar',
            'file_not_found': 'Die Datei wurde nicht gefunden.',
            'path': 'Pfad',
            'load_error': 'Ladefehler',
            'error_loading': 'Beim Laden des Tutorials ist ein Fehler aufgetreten:',
        },
        'fr': {
            'window_title': 'PyArchInit - Tutoriels & Documentation',
            'search': 'Rechercher:',
            'search_placeholder': 'Rechercher dans les tutoriels...',
            'available': 'Tutoriels Disponibles:',
            'content': 'Contenu:',
            'close': 'Fermer',
            'back': 'Retour',
            'language': 'Langue:',
            'not_available': 'Tutoriel non disponible',
            'file_not_found': 'Le fichier n\'a pas été trouvé.',
            'path': 'Chemin',
            'load_error': 'Erreur de chargement',
            'error_loading': 'Une erreur s\'est produite lors du chargement du tutoriel:',
        },
        'es': {
            'window_title': 'PyArchInit - Tutoriales y Documentación',
            'search': 'Buscar:',
            'search_placeholder': 'Buscar en tutoriales...',
            'available': 'Tutoriales Disponibles:',
            'content': 'Contenido:',
            'close': 'Cerrar',
            'back': 'Atrás',
            'language': 'Idioma:',
            'not_available': 'Tutorial no disponible',
            'file_not_found': 'El archivo no fue encontrado.',
            'path': 'Ruta',
            'load_error': 'Error de carga',
            'error_loading': 'Se produjo un error al cargar el tutorial:',
        },
        'ar': {
            'window_title': 'PyArchInit - الدروس والتوثيق',
            'search': 'بحث:',
            'search_placeholder': 'البحث في الدروس...',
            'available': 'الدروس المتاحة:',
            'content': 'المحتوى:',
            'close': 'إغلاق',
            'back': 'رجوع',
            'language': 'اللغة:',
            'not_available': 'الدرس غير متاح',
            'file_not_found': 'لم يتم العثور على الملف.',
            'path': 'المسار',
            'load_error': 'خطأ في التحميل',
            'error_loading': 'حدث خطأ أثناء تحميل الدرس:',
        },
        'ca': {
            'window_title': 'PyArchInit - Tutorials i Documentació',
            'search': 'Cercar:',
            'search_placeholder': 'Cercar en tutorials...',
            'available': 'Tutorials Disponibles:',
            'content': 'Contingut:',
            'close': 'Tancar',
            'back': 'Enrere',
            'language': 'Idioma:',
            'not_available': 'Tutorial no disponible',
            'file_not_found': 'El fitxer no s\'ha trobat.',
            'path': 'Camí',
            'load_error': 'Error de càrrega',
            'error_loading': 'S\'ha produït un error en carregar el tutorial:',
        },
        'el': {
            'window_title': 'PyArchInit - Οδηγοί & Τεκμηρίωση',
            'search': 'Αναζήτηση:',
            'search_placeholder': 'Αναζήτηση στους οδηγούς...',
            'available': 'Διαθέσιμοι Οδηγοί:',
            'content': 'Περιεχόμενο:',
            'close': 'Κλείσιμο',
            'back': 'Πίσω',
            'language': 'Γλώσσα:',
            'not_available': 'Ο οδηγός δεν είναι διαθέσιμος',
            'file_not_found': 'Το αρχείο δεν βρέθηκε.',
            'path': 'Διαδρομή',
            'load_error': 'Σφάλμα φόρτωσης',
            'error_loading': 'Παρουσιάστηκε σφάλμα κατά τη φόρτωση του οδηγού:',
        },
        'pl': {
            'window_title': 'PyArchInit - Samouczki i dokumentacja',
            'search': 'Szukaj:',
            'search_placeholder': 'Szukaj w samouczkach...',
            'available': 'Dostępne samouczki:',
            'content': 'Treść:',
            'close': 'Zamknij',
            'back': 'Wstecz',
            'language': 'Język:',
            'not_available': 'Samouczek niedostępny',
            'file_not_found': 'Nie znaleziono pliku.',
            'path': 'Ścieżka',
            'load_error': 'Błąd wczytywania',
            'error_loading': 'Wystąpił błąd podczas wczytywania samouczka:',
        },
    }

    def __init__(self, parent=None):
        super().__init__(parent)

        # Detect QGIS language
        self.current_lang = self.detect_language()
        self.labels = self.UI_LABELS.get(self.current_lang, self.UI_LABELS['it'])

        self.setWindowTitle(self.labels['window_title'])
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)

        # Get tutorials path
        self.plugin_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.tutorials_base_path = os.path.join(self.plugin_path, "docs", "tutorials")

        self.setup_ui()
        self.load_tutorial_list()

        # Theme support
        self.theme_toggle_btn = ThemeManager.add_theme_toggle_to_form(self)
        # Also reload HTML content on theme toggle to update inner CSS
        self.theme_toggle_btn.clicked.connect(self._on_theme_toggled)
        ThemeManager.apply_theme(self)

        # Select first tutorial by default
        if self.tutorial_list.count() > 0:
            self.tutorial_list.setCurrentRow(0)

    def detect_language(self):
        """Detect QGIS locale and return language code"""
        locale = QgsSettings().value("locale/userLocale", "it", type=str)[:2]
        if locale in self.SUPPORTED_LANGUAGES:
            return locale
        return 'it'  # Default to Italian

    def _on_theme_toggled(self):
        """Reload current tutorial content to apply new theme CSS"""
        current = self.tutorial_list.currentItem()
        if current:
            self.on_tutorial_selected(current, None)

    def get_tutorials_path(self, lang=None):
        """Get the tutorials path for a specific language"""
        if lang is None:
            lang = self.current_lang
        return os.path.join(self.tutorials_base_path, lang)

    def setup_ui(self):
        """Setup the dialog UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(8)

        # Top bar with search and language selector
        top_layout = QHBoxLayout()

        # Search bar
        search_label = QLabel(self.labels['search'])
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText(self.labels['search_placeholder'])
        self.search_edit.textChanged.connect(self.filter_tutorials)
        top_layout.addWidget(search_label)
        top_layout.addWidget(self.search_edit, 1)

        top_layout.addSpacing(20)

        # Language selector
        lang_label = QLabel(self.labels['language'])
        self.lang_combo = QComboBox()
        for code, name in self.SUPPORTED_LANGUAGES.items():
            self.lang_combo.addItem(name, code)
        # Set current language
        index = self.lang_combo.findData(self.current_lang)
        if index >= 0:
            self.lang_combo.setCurrentIndex(index)
        self.lang_combo.currentIndexChanged.connect(self.on_language_changed)
        top_layout.addWidget(lang_label)
        top_layout.addWidget(self.lang_combo)

        main_layout.addLayout(top_layout)

        # Splitter for list and content
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Left panel - Tutorial list
        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(0, 0, 0, 0)

        self.list_label = QLabel(self.labels['available'])
        self.list_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        left_layout.addWidget(self.list_label)

        self.tutorial_list = QListWidget()
        self.tutorial_list.setMinimumWidth(280)
        self.tutorial_list.currentItemChanged.connect(self.on_tutorial_selected)
        left_layout.addWidget(self.tutorial_list)

        splitter.addWidget(left_frame)

        # Right panel - Content viewer
        right_frame = QFrame()
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(0, 0, 0, 0)

        self.content_label = QLabel(self.labels['content'])
        self.content_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        right_layout.addWidget(self.content_label)

        # Back button (hidden by default, shown when viewing an animation)
        self.back_button = QPushButton(self.labels.get('back', 'Back'))
        self.back_button.setVisible(False)
        self.back_button.clicked.connect(self._on_back_clicked)
        right_layout.addWidget(self.back_button)

        # QStackedWidget: page 0 = QTextBrowser (markdown), page 1 = QWebEngineView (animations)
        self.content_stack = QStackedWidget()

        # Page 0: QTextBrowser — always used for markdown rendering
        self.content_browser = QTextBrowser()
        self.content_browser.setOpenExternalLinks(False)
        self.content_browser.setOpenLinks(False)
        self.content_browser.anchorClicked.connect(self._on_link_clicked)
        self.content_browser.setMouseTracking(True)
        self.content_browser.viewport().setMouseTracking(True)
        self.content_browser.viewport().installEventFilter(self)
        self.content_browser.setStyleSheet("")
        self.use_webengine = False  # markdown always via QTextBrowser
        self._hover_popup = None
        self._image_cache = {}
        self._figure_images = []
        self._thumb_to_full = {}
        self.current_tutorial_dir = None
        self._last_hover_path = None
        self._hover_timer = None
        self.content_stack.addWidget(self.content_browser)  # index 0

        # Page 1: QWebEngineView — for HTML5 animation files (if available)
        self.animation_viewer = None
        if HAS_WEB_VIEW:
            self.animation_viewer = _WebViewClass()
            # Enable JavaScript and local file access for HTML5 animations
            if _USE_WEBKIT and _QWebSettings:
                ws = self.animation_viewer.settings()
                ws.setAttribute(_QWebSettings.JavascriptEnabled, True)
                ws.setAttribute(_QWebSettings.LocalContentCanAccessFileUrls, True)
                ws.setAttribute(_QWebSettings.DeveloperExtrasEnabled, True)
            self.content_stack.addWidget(self.animation_viewer)  # index 1
            self.animation_viewer.installEventFilter(self)
            _log_info("Animation viewer ready as stack page 1")
        else:
            _log_info("No QWebEngineView — animation links will fall back to system browser")

        self.content_stack.setCurrentIndex(0)
        right_layout.addWidget(self.content_stack)

        splitter.addWidget(right_frame)

        # Set splitter sizes (30% list, 70% content)
        splitter.setSizes([300, 700])

        main_layout.addWidget(splitter)

        # Footer with buttons
        footer_layout = QHBoxLayout()
        footer_layout.addStretch()

        close_button = QPushButton(self.labels['close'])
        close_button.clicked.connect(self.close)
        footer_layout.addWidget(close_button)

        main_layout.addLayout(footer_layout)

    def eventFilter(self, obj, event):
        """Handle mouse events for image hover popup"""
        from qgis.PyQt.QtCore import QEvent

        if obj == self.content_browser.viewport():
            if event.type() == QEvent.Type.MouseMove:
                self.handle_mouse_move(event)
            elif event.type() == QEvent.Type.Leave:
                self.hide_hover_popup()
            elif event.type() == QEvent.Type.MouseButtonPress:
                # Handle click on figure thumbnail
                img_path = self.get_figure_at_position(event.pos())
                if img_path:
                    self.hide_hover_popup()  # Hide hover popup before showing dialog
                    self.show_image_dialog(img_path)
                    return True  # Consume the event

        return super().eventFilter(obj, event)

    def _on_link_clicked(self, url):
        """Handle link clicks in QTextBrowser: '#...' scrolls to that
        paragraph, another tutorial (.md) opens here at its paragraph,
        animations (.html) in the embedded viewer, other files and web pages
        in the system (modules/utility/tutorial_links.py). Before, every
        other link went to the web browser — on Windows never to the
        chapter or paragraph clicked."""
        kind = follow_link(url.toString(), self.current_tutorial_dir, self.content_browser,
                           open_tutorial=self._open_linked_tutorial,
                           open_animation=self._load_animation if self.animation_viewer is not None else None)
        if kind == 'missing':
            _log_info("Tutorial link target not found: {}".format(url.toString()))

    def _open_linked_tutorial(self, path, fragment):
        """Show another tutorial (picked in the list when it is there) and
        scroll to the paragraph of the link."""
        from qgis.PyQt.QtCore import QTimer
        name = os.path.basename(path)
        for row in range(self.tutorial_list.count()):
            item = self.tutorial_list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == name:
                self.tutorial_list.setCurrentItem(item)
                break
        else:
            self.load_tutorial_content(path)
        if fragment:
            QTimer.singleShot(0, lambda: scroll_to_anchor(self.content_browser, fragment))

    def _load_animation(self, file_path):
        """Load a local HTML animation file into the embedded QWebView."""
        _log_info("Loading animation: {}".format(file_path))
        self.back_button.setVisible(True)
        self._current_animation_path = file_path
        self.animation_viewer.setUrl(QUrl.fromLocalFile(file_path))
        self.content_stack.setCurrentIndex(1)

    def _on_back_clicked(self):
        """Go back to the current tutorial from an animation view."""
        self.back_button.setVisible(False)
        self.content_stack.setCurrentIndex(0)
        self._current_animation_path = None
        if self.animation_viewer is not None:
            self.animation_viewer.setUrl(QUrl('about:blank'))

    def get_figure_at_position(self, pos):
        """Check if position is over a figure thumbnail and return image path"""
        cursor = self.content_browser.cursorForPosition(pos)
        char_format = cursor.charFormat()

        # Check if we're over an image (thumbnail)
        if char_format.isImageFormat():
            img_name = char_format.toImageFormat().name()
            # Check if this is one of our figure thumbnails (data URI)
            if img_name.startswith('data:image') and self._thumb_to_full:
                # Use hash of first 100 chars of data URI as key
                thumb_key = hash(img_name[:100])
                if thumb_key in self._thumb_to_full:
                    return self._thumb_to_full[thumb_key]
        return None

    def handle_mouse_move(self, event):
        """Check if mouse is over a figure and show popup with debounce"""
        from qgis.PyQt.QtCore import QTimer

        img_path = self.get_figure_at_position(event.pos())

        # Debounce: only update if path changed
        if img_path == self._last_hover_path:
            return

        self._last_hover_path = img_path

        # Cancel pending timer
        if self._hover_timer:
            self._hover_timer.stop()

        if img_path:
            # Delay showing popup slightly to prevent flicker
            self._hover_timer = QTimer()
            self._hover_timer.setSingleShot(True)
            self._hover_timer.timeout.connect(lambda: self.show_hover_popup(img_path))
            self._hover_timer.start(150)  # 150ms delay
        else:
            self.hide_hover_popup()

    def show_hover_popup(self, img_path):
        """Show hover popup with full-size image centered in dialog"""
        if not hasattr(self, '_image_cache') or img_path not in self._image_cache:
            return

        # Don't recreate if already showing same image
        if self._hover_popup and self._hover_popup.isVisible():
            if hasattr(self._hover_popup, '_img_path') and self._hover_popup._img_path == img_path:
                return

        from qgis.PyQt.QtWidgets import QLabel
        from qgis.PyQt.QtGui import QPixmap
        from qgis.PyQt.QtCore import Qt
        import base64

        # Create or reuse popup
        if not self._hover_popup:
            self._hover_popup = QLabel(None, Qt.WindowType.ToolTip)
            if ThemeManager.is_dark_theme():
                self._hover_popup.setStyleSheet("background: #2b2b2b; border: 2px solid #555; padding: 5px;")
            else:
                self._hover_popup.setStyleSheet("background: white; border: 2px solid #333; padding: 5px;")

        # Load image
        img_data = base64.b64decode(self._image_cache[img_path])
        pixmap = QPixmap()
        pixmap.loadFromData(img_data)

        # Scale if too large for screen
        screen_size = self.screen().availableGeometry()
        max_w = int(screen_size.width() * 0.7)
        max_h = int(screen_size.height() * 0.7)
        if pixmap.width() > max_w or pixmap.height() > max_h:
            pixmap = pixmap.scaled(max_w, max_h, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)

        self._hover_popup.setPixmap(pixmap)
        self._hover_popup._img_path = img_path

        # Position popup in the center of the dialog window
        dialog_geometry = self.geometry()
        dialog_center = self.mapToGlobal(dialog_geometry.center() - dialog_geometry.topLeft())
        x = dialog_center.x() - pixmap.width() // 2
        y = dialog_center.y() - pixmap.height() // 2

        self._hover_popup.move(x, y)
        self._hover_popup.show()

    def hide_hover_popup(self):
        """Hide the hover popup"""
        if self._hover_popup and self._hover_popup.isVisible():
            self._hover_popup.hide()

    def show_image_dialog(self, img_path):
        """Show image in a dialog with close button"""
        if not hasattr(self, '_image_cache') or img_path not in self._image_cache:
            return

        from qgis.PyQt.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QScrollArea
        from qgis.PyQt.QtGui import QPixmap
        from qgis.PyQt.QtCore import Qt
        import base64

        # Create dialog
        dialog = QDialog(self)
        dialog.setWindowTitle("Figura")
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)

        # Scroll area for large images
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        # Image label
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Load image
        img_data = base64.b64decode(self._image_cache[img_path])
        pixmap = QPixmap()
        pixmap.loadFromData(img_data)

        # Scale if too large for screen
        screen_size = self.screen().availableGeometry()
        max_w = int(screen_size.width() * 0.85)
        max_h = int(screen_size.height() * 0.85)
        if pixmap.width() > max_w or pixmap.height() > max_h:
            pixmap = pixmap.scaled(max_w, max_h, Qt.AspectRatioMode.KeepAspectRatio,
                                   Qt.TransformationMode.SmoothTransformation)

        img_label.setPixmap(pixmap)
        scroll.setWidget(img_label)
        layout.addWidget(scroll)

        # Close button
        close_btn = QPushButton("Chiudi")
        close_btn.clicked.connect(dialog.accept)
        layout.addWidget(close_btn)

        # Size dialog to image
        dialog.resize(min(pixmap.width() + 50, max_w), min(pixmap.height() + 80, max_h))

        dialog.exec()

    def on_language_changed(self, index):
        """Handle language change"""
        new_lang = self.lang_combo.itemData(index)
        if new_lang != self.current_lang:
            self.current_lang = new_lang
            self.labels = self.UI_LABELS.get(self.current_lang, self.UI_LABELS['it'])
            self.update_ui_labels()
            self.load_tutorial_list()
            if self.tutorial_list.count() > 0:
                self.tutorial_list.setCurrentRow(0)

    def update_ui_labels(self):
        """Update UI labels after language change"""
        self.setWindowTitle(self.labels['window_title'])
        self.search_edit.setPlaceholderText(self.labels['search_placeholder'])
        self.list_label.setText(self.labels['available'])
        self.content_label.setText(self.labels['content'])

    def load_tutorial_list(self):
        """Load the list of available tutorials for current language"""
        self.tutorial_list.clear()

        tutorials = self.TUTORIALS_METADATA.get(self.current_lang, self.TUTORIALS_METADATA['it'])
        tutorials_path = self.get_tutorials_path()
        fallback_path = self.get_tutorials_path('it')

        for filename, title, description in tutorials:
            filepath = os.path.join(tutorials_path, filename)
            fallback_filepath = os.path.join(fallback_path, filename)

            item = QListWidgetItem()
            item.setText(f"{title}\n{description}")
            item.setData(Qt.ItemDataRole.UserRole, filename)
            item.setSizeHint(QSize(250, 50))

            # Check if file exists in current language or fallback
            if not os.path.exists(filepath) and not os.path.exists(fallback_filepath):
                item.setForeground(Qt.GlobalColor.gray)
                item.setToolTip(self.labels['not_available'])

            self.tutorial_list.addItem(item)

    def filter_tutorials(self, text):
        """Filter tutorials based on search text"""
        search_text = text.lower()

        for i in range(self.tutorial_list.count()):
            item = self.tutorial_list.item(i)
            item_text = item.text().lower()
            filename = item.data(Qt.ItemDataRole.UserRole)

            # Also search in description
            matches = search_text in item_text or search_text in filename.lower()
            item.setHidden(not matches)

    def on_tutorial_selected(self, current, previous):
        """Handle tutorial selection"""
        if current is None:
            return

        filename = current.data(Qt.ItemDataRole.UserRole)

        # Try current language first, then fallback to Italian
        filepath = os.path.join(self.get_tutorials_path(), filename)
        if not os.path.exists(filepath):
            filepath = os.path.join(self.get_tutorials_path('it'), filename)

        if os.path.exists(filepath):
            self.load_tutorial_content(filepath)
        else:
            is_dark = ThemeManager.is_dark_theme()
            bg = '#1e1e1e' if is_dark else '#ffffff'
            fg = '#e0e0e0' if is_dark else '#333333'
            self.content_browser.setHtml(
                f"<html><body style='background:{bg};color:{fg};padding:20px;'>"
                f"<h2>{self.labels['not_available']}</h2>"
                f"<p>{self.labels['file_not_found']}</p>"
                f"<p>{self.labels['path']}: <code>{filepath}</code></p>"
                f"</body></html>"
            )

    def load_tutorial_content(self, filepath):
        """Load and display tutorial content"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                markdown_content = f.read()

            # Store tutorial directory for image path resolution
            self.current_tutorial_dir = os.path.dirname(filepath)

            # Initialize image caches and reset hover state
            self._image_cache = {}
            self._figure_images = []
            self._thumb_to_full = {}
            self._last_hover_path = None
            self.hide_hover_popup()

            # Convert markdown to HTML
            html_content = self.markdown_to_html(markdown_content)

            # Determine text direction for Arabic
            direction = 'rtl' if self.current_lang == 'ar' else 'ltr'
            text_align = 'right' if direction == 'rtl' else 'left'
            border_side = 'right' if direction == 'rtl' else 'left'
            padding_side = 'right' if direction == 'rtl' else 'left'

            # Theme-aware CSS
            is_dark = ThemeManager.is_dark_theme()
            if is_dark:
                bg_color = '#1e1e1e'
                text_color = '#e0e0e0'
                h1_color = '#4da6ff'
                h2_color = '#7fbbf5'
                h3_color = '#a0c4e8'
                h4_color = '#8ab4d9'
                code_bg = '#2d2d2d'
                code_color = '#e0e0e0'
                pre_bg = '#2d2d2d'
                pre_border = '#444444'
                table_border = '#444444'
                th_bg = '#2a6496'
                th_color = '#ffffff'
                tr_even_bg = '#252525'
                tr_hover_bg = '#2a2a2a'
                blockquote_bg = '#252525'
                blockquote_border = '#4da6ff'
                link_color = '#4da6ff'
                hr_color = '#444444'
                img_border = '#444444'
                highlight_bg = '#4a4a00'
                highlight_color = '#ffff66'
            else:
                bg_color = '#ffffff'
                text_color = '#333333'
                h1_color = '#2c3e50'
                h2_color = '#34495e'
                h3_color = '#555555'
                h4_color = '#666666'
                code_bg = '#f0f0f0'
                code_color = '#333333'
                pre_bg = '#f5f5f5'
                pre_border = '#dddddd'
                table_border = '#dddddd'
                th_bg = '#3498db'
                th_color = '#ffffff'
                tr_even_bg = '#f9f9f9'
                tr_hover_bg = '#f5f5f5'
                blockquote_bg = '#ecf0f1'
                blockquote_border = '#3498db'
                link_color = '#3498db'
                hr_color = '#bdc3c7'
                img_border = '#dddddd'
                highlight_bg = '#fff3cd'
                highlight_color = '#333333'

            # Add CSS styling
            styled_html = f"""
            <!DOCTYPE html>
            <html dir="{direction}">
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
                        font-size: 14px;
                        line-height: 1.6;
                        color: {text_color};
                        background-color: {bg_color};
                        max-width: 100%;
                        padding: 10px;
                        direction: {direction};
                    }}
                    h1 {{
                        color: {h1_color};
                        border-bottom: 2px solid {link_color};
                        padding-bottom: 10px;
                        font-size: 24px;
                    }}
                    h2 {{
                        color: {h2_color};
                        border-bottom: 1px solid {hr_color};
                        padding-bottom: 5px;
                        margin-top: 25px;
                        font-size: 20px;
                    }}
                    h3 {{
                        color: {h3_color};
                        margin-top: 20px;
                        font-size: 16px;
                    }}
                    h4 {{
                        color: {h4_color};
                        font-size: 14px;
                    }}
                    code {{
                        background-color: {code_bg};
                        color: {code_color};
                        padding: 2px 6px;
                        border-radius: 3px;
                        font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
                        font-size: 13px;
                    }}
                    pre {{
                        background-color: {pre_bg};
                        color: {code_color};
                        padding: 15px;
                        border-radius: 5px;
                        border: 1px solid {pre_border};
                        overflow-x: auto;
                        font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
                        font-size: 13px;
                    }}
                    pre code {{
                        background-color: transparent;
                        color: {code_color};
                        padding: 0;
                    }}
                    table {{
                        border-collapse: collapse;
                        width: 100%;
                        margin: 15px 0;
                    }}
                    th, td {{
                        border: 1px solid {table_border};
                        padding: 10px;
                        text-align: {text_align};
                    }}
                    th {{
                        background-color: {th_bg};
                        color: {th_color};
                    }}
                    tr:nth-child(even) {{
                        background-color: {tr_even_bg};
                    }}
                    tr:hover {{
                        background-color: {tr_hover_bg};
                    }}
                    blockquote {{
                        border-{border_side}: 4px solid {blockquote_border};
                        margin: 15px 0;
                        padding: 10px 20px;
                        background-color: {blockquote_bg};
                        font-style: italic;
                        color: {text_color};
                    }}
                    ul, ol {{
                        margin: 10px 0;
                        padding-{padding_side}: 25px;
                    }}
                    li {{
                        margin: 5px 0;
                    }}
                    a {{
                        color: {link_color};
                        text-decoration: none;
                    }}
                    a:hover {{
                        text-decoration: underline;
                    }}
                    hr {{
                        border: none;
                        border-top: 1px solid {hr_color};
                        margin: 20px 0;
                    }}
                    img {{
                        max-width: 100%;
                        height: auto;
                        display: block;
                        border: 1px solid {img_border};
                        border-radius: 4px;
                    }}
                    .figure {{
                        margin: 15px 0;
                        padding: 0;
                    }}
                    .figure-title {{
                        font-weight: bold;
                        margin-bottom: 5px;
                    }}
                    .figure img {{
                        margin-bottom: 0;
                    }}
                    strong {{
                        color: {text_color};
                    }}
                    em {{
                        color: {text_color};
                    }}
                    .highlight {{
                        background-color: #ffc107;
                        color: #000000;
                        padding: 1px 4px;
                        border-radius: 3px;
                    }}
                    .highlight-green {{
                        background-color: #28a745;
                        color: #000000;
                        padding: 1px 4px;
                        border-radius: 3px;
                    }}
                </style>
            </head>
            <body>
                {html_content}
            </body>
            </html>
            """

            # Ensure we're showing the markdown page (not animation)
            self.content_stack.setCurrentIndex(0)
            self.back_button.setVisible(False)
            self.content_browser.setHtml(styled_html)

        except Exception as e:
            is_dark = ThemeManager.is_dark_theme()
            bg = '#1e1e1e' if is_dark else '#ffffff'
            fg = '#e0e0e0' if is_dark else '#333333'
            error_html = (
                f"<html><body style='background:{bg};color:{fg};padding:20px;'>"
                f"<h2>{self.labels['load_error']}</h2>"
                f"<p>{self.labels['error_loading']}</p>"
                f"<pre>{str(e)}</pre>"
                f"</body></html>"
            )
            self.content_browser.setHtml(error_html)

    def markdown_to_html(self, markdown_text):
        """
        Convert markdown to HTML using basic regex patterns.
        This is a simple converter that handles common markdown elements.
        """
        html = markdown_text

        # Escape HTML special characters in code blocks first
        # Handle fenced code blocks (```)
        def replace_code_block(match):
            lang = match.group(1) or ''
            code = match.group(2)
            # Escape HTML in code
            code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            return f'<pre><code class="language-{lang}">{code}</code></pre>'

        html = re.sub(r'```(\w*)\n(.*?)```', replace_code_block, html, flags=re.DOTALL)

        # Inline code (must be after code blocks)
        def replace_inline_code(match):
            code = match.group(1)
            code = code.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            return f'<code>{code}</code>'

        html = re.sub(r'`([^`]+)`', replace_inline_code, html)

        # Headers
        html = re.sub(r'^#### (.+)$', r'<h4>\1</h4>', html, flags=re.MULTILINE)
        html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html, flags=re.MULTILINE)
        html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html, flags=re.MULTILINE)
        html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html, flags=re.MULTILINE)

        # Bold and italic
        html = re.sub(r'\*\*\*(.+?)\*\*\*', r'<strong><em>\1</em></strong>', html)
        html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html)
        html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html)

        # Images - MUST be processed BEFORE links (otherwise link regex captures [alt](path) part)
        def replace_image(match):
            alt_text = match.group(1)
            img_path = match.group(2)

            # Build absolute path
            if hasattr(self, 'current_tutorial_dir'):
                abs_path = os.path.join(self.current_tutorial_dir, img_path)
                if not os.path.exists(abs_path):
                    # a language without its own screenshots (el, pt, ro, pl):
                    # the English ones, then the shared folder
                    for base in (os.path.join(self.current_tutorial_dir, os.pardir, 'en'),
                                 os.path.join(self.current_tutorial_dir, os.pardir)):
                        candidate = os.path.normpath(os.path.join(base, img_path))
                        if os.path.exists(candidate):
                            abs_path = candidate
                            break
                if os.path.exists(abs_path):
                    # QTextBrowser: show only caption, image on hover
                    import base64
                    try:
                        # Store full image for hover popup
                        if not hasattr(self, '_image_cache'):
                            self._image_cache = {}
                        with open(abs_path, 'rb') as f:
                            self._image_cache[img_path] = base64.b64encode(f.read()).decode('utf-8')
                        # Create a small thumbnail for preview
                        from PIL import Image as PILImage
                        from io import BytesIO
                        pil_img = PILImage.open(abs_path)
                        # Create thumbnail maintaining aspect ratio
                        max_thumb = 80
                        ratio = min(max_thumb / pil_img.width, max_thumb / pil_img.height)
                        thumb_size = (int(pil_img.width * ratio), int(pil_img.height * ratio))
                        pil_thumb = pil_img.resize(thumb_size, PILImage.LANCZOS)
                        thumb_buffer = BytesIO()
                        pil_thumb.save(thumb_buffer, format='PNG')
                        thumb_data = base64.b64encode(thumb_buffer.getvalue()).decode('utf-8')
                        # Store mapping: hash of thumbnail data URI -> full image path
                        thumb_uri = f"data:image/png;base64,{thumb_data}"
                        thumb_key = hash(thumb_uri[:100])
                        if not hasattr(self, '_thumb_to_full'):
                            self._thumb_to_full = {}
                        self._thumb_to_full[thumb_key] = img_path
                        # Also keep list for backwards compatibility
                        if not hasattr(self, '_figure_images'):
                            self._figure_images = []
                        self._figure_images.append(img_path)
                        # Display thumbnail with data URI
                        return (f'<p><img src="{thumb_uri}" '
                                f'style="vertical-align: middle; border: 2px solid currentColor; '
                                f'border-radius: 4px;"> '
                                f'<b>{alt_text}</b> '
                                f'<small>(clicca per ingrandire)</small></p>')
                    except Exception as e:
                        return f'<p><span class="highlight">[Errore immagine: {e}]</span></p>'
                else:
                    return f'<p><span class="highlight">[Image not found: {alt_text}]</span></p>'

            return f'<img src="{img_path}" alt="{alt_text}">'

        html = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', replace_image, html)

        # Links (after images to avoid capturing image syntax)
        html = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', html)

        # Horizontal rules
        html = re.sub(r'^---+$', r'<hr>', html, flags=re.MULTILINE)

        # Tables
        html = self.convert_tables(html)

        # Blockquotes
        def convert_blockquote(match):
            content = match.group(0)
            lines = content.split('\n')
            quote_lines = []
            for line in lines:
                if line.startswith('>'):
                    quote_lines.append(line[1:].strip())
            return '<blockquote>' + '<br>'.join(quote_lines) + '</blockquote>'

        html = re.sub(r'(^>.*$\n?)+', convert_blockquote, html, flags=re.MULTILINE)

        # Unordered lists
        html = self.convert_lists(html)

        # Paragraphs (double newlines)
        html = re.sub(r'\n\n+', '</p><p>', html)
        html = '<p>' + html + '</p>'

        # Clean up empty paragraphs and fix nesting issues
        html = re.sub(r'<p>\s*</p>', '', html)
        html = re.sub(r'<p>\s*(<h[1-6]>)', r'\1', html)
        html = re.sub(r'(</h[1-6]>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<pre>)', r'\1', html)
        html = re.sub(r'(</pre>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<table>)', r'\1', html)
        html = re.sub(r'(</table>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<ul>)', r'\1', html)
        html = re.sub(r'(</ul>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<ol>)', r'\1', html)
        html = re.sub(r'(</ol>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<blockquote>)', r'\1', html)
        html = re.sub(r'(</blockquote>)\s*</p>', r'\1', html)
        html = re.sub(r'<p>\s*(<hr>)', r'\1', html)
        html = re.sub(r'(<hr>)\s*</p>', r'\1', html)

        # Anchors on the headings: the "Indice" links (#...) scroll to them
        return add_heading_anchors(html)

    def convert_tables(self, html):
        """Convert markdown tables to HTML"""
        lines = html.split('\n')
        result = []
        in_table = False
        table_html = []

        for i, line in enumerate(lines):
            # Check if line is a table row
            if '|' in line and line.strip().startswith('|'):
                cells = [c.strip() for c in line.strip().split('|')[1:-1]]

                if not in_table:
                    in_table = True
                    table_html = ['<table>']
                    # This is the header
                    table_html.append('<thead><tr>')
                    for cell in cells:
                        table_html.append(f'<th>{cell}</th>')
                    table_html.append('</tr></thead>')
                elif all(c.replace('-', '').replace(':', '').strip() == '' for c in cells):
                    # This is the separator row, start tbody
                    table_html.append('<tbody>')
                else:
                    # Regular data row
                    table_html.append('<tr>')
                    for cell in cells:
                        table_html.append(f'<td>{cell}</td>')
                    table_html.append('</tr>')
            else:
                if in_table:
                    # End of table
                    table_html.append('</tbody></table>')
                    result.append('\n'.join(table_html))
                    in_table = False
                    table_html = []
                result.append(line)

        # Handle table at end of file
        if in_table:
            table_html.append('</tbody></table>')
            result.append('\n'.join(table_html))

        return '\n'.join(result)

    def convert_lists(self, html):
        """Convert markdown lists to HTML"""
        lines = html.split('\n')
        result = []
        in_ul = False
        in_ol = False

        for line in lines:
            stripped = line.strip()

            # Unordered list item
            if stripped.startswith('- ') or stripped.startswith('* '):
                if not in_ul:
                    if in_ol:
                        result.append('</ol>')
                        in_ol = False
                    result.append('<ul>')
                    in_ul = True
                content = stripped[2:]
                result.append(f'<li>{content}</li>')
            # Ordered list item
            elif re.match(r'^\d+\.\s', stripped):
                if not in_ol:
                    if in_ul:
                        result.append('</ul>')
                        in_ul = False
                    result.append('<ol>')
                    in_ol = True
                content = re.sub(r'^\d+\.\s', '', stripped)
                result.append(f'<li>{content}</li>')
            else:
                if in_ul:
                    result.append('</ul>')
                    in_ul = False
                if in_ol:
                    result.append('</ol>')
                    in_ol = False
                result.append(line)

        # Close any open lists
        if in_ul:
            result.append('</ul>')
        if in_ol:
            result.append('</ol>')

        return '\n'.join(result)
