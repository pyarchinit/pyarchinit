"""I messaggi a finestra della gestione cantiere in 11 lingue (5.31.0).

Prima ogni scheda aveva rami it / de / «else inglese» e la Dashboard messaggi
solo in inglese. Ora c'è un catalogo (``site_management_messages``): qui si
controlla che sia completo, che ogni chiamata gli dia i valori che servono,
che nessun testo fisso resti nelle finestre e che il gruppo dei layer del
computo abbia un nome per lingua senza sdoppiarsi nei progetti vecchi.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from modules.utility.site_management_messages import MESSAGES, sm_text  # noqa: E402

LANGS = {'it', 'en', 'de', 'es', 'fr', 'ar', 'ca', 'ro', 'pt', 'el', 'pl'}
FORMS = ('Presenze', 'Personale', 'Budget', 'Attrezzature', 'Cantiere')
#: testi uguali in ogni lingua
NEUTRAL = {'OK', 'pyArchInit', '3D', '', ' (*)', 'PDF (*.pdf);;', 'PDF (*.pdf)', 'CSV (*.csv)',
           'CSV (*.csv);;Excel (*.xlsx)', '\n- '}


def _slots(text):
    return set(re.findall(r'\{(\w+)\}', text))


def _tree(form):
    return ast.parse((ROOT / 'tabs' / f'{form}.py').read_text(encoding='utf-8'))


def test_undici_lingue_stesse_voci_stessi_segnaposto():
    assert set(MESSAGES) == LANGS
    en = MESSAGES['en']
    for lang, table in MESSAGES.items():
        assert set(table) == set(en), lang
        for key, text in table.items():
            assert text.strip(), (lang, key)
            assert _slots(text) == _slots(en[key]), (lang, key)


def test_le_frasi_sono_tradotte_davvero():
    en = MESSAGES['en']
    frasi = [k for k in en if len(en[k].split()) >= 4]
    assert len(frasi) > 35
    for lang in LANGS - {'en'}:
        uguali = [k for k in frasi if MESSAGES[lang][k] == en[k]]
        assert not uguali, (lang, uguali)


def test_ogni_chiamata_usa_una_voce_che_c_e_con_i_suoi_valori():
    usate = set()
    for form in FORMS:
        for n in ast.walk(_tree(form)):
            if isinstance(n, ast.Call) and getattr(n.func, 'id', None) == 'sm_text':
                key = n.args[1].value
                assert key in MESSAGES['en'], (form, n.lineno, key)
                assert {k.arg for k in n.keywords} == _slots(MESSAGES['en'][key]), (form, n.lineno, key)
                usate.add(key)
    assert usate == set(MESSAGES['en']), 'voci mai usate: %s' % (set(MESSAGES['en']) - usate)


@pytest.mark.parametrize('form', FORMS)
def test_nessun_testo_fisso_nelle_finestre(form):
    fissi = []
    for n in ast.walk(_tree(form)):
        if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)):
            continue
        owner, name = getattr(n.func.value, 'id', None), n.func.attr
        if owner == 'QMessageBox' and name in ('warning', 'information', 'critical', 'question'):
            args = n.args[1:3]
        elif name == 'getSaveFileName':
            args = [n.args[1], n.args[3]]
        elif name == '_notify_info':
            args = n.args[:2]
        else:
            continue
        for a in args:
            # i dizionari per lingua (le mesh 2DM) li controlla test_site_management_i18n
            if any(isinstance(x, ast.Dict) for x in ast.walk(a)):
                continue
            chiavi = {id(y) for x in ast.walk(a) if isinstance(x, ast.Call)
                      and getattr(x.func, 'id', None) == 'sm_text' for y in ast.walk(x)}
            for x in ast.walk(a):
                if (isinstance(x, ast.Constant) and isinstance(x.value, str)
                        and id(x) not in chiavi and x.value not in NEUTRAL and x.value != ' | '):
                    fissi.append((n.lineno, x.value))
    assert not fissi, fissi


@pytest.mark.parametrize('form', FORMS)
def test_nessun_ramo_per_lingua(form):
    src = (ROOT / 'tabs' / f'{form}.py').read_text(encoding='utf-8')
    assert not re.findall(r"self\.L == ['\"]", src)


def test_lingua_sconosciuta_in_inglese_e_valori_con_le_graffe():
    assert sm_text('sv', 'deleted') == MESSAGES['en']['deleted']
    assert sm_text('pl_PL', 'deleted') == MESSAGES['pl']['deleted']
    assert sm_text(None, 'deleted') == MESSAGES['en']['deleted']
    # un errore SQL con le graffe non deve far cadere il messaggio
    assert "{'a': 1}" in sm_text('it', 'delete_error', err="{'a': 1}")


def _metodo(form, nome, ns):
    """Il metodo vero della scheda, eseguibile da solo."""
    for n in ast.walk(_tree(form)):
        if isinstance(n, ast.FunctionDef) and n.name == nome:
            exec(compile(ast.Module(body=[n], type_ignores=[]), form, 'exec'), ns)
            return ns[nome]
    raise AssertionError((form, nome))


class _Box:
    class StandardButton:
        Ok, Cancel = 1, 2

    def __init__(self, risposta):
        self.risposta, self.visti = risposta, []

    def _mostra(self, _parent, titolo, testo, bottoni=None):
        self.visti.append((titolo, testo))
        return self.risposta if bottoni == 3 else 1

    warning = information = _mostra


class _Scheda:
    """Quello che «Elimina» tocca: un record solo, niente Qt né database."""
    ID_TABLE, TABLE_NAME, REC_CORR = 'id', 't', 0
    STATUS_ITEMS, SORTED_ITEMS = {'b': ''}, {'n': ''}

    def __init__(self, lang, errore=None):
        self.L, self.DATA_LIST, self.eliminati = lang, [type('R', (), {'id': 7})()], []
        self.DB_MANAGER = type('D', (), {})()

        def delete_one_record(_t, _c, i):
            if errore:
                raise RuntimeError(errore)
            self.eliminati.append(i)
        self.DB_MANAGER.delete_one_record = delete_one_record
        self.label_status = self.label_sort = type('Lb', (), {'setText': lambda s, t: None})()

    def charge_records(self):
        self.DATA_LIST = []

    def empty_fields(self):
        pass

    charge_list = fill_fields = set_sito = empty_fields

    def set_rec_counter(self, *_a):
        pass


@pytest.mark.parametrize('form', ('Presenze', 'Personale', 'Budget', 'Attrezzature'))
@pytest.mark.parametrize('lang', sorted(LANGS))
def test_elimina_chiede_nella_lingua_e_annulla_non_tocca_nulla(form, lang):
    M = MESSAGES[lang]
    box = _Box(_Box.StandardButton.Cancel)
    s = _Scheda(lang)
    _metodo(form, 'on_pushButton_delete_pressed', {'QMessageBox': box, 'sm_text': sm_text})(s)
    assert box.visti[0] == (M['t_warning'], M['delete_confirm'])
    assert s.eliminati == [] and len(s.DATA_LIST) == 1

    box = _Box(_Box.StandardButton.Ok)
    _metodo(form, 'on_pushButton_delete_pressed', {'QMessageBox': box, 'sm_text': sm_text})(s)
    assert s.eliminati == [7] and s.DATA_LIST == []

    # un errore del database si legge nel messaggio
    box = _Box(_Box.StandardButton.Ok)
    s = _Scheda(lang, errore='bloccato {x}')
    _metodo(form, 'on_pushButton_delete_pressed', {'QMessageBox': box, 'sm_text': sm_text})(s)
    assert any(t == M['t_error'] and 'bloccato {x}' in m for t, m in box.visti)


def test_la_connessione_fallita_si_vede():
    # il messaggio si componeva in tre lingue e non si mostrava mai
    for form in FORMS[:4]:
        for n in ast.walk(_tree(form)):
            if isinstance(n, ast.FunctionDef) and n.name == 'on_pushButton_connect_pressed':
                fuori = [h for x in ast.walk(n) if isinstance(x, ast.Try) for h in x.handlers]
                assert any("'conn_failed'" in ast.unparse(h) and 'QMessageBox.warning' in ast.unparse(h)
                           for h in fuori), form
                break
        else:
            raise AssertionError(form)


# ── il gruppo dei layer del computo metrico ───────────────────────────────

def test_il_gruppo_dem_ha_un_nome_per_lingua_e_non_si_sdoppia():
    pytest.importorskip('qgis.core')
    try:
        from qgis.core import QgsLayerTree
        from modules.utility import pyarchinit_dem_visualizer as dv
        root = QgsLayerTree()
    except Exception as e:  # noqa: BLE001
        pytest.skip(f'QGIS vero non disponibile: {e}')
    assert set(dv.GROUP_NAMES) == LANGS and len(set(dv.GROUP_NAMES.values())) == 11
    assert dv.group_name_for('pl') == 'Panel wykopalisk - Obmiar'
    assert dv.group_name_for('sv') == dv.GROUP_NAMES['en']
    assert dv.find_computo_group(root, dv.group_name_for('pl')) is None
    # un progetto salvato fino alla 5.30.0 fuori dall'italiano
    vecchio = root.addGroup('Site Dashboard - Computi')
    assert dv.find_computo_group(root, dv.group_name_for('pl')).name() == vecchio.name()
    # il gruppo della lingua, se c'è, vince
    root.addGroup(dv.group_name_for('pl'))
    assert dv.find_computo_group(root, dv.group_name_for('pl')).name() == 'Panel wykopalisk - Obmiar'
    # un nome chiesto da altri non pesca quelli del computo
    assert dv.find_computo_group(root, 'Altro gruppo') is None
