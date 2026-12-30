# -*- coding: utf-8 -*-
"""Elevation points filled from a DEM.

Two ways, both on ``pyarchinit_quote`` and ``pyarchinit_quote_usm``:

* the points already drawn and still without elevation: ``find_points`` reads
  them with the value the DEM has there, ``write_elevations`` writes it;
* the points still to be drawn: ``fill_new_points`` gives the loaded layers a
  default value that QGIS computes when the point is digitised.

An elevation that is there is never replaced. A DEM looks from above: on a
wall it is right for the crest, not for a point on the elevation drawing.
"""
from __future__ import annotations

import math
import os
from collections import namedtuple

from qgis.core import (QgsCoordinateTransform, QgsDataSourceUri, QgsDefaultValue,
                       QgsExpression, QgsFeatureRequest, QgsProject,
                       QgsRasterLayer, QgsVectorLayer)
from sqlalchemy import text
from sqlalchemy.engine import make_url

from modules.utility.pyarchinit_i18n_stratigraphic import is_usm_type

US_POINTS = 'pyarchinit_quote'
USM_POINTS = 'pyarchinit_quote_usm'
#: Custom property of a layer whose new points take their elevation from a DEM.
MARK = 'pyarchinit/dem_elevations'

#: ``value`` is None outside the DEM or where it has no data.
Point = namedtuple('Point', 'table gid area unit value')


# ------------------------------------------------------------------ the DEM

def is_dem(layer):
    """A raster of elevations: not a map service, not a photograph."""
    if not isinstance(layer, QgsRasterLayer) or not layer.isValid():
        return False
    if layer.providerType() != 'gdal' or layer.bandCount() > 2:
        return False
    data_type = layer.dataProvider().dataType(1)
    return data_type not in (type(data_type)(0), type(data_type)(1))  # unknown, byte


def _dem_crs(dem, points_crs):
    return dem.crs() if dem.crs().isValid() else points_crs


def _value_at(dem, point):
    value, found = dem.dataProvider().sample(point, 1)
    return round(float(value), 2) if found and math.isfinite(value) else None


# --------------------------------------------------------------- the points

def points_layer(conn_str, table):
    """The table of the points as a layer outside the project, or None."""
    url = make_url(str(conn_str))
    options = QgsVectorLayer.LayerOptions(loadDefaultStyle=False)
    if url.drivername.startswith('sqlite'):
        if not os.path.isfile(url.database or ''):
            return None
        layer = QgsVectorLayer('%s|layername=%s' % (url.database, table),
                               table, 'ogr', options)
    else:
        uri = QgsDataSourceUri()
        uri.setConnection(url.host or '', str(url.port or 5432), url.database or '',
                          url.username or '', url.password or '')
        uri.setDataSource('public', table, 'the_geom', '', 'gid')
        layer = QgsVectorLayer(uri.uri(), table, 'postgres', options)
    return layer if layer.isValid() else None


def _source(layer):
    """(table, database) of a loaded layer; the view of a table is the table."""
    if layer.providerType() == 'ogr':
        path, _, rest = layer.source().partition('|')
        table = next((p.split('=', 1)[1] for p in rest.split('|')
                      if p.lower().startswith('layername=')), '')
        database = os.path.realpath(path)
    else:
        uri = QgsDataSourceUri(layer.source())
        table = uri.table()
        database = (os.path.realpath(uri.database()) if layer.providerType() == 'spatialite'
                    else (uri.host(), uri.database()))
    return table, database


def _same_database(database, conn_str):
    url = make_url(str(conn_str))
    if url.drivername.startswith('sqlite'):
        return database == os.path.realpath(url.database or '')
    return database == (url.host or '', url.database or '')


def loaded_points(project=None, views=False):
    """The loaded layers of the points; with *views*, their views as well."""
    found = []
    for layer in (project or QgsProject.instance()).mapLayers().values():
        if isinstance(layer, QgsVectorLayer) and layer.isValid():
            table, _ = _source(layer)
            if table in (US_POINTS, USM_POINTS) or (
                    views and table in (US_POINTS + '_view', USM_POINTS + '_view')):
                found.append(layer)
    return found


def selected_points(conn_str, project=None):
    """{table: gids} selected on the map, among the layers of this database."""
    chosen = {}
    for layer in loaded_points(project, views=True):
        table, database = _source(layer)
        if layer.selectedFeatureCount() and _same_database(database, conn_str):
            if table.endswith('_view'):
                table = table[:-len('_view')]
            chosen.setdefault(table, set()).update(
                int(f['gid']) for f in layer.selectedFeatures())
    return chosen


def crs_of_points(layer, project=None):
    """The CRS of the table; if it has none, of the layer on the map, then
    of the project (PostgreSQL templates declare the geometry with -1)."""
    if layer.crs().isValid():
        return layer.crs()
    project = project or QgsProject.instance()
    for loaded in loaded_points(project, views=True):
        if loaded.crs().isValid():
            return loaded.crs()
    return project.crs()


def _empty(value):
    return value is None or str(value).strip() in ('', 'NULL')


def find_points(conn_str, dem, site, unit=None, selected=None, walls=False, project=None):
    """The points without elevation, each with the value of *dem* there.

    *unit* is (area, unit, unit type) and narrows the search to one record;
    *selected* is what ``selected_points`` returns and replaces the site.
    *walls* adds the layer of the wall elevations.
    """
    project = project or QgsProject.instance()
    points = []
    for table in (US_POINTS,) + ((USM_POINTS,) if walls else ()):
        if selected is not None and not selected.get(table):
            continue
        layer = points_layer(conn_str, table)
        if layer is None:
            raise RuntimeError(table)          # an empty list would be a lie
        crs = crs_of_points(layer, project)
        to_dem = QgsCoordinateTransform(crs, _dem_crs(dem, crs), project)
        request = QgsFeatureRequest()
        if selected is None:
            request.setFilterExpression(
                QgsExpression.createFieldEqualityExpression('sito_q', str(site)))
        for feature in layer.getFeatures(request):
            gid = int(feature['gid'])
            if not _empty(feature['quota_q']):
                continue
            if selected is not None and gid not in selected[table]:
                continue
            area, number = str(feature['area_q']), str(feature['us_q'])
            if unit is not None:
                if (area, number) != (str(unit[0]), str(unit[1])):
                    continue
                kind = feature['unita_tipo_q']
                if not _empty(kind) and is_usm_type(str(kind).strip()) != is_usm_type(unit[2]):
                    continue
            geometry = feature.geometry()
            if geometry.isEmpty():
                continue
            try:
                where = to_dem.transform(geometry.centroid().asPoint())
                value = _value_at(dem, where)
            except Exception:                                 # noqa: BLE001
                value = None                  # outside the domain of the CRS
            points.append(Point(table, gid, area, number, value))
    return sorted(points, key=lambda p: (p.table, p.area, p.unit.zfill(8), p.gid))


def write_elevations(engine, points, dem_name, measure):
    """Write the values found; returns how many points were filled.

    All or nothing. The measure and the name of the survey are written only
    where they are empty, and a point that got its elevation meanwhile, from
    someone else, is left alone.
    """
    written = 0
    with engine.begin() as connection:
        for point in points:
            if point.value is None:
                continue
            assert point.table in (US_POINTS, USM_POINTS)
            written += connection.execute(text(
                "UPDATE %s SET quota_q = :value, "
                "unita_misu_q = CASE WHEN coalesce(unita_misu_q, '') = '' "
                "THEN :measure ELSE unita_misu_q END, "
                "rilievo_originale = CASE WHEN coalesce(rilievo_originale, '') = '' "
                "THEN :dem ELSE rilievo_originale END "
                "WHERE gid = :gid AND (quota_q IS NULL OR CAST(quota_q AS TEXT) = '')"
                % point.table),
                {'value': point.value, 'measure': measure, 'dem': dem_name,
                 'gid': point.gid}).rowcount
    for layer in loaded_points(views=True):
        layer.triggerRepaint()       # reloadData() would lose the selection on PostgreSQL
    return written


def measures_in_use(engine, site):
    """The units of measure already written on the points of the site."""
    with engine.connect() as connection:
        rows = connection.execute(text(
            "SELECT DISTINCT unita_misu_q FROM %s WHERE sito_q = :site "
            "AND coalesce(unita_misu_q, '') <> ''" % US_POINTS), {'site': site})
        return sorted(row[0] for row in rows)


# ------------------------------------------------------------ the new points

def elevation_expression(dem, points_crs):
    """What QGIS computes for a new point; None if it cannot be written."""
    geometry = '$geometry'
    dem_crs = _dem_crs(dem, points_crs)
    if dem_crs != points_crs:
        if not (dem_crs.authid() and points_crs.authid()):
            return None
        geometry = 'transform($geometry, %s, %s)' % (
            QgsExpression.quotedString(points_crs.authid()),
            QgsExpression.quotedString(dem_crs.authid()))
    return 'round(raster_value(%s, 1, %s), 2)' % (
        QgsExpression.quotedString(dem.id()), geometry)


def stop_new_points(layer):
    """Take away the defaults this module gave, and nothing else."""
    for name in filter(None, str(layer.customProperty(MARK, '') or '').split('|')[1:]):
        index = layer.fields().indexOf(name)
        if index >= 0:
            layer.setDefaultValueDefinition(index, QgsDefaultValue())
    layer.removeCustomProperty(MARK)


def fill_new_points(layers, dem, measure):
    """New points of *layers* take elevation, measure and survey name by
    themselves. A default the user had set on a field is respected. Returns
    the layers that are ready."""
    ready = []
    for layer in layers:
        stop_new_points(layer)
        expression = elevation_expression(dem, crs_of_points(layer))
        if expression is None:
            continue
        given = []
        for name, value in (('quota_q', expression),
                            ('unita_misu_q', QgsExpression.quotedString(measure)),
                            ('rilievo_originale', QgsExpression.quotedString(dem.name()))):
            index = layer.fields().indexOf(name)
            if index >= 0 and not layer.defaultValueDefinition(index).isValid():
                layer.setDefaultValueDefinition(index, QgsDefaultValue(value, False))
                given.append(name)
        layer.setCustomProperty(MARK, '|'.join([dem.id()] + given))
        if 'quota_q' in given:
            ready.append(layer)
    return ready


def dem_in_use(layers):
    """The id of the DEM feeding the new points of *layers*, or ''."""
    for layer in layers:
        mark = str(layer.customProperty(MARK, '') or '')
        if mark:
            return mark.split('|')[0]
    return ''
