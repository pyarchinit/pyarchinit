"""Le voci d'esempio della gestione cantiere (14.1–14.7): una fonte sola,
11 lingue, stesso numero di voci in ognuna, nessun doppione."""
import os
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.db.site_management_thesaurus import SITE_MANAGEMENT_THESAURUS  # noqa: E402

LANGS = {'IT', 'en_US', 'de_DE', 'es_ES', 'fr_FR', 'ar_AR', 'ca_ES', 'pt_PT', 'ro_RO', 'el_GR', 'pl_PL'}


def test_one_source_complete():
    data = list(SITE_MANAGEMENT_THESAURUS)
    assert {e[5] for e in data} == LANGS
    per_code = Counter(e[4] for e in data)
    for code in ('14.1', '14.2', '14.3', '14.4', '14.5', '14.6', '14.7'):
        langs = Counter(e[5] for e in data if e[4] == code)
        assert set(langs) == LANGS, code
        assert len(set(langs.values())) == 1, (code, langs)   # stesso numero di voci per lingua
        assert per_code[code] % 11 == 0, code
    # nessun doppione sui due vincoli unici della tabella
    assert len({(e[5], e[0], e[4], e[1]) for e in data}) == len(data)
    assert len({(e[5], e[0], e[4], e[2]) for e in data}) == len(data)
