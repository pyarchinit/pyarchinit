"""Scheda età di morte: pulsanti MASCHI di Kimmerle 2008 e citazioni delle suture."""
import ast
import os
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tabs', 'Deteta.py')


class _Line:
    def __init__(self):
        self.text = None

    def setText(self, t):
        self.text = t


def _klass():
    src = open(SRC, encoding='utf-8').read()
    tree = ast.parse(src)
    cls = next(n for n in tree.body
               if isinstance(n, ast.ClassDef) and n.name == 'pyarchinit_Deteta')
    keep = [st for st in cls.body
            if (isinstance(st, ast.Assign) and st.targets[0].id.startswith('DIZ_VALORI_SINFISI_2'))
            or (isinstance(st, ast.FunctionDef) and st.name.startswith('on_pushButton_')
                and st.name[len('on_pushButton_'):][:2] in ('m_', 'f_'))]
    mod = ast.Module(body=[ast.ClassDef(name='D', bases=[], keywords=[], body=keep,
                                        decorator_list=[])], type_ignores=[])
    ns = {}
    exec(compile(ast.fix_missing_locations(mod), SRC, 'exec'), ns)
    return ns['D']


def test_male_kimmerle_buttons_fill_and_save():
    D = _klass()
    for n in range(1, 8):
        handler = getattr(D, 'on_pushButton_m_%d_pressed' % n, None)
        assert handler is not None, "manca il gestore del pulsante MASCHI %d" % n
        d = D()
        d.lineEdit_sinf_min_2, d.lineEdit_sinf_max_2 = _Line(), _Line()
        d.saved = 0
        d.on_pushButton_save_pressed = lambda d=d: setattr(d, 'saved', d.saved + 1)
        handler(d)
        lo, hi = D.DIZ_VALORI_SINFISI_2_MASCHIO_Kimmerle[n]
        assert (d.lineEdit_sinf_min_2.text, d.lineEdit_sinf_max_2.text) == (str(lo), str(hi))
        assert d.saved == 1


def _tab_texts():
    root = ET.parse(os.path.join(ROOT, 'gui', 'ui', 'Deteta.ui')).getroot()
    out = {}
    for page in root.iter('widget'):
        title = page.find("attribute[@name='title']/string")
        if title is None:
            continue
        out[title.text] = [s.text or '' for s in page.iter('string')]
    return out


def test_suture_citations_on_the_right_tab():
    tabs = _tab_texts()
    endo = ' '.join(tabs['Suture endocraniche'])
    ecto = ' '.join(tabs['Suture ectocraniche'])
    # endocraniche (16 segmenti, 0–4, media) = Acsádi e Nemeskéri 1970
    assert 'Nemesk' in endo and 'Lovejoy' not in endo
    # ectocraniche (volta e antero-laterale, 0–3, somme) = Meindl e Lovejoy 1985
    assert 'Meindl' in ecto and 'Nemesk' not in ecto
