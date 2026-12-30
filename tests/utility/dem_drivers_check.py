"""Run by test_dem_elevations.py in a process of its own, with the drivers of
QGIS that the test session does not load: SpatiaLite (the plugin opens the
layers to draw on with it) and PostgreSQL. Not collected by pytest.

    python dem_drivers_check.py PLUGIN_DIR spatialite|postgres DEM DATABASE
"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from qgis.core import (QgsApplication, QgsCoordinateReferenceSystem, QgsDataSourceUri,  # noqa: E402
                       QgsGeometry, QgsPointXY, QgsProject, QgsProviderRegistry,
                       QgsRasterLayer, QgsVectorLayer, QgsVectorLayerUtils)

plugins, driver, dem_path, database = sys.argv[1:5]
QgsApplication.setPrefixPath(
    os.environ.get("QGIS_PREFIX_PATH", "/Applications/QGIS.app/Contents/MacOS"), True)
app = QgsApplication([], False)
QgsApplication.setPluginPath(plugins)
QgsProviderRegistry.instance(plugins)
app.initQgis()
if driver not in QgsProviderRegistry.instance().providerList():
    print("SKIP: driver %s not loaded" % driver)
    sys.stdout.flush()
    os._exit(0)

from sqlalchemy import create_engine, text                            # noqa: E402
from modules.gis import dem_elevations as dem_el                      # noqa: E402

project = QgsProject.instance()
project.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(3004))
engine = create_engine(database)
uri = QgsDataSourceUri()
if driver == "spatialite":
    uri.setDatabase(engine.url.database)
    uri.setDataSource("", dem_el.US_POINTS, "the_geom")
else:
    u = engine.url
    uri.setConnection(u.host, str(u.port), u.database, u.username, u.password)
    uri.setDataSource("public", dem_el.US_POINTS, "the_geom", "", "gid")
drawing = QgsVectorLayer(uri.uri(), "Quote US disegno", driver)
dem = QgsRasterLayer(dem_path, "DEM fase 2")
assert drawing.isValid() and dem.isValid()
project.addMapLayers([drawing, dem])
assert dem_el.loaded_points() == [drawing]

with engine.connect() as con:
    site, area, unit, gid = con.execute(text(
        "SELECT sito_q, area_q, us_q, gid FROM pyarchinit_quote "
        "WHERE quota_q IS NULL ORDER BY gid")).fetchone()
found = dem_el.find_points(database, dem, site, unit=(area, unit, "US"))
assert found and found[0].gid == gid and found[0].value is not None, found
drawing.selectByExpression('"gid" = %d' % gid)
chosen = dem_el.selected_points(database)
assert chosen == {"pyarchinit_quote": {gid}}, chosen
assert [p.gid for p in dem_el.find_points(database, dem, None, selected=chosen)] == [gid]
where = next(drawing.getSelectedFeatures()).geometry().asPoint()

assert dem_el.fill_new_points([drawing], dem, "s.l.m.") == [drawing]
new = QgsVectorLayerUtils.createFeature(
    drawing, QgsGeometry.fromPointXY(QgsPointXY(where)), {}, drawing.createExpressionContext())
assert (new["quota_q"], new["unita_misu_q"]) == (found[0].value, "s.l.m."), new.attributes()

assert dem_el.write_elevations(engine, found, "DEM fase 2", "s.l.m.") == len(found)
with engine.connect() as con:
    row = con.execute(text("SELECT quota_q, unita_misu_q, rilievo_originale "
                           "FROM pyarchinit_quote WHERE gid=%d" % gid)).fetchone()
assert tuple(row) == (found[0].value, "s.l.m.", "DEM fase 2"), row
assert next(drawing.getSelectedFeatures())["quota_q"] == found[0].value
print("OK")
sys.stdout.flush()
os._exit(0)
