# -*- coding: utf-8 -*-
"""Which parts of the US form are shown for each unit type.

A layer has no building technique and a wall has one length, the USM one;
a document or an extractor has no measures at all. The form hides what does
not concern the unit at hand, with three rules:

* nothing is ever cleared: hiding is only about what is on screen;
* the type alone decides. When something hidden holds a value, a button under
  the unit type says so and brings it back: it is seen on request, and saved
  in any case;
* while searching, or with a type nobody knows, everything is visible.
"""
from __future__ import annotations

import re

from qgis.PyQt.QtCore import QEvent, QObject, Qt
from qgis.PyQt.QtGui import QValidator
from qgis.PyQt.QtWidgets import (QComboBox, QFrame, QLineEdit, QScrollArea, QTableWidget,
                                 QTextEdit, QVBoxLayout, QWidget)

from modules.utility.pyarchinit_i18n_stratigraphic import (
    get_unit_type_items, is_us_type, is_usm_type)

#: Nodes of the Extended Matrix that are not something found in the ground.
PARADATA_TYPES = frozenset({'DOC', 'Extractor', 'Combinar', 'property', 'CON'})

PHYSICAL_TAB = 'tab_3'
MEASURES_TAB = 'tab_7'
USM_TABS = ('tab_6', 'tab_9', 'tab_8')
#: Every tab this module may hide; the others are not its business.
MANAGED_TABS = (PHYSICAL_TAB, MEASURES_TAB) + USM_TABS

#: Same measure as «Lunghezza USM»: on a wall only that one is asked for.
US_LENGTH = ('label_87', 'lineEdit_lunghezza_max')


def kind_of_unit(unit_type):
    """'us', 'usm', 'paradata', or None for an empty or unknown type."""
    code = str(unit_type or '').strip()
    if is_usm_type(code):
        return 'usm'
    if code in PARADATA_TYPES:
        return 'paradata'
    if is_us_type(code) or code in get_unit_type_items('it'):
        return 'us'
    return None


def tabs_to_hide(kind):
    if kind == 'us':
        return USM_TABS
    if kind == 'paradata':
        return MANAGED_TABS
    return ()


def _filled(text):
    return str(text or '').strip() not in ('', 'None')


def has_values(widget):
    """True when any field inside *widget* holds something."""
    for field in widget.findChildren(QLineEdit):
        if _filled(field.text()):
            return True
    for field in widget.findChildren(QComboBox):
        if _filled(field.currentText()):
            return True
    for field in widget.findChildren(QTextEdit):
        if _filled(field.toPlainText()):
            return True
    for table in widget.findChildren(QTableWidget):
        for row in range(table.rowCount()):
            for column in range(table.columnCount()):
                item = table.item(row, column)
                if item is not None and _filled(item.text()):
                    return True
    return False


def show_for_unit_type(form, unit_type, searching=False, with_values=False):
    """Show in *form* only what concerns *unit_type*.

    ``with_values``: also what does not concern it but holds a value, which is
    what the button asks for.
    """
    tabs = form.tabWidget
    if not hasattr(tabs, 'setTabVisible'):       # Qt < 5.15
        form.pushButton_hidden_data.hide()
        return
    kind = None if searching else kind_of_unit(unit_type)

    hidden = list(tabs_to_hide(kind))
    filled = [name for name in hidden if has_values(getattr(form, name))]
    hide_length = kind == 'usm'
    length_filled = hide_length and _filled(form.lineEdit_lunghezza_max.text())
    if with_values:
        hidden = [name for name in hidden if name not in filled]
        hide_length = hide_length and not length_filled
    # Leave a tab before it disappears, or Qt opens whichever comes next.
    if tabs.currentWidget() in [getattr(form, name) for name in hidden]:
        landing = MEASURES_TAB if kind == 'us' else 'tab'
        tabs.setCurrentWidget(getattr(form, landing))
    for name in MANAGED_TABS:
        index = tabs.indexOf(getattr(form, name))
        if index >= 0:
            tabs.setTabVisible(index, name not in hidden)
    for name in US_LENGTH:
        getattr(form, name).setVisible(not hide_length)

    names = [tabs.tabText(tabs.indexOf(getattr(form, name))) for name in filled]
    if length_filled:
        names.append(form.label_87.text())
    form.pushButton_hidden_data.setToolTip(', '.join(names))
    form.pushButton_hidden_data.setVisible(bool(names) and not with_values)


class _WheelScrollsThePage(QObject):
    """The wheel over a combo box scrolls the tab, it does not change the value."""

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Wheel:
            bar = self.parent().verticalScrollBar()
            pixels = event.pixelDelta().y()               # trackpads have these
            bar.setValue(bar.value() - (pixels or event.angleDelta().y() // 2))
            event.accept()
            return True
        return False


def tidy_layouts(form):
    """Let the tall tabs scroll instead of squeezing what they hold.

    The tabs may get lower than their content; Qt then drew buttons over
    tables and combo boxes over labels.
    """
    for name in MANAGED_TABS:
        page = getattr(form, name)
        if page.findChild(QScrollArea, name + '_scroll') is not None:
            continue
        content = QWidget()
        content.setObjectName(name + '_content')
        if page.layout() is not None:
            content.setLayout(page.layout())            # the fields follow it
        else:                                           # placed by coordinates
            size = page.childrenRect().adjusted(0, 0, 10, 10)
            for child in page.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
                child.setParent(content)
            content.setMinimumSize(size.right(), size.bottom())
        scroll = QScrollArea(page)
        scroll.setObjectName(name + '_scroll')
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(content)
        outer = QVBoxLayout(page)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)
        wheel = _WheelScrollsThePage(scroll)
        for combo in content.findChildren(QComboBox):
            combo.installEventFilter(wheel)
        for table in content.findChildren(QTableWidget):
            if table.columnCount() == 1:                   # its title was cut
                table.horizontalHeader().setStretchLastSection(True)


#: The fields of the measures tab: Numeric(6, 2) in PostgreSQL.
MEASURE_FIELDS = tuple('lineEdit_' + name for name in (
    'lunghezza_max', 'larghezza_media', 'altezza_max', 'altezza_min',
    'profondita_min', 'profondita_max', 'quota_abs', 'quota_relativa',
    'quota_max_abs', 'quota_max_rel', 'quota_min_abs', 'quota_min_rel'))


class MeasureValidator(QValidator):
    """Four digits and two decimals, as the column holds; a comma is a dot."""

    def validate(self, text, position):
        text = text.replace(',', '.')
        if text in ('', '-', '.', '-.'):
            return (QValidator.State.Acceptable if not text
                    else QValidator.State.Intermediate), text, position
        valid = re.fullmatch(r'-?[0-9]{0,4}(\.[0-9]{0,2})?', text)
        return (QValidator.State.Acceptable if valid
                else QValidator.State.Invalid), text, position

    def fixup(self, text):
        return ''                        # a lone sign or dot is not a number


def set_up_measures(form):
    for name in MEASURE_FIELDS:
        field = getattr(form, name)
        field.setValidator(MeasureValidator(field))
