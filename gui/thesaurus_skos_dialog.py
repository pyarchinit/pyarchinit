# -*- coding: utf-8 -*-
"""«Importa da SKOS» della scheda Thesaurus (5.33.0): la fonte, le liste e le
lingue, l'anteprima; si scrive solo ciò che è selezionato e confermato."""
from qgis.PyQt.QtCore import Qt, QUrl
from qgis.PyQt.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel,
                                 QListWidget, QListWidgetItem, QMessageBox, QPushButton, QSplitter, QTreeWidget,
                                 QTreeWidgetItem, QVBoxLayout, QWidget)

from modules.db import skos_import as skos
from modules.db.thesaurus_example import lang2
from modules.utility.thesaurus_messages import LANGUAGE_NAMES, th_text

MAX_BYTES = 20 * 1024 * 1024
_CHECKED, _UNCHECKED = Qt.CheckState.Checked, Qt.CheckState.Unchecked
_ROLE = Qt.ItemDataRole.UserRole


def download(url):
    """Il testo all'indirizzo, con la rete e il proxy di QGIS."""
    from qgis.core import QgsBlockingNetworkRequest
    from qgis.PyQt.QtNetwork import QNetworkRequest
    request = QgsBlockingNetworkRequest()
    if request.get(QNetworkRequest(QUrl(url)), True) != QgsBlockingNetworkRequest.ErrorCode.NoError:
        raise OSError(request.errorMessage() or url)
    data = bytes(request.reply().content())
    if len(data) > MAX_BYTES:
        raise ValueError("> %d MB" % (MAX_BYTES // 1024 // 1024))
    return data.decode("utf-8")


class ThesaurusSkosDialog(QDialog):
    def __init__(self, manager, lang, list_names, sheet_name, parent=None):
        """``list_names``: {tabella: {codice: {lingua: nome}}}; ``sheet_name``:
        dalla tabella al nome della scheda."""
        super().__init__(parent)
        self.manager, self.L = manager, lang2(lang)
        self._list_names, self._sheet_name = list_names, sheet_name
        self.lists, self.imported, self._busy = [], False, False
        self.setWindowTitle(self._t("button"))
        self.resize(1000, 640)

        self.sheet = QComboBox()
        for table in skos.MODULES:
            self.sheet.addItem(sheet_name(table), table)
        self.btn_download = QPushButton(self._t("download"))
        self.btn_file = QPushButton(self._t("file"))
        top = QHBoxLayout()
        for w in (QLabel(self._t("sheet")), self.sheet, self.btn_download, self.btn_file):
            top.addWidget(w)
        top.addStretch(1)
        self.info = self._label(self._t("start"))

        self.list_view, self.lang_view = QListWidget(), QListWidget()
        left = QWidget()
        side = QVBoxLayout(left)
        side.setContentsMargins(0, 0, 0, 0)
        side.addWidget(QLabel(self._t("lists")))
        side.addWidget(self.list_view, 3)
        side.addWidget(QLabel(self._t("languages")))
        side.addWidget(self.lang_view, 2)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels([self._t("status"), self._t("code"), th_text(self.L, "term"),
                                   self._t("adds"), self._t("yours")])
        for column, width in enumerate((190, 70, 230, 100)):
            self.tree.setColumnWidth(column, width)
        split = QSplitter(Qt.Orientation.Horizontal)
        split.addWidget(left)
        split.addWidget(self.tree)
        split.setStretchFactor(1, 1)
        split.setSizes([280, 720])

        self.show_present = QCheckBox(self._t("show_present"))
        self.count = QLabel("")
        self.btn_import = QPushButton(self._t("import"))
        for b in (self.btn_download, self.btn_file, self.btn_import):
            b.setAutoDefault(False)
        bottom = QHBoxLayout()
        bottom.addWidget(self.show_present)
        bottom.addStretch(1)
        bottom.addWidget(self.count)
        bottom.addWidget(self.btn_import)
        layout = QVBoxLayout(self)
        layout.addLayout(top)
        layout.addWidget(self.info)
        layout.addWidget(split, 1)
        layout.addWidget(self._label(self._t("hint")))
        layout.addLayout(bottom)

        for code, name in LANGUAGE_NAMES.items():
            self._checkable(self.lang_view, name, code, code == self.L)
        self.btn_download.clicked.connect(self.on_download)
        self.btn_file.clicked.connect(self.on_file)
        self.btn_import.clicked.connect(self.on_import)
        self.list_view.itemChanged.connect(self.refresh)
        self.lang_view.itemChanged.connect(self.refresh)
        self.show_present.toggled.connect(self.refresh)
        self.tree.itemChanged.connect(self._update_count)
        self._update_count()

    # ── aiuti ──
    def _t(self, key, **values):
        return th_text(self.L, "skos_" + key, **values)

    @staticmethod
    def _label(text):
        # il testo può venire dal file: mai interpretarlo come HTML
        label = QLabel(text)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setWordWrap(True)
        return label

    @staticmethod
    def _checkable(view, text, data, checked):
        item = QListWidgetItem(text)
        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
        item.setCheckState(_CHECKED if checked else _UNCHECKED)
        item.setData(_ROLE, data)
        view.addItem(item)
        return item

    @staticmethod
    def _checked(view):
        items = [view.item(i) for i in range(view.count())]
        return [i.data(_ROLE) for i in items if i.checkState() == _CHECKED]

    def list_title(self, x):
        names = self._list_names.get(x.table, {}).get(x.code, {})
        return "%s %s" % (x.code, names.get(self.L) or names.get("en") or x.title)

    def _box(self, icon, text, buttons=QMessageBox.StandardButton.Ok):
        """Una finestra che mostra il testo com'è (può contenere parti del file)."""
        box = QMessageBox(icon, self._t("button"), text, buttons, self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        return box.exec()

    # ── fonte ──
    def on_download(self):
        url = skos.REPOSITORY % skos.MODULES[self.sheet.currentData()]
        self.load(lambda: download(url), "ExtendedMatrix/vocabularies")

    def on_file(self):
        path, _ = QFileDialog.getOpenFileName(self, self._t("file"), "", "SKOS Turtle (*.ttl)")
        if path:
            self.load(lambda: self._read(path), path)

    @staticmethod
    def _read(path):
        with open(path, "rb") as fh:
            data = fh.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("> %d MB" % (MAX_BYTES // 1024 // 1024))
        return data.decode("utf-8")

    def load(self, reader, source):
        """Legge la fonte; se non si può, resta quella di prima."""
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            lists, problem = skos.read_lists(reader()), ""
            if not lists:
                problem = self._t("no_lists")
        except Exception as e:  # noqa: BLE001
            problem = self._t("error", error=e)
        finally:
            QApplication.restoreOverrideCursor()
        if problem:
            self._box(QMessageBox.Icon.Warning, problem)
            return False
        self.lists = lists
        self.info.setText(self._t("info", source=source, license=lists[0].license or "—",
                                  version=lists[0].version or "—"))
        self._busy = True
        self.list_view.clear()
        for i, x in enumerate(lists):
            self._checkable(self.list_view, self.list_title(x), i, True)
        # quanti termini ha la fonte in ogni lingua
        for item in map(self.lang_view.item, range(self.lang_view.count())):
            code = item.data(_ROLE)
            item.setText("%s (%d)" % (LANGUAGE_NAMES[code], sum(
                code in c.labels for x in lists for c in x.concepts)))
        self._busy = False
        self.refresh()
        return True

    # ── anteprima ──
    def refresh(self, *_):
        if self._busy:
            return
        languages = self._checked(self.lang_view)
        self._busy = True
        try:
            self.tree.clear()
            rows = {}
            for i in self._checked(self.list_view):
                x = self.lists[i]
                if x.table not in rows:
                    rows[x.table] = self.manager.thesaurus_rows(x.table)
                proposals = skos.plan(x, [r for r in rows[x.table] if str(r.tipologia_sigla) == x.code],
                                      languages)
                if not self.show_present.isChecked():
                    proposals = [p for p in proposals if p.status != skos.PRESENT]
                if proposals:
                    self._add_list(x, proposals)
        except Exception as e:  # noqa: BLE001
            self._box(QMessageBox.Icon.Warning, str(e))
        finally:
            self._busy = False
        self._update_count()

    def _add_list(self, x, proposals):
        top = QTreeWidgetItem([self.list_title(x)])
        self.tree.addTopLevelItem(top)
        top.setFirstColumnSpanned(True)
        for p in proposals:
            labels = p.concept.labels
            term = labels.get(self.L) or labels.get("it") or next(iter(labels.values()))
            entries = list(p.add.items()) + [(l, (t, d)) for l, (_, t, d) in p.replace.items()]
            item = QTreeWidgetItem([
                self._t(p.status), p.sigla, term, ", ".join(l for l, _ in entries),
                "; ".join("%s (%s)" % (r.sigla_estesa, l) for l, (r, _, _) in p.replace.items())])
            item.setToolTip(3, "\n".join("%s: %s" % (l, t.replace("<", "‹")) for l, (t, _) in entries))
            if entries:
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(0, _UNCHECKED if p.status == skos.DIFFERENT else _CHECKED)
            item.setData(0, _ROLE, p)
            top.addChild(item)
        if any(c.flags() & Qt.ItemFlag.ItemIsUserCheckable and c.data(0, Qt.ItemDataRole.CheckStateRole) is not None
               for c in map(top.child, range(top.childCount()))):
            top.setFlags(top.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsAutoTristate)
        top.setExpanded(True)

    def proposals(self, selected=True):
        """Le proposte importabili (o solo quelle selezionate)."""
        out = []
        for i in range(self.tree.topLevelItemCount()):
            top = self.tree.topLevelItem(i)
            for c in map(top.child, range(top.childCount())):
                p = c.data(0, _ROLE)
                if (p.add or p.replace) and (not selected or c.checkState(0) == _CHECKED):
                    out.append(p)
        return out

    def _update_count(self, *_):
        if self._busy:
            return
        n, total = len(self.proposals()), len(self.proposals(False))
        self.count.setText("" if not self.lists else self._t("selected", selected=n, total=total) if total
                           else self._t("nothing"))
        self.btn_import.setEnabled(n > 0)

    # ── scrittura ──
    def on_import(self):
        chosen = self.proposals()
        if not chosen:
            return
        question = self._t("confirm_q", added=sum(len(p.add) for p in chosen),
                           changed=sum(len(p.replace) for p in chosen))
        yes = QMessageBox.StandardButton.Yes
        if self._box(QMessageBox.Icon.Question, question, yes | QMessageBox.StandardButton.No) != yes:
            return
        try:
            added, changed = skos.apply(self.manager, chosen)
        except Exception as e:  # noqa: BLE001
            self._box(QMessageBox.Icon.Warning, str(e))
            return
        self.imported = self.imported or bool(added or changed)
        self._box(QMessageBox.Icon.Information, self._t("done", added=added, changed=changed))
        self.refresh()
