"""The room's answer to a send, record by record: a table (record, what,
result, why) the person can read and copy. The rows come from
``modules/stratigraph/room_outcome.outcome``; here they are only worded."""
from __future__ import annotations

from qgis.PyQt.QtWidgets import (QApplication, QDialog, QDialogButtonBox, QHeaderView,
                                 QLabel, QPushButton, QTableWidget, QTableWidgetItem,
                                 QVBoxLayout)

from .stratigraph_outcome_i18n import t


def _short(value, size: int = 80) -> str:
    text = "" if value is None else str(value)
    return text if len(text) <= size else text[:size - 1] + "…"


def words(row: dict) -> tuple:
    """(record, what, result, why) in the interface language."""
    what = row.get("what")
    if what == "new_record":
        w = t("what_new_record")
    elif what == "field":
        w = t("what_field", field=row["field"]) if row.get("field") else t("what_field_unknown")
    elif what in ("relation", "relation_removed"):
        w = t("what_" + what, rel=row.get("relation") or "")
    else:
        w = str(what or "")
    when = str(row.get("when") or "")[:16].replace("T", " ")
    who = row.get("who") or "?"
    result = row.get("result")
    if result == "replaced":
        r = t("res_replaced", who=who, when=when)
    elif result == "kept_room":
        r = t("res_kept_room", who=who, when=when)
    else:
        r = t("res_refused")
    key = row.get("reason_key")
    if key == "conflict":
        why = t("why_conflict", value=_short(row.get("value")))
    elif what == "field" and not row.get("field"):
        why = t("why_unplaced", reason=row.get("reason") or "")
    elif key in ("stale", "gone", "field", "lang", "permission", "model"):
        why = t("why_" + key)
    else:
        why = row.get("reason") or ""
    return str(row.get("record") or ""), w, r, why


def log_lines(rows, limit: int = 5):
    """The first rows as log lines, then the summary."""
    out = [t("row", **dict(zip(("record", "what", "result", "why"), words(r)))) for r in rows[:limit]]
    if rows:
        out.append(t("summary", n=len(rows)))
    return out


class StratiGraphOutcomeDialog(QDialog):

    def __init__(self, rows, harmless: int = 0, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("title"))
        heads = [t("col_record"), t("col_what"), t("col_result"), t("col_why")]
        self.table = QTableWidget(len(rows), len(heads))
        self.table.setHorizontalHeaderLabels(heads)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._lines = ["\t".join(heads)]
        for i, row in enumerate(rows):
            cells = words(row)
            self._lines.append("\t".join(cells))
            for j, text in enumerate(cells):
                item = QTableWidgetItem(text)
                item.setToolTip(row.get("reason") or text)
                self.table.setItem(i, j, item)
        # record and what as wide as they are; result and why share the rest
        # and wrap, so the «why» column is never pushed out of sight
        header = self.table.horizontalHeader()
        for col in (0, 1):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        for col in (2, 3):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
        self.table.setWordWrap(True)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        root = QVBoxLayout(self)
        root.addWidget(self.table)
        if harmless:
            root.addWidget(QLabel(t("harmless", n=harmless)))
        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        copy = QPushButton(t("copy"))
        box.addButton(copy, QDialogButtonBox.ButtonRole.ActionRole)
        copy.clicked.connect(self.copy)
        box.rejected.connect(self.reject)
        root.addWidget(box)
        self.resize(860, 460)

    def copy(self):
        QApplication.clipboard().setText("\n".join(self._lines))
