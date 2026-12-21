"""«Registra Oggi» usa i valori del thesaurus 14.3, non «Ordinaria»/«Morning».

La logica sta in ``pyarchinit_Presenze.quick_day_value`` e nelle costanti della
classe; si estraggono dal sorgente per non costruire la finestra Qt.
"""
import ast
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tabs', 'Presenze.py')
SEED = re.compile(r"\(\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',"
                  r"\s*'(14\.3)',\s*'([^']*)'\s*\)")
LANG = {'IT': 'it', 'en_US': 'en', 'de_DE': 'de', 'es_ES': 'es', 'fr_FR': 'fr',
        'ar_AR': 'ar', 'ca_ES': 'ca', 'ro_RO': 'ro', 'pt_PT': 'pt', 'el_GR': 'el',
        'pl_PL': 'pl'}


def _klass():
    src = open(SRC, encoding='utf-8').read()
    tree = ast.parse(src)
    cls = next(n for n in tree.body
               if isinstance(n, ast.ClassDef) and n.name == 'pyarchinit_Presenze')
    keep = [st for st in cls.body
            if (isinstance(st, ast.Assign) and st.targets[0].id in
                ('QUICK_DAY_SIGLE', 'QUICK_DAY_DEFAULTS', 'TURNO_MATTINA'))
            or (isinstance(st, ast.FunctionDef) and st.name == 'quick_day_value')]
    assert len(keep) == 4, "costanti o quick_day_value mancanti"
    mod = ast.Module(body=[ast.ClassDef(name='P', bases=[], keywords=[], body=keep,
                                        decorator_list=[])], type_ignores=[])
    ns = {}
    exec(compile(ast.fix_missing_locations(mod), SRC, 'exec'), ns)
    return ns['P'], src


def _seed():
    # le voci 14.x stanno nella fonte comune degli updater (dal 5.28.0)
    src = open(os.path.join(ROOT, 'modules', 'db', 'site_management_thesaurus.py'),
               encoding='utf-8').read()
    by_lang = {}
    for r in SEED.findall(src):
        by_lang.setdefault(r[5], {})[r[1]] = r[2]
    return by_lang


def test_registra_oggi_uses_thesaurus_value_in_every_language():
    P, _ = _klass()
    for th_lang, thes in _seed().items():
        lang = LANG[th_lang]
        valori = set(thes.values())
        for tipo in ('regular', 'holiday', 'sick', 'dayoff'):
            v = P.quick_day_value(tipo, lang, thes)
            assert v in valori, (th_lang, tipo, v)
            # senza thesaurus: il valore predefinito della stessa lingua
            assert P.quick_day_value(tipo, lang, None) in valori, (th_lang, tipo)
    assert P.quick_day_value('regular', 'it', _seed()['IT']) == 'Lavorativa'


def test_registra_oggi_working_value_counts_as_present():
    """Il valore scritto da «Registra Oggi» è contato da Gestione cantiere."""
    P, _ = _klass()
    cant = ast.parse(open(os.path.join(ROOT, 'tabs', 'Cantiere.py'), encoding='utf-8').read())
    working = next(ast.literal_eval(n.value) for n in ast.walk(cant)
                   if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') ==
                   'WORKING_DAY_TERMS')
    for lang in LANG.values():
        assert P.quick_day_value('regular', lang, None).lower() in working, lang


def test_turno_not_hardcoded_english():
    P, src = _klass()
    assert 'setEditText("Morning")' not in src
    assert P.TURNO_MATTINA['it'] == 'Mattina'
    assert set(P.TURNO_MATTINA) >= set(LANG.values())
