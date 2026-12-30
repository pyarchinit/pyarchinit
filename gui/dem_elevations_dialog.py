# -*- coding: utf-8 -*-
"""«Quote dal DEM»: the elevation points filled from a DEM.

Opened from the US form (on its unit) and from the menu (on the points
selected on the map, or on the whole site). It stays open beside the map, so
that points can be drawn or selected while it is there.
"""
from __future__ import annotations

from qgis.core import QgsProject, QgsSettings
from qgis.gui import QgsMapLayerComboBox
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDialog,
                                 QFormLayout, QHBoxLayout, QHeaderView, QLabel,
                                 QPushButton, QTableWidget, QTableWidgetItem,
                                 QVBoxLayout)

from gui.dem_elevations_i18n import dem_text
from modules.gis import dem_elevations as dem_el
from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV

_open = None


def open_dem_elevations(parent, db_manager, site, unit=None):
    """Show the window; *unit* is (area, unit, unit type) or None."""
    global _open
    try:
        _open.close()
    except (AttributeError, RuntimeError):                    # none, or deleted
        pass
    _open = DemElevationsDialog(parent, db_manager, site, unit)
    _open.show()
    return _open


class DemElevationsDialog(QDialog):

    def __init__(self, parent, db_manager, site, unit=None, lang=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.lang = lang or (QgsSettings().value("locale/userLocale", "it", type=str) or "it")[:2]
        self.db_manager, self.site, self.unit = db_manager, str(site or ''), unit
        self.conn_str = db_manager.conn_str
        self.points = []
        self._build()
        self._remember_dem()
        self.combo_dem.layerChanged.connect(self.search)
        # `activated` is the hand of the user; layerChanged also comes when the
        # list moves on by itself because a DEM left the project
        self.combo_dem.activated.connect(self._new_points_again)
        self.combo_scope.currentIndexChanged.connect(self.search)
        self.check_walls.toggled.connect(self.search)
        self.combo_measure.currentTextChanged.connect(self._measure_changed)
        self.combo_measure.lineEdit().editingFinished.connect(self._new_points_again)
        self.check_new.toggled.connect(self._new_points)
        self.button_write.clicked.connect(self.write)
        self.button_close.clicked.connect(self.close)
        project = QgsProject.instance()
        project.layersWillBeRemoved.connect(self._leaving_project)
        project.layersAdded.connect(self._project_changed)
        project.layersRemoved.connect(self._project_changed)
        for layer in dem_el.loaded_points(views=True):
            layer.selectionChanged.connect(self._selection_changed)
        self._project_changed()

    def _t(self, key, **values):
        return dem_text(self.lang, key, **values)

    # ---------------------------------------------------------------- window

    def _build(self):
        self.setWindowTitle(self._t('title'))
        self.resize(560, 520)
        self.combo_dem = QgsMapLayerComboBox(self)
        self._keep_only_dems()
        self.combo_measure = QComboBox(self)
        self.combo_measure.setEditable(True)
        try:
            self.combo_measure.addItems(
                dem_el.measures_in_use(self.db_manager.engine, self.site))
        except Exception:                                     # noqa: BLE001
            pass                              # only suggestions: none, then
        self.combo_measure.setCurrentIndex(-1)
        self.combo_measure.lineEdit().setPlaceholderText(self._t('measure_hint'))
        self.combo_scope = QComboBox(self)
        if self.unit:
            self.combo_scope.addItem(
                self._t('scope_unit', area=self.unit[0], unit=self.unit[1]), 'unit')
        self.combo_scope.addItem('', 'selected')
        if self.site:
            self.combo_scope.addItem(self._t('scope_site', site=self.site), 'site')
        self._count_selected()
        if not self.unit and self.site and not dem_el.selected_points(self.conn_str):
            self.combo_scope.setCurrentIndex(self.combo_scope.findData('site'))
        self.check_walls = QCheckBox(self._t('walls'), self)
        self.check_walls.setToolTip(self._t('walls_tip'))
        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels(self._t('columns').split('|'))
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().hide()
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.label = QLabel(self)
        self.label.setWordWrap(True)
        self.check_new = QCheckBox(self._t('new'), self)
        self.label_new = QLabel(self)
        self.label_new.setWordWrap(True)
        self.button_write = QPushButton(self._t('write'), self)
        self.button_close = QPushButton(self._t('close'), self)

        form = QFormLayout()
        form.addRow(self._t('dem'), self.combo_dem)
        form.addRow(self._t('measure'), self.combo_measure)
        form.addRow(self._t('which'), self.combo_scope)
        form.addRow('', self.check_walls)
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.button_close)
        buttons.addWidget(self.button_write)
        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(self.table)
        layout.addWidget(self.label)
        layout.addWidget(self.check_new)
        layout.addWidget(self.label_new)
        layout.addLayout(buttons)

    def _keep_only_dems(self):
        self.combo_dem.setExceptedLayerList(
            [l for l in QgsProject.instance().mapLayers().values() if not dem_el.is_dem(l)])

    def _remember_dem(self):
        """The DEM already feeding the new points comes back with its tick."""
        layers = dem_el.loaded_points()
        dem = QgsProject.instance().mapLayer(dem_el.dem_in_use(layers))
        if dem is not None:
            self.combo_dem.setLayer(dem)
            for layer in layers:
                index = layer.fields().indexOf('unita_misu_q')
                measure = layer.defaultValueDefinition(index).expression().strip("'")
                if measure:
                    self.combo_measure.setEditText(measure.replace("''", "'"))
                    break
            self.check_new.setChecked(True)

    def _count_selected(self):
        index = self.combo_scope.findData('selected')
        count = sum(len(g) for g in dem_el.selected_points(self.conn_str).values())
        self.combo_scope.setItemText(index, self._t('scope_selected', n=count))

    def dem(self):
        layer = self.combo_dem.currentLayer()
        return layer if dem_el.is_dem(layer) else None

    def measure(self):
        return self.combo_measure.currentText().strip()

    # ------------------------------------------------------- points already there

    def search(self, *_):
        self.points = []
        self.table.setRowCount(0)
        dem, scope = self.dem(), self.combo_scope.currentData()
        if dem is None:
            self.label.setText(self._t('no_dem'))
        else:
            try:
                self.points = dem_el.find_points(
                    self.conn_str, dem, self.site,
                    unit=self.unit if scope == 'unit' else None,
                    selected=(dem_el.selected_points(self.conn_str)
                              if scope == 'selected' else None),
                    walls=self.check_walls.isChecked())
                self._show_points()
            except Exception as e:                            # noqa: BLE001
                self.label.setText(self._t('error', error=e))
        self._measure_changed()

    def _show_points(self):
        layer, wall = UNIT_TYPE_ABBREV.get(self.lang, UNIT_TYPE_ABBREV['en'])
        self.table.setRowCount(len(self.points))
        for row, point in enumerate(self.points):
            value = (self._t('no_value') if point.value is None else '%.2f' % point.value)
            kind = wall if point.table == dem_el.USM_POINTS else layer
            for column, text in enumerate((kind, point.area, point.unit, value)):
                self.table.setItem(row, column, QTableWidgetItem(text))
        good = sum(p.value is not None for p in self.points)
        self.label.setText(self._t('found', n=len(self.points), ok=good,
                                   no=len(self.points) - good)
                           if self.points else self._t('nothing'))

    def write(self, *_):
        try:
            written = dem_el.write_elevations(
                self.db_manager.engine, self.points, self.dem().name(), self.measure())
        except Exception as e:                                # noqa: BLE001
            self.label.setText(self._t('error', error=e))
            return
        self.search()
        message = self._t('written', n=written)
        if self.unit and written:
            message += ' ' + self._t('done_unit')
        self.label.setText(message)

    # ---------------------------------------------------------- points to come

    def _new_points(self, *_):
        layers, self_text = dem_el.loaded_points(), ''
        if not self.check_new.isChecked():
            for layer in layers:
                dem_el.stop_new_points(layer)
        elif self.dem() is not None and self.measure():
            ready = dem_el.fill_new_points(layers, self.dem(), self.measure())
            self_text = self._t('new_tip' if ready else 'new_failed')
        self.label_new.setText(self_text)

    def _new_points_again(self, *_):
        if self.check_new.isChecked():
            self._new_points()

    # ------------------------------------------------------------- what changed

    def _measure_changed(self, *_):
        ready = bool(self.dem() and self.measure())
        self.button_write.setEnabled(
            ready and any(p.value is not None for p in self.points))
        self.button_write.setToolTip('' if self.measure() else self._t('need_measure'))
        layers = dem_el.loaded_points()
        self.check_new.setEnabled(bool(layers) and (ready or self.check_new.isChecked()))
        if not layers:
            self.label_new.setText(self._t('no_layer'))
        elif self.label_new.text() == self._t('no_layer'):
            self.label_new.clear()

    def _leaving_project(self, ids):
        """A DEM taken out of the project is not replaced by the next in the
        list without anybody asking: the new points go back to by hand."""
        if dem_el.dem_in_use(dem_el.loaded_points()) in ids:
            self.check_new.setChecked(False)

    def _selection_changed(self, *_):
        self._count_selected()
        if self.combo_scope.currentData() == 'selected':
            self.search()

    def _project_changed(self, layers=()):
        for layer in layers:
            if not isinstance(layer, str) and layer in dem_el.loaded_points(views=True):
                layer.selectionChanged.connect(self._selection_changed)
        self._keep_only_dems()
        self._count_selected()
        self._new_points_again()
        self.search()

    def done(self, result):
        self._disconnect()
        super().done(result)

    def closeEvent(self, event):
        self._disconnect()
        super().closeEvent(event)

    def _disconnect(self):
        project = QgsProject.instance()
        signals = [(project.layersWillBeRemoved, self._leaving_project),
                   (project.layersAdded, self._project_changed),
                   (project.layersRemoved, self._project_changed)]
        signals += [(l.selectionChanged, self._selection_changed)
                    for l in dem_el.loaded_points(views=True)]
        for signal, slot in signals:
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):                 # already gone
                pass
