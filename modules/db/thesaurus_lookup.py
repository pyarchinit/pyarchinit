# -*- coding: utf-8 -*-
"""Le voci di una tendina: quelle nella lingua dell'utente e, dopo, quelle che
esistono solo in un'altra lingua (5.32.0).

Fino alla 5.31 un termine scritto in italiano spariva dalle tendine appena
QGIS era in inglese. Ora si vede lo stesso, nella lingua in cui è stato
scritto; la tendina lo segnala («Strato di cenere (it)»,
``modules/utility/thesaurus_fallback_view``) e nel record va il testo pulito.

Due righe sono la stessa voce se hanno la stessa sigla nella stessa lista
(``thesaurus_example.concept_keys``). Se però in una lingua la sigla indica
più voci («VER» = Vernice nera e Vernice rossa) non dice quale: lì lega solo
la voce d'esempio riconosciuta dal testo, e nel dubbio il termine si vede.
Niente Qt, niente database.
"""
from __future__ import annotations

try:
    from .thesaurus_example import concept_keys, example_concept, lang2, norm, suggestion
except ImportError:
    from thesaurus_example import concept_keys, example_concept, lang2, norm, suggestion

#: {nome_tabella: {codice: ({testo di ripiego: lingua}, {testi nella lingua})}}
_shown = {}


def _g(row, name):
    return getattr(row, name, None)


def _ambiguous(rows):
    """Le sigle che in una lingua indicano più voci: {(tabella, codice, lingua, sigla)}."""
    texts = {}
    for r in rows:
        texts.setdefault(_sigla_key(r), set()).add(norm(_g(r, "sigla_estesa")))
    return {k for k, t in texts.items() if len(t) > 1}


def _sigla_key(r):
    return (str(_g(r, "nome_tabella")), str(_g(r, "tipologia_sigla")), lang2(_g(r, "lingua")),
            str(_g(r, "sigla") or "").strip())


def _keys(row, ambiguous=()):
    """Le chiavi della voce. Con una sigla ambigua valgono il testo d'esempio
    o, in mancanza, il testo stesso."""
    k = _sigla_key(row)
    text = _g(row, "sigla_estesa")
    if k not in ambiguous:
        return concept_keys(k[0], k[1], k[3], text, k[2])
    c = example_concept(k[0], k[1], text, k[2])
    return {c if c is not None else ("testo", norm(text))}


def fallback_rows(native, others, wanted):
    """Fra ``others`` (altre lingue) le voci che ``native`` non ha, una per
    voce: la riga più vecchia, cioè quella in cui è stata scritta.
    ``wanted``: la lingua dell'utente."""
    def lista(r):
        return (str(_g(r, "nome_tabella")), str(_g(r, "tipologia_sigla")))

    ambiguous = _ambiguous(list(native) + list(others))
    known, texts = set(), set()
    for r in native:
        known |= {(lista(r), k) for k in _keys(r, ambiguous)}
        texts.add((lista(r), norm(_g(r, "sigla_estesa"))))
    others = sorted(others, key=lambda r: _g(r, "id_thesaurus_sigle") or 0)
    # un doppione con un'altra sigla («Friabile» FRI e Fri) è già coperto se
    # il suo gemello nella stessa lingua lo è
    by_text = {}
    for r in others:
        by_text.setdefault((lista(r), lang2(_g(r, "lingua")), norm(_g(r, "sigla_estesa"))),
                           set()).update(_keys(r, ambiguous))
    out = []
    for r in others:
        l, t = lista(r), norm(_g(r, "sigla_estesa"))
        keys = {(l, k) for k in by_text[(l, lang2(_g(r, "lingua")), t)]}
        covered = not t or keys & known or (l, t) in texts
        if not covered:
            # «Si» e «Sì» sono due voci d'esempio in italiano e una in inglese
            other = suggestion(l[0], l[1], _g(r, "sigla_estesa"), _g(r, "lingua"), wanted)
            covered = other is not None and (l, norm(other[0])) in texts
        if covered:
            known |= keys       # e con lei le sue traduzioni in altre lingue
            continue
        known |= keys
        texts.add((l, t))
        out.append(r)
    return out


def translations(row, rows):
    """Fra le righe della sua lista, la stessa voce nelle altre lingue."""
    ambiguous = _ambiguous(rows)
    keys, lang = _keys(row, ambiguous), lang2(_g(row, "lingua"))
    return [r for r in rows if lang2(_g(r, "lingua")) != lang and _keys(r, ambiguous) & keys]


def remember(native, fallback):
    """Annota che cosa è ripiego, per la segnalazione nelle tendine."""
    fresh = {}
    for rows, i in ((fallback, 0), (native, 1)):
        for r in rows:
            entry = fresh.setdefault((str(_g(r, "nome_tabella")), str(_g(r, "tipologia_sigla"))),
                                     ({}, set()))
            text = str(_g(r, "sigla_estesa") or "").strip()
            if i:
                entry[1].add(text)
            else:
                entry[0][text] = lang2(_g(r, "lingua"))
    for (table, code), entry in fresh.items():
        _shown.setdefault(table, {})[code] = entry


def forget():
    _shown.clear()


def fallback_language(text, tables=None):
    """La lingua di un testo di ripiego, o ``''``. Un testo che in qualche
    lista della stessa scheda è nella lingua dell'utente non si segnala, e
    nemmeno numeri e lettere singole: un'area «1» non ha lingua."""
    text = str(text or "").strip()
    if sum(ch.isalpha() for ch in text) < 2:
        return ""
    found = ""
    for table, codes in _shown.items():
        if tables is not None and table not in tables:
            continue
        for fallback, native in codes.values():
            if text in native:
                return ""
            found = found or fallback.get(text, "")
    return found


def dropdown_rows(rows, lingua, dedupe=None):
    """Da tutte le righe di una o più liste, quelle da mostrare a chi usa
    ``lingua``: le sue, poi il ripiego."""
    wanted = lang2(lingua)
    native = [r for r in rows if lang2(_g(r, "lingua")) == wanted]
    if dedupe is not None:
        native = dedupe(native, lingua)
    fallback = fallback_rows(native, [r for r in rows if lang2(_g(r, "lingua")) != wanted], wanted)
    remember(native, fallback)
    return native + fallback
