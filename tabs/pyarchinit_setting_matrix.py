#! /usr/bin/env python
# -*- coding: utf 8 -*-
"""
/***************************************************************************
        pyArchInit Plugin  - A QGIS plugin to manage archaeological dataset
                             stored in Postgres
                             -------------------
    begin                : 2007-12-01
    copyright            : (C) 2021 by Enzo Cocca <enzo.ccc@gmail.com>
    email                : mandoluca at gmail.com
 ***************************************************************************/
/***************************************************************************
 *                                                                          *
 *   This program is free software; you can redistribute it and/or modify   *
 *   it under the terms of the GNU General Public License as published by   *
 *   the Free Software Foundation; either version 2 of the License, or      *
 *   (at your option) any later version.                                    *                                                                       *
 ***************************************************************************/
"""
import os
from qgis.PyQt.QtCore import *
from qgis.PyQt.QtGui import QColor, QIcon
from qgis.PyQt.QtWidgets import *
from qgis.PyQt.uic import loadUiType

from ..gui.pyarchinitConfigDialog import pyArchInitDialog_Config
from ..modules.utility.combo_codes import restore_source_texts

_UI_PATH = os.path.join(os.path.dirname(__file__), os.pardir, 'gui', 'ui', 'Setting_Matrix.ui')
MAIN_DIALOG_CLASS, _ = loadUiType(_UI_PATH)
_GRAPHVIZ_BOXES = ['combo_box'] + ['combo_box_%d' % n for n in range(2, 41)]


class Setting_Matrix(QDialog,MAIN_DIALOG_CLASS):
    
    def __init__(self):
        super().__init__()
        self.setupUi(self) 
        # Shapes, styles, arrows and colours are Graphviz keywords: the
        # catalogues translated them («kasten», «tricou», «rempli» …) and dot
        # rejected the matrix. Those boxes (combo_box*) show their .ui text
        # again; the poster boxes stay translated (read by position).
        restore_source_texts(self, _UI_PATH, names=_GRAPHVIZ_BOXES)
    