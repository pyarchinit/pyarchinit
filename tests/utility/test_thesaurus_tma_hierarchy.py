"""Scheda Thesaurus, gerarchia TMA (Località 10.3 → Area 10.7 → Settore 10.15).

- il nome salvato è ``tma_materiali_archeologici`` (o il vecchio nome
  visualizzato): il confronto col solo 'TMA materiali archeologici' faceva sì
  che Località/Area parent non si ripristinassero sfogliando e che modificare
  un record non ne aggiornasse la gerarchia;
- livelli uguali in inserimento e modifica: Località 1, Area 2, Settore 3
  (quelli degli script di import); nessun lettore filtra per livello;
- passando a un record di un'altra tabella il codice non va perso.

La finestra Qt non si costruisce: si eseguono i metodi veri del file su un
oggetto finto, con tendine finte.
"""
import ast
import os
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tabs', 'Thesaurus.py')

MODULE_NAMES = {'TMA_TABLE', 'TMA_HIERARCHY_LEVELS', 'is_tma_table', 'tma_parent_sigla'}
METHODS = {'fill_fields', '_clear_parent_selections', '_select_parent',
           '_restore_parent_selections', '_tma_parent_from_combo',
           'set_LIST_REC_TEMP', 'insert_new_rec'}


class _Log:
    @staticmethod
    def logMessage(*a, **k):
        pass


class _Timer:
    @staticmethod
    def singleShot(_ms, fn):
        fn()


class _Box:
    StandardButton = SimpleNamespace(Ok=1)

    @staticmethod
    def warning(_parent, _title, text, *_a):
        raise AssertionError(text)


def _load():
    tree = ast.parse(open(SRC, encoding='utf-8').read())
    mod = [n for n in tree.body
           if (isinstance(n, ast.FunctionDef) and n.name in MODULE_NAMES)
           or (isinstance(n, ast.Assign) and any(getattr(t, 'id', None) in MODULE_NAMES for t in n.targets))]
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'pyarchinit_Thesaurus')
    meth = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in METHODS]
    found = {getattr(n, 'name', None) for n in meth}
    assert found == METHODS, f"metodi mancanti: {METHODS - found}"
    ns = {'QgsMessageLog': _Log, 'Qgis': SimpleNamespace(Info=0, Warning=1),
          'QTimer': _Timer, 'QMessageBox': _Box}
    exec(compile(ast.Module(body=mod, type_ignores=[]), SRC, 'exec'), ns)
    body = {}
    exec(compile(ast.Module(body=meth, type_ignores=[]), SRC, 'exec'), ns, body)
    return ns, body


class Combo:
    def __init__(self, items=(), editable=True):
        self.items = list(items)
        self.index = 0 if self.items else -1
        self.text = self.items[0] if self.items else ''
        self.on_change = None

    def count(self):
        return len(self.items)

    def itemText(self, i):
        return self.items[i]

    def setCurrentIndex(self, i):
        changed = i != self.index
        self.index = i
        self.text = self.items[i] if 0 <= i < len(self.items) else ''
        if changed and self.on_change:
            self.on_change()

    def currentText(self):
        return self.text

    def setEditText(self, t):
        changed = t != self.text
        self.text = t
        if changed and self.on_change:
            self.on_change()

    def isEditable(self):
        return True


def _rec(i, sigla, tip, parent=None, level=0, nome='tma_materiali_archeologici', lingua='IT'):
    return SimpleNamespace(id_thesaurus_sigle=i, nome_tabella=nome, sigla=sigla, sigla_estesa=sigla + ' est',
                           descrizione='', tipologia_sigla=tip, lingua=lingua, order_layer=0,
                           id_parent=None, parent_sigla=parent, hierarchy_level=level)


THES = [_rec(1, 'L1', '10.3', level=1), _rec(2, 'L2', '10.3', level=1),
        _rec(11, 'A1', '10.7', 'L1', 2), _rec(12, 'A2', '10.7', 'L2', 2),
        _rec(21, 'S1', '10.15', 'A1', 3)]


class _DB:
    def __init__(self):
        self.inserted = None

    def query_bool(self, d, _mapper):
        d = {k: str(v).strip("'") for k, v in d.items()}
        out = []
        for r in THES:
            if d.get('nome_tabella') and d['nome_tabella'].lower().replace(' ', '_') != r.nome_tabella:
                continue
            if all(str(getattr(r, k)) == v for k, v in d.items() if k != 'nome_tabella'):
                out.append(r)
        return out

    def max_num_id(self, *_a):
        return 100

    def insert_values_thesaurus(self, *args):
        return args

    def insert_data_session(self, data):
        self.inserted = data


def _form(ns, body, data_list, tipologia, nome='TMA materiali archeologici'):
    cls = type('F', (), {k: v for k, v in body.items()})
    f = cls()
    f.DB_MANAGER = _DB()
    f.MAPPER_TABLE_CLASS = 'PYARCHINIT_THESAURUS_SIGLE'
    f.ID_TABLE = 'id_thesaurus_sigle'
    f.DATA_LIST = data_list
    f.REC_CORR = 0
    f.get_table_name_from_display = lambda d: {'TMA materiali archeologici': 'tma_materiali_archeologici'}.get(d, d)
    f.get_display_name_from_table = lambda t: {'tma_materiali_archeologici': 'TMA materiali archeologici'}.get(t, t)
    f.comboBox_nome_tabella = Combo([nome])
    f.comboBox_tipologia_sigla = Combo([tipologia])
    f.comboBox_sigla = Combo(['X'])
    f.comboBox_sigla_estesa = Combo(['X est'])
    f.comboBox_lingua = Combo(['IT'])
    f.textEdit_descrizione_sigla = SimpleNamespace(toPlainText=lambda: '', setText=lambda t: None)
    f.comboBox_parent_localita = Combo(['', 'L1 - L1 est', 'L2 - L2 est'])
    f.comboBox_parent_area = Combo([''])

    def reload_areas():
        loc = ns['tma_parent_sigla'](f.comboBox_parent_localita.currentText())
        f.comboBox_parent_area.items = [''] + [f'{r.sigla} - {r.sigla_estesa}' for r in THES
                                               if r.tipologia_sigla == '10.7' and r.parent_sigla == loc]
        f.comboBox_parent_area.index, f.comboBox_parent_area.text = 0, ''
    f.on_parent_localita_changed = reload_areas
    f.comboBox_parent_localita.on_change = reload_areas
    f.synchronize_field_values = lambda *a: None
    return f


def test_table_name_both_spellings():
    ns, _ = _load()
    assert ns['is_tma_table']('tma_materiali_archeologici')
    assert ns['is_tma_table']('TMA materiali archeologici')
    assert not ns['is_tma_table']('tma_materiali_ripetibili')
    assert not ns['is_tma_table'](None)
    assert ns['TMA_HIERARCHY_LEVELS'] == {'10.3': 1, '10.7': 2, '10.15': 3}


def test_restore_area_parent_with_stored_table_name():
    ns, body = _load()
    rec = _rec(11, 'A1', '10.7', 'L1', 2)
    f = _form(ns, body, [rec], '10.7')
    f._restore_parent_selections(0)
    assert f.comboBox_parent_localita.currentText() == 'L1 - L1 est'


def test_restore_settore_parents_without_relying_on_level():
    ns, body = _load()
    rec = _rec(21, 'S1', '10.15', 'A1', None)  # livello vuoto, come da import
    f = _form(ns, body, [rec], '10.15')
    f._restore_parent_selections(0)
    assert f.comboBox_parent_localita.currentText() == 'L1 - L1 est'
    assert f.comboBox_parent_area.currentText() == 'A1 - A1 est'


def test_edit_updates_hierarchy_with_insert_levels():
    ns, body = _load()
    area = _rec(11, 'A1', '10.7', 'L1', 2)
    f = _form(ns, body, [area], '10.7')
    f.comboBox_parent_localita.setCurrentIndex(2)  # L2
    f.set_LIST_REC_TEMP()
    assert f.DATA_LIST_REC_TEMP[7:] == ['2', 'L2', '2']  # id_parent, parent_sigla, livello

    settore = _rec(21, 'S1', '10.15', 'A1', 3)
    f = _form(ns, body, [settore], '10.15')
    f.comboBox_parent_localita.setCurrentIndex(2)  # L2 → aree di L2
    f.comboBox_parent_area.setCurrentIndex(1)       # A2
    f.set_LIST_REC_TEMP()
    assert f.DATA_LIST_REC_TEMP[7:] == ['12', 'A2', '3']


def test_browsing_does_not_mark_old_levels_as_modified():
    ns, body = _load()
    old = _rec(11, 'A1', '10.7', 'L1', 1)  # livello vecchio, stesso genitore
    f = _form(ns, body, [old], '10.7')
    f.comboBox_parent_localita.setCurrentIndex(1)  # L1
    f.set_LIST_REC_TEMP()
    assert f.DATA_LIST_REC_TEMP[7:] == ['None', 'L1', '1']
    # tendina vuota: niente cambia
    f.comboBox_parent_localita.setCurrentIndex(0)
    f.set_LIST_REC_TEMP()
    assert f.DATA_LIST_REC_TEMP[8:] == ['L1', '1']


def test_insert_levels():
    ns, body = _load()
    for tip, parent_attr, sigla, level in (('10.3', None, None, 1),
                                           ('10.7', 'selected_localita_parent', 'L1', 2),
                                           ('10.15', 'selected_area_parent', 'A1', 3)):
        f = _form(ns, body, [], tip)
        f.show_area_parent_dialog = lambda: setattr(f, 'selected_localita_parent', 'L1')
        f.show_settore_parent_dialog = lambda: setattr(f, 'selected_area_parent', 'A1')
        assert f.insert_new_rec() == 1
        args = f.DB_MANAGER.inserted
        assert args[-1] == level, (tip, args)
        assert args[-2] == sigla


def test_fill_fields_keeps_code_and_clears_stale_parents():
    ns, body = _load()
    rec = _rec(1, 'L1', '10.3', level=1)
    f = _form(ns, body, [rec], '10.1', nome='Altra tabella')

    def charge():  # come charge_n_sigla: ricarica la lista dei codici
        f.comboBox_tipologia_sigla.items = ['10.1', '10.3']
        f.comboBox_tipologia_sigla.index, f.comboBox_tipologia_sigla.text = 0, '10.1'
    f.comboBox_nome_tabella.on_change = charge
    f.comboBox_parent_localita.setCurrentIndex(2)  # resto del record precedente
    f.fill_fields(0)
    assert f.comboBox_tipologia_sigla.currentText() == '10.3'
    assert f.comboBox_parent_localita.currentText() == ''
