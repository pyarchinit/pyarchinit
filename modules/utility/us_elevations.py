# -*- coding: utf-8 -*-
"""Lowest and highest elevation of a unit, from the points on the GIS."""
from __future__ import annotations

from collections import namedtuple

from modules.utility.pyarchinit_i18n_stratigraphic import is_usm_type

Elevations = namedtuple('Elevations', 'count lowest highest units')


def gis_elevations(db_manager, site, area, unit, unit_type):
    """Elevation points of one unit.

    A wall has its points in the USM layer or in the common one; a point that
    declares a type belongs to the unit only if both are walls or neither is
    (US 5 and USM 5 of the same area are two different units).
    """
    wall = is_usm_type(str(unit_type or '').strip())
    values, units = [], set()
    for table in ('pyarchinit_quote',) + (('pyarchinit_quote_usm',) if wall else ()):
        rows = db_manager.execute_sql(
            "SELECT quota_q, unita_misu_q, unita_tipo_q FROM %s "
            "WHERE sito_q = :site AND CAST(area_q AS TEXT) = :area "
            "AND CAST(us_q AS TEXT) = :unit AND quota_q IS NOT NULL" % table,
            {'site': site, 'area': str(area), 'unit': str(unit)},
            raise_on_error=True)
        for value, measure, point_type in rows:
            point_type = str(point_type or '').strip()
            if point_type and is_usm_type(point_type) != wall:
                continue
            values.append(float(value))
            units.add(str(measure or '').strip())
    return Elevations(len(values), min(values, default=None),
                      max(values, default=None), sorted(units))
