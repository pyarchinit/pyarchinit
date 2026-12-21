"""US/USM styles: existing QML as template, cont_per, drawing order (2026-09-11).

- "Carica stile esistente" only looked for styles saved in the database and,
  finding none, fell back to the categorisation window: now an existing
  style (database, pyArchInit QML or any .qml file) is the template of the
  categories built on the chosen field, keeping its colours for the values
  it already has.
- cont_per (period/phase) is a fourth categorisation field.
- The drawing order was never applied (setOrderBy was called on the layer,
  where it does not exist, and the error was swallowed): now it is set on
  the renderer, like the Time Manager — undated first, then periods by
  chronology, then order_layer, then stratigraph_index_us.

Needs the QGIS python (qgis.core); skipped elsewhere.
"""
from __future__ import annotations

import os
import sqlite3
import sys
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("qgis.core")

from qgis.core import (QgsApplication, QgsCategorizedSymbolRenderer, QgsFeature,  # noqa: E402
                       QgsFeatureRequest, QgsFillSymbol, QgsGeometry, QgsRendererCategory,
                       QgsSingleSymbolRenderer, QgsVectorLayer)

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if (_ROOT / "ext_libs").is_dir() and str(_ROOT / "ext_libs") not in sys.path:
    sys.path.append(str(_ROOT / "ext_libs"))          # sqlalchemy, if QGIS has none

from modules.utility import create_style as cs  # noqa: E402

FIELDS = ("field=sito:string&field=us_s:string&field=d_stratigrafica:string&field=tipo_us_s:string"
          "&field=d_interpretativa:string&field=stratigraph_index_us:integer&field=order_layer:integer"
          "&field=periodo_iniziale:string&field=fase_iniziale:string&field=cont_per:string")
# us_s, d_stratigrafica, tipo_us_s, stratigraph_index_us, order_layer, periodo, fase, cont_per
FEATURES = [
    ("A", "Strato", "positiva", 1, 5, "1", "2", "2"),     # 1600: most recent
    ("B", "Taglio", "negativa", 1, 1, "2", "1", "3"),     # 1550, order 1
    ("C", "Strato", "positiva", 1, 3, "2", "1", "3"),     # 1550, order 3
    ("D", "Crollo", "positiva", 1, 0, None, None, None),  # undated
]


@pytest.fixture(scope="module")
def qgs():
    app = QgsApplication.instance()
    if app is None:
        QgsApplication.setPrefixPath(os.environ.get("QGIS_PREFIX_PATH", "/Applications/QGIS.app/Contents/MacOS"), True)
        app = QgsApplication([], False)
        app.initQgis()
    return app


class _Conn:
    def __init__(self, path):
        self.path = path

    def conn_str(self):
        return "sqlite:///" + self.path


def _db(tmp_path):
    path = str(tmp_path / "scavo.sqlite")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE us_table (sito TEXT, d_stratigrafica TEXT, unita_tipo TEXT, "
                "order_layer INTEGER, d_interpretativa TEXT)")
    con.execute("CREATE TABLE periodizzazione_table (sito TEXT, periodo INTEGER, fase REAL, cron_iniziale INTEGER, "
                "cron_finale INTEGER, cont_per INTEGER, datazione_estesa TEXT)")
    con.executemany("INSERT INTO periodizzazione_table VALUES (?, ?, ?, ?, ?, ?, ?)",
                    [("S", 1, 1, 1800, 2022, 1, "Eta contemporanea"), ("S", 1, 2, 1600, 1799, 2, "Eta moderna"),
                     ("S", 2, 1, 1550, 1599, 3, "Tardo XVI secolo")])
    con.commit()
    con.close()
    return path


def _layer():
    layer = QgsVectorLayer("Polygon?crs=EPSG:32633&" + FIELDS, "us", "memory")
    features = []
    for i, (us, ds, tipo, idx, order, per, fase, cp) in enumerate(FEATURES):
        f = QgsFeature(layer.fields())
        f.setAttributes(["S", us, ds, tipo, "", idx, order, per, fase, cp])
        x = 10 * i
        f.setGeometry(QgsGeometry.fromWkt(f"POLYGON(({x} 0, {x + 5} 0, {x + 5} 5, {x} 5, {x} 0))"))
        features.append(f)
    layer.dataProvider().addFeatures(features)
    layer.updateExtents()
    return layer


def _styler(tmp_path, monkeypatch, choice, field, template=None):
    styler = cs.USViewStyler(_Conn(_db(tmp_path)), sito="S")
    asked = {"style": 0, "field": 0}

    def preference():
        asked["style"] += 1
        return choice

    def categorization(layer=None):
        asked["field"] += 1
        return field

    monkeypatch.setattr(styler, "ask_user_style_preference", preference)
    monkeypatch.setattr(styler, "ask_user_categorization_field", categorization)
    monkeypatch.setattr(styler, "choose_existing_style", lambda layer: template)
    return styler, asked


def _drawn(layer):
    renderer = layer.renderer()
    assert renderer.orderByEnabled()
    return [f["us_s"] for f in layer.getFeatures(QgsFeatureRequest().setOrderBy(renderer.orderBy()))]


def test_drawing_order_is_period_chronology_then_order_layer(qgs, tmp_path, monkeypatch):
    layer = _layer()
    styler, _ = _styler(tmp_path, monkeypatch, "temp", "d_stratigrafica")
    styler.apply_style_to_layer(layer)
    assert _drawn(layer) == ["D", "B", "C", "A"]   # undated underneath ... 1600 on top


def test_outline_only_is_ordered_too(qgs, tmp_path, monkeypatch):
    layer = _layer()
    styler, _ = _styler(tmp_path, monkeypatch, "null_fill", None)
    styler.apply_style_to_layer(layer)
    assert isinstance(layer.renderer(), QgsSingleSymbolRenderer)
    assert _drawn(layer) == ["D", "B", "C", "A"]


def test_an_existing_qml_is_the_template_of_the_chosen_field(qgs, tmp_path, monkeypatch):
    template = _layer()
    red = QgsFillSymbol.createSimple({"color": "255,0,0,255", "outline_width": "1.2"})
    renderer = QgsCategorizedSymbolRenderer("tipo_us_s", [QgsRendererCategory("positiva", red, "positiva")])
    renderer.setSourceSymbol(QgsFillSymbol.createSimple({"color": "90,90,90,255", "outline_width": "1.2"}))
    template.setRenderer(renderer)
    qml = str(tmp_path / "template.qml")
    template.saveNamedStyle(qml)

    layer = _layer()
    styler, asked = _styler(tmp_path, monkeypatch, "load", "tipo_us_s", ("file", qml))
    styler.apply_style_to_layer(layer)

    rules = layer.renderer().rootRule().children()
    assert rules and all('"tipo_us_s"' in r.filterExpression() for r in rules)
    positive = next(r for r in rules if r.label() == "positiva")
    negative = next(r for r in rules if r.label() == "negativa")
    assert positive.symbol().color().name() == "#ff0000"                            # QML colour kept
    assert negative.symbol().symbolLayer(0).strokeWidth() == pytest.approx(1.2)     # QML symbol as template
    assert asked == {"style": 1, "field": 1}
    assert _drawn(layer) == ["D", "B", "C", "A"]


def test_cont_per_is_offered_and_labelled_with_the_periodization(qgs, tmp_path, monkeypatch):
    layer = _layer()
    styler = cs.USViewStyler(_Conn(_db(tmp_path)), sito="S")
    seen = {}

    def get_item(parent, title, prompt, items, current=0, editable=False):
        seen["items"] = list(items)
        return items[-1], True

    monkeypatch.setattr(cs.QInputDialog, "getItem", staticmethod(get_item))
    assert styler.ask_user_categorization_field(layer) == "cont_per"
    assert len(seen["items"]) == 4
    styler._apply_temp_style(layer, "cont_per")
    labels = {r.label() for r in layer.renderer().rootRule().children()}
    assert any("Tardo XVI secolo" in label for label in labels)


def test_the_choice_is_asked_once_for_the_per_period_layers(qgs, tmp_path, monkeypatch):
    styler, asked = _styler(tmp_path, monkeypatch, "temp", "d_stratigrafica")
    styler.apply_style_to_layer(_layer(), choice="temp")
    styler.apply_style_to_layer(_layer(), choice="temp")
    assert asked == {"style": 0, "field": 1}


def test_la_legenda_per_periodo_va_dal_piu_recente_al_piu_antico(qgs):
    """Enzo, 13 ottobre 2026: «l'ordine di visualizzazione dei poligoni
    deve seguire sempre dal più recente al più antico, in modo che quando
    spengo i checkbox visualizzo quello sottostante»: la legenda del
    tre-passi mette in cima il periodo più recente (cronologia della
    periodizzazione), e senza periodizzazione l'order_layer più alto."""
    from qgis.core import QgsFeature, QgsGeometry, QgsVectorLayer
    from modules.utility.create_style import USViewStyler
    campi = ("field=sito:string&field=us_s:string&field=stratigraph_index_us:integer&field=tipo_us_s:string"
             "&field=cont_per:string&field=order_layer:integer&field=d_stratigrafica:string")
    layer = QgsVectorLayer("Polygon?crs=EPSG:32633&" + campi, "US", "memory")
    prov = layer.dataProvider()
    for k, (us, codice, ordine, indice) in enumerate((("1", "1/1", 0, 1), ("2", "2/1", 9, 1), ("3", "3/1", 5, 1),
                                                       ("4", "1/1", 0, 2))):        # la 4: strato (indice 2), stesso order_layer della 1
        f = QgsFeature(layer.fields())
        f.setGeometry(QgsGeometry.fromWkt("POLYGON((%d 0, %d 0, %d 1, %d 1, %d 0))" % (k, k + 1, k + 1, k, k)))
        f.setAttributes(["Scavo", us, indice, "Strato", codice, ordine, "Strato"])
        prov.addFeature(f)
    styler = USViewStyler.__new__(USViewStyler)
    # (sito, periodo, fase, cron_iniziale, cont_per, datazione): il codice 3/1 è il più ANTICO (1200)
    styler.periodization = [("Scavo", "1", "1", 1500, "1/1", "XVI secolo"),
                            ("Scavo", "2", "1", 1400, "2/1", "XV secolo"),
                            ("Scavo", "3", "1", 1200, "3/1", "XIII secolo")]

    def voci():
        # solo testo: tenere le regole di un renderer già sostituito (QGIS le
        # distrugge) faceva fallire il test a tratti nella suite lunga
        renderer = layer.renderer()
        return [(r.label().split(" ")[0], 2 if '"stratigraph_index_us" = 2' in r.filterExpression() else 1)
                for r in renderer.rootRule().children()]

    styler._apply_temp_style(layer, "cont_per")
    etichette, indici = map(list, zip(*voci()))
    # in TOC come la matrice: cronologia dal più recente, poi order_layer; a parità, l'oggetto (1) sopra lo strato (2)
    assert etichette == ["1/1", "1/1", "2/1", "3/1"] and indici == [1, 2, 1, 1], (etichette, indici)
    # senza periodizzazione: order_layer decrescente (9 = più recente in cima), l'indice solo a parità
    styler.periodization = []
    styler._apply_temp_style(layer, "d_stratigrafica")
    assert len(voci()) == 2            # Strato: indice 1 e indice 2
    styler._apply_temp_style(layer, "cont_per")
    assert voci() == [("2/1", 1), ("3/1", 1), ("1/1", 1), ("1/1", 2)]


def test_la_categorizzazione_per_us(qgs):
    """Enzo, 13 ottobre 2026: «aggiungi anche la visualizzazione per US»:
    una categoria per numero di unità, etichettata «US n», nel tre-passi e
    nel registro della finestra degli stili."""
    from qgis.core import QgsFeature, QgsGeometry, QgsVectorLayer
    from modules.utility.create_style import FIELD_LABELS, USViewStyler
    from modules.utility.view_styles import view_by_name
    campi = ("field=sito:string&field=us_s:string&field=us:integer&field=stratigraph_index_us:integer"
             "&field=tipo_us_s:string&field=cont_per:string&field=order_layer:integer&field=d_stratigrafica:string")
    layer = QgsVectorLayer("Polygon?crs=EPSG:32633&" + campi, "US", "memory")
    prov = layer.dataProvider()
    for k, (us, ordine, tipo) in enumerate((("12", 0, "Strato"), ("7", 9, "Strato"), ("7", 9, "Negativa"),
                                            ("12", 0, "Taglio"))):
        f = QgsFeature(layer.fields())
        f.setGeometry(QgsGeometry.fromWkt("POLYGON((%d 0, %d 0, %d 1, %d 1, %d 0))" % (k, k + 1, k + 1, k, k)))
        f.setAttributes(["Scavo", us, int(us), 1, tipo, "1/1", ordine, "Strato"])
        prov.addFeature(f)
    styler = USViewStyler.__new__(USViewStyler)
    styler.periodization = []
    styler._apply_temp_style(layer, "us")
    # una voce per unità (e indice), qualunque sia tipo_us_s; 9 = più recente in cima
    assert [r.label() for r in layer.renderer().rootRule().children()] == ["US 7", "US 12"]
    assert FIELD_LABELS["us"]["it"] == "Numero di US" and FIELD_LABELS["us"]["en"]
    assert "us" in view_by_name("pyarchinit_us_view").category_fields
    assert "us" in view_by_name("pyarchinit_usm_view").category_fields
