"""Le voci del thesaurus delle schede (US, struttura, ceramica, fauna,
inventario, TMA, individui, lapidei, tomba, documentazione, campioni, sito)
nelle 11 lingue di pyArchInit (5.30.0).

Fino alla 5.29 queste voci esistevano solo in italiano, e solo nel database
d'esempio: nelle altre lingue le tendine delle schede restavano vuote. I
dati stanno in ``thesaurus_data/forms_<lingua>.json`` (stesse voci, stesse
sigle, stesso ordine per ogni lingua: ``[nome_tabella, sigla, sigla_estesa,
descrizione, tipologia_sigla]``).

Restano fuori i dati del progetto d'esempio, che non sono vocabolario:
persone (2.16–2.18, 3.14), aree, settori e località (2.1, 2.43, 3.11, 7.8,
8.6, 10.3, 10.7, 10.15, 11.13), anni (3.13), Soprintendenze (2.2),
toponimi (1.2–1.5). UT e gestione cantiere hanno i loro moduli
(``ut_thesaurus``, ``site_management_thesaurus``).

Regola per i database esistenti: una lista (tabella + codice) si aggiunge in
una lingua SOLO se quella lingua non ne ha nessuna voce. Le liste che un
progetto ha già scritto o ritoccato restano com'erano; un database nuovo, o
una lingua mai usata, le riceve intere. Le lingue si confrontano per le
prime due lettere (IT = it = it_IT), come le leggono le schede.
"""
from __future__ import annotations

import json
import os

#: lingua del file → lingua scritta nel database (le schede la trovano per
#: le prime due lettere, vedi pyarchinit_db_manager.thesaurus_lingua_condition)
LANGUAGES = {
    "it": "IT", "en": "EN", "de": "DE", "fr": "FR", "es": "ES", "ar": "AR",
    "ca": "CA", "ro": "RO", "pt": "PT", "el": "EL", "pl": "PL",
}

_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "thesaurus_data")


def entries(languages=None):
    """Tuple (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla,
    lingua) di tutte le lingue disponibili."""
    out = []
    for code, lingua in LANGUAGES.items():
        if languages is not None and code not in languages:
            continue
        path = os.path.join(_DATA, f"forms_{code}.json")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            for t, sigla, estesa, descr, tip in json.load(fh):
                out.append((t, sigla, estesa, descr or "", tip, lingua))
    return _unique(out)


def _unique(rows):
    """Una voce per sigla e una per testo in ogni lista e lingua: sono i due
    vincoli unici della tabella. L'italiano d'origine ha qualche doppio
    (stesso testo, sigle diverse: «Friabile» FRI/Fri…); su PostgreSQL le
    voci entrano in un'istruzione sola, e un doppio dentro la stessa
    istruzione la farebbe fallire tutta. Vince la prima."""
    seen_sigla, seen_testo, out = set(), set(), []
    for r in rows:
        k = (r[0], r[4], r[5].lower())
        ks, kt = k + (str(r[1]).strip(),), k + (str(r[2]).strip(),)
        if ks in seen_sigla or kt in seen_testo:
            continue
        seen_sigla.add(ks)
        seen_testo.add(kt)
        out.append(r)
    return out


def present_lists(rows):
    """{(nome_tabella, tipologia_sigla, due lettere)} da righe
    (nome_tabella, tipologia_sigla, lingua) del database."""
    return {(str(t), str(tip), str(l or "")[:2].lower()) for t, tip, l in rows}


def missing_entries(present, all_entries=None):
    """Le voci delle liste che nel database mancano del tutto in quella lingua."""
    all_entries = entries() if all_entries is None else all_entries
    return [e for e in all_entries if (e[0], e[4], e[5][:2].lower()) not in present]


PRESENT_SQL = ("SELECT DISTINCT nome_tabella, tipologia_sigla, lingua "
               "FROM pyarchinit_thesaurus_sigle")
