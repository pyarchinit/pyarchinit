# -*- coding: utf-8 -*-
"""Segnala nelle tendine le voci del thesaurus che vengono da un'altra
lingua: «Strato di cenere (it)» (5.32.0).

La sigla della lingua si **disegna** soltanto: il testo della voce, e quindi
quello che si salva nel record, resta «Strato di cenere».
"""
from qgis.PyQt.QtWidgets import QComboBox, QStyledItemDelegate

from modules.db.thesaurus_lookup import fallback_language


class FallbackDelegate(QStyledItemDelegate):
    def __init__(self, parent=None, tables=None):
        super().__init__(parent)
        self._tables = tables

    def initStyleOption(self, option, index):
        super().initStyleOption(option, index)
        lang = fallback_language(option.text, self._tables)
        if lang:
            option.text = "%s (%s)" % (option.text, lang)


def mark_combo(combo, tables=None):
    combo.setItemDelegate(FallbackDelegate(combo, tables))


def mark_form(form, *tables):
    """Su ogni tendina di una scheda; ``tables``: i nomi con cui la scheda
    legge il thesaurus (``us_table``, …)."""
    names = set(tables) or None
    for combo in form.findChildren(QComboBox):
        mark_combo(combo, names)
