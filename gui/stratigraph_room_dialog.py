"""«Send to room…»: a pyArchInit site into a room of a StratiGraph node.

The window only collects four things — the node, the room, its title, the
site — and calls ``modules.stratigraph.node_client``: the browser sign-in
(Authorization Code + PKCE against the node's own realm) and the room import
through s3dgraphy's one engine. Both run in a thread, so QGIS stays usable
while the person completes the sign-in in the browser. The token lives in
this window only and goes with it.
"""
from __future__ import annotations

import os
import re
import tempfile

from qgis.PyQt.QtCore import QThread, pyqtSignal

from .stratigraph_i18n import t
from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QMessageBox,
                                 QHBoxLayout, QLabel, QLineEdit, QPushButton,
                                 QTextEdit, QVBoxLayout)
from qgis.core import QgsSettings

SETTINGS_NODE = "pyArchInit/stratigraph/node_url"
#: the Keycloak client to sign in as; empty = the one the node names
#: the last room worked on: «Apri la stanza» opens it (room_client.DIALOG_ROOM)
SETTINGS_ROOM = "pyArchInit/stratigraph/room_id"
SETTINGS_CLIENT = "pyArchInit/stratigraph/client_id"
DEFAULT_NODE = "https://em.localhost:8443/em"


class _Job(QThread):
    done = pyqtSignal(object)
    failed = pyqtSignal(str, str)                       # why, kind (node_client.error_kind)

    def __init__(self, fn, parent=None):
        super().__init__(parent)
        self._fn = fn

    def run(self):
        try:
            self.done.emit(self._fn())
        except Exception as exc:                        # noqa: BLE001 — shown to the person
            from ..modules.stratigraph.node_client import error_kind
            self.failed.emit(str(exc), error_kind(exc))


def room_id_for(site: str) -> str:
    """A room id from a site name: one ASCII path segment, no spaces. A name
    with no Latin letters (Greek, Arabic) gets a short id stable for that name."""
    import hashlib
    import unicodedata
    # Polish ł/Ł has no NFKD decomposition: without this «Łódź» lost its L
    site_latin = site.replace("ł", "l").replace("Ł", "L")
    ascii_name = unicodedata.normalize("NFKD", site_latin).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9.-]+", "-", ascii_name.strip().lower()).strip("-")
    if slug:
        return slug
    return "site-" + hashlib.sha1(site.encode("utf-8")).hexdigest()[:8]


def probe_lines(found) -> list:
    """The answer of :func:`node_client.probe`, as lines for the log."""
    kind = {"field": t("kind_field"), "institutional": t("kind_institutional")}.get(
        found.get("kind"), (", " + found["kind"]) if found.get("kind") else "")
    lines = [t("probe_head", node=found.get("name") or found.get("node"),
               service=found.get("service"), version=found.get("version"),
               kind=kind, ms=found.get("ms"))]
    speaks = found.get("speaks") or {}
    different = [k for k, v in speaks.items() if not v.get("same")]
    if speaks and not different:
        lines.append(t("probe_speaks_same", emjson=speaks.get("emjson", {}).get("here") or "?",
                       datamodel=speaks.get("datamodel", {}).get("here") or "?"))
    for key in different:
        lines.append(t("probe_speaks_diff", what=key, node=speaks[key].get("node") or "?",
                       here=speaks[key].get("here") or "?"))
    if found.get("sign_in"):
        lines.append(t("probe_signin", auth=found.get("auth") or "?", client=found.get("client") or "?"))
    else:
        lines.append(t("probe_no_signin", why=found.get("sign_in_why") or "?"))
    if found.get("offers"):
        lines.append(t("probe_offers", list=", ".join(
            "%s (%s)" % (o.get("label"), t("state_ok") if o.get("state") == "ok" else t("state_off"))
            for o in found["offers"])))
    return lines


class StratiGraphRoomDialog(QDialog):

    def __init__(self, connection_url: str, sites, parent=None):
        super().__init__(parent)
        self.setWindowTitle(t("title"))
        self.connection_url = connection_url
        self.session = None            # NodeSession: tokens in memory, renewed by itself
        self._job = None

        self.node = QLineEdit(QgsSettings().value(SETTINGS_NODE, DEFAULT_NODE))
        self.site = QComboBox()
        self.site.addItems([str(s) for s in sites])
        self.room = QLineEdit()
        self.title = QLineEdit()
        self.dry_run = QCheckBox(t("plan_only"))
        self.who = QLabel(t("not_signed_in"))
        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.btn_test = QPushButton(t("test_node"))
        self.btn_test.setToolTip(t("test_node_tip"))
        self.btn_sign = QPushButton(t("sign_in"))
        self.btn_send = QPushButton(t("send_site"))
        self.btn_send.setEnabled(False)
        # the site's photographer and licence, sent with every file
        from .media_provenance_dialog import t as pt
        self.btn_provenance = QPushButton(pt("action"))
        # a story already deposited, corrected with a signed attribution act
        self.btn_fix_provenance = QPushButton(t("fix_provenance"))
        self.btn_fix_provenance.setToolTip(t("fix_provenance_tip"))
        self.btn_fix_provenance.setEnabled(False)
        # both directions with a room that already holds data
        self.btn_compare = QPushButton(t("compare"))
        self.btn_push = QPushButton(t("send_changes"))
        self.btn_pull = QPushButton(t("pull"))
        # the local values a confirmed pull replaced, put back (local only)
        self.btn_restore = QPushButton(t("restore_btn"))
        self.btn_restore.setToolTip(t("restore_tip"))
        # what reached the room after the last sync, read so a person understands it
        from .stratigraph_changes_i18n import t as ct
        self.btn_changes = QPushButton(ct("button"))
        self.btn_changes.setToolTip(ct("button_tip"))
        self.btn_changes.setEnabled(False)
        # the studies published on the node: search, digital twins, import
        from .stratigraph_catalog_i18n import t as kt
        self.btn_catalog = QPushButton(kt("button"))
        self.btn_catalog.setToolTip(kt("button_tip"))
        self.me = {}                   # whoami of the signed-in person: orcid, name
        self._found = None             # the last contribution (pyArchInit → room)
        self._pull = None              # the last dry pull (room → pyArchInit)

        form = QFormLayout()
        form.addRow(t("f_node"), self.node)
        form.addRow(t("f_site"), self.site)
        form.addRow(t("f_room_id"), self.room)
        form.addRow(t("f_room_title"), self.title)
        form.addRow("", self.dry_run)
        form.addRow(t("f_identity"), self.who)
        buttons = QHBoxLayout()
        buttons.addWidget(self.btn_test)
        buttons.addWidget(self.btn_sign)
        buttons.addWidget(self.btn_send)
        buttons.addWidget(self.btn_provenance)
        sync = QHBoxLayout()
        sync.addWidget(self.btn_compare)
        sync.addWidget(self.btn_push)
        sync.addWidget(self.btn_pull)
        sync.addWidget(self.btn_restore)
        changes = QHBoxLayout()
        changes.addWidget(self.btn_changes)
        changes.addWidget(self.btn_fix_provenance)
        changes.addWidget(self.btn_catalog)
        changes.addStretch(1)
        root = QVBoxLayout(self)
        root.addLayout(form)
        root.addLayout(buttons)
        root.addLayout(sync)
        root.addLayout(changes)
        root.addWidget(self.log)
        self.resize(560, 460)

        self.site.currentTextChanged.connect(self._site_changed)
        self.btn_test.clicked.connect(self._test_node)
        self.btn_sign.clicked.connect(self._sign_in)
        self.btn_send.clicked.connect(self._send)
        self.btn_provenance.clicked.connect(self._provenance)
        self.btn_catalog.clicked.connect(self._catalog)
        self.btn_fix_provenance.clicked.connect(self._fix_provenance)
        self.btn_compare.clicked.connect(self._compare)
        self.btn_push.clicked.connect(self._push)
        self.btn_pull.clicked.connect(self._pull_room)
        self.btn_restore.clicked.connect(self._restore)
        self.btn_changes.clicked.connect(self._changes)
        self._site_changed(self.site.currentText())

    def _site_changed(self, site: str):
        self.room.setText(room_id_for(site))
        self.title.setText(site)

    def _say(self, text: str):
        self.log.append(text)

    def _has_overwritten(self) -> bool:
        try:
            from ..modules.stratigraph import room_state
            node, site, room = self._target()
            return bool(room_state.overwritten(self.connection_url, site, node, room))
        except Exception:  # noqa: BLE001
            return False

    def _changes(self):
        from .stratigraph_changes_dialog import StratiGraphChangesDialog
        node, site, room = self._target()
        StratiGraphChangesDialog(self.connection_url, node=node, site=site, room=room,
                                 session=self.session, me=self.me, parent=self).exec()

    def _catalog(self):
        from .stratigraph_catalog_dialog import StratiGraphCatalogDialog
        dialog = StratiGraphCatalogDialog(self.node.text().strip(), session=self.session,
                                          me=self.me, query=self.site.currentText(), parent=self)
        dialog.show()
        self._catalog_dialog = dialog                  # kept alive while open
        dialog.search()

    def _twin_hint(self):
        """After signing in: does the Catalogue already know a digital twin that
        resembles this site? Said once in the log, a suggestion; silent when the
        Catalogue does not answer (it is not what the person asked for)."""
        from ..modules.stratigraph import catalog_client as C
        from .stratigraph_catalog_i18n import t as kt
        node, site = self.node.text().strip(), self.site.currentText().strip()
        token = self.session.access_token() if self.session is not None else None
        if not site:
            return

        def work():
            return C.twins(C.catalog_for(node), site, token=token).get("twins") or []

        def done(twins):
            if twins:
                names = ", ".join((w.get("label") or w.get("key") or "?") for w in twins[:5])
                self._say(kt("twin_hint", n=len(twins), site=site, list=names,
                             button=kt("button").rstrip(".…")))

        job = _Job(work, self)
        job.done.connect(done)
        job.failed.connect(lambda *_: None)
        self._twin_job = job
        job.start()

    def _restore(self):
        from ..modules.stratigraph import room_state
        node, site, room = self._target()
        done = room_state.restore_overwritten(self.connection_url, site, node, room)
        self._say(t("restored", n=done["restored"]))
        for what in done["skipped"][:6]:
            self._say(t("restore_skipped", what=what))
        self._busy(False)

    def _say_ambiguous(self, found):
        """Same number, different type: the rapporti towards it are ambiguous."""
        for a in (found or [])[:8]:
            self._say(t("ambiguous_number", us=a["us"], area=a["area"], types=", ".join(a["types"]),
                        n=len(a["referenced_by"]), refs=", ".join(a["referenced_by"][:5])))

    def _busy(self, busy: bool):
        self.btn_test.setEnabled(not busy)
        self.btn_sign.setEnabled(not busy)
        signed = not busy and self.session is not None
        self.btn_send.setEnabled(signed)
        self.btn_compare.setEnabled(signed)
        self.btn_changes.setEnabled(signed)
        self.btn_fix_provenance.setEnabled(signed)
        self.btn_push.setEnabled(signed and self._found is not None
                                 and bool(self._found["new_nodes"] or self._found["new_edges"]
                                          or self._found.get("local_edits")
                                          or self._found.get("send_removals")))
        self.btn_pull.setEnabled(signed and self._pull is not None)
        self.btn_restore.setEnabled(not busy and self._has_overwritten())

    def _run(self, fn, on_done, action=None):
        """``fn`` in a thread, ``on_done`` with its result. ``action`` (compare,
        send, push, pull): an exchange with the room — when it cannot reach the
        node or the node refuses the access, the room is marked as having work
        waiting; when it succeeds, the mark goes."""
        self._busy(True)
        self._job = _Job(fn, self)

        def ok(result):
            self._busy(False)
            if action:
                self._pending(clear=True)
            on_done(result)

        self._job.done.connect(ok)
        self._job.failed.connect(lambda why, kind: self._failed(why, kind, action))
        self._job.start()

    def _pending(self, *, clear=False, action=None, kind=None):
        try:
            from ..modules.stratigraph import room_state
            node, site, room = self._target()
            if clear:
                room_state.clear_pending(self.connection_url, site, node, room)
            else:
                room_state.mark_pending(self.connection_url, site, node, room,
                                        action=action, kind=kind)
        except Exception:  # noqa: BLE001 — a mark never stands in the way
            pass

    def _failed(self, why, kind, action):
        """Offline fallback (15 Dec 2026): the database is the work, the node
        only where it goes. No network → the session is kept, the room marked;
        the access refused → the session is dropped, sign in again. Either way
        nothing to redo: the next compare finds the work again."""
        from ..modules.stratigraph import node_client as NC
        from .stratigraph_outcome_i18n import t as ot
        if kind == NC.SIGNED_OUT:
            self.session = None
            self.who.setText(ot("signed_out_label"))
            self._found = self._pull = None
            self._say(ot("signed_out", why=why))
        elif kind == NC.OFFLINE:
            self._say(ot("offline", why=why, compare=t("compare")))
        else:
            self._say(t("error", why=why))
        if action and kind in (NC.OFFLINE, NC.SIGNED_OUT):
            self._pending(action=action, kind=kind)
        self._busy(False)

    def _say_outcome(self, rows, harmless=0):
        """The room's answer record by record: the first rows in the log,
        all of them in a table of their own."""
        if not rows:
            return
        from .stratigraph_outcome_dialog import StratiGraphOutcomeDialog, log_lines
        for line in log_lines(rows):
            self._say(line)
        dialog = StratiGraphOutcomeDialog(rows, harmless, self)
        dialog.setModal(False)
        dialog.show()
        self._outcome_dialog = dialog          # kept alive while open

    def _test_node(self):
        """Task 3.4: what the node is and whether one can sign in, before
        signing in. Nothing is marked waiting: no room is involved."""
        from ..modules.stratigraph import node_client as NC
        node = self.node.text().strip()
        QgsSettings().setValue(SETTINGS_NODE, node)

        def work():
            return NC.probe(node, client_id=(QgsSettings().value(SETTINGS_CLIENT, "") or None))

        self._run(work, lambda found: [self._say(line) for line in probe_lines(found)])

    def _sign_in(self):
        from ..modules.stratigraph import node_client as NC
        node = self.node.text().strip()
        QgsSettings().setValue(SETTINGS_NODE, node)
        self._say(t("opening_signin", node=node))

        def work():
            session = NC.NodeSession.sign_in(
                node, client_id=(QgsSettings().value(SETTINGS_CLIENT, "") or None))
            return session, NC.whoami(node, session.access_token())

        def done(result):
            self.session, who = result
            self.me = {"orcid": who.get("orcid"), "name": who.get("name")}
            name = who.get("name") or who.get("orcid") or who.get("preferred_username") or "?"
            self.who.setText(t("may_create", name=name, may=who.get('may_create')))
            self._say(t("signed_in", name=name))
            self._busy(False)
            self._twin_hint()

        self._run(work, done)

    def _provenance(self):
        from .media_provenance_dialog import SiteProvenanceDialog
        SiteProvenanceDialog(self.connection_url, self.site.currentText(), self).exec()

    def _fix_provenance(self):
        """Media already in the room whose author or licence the database now
        says differently: compared first, corrected only if the person agrees."""
        from ..modules.stratigraph import media_provenance as MP
        node, site, room = self.node.text().strip(), self.site.currentText(), self.room.text().strip()
        if not room:
            self._say(t("error", why=t("f_room_id")))
            self.room.setFocus()
            return

        def work():
            return MP.corrections(self.connection_url, site, node=node, room=room,
                                  token=self.session.access_token())

        def done(found):
            for err in (found.get("errors") or [])[:3]:
                self._say(t("error", why=err))
            if found.get("held_back"):
                self._say(t("fix_provenance_held", n=len(found["held_back"])))
            items = found.get("items") or []
            if not items:
                self._say(t("fix_provenance_none", told=found.get("told", 0),
                            missing=found.get("not_on_node", 0)))
                return

            def line(it):
                now, send = it.get("now") or {}, it["send"]
                parts = []
                if "license" in send:
                    parts.append(f"{now.get('licenza') or '—'} → {send['license']}")
                if "author" in send or "author_name" in send:
                    was = now.get("autore") or now.get("autore_orcid") or "—"
                    parts.append(f"{was} → {send.get('author_name') or send.get('author')}")
                return f"• {it['name']}: " + "; ".join(parts)

            shown = "\n".join(line(it) for it in items[:15])
            if len(items) > 15:
                shown += f"\n… (+{len(items) - 15})"
            answer = QMessageBox.question(
                self, t("title"), t("fix_provenance_ask", n=len(items), list=shown),
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if answer != QMessageBox.StandardButton.Yes:
                return

            def send():
                return MP.send_corrections(node, self.session.access_token(), items)

            def sent(result):
                self._say(t("fix_provenance_done", n=result.get("sent", 0)))
                if MP.AUTHOR_WITHOUT_ORCID in (result.get("warnings") or []):
                    self._say(t("fix_provenance_no_orcid"))
                for err in (result.get("errors") or [])[:3]:
                    self._say(t("error", why=err))

            self._run(send, sent)

        self._run(work, done)

    def _licence_check(self, site: str) -> bool:
        """A site whose media have no licence, neither their own nor the
        site's: the node would refuse their story. Asked once, before sending;
        False = the person chose to set it first."""
        try:
            from ..modules.stratigraph.media_provenance import without_licence
            found = without_licence(self.connection_url, site)
        except Exception:  # noqa: BLE001 — never in the way of a send
            return True
        if not found["without"] or found["site_licence"]:
            return True
        answer = QMessageBox.question(
            self, t("title"), t("provenance_no_licence", n=found["without"]),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if answer == QMessageBox.StandardButton.Yes:
            self._provenance()
            return False
        return True

    def _say_provenance(self, p):
        if not p:
            return
        if p.get("error") or p.get("skipped"):
            self._say(t("error", why=p.get("error") or p.get("skipped")))
            return
        self._say(t("provenance_sent", dep=p.get("deposited", 0) + p.get("described", 0),
                    told=p.get("told", 0), refused=len(p.get("refused") or [])))
        for err in (p.get("errors") or [])[:3]:
            self._say(t("error", why=err))

    def _send(self):
        from ..modules.stratigraph import node_client as NC
        node, site = self.node.text().strip(), self.site.currentText()
        room, title, dry = self.room.text().strip(), self.title.text().strip(), self.dry_run.isChecked()
        if not dry and not self._licence_check(site):
            return
        workdir = tempfile.mkdtemp(prefix="pyarchinit-room-")
        if not dry:
            QgsSettings().setValue(SETTINGS_ROOM, room)
            # the fields pyArchInit computes, computed BEFORE they travel (GUI
            # thread): a room that got stale values kept giving them back, and
            # every compare after a pull showed them «to update» (27 Nov 2026)
            try:
                from ..modules.stratigraph.room_derived import recompute
                d = recompute(self.connection_url, site)
                self._say(t("derived_recomputed", d=d["datazione"], c=d["cont_per"],
                            o=sum(d["order_layer"].values()), a=len(d["order_layer"])))
            except Exception as e:  # noqa: BLE001
                self._say(t("error", why=f"{type(e).__name__}: {e}"))
        self._say(t("planning" if dry else "sending", site=site, room=room))

        def work():
            # renewed here if it is about to expire: the node's tokens live minutes
            return NC.send_site(self.connection_url, site, node=node, room=room,
                                token=self.session.access_token(), workdir=workdir,
                                title=title, dry_run=dry)

        def done(report):
            self._say(t("exported", nodes=report.get('nodes'), edges=report.get('edges'),
                        file=os.path.basename(str(report.get('em_json')))))
            if dry:
                plan = report.get("plan") or {}
                upload = plan.get("upload") or {}
                self._say(t("plan", files=upload.get('files', 0), refs=plan.get('references', 0)))
                return
            seeded = report.get("seeded") or {}
            self._say(t("ops", applied=seeded.get('applied', 0), refused=seeded.get('refused', 0),
                        graphs=len(seeded.get('graphs') or [])))
            uploaded = report.get("uploaded") or {}
            self._say(t("uploaded", files=uploaded.get('files', 0),
                        dbs=len(set(report.get('kept_as_reference') or []))))
            records = report.get("records") or {}
            if records:
                self._say(t("records_sent", units=records.get("units", 0),
                            fields=records.get("fields", 0)))
            self._say_ambiguous(report.get("ambiguous_numbers"))
            media = report.get("media") or {}
            if media:
                self._say(t("media_sent", res=media.get('resources', 0), links=media.get('links', 0),
                            missing=len(media.get('missing') or [])))
                other = media.get("other_entities") or {}
                if other:
                    self._say(t("media_local",
                                list=", ".join(f"{k} {v}" for k, v in sorted(other.items()))))
            plans = report.get("plans") or {}
            if plans.get("plans"):
                self._say(t("plans_sent", n=plans["plans"], units=plans.get("units", 0)))
            self._say_provenance(report.get("provenance"))
            if seeded.get("refusals"):
                from ..modules.stratigraph.room_outcome import names_from_em_json, outcome
                told = outcome([], seeded["refusals"], names=names_from_em_json(report.get("em_json")))
                self._say_outcome(told["rows"], seeded.get("not_news") or 0)
            link = report.get("room_link") or report.get("link")
            if link:
                self._say(t("room_link", link=link))

        self._run(work, done, action=None if dry else "send")

    # ── both directions with a room that already holds data ──────────────

    def _target(self):
        QgsSettings().setValue(SETTINGS_ROOM, self.room.text().strip())
        return self.node.text().strip(), self.site.currentText(), self.room.text().strip()

    def _compare(self):
        from ..modules.stratigraph import room_sync as RS
        node, site, room = self._target()
        workdir = tempfile.mkdtemp(prefix="pyarchinit-room-")
        self._say(t("comparing", site=site, room=room))

        def work():
            from ..modules.stratigraph.room_state import _site_has_rows
            token = self.session.access_token()
            if not _site_has_rows(self.connection_url, site):
                # an empty database (the «other computer»): nothing to send,
                # only what the pull would bring — not an error
                return None, RS.pull_room(self.connection_url, site, node=node, room=room,
                                          token=token, workdir=workdir)
            found = RS.contribution(self.connection_url, site, node=node, room=room,
                                    token=token, workdir=workdir)
            pulled = RS.pull_room(self.connection_url, site, node=node, room=room,
                                  token=token, workdir=workdir, found=found)
            return found, pulled

        def done(result):
            self._found, self._pull = result
            f, p = self._found, self._pull
            if f is None:
                self._say(t("empty_here", site=site))
                f = {"read": {}, "base": True, "new_nodes": [], "new_edges": 0, "local_edits": [],
                     "room_edits": [], "removed_in_room": 0, "conflicts": [], "field_changes": [],
                     "room_only": 0, "empty": True}
            self._say_ambiguous(f.get("ambiguous_numbers"))
            how = f.get("read") or {}
            if f.get("empty"):
                pass
            elif how.get("read") == "incremental":
                self._say(t("read_incremental", n=how.get("operations", 0)))
            else:
                self._say(t("read_full"))
            if not f.get("base"):
                self._say(t("no_base_hint"))
            self._say(t("room_to_pa", ins=p['inserted'], upd=p['updated'], fmt=p['format_only'],
                        real=len(p['real'])))
            m = p.get("media") or {}
            if m:
                self._say(t("media_preview", new=m.get('new', 0), known=m.get('known', 0)))
            g = p.get("geometry") or {}
            if g.get("footprints"):
                self._say(t("geometry_preview", new=g.get("inserted", 0) + g.get("updated", 0),
                            same=g.get("same", 0), kept=len(g.get("kept_local") or [])))
            pl = p.get("plans") or {}
            if pl.get("plans"):
                self._say(t("plans_preview", new=pl.get("written", 0), same=pl.get("same", 0),
                            kept=len(pl.get("kept_local") or [])))
            for r in ([] if f.get("base") else p["real"][:8]):
                if r["field"] == "rapporti":
                    self._say(t("rel_diff", us=r['us'], ut=r['unita_tipo'], here=r['only_local'],
                                room=r['only_room']))
                else:
                    self._say(t("field_diff", us=r['us'], field=r['field'], here=r['local'],
                                room=r['room']))
            if not f.get("empty"):
                self._say(t("pa_to_room", n=len(f['new_nodes']), names=f['new_nodes'][:6],
                            edges=f['new_edges']))
            if f.get("base"):
                if f["local_edits"]:
                    self._say(t("local_edits", n=len(f["local_edits"]), list=f["local_edits"][:6]))
                if f.get("removed_relations"):
                    self._say(t("removed_here", n=len(f["removed_relations"]),
                                list=f["removed_relations"][:6]))
                if f["room_edits"]:
                    self._say(t("room_edits", n=len(f["room_edits"]), list=f["room_edits"][:6]))
                if f["removed_in_room"]:
                    self._say(t("removed_in_room", n=f["removed_in_room"]))
                for c in f["conflicts"][:8]:
                    self._say(t("conflict", name=c["name"], field=c["field"], here=c["here"],
                                room=c["room"]))
            elif f["field_changes"]:
                self._say(t("fields_differ", n=len(f['field_changes']), list=f['field_changes'][:5]))
            if f["room_only"]:
                self._say(t("room_only", n=f['room_only']))
            self._busy(False)

        self._run(work, done, action="compare")

    def _push(self):
        from ..modules.stratigraph import room_sync as RS
        node, _site, room = self._target()

        def work():
            return RS.push_new(self._found, node=node, room=room, token=self.session.access_token(),
                               me=[self.me.get("orcid")])

        def done(result):
            self._say(t("changes_sent", applied=result.get('applied', 0),
                        refused=len(result.get('refused') or []), uploaded=result.get('uploaded', 0),
                        fields=result.get('fields', 0), removals=result.get('removals', 0)))
            self._say_provenance(result.get("provenance"))
            self._say_outcome(result.get("rows") or [], result.get("harmless") or 0)
            self._found = None
            self._busy(False)

        self._run(work, done, action="push")

    def _pull_room(self):
        from ..modules.stratigraph import room_sync as RS
        node, site, room = self._target()
        pulled = self._pull or {}
        force = False
        if pulled.get("base"):
            # with a base: only local work not yet sent can be overwritten
            u = pulled.get("unsent") or {}
            items = ([f"{n} · {fld}" for n, fld in u.get("edits", [])]
                     + [f"{c.get('name')} · {c.get('field')}: «{c.get('here')}» / «{c.get('room')}»"
                        for c in u.get("conflicts", [])]
                     + ["− " + " ".join(map(str, r)) for r in u.get("removals", [])])
            question = t("unsent_question", lines="\n".join(items[:12])) if items else None
        else:
            drops = [r for r in pulled.get("real", []) if r.get("only_local")]
            question = (t("pull_question", lines="\n".join(
                f"{r['unita_tipo']} {r['us']}: {r['only_local']}" for r in drops[:10]))
                if drops else None)
        if question:
            answer = QMessageBox.question(self, t("pull"), question)
            if answer != QMessageBox.StandardButton.Yes:
                self._say(t("pull_cancelled"))
                return
            force = True
        workdir = tempfile.mkdtemp(prefix="pyarchinit-room-")

        def work():
            return RS.pull_room(self.connection_url, site, node=node, room=room,
                                token=self.session.access_token(), workdir=workdir,
                                apply=True, force=force)

        def done(report):
            self._say(t("pulled", room=room, ins=report['inserted'], upd=report['updated']))
            m = report.get("media") or {}
            if m:
                self._say(t("media_pulled", down=m.get('downloaded', 0), imp=m.get('imported', 0),
                            rel=m.get('relinked', 0), known=m.get('known', 0)))
                prov = m.get("provenance") or {}
                if prov.get("asked"):
                    self._say(t("provenance_pulled", n=prov.get("filled", 0), asked=prov["asked"]))
            g = report.get("geometry") or {}
            if g.get("footprints"):
                self._say(t("geometry_pulled", new=g.get("inserted", 0) + g.get("updated", 0),
                            same=g.get("same", 0), kept=len(g.get("kept_local") or [])))
                for item in (g.get("kept_local") or [])[:6]:
                    self._say(t("geometry_kept", what=item))
            pl = report.get("plans") or {}
            if pl.get("plans"):
                self._say(t("plans_pulled", new=pl.get("written", 0), feat=pl.get("features", 0),
                            same=pl.get("same", 0), kept=len(pl.get("kept_local") or [])))
                for item in (pl.get("kept_local") or [])[:6]:
                    self._say(t("geometry_kept", what=item))
            if report.get("applied") and not report.get("errors"):
                # the fields pyArchInit computes, computed again (GUI thread)
                try:
                    from ..modules.stratigraph.room_derived import recompute
                    d = recompute(self.connection_url, site)
                    self._say(t("derived_recomputed", d=d["datazione"], c=d["cont_per"],
                                o=sum(d["order_layer"].values()), a=len(d["order_layer"])))
                    for err in d["errors"][:5]:
                        self._say(t("error", why=err))
                except Exception as e:  # noqa: BLE001
                    self._say(t("error", why=f"{type(e).__name__}: {e}"))
            if report.get("relations_kept"):
                self._say(t("relations_kept", n=report["relations_kept"]))
            if report.get("overwritten"):
                self._say(t("overwritten_saved", n=report["overwritten"]))
            self._pull = None
            self._busy(False)

        self._run(work, done, action="pull")
