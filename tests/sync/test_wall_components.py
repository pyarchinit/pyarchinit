"""The components of a wall (s3dgraphy dev256): columns of its record."""
import pytest

sgn = pytest.importorskip("s3dgraphy.components")

from s3dgraphy.graph import Graph                               # noqa: E402
from s3dgraphy.nodes.property_node import PropertyNode          # noqa: E402
from s3dgraphy.nodes.stratigraphic_node import StratigraphicUnit  # noqa: E402
from s3dgraphy.utils.utils import get_stratigraphic_node_class  # noqa: E402

from modules.s3dgraphy import components as C                   # noqa: E402
from modules.s3dgraphy.sync import em_native_import as EN       # noqa: E402
from modules.s3dgraphy.sync import graph_projector as GP        # noqa: E402
from modules.stratigraph import room_sync as RS                 # noqa: E402


def _walls():
    g = Graph("g")
    for uid, site in (("w1", "Qui"), ("w2", "Altrove")):
        wall = g.add_node(StratigraphicUnit(node_id=uid, name="1.USM" + uid))
        wall.attributes = {"sito": site, "unita_tipo": "USM", "us": uid, "node_uuid": uid}
        g.add_node(get_stratigraphic_node_class("serCOMP")(node_id=uid + "c", name="Laterizi"))
        g.add_edge(uid + "p", uid + "c", uid, "is_part_of")
        g.add_node(PropertyNode(node_id=uid + "c_color", name="color", value="Rosso",
                                property_type="color"))
        g.add_edge(uid + "h", uid + "c", uid + "c_color", "has_property")
    return g


def test_the_types_are_those_of_the_library():
    assert C.COMPONENT_TYPES == set(sgn.COMPONENT_TYPES)


def test_a_component_goes_where_its_wall_goes():
    g = _walls()
    GP.GraphProjector._prune_foreign_site_nodes(g, "Qui")
    assert {n.node_id for n in g.nodes if n.node_type != "geo_position"} == {"w1", "w1c", "w1c_color"}


def test_neither_the_component_nor_its_qualia_are_sheets():
    assert set(EN.row_nodes(_walls())) == {"w1", "w2"}


def test_what_a_component_says_belongs_to_the_record_of_the_wall():
    owners = RS.column_owners(_walls())
    assert owners["w1c_color"] == owners["w1c"] == "w1"


def test_the_plain_export_has_one_node_per_unit():
    g = _walls()
    GP._drop_column_property_nodes(g)
    assert {n.node_id for n in g.nodes if n.node_type != "geo_position"} == {"w1", "w2"}
