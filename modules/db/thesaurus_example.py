# -*- coding: utf-8 -*-
"""Il thesaurus d'esempio, nelle 11 lingue (5.32.0).

Il thesaurus lo scrive ogni progetto: usa le voci d'esempio, ne aggiunge, le
modifica, o le cancella tutte e lo rifà. **Il plugin non scrive mai voci da
solo**: un database nuovo nasce col thesaurus vuoto e quelle d'esempio stanno
solo nel database d'esempio, ``resources/dbfiles/pyarchinit_db.sqlite``.

Qui c'è il catalogo da cui quel database è riempito
(``scripts/fill_example_thesaurus.py``). Le schede lo leggono solo per
riconoscere che due voci di lingue diverse sono la stessa voce
(``concept_keys``) e per proporre una traduzione (``suggestion``); chi non
usa le voci d'esempio non ne è toccato. Niente Qt, niente database.
"""
from __future__ import annotations

from collections import defaultdict

try:
    from . import forms_thesaurus
    from .site_management_thesaurus import SITE_MANAGEMENT_THESAURUS
    from .ut_thesaurus import UT_THESAURUS
except ImportError:  # modulo caricato fuori dal pacchetto
    import forms_thesaurus
    from site_management_thesaurus import SITE_MANAGEMENT_THESAURUS
    from ut_thesaurus import UT_THESAURUS

_cache = {}


def lang2(lingua):
    """Le due lettere della lingua: IT, it_IT → it; EN_US → en."""
    return str(lingua or "").strip().strip("'").strip()[:2].lower()


def norm(testo):
    return " ".join(str(testo or "").split()).casefold()


def catalogue():
    """{(tabella, codice): {lingua: [(concetto, voce), …]}}, con voce =
    (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua).

    ``concetto`` è ciò che lega le traduzioni: la sigla, uguale in tutte le
    lingue, tranne nella gestione cantiere dove le sigle sono tradotte e
    vale la posizione (stesso ordine in ogni lingua): lì è la sigla italiana.
    """
    if "catalogue" not in _cache:
        out = defaultdict(lambda: defaultdict(list))
        for e in forms_thesaurus.entries(unique=False) + list(UT_THESAURUS):
            out[(e[0], e[4])][lang2(e[5])].append((str(e[1]).strip(), tuple(e)))
        cantiere = defaultdict(lambda: defaultdict(list))
        for e in SITE_MANAGEMENT_THESAURUS:
            cantiere[(e[0], e[4])][lang2(e[5])].append(tuple(e))
        for lista, lingue in cantiere.items():
            for lingua, voci in lingue.items():
                out[lista][lingua] = [(str(it[1]).strip(), v)
                                      for it, v in zip(lingue["it"], voci)]
        _cache["catalogue"] = {k: dict(v) for k, v in out.items()}
    return _cache["catalogue"]


def _by_text():
    if "by_text" not in _cache:
        out = {}
        for lista, lingue in catalogue().items():
            for lingua, voci in lingue.items():
                for concetto, v in voci:
                    out.setdefault((lista, lingua, norm(v[2])), concetto)
        _cache["by_text"] = out
    return _cache["by_text"]


def example_concept(nome_tabella, tipologia, sigla_estesa, lingua):
    """Il concetto d'esempio con quel testo in quella lingua, o ``None``."""
    return _by_text().get(((str(nome_tabella), str(tipologia)), lang2(lingua), norm(sigla_estesa)))


def concept_keys(nome_tabella, tipologia, sigla, sigla_estesa, lingua):
    """Le chiavi per cui due voci di lingue diverse sono la stessa voce: la
    sigla e, se il testo è quello di una voce d'esempio, il suo concetto."""
    s = str(sigla or "").strip()
    keys = {s} if s else set()
    c = example_concept(nome_tabella, tipologia, sigla_estesa, lingua)
    if c is not None:
        keys.add(c)
    return keys


def suggestion(nome_tabella, tipologia, sigla_estesa, da, a):
    """(testo, descrizione) d'esempio nella lingua ``a`` per una voce che nella
    lingua ``da`` è quella d'esempio; ``None`` se la voce è del progetto."""
    c = example_concept(nome_tabella, tipologia, sigla_estesa, da)
    if c is None:
        return None
    for concetto, v in catalogue()[(str(nome_tabella), str(tipologia))].get(lang2(a), ()):
        if concetto == c:
            return v[2], v[3]
    return None


def entries_missing_in(rows):
    """Le voci d'esempio che mancano a un database d'esempio.

    ``rows``: (nome_tabella, tipologia_sigla, sigla, sigla_estesa, lingua).
    Una lista che in una lingua c'è già non si completa; le voci hanno la
    sigla che la stessa voce ha già in quel database."""
    lingue, sigle = defaultdict(set), {}
    for t, c, s, e, l in rows:
        lista = (str(t), str(c))
        lingue[lista].add(lang2(l))
        concetto = _by_text().get((lista, lang2(l), norm(e)))
        if concetto is not None and not lista[0].startswith("cantiere_"):
            sigle.setdefault((lista, concetto), str(s or "").strip())
    out = []
    for lista, per_lingua in catalogue().items():
        for lingua, voci in per_lingua.items():
            if lingua not in lingue[lista]:
                out += [(v[0], sigle.get((lista, c), v[1]) or v[1]) + v[2:] for c, v in voci]
    return forms_thesaurus._unique(out)
