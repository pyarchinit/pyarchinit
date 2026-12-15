#! /usr/bin/env python
# -*- coding: utf-8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
                             -------------------
        begin                : 2024
        copyright            : (C) 2024 by Enzo Cocca <enzo.ccc@gmail.com>
        email                : enzo.ccc@gmail.com
 ***************************************************************************/

/***************************************************************************
 *                                                                         *
 *   This program is free software; you can redistribute it and/or modify  *
 *   it under the terms of the GNU General Public License as published by  *
 *   the Free Software Foundation; either version 2 of the License, or     *
 *   (at your option) any later version.                                   *
 *                                                                         *
 ***************************************************************************/
"""

import os
import shutil
import subprocess
import sys

from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtGui import QIcon, QPixmap
from qgis.PyQt.QtWidgets import (
    QDialog, QDialogButtonBox, QMessageBox, QListWidgetItem, QApplication, QMenu, QFileDialog
)
from qgis.PyQt.uic import loadUiType

from ..modules.db.pyarchinit_conn_strings import Connection
from ..modules.db.pyarchinit_db_manager import get_db_manager
from ..modules.db.pyarchinit_utility import Utility
from ..modules.utility.pyarchinit_OS_utility import Pyarchinit_OS_Utility
from ..modules.utility.remote_image_loader import load_icon, get_image_path
from ..modules.utility.pyarchinit_theme_manager import ThemeManager
from ..modules.utility.combo_codes import CODE_ROLE, combo_code, select_code, tag_combo
from ..gui import image_search_i18n as I18N

# Load UI
MAIN_DIALOG_CLASS, _ = loadUiType(
    os.path.join(os.path.dirname(__file__), os.pardir, 'gui', 'ui', 'pyarchinit_image_search_dialog.ui')
)


class pyarchinit_Image_Search(QDialog, MAIN_DIALOG_CLASS):
    """Dialog for global image search across all entity types."""

    # Code of each item of comboBox_entity_type (its data, CODE_ROLE) -> the
    # media_to_entity_table.entity_type the search filters on. The code is
    # read from the item data, never from the visible (translated) text.
    ENTITY_TYPE_MAP = {
        'ALL': None,
        'US': 'US',
        'CERAMICA': 'CERAMICA',
        'REPERTO': 'REPERTO',
        'TOMBA': 'TOMBA',
        'STRUTTURA': 'STRUTTURA',
        'UT': 'UT'
    }

    def __init__(self, iface=None, parent=None):
        super().__init__(parent)
        self.iface = iface
        self.L = I18N.lang_code()
        self.setupUi(self)

        # Apply theme
        ThemeManager.apply_theme(self)
        self.theme_toggle_btn = ThemeManager.add_theme_toggle_to_form(self)
        # the toggle sits in the bottom-right corner, over the Close button:
        # keep the button box clear of it (15 Dec 2026)
        self.buttonBox.setContentsMargins(0, 0, self.theme_toggle_btn.width() + 16, 0)

        # Entity-type codes in the combo items, then the texts of the language
        tag_combo(self.comboBox_entity_type, I18N.ENTITY_CODES, show_codes=False)
        self.apply_language()

        # Utilities
        self.UTILITY = Utility()

        # Database connection
        self.DB_MANAGER = None
        self.DB_SERVER = "not defined"
        self.connect_to_db()

        # Store search results
        self.search_results = []
        self.current_selection = None

        # Setup UI connections
        self.setup_connections()

        # Setup context menu for right-click export
        self.setup_context_menu()

        # Load initial data
        self.load_sites()

        # The inventory field only for finds, from the start
        self.on_entity_type_changed()

    def tr_text(self, key, **kw):
        """Text of this window in the user's language."""
        return I18N.t(self.L, key, **kw)

    def apply_language(self):
        """Put the texts of the user's language on the widgets made by setupUi."""
        t = self.tr_text
        self.setWindowTitle(t('window_title'))
        self.groupBox_filters.setTitle(t('filters'))
        self.label_text.setText(t('search_text'))
        self.lineEdit_text_search.setPlaceholderText(t('search_text_hint'))
        self.label_entity.setText(t('entity_type'))
        self.checkBox_untagged.setText(t('untagged_only'))
        self.checkBox_partial.setText(t('partial'))
        self.label_sito.setText(t('site'))
        self.label_area.setText(t('area'))
        self.label_us.setText(t('unit'))
        self.label_inventario.setText(t('inventory'))
        self.lineEdit_inventario.setPlaceholderText(t('inventory_hint'))
        self.pushButton_search.setText(t('search'))
        self.pushButton_clear.setText(t('clear'))
        self.groupBox_results.setTitle(t('results'))
        self.label_results_count.setText(I18N.count_text(self.L, 'found', 0))
        self.groupBox_details.setTitle(t('details'))
        self.label_preview.setText(t('preview'))
        self.label_preview.setWordWrap(True)
        self.label_filename_title.setText(t('file_name'))
        self.label_entity_title.setText(t('linked_entity'))
        self.label_sito_title.setText(t('site'))
        self.label_area_title.setText(t('area_unit'))
        self.pushButton_goto_record.setText(t('goto_record'))
        self.pushButton_open_image.setText(t('open_image'))
        self.pushButton_open_media_manager.setText(t('open_media_manager'))
        self.pushButton_export_image.setText(t('export_image'))
        close_button = self.buttonBox.button(QDialogButtonBox.StandardButton.Close)
        if close_button is not None:
            close_button.setText(t('close'))
        combo = self.comboBox_entity_type
        for i in range(combo.count()):
            code = combo.itemData(i, CODE_ROLE)
            if code:
                combo.setItemText(i, I18N.entity_name(self.L, code))

    def entity_type_code(self):
        """Code of the selected entity type ('ALL', 'US', 'REPERTO', …)."""
        return combo_code(self.comboBox_entity_type)

    def select_entity_type(self, code):
        """Select the entity type by code (the forms open the window with their own)."""
        return select_code(self.comboBox_entity_type, code)

    def entity_label(self, code):
        """What the user reads for an entity-type code."""
        return I18N.entity_name(self.L, code)

    def connect_to_db(self):
        """Connect to the database."""
        conn = Connection()
        conn_str = conn.conn_str()

        # Determine DB type
        test_conn = conn_str.find('sqlite')
        if test_conn == 0:
            self.DB_SERVER = "sqlite"
        else:
            self.DB_SERVER = "postgres"

        try:
            self.DB_MANAGER = get_db_manager(conn_str, use_singleton=True)
        except Exception as e:
            QMessageBox.critical(self, self.tr_text('title_error'),
                                 self.tr_text('db_connect_failed', error=str(e)))
            self.DB_MANAGER = None

    def setup_connections(self):
        """Setup signal/slot connections."""
        self.pushButton_search.clicked.connect(self.perform_search)
        self.pushButton_clear.clicked.connect(self.clear_filters)
        self.pushButton_goto_record.clicked.connect(self.goto_record)
        self.pushButton_open_image.clicked.connect(self.open_image)
        self.pushButton_open_media_manager.clicked.connect(self.open_media_manager)
        self.pushButton_export_image.clicked.connect(self.export_image)

        self.listWidget_results.itemSelectionChanged.connect(self.on_selection_changed)
        self.listWidget_results.itemDoubleClicked.connect(self.open_image)

        self.comboBox_sito.currentTextChanged.connect(self.on_sito_changed)
        self.comboBox_entity_type.currentIndexChanged.connect(self.on_entity_type_changed)
        self.checkBox_untagged.toggled.connect(self.on_untagged_toggled)

    def setup_context_menu(self):
        """Setup context menu for right-click on results list."""
        self.listWidget_results.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.listWidget_results.customContextMenuRequested.connect(self.show_context_menu)

    def show_context_menu(self, pos):
        """Show context menu at the given position."""
        item = self.listWidget_results.itemAt(pos)
        if not item:
            return

        menu = QMenu(self)

        action_open = menu.addAction(self.tr_text('open_image'))
        action_open.triggered.connect(self.open_image)

        action_export = menu.addAction(self.tr_text('export_image') + "...")
        action_export.triggered.connect(self.export_image)

        menu.addSeparator()

        action_goto = menu.addAction(self.tr_text('goto_record'))
        action_goto.triggered.connect(self.goto_record)

        menu.exec(self.listWidget_results.mapToGlobal(pos))

    def load_sites(self):
        """Load available sites into combobox."""
        if not self.DB_MANAGER:
            return

        try:
            # Use the same method as other forms
            sito_vl = self.UTILITY.tup_2_list_III(self.DB_MANAGER.group_by('site_table', 'sito', 'SITE'))
            try:
                sito_vl.remove('')
            except:
                pass

            self.comboBox_sito.clear()
            self.comboBox_sito.addItem('')  # Empty option for "all"
            sito_vl.sort()
            self.comboBox_sito.addItems(sito_vl)
        except Exception as e:
            print(f"Error loading sites: {e}")

    def on_sito_changed(self, sito):
        """Load areas when site changes."""
        if not self.DB_MANAGER:
            return

        self.comboBox_area.clear()
        self.comboBox_area.addItem('')
        self.comboBox_us.clear()
        self.comboBox_us.addItem('')

        if not sito:
            return

        try:
            # Load areas for selected site
            area_vl = self.UTILITY.tup_2_list_III(self.DB_MANAGER.group_by('us_table', 'area', 'US'))
            try:
                area_vl.remove('')
            except:
                pass
            area_vl.sort()
            self.comboBox_area.addItems([str(a) for a in area_vl])

            # Load US for selected site
            us_vl = self.UTILITY.tup_2_list_III(self.DB_MANAGER.group_by('us_table', 'us', 'US'))
            try:
                us_vl.remove('')
            except:
                pass
            us_vl.sort(key=lambda x: int(x) if str(x).isdigit() else 0)
            self.comboBox_us.addItems([str(u) for u in us_vl])
        except Exception as e:
            print(f"Error loading areas/US: {e}")

    def on_entity_type_changed(self, *args):
        """Show/hide inventory number field based on entity type (finds only)."""
        show_inv = self.entity_type_code() == 'REPERTO'
        self.label_inventario.setVisible(show_inv)
        self.lineEdit_inventario.setVisible(show_inv)

    def on_untagged_toggled(self, checked):
        """Enable/disable entity filters when untagged mode is active."""
        enabled = not checked
        self.comboBox_entity_type.setEnabled(enabled)
        self.comboBox_sito.setEnabled(enabled)
        self.comboBox_area.setEnabled(enabled)
        self.comboBox_us.setEnabled(enabled)
        self.lineEdit_inventario.setEnabled(enabled)

    def clear_filters(self):
        """Clear all search filters."""
        self.lineEdit_text_search.clear()
        self.comboBox_entity_type.setCurrentIndex(0)
        self.comboBox_sito.setCurrentIndex(0)
        self.comboBox_area.clear()
        self.comboBox_area.addItem('')
        self.comboBox_us.clear()
        self.comboBox_us.addItem('')
        self.lineEdit_inventario.clear()
        self.checkBox_untagged.setChecked(False)
        self.checkBox_partial.setChecked(True)

    def perform_search(self):
        """Execute the search based on current filters."""
        if not self.DB_MANAGER:
            QMessageBox.warning(self, self.tr_text('title_warning'), self.tr_text('db_not_connected'))
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

        try:
            text_filter = self.lineEdit_text_search.text().strip() or None
            use_like = self.checkBox_partial.isChecked()

            if self.checkBox_untagged.isChecked():
                # Search untagged images
                results = self.DB_MANAGER.search_untagged_media(text_filter=text_filter)
                self.display_untagged_results(results)
            else:
                # Search tagged images
                entity_type = self.ENTITY_TYPE_MAP.get(self.entity_type_code())

                sito = self.comboBox_sito.currentText().strip() or None
                area = self.comboBox_area.currentText().strip() or None
                us = self.comboBox_us.currentText().strip() or None
                numero_inv = self.lineEdit_inventario.text().strip() or None

                results = self.DB_MANAGER.search_tagged_media_flexible(
                    entity_type=entity_type,
                    sito=sito,
                    area=area,
                    us=us,
                    numero_inventario=numero_inv,
                    text_filter=text_filter,
                    use_like=use_like
                )
                self.display_tagged_results(results, entity_type)

        except Exception as e:
            import traceback
            QMessageBox.critical(self, self.tr_text('title_error'),
                                 self.tr_text('search_failed', error=str(e), trace=traceback.format_exc()))
        finally:
            QApplication.restoreOverrideCursor()

    def display_untagged_results(self, results):
        """Display untagged search results."""
        self.listWidget_results.clear()
        self.search_results = []

        if not results:
            self.label_results_count.setText(I18N.count_text(self.L, 'found', 0))
            return

        # Convert to list if needed
        if not isinstance(results, list):
            results = list(results)

        conn = Connection()
        thumb_path_config = conn.thumb_path()
        thumb_path_str = thumb_path_config.get('thumb_path', '')

        for row in results:
            # Untagged: id_media, filename, filepath, thumb_path
            id_media = row[0] if len(row) > 0 else None
            filename = str(row[1]) if len(row) > 1 else ''
            filepath = str(row[2]) if len(row) > 2 else ''
            thumb_path = str(row[3]) if len(row) > 3 and row[3] else ''

            # filepath is stored as absolute in the MEDIA table

            item = QListWidgetItem(filename)
            item.setData(Qt.ItemDataRole.UserRole, {
                'id_media': id_media,
                'filename': filename,
                'filepath': filepath,
                'thumb_path': thumb_path,
                'entity_type': None,
                'sito': None,
                'area': None,
                'us': None,
                'tagged': False
            })

            if thumb_path:
                icon = load_icon(get_image_path(thumb_path_str, thumb_path))
                item.setIcon(icon)

            self.listWidget_results.addItem(item)
            self.search_results.append(row)

        self.label_results_count.setText(I18N.count_text(self.L, 'found_untagged', len(results)))

    def display_tagged_results(self, results, entity_type):
        """Display tagged search results."""
        self.listWidget_results.clear()
        self.search_results = []

        if not results:
            self.label_results_count.setText(I18N.count_text(self.L, 'found', 0))
            return

        # Convert to list if needed
        if not isinstance(results, list):
            results = list(results)

        conn = Connection()
        thumb_path_config = conn.thumb_path()
        thumb_path_str = thumb_path_config.get('thumb_path', '')

        for row in results:
            # Tagged: filepath, media_name, then by entity type
            #   US / CERAMICA / REPERTO: sito, area, us (+ id_number / numero_inventario)
            #   TOMBA: sito, area, nr_scheda_taf     STRUTTURA: sito, sigla, numero
            #   UT: progetto, nr_ut                  all types: entity_type
            thumb_path = str(row[0]) if len(row) > 0 else ''
            filename = str(row[1]) if len(row) > 1 else ''
            row_entity_type = entity_type
            record_key = None
            if entity_type is None:
                # «All types»: the third column is the entity type, not a site
                row_entity_type = str(row[2]) if len(row) > 2 and row[2] is not None else None
                sito = area_or_other = us_or_other = ''
            elif entity_type == 'UT':
                sito = str(row[2]) if len(row) > 2 else ''
                area_or_other = ''
                us_or_other = str(row[3]) if len(row) > 3 else ''
                record_key = us_or_other
            else:
                sito = str(row[2]) if len(row) > 2 else ''
                area_or_other = str(row[3]) if len(row) > 3 else ''
                us_or_other = str(row[4]) if len(row) > 4 else ''
                if entity_type in ('CERAMICA', 'REPERTO') and len(row) > 5 and row[5] is not None:
                    record_key = str(row[5])  # id_number / numero_inventario

            # Try to get the full file path from the database
            filepath = ''
            if filename:
                try:
                    search_dict = {'filename': f"'{filename}'"}
                    media_data = self.DB_MANAGER.query_bool(search_dict, 'MEDIA')
                    if media_data:
                        filepath = media_data[0].filepath
                except:
                    pass

            item = QListWidgetItem(filename)
            item.setData(Qt.ItemDataRole.UserRole, {
                'filename': filename,
                'filepath': filepath,
                'thumb_path': thumb_path,
                'entity_type': entity_type,
                'row_entity_type': row_entity_type,
                'record_key': record_key,
                'sito': sito,
                'area': area_or_other,
                'us': us_or_other,
                'tagged': True
            })

            if thumb_path:
                icon = load_icon(get_image_path(thumb_path_str, thumb_path))
                item.setIcon(icon)

            self.listWidget_results.addItem(item)
            self.search_results.append(row)

        self.label_results_count.setText(I18N.count_text(self.L, 'found', len(results)))

    def on_selection_changed(self):
        """Update details panel when selection changes."""
        items = self.listWidget_results.selectedItems()
        if not items:
            self.clear_details()
            return

        item = items[0]
        data = item.data(Qt.ItemDataRole.UserRole)
        self.current_selection = data

        # Update labels
        self.label_filename.setText(data.get('filename', '-'))

        if data.get('tagged'):
            entity_type = data.get('entity_type') or data.get('row_entity_type')
            self.label_entity_info.setText(
                self.entity_label(entity_type) if entity_type else self.tr_text('various_entities'))
            self.label_sito_info.setText(data.get('sito') or '-')
            if entity_type == 'UT':
                # a UT has no area: the column holds the UT number
                self.label_area_info.setText(f"UT {data.get('us') or '-'}")
            else:
                self.label_area_info.setText(f"{data.get('area') or '-'} / {data.get('us') or '-'}")
        else:
            self.label_entity_info.setText(self.tr_text('untagged'))
            self.label_sito_info.setText('-')
            self.label_area_info.setText('-')

        # Update preview
        conn = Connection()
        thumb_path_config = conn.thumb_path()
        thumb_path_str = thumb_path_config.get('thumb_path', '')
        thumb_path = data.get('thumb_path', '')

        if thumb_path:
            full_path = get_image_path(thumb_path_str, thumb_path)
            pixmap = QPixmap(full_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.label_preview.setPixmap(scaled)
            else:
                self.label_preview.setText(self.tr_text('preview_missing'))
        else:
            self.label_preview.setText(self.tr_text('preview_missing'))

    def clear_details(self):
        """Clear the details panel."""
        self.label_filename.setText('-')
        self.label_entity_info.setText('-')
        self.label_sito_info.setText('-')
        self.label_area_info.setText('-')
        self.label_preview.setText(self.tr_text('preview'))
        self.current_selection = None

    def get_original_filepath(self):
        """Get the original file path for the current selection."""
        if not self.current_selection:
            return None

        filepath = self.current_selection.get('filepath', '')

        # If no filepath, try to find it from the database using filename
        if not filepath:
            filename = self.current_selection.get('filename', '')
            if filename and self.DB_MANAGER:
                try:
                    search_dict = {'filename': f"'{filename}'"}
                    media_data = self.DB_MANAGER.query_bool(search_dict, 'MEDIA')
                    if media_data:
                        # filepath is stored as absolute path in MEDIA table
                        filepath = media_data[0].filepath
                except Exception as e:
                    print(f"Error getting filepath: {e}")

        return filepath

    def get_resize_filepath(self):
        """Get the resize image path for the current selection.

        Pattern: thumb_resize_str (from config) + path_resize (from MEDIA_THUMB table)
        """
        if not self.current_selection:
            return None

        filename = self.current_selection.get('filename', '')
        if not filename or not self.DB_MANAGER:
            return None

        try:
            # Get thumb_resize path from config
            conn = Connection()
            thumb_resize = conn.thumb_resize()
            thumb_resize_str = thumb_resize.get('thumb_resize', '')

            # Search MEDIA_THUMB table by media_filename
            search_dict = {'media_filename': f"'{filename}'"}
            thumb_data = self.DB_MANAGER.query_bool(search_dict, 'MEDIA_THUMB')

            if thumb_data:
                # Get path_resize and build full path
                path_resize = str(thumb_data[0].path_resize)
                # Check if path_resize is already a full path
                if path_resize.startswith(('gdrive://', 'dropbox://', 's3://', 'r2://', 'sftp://', 'webdav://', 'http://', 'https://', 'cloudinary://', 'unibo://', '/')):
                    full_path = path_resize
                elif thumb_resize_str and thumb_resize_str.startswith(('gdrive://', 'dropbox://', 's3://', 'r2://', 'sftp://', 'webdav://', 'http://', 'https://', 'cloudinary://', 'unibo://')):
                    full_path = thumb_resize_str.rstrip('/') + '/' + path_resize.lstrip('/')
                elif thumb_resize_str:
                    full_path = os.path.join(thumb_resize_str, path_resize)
                else:
                    full_path = path_resize
                return full_path
        except Exception as e:
            print(f"Error getting resize filepath: {e}")

        return None

    def goto_record(self):
        """Open the form for the associated record."""
        if not self.current_selection:
            QMessageBox.information(self, self.tr_text('title_info'), self.tr_text('select_image_first'))
            return

        if not self.current_selection.get('tagged'):
            QMessageBox.information(self, self.tr_text('title_info'), self.tr_text('not_linked'))
            return

        entity_type = self.current_selection.get('entity_type')
        sito = self.current_selection.get('sito')
        area = self.current_selection.get('area')
        us = self.current_selection.get('us')
        record_key = self.current_selection.get('record_key')

        try:
            if entity_type == 'US':
                self._open_us_form(sito, area, us)
            elif entity_type == 'CERAMICA':
                self._open_pottery_form(sito, record_key or us)  # id_number
            elif entity_type == 'REPERTO':
                self._open_inventario_form(sito, record_key or us)  # numero_inventario
            elif entity_type == 'TOMBA':
                self._open_tomba_form(sito, us)  # us contains nr_scheda_taf
            elif entity_type == 'STRUTTURA':
                self._open_struttura_form(sito, area, us)  # area=sigla, us=numero
            elif entity_type == 'UT':
                self._open_ut_form(sito, record_key or us)  # sito=progetto, nr_ut
            elif entity_type is None:
                # «All types» rows carry no record key: search again by type
                QMessageBox.information(self, self.tr_text('title_info'),
                                        self.tr_text('choose_entity_type'))
            else:
                QMessageBox.information(self, self.tr_text('title_info'),
                                        self.tr_text('unknown_entity', entity=entity_type))
        except Exception as e:
            QMessageBox.warning(self, self.tr_text('title_error'),
                                self.tr_text('open_form_failed', error=str(e)))

    def _open_us_form(self, sito, area, us):
        """Open US form and navigate to record."""
        from .US_USM import pyarchinit_US

        us_form = pyarchinit_US(self.iface)
        us_form.show()

        search_dict = {
            'sito': f"'{sito}'",
            'area': f"'{area}'",
            'us': us
        }

        res = us_form.DB_MANAGER.query_bool(search_dict, 'US')
        if res:
            us_form.DATA_LIST = res
            us_form.REC_TOT = len(res)
            us_form.REC_CORR = 0
            us_form.BROWSE_STATUS = "b"
            us_form.fill_fields(0)
            us_form.set_rec_counter(len(res), 1)
            us_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('unit_not_found', us=us, sito=sito))

    def _open_pottery_form(self, sito, id_number):
        """Open Pottery form and navigate to record."""
        from .pyarchinit_Pottery_mainapp import pyarchinit_Pottery

        pottery_form = pyarchinit_Pottery(self.iface)
        pottery_form.show()

        search_dict = {
            'sito': f"'{sito}'",
            'id_number': f"'{id_number}'"
        }

        res = pottery_form.DB_MANAGER.query_bool(search_dict, 'POTTERY')
        if res:
            pottery_form.DATA_LIST = res
            pottery_form.REC_TOT = len(res)
            pottery_form.REC_CORR = 0
            pottery_form.BROWSE_STATUS = "b"
            pottery_form.fill_fields(0)
            pottery_form.set_rec_counter(len(res), 1)
            pottery_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('pottery_not_found', id=id_number, sito=sito))

    def _open_inventario_form(self, sito, numero_inventario):
        """Open Inventario Materiali form and navigate to record."""
        from .Inv_Materiali import pyarchinit_Inventario_reperti

        inv_form = pyarchinit_Inventario_reperti(self.iface)
        inv_form.show()

        search_dict = {
            'sito': f"'{sito}'",
            'numero_inventario': numero_inventario
        }

        res = inv_form.DB_MANAGER.query_bool(search_dict, 'INVENTARIO_MATERIALI')
        if res:
            inv_form.DATA_LIST = res
            inv_form.REC_TOT = len(res)
            inv_form.REC_CORR = 0
            inv_form.BROWSE_STATUS = "b"
            inv_form.fill_fields(0)
            inv_form.set_rec_counter(len(res), 1)
            inv_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('find_not_found', inv=numero_inventario, sito=sito))

    def _open_tomba_form(self, sito, nr_scheda_taf):
        """Open Tomba form and navigate to record."""
        from .Tomba import pyarchinit_Tomba

        tomba_form = pyarchinit_Tomba(self.iface)
        tomba_form.show()

        search_dict = {
            'sito': f"'{sito}'",
            'nr_scheda_taf': nr_scheda_taf
        }

        res = tomba_form.DB_MANAGER.query_bool(search_dict, 'TOMBA')
        if res:
            tomba_form.DATA_LIST = res
            tomba_form.REC_TOT = len(res)
            tomba_form.REC_CORR = 0
            tomba_form.BROWSE_STATUS = "b"
            tomba_form.fill_fields(0)
            tomba_form.set_rec_counter(len(res), 1)
            tomba_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('grave_not_found', nr=nr_scheda_taf, sito=sito))

    def _open_struttura_form(self, sito, sigla, numero):
        """Open Struttura form and navigate to record."""
        from .Struttura import pyarchinit_Struttura

        struttura_form = pyarchinit_Struttura(self.iface)
        struttura_form.show()

        search_dict = {
            'sito': f"'{sito}'",
            'sigla_struttura': f"'{sigla}'",
            'numero_struttura': numero
        }

        res = struttura_form.DB_MANAGER.query_bool(search_dict, 'STRUTTURA')
        if res:
            struttura_form.DATA_LIST = res
            struttura_form.REC_TOT = len(res)
            struttura_form.REC_CORR = 0
            struttura_form.BROWSE_STATUS = "b"
            struttura_form.fill_fields(0)
            struttura_form.set_rec_counter(len(res), 1)
            struttura_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('structure_not_found', sigla=sigla, nr=numero, sito=sito))

    def _open_ut_form(self, progetto, nr_ut):
        """Open UT form and navigate to record."""
        from .UT import pyarchinit_UT

        ut_form = pyarchinit_UT(self.iface)
        ut_form.show()

        search_dict = {
            'progetto': f"'{progetto}'",
            'nr_ut': f"'{nr_ut}'"
        }

        res = ut_form.DB_MANAGER.query_bool(search_dict, 'UT')
        if res:
            ut_form.DATA_LIST = res
            ut_form.REC_TOT = len(res)
            ut_form.REC_CORR = 0
            ut_form.BROWSE_STATUS = "b"
            ut_form.fill_fields(0)
            ut_form.set_rec_counter(len(res), 1)
            ut_form.label_status.setText(self.tr_text('opened_from_search'))
        else:
            QMessageBox.information(self, self.tr_text('title_info'),
                                    self.tr_text('ut_not_found', nr=nr_ut, progetto=progetto))

    def open_image(self):
        """Open the selected image in the ImageViewer dialog."""
        if not self.current_selection:
            QMessageBox.information(self, self.tr_text('title_info'), self.tr_text('select_image_first'))
            return

        # Use resize filepath (thumb_resize_str + path_resize from MEDIA_THUMB)
        filepath = self.get_resize_filepath()

        if filepath and os.path.exists(filepath):
            from ..gui.imageViewer import ImageViewer
            dlg = ImageViewer()
            dlg.show_image(filepath)
            dlg.exec()
        else:
            # Fallback to original filepath
            filepath = self.get_original_filepath()
            if filepath and os.path.exists(filepath):
                if sys.platform == 'darwin':
                    subprocess.call(['open', filepath])
                elif sys.platform == 'win32':
                    os.startfile(filepath)
                else:
                    subprocess.call(['xdg-open', filepath])
            else:
                QMessageBox.warning(self, self.tr_text('title_warning'),
                                    self.tr_text('file_not_found', path=filepath))

    def export_image(self):
        """Export the selected image to a user-chosen location."""
        if not self.current_selection:
            QMessageBox.information(self, self.tr_text('title_info'), self.tr_text('select_image_first'))
            return

        # Try original filepath first, then resize filepath
        filepath = self.get_original_filepath()
        if not filepath or not os.path.exists(filepath):
            filepath = self.get_resize_filepath()

        if not filepath or not os.path.exists(filepath):
            QMessageBox.warning(self, self.tr_text('title_warning'), self.tr_text('source_not_found'))
            return

        # Get original filename
        filename = self.current_selection.get('filename', os.path.basename(filepath))

        # Ask user for save location
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            self.tr_text('export_image'),
            os.path.join(os.path.expanduser("~"), "Desktop", filename),
            self.tr_text('all_files')
        )

        if save_path:
            try:
                shutil.copy2(filepath, save_path)
                QMessageBox.information(self, self.tr_text('title_success'),
                                        self.tr_text('export_done', path=save_path))
            except Exception as e:
                QMessageBox.critical(self, self.tr_text('title_error'),
                                     self.tr_text('export_failed', error=str(e)))

    def open_media_manager(self):
        """Open the Media Manager dialog."""
        try:
            from .Image_viewer import Main
            dialog = Main(self.iface)
            dialog.show()
        except Exception as e:
            QMessageBox.warning(self, self.tr_text('title_error'),
                                self.tr_text('media_manager_failed', error=str(e)))
