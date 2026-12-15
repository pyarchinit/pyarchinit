# -*- coding: utf-8 -*-
"""Combo boxes whose items are code names, not words (15 December 2026).

The import tab of the configuration dialog reads the mapper class from
``comboBox_mapper_read`` (``US``, ``POTTERY``, ``TMA_MATERIALI`` …) and the
geometry mapper from ``comboBox_geometry_read`` (``PYUS``, ``PYQUOTEUSM`` …).
Their items come from the ``.ui``, so Qt runs them through the translator:
the Arabic, Catalan, German, Greek, English, Spanish, French, Italian,
Portuguese and (partly) Polish catalogues turned «POTTERY» into «CERAMICA»,
«PYUSM» into «PYWSU» … and the import looked for a mapper class with that
name. The same happened to the PostgreSQL ``sslmode`` box («permetti» saved
in config.cfg and passed to libpq) and to «Si/No» of the experimental box.

Here every item carries its code in ``Qt.UserRole``, taken from the source
text of the ``.ui`` (so an item added to the ``.ui`` is covered without
touching this file), and the code reads the code, never the visible text:
whatever a translation does — today or in a future catalogue — cannot
reach the mapper lookup.
"""
from __future__ import annotations

import os
import xml.etree.ElementTree as ET

try:  # Qt is only needed by the functions that touch a widget
    from qgis.PyQt.QtCore import Qt
    CODE_ROLE = Qt.UserRole + 7
except Exception:  # pragma: no cover - pure-python use (tests reading the .ui)
    CODE_ROLE = 0x0100 + 7

_HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_UI = os.path.normpath(os.path.join(_HERE, os.pardir, os.pardir, 'gui', 'ui',
                                          'pyarchinitConfigDialog.ui'))

# The combo boxes of the configuration dialog whose items are identifiers.
# Value: True when the visible text is put back to the code (a table or
# mapper name, a libpq keyword: pyArchInit shows those as they are), False
# when the visible text stays translated and only the stored code is fixed.
CONFIG_CODE_COMBOS = {
    'comboBox_mapper_read': True,
    'comboBox_geometry_read': True,
    'comboBox_server_rd': True,
    'comboBox_server_wt': True,
    'comboBox_Database': True,
    'comboBox_sslmode': True,
    'comboBox_experimental': False,
}
# Items that keep their translation even in a "code" combo box: «ALL» is a
# word, not a table, and reads better in the user's language.
TRANSLATABLE_ITEMS = {'comboBox_mapper_read': ('ALL',)}

# libpq's sslmode keywords
SSLMODES = ('disable', 'allow', 'prefer', 'require', 'verify-ca', 'verify-full')
# What the catalogues turned them into before this fix, so a config.cfg saved
# in the meantime still connects.
_SSLMODE_TRANSLATIONS = {
    'permetti': 'allow', 'preferisci': 'prefer', 'richiedi': 'require', 'disabilita': 'disable',
    'erlauben': 'allow', 'bevorzugen': 'prefer', 'erforderlich': 'require', 'deaktivieren': 'disable',
    'permitir': 'allow', 'preferir': 'prefer', 'requerir': 'require', 'deshabilitar': 'disable',
    'permetre': 'allow', 'desactivar': 'disable',
    'autoriser': 'allow', 'préférer': 'prefer', 'exiger': 'require', 'désactiver': 'disable',
    'permite': 'allow', 'prefera': 'prefer', 'cere': 'require', 'dezactivați': 'disable',
    'السماح': 'allow', 'تفضيل': 'prefer', 'مطلوب': 'require', 'تعطيل': 'disable',
}

# «Yes» of the experimental box in every language pyArchInit speaks (the
# box used to save its translated text in config.cfg).
EXPERIMENTAL_YES_VALUES = ('Si', 'Sì', 'Yes', 'Ja', 'Oui', 'Sí', 'نعم', 'Ναι', 'Sim', 'Tak', 'Da')


def ui_combo_sources(ui_path=CONFIG_UI, names=None):
    """{combo name: [source text of every item, in order]} read from a .ui.

    An item with no text is ''. ``names`` limits the result to those boxes.
    """
    out = {}
    for w in ET.parse(ui_path).iter('widget'):
        if w.get('class') != 'QComboBox':
            continue
        name = w.get('name')
        if names is not None and name not in names:
            continue
        items = []
        for item in w.findall('item'):
            node = item.find("property[@name='text']/string")
            items.append((node.text or '') if node is not None else '')
        if items:
            out[name] = items
    return out


def tag_combo(combo, codes, show_codes=True, translatable=()):
    """Give each item of ``combo`` its code (``CODE_ROLE``).

    With ``show_codes`` the visible text goes back to the code as well,
    except for the items in ``translatable``. Items beyond ``codes`` (added
    by the code at run time) are left alone.
    """
    for index, code in enumerate(codes):
        if index >= combo.count():
            break
        combo.setItemData(index, code, CODE_ROLE)
        if show_codes and code not in translatable and combo.itemText(index) != code:
            combo.setItemText(index, code)


def combo_code(combo):
    """The code of what ``combo`` shows.

    An editable box whose text was cleared (the import tab clears the mapper
    box when a geometry is picked, and the other way round) gives ''. A
    text typed by hand is matched to an item (its visible text or its code,
    case-insensitively); failing that it is returned as typed.
    """
    text = combo.currentText()
    if not text.strip():
        return ''
    index = combo.currentIndex()
    if index >= 0 and combo.itemText(index) == text:
        code = combo.itemData(index, CODE_ROLE)
        return code if code is not None else text
    wanted = text.strip().casefold()
    for i in range(combo.count()):
        code = combo.itemData(i, CODE_ROLE)
        if combo.itemText(i).strip().casefold() == wanted or (
                code is not None and str(code).casefold() == wanted):
            return code if code is not None else combo.itemText(i)
    return text.strip()


def select_code(combo, code):
    """Make ``combo`` show the item whose code is ``code``; False if none."""
    for i in range(combo.count()):
        if combo.itemData(i, CODE_ROLE) == code:
            combo.setCurrentIndex(i)
            return True
    return False


def tag_config_dialog(dialog, ui_path=CONFIG_UI):
    """Tag the code combo boxes of the configuration dialog (after setupUi)."""
    sources = ui_combo_sources(ui_path, CONFIG_CODE_COMBOS)
    for name, show in CONFIG_CODE_COMBOS.items():
        combo = getattr(dialog, name, None)
        if combo is None or name not in sources:
            continue
        tag_combo(combo, sources[name], show_codes=show,
                  translatable=TRANSLATABLE_ITEMS.get(name, ()))


def restore_source_texts(dialog, ui_path, names=None):
    """Put back the .ui source text of every static item of the combo boxes.

    For dialogs whose items are keywords of another program (the Graphviz
    shapes, styles and colours of the matrix settings) and must never be
    translated. Each item also gets its code.
    """
    for name, codes in ui_combo_sources(ui_path, names).items():
        combo = getattr(dialog, name, None)
        if combo is not None:
            tag_combo(combo, codes, show_codes=True)


def normalize_sslmode(value, default='allow'):
    """A libpq sslmode keyword from whatever config.cfg holds."""
    text = str(value or '').strip()
    if text in SSLMODES:
        return text
    lowered = text.casefold()
    if lowered in SSLMODES:
        return lowered
    return _SSLMODE_TRANSLATIONS.get(text, _SSLMODE_TRANSLATIONS.get(lowered, default))


def experimental_code(value):
    """'Si' or 'No' from the stored value of the experimental option."""
    return 'Si' if str(value or '').strip() in EXPERIMENTAL_YES_VALUES else 'No'


def mapper_table(code):
    """The database table behind a mapper class name ('US' -> 'us_table')."""
    if not code or code == 'ALL':
        return None
    try:
        from sqlalchemy.orm import class_mapper
        from ..db import pyarchinit_db_mapper as mapper
        cls = getattr(mapper, code, None)
        if cls is None:
            return None
        return class_mapper(cls).persist_selectable.name
    except Exception:
        return None
