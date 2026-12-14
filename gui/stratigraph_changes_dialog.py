"""«What changed in the room»: the changes that reached a StratiGraph room
after this database's last sync, one card per unit, each change as
«field: before → after», who and when, and whether it is already here.

The page is HTML in a QTextBrowser (``render`` is Qt-free, tested on its own);
the reading runs in a thread (``room_changes.read``)."""
from __future__ import annotations

import datetime
import html
import tempfile

from qgis.PyQt.QtCore import Qt, QThread, pyqtSignal, QLocale, QDateTime
from qgis.PyQt.QtWidgets import QDialog, QHBoxLayout, QPushButton, QTextBrowser, QVBoxLayout

from . import stratigraph_changes_i18n as C

LIGHT = {"bg": "#FFFFFF", "text": "#1F2933", "muted": "#6B7780", "line": "#DDE3E8", "head": "#F3F6F8",
         "pull": "#9A4A0B", "pull_bg": "#FDEBD3", "here": "#22663F", "here_bg": "#E3F2E8",
         "conflict": "#B42318", "conflict_bg": "#FDE4E1", "add": "#22663F", "remove": "#B42318",
         "accent": "#C6602F"}
DARK = {"bg": "#1E2429", "text": "#E6EAED", "muted": "#9AA5AE", "line": "#38444E", "head": "#27313A",
        "pull": "#F6B26B", "pull_bg": "#3B2A16", "here": "#7FD39A", "here_bg": "#1B3326",
        "conflict": "#FF8A80", "conflict_bg": "#3D1F1D", "add": "#7FD39A", "remove": "#FF8A80",
        "accent": "#E07A45"}
STATE_KEY = {"to_pull": "legend_to_pull", "already_here": "legend_here", "changed_here": "legend_conflict"}
STATE_COLOUR = {"to_pull": ("pull", "pull_bg"), "already_here": ("here", "here_bg"),
                "changed_here": ("conflict", "conflict_bg")}
LONG = 220


def _esc(v) -> str:
    return html.escape(str(v))


def _value(v, code, c, *, strike=False, strong=False) -> str:
    text = "" if v is None else str(v).strip()
    if not text or text in ("[]", "None"):
        return f'<i style="color:{c["muted"]}">{_esc(C.t("empty_value", code))}</i>'
    if len(text) > LONG:
        text = text[:LONG].rstrip() + "…"
    body = _esc(text)
    if strike:
        return f'<span style="color:{c["muted"]}; text-decoration:line-through">{body}</span>'
    return f"<b>{body}</b>" if strong else body


def _when(ts: str, code: str, with_day: bool = True) -> str:
    """«30 nov, 10:22» in local time, in the language's own words."""
    if not ts:
        return ""
    try:
        moment = datetime.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return ts
    local = moment.astimezone()
    q = QDateTime(local.year, local.month, local.day, local.hour, local.minute)
    loc = QLocale(code if code != "el" else "el_GR")
    return loc.toString(q, "d MMM yyyy, HH:mm" if with_day else "HH:mm")


def _chip(state: str, code: str, c) -> str:
    fg, bg = STATE_COLOUR[state]
    return (f'<span style="background-color:{c[bg]}; color:{c[fg]}; font-weight:600">'
            f'&nbsp;{_esc(C.t(STATE_KEY[state], code))}&nbsp;</span>')


def _person(author: str, people_me: dict, code: str, names: dict = None) -> str:
    if author and author == people_me.get("orcid"):
        name = people_me.get("name")
        return C.t("you", code) + (f" ({_esc(name)})" if name else "")
    name = (names or {}).get(author)
    if name:                                   # the node knows who it is (dev148+)
        return _esc(name)
    return f"ORCID {_esc(author)}" if author else "?"


def render(result: dict, *, room: str, code: str = "it", dark: bool = False, me: dict = None) -> str:
    """The page for a ``room_changes.read`` result."""
    c = DARK if dark else LIGHT
    me = me or {}
    rtl = code == "ar"
    out = [f'<html><body style="background-color:{c["bg"]}; color:{c["text"]}; '
           f'font-size:13px" dir="{"rtl" if rtl else "ltr"}">']
    out.append(f'<p style="font-size:19px; font-weight:700; margin:0">{_esc(C.t("heading", code))} '
               f'<span style="color:{c["accent"]}">«{_esc(room)}»</span></p>')
    state = result.get("state")
    if state == "no_base":
        out.append(f'<p style="color:{c["muted"]}; font-size:14px">{_esc(C.t("no_base", code))}</p></body></html>')
        return "".join(out)
    if state == "resync":
        out.append(f'<p style="color:{c["muted"]}; font-size:14px">'
                   f'{_esc(C.t("resync", code, why=result.get("reason") or "?"))}</p></body></html>')
        return "".join(out)

    units, people = result.get("units") or [], result.get("people") or []
    names = {p["author"]: p["name"] for p in people if p.get("name")}
    n_items = sum(len(u["items"]) for u in units)
    summary = [(n_items, C.t("w_change" if n_items == 1 else "w_changes", code)),
               (len(units), C.t("w_unit" if len(units) == 1 else "w_units", code)),
               (len(people), C.t("w_person" if len(people) == 1 else "w_people", code))]
    since = C.t("since", code, when=_when(result.get("since") or "", code))
    out.append(f'<p style="color:{c["muted"]}; margin-top:2px">{_esc(since)}</p>')
    if not units:
        out.append(f'<p style="font-size:15px; margin-top:18px">{_esc(C.t("nothing", code))}</p>')
        if result.get("other"):
            out.append(f'<p style="color:{c["muted"]}">{_esc(C.t("other", code, n=result["other"]))}</p>')
        out.append("</body></html>")
        return "".join(out)

    # the numbers, big
    out.append('<table cellspacing="0" cellpadding="0" style="margin-top:8px"><tr>')
    for num, words in summary:
        out.append(f'<td style="padding-right:26px"><span style="font-size:22px; font-weight:700">{_esc(num)}</span>'
                   f'&nbsp;<span style="color:{c["muted"]}">{_esc(words)}</span></td>')
    out.append("</tr></table>")

    # who, and the legend
    rows = []
    for p in people:
        when = _when(p.get("last_at"), code)
        n = p.get("changes") or p["operations"]      # changes, as the page counts them
        ops = (C.t("person_one_op", code, when=when) if n == 1
               else C.t("person_ops", code, n=n, when=when))
        rows.append(f"<b>{_person(p['author'], me, code, names)}</b> <span style='color:{c['muted']}'>— {_esc(ops)}</span>")
    out.append(f'<p style="margin-top:10px">{_esc(C.t("who", code))}:<br>' + "<br>".join(rows) + "</p>")
    present = sorted({it["state"] for u in units for it in u["items"]}, key=list(STATE_KEY).index)
    out.append('<p style="margin-top:2px">' + "&nbsp;&nbsp;".join(_chip(s, code, c) for s in present) + "</p>")

    # one card per unit
    for u in units:
        title = _esc(u["label"])
        sub = C.t("area", code, a=u["area"]) if u.get("area") else ""
        badge = (f'&nbsp;&nbsp;<span style="color:{c["accent"]}; font-weight:700">{_esc(C.t("unit_added", code))}</span>'
                 if u.get("new") else "")
        out.append(f'<table width="100%" cellspacing="0" cellpadding="7" '
                   f'style="margin-top:14px; border:1px solid {c["line"]}; border-collapse:collapse">')
        out.append(f'<tr><td colspan="3" style="background-color:{c["head"]}; border-bottom:1px solid {c["line"]}">'
                   f'<span style="font-size:15px; font-weight:700">{title}</span>'
                   f'&nbsp;&nbsp;<span style="color:{c["muted"]}">{_esc(sub)}</span>{badge}</td></tr>')
        for it in u["items"]:
            stamp = (f'<span style="color:{c["muted"]}">{_person(it.get("author"), me, code, names)}'
                     f'<br>{_esc(_when(it.get("at"), code))}</span>')
            kind = it["kind"]
            if kind == "field":
                label = f'<b>{_esc(C.field(it["column"], code))}</b>'
                change = (f'{_value(it.get("before"), code, c, strike=True)}&nbsp;&nbsp;→&nbsp;&nbsp;'
                          f'{_value(it.get("after"), code, c, strong=True)}')
                if it.get("state") == "changed_here":
                    change += (f'<br><span style="color:{c["conflict"]}">⚠ '
                               f'{_esc(C.t("yours_now", code, value=it.get("here") if it.get("here") not in (None, "") else C.t("empty_value", code)))}</span>')
            elif kind in ("relation_added", "relation_removed"):
                added = kind == "relation_added"
                sign, col = ("＋", c["add"]) if added else ("−", c["remove"])
                label = f'<b>{_esc(C.t("relation", code))}</b>'
                verb = C.t("relation_added" if added else "relation_removed", code)
                change = (f'<span style="color:{col}; font-weight:700">{sign}</span>&nbsp;'
                          f'{_esc(u["label"])} <b>{_esc(it["voice"].lower())}</b> {_esc(it["other"])}'
                          f'&nbsp;&nbsp;<span style="color:{c["muted"]}">({_esc(verb)})</span>')
            elif kind == "media_added":
                label = f'<b>{_esc(C.t("media_added", code))}</b>'
                change = f'<span style="color:{c["add"]}; font-weight:700">＋</span>&nbsp;{_esc(it.get("name"))}'
            elif kind == "unit_added":
                label = f'<b>{_esc(C.t("unit_added", code))}</b>'
                change = ""
            else:
                label = f'<b>{_esc(C.t("unit_removed", code))}</b>'
                change = ""
            out.append(f'<tr><td width="24%" valign="top" style="border-top:1px solid {c["line"]}">{label}</td>'
                       f'<td valign="top" style="border-top:1px solid {c["line"]}">{change}'
                       f'<br>{_chip(it.get("state", "to_pull"), code, c)}</td>'
                       f'<td width="22%" valign="top" align="right" style="border-top:1px solid {c["line"]}">{stamp}</td></tr>')
        out.append("</table>")

    if result.get("other"):
        out.append(f'<p style="color:{c["muted"]}; margin-top:12px">{_esc(C.t("other", code, n=result["other"]))}</p>')
    if any(it["state"] != "already_here" for u in units for it in u["items"]):
        out.append(f'<p style="margin-top:14px; padding:8px; background-color:{c["head"]}">'
                   f'{_esc(C.t("how_to_pull", code))}</p>')
    out.append("</body></html>")
    return "".join(out)


class _Reader(QThread):
    done = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn, parent=None):
        super().__init__(parent)
        self._fn = fn

    def run(self):
        try:
            self.done.emit(self._fn())
        except Exception as e:  # noqa: BLE001
            self.failed.emit(f"{type(e).__name__}: {e}")


class StratiGraphChangesDialog(QDialog):
    """Opened from the room window, with its node, site, room and session."""

    def __init__(self, connection_url: str, *, node: str, site: str, room: str, session, me: dict = None,
                 parent=None):
        super().__init__(parent)
        self.code = C.lang()
        self.setWindowTitle(C.t("heading", self.code))
        self.connection_url, self.node, self.site, self.room = connection_url, node, site, room
        self.session, self.me = session, me or {}
        self.view = QTextBrowser()
        self.view.setOpenExternalLinks(False)
        if self.code == "ar":
            self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.btn_refresh = QPushButton(C.t("refresh", self.code))
        self.btn_close = QPushButton(C.t("close", self.code))
        bar = QHBoxLayout()
        bar.addStretch(1)
        bar.addWidget(self.btn_refresh)
        bar.addWidget(self.btn_close)
        root = QVBoxLayout(self)
        root.addWidget(self.view)
        root.addLayout(bar)
        self.resize(820, 680)
        try:                                   # the whole window in pyArchInit's theme, not only the page
            from ..modules.utility.pyarchinit_theme_manager import ThemeManager
            ThemeManager.apply_theme(self)
        except Exception:  # noqa: BLE001
            pass
        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_close.clicked.connect(self.accept)
        self._job = None
        self.refresh()

    def _dark(self) -> bool:
        try:
            from ..modules.utility.pyarchinit_theme_manager import ThemeManager
            return bool(ThemeManager.is_dark_theme())
        except Exception:  # noqa: BLE001
            return self.palette().window().color().lightness() < 128

    def show_result(self, result: dict):
        self.view.setHtml(render(result, room=self.room, code=self.code, dark=self._dark(), me=self.me))
        self.btn_refresh.setEnabled(True)

    def refresh(self):
        if self.session is None:
            self.view.setPlainText(C.t("sign_in_first", self.code))
            return
        self.btn_refresh.setEnabled(False)
        self.view.setHtml(f"<p>{html.escape(C.t('reading', self.code))}</p>")
        from ..modules.stratigraph import room_changes as RC

        def work():
            return RC.read(self.connection_url, self.site, node=self.node, room=self.room,
                           token=self.session.access_token(), lang=self.code, me=self.me.get("orcid"))

        self._job = _Reader(work, self)
        self._job.done.connect(self.show_result)
        self._job.failed.connect(lambda why: (self.view.setPlainText(why), self.btn_refresh.setEnabled(True)))
        self._job.start()
