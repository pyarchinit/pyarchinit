"""Provenance of the media sent to a StratiGraph room (profile em-bucket-dtc/1,
E.D.'s example of 14 Dec 2026): defaults per site, EXIF first, a lot per kind,
day and author, the story read back per file, and the columns on every DB path."""
import json
import os
import shutil
import sqlite3

import pytest

from modules.stratigraph import media_provenance as MP

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DBFILES = os.path.join(ROOT, "resources", "dbfiles")
SITE = "Scavo archeologico"


# ── values ───────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("raw,iso", [
    ("2022-06-14", "2022-06-14"), ("14/06/2022", "2022-06-14"), ("14-06-2022", "2022-06-14"),
    ("2022:06:14 10:31:02", "2022-06-14"), ("2022", ""), ("", ""), (None, ""), ("31/02/2022", ""),
])
def test_iso_date_reads_the_forms_dates_take(raw, iso):
    assert MP.iso_date(raw) == iso


def test_orcid_accepts_the_id_or_its_url_and_nothing_else():
    assert MP.orcid("https://orcid.org/0000-0002-1825-0097") == "0000-0002-1825-0097"
    assert MP.orcid("0000-0002-1825-009x") == "0000-0002-1825-009X"
    assert MP.orcid("Mario Rossi") == ""


def test_kind_for_a_picture_a_download_and_anything_else():
    assert MP.kind_for("JPG") == "photo"
    assert MP.kind_for("jpg", "https://example.org/a.jpg") == "download"
    assert MP.kind_for("mp4") == "local_import"
    assert MP.kind_for("geojson", plan=True) == "field_drawing"


def test_lots_split_by_kind_day_and_author():
    # the node makes ONE acquisition of a lot: files of a lot must share them
    a = MP.lot_for("pyArchInit · Send site", "photo", "2023-07-03", "Anna")
    assert a == "pyArchInit · Send site · fotografie · 2023-07-03 · Anna"
    assert a != MP.lot_for("pyArchInit · Send site", "photo", "2023-07-04", "Anna")
    assert a != MP.lot_for("pyArchInit · Send site", "field_drawing", "2023-07-03", "Anna")


# ── the record of one medium ─────────────────────────────────────────────────

def _photo(tmp_path, exif=True):
    Image = pytest.importorskip("PIL.Image")
    p = str(tmp_path / ("exif.jpg" if exif else "plain.jpg"))
    ex = Image.Exif()
    if exif:
        ex[315] = "Anna Fotografa"
        ex.get_ifd(0x8769)[36867] = "2023:07:03 10:15:00"
    Image.new("RGB", (8, 8), (10, 20, 30)).save(p, exif=ex)
    return p


def _row(**over):
    row = {"id_media": 7, "filetype": "jpg", "autore": None, "autore_orcid": None, "licenza": None,
           "data_acquisizione": None, "fonte_url": None, "us": "1", "area": "1",
           "unita_tipo": "US", "data_schedatura": "18/04/2012"}
    row.update(over)
    return row


def test_exif_author_and_date_come_before_the_site_photographer(tmp_path):
    rec, fill, problems = MP.plan_media(_row(), _photo(tmp_path), site=SITE, room="r", lot_name="L",
                                        defaults={"licenza": "CC-BY-4.0", "fotografo": "Fotografo del sito"})
    assert problems == []
    assert rec["profile"] == "em-bucket-dtc/1" and rec["source"]["dtc_kind"] == "photo"
    assert rec["who"] == {"author": "Anna Fotografa"}
    assert rec["when"] == {"made_at": "2023-07-03"}
    assert rec["rights"] == {"license": "CC-BY-4.0"}
    assert rec["source"]["campaign"] == f"{SITE} 2023"
    # an author without an ORCID: a node older than dev195 keeps it only in the note
    assert "autore: Anna Fotografa" in rec["source"]["note"]
    assert fill == {"licenza": "CC-BY-4.0", "autore": "Anna Fotografa", "data_acquisizione": "2023-07-03"}


def test_a_node_from_dev195_keeps_the_name_so_no_note(tmp_path):
    rec, _, _ = MP.plan_media(_row(), _photo(tmp_path), site=SITE, room="r", lot_name="L",
                              defaults={"licenza": "CC-BY-4.0"}, names_kept=True)
    assert rec["who"] == {"author": "Anna Fotografa"}
    assert "autore:" not in rec["source"].get("note", "")


@pytest.mark.parametrize("health,kept", [
    ({"s3dgraphy": "1.6.0.dev194"}, False), ({"s3dgraphy": "1.6.0.dev195"}, True),
    ({"s3dgraphy": "1.6.0.dev210"}, True), ({"s3dgraphy": "1.6.0"}, True), ({}, False)])
def test_the_node_says_from_its_health_whether_names_are_kept(monkeypatch, health, kept):
    from modules.stratigraph import node_client as NC
    seen = []
    monkeypatch.setattr(NC, "_json", lambda req, timeout=30.0: seen.append(req.full_url) or health)
    assert MP.node_keeps_names("https://n/em/") is kept
    assert seen == ["https://n/em/health"]


def test_without_exif_the_site_photographer_and_the_record_date(tmp_path):
    rec, fill, _ = MP.plan_media(_row(), _photo(tmp_path, exif=False), site=SITE, room="r", lot_name="L",
                                 defaults={"licenza": "CC-BY-4.0", "fotografo": "Fotografo del sito",
                                           "fotografo_orcid": "0000-0002-1825-0097"})
    assert rec["who"] == {"author": "Fotografo del sito", "author_orcid": "0000-0002-1825-0097"}
    assert rec["when"] == {"made_at": "2012-04-18"}
    assert "data dalla scheda US" in rec["source"]["note"]
    # the record's date is NOT written into the medium: it is not the photo's
    assert "data_acquisizione" not in fill


def test_the_mediums_own_values_win_and_are_not_rewritten(tmp_path):
    rec, fill, _ = MP.plan_media(_row(autore="Collega", licenza="CC0-1.0", data_acquisizione="2020-01-02"),
                                 _photo(tmp_path), site=SITE, room="r", lot_name="L",
                                 defaults={"licenza": "CC-BY-4.0", "fotografo": "Fotografo del sito"})
    assert rec["who"]["author"] == "Collega" and rec["rights"]["license"] == "CC0-1.0"
    assert rec["when"]["made_at"] == "2020-01-02"
    assert fill == {}


def test_no_licence_anywhere_is_refused_before_the_node(tmp_path):
    rec, _fill, problems = MP.plan_media(_row(), _photo(tmp_path), site=SITE, room="r", lot_name="L",
                                         defaults={})
    assert rec is None and problems == ["licence"]


def test_a_download_says_where_from_and_claims_no_technique(tmp_path):
    rec, _fill, problems = MP.plan_media(_row(fonte_url="10.5281/zenodo.123"), _photo(tmp_path),
                                         site=SITE, room="r", lot_name="L", defaults={"licenza": "CC-BY-4.0"})
    assert problems == []
    assert rec["source"]["dtc_kind"] == "download" and rec["source"]["family"] == "retrieval"
    assert rec["source"]["retrieved_from"] == "10.5281/zenodo.123"
    assert "transformation" not in rec
    rec, _fill, problems = MP.plan_media(_row(fonte_url="archivio comunale"), _photo(tmp_path),
                                         site=SITE, room="r", lot_name="L", defaults={"licenza": "CC-BY-4.0"})
    assert rec is None and problems == ["source"]


# ── the node ─────────────────────────────────────────────────────────────────

class _Node:
    """Answers GET …/dtc and POST …/objects like stratigraph-server dev148."""

    def __init__(self, held=False, told=False):
        self.held, self.told, self.posts = held, told, []

    def __call__(self, request, timeout=30.0):
        url = request.full_url
        if request.get_method() == "GET":
            nodes = [{"id": "r", "node_type": "license"}] if self.told else []
            return {"held": self.held, "corpus": {"nodes": nodes}}
        self.posts.append((url, request.headers.get("Content-type"), request.data))
        return {"created": True}


def _record():
    return MP.record_for(name="a.jpg", media_type="image/jpeg", kind="photo", room="r",
                         lot_name="L", site=SITE, made_at="2023-07-03", licence="CC-BY-4.0")


@pytest.mark.parametrize("held,told,how", [(False, False, "deposited"), (True, False, "described"),
                                          (True, True, "told")])
def test_deposit_sends_what_the_node_lacks(tmp_path, monkeypatch, held, told, how):
    from modules.stratigraph import node_client as NC
    node = _Node(held, told)
    monkeypatch.setattr(NC, "_json", node)
    f = tmp_path / "a.jpg"
    f.write_bytes(b"photo bytes")
    got = MP.deposit("https://n/em", "r", "tok", str(f), _record())
    assert got["how"] == how and got["sha256"] == MP.sha256_of(str(f))
    if how == "deposited":
        url, ctype, body = node.posts[0]
        assert url.endswith("/v1/rooms/r/objects") and ctype.startswith("multipart/form-data")
        # the record FIRST, the bytes after: the node reads the story before the file
        assert body.index(b'name="dtc"') < body.index(b'name="file"') and b"photo bytes" in body
    elif how == "described":
        rec = json.loads(node.posts[0][2])
        assert rec["object"]["sha256"] == got["sha256"]
    else:
        assert node.posts == []


def test_the_story_read_back_is_the_files_own_not_its_lots():
    sha = "a" * 64
    story = {"corpus": {"nodes": [
        {"id": "me", "node_type": "resource", "data": {"checksum": f"sha256:{sha}"}},
        {"id": "me_license", "node_type": "license", "name": "CC-BY-4.0",
         "data": {"license_type": "CC-BY-4.0", "attributed_at": "2023-07-03"}},
        {"id": "other", "node_type": "resource", "data": {"checksum": "sha256:" + "b" * 64}},
        {"id": "other_license", "node_type": "license", "name": "CC0-1.0", "data": {"license_type": "CC0-1.0"}},
        {"id": "lot", "node_type": "dtc_acquisition", "name": "L",
         "data": {"dtc_kind": "photo", "source_note": "autore: Anna Fotografa", "created_at": "2023-07-03"}}],
        "edges": [
            {"edge_type": "has_license", "source": "me", "target": "me_license"},
            {"edge_type": "has_license", "source": "other", "target": "other_license"},
            {"edge_type": "dtc_had_output", "source": "lot", "target": "me"},
            {"edge_type": "dtc_had_output", "source": "lot", "target": "other"}]}}
    assert MP.facts_of(story, sha) == {"licenza": "CC-BY-4.0", "data_acquisizione": "2023-07-03",
                                      "autore": "Anna Fotografa"}
    assert MP.facts_of(story, "c" * 64) == {}


# ── the database ─────────────────────────────────────────────────────────────

def test_the_empty_templates_and_the_pg_schema_carry_the_columns():
    for name in ("pyarchinit.sqlite", "pyarchinit_db.sqlite"):
        c = sqlite3.connect(os.path.join(DBFILES, name))
        for tbl, cols in (("media_table", MP.MEDIA_COLUMNS), ("site_table", MP.SITE_COLUMNS)):
            have = {r[1] for r in c.execute(f"pragma table_info({tbl})")}
            assert set(cols) <= have, (name, tbl)
        c.close()
    sql = open(os.path.join(DBFILES, "pyarchinit_schema_updated.sql"), encoding="utf-8").read()
    media = sql[sql.index("CREATE TABLE public.media_table ("):]
    media = media[:media.index(");")]
    site = sql[sql.index("CREATE TABLE public.site_table ("):]
    site = site[:site.index(");")]
    assert all(f"    {c} text" in media for c in MP.MEDIA_COLUMNS)
    assert all(f"    {c} text" in site for c in MP.SITE_COLUMNS)


def test_the_updaters_and_the_module_name_the_same_columns():
    from modules.db.sqlite_db_updater import MEDIA_PROVENANCE_COLUMNS
    assert MEDIA_PROVENANCE_COLUMNS == {"media_table": MP.MEDIA_COLUMNS, "site_table": MP.SITE_COLUMNS}


def test_the_sqlite_updater_adds_them_to_an_old_database(tmp_path):
    from modules.db.sqlite_db_updater import SQLiteDBUpdater
    db = str(tmp_path / "old.sqlite")
    shutil.copy(os.path.join(DBFILES, "pyarchinit_db.sqlite"), db)
    c = sqlite3.connect(db)
    for tbl, cols in (("media_table", MP.MEDIA_COLUMNS), ("site_table", MP.SITE_COLUMNS)):
        for col in cols:
            c.execute(f"alter table {tbl} drop column {col}")
    c.commit(); c.close()
    up = SQLiteDBUpdater(db)
    assert up.needs_update()
    up.conn = sqlite3.connect(db); up.cursor = up.conn.cursor()
    up.update_media_provenance_columns()
    up.conn.commit(); up.conn.close()
    c = sqlite3.connect(db)
    assert set(MP.MEDIA_COLUMNS) <= {r[1] for r in c.execute("pragma table_info(media_table)")}
    assert set(MP.SITE_COLUMNS) <= {r[1] for r in c.execute("pragma table_info(site_table)")}


def test_site_defaults_fill_only_the_empty_media(tmp_path):
    db = str(tmp_path / "s.sqlite")
    shutil.copy(os.path.join(DBFILES, "pyarchinit_db.sqlite"), db)
    url = "sqlite:///" + db
    before = MP.without_licence(url, SITE)
    assert before["media"] > 0 and before["without"] == before["media"] and before["site_licence"] == ""
    c = sqlite3.connect(db)
    first = c.execute("select min(m.id_media) from media_table m join media_to_entity_table e "
                      "on e.id_media=m.id_media where e.entity_type='US'").fetchone()[0]
    c.close()
    MP.set_media_values(url, [first], {"licenza": "CC0-1.0", "autore": "Collega", "autore_orcid": None})
    MP.save_site_defaults(url, SITE, {"licenza": "CC-BY-4.0", "fotografo": "Fotografo del sito"})
    changed = MP.apply_site_defaults(url, SITE)
    assert changed == before["media"] - 1      # the first one keeps its own values
    c = sqlite3.connect(db)
    assert c.execute("select licenza, autore from media_table where id_media=?", (first,)).fetchone() \
        == ("CC0-1.0", "Collega")
    after = MP.without_licence(url, SITE)
    assert after["without"] == 0 and after["site_licence"] == "CC-BY-4.0"



def test_applying_the_site_keeps_what_the_camera_wrote(tmp_path):
    """«Apply now» must not hide the EXIF author behind the site's photographer."""
    db = str(tmp_path / "e.sqlite")
    shutil.copy(os.path.join(DBFILES, "pyarchinit_db.sqlite"), db)
    url = "sqlite:///" + db
    photo = _photo(tmp_path, exif=True)
    c = sqlite3.connect(db)
    first = c.execute("select min(m.id_media) from media_table m join media_to_entity_table e "
                      "on e.id_media=m.id_media where e.entity_type='US'").fetchone()[0]
    c.execute("update media_table set filepath=? where id_media=?", (photo, first))
    c.commit(); c.close()
    MP.save_site_defaults(url, SITE, {"licenza": "CC-BY-4.0", "fotografo": "Fotografo del sito"})
    MP.apply_site_defaults(url, SITE)
    c = sqlite3.connect(db)
    author, date, licence = c.execute("select autore, data_acquisizione, licenza from media_table "
                                      "where id_media=?", (first,)).fetchone()
    assert (author, date, licence) == ("Anna Fotografa", "2023-07-03", "CC-BY-4.0")
    others = c.execute("select count(*) from media_table where id_media<>? and autore='Fotografo del sito'",
                       (first,)).fetchone()[0]
    assert others > 0

# ── the windows ──────────────────────────────────────────────────────────────

def test_the_two_windows_open_save_and_apply(tmp_path, monkeypatch):
    pytest.importorskip("qgis.gui")
    from qgis.PyQt.QtWidgets import QMessageBox
    from gui import media_provenance_dialog as D
    monkeypatch.setattr(QMessageBox, "information", lambda *a, **k: None)
    db = str(tmp_path / "w.sqlite")
    shutil.copy(os.path.join(DBFILES, "pyarchinit_db.sqlite"), db)
    url = "sqlite:///" + db
    site = D.SiteProvenanceDialog(url, SITE)
    site.photographer.setText("Fotografo del sito")
    site.orcid.setText("https://orcid.org/0000-0002-1825-0097")
    site.licence.setCurrentText("CC-BY-4.0")
    site._apply()
    assert "0" in site.counts.text()
    site._save()
    c = sqlite3.connect(db)
    assert c.execute("select fotografo, fotografo_orcid, licenza from site_table where sito=?", (SITE,)).fetchone() \
        == ("Fotografo del sito", "0000-0002-1825-0097", "CC-BY-4.0")
    names = [r[0] for r in c.execute("select t.media_filename from media_thumb_table t join media_to_entity_table e "
                                     "on e.id_media=t.id_media where e.entity_type='US' limit 2")]
    ids = D.media_ids_for_names(url, names)
    assert len(ids) >= 2
    # the sample database holds several files per name: the window says so
    warned = D.MediaProvenanceDialog(url, ids, names=2)
    assert str(len(ids)) in warned.windowTitle()
    ids = ids[:1] + [i for i in ids[1:] if names[1] in [r[0] for r in c.execute(
        "select media_filename from media_thumb_table where id_media=?", (i,))]][:1]
    many = D.MediaProvenanceDialog(url, ids)
    many.author.setText("Collega")
    many.date.setText("03/07/2023")
    many._save()
    rows = c.execute(f"select autore, licenza, data_acquisizione from media_table where id_media in ({ids[0]},{ids[1]})").fetchall()
    # the licence left empty in the window is left alone in the rows
    assert rows == [("Collega", "CC-BY-4.0", "2023-07-03")] * 2


# ── correcting a story already deposited (attribution act, dev195) ──────────

def test_noorcid_is_no_id_and_the_note_can_be_left_out():
    sha = "a" * 64
    story = {"corpus": {"nodes": [
        {"id": "me", "node_type": "resource", "data": {"checksum": f"sha256:{sha}"}},
        {"id": "au", "node_type": "author", "name": "Enzo Cocca", "data": {"orcid": "noorcid"}},
        {"id": "lot", "node_type": "dtc_acquisition", "data": {"source_note": "autore: Vecchio Nome"}}],
        "edges": [{"edge_type": "has_author", "source": "me", "target": "au"},
                  {"edge_type": "dtc_had_output", "source": "lot", "target": "me"}]}}
    assert MP.facts_of(story, sha) == {"autore": "Enzo Cocca"}
    only_note = {"corpus": {"nodes": [story["corpus"]["nodes"][0], story["corpus"]["nodes"][2]],
                            "edges": [story["corpus"]["edges"][1]]}}
    assert MP.facts_of(only_note, sha) == {"autore": "Vecchio Nome"}
    assert MP.facts_of(only_note, sha, notes=False) == {}


@pytest.mark.parametrize("local,there,kept,send,held", [
    # same on both sides: nothing
    ({"licenza": "CC-BY-4.0", "autore": "Anna"}, {"licenza": "CC-BY-4.0", "autore": "Anna"}, True, {}, 0),
    # a licence changed here
    ({"licenza": "CC-BY-SA-4.0"}, {"licenza": "CC-BY-4.0"}, True, {"license": "CC-BY-SA-4.0"}, 0),
    # an empty column is «not filled in», never a withdrawal
    ({"licenza": "", "autore": None}, {"licenza": "CC-BY-4.0", "autore": "Anna"}, True, {}, 0),
    # a name only in the old note: on a dev195 node it becomes a statement
    ({"autore": "Anna"}, {}, True, {"author_name": "Anna"}, 0),
    ({"autore": "Anna"}, {}, False, {}, 1),
    # an ORCID added here: the iD and the name
    ({"autore": "Anna", "autore_orcid": "https://orcid.org/0000-0002-1825-0097"}, {"autore": "Anna"}, False,
     {"author": "0000-0002-1825-0097", "author_name": "Anna"}, 0),
    # the node has an ORCID, the database a different person without one
    ({"autore": "Bruno"}, {"autore": "Anna", "autore_orcid": "0000-0002-1825-0097"}, True,
     {"author_name": "Bruno"}, 0),
])
def test_the_correction_is_what_differs(local, there, kept, send, held):
    got, back = MP.correction_for(local, there, names_kept=kept)
    assert got == send and len(back) == held


def test_the_attribution_act_names_the_checksum_and_only_the_fields_given(monkeypatch):
    from modules.stratigraph import node_client as NC
    sent = []

    def node(req, timeout=30.0):
        sent.append((req.full_url, req.get_method(), json.loads(req.data)))
        return {"act": "attribution", "report": {"warnings": [MP.AUTHOR_WITHOUT_ORCID]}}
    monkeypatch.setattr(NC, "_json", node)
    got = MP.send_corrections("https://n/em", "tok", [
        {"name": "a.jpg", "sha256": "a" * 64, "send": {"license": "CC-BY-SA-4.0", "author_name": "Enzo Cocca"}}])
    assert got == {"sent": 1, "warnings": [MP.AUTHOR_WITHOUT_ORCID], "errors": []}
    url, method, body = sent[0]
    assert url == "https://n/em/v1/corpus/append" and method == "POST"
    assert body == {"act": "attribution", "checksum": "sha256:" + "a" * 64,
                    "license": "CC-BY-SA-4.0", "author_name": "Enzo Cocca"}


def test_the_room_window_offers_the_correction():
    src = open(os.path.join(ROOT, "gui", "stratigraph_room_dialog.py"), encoding="utf-8").read()
    assert "self.btn_fix_provenance.clicked.connect(self._fix_provenance)" in src
    assert "MP.corrections(" in src and "MP.send_corrections(" in src
    from gui.stratigraph_i18n import TEXTS
    for key in ("fix_provenance", "fix_provenance_tip", "fix_provenance_none", "fix_provenance_ask",
                "fix_provenance_held", "fix_provenance_done", "fix_provenance_no_orcid"):
        assert len(TEXTS[key]) == 10, key


def test_a_corrected_licence_does_not_move_the_day_the_photo_was_taken():
    sha = "a" * 64
    story = {"corpus": {"nodes": [
        {"id": "me", "node_type": "resource", "data": {"checksum": f"sha256:{sha}"}},
        {"id": "lic", "node_type": "license", "name": "CC-BY-SA-4.0",
         "data": {"license_type": "CC-BY-SA-4.0", "attributed_at": "2026-12-14T18:12:29Z"}},
        {"id": "lot", "node_type": "dtc_acquisition", "data": {"dtc_kind": "photo", "created_at": "2023-07-03"}}],
        "edges": [{"edge_type": "has_license", "source": "me", "target": "lic"},
                  {"edge_type": "dtc_had_output", "source": "lot", "target": "me"}]}}
    assert MP.facts_of(story, sha)["data_acquisizione"] == "2023-07-03"
