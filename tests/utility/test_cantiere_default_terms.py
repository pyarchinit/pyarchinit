"""I riepiloghi di Gestione cantiere riconoscono i valori predefiniti del thesaurus.

Le parole chiave di ``tabs/Cantiere.py`` devono contenere ogni valore 14.3/14.5
che gli updater scrivono (SQLite e PostgreSQL), in minuscolo: la scheda
confronta ``valore.lower() in TERMINI``.
"""
import ast
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEED = re.compile(r"\(\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',\s*'([^']*)',"
                  r"\s*'(14\.\d)',\s*'([^']*)'\s*\)")

# sigla → gruppo di termini della scheda
GIORNATA = {
    'WORKING_DAY_TERMS': {'lavorativa', 'working', 'arbeitstag', 'laborable', 'travail',
                          'amal', 'laborable_ca', 'lucratoare', 'trabalho', 'ergasimi',
                          'dzien_roboczy', 'trasferta', 'travel', 'dienstreise',
                          'desplazamiento', 'deplacement', 'safar', 'desplacament',
                          'deplasare', 'deslocacao', 'metakinisi', 'delegacja'},
    'HOLIDAY_TERMS': {'ferie', 'holiday', 'urlaub', 'vacaciones', 'conge', 'ijaza',
                      'vacances', 'concediu', 'ferias', 'adeia', 'urlop'},
    'SICK_TERMS': {'malattia', 'sick_leave', 'krankheit', 'enfermedad', 'maladie', 'marad',
                   'malaltia', 'boala', 'doenca', 'astheneia', 'zwolnienie_lekarskie'},
}
STATO = {
    'IN_USE_TERMS': {'in_uso', 'in_use', 'in_benutzung', 'en_uso', 'en_utilisation',
                     'qaid_istikhdaam', 'en_us', 'in_utilizare', 'em_uso', 'se_chrisi',
                     'w_uzyciu'},
    'MAINTENANCE_TERMS': {'in_manutenzione', 'under_maintenance', 'in_wartung',
                          'en_mantenimiento', 'en_maintenance', 'qaid_siyaana',
                          'en_manteniment', 'in_mentenanta', 'em_manutencao',
                          'se_syntirisi', 'w_serwisie'},
    'DECOMMISSIONED_TERMS': {'fuori_servizio', 'out_of_service', 'ausser_betrieb',
                             'fuera_servicio', 'hors_service', 'kharij_khidma',
                             'fora_servei', 'scos_din_uz', 'fora_servico',
                             'ektos_leitourgias', 'niesprawny'},
}


def _terms(path=os.path.join(ROOT, 'tabs', 'Cantiere.py')):
    tree = ast.parse(open(path, encoding='utf-8').read())
    out = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == 'pyarchinit_Cantiere':
            for st in node.body:
                if isinstance(st, ast.Assign) and st.targets[0].id.endswith('_TERMS'):
                    out[st.targets[0].id] = ast.literal_eval(st.value)
    return out


def _seed(updater):
    """Le voci 14.x che l'updater scrive: le sue e, se lo importa, quelle
    della fonte comune ``site_management_thesaurus.py`` (dal 5.28.0)."""
    src = open(os.path.join(ROOT, 'modules', 'db', updater), encoding='utf-8').read()
    if 'site_management_thesaurus import SITE_MANAGEMENT_THESAURUS' in src:
        src += open(os.path.join(ROOT, 'modules', 'db', 'site_management_thesaurus.py'),
                    encoding='utf-8').read()
    return SEED.findall(src)


def _missing(updater, code, groups):
    terms = _terms()
    missing = []
    for row in _seed(updater):
        if row[4] != code:
            continue
        for name, siglas in groups.items():
            if row[1] in siglas and row[2].lower() not in terms[name]:
                missing.append((name, row[5], row[2]))
    return missing


def test_sqlite_day_types_recognised():
    assert _missing('sqlite_db_updater.py', '14.3', GIORNATA) == []


def test_sqlite_equipment_states_recognised():
    assert _missing('sqlite_db_updater.py', '14.5', STATO) == []


def test_postgres_writes_the_same_day_types():
    """I valori 14.3 di PostgreSQL sono gli stessi di SQLite."""
    pg = {(r[1], r[2], r[5]) for r in _seed('postgres_db_updater.py') if r[4] == '14.3'}
    sq = {(r[1], r[2], r[5]) for r in _seed('sqlite_db_updater.py') if r[4] == '14.3'}
    assert pg == sq
    assert _missing('postgres_db_updater.py', '14.3', GIORNATA) == []
    assert _missing('postgres_db_updater.py', '14.5', STATO) == []


def test_every_working_sigla_is_classified():
    """Nessuna sigla 14.3 lavorativa resta senza gruppo (controllo del test stesso)."""
    rows = [r for r in _seed('sqlite_db_updater.py') if r[4] == '14.3']
    lavorative = [r for r in rows if r[1] in GIORNATA['WORKING_DAY_TERMS']]
    assert len(lavorative) == 22


def test_equipment_form_skips_alert_when_out_of_service():
    """La scheda attrezzature non avvisa per la manutenzione se è fuori servizio."""
    src = open(os.path.join(ROOT, 'tabs', 'Attrezzature.py'), encoding='utf-8').read()
    tree = ast.parse(src)
    fn = next(n for n in ast.walk(tree)
              if isinstance(n, ast.FunctionDef) and n.name == 'check_maintenance_alert')
    body = ast.get_source_segment(src, fn)
    assert 'DECOMMISSIONED_TERMS' in body
    assert body.index('DECOMMISSIONED_TERMS') < body.index('QMessageBox.warning')


def test_il_pdf_colora_gli_stati_con_gli_stessi_insiemi_della_dashboard():
    # prima il PDF aveva liste sue: «In manutenzione» e «Fuori servizio»
    # restavano senza colore
    from pathlib import Path
    src = (Path(__file__).resolve().parents[2] / "tabs" / "Cantiere.py").read_text(encoding="utf-8")
    blocco = src[src.index("# Color-code status"):src.index("edata.append([", src.index("# Color-code status"))]
    assert "self.IN_USE_TERMS" in blocco and "self.MAINTENANCE_TERMS" in blocco
    assert "self.DECOMMISSIONED_TERMS" in blocco
    assert "('in uso'," not in blocco
