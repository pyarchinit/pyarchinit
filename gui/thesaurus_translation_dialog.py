# -*- coding: utf-8 -*-
"""«Aggiungi traduzione» della scheda Thesaurus (5.32.0): la stessa voce, con
la stessa sigla, in una lingua che non ce l'ha ancora."""
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QFormLayout, QLabel,
                                 QLineEdit, QMessageBox, QTextEdit, QVBoxLayout)

from modules.db.thesaurus_example import lang2, norm, suggestion
from modules.utility.thesaurus_messages import LANGUAGE_NAMES, language_name, th_text


class ThesaurusTranslationDialog(QDialog):
    def __init__(self, row, translations, list_rows, lang, parent=None):
        """``row``: la voce aperta; ``translations``: le sue traduzioni;
        ``list_rows``: tutte le righe della lista, per i doppioni."""
        super().__init__(parent)
        self.L, self._row, self._rows = lang, row, list_rows
        self._auto = ("", "")
        self.setWindowTitle(th_text(lang, "button"))
        present = [lang2(row.lingua)] + sorted({lang2(r.lingua) for r in translations})
        self.missing = [c for c in LANGUAGE_NAMES if c not in present]

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(th_text(lang, "entry", text=row.sigla_estesa,
                                        lang=language_name(row.lingua), sigla=row.sigla)))
        done = QLabel(th_text(lang, "already", langs=", ".join(language_name(c) for c in present)))
        done.setWordWrap(True)
        layout.addWidget(done)
        form = QFormLayout()
        self.combo = QComboBox()
        for c in self.missing:
            self.combo.addItem(LANGUAGE_NAMES[c], c)
        self.term, self.descr = QLineEdit(), QTextEdit()
        form.addRow(th_text(lang, "language"), self.combo)
        form.addRow(th_text(lang, "term"), self.term)
        form.addRow(th_text(lang, "description"), self.descr)
        layout.addLayout(form)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save
                                        | QDialogButtonBox.StandardButton.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.combo.currentIndexChanged.connect(self._propose)
        # si parte dalla lingua dell'utente, se è quella che manca
        if lang2(lang) in self.missing:
            self.combo.setCurrentIndex(self.missing.index(lang2(lang)))
        self._propose()

    def language(self):
        return self.combo.currentData() or ""

    def values(self):
        return self.language(), self.term.text().strip(), self.descr.toPlainText().strip()

    def _propose(self, *_):
        """Una voce d'esempio ha già la sua traduzione: la si propone, senza
        coprire quello che l'utente ha scritto."""
        if (self.term.text(), self.descr.toPlainText()) != self._auto:
            return
        r = self._row
        self._auto = suggestion(r.nome_tabella, r.tipologia_sigla, r.sigla_estesa,
                                r.lingua, self.language()) or ("", "")
        self.term.setText(self._auto[0])
        self.descr.setPlainText(self._auto[1])

    def problem(self):
        code, text, _ = self.values()
        if not text:
            return th_text(self.L, "empty")
        for r in self._rows:
            if lang2(r.lingua) == code and norm(r.sigla_estesa) == norm(text):
                return th_text(self.L, "duplicate", text=text, lang=language_name(code))
        return ""

    def accept(self):
        problem = self.problem()
        if problem:
            QMessageBox.warning(self, th_text(self.L, "warning"), problem,
                                QMessageBox.StandardButton.Ok)
            return
        super().accept()
