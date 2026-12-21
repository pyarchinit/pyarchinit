"""Presenze: ore e costo calcolati dagli orari e dalla tariffa della persona,
pulsanti rapidi coerenti anche partendo da un record che si sta consultando.

I metodi veri della classe si estraggono dal sorgente e si fanno girare su
widget finti, per non costruire la finestra Qt né aprire un database.
"""
import ast
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tabs', 'Presenze.py')

KEEP_FUNCS = {'quick_register', 'quick_day_value', 'calculate_hours', 'calculate_cost',
              'ore_da_orari', 'costo_da_tariffe', '_on_campo_ore_modificato'}
KEEP_ASSIGN = {'QUICK_DAY_SIGLE', 'QUICK_DAY_DEFAULTS', 'TURNO_MATTINA',
               'ORE_STANDARD', 'MAGGIORAZIONE_STRAORDINARIO'}


class _QDate:
    @staticmethod
    def currentDate():
        return 'oggi'


def _klass():
    src = open(SRC, encoding='utf-8').read()
    tree = ast.parse(src)
    cls = next(n for n in tree.body
               if isinstance(n, ast.ClassDef) and n.name == 'pyarchinit_Presenze')
    keep = [st for st in cls.body
            if (isinstance(st, ast.Assign) and getattr(st.targets[0], 'id', '') in KEEP_ASSIGN)
            or (isinstance(st, ast.FunctionDef) and st.name in KEEP_FUNCS)]
    names = {getattr(st, 'name', None) or st.targets[0].id for st in keep}
    missing = (KEEP_FUNCS | KEEP_ASSIGN) - names
    assert not missing, "mancano in Presenze.py: %s" % sorted(missing)
    mod = ast.Module(body=[ast.ClassDef(name='P', bases=[], keywords=[], body=keep,
                                        decorator_list=[])], type_ignores=[])
    ns = {'datetime': datetime, 'QDate': _QDate}
    exec(compile(ast.fix_missing_locations(mod), SRC, 'exec'), ns)
    return ns['P'], src


class _Line:
    def __init__(self, text=''):
        self._t, self._mod = text, False

    def text(self):
        return self._t

    def setText(self, t):  # come Qt: setText azzera isModified
        self._t, self._mod = t, False

    def clear(self):
        self.setText('')

    def isModified(self):
        return self._mod

    def setModified(self, v):
        self._mod = v

    def type_(self, t):  # l'utente scrive
        self._t, self._mod = t, True


class _Combo:
    def __init__(self, data=None):
        self._data, self.text = data, ''

    def findText(self, t):
        return -1

    def setCurrentIndex(self, i):
        pass

    def setEditText(self, t):
        self.text = t

    def currentData(self):
        return self._data


class _Date:
    value = None

    def setDate(self, d):
        self.value = d


class _Persona:
    def __init__(self, oraria=None, giornaliera=None):
        self.tariffa_oraria, self.tariffa_giornaliera = oraria, giornaliera


class _DB:
    def __init__(self, persona):
        self.persona, self.calls = persona, []

    def query_bool(self, d, table):
        self.calls.append((d, table))
        return [self.persona] if self.persona else []


def _form(P, persona=None, browse='b', id_pers=7, record=None):
    class F(P):
        L = 'it'
    f = F()
    f.BROWSE_STATUS = browse
    f.DB_MANAGER = _DB(persona)
    f.lineEdit_data = _Date()
    rec = record or {}
    for name in ('ora_ingresso', 'ora_uscita', 'ore_ordinarie', 'ore_straordinario',
                 'costo_giornata'):
        setattr(f, 'lineEdit_' + name, _Line(rec.get(name, '')))
    f.comboBox_tipo_giornata = _Combo()
    f.comboBox_turno = _Combo()
    f.comboBox_personale = _Combo(id_pers)

    def new_rec():
        # come on_pushButton_new_rec_pressed: nuovo record, campi vuoti
        f.BROWSE_STATUS = 'n'
        for name in ('ora_ingresso', 'ora_uscita', 'ore_ordinarie', 'ore_straordinario',
                     'costo_giornata'):
            getattr(f, 'lineEdit_' + name).clear()
        f.comboBox_personale._data = None
    f.on_pushButton_new_rec_pressed = new_rec
    return f


def test_ore_da_orari():
    P, _ = _klass()
    assert P.ore_da_orari('08:00', '17:30') == (8.0, 1.5)
    assert P.ore_da_orari('08:00', '12:15') == (4.25, 0.0)
    assert P.ore_da_orari('22:00', '06:00') == (8.0, 0.0)   # turno di notte
    assert P.ore_da_orari('08:00', '') is None
    assert P.ore_da_orari('8 e mezza', '17:00') is None


def test_costo_da_tariffe():
    P, _ = _klass()
    assert P.costo_da_tariffe(8, 0, 15.0, 200.0) == 120.0          # vale l'oraria
    assert P.costo_da_tariffe(8, 2, 10.0, None) == 105.0           # straordinario +25%
    assert P.costo_da_tariffe(4, 0, None, 160.0) == 80.0           # giornaliera / 8 ore
    assert P.costo_da_tariffe(8, 0, None, None) is None            # nessuna tariffa
    assert P.costo_da_tariffe(0, 0, 15.0, None) == 0.0             # assenza


def test_orari_scritti_a_mano_calcolano_ore_e_costo():
    P, _ = _klass()
    f = _form(P, _Persona(oraria=12.0), browse='n')
    f.lineEdit_ora_ingresso.type_('08:00')
    f._on_campo_ore_modificato(f.lineEdit_ora_ingresso, True)
    assert f.lineEdit_ore_ordinarie.text() == ''                    # manca l'uscita
    f.lineEdit_ora_uscita.type_('18:00')
    f._on_campo_ore_modificato(f.lineEdit_ora_uscita, True)
    assert f.lineEdit_ore_ordinarie.text() == '8.00'
    assert f.lineEdit_ore_straordinario.text() == '2.00'
    assert f.lineEdit_costo_giornata.text() == '126.00'             # (8 + 2*1.25) * 12
    # straordinario corretto a mano: si ricalcola solo il costo
    f.lineEdit_ore_straordinario.type_('1')
    f._on_campo_ore_modificato(f.lineEdit_ore_straordinario, False)
    assert f.lineEdit_ore_ordinarie.text() == '8.00'
    assert f.lineEdit_costo_giornata.text() == '111.00'


def test_sfogliare_un_record_non_ricalcola():
    """Uscire da un campo senza averlo cambiato non tocca i valori salvati."""
    P, _ = _klass()
    rec = {'ora_ingresso': '08:00', 'ora_uscita': '17:00', 'ore_ordinarie': '7.5',
           'ore_straordinario': '0', 'costo_giornata': '90.0'}
    f = _form(P, _Persona(oraria=12.0), record=rec)
    f._on_campo_ore_modificato(f.lineEdit_ora_uscita, True)
    f._on_campo_ore_modificato(f.lineEdit_ore_straordinario, False)
    assert f.lineEdit_ore_ordinarie.text() == '7.5'
    assert f.lineEdit_costo_giornata.text() == '90.0'


def test_persona_senza_tariffa_lascia_il_costo():
    P, _ = _klass()
    f = _form(P, _Persona(), browse='n', record={'ore_ordinarie': '8', 'costo_giornata': '75'})
    f.calculate_cost()
    assert f.lineEdit_costo_giornata.text() == '75'


def test_assenze_da_un_record_consultato_scrivono_ore_e_costo_zero():
    P, _ = _klass()
    rec = {'ora_ingresso': '08:00', 'ora_uscita': '17:00', 'ore_ordinarie': '8',
           'ore_straordinario': '1', 'costo_giornata': '130'}
    for tipo in ('holiday', 'sick', 'dayoff'):
        f = _form(P, _Persona(oraria=12.0), browse='b', record=rec)
        f.quick_register(tipo)
        assert f.BROWSE_STATUS == 'n'
        assert f.lineEdit_data.value == 'oggi'
        assert f.lineEdit_ora_ingresso.text() == ''
        assert f.lineEdit_ore_ordinarie.text() == '0', tipo
        assert f.lineEdit_ore_straordinario.text() == '0', tipo
        assert f.lineEdit_costo_giornata.text() == '0', tipo


def test_registra_oggi_calcola_il_costo_con_la_persona_scelta():
    P, _ = _klass()
    f = _form(P, _Persona(giornaliera=160.0), browse='n')
    f.quick_register('regular')
    assert f.lineEdit_ore_ordinarie.text() == '8'
    assert f.lineEdit_costo_giornata.text() == '160.00'


def test_nuovo_record_rifiutato_non_tocca_il_record_consultato():
    P, _ = _klass()
    rec = {'ore_ordinarie': '8', 'costo_giornata': '130'}
    f = _form(P, _Persona(oraria=12.0), browse='b', record=rec)
    f.on_pushButton_new_rec_pressed = lambda: None   # data_error_check ha detto no
    f.quick_register('sick')
    assert f.lineEdit_ore_ordinarie.text() == '8'
    assert f.lineEdit_costo_giornata.text() == '130'


def test_segnali_collegati():
    _, src = _klass()
    init = src[src.index('def __init__(self, iface)'):src.index('def _deferred_init')]
    for w in ('lineEdit_ora_ingresso', 'lineEdit_ora_uscita', 'lineEdit_ore_straordinario'):
        assert 'self.%s.editingFinished.connect' % w in init, w
    assert 'self.comboBox_personale.activated.connect' in init
    # mai textChanged/currentIndexChanged: scatterebbero anche durante fill_fields
    assert 'lineEdit_ora_ingresso.textChanged' not in src
    assert 'comboBox_personale.currentIndexChanged' not in src
