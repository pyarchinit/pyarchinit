"""Elevation points filled from a DEM (30 Dec 2026)."""
import sqlite3
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
pytest.importorskip("qgis.core")

import numpy as np                                                    # noqa: E402
from osgeo import gdal, osr                                           # noqa: E402
from qgis.core import (QgsCoordinateReferenceSystem, QgsCoordinateTransform,  # noqa: E402
                       QgsDefaultValue, QgsGeometry, QgsPointXY, QgsProject,
                       QgsRasterLayer, QgsVectorLayer, QgsVectorLayerUtils)
from sqlalchemy import create_engine, text                            # noqa: E402

from modules.gis import dem_elevations as dem_el                      # noqa: E402

DB = ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"
SITE = "Scavo archeologico"


def _raster(path, epsg, centre, size=400, step=1.0, kind=gdal.GDT_Float32, bands=1):
    """Value = 100 + column; the right quarter has no data."""
    x0, y0 = centre[0] - size * step / 2, centre[1] + size * step / 2
    out = gdal.GetDriverByName("GTiff").Create(str(path), size, size, bands, kind)
    out.SetGeoTransform((x0, step, 0, y0, 0, -step))
    srs = osr.SpatialReference()
    srs.ImportFromEPSG(epsg)
    out.SetProjection(srs.ExportToWkt())
    data = np.tile(np.arange(size, dtype="float32"), (size, 1)) + 100
    data[:, size * 3 // 4:] = -9999
    for b in range(1, bands + 1):
        out.GetRasterBand(b).SetNoDataValue(-9999 if kind == gdal.GDT_Float32 else 0)
        out.GetRasterBand(b).WriteArray(data if kind == gdal.GDT_Float32 else data % 250)
    out = None
    return QgsRasterLayer(str(path), "DEM fase 2")


@pytest.fixture
def site(tmp_path):
    """The example database with four points of one unit left empty."""
    path = tmp_path / "copia.sqlite"
    shutil.copy(DB, path)
    con = sqlite3.connect(path)
    area, unit, _ = con.execute(
        "SELECT area_q, us_q, count(*) FROM pyarchinit_quote WHERE sito_q=? "
        "GROUP BY 1,2 HAVING count(*)>=4 ORDER BY 3 DESC", (SITE,)).fetchone()
    gids = [g for g, in con.execute(
        "SELECT gid FROM pyarchinit_quote WHERE sito_q=? AND area_q=? AND us_q=? "
        "ORDER BY gid LIMIT 4", (SITE, area, unit))]
    con.execute("UPDATE pyarchinit_quote SET quota_q=NULL, unita_misu_q=NULL "
                "WHERE gid IN (%s)" % ",".join(map(str, gids)))
    con.execute("UPDATE pyarchinit_quote SET unita_misu_q='locale' WHERE gid=?", (gids[0],))
    con.commit()
    con.close()
    conn_str = "sqlite:///%s" % path
    layer = dem_el.points_layer(conn_str, dem_el.US_POINTS)
    points = {int(f["gid"]): f.geometry().asPoint() for f in layer.getFeatures()
              if int(f["gid"]) in gids}
    yield {"conn": conn_str, "path": path, "unit": (area, unit, "US"), "gids": gids,
           "points": points, "crs": layer.crs()}
    QgsProject.instance().removeAllMapLayers()


def _dem_around(site, tmp_path, epsg=None, **options):
    any_point = next(iter(site["points"].values()))
    epsg = epsg or int(site["crs"].postgisSrid())
    there = QgsCoordinateTransform(site["crs"], QgsCoordinateReferenceSystem.fromEpsgId(epsg),
                                   QgsProject.instance()).transform(any_point)
    return _raster(tmp_path / ("dem%d.tif" % epsg), epsg, (there.x(), there.y()), **options)


def _expected(dem, point):
    column = int((point.x() - dem.extent().xMinimum()) / dem.rasterUnitsPerPixelX())
    return 100.0 + column


@pytest.mark.parametrize("epsg", [None, 32633])
def test_the_value_is_the_one_under_the_point(site, tmp_path, epsg):
    dem = _dem_around(site, tmp_path, epsg)
    found = dem_el.find_points(site["conn"], dem, SITE, unit=site["unit"])
    assert [p.gid for p in found] == site["gids"]
    move = QgsCoordinateTransform(site["crs"], dem.crs(), QgsProject.instance())
    for point in found:
        assert point.value == _expected(dem, move.transform(site["points"][point.gid]))


def test_writing_fills_only_what_is_empty(site, tmp_path):
    dem = _dem_around(site, tmp_path)
    engine = create_engine(site["conn"])
    before = sqlite3.connect(site["path"]).execute(
        "SELECT * FROM pyarchinit_quote ORDER BY gid").fetchall()
    found = dem_el.find_points(site["conn"], dem, SITE)
    assert [p.gid for p in found] == sorted(site["gids"])
    # someone else fills one of them in the meantime
    with engine.begin() as con:
        con.execute(text("UPDATE pyarchinit_quote SET quota_q=1 WHERE gid=%d" % site["gids"][3]))
    assert dem_el.write_elevations(engine, found, dem.name(), "s.l.m.") == 3
    after = sqlite3.connect(site["path"]).execute(
        "SELECT * FROM pyarchinit_quote ORDER BY gid").fetchall()
    assert {a[0] for a, b in zip(after, before) if a != b} == set(site["gids"])
    rows = {r[0]: r[1:] for r in sqlite3.connect(site["path"]).execute(
        "SELECT gid, quota_q, unita_misu_q, rilievo_originale FROM pyarchinit_quote")}
    values = {p.gid: p.value for p in found}
    first, second, _, fourth = site["gids"]
    assert rows[first] == (values[first], "locale", "DEM fase 2")
    assert rows[second] == (values[second], "s.l.m.", "DEM fase 2")
    assert rows[fourth][0] == 1
    assert dem_el.find_points(site["conn"], dem, SITE) == []


def test_outside_the_dem_there_is_no_value(site, tmp_path):
    centre = next(iter(site["points"].values()))
    srid = int(site["crs"].postgisSrid())
    far = _raster(tmp_path / "far.tif", srid, (centre.x() + 5000, centre.y()))
    hole = _raster(tmp_path / "hole.tif", srid, (centre.x() - 150, centre.y()))
    for dem in (far, hole):
        found = dem_el.find_points(site["conn"], dem, SITE)
        assert len(found) == 4 and {p.value for p in found} == {None}
        assert dem_el.write_elevations(create_engine(site["conn"]), found, "x", "m") == 0


def test_the_points_selected_on_the_map(site, tmp_path):
    dem = _dem_around(site, tmp_path)
    layer = dem_el.points_layer(site["conn"], dem_el.US_POINTS)
    other = QgsVectorLayer("%s|layername=pyarchinit_quote" % DB, "altro db", "ogr")
    QgsProject.instance().addMapLayers([layer, other])
    keep = site["gids"][:2]
    layer.selectByExpression('"gid" IN (%s)' % ",".join(map(str, keep + [0])))
    other.selectAll()
    chosen = dem_el.selected_points(site["conn"])
    assert chosen == {"pyarchinit_quote": set(keep)}
    found = dem_el.find_points(site["conn"], dem, None, selected=chosen)
    assert [p.gid for p in found] == keep


def test_wall_points_only_when_asked(site, tmp_path):
    con = sqlite3.connect(site["path"])
    con.execute("UPDATE pyarchinit_quote_usm SET quota_q=NULL")
    con.commit()
    wall_site, walls = con.execute(
        "SELECT sito_q, count(*) FROM pyarchinit_quote_usm GROUP BY 1 ORDER BY 2 DESC").fetchone()
    con.close()
    dem = _dem_around(site, tmp_path)
    assert not [p for p in dem_el.find_points(site["conn"], dem, wall_site)
                if p.table == dem_el.USM_POINTS]
    assert len([p for p in dem_el.find_points(site["conn"], dem, wall_site, walls=True)
                if p.table == dem_el.USM_POINTS]) == walls


@pytest.mark.parametrize("epsg", [None, 32633])
def test_a_new_point_takes_its_elevation(site, tmp_path, epsg):
    dem = _dem_around(site, tmp_path, epsg)
    layer = dem_el.points_layer(site["conn"], dem_el.US_POINTS)
    QgsProject.instance().addMapLayers([layer, dem])
    where = site["points"][site["gids"][1]]
    fields = layer.fields()

    def draw(point):
        new = QgsVectorLayerUtils.createFeature(
            layer, QgsGeometry.fromPointXY(point), {}, layer.createExpressionContext())
        return [new[n] for n in ("quota_q", "unita_misu_q", "rilievo_originale")]

    assert dem_el.fill_new_points([layer], dem, "s.l.m.") == [layer]
    assert dem_el.dem_in_use([layer]) == dem.id()
    move = QgsCoordinateTransform(site["crs"], dem.crs(), QgsProject.instance())
    assert draw(where) == [_expected(dem, move.transform(where)), "s.l.m.", "DEM fase 2"]
    assert dem_el._empty(draw(QgsPointXY(where.x() + 9000, where.y()))[0])

    dem_el.stop_new_points(layer)
    assert dem_el.dem_in_use([layer]) == "" and dem_el._empty(draw(where)[0])

    mine = fields.indexOf("unita_misu_q")
    layer.setDefaultValueDefinition(mine, QgsDefaultValue("'mia'"))
    dem_el.fill_new_points([layer], dem, "s.l.m.")
    assert draw(where)[1] == "mia"
    dem_el.stop_new_points(layer)
    assert layer.defaultValueDefinition(mine).expression() == "'mia'"


def test_a_photograph_is_not_a_dem(site, tmp_path):
    centre = next(iter(site["points"].values()))
    where = (centre.x(), centre.y())
    assert dem_el.is_dem(_raster(tmp_path / "a.tif", 3004, where))
    assert not dem_el.is_dem(_raster(tmp_path / "b.tif", 3004, where, kind=gdal.GDT_Byte))
    assert not dem_el.is_dem(_raster(tmp_path / "c.tif", 3004, where, bands=3))
    assert not dem_el.is_dem(dem_el.points_layer(site["conn"], dem_el.US_POINTS))


def test_a_missing_table_is_an_error_not_an_empty_list(tmp_path):
    empty = tmp_path / "vuoto.sqlite"
    sqlite3.connect(empty).execute("CREATE TABLE x (a)").connection.close()
    dem = _raster(tmp_path / "d.tif", 3004, (0, 0))
    with pytest.raises(RuntimeError):
        dem_el.find_points("sqlite:///%s" % empty, dem, SITE)


def test_measures_already_used(site):
    assert dem_el.measures_in_use(create_engine(site["conn"]), SITE) == ["locale", "s.l.m."]


# -------------------------------------------------------------- the window

@pytest.fixture
def window(site, tmp_path):
    from types import SimpleNamespace
    from gui.dem_elevations_dialog import DemElevationsDialog
    dem = _dem_around(site, tmp_path)
    layer = dem_el.points_layer(site["conn"], dem_el.US_POINTS)
    photo = _raster(tmp_path / "foto.tif", 3004, (0, 0), bands=3)
    QgsProject.instance().addMapLayers([photo, dem, layer])
    manager = SimpleNamespace(conn_str=site["conn"], engine=create_engine(site["conn"]))
    opened = []

    def make(unit=None, lang="it"):
        opened.append(DemElevationsDialog(None, manager, SITE, unit, lang))
        return opened[-1]
    make.dem, make.layer, make.site = dem, layer, site
    yield make
    for dialog in opened:
        try:
            dialog.close()
        except RuntimeError:
            pass


def test_from_the_form_on_its_unit(window):
    dialog = window(window.site["unit"])
    assert dialog.combo_scope.currentData() == "unit" and dialog.table.rowCount() == 4
    assert dialog.dem() is window.dem and dialog.combo_dem.count() == 1
    assert not dialog.button_write.isEnabled() and dialog.button_write.toolTip()
    dialog.combo_measure.setEditText("s.l.m.")
    assert dialog.button_write.isEnabled()
    dialog.write()
    assert "Quote scritte: 4" in dialog.label.text() and "Prendi dalle quote GIS" in dialog.label.text()
    assert dialog.table.rowCount() == 0 and not dialog.button_write.isEnabled()


def test_from_the_menu_follows_the_selection(window):
    dialog = window()
    assert dialog.combo_scope.currentData() == "site"
    dialog.combo_scope.setCurrentIndex(dialog.combo_scope.findData("selected"))
    assert dialog.table.rowCount() == 0
    window.layer.selectByExpression('"gid" = %d' % window.site["gids"][0])
    assert dialog.table.rowCount() == 1 and "(1)" in dialog.combo_scope.currentText()


def test_the_tick_for_the_new_points(window):
    dialog = window()
    assert not dialog.check_new.isEnabled()
    dialog.combo_measure.setEditText("s.l.m.")
    dialog.check_new.setChecked(True)
    assert dem_el.dem_in_use([window.layer]) == window.dem.id() and dialog.label_new.text()
    dialog.close()
    assert dem_el.dem_in_use([window.layer]) == window.dem.id()     # it outlives the window
    again = window()
    assert again.check_new.isChecked() and again.measure() == "s.l.m."
    again.check_new.setChecked(False)
    assert dem_el.dem_in_use([window.layer]) == ""


def test_a_dem_taken_away_is_not_replaced(window, tmp_path):
    centre = next(iter(window.site["points"].values()))
    other = _raster(tmp_path / "altro.tif", 3004, (centre.x(), centre.y()))
    QgsProject.instance().addMapLayer(other)
    dialog = window()
    dialog.combo_dem.setLayer(window.dem)
    dialog.combo_measure.setEditText("s.l.m.")
    dialog.check_new.setChecked(True)
    dialog.combo_dem.setLayer(other)                                 # the user picks another
    dialog.combo_dem.activated.emit(dialog.combo_dem.currentIndex())
    assert dem_el.dem_in_use([window.layer]) == other.id()
    dialog.combo_dem.setLayer(window.dem)
    dialog.combo_dem.activated.emit(dialog.combo_dem.currentIndex())
    QgsProject.instance().removeMapLayer(window.dem.id())
    assert not dialog.check_new.isChecked() and dem_el.dem_in_use([window.layer]) == ""


def test_texts_in_every_language(window):
    import string
    from gui.dem_elevations_i18n import TEXTS
    from modules.utility.pyarchinit_i18n_stratigraphic import UNIT_TYPE_ABBREV
    names = lambda t: {f for _, f, _, _ in string.Formatter().parse(t) if f}  # noqa: E731
    assert set(TEXTS) == set(UNIT_TYPE_ABBREV)
    for lang, here in TEXTS.items():
        assert {k: names(v) for k, v in here.items()} == {k: names(v) for k, v in TEXTS["it"].items()}
        assert here["columns"].count("|") == 3
    assert window(lang="el").windowTitle() == TEXTS["el"]["title"]


def test_menu_and_form_open_it():
    plugin = (ROOT / "pyarchinitPlugin.py").read_text("utf-8")
    form = (ROOT / "tabs" / "US_USM.py").read_text("utf-8")
    assert "self.actionDemElevations.triggered.connect(self._run_dem_elevations)" in plugin
    assert '"actionDemElevations",' in plugin                         # taken away by unload
    assert "pushButton_dem_elevations.clicked.connect(self.open_dem_elevations)" in form
    assert (ROOT / "resources" / "icons" / "dem_elevations.png").is_file()


def _with_real_driver(driver, dem, database):
    import os
    import subprocess
    plugins = "/Applications/QGIS.app/Contents/PlugIns/qgis"
    if not Path(plugins).is_dir():
        pytest.skip("QGIS drivers not found")
    env = dict(os.environ)
    # Outside the QGIS app the SpatiaLite driver finds its libraries only
    # through DYLD_LIBRARY_PATH: without it every layer it opens is invalid.
    lib = Path(plugins).parents[1] / "MacOS" / "lib"
    if sys.platform == "darwin" and lib.is_dir():
        env["DYLD_LIBRARY_PATH"] = os.pathsep.join(
            p for p in (str(lib), env.get("DYLD_LIBRARY_PATH")) if p)
    out = subprocess.run(
        [sys.executable, str(ROOT / "tests" / "utility" / "dem_drivers_check.py"),
         plugins, driver, dem, database], capture_output=True, text=True, timeout=60,
        env=env)
    if "SKIP" in out.stdout:
        pytest.skip(out.stdout.strip())
    assert out.stdout.strip().endswith("OK"), out.stdout + out.stderr[-3000:]


def test_the_layers_the_plugin_draws_on(site, tmp_path):
    con = sqlite3.connect(site["path"])
    con.execute("UPDATE pyarchinit_quote SET unita_misu_q=NULL WHERE quota_q IS NULL")
    con.commit()
    con.close()
    dem = _dem_around(site, tmp_path)
    _with_real_driver("spatialite", dem.source(), site["conn"])


def test_on_postgresql(tmp_path):
    from tests.sync.conftest_pg import PG_CONN_STR
    from sqlalchemy.engine import make_url
    name = "pyarchinit_test_dem"
    admin = create_engine(PG_CONN_STR, connect_args={"connect_timeout": 3},
                          isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as con:
            con.execute(text("DROP DATABASE IF EXISTS " + name))
            con.execute(text("CREATE DATABASE " + name))
    except Exception:
        pytest.skip("PostgreSQL not reachable")
    url = make_url(PG_CONN_STR).set(database=name)
    engine = create_engine(url)
    try:
        with engine.begin() as con:
            if not con.execute(text("SELECT count(*) FROM pg_available_extensions "
                                    "WHERE name='postgis'")).scalar():
                pytest.skip("PostGIS not available")
            con.execute(text("CREATE EXTENSION postgis"))
            for table in (dem_el.US_POINTS, dem_el.USM_POINTS):
                con.execute(text(
                    "CREATE TABLE %s (gid BIGSERIAL PRIMARY KEY, sito_q varchar(80), area_q TEXT, "
                    "us_q TEXT, unita_misu_q varchar(80), quota_q double precision, "
                    "the_geom geometry(Point,-1), rilievo_originale varchar, "
                    "unita_tipo_q varchar)" % table))
            con.execute(text(
                "INSERT INTO pyarchinit_quote (sito_q, area_q, us_q, quota_q, the_geom) VALUES "
                "('L''Aquila','1','5',NULL,ST_SetSRID(ST_MakePoint(1000,1000),-1)),"
                "('L''Aquila','1','5',7,ST_SetSRID(ST_MakePoint(1000,1000),-1))"))
        dem = _raster(tmp_path / "pg.tif", 3004, (1000, 1000))
        _with_real_driver("postgres", dem.source(), url.render_as_string(hide_password=False))
        with engine.connect() as con:
            assert con.execute(text(
                "SELECT quota_q FROM pyarchinit_quote ORDER BY gid")).fetchall() == [(300.0,), (7.0,)]
    finally:
        engine.dispose()
        with admin.connect() as con:
            con.execute(text("DROP DATABASE IF EXISTS %s WITH (FORCE)" % name))
        admin.dispose()
