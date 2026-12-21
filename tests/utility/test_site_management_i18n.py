"""Gestione cantiere: nessun testo visibile resta in una lingua sola.

Le cinque schede (Cantiere, Presenze, Personale, Budget, Attrezzature) non
passano dal .ts: traducono da sé con dizionari per lingua. Qui si controlla,
leggendo .ui e sorgenti, che ogni testo del .ui venga riscritto dal codice e
che ogni dizionario per lingua abbia tutte le 11 lingue.
"""
import ast
import os
import re
import xml.etree.ElementTree as ET

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LANGS = {'it', 'en', 'de', 'es', 'fr', 'ar', 'ca', 'ro', 'pt', 'el', 'pl'}
FORMS = ('Cantiere', 'Presenze', 'Personale', 'Budget', 'Attrezzature')
CRUD = ('Presenze', 'Personale', 'Budget', 'Attrezzature')
# testi che non si traducono: segnaposto numerici, formati, fogli di stile
NEUTRAL = {'C', '0', '1', '0.00', 'yyyy-MM-dd', 'color: red;'}
SETTERS = r'set(Text|Title|ToolTip|WindowTitle|HorizontalHeaderLabels|PlaceholderText)'


def _src(rel):
    return open(os.path.join(ROOT, rel), encoding='utf-8').read()


def _ui_strings(form):
    tree = ET.parse(os.path.join(ROOT, 'gui', 'ui', form + '.ui'))
    root = tree.getroot()
    parents = {c: p for p in root.iter() for c in p}
    for w in root.iter('widget'):
        name = w.get('name')
        props = [p for p in w.findall('property') + w.findall('attribute')
                 if p.get('name') in ('text', 'title', 'toolTip', 'windowTitle',
                                      'placeholderText')]
        props += w.findall('column')
        for p in props:
            s = p.find('string') if p.tag != 'column' else p.find('property/string')
            if s is not None and s.text and s.text.strip() not in NEUTRAL:
                yield w, name, s.text.strip(), parents


def _rewritten(py, widget, name, parents, is_root):
    if is_root:
        return 'self.setWindowTitle(' in py
    if re.search(r'\b%s\b\.%s' % (re.escape(name), SETTERS), py):
        return True
    if re.search(r"\(\s*'%s'\s*," % re.escape(name), py):  # tabelle (nome, chiave)
        return True
    if re.search(r"getattr\(self,\s*'%s'" % re.escape(name), py):  # widget letto con getattr
        return True
    # pagina di un QTabWidget: il titolo lo mette setTabText del contenitore
    par = parents.get(widget)
    if par is not None and par.get('class') == 'QTabWidget':
        return '%s.setTabText' % par.get('name') in py
    return False


@pytest.mark.parametrize('form', FORMS)
def test_ui_strings_are_rewritten_by_the_form(form):
    py = _src(os.path.join('tabs', form + '.py'))
    root_name = ET.parse(os.path.join(ROOT, 'gui', 'ui', form + '.ui')).getroot().find('widget').get('name')
    left = sorted({(name, text) for w, name, text, parents in _ui_strings(form)
                   if not _rewritten(py, w, name, parents, name == root_name)})
    assert not left, "%s: testi del .ui mai tradotti: %s" % (form, left)


def _lang_dicts(rel):
    tree = ast.parse(_src(rel))
    for n in ast.walk(tree):
        if isinstance(n, ast.Dict) and n.keys and all(
                isinstance(k, ast.Constant) and isinstance(k.value, str) for k in n.keys):
            keys = {k.value for k in n.keys}
            if len(keys & LANGS) >= 2 and keys <= LANGS:
                yield n.lineno, keys


@pytest.mark.parametrize('rel', ['tabs/%s.py' % f for f in FORMS]
                         + ['tabs/DemPlotDialogs.py', 'tabs/Dem3dViewerDialog.py'])
def test_every_language_dict_has_eleven_languages(rel):
    short = [(line, sorted(LANGS - keys)) for line, keys in _lang_dicts(rel) if keys != LANGS]
    assert not short, "%s: dizionari senza tutte le lingue: %s" % (rel, short)


def _module_dict(rel, name):
    for n in ast.parse(_src(rel)).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == name:
            return ast.literal_eval(n.value)
    raise AssertionError('%s non ha %s' % (rel, name))


def test_dbms_toolbar_same_in_the_four_forms():
    dicts = [_module_dict('tabs/%s.py' % f, '_DBMS_TOOLBAR_I18N') for f in CRUD]
    assert set(dicts[0]) == LANGS
    keys = set(dicts[0]['en'])
    assert all(set(v) == keys for v in dicts[0].values())
    assert all(d == dicts[0] for d in dicts[1:]), "le quattro copie devono restare uguali"
    for f in CRUD:
        assert 'self._retranslate_dbms_toolbar()' in _src('tabs/%s.py' % f), f


def test_dem_plot_dialogs_all_languages_and_no_fixed_english():
    d = _module_dict('tabs/DemPlotDialogs.py', '_I18N')
    assert set(d) == LANGS
    keys = set(d['en'])
    assert all(set(v) == keys for v in d.values())
    src = _src('tabs/DemPlotDialogs.py')
    for fixed in ("'Error'", 'f"Saved:', '3D render failed: {ex}', 'f"mean '):
        assert fixed not in src.split('_I18N = {')[0] + src.split('def _t(lang, key)')[1], fixed


def test_label_fixes_in_place():
    assert "self.checkBox_attivo.setText(t['attivo'])" in _src('tabs/Personale.py')
    budget = _src('tabs/Budget.py')
    assert "self.label_filter_anno.setText(" in budget
    assert "self.groupBox_card_planned.setTitle(" in budget
    att = _src('tabs/Attrezzature.py')
    assert set(_klass_attr('tabs/Attrezzature.py', 'pyarchinit_Attrezzature',
                           'MAINTENANCE_ALERT')) == LANGS
    assert 'needs maintenance!\\nScheduled date' not in att.split('MAINTENANCE_ALERT = {')[0]


def _klass_attr(rel, cls_name, attr):
    tree = ast.parse(_src(rel))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls_name)
    for st in cls.body:
        if isinstance(st, ast.Assign) and getattr(st.targets[0], 'id', '') == attr:
            return ast.literal_eval(st.value)
    raise AssertionError('%s.%s mancante' % (cls_name, attr))


def test_cantiere_computo_labels_cover_the_ui():
    labels = _klass_attr('tabs/Cantiere.py', 'pyarchinit_Cantiere', 'COMPUTO_LABELS')
    assert set(labels) == LANGS
    for lang, c in labels.items():
        assert len(c['history']) == 5, lang
    tips = _klass_attr('tabs/Cantiere.py', 'pyarchinit_Cantiere', 'VIZ_TOOLTIPS')
    assert set(tips) == LANGS and all(len(v) == 4 for v in tips.values())
