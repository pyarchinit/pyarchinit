# -*- coding: utf-8 -*-
"""«Importa da SKOS»: dal vocabolario pubblicato al thesaurus del progetto (5.33.0).

La fonte sono le liste di pyArchInit in SKOS (ExtendedMatrix/vocabularies,
``skos/pyarchinit-<scheda>.ttl``). ``read_lists`` le legge, ``plan`` le mette a
confronto col thesaurus del progetto senza scrivere niente, ``apply`` scrive le
proposte che l'utente ha scelto, tutte o nessuna.

La voce che il progetto ha già si riconosce dal testo, in qualunque lingua, e
le traduzioni prendono la **sua** sigla. Se la sigla della fonte nel progetto
indica un altro termine non si aggiunge niente: decide l'utente. Le voci
ritirate dalla fonte (``owl:deprecated``) non si propongono. Niente Qt.
"""
from __future__ import annotations

import re
from collections import OrderedDict, defaultdict
from dataclasses import dataclass, field

try:
    from .forms_thesaurus import LANGUAGES
    from .thesaurus_example import catalogue, lang2, norm
except ImportError:
    from forms_thesaurus import LANGUAGES
    from thesaurus_example import catalogue, lang2, norm
from modules.utility.turtle_reader import RDF_TYPE, read_turtle

SKOS = "http://www.w3.org/2004/02/skos/core#"
DCT = "http://purl.org/dc/terms/"
OWL = "http://www.w3.org/2002/07/owl#"

REPOSITORY = "https://raw.githubusercontent.com/ExtendedMatrix/vocabularies/main/skos/pyarchinit-%s.ttl"
#: scheda → modulo nel repository (la TMA ne ha uno per due tabelle)
MODULES = OrderedDict([
    ("us_table", "us"), ("site_table", "sito"), ("struttura_table", "struttura"),
    ("tomba_table", "tomba"), ("individui_table", "individui"),
    ("inventario_materiali_table", "inventario-materiali"), ("inventario_lapidei_table", "lapidei"),
    ("Pottery", "pottery"), ("tma_materiali_archeologici", "tma"), ("fauna_table", "fauna"),
    ("campioni_table", "campioni"), ("documentazione_table", "documentazione"),
    ("ut_table", "ut")])

NEW, TRANSLATION, DIFFERENT, AMBIGUOUS, PRESENT = "new", "translation", "different", "ambiguous", "present"
STATUSES = (NEW, TRANSLATION, DIFFERENT, AMBIGUOUS, PRESENT)

# «pyArchInit 5.32.0-alpha, thesaurus (…), us_table 2.10 «Modo formazione», …»
_SOURCE = re.compile(r"\b([A-Za-z_]+) (\d+\.\d+)(?= «|,|$)")


@dataclass
class SkosConcept:
    sigla: str
    labels: dict = field(default_factory=dict)          # lingua → termine
    definitions: dict = field(default_factory=dict)     # lingua → definizione


@dataclass
class SkosList:
    table: str
    code: str
    title: str = ""
    version: str = ""
    license: str = ""
    concepts: list = field(default_factory=list)


@dataclass
class Proposal:
    """Che cosa si propone per un termine della fonte."""
    table: str
    code: str
    status: str
    sigla: str
    concept: SkosConcept
    add: dict = field(default_factory=dict)             # lingua → (termine, definizione)
    replace: dict = field(default_factory=dict)         # lingua → (riga, termine, definizione)


def read_lists(text):
    """Le liste di pyArchInit in un file Turtle, nell'ordine dei codici."""
    known = {t for t, _ in catalogue() if not t.startswith("cantiere_")}
    about = defaultdict(lambda: defaultdict(list))
    for s, p, o in read_turtle(text):
        about[s][str(p)].append(o)

    def first(s, p):
        return str((about[s].get(p) or [""])[0])

    lists = {}
    for s in list(about):
        if SKOS + "ConceptScheme" not in about[s].get(RDF_TYPE, ()):
            continue
        m = _SOURCE.search(first(s, DCT + "source"))
        if m and m.group(1) in known:
            lists[s] = SkosList(m.group(1), m.group(2), first(s, SKOS + "prefLabel"),
                                first(s, OWL + "versionInfo"),
                                re.sub(r"^.*/|\.html$", "", first(s, DCT + "license").rstrip("/")))
    for s in list(about):
        if SKOS + "Concept" not in about[s].get(RDF_TYPE, ()) or s in lists:
            continue
        if first(s, OWL + "deprecated").strip().lower() in ("true", "1"):
            continue
        owner = next((lists[x] for x in about[s].get(SKOS + "inScheme", ()) if x in lists), None)
        if owner is None:
            continue
        sigla = first(s, SKOS + "notation").strip() or str(s).rstrip("/").rsplit("/", 1)[-1].upper()
        c = SkosConcept(sigla)
        for p, into in (("prefLabel", c.labels), ("definition", c.definitions)):
            for o in about[s].get(SKOS + p, ()):
                lang, value = lang2(getattr(o, "lang", "")), " ".join(str(o).split())
                if lang in LANGUAGES and value:
                    into.setdefault(lang, value)
        if c.labels:
            owner.concepts.append(c)
    return sorted((x for x in lists.values() if x.concepts),
                  key=lambda x: (x.table, [int(n) for n in x.code.split(".")]))


def _sigla(row):
    return str(row.sigla or "").strip()


def plan(skos_list, rows, languages):
    """Le proposte per una lista. ``rows``: tutte le righe di quella lista nel
    progetto, in ogni lingua; ``languages``: le lingue da importare."""
    languages = [l for l in languages if l in LANGUAGES]
    texts, by_sigla = {}, defaultdict(dict)
    several = set()                              # sigle con più termini nel progetto
    for r in rows:
        l, s = lang2(r.lingua), _sigla(r)
        texts.setdefault((l, norm(r.sigla_estesa)), r)
        if s and norm(by_sigla[s].setdefault(l, r).sigla_estesa) != norm(r.sigla_estesa):
            several.add(s)
    uses = defaultdict(int)
    for c in skos_list.concepts:
        uses[c.sigla] += 1

    found = {}
    for i, c in enumerate(skos_list.concepts):
        mine = [texts[(l, norm(t))] for l, t in c.labels.items() if (l, norm(t)) in texts]
        found[i] = (mine, next((s for s in map(_sigla, mine) if s and s not in several), None))

    taken, adding, out = set(), set(), []
    # prima le voci riconosciute: la loro sigla è quella del progetto
    for i, c in sorted(enumerate(skos_list.concepts), key=lambda ic: found[ic[0]][1] is None):
        mine, sigla = found[i]
        linked = sigla is not None
        clash = False
        if not linked:
            sigla = c.sigla
            used = by_sigla.get(sigla, {})
            if uses[sigla] > 1 or sigla in several or (mine and used):
                sigla = None
            else:
                clash = any(l in c.labels for l in used)
        wanted = {l: c.labels[l] for l in languages if l in c.labels}
        missing = {l: t for l, t in wanted.items()
                   if (l, norm(t)) not in texts and (l, norm(t)) not in adding}
        if not wanted:
            continue
        if not missing:
            out.append((i, Proposal(skos_list.table, skos_list.code, PRESENT, sigla or c.sigla, c)))
            continue
        if sigla is None or sigla in taken:
            out.append((i, Proposal(skos_list.table, skos_list.code, AMBIGUOUS, c.sigla, c)))
            continue
        taken.add(sigla)
        used = by_sigla.get(sigla, {})
        add = {l: (t, c.definitions.get(l, "")) for l, t in missing.items() if l not in used}
        replace = {l: (used[l], t, c.definitions.get(l, "")) for l, t in missing.items() if l in used}
        if clash:
            # la sigla qui è di un altro termine (o dello stesso, riscritto):
            # le altre lingue seguono solo se l'utente prende il testo della fonte
            status = DIFFERENT if replace else AMBIGUOUS
            out.append((i, Proposal(skos_list.table, skos_list.code, status, sigla, c,
                                    add if replace else {}, replace)))
            continue
        adding.update((l, norm(t)) for l, (t, _) in add.items())
        if add:
            status = TRANSLATION if linked or used else NEW
            out.append((i, Proposal(skos_list.table, skos_list.code, status, sigla, c, add)))
        if replace:
            out.append((i, Proposal(skos_list.table, skos_list.code, DIFFERENT, sigla, c, {}, replace)))
    return [p for _, p in sorted(out, key=lambda ip: ip[0])]


def apply(manager, proposals):
    """Scrive le proposte scelte in una transazione sola; (aggiunte, sostituite).
    Un testo che nel frattempo qualcuno ha scritto non si ripete."""
    from sqlalchemy import text
    from modules.utility.db_sequences import sync_sequence

    now = {}
    for p in proposals:
        if (p.table, p.code) not in now:
            now[(p.table, p.code)] = {(lang2(r.lingua), norm(r.sigla_estesa))
                                      for r in manager.thesaurus_rows(p.table, p.code)}
    added = changed = 0
    with manager.engine.begin() as conn:
        new_id = conn.execute(text(
            "SELECT COALESCE(MAX(id_thesaurus_sigle), 0) FROM pyarchinit_thesaurus_sigle")).scalar()
        for p in proposals:
            have = now[(p.table, p.code)]
            for l, (term, definition) in p.add.items():
                if (l, norm(term)) in have:
                    continue
                have.add((l, norm(term)))
                new_id += 1
                conn.execute(text(
                    "INSERT INTO pyarchinit_thesaurus_sigle (id_thesaurus_sigle, nome_tabella, sigla, "
                    "sigla_estesa, descrizione, tipologia_sigla, lingua, order_layer, hierarchy_level) "
                    "VALUES (:i, :t, :s, :e, :d, :c, :l, 0, 0)"),
                    {"i": new_id, "t": p.table, "s": p.sigla, "e": term, "d": definition,
                     "c": p.code, "l": LANGUAGES[l]})
                added += 1
            for l, (row, term, definition) in p.replace.items():
                if (l, norm(term)) in have:
                    continue
                have.add((l, norm(term)))
                conn.execute(text(
                    "UPDATE pyarchinit_thesaurus_sigle SET sigla_estesa = :e, "
                    "descrizione = CASE WHEN :d = '' THEN descrizione ELSE :d END "
                    "WHERE id_thesaurus_sigle = :i"),
                    {"e": term, "d": definition, "i": row.id_thesaurus_sigle})
                changed += 1
        sync_sequence(conn, "pyarchinit_thesaurus_sigle", "id_thesaurus_sigle")
    manager.clear_cache()
    return added, changed
