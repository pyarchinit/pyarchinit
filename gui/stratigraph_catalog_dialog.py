"""«Search the Catalogue…»: the studies published on a StratiGraph node, read
from pyArchInit (Phase 3, task 3.3).

Two questions, one window:

* **studies** — free text, licence, kind, as a list or grouped by digital twin;
  a chosen study can be read in the browser, downloaded as em.json, or imported
  into pyArchInit through the existing em.json import (preview, then apply);
* **digital twins** — the Catalogue's register: is there already a twin for
  what I am digging. It suggests, never obliges, and says which registers it
  asked.

The network goes through ``modules.stratigraph.catalog_client`` in a thread;
the token, when the person signed in in the room window, is that window's own
(``session``) and is never stored here.
"""
from __future__ import annotations

import os

from qgis.PyQt.QtCore import QUrl
from qgis.PyQt.QtGui import QDesktopServices
from qgis.PyQt.QtWidgets import (QAbstractItemView, QComboBox, QDialog, QFileDialog,
                                 QFormLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                                 QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
                                 QTextEdit, QVBoxLayout)

from .stratigraph_catalog_i18n import t
from .stratigraph_room_dialog import _Job

STUDY_COLUMNS = ("col_code", "col_title", "col_place", "col_date", "col_authors",
                 "col_license", "col_visibility", "col_twin")
TWIN_COLUMNS = ("col_twin", "col_studies", "col_custodians", "col_provisional", "col_source")


def visibility_words(s: dict) -> str:
    vis = t("vis_public") if s.get("visibility") == "public" else t("vis_restricted")
    if s.get("embargo") and s.get("embargo_active"):
        return t("embargo", vis=vis, date=str(s["embargo"])[:10])
    return vis


def study_row(s: dict) -> list:
    """The cells of one study (``catalog_client.summary``), in STUDY_COLUMNS order."""
    lic = s.get("license") or ""
    if lic and s.get("license_is_default"):
        lic = t("license_default", lic=lic)
    return [s.get("code") or "", s.get("title") or "", s.get("place") or "", s.get("date") or "",
            s.get("authors") or "", lic, visibility_words(s), s.get("hc2") or ""]


def twin_row(w: dict) -> list:
    people = []
    for c in w.get("custodians") or []:
        name, orcid = c.get("name") or "", c.get("orcid") or ""
        people.append(f"{name} ({orcid})" if name and orcid else (name or orcid))
    return [w.get("label") or w.get("key") or "", str(w.get("studies") or 0), ", ".join(people),
            t("yes") if w.get("provisional") else "", w.get("source") or ""]


def sources_line(answer: dict) -> str:
    parts = []
    for s in answer.get("sources") or []:
        label = s.get("label") or s.get("id") or "?"
        if s.get("status") == "ok":
            parts.append(t("source_ok", label=label, n=s.get("count", 0)))
        elif s.get("status") == "not_configured":
            parts.append(t("source_off", label=label))
        else:
            parts.append(t("source_other", label=label, status=s.get("status") or "?"))
    return " · ".join(parts)


def failure_words(why: str, kind: str) -> str:
    from ..modules.stratigraph import node_client as NC
    if kind == NC.OFFLINE:
        return t("offline", why=why)
    if kind == NC.SIGNED_OUT:
        return t("need_sign_in", why=why)
    if kind == NC.REFUSED and "403" in why:
        return t("no_role", why=why.split(": ", 1)[-1])
    return why


def open_em_import(path: str, parent=None):
    """pyArchInit's em.json import, on the «Import» tab, with ``path`` chosen and
    the site name proposed from the file. The person previews and applies."""
    try:
        from modules.db.pyarchinit_conn_strings import Connection
        from modules.db.pyarchinit_db_manager import Pyarchinit_db_management
        from modules.s3dgraphy.s3dgraphy_dot_bridge import (S3DGraphyExportDialog,
                                                            suggested_site_name)
    except ImportError:                                      # imported as a package
        from ..modules.db.pyarchinit_conn_strings import Connection
        from ..modules.db.pyarchinit_db_manager import Pyarchinit_db_management
        from ..modules.s3dgraphy.s3dgraphy_dot_bridge import (S3DGraphyExportDialog,
                                                              suggested_site_name)
    db = Pyarchinit_db_management(Connection().conn_str())
    if db.connection() is False:
        return None
    dialog = S3DGraphyExportDialog(parent, db, None, None)
    dialog.show_import_tab()
    dialog.le_import_file.setText(path)
    if not dialog.cb_sito.currentText().strip():
        dialog.cb_sito.setEditText(suggested_site_name(path))
    dialog.exec()
    return dialog


class StratiGraphCatalogDialog(QDialog):

    def __init__(self, node: str, *, session=None, me=None, query: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("title"))
        self.session, self.me = session, (me or {})
        self.catalog = None
        self._job = None
        self._cards = []

        self.node = QLineEdit(node)
        self.node.setReadOnly(True)
        self.q = QLineEdit(query)
        self.q.setToolTip(t("f_query_tip"))
        self.q.setPlaceholderText(t("f_query_tip"))
        self.license = QLineEdit()
        self.license.setPlaceholderText("CC-BY-4.0")
        self.kind = QComboBox()
        for key, value in (("kind_all", ""), ("kind_site", "site"), ("kind_landscape", "landscape")):
            self.kind.addItem(t(key), value)
        self.view = QComboBox()
        self.view.addItem(t("view_flat"), "flat")
        self.view.addItem(t("view_hdt"), "hdt")
        self.access = QLabel(self._access_words())
        self.access.setWordWrap(True)
        self.where = QLabel("")
        self.where.setWordWrap(True)

        self.btn_search = QPushButton(t("search"))
        self.btn_twins = QPushButton(t("twins"))
        self.btn_twins.setToolTip(t("twins_tip"))
        self.btn_read = QPushButton(t("read"))
        self.btn_download = QPushButton(t("download"))
        self.btn_import = QPushButton(t("import"))
        self.btn_page = QPushButton(t("open_page"))

        self.table = QTableWidget(0, 0)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setWordWrap(True)
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setMaximumHeight(110)

        form = QFormLayout()
        form.addRow(t("f_node"), self.node)
        form.addRow(t("f_query"), self.q)
        filters = QHBoxLayout()
        filters.addWidget(QLabel(t("f_license")))
        filters.addWidget(self.license)
        filters.addWidget(QLabel(t("f_kind")))
        filters.addWidget(self.kind)
        filters.addWidget(QLabel(t("f_view")))
        filters.addWidget(self.view)
        form.addRow("", filters)
        asks = QHBoxLayout()
        asks.addWidget(self.btn_search)
        asks.addWidget(self.btn_twins)
        asks.addStretch(1)
        asks.addWidget(self.btn_page)
        acts = QHBoxLayout()
        acts.addWidget(self.btn_read)
        acts.addWidget(self.btn_download)
        acts.addWidget(self.btn_import)
        acts.addStretch(1)
        root = QVBoxLayout(self)
        root.addLayout(form)
        root.addWidget(self.access)
        root.addLayout(asks)
        root.addWidget(self.table, 1)
        root.addLayout(acts)
        root.addWidget(self.where)
        root.addWidget(self.log)
        self.resize(1180, 620)

        self.btn_search.clicked.connect(self.search)
        self.q.returnPressed.connect(self.search)
        self.btn_twins.clicked.connect(self.twins)
        self.btn_read.clicked.connect(self._read)
        self.btn_download.clicked.connect(self._download)
        self.btn_import.clicked.connect(self._import)
        self.btn_page.clicked.connect(self._page)
        self.table.itemSelectionChanged.connect(self._enable)
        self._enable()

    # ── helpers ──────────────────────────────────────────────────────────
    def _access_words(self) -> str:
        if self.session is None:
            return t("anon")
        name = self.me.get("name") or self.me.get("orcid") or "?"
        return t("signed", name=name)

    def _token(self):
        return self.session.access_token() if self.session is not None else None

    def _say(self, text: str):
        self.log.append(text)

    def _busy(self, busy: bool):
        for b in (self.btn_search, self.btn_twins, self.btn_page):
            b.setEnabled(not busy)
        self._enable(busy)

    def _enable(self, busy: bool = False):
        has = not busy and self._chosen() is not None
        for b in (self.btn_read, self.btn_download, self.btn_import):
            b.setEnabled(has)

    def _chosen(self):
        """The card of the selected row, when the table shows studies."""
        rows = {i.row() for i in self.table.selectedItems()}
        if len(rows) != 1 or not self._cards:
            return None
        row = rows.pop()
        return self._cards[row] if row < len(self._cards) else None

    def _run(self, fn, on_done):
        from ..modules.stratigraph import catalog_client as C

        def work():
            if self.catalog is None:
                self.catalog = C.catalog_for(self.node.text().strip())
            return fn(self.catalog)

        def finished(result):
            self.where.setText(t("catalog_at", url=self.catalog or ""))
            on_done(result)
            self._busy(False)

        def failed(why, kind):
            self._say(failure_words(why, kind))
            self._busy(False)

        self._busy(True)
        self._job = _Job(work, self)
        self._job.done.connect(finished)
        self._job.failed.connect(failed)
        self._job.start()

    def _fill(self, columns, rows):
        self.table.clear()
        self.table.setColumnCount(len(columns))
        self.table.setRowCount(len(rows))
        self.table.setHorizontalHeaderLabels([t(c) for c in columns])
        for r, cells in enumerate(rows):
            for c, text in enumerate(cells):
                item = QTableWidgetItem(str(text))
                item.setToolTip(str(text))
                self.table.setItem(r, c, item)
        header = self.table.horizontalHeader()
        for c in range(len(columns)):
            header.setSectionResizeMode(c, QHeaderView.ResizeMode.Interactive)
        self.table.resizeColumnsToContents()
        for c in range(len(columns)):                   # long titles stay readable
            if self.table.columnWidth(c) > 220:
                self.table.setColumnWidth(c, 220)
        header.setStretchLastSection(True)
        self.table.resizeRowsToContents()
        self._enable()

    # ── the two questions ────────────────────────────────────────────────
    def search(self):
        from ..modules.stratigraph import catalog_client as C
        q, lic = self.q.text(), self.license.text()
        kind, view, token = self.kind.currentData(), self.view.currentData(), self._token()

        def done(answer):
            self._cards = [C.summary(c) for c in C.flat(answer)]
            self._fill(STUDY_COLUMNS, [study_row(s) for s in self._cards])
            self._say(t("found", n=len(self._cards)))

        self._run(lambda cat: C.studies(cat, q=q, license=lic, kind=kind, view=view, token=token),
                  done)

    def twins(self):
        from ..modules.stratigraph import catalog_client as C
        q, token = self.q.text(), self._token()

        def done(answer):
            self._cards = []                            # rows are twins, not studies
            twins = answer.get("twins") or []
            self._fill(TWIN_COLUMNS, [twin_row(w) for w in twins])
            self._say(t("twins_found", n=len(twins), untwinned=answer.get("untwinned", 0)))
            line = sources_line(answer)
            if line:
                self._say(line)

        self._run(lambda cat: C.twins(cat, q, token=token), done)

    # ── a chosen study ───────────────────────────────────────────────────
    def _read(self):
        from ..modules.stratigraph import catalog_client as C
        s = self._chosen()
        if s is None or self.catalog is None:
            self._say(t("no_selection"))
            return
        QDesktopServices.openUrl(QUrl(C.reading_url(self.catalog, s["id"])))

    def _page(self):
        from ..modules.stratigraph import catalog_client as C

        def done(_):
            QDesktopServices.openUrl(QUrl(C.page_url(self.catalog)))

        if self.catalog is None:
            self._run(lambda cat: None, done)
        else:
            done(None)

    def _fetch(self, dest_dir, then):
        from ..modules.stratigraph import catalog_client as C
        s = self._chosen()
        if s is None:
            self._say(t("no_selection"))
            return
        token = self._token()
        self._run(lambda cat: C.download(cat, s["id"], dest_dir, token=token), then)

    def _download(self):
        folder = QFileDialog.getExistingDirectory(self, t("save_title"))
        if not folder:
            return
        self._fetch(folder, lambda path: self._say(t("downloaded", path=path)))

    def _import(self):
        from ..modules.stratigraph import room_state
        folder = os.path.join(room_state._home(), "stratigraph_catalog")

        def then(path):
            self._say(t("import_hint", path=path))
            QMessageBox.information(self, t("title"), t("import_hint", path=path))
            open_em_import(path, self)

        self._fetch(folder, then)
