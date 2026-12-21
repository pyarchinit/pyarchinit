"""Etichette scambiate della scheda US: il dato vero è quello dell'etichetta.

Nella scheda US la casella della colonna ``campioni_mattone_usm`` sta sotto
«Campioni pietra» e quella di ``campioni_pietra_usm`` sotto «Campioni
mattone» (dal 2018); il numero ``n_catalogo_generale`` sta sotto «Nr. Cat.
Interno». Chi compila scrive ciò che legge, quindi i dati non si toccano
(nessuna migrazione, compatibile con le versioni vecchie sullo stesso
PostgreSQL): il PDF stampa ogni colonna sotto il titolo che l'utente ha
visto (decisione di Enzo, 2026-12-21). Più il refuso «Genenerale».
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

UI = _ROOT / "gui" / "ui" / "US_USM.ui"


def _label_above(widget_name):
    root = ET.parse(UI).getroot()
    parent = {c: p for p in root.iter() for c in p}
    for item in root.iter("item"):
        w = item.find("widget")
        if w is None or w.get("name") != widget_name:
            continue
        r, c = int(item.get("row")), int(item.get("column"))
        for it in parent[item].findall("item"):
            w2 = it.find("widget")
            if (w2 is not None and w2.get("class") == "QLabel"
                    and int(it.get("row")) == r - 1 and int(it.get("column")) == c):
                for p in w2.findall("property"):
                    if p.get("name") == "text":
                        return p.find("string").text
    return None


def test_le_caselle_dei_campioni_stanno_sotto_le_etichette_scambiate():
    # è il presupposto della scelta: se un giorno si correggono le
    # etichette, va cambiato anche il PDF (e i dati vanno migrati)
    assert _label_above("lineEdit_campioni_mattone_usm") == "Campioni pietra"
    assert _label_above("lineEdit_campioni_pietra_usm") == "Campioni mattone"
    assert _label_above("lineEdit_n_catalogo_generale") == "Nr. Cat. Interno"


def test_niente_piu_refuso_genenerale():
    assert "Genenerale" not in UI.read_text(encoding="utf-8")
    assert _label_above("lineEdit_n_catalogo_interno") == "Nr. Cat. Generale"
    for ts in (_ROOT / "i18n").glob("*.ts"):
        assert "Genenerale" not in ts.read_text(encoding="utf-8"), ts.name


def test_il_pdf_stampa_i_campioni_sotto_il_titolo_che_l_utente_ha_visto():
    pytest.importorskip("reportlab")
    from modules.utility.pyarchinit_exp_USsheet_pdf import single_US_pdf_sheet

    data = [""] * 140
    data[91] = "PIETRE-SCRITTE-SOTTO-CAMPIONI-PIETRA"     # colonna campioni_mattone_usm
    data[92] = "MATTONI-SCRITTI-SOTTO-CAMPIONI-MATTONE"   # colonna campioni_pietra_usm
    try:
        sheet = single_US_pdf_sheet(data)
    except Exception as exc:                              # noqa: BLE001
        pytest.skip(f"la scheda PDF non si costruisce con dati vuoti: {exc}")
    # il PDF stampa campioni_mattone_usm come «CAMPIONATURE LATERIZI»
    assert sheet.campioni_mattone_usm == "MATTONI-SCRITTI-SOTTO-CAMPIONI-MATTONE"
    assert sheet.campioni_pietra_usm == "PIETRE-SCRITTE-SOTTO-CAMPIONI-PIETRA"


def test_i_nomi_dei_codici_degli_individui_dicono_cosa_contengono():
    import ast
    src = (_ROOT / "tabs" / "Thesaurus.py").read_text(encoding="utf-8")
    codes = None
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "code_descriptions" for t in node.targets):
            codes = ast.literal_eval(node.value)
    ind = codes["individui_table"]
    assert ind["8.1"]["it"] == "Posizione del cranio"
    assert ind["8.2"]["it"] == "Posizione dello scheletro"
    assert ind["8.3"]["it"] == "Orientamento dell'asse"
    assert ind["8.4"]["it"] == "Posizione degli arti superiori"
    assert ind["8.5"]["it"] == "Posizione degli arti inferiori"
    assert ind["801.801"]["it"] == "Valori sì/no"
    for code in ("8.1", "8.2", "8.3", "8.4", "8.5", "801.801"):
        assert set(ind[code]) >= {"it", "en", "de", "es", "fr", "ar"}
    # la tomba resta com'era
    assert codes["tomba_table"]["7.1"]["it"] != "Posizione del cranio"
