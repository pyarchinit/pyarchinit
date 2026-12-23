#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Toglie da un database le voci d'esempio che la 5.30.0 e la 5.31.0 ci
scrivevano da sole (dalla 5.32.0 il plugin non ne scrive più).

    python3 scripts/remove_example_thesaurus.py <file.sqlite | postgresql://…>
    python3 scripts/remove_example_thesaurus.py <…> --lingue pl,ro,pt,el --esegui

Senza ``--esegui`` conta soltanto. Tocca solo le righe identiche al catalogo
(tabella, codice, testo e descrizione) nelle lingue indicate: una voce
scritta o cambiata dal progetto resta. Prima fare una copia del database.
"""
import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from modules.db.thesaurus_example import catalogue, lang2  # noqa: E402


def example_ids(rows):
    """{lingua: [id]} delle righe identiche al catalogo."""
    noti = {(v[0], v[4], v[2], v[3] or "", l)
            for lingue in catalogue().values() for l, voci in lingue.items() for _, v in voci}
    out = {}
    for i, t, c, s, e, d, l in rows:
        if (t, c, e, d or "", lang2(l)) in noti:
            out.setdefault(lang2(l), []).append(i)
    return out


def run(url, lingue=(), esegui=False):
    import sqlalchemy as sa
    if "://" not in url:
        if not Path(url).is_file():
            raise SystemExit("file non trovato: %s" % url)
        url = "sqlite:///" + url
    eng = sa.create_engine(url)
    try:
        with eng.begin() as c:
            rows = c.execute(sa.text(
                "SELECT id_thesaurus_sigle, nome_tabella, tipologia_sigla, sigla, sigla_estesa, "
                "descrizione, lingua FROM pyarchinit_thesaurus_sigle")).fetchall()
            trovate = example_ids(rows)
            tolte = 0
            if esegui:
                for l in lingue:
                    for i in trovate.get(l, ()):
                        c.execute(sa.text("DELETE FROM pyarchinit_thesaurus_sigle "
                                          "WHERE id_thesaurus_sigle = :i"), {"i": i})
                        tolte += 1
        return Counter({l: len(v) for l, v in trovate.items()}), Counter(
            lang2(r[6]) for r in rows), tolte
    finally:
        eng.dispose()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("database")
    ap.add_argument("--lingue", default="", help="due lettere separate da virgola: pl,ro,pt")
    ap.add_argument("--esegui", action="store_true")
    a = ap.parse_args()
    lingue = [lang2(x) for x in a.lingue.split(",") if x.strip()]
    if a.esegui and not lingue:
        ap.error("con --esegui servono le --lingue da togliere")
    esempio, tutte, tolte = run(a.database, lingue, a.esegui)
    for l in sorted(tutte):
        print("%-3s %5d voci, %5d d'esempio" % (l, tutte[l], esempio[l]))
    print("tolte:", tolte if a.esegui else "nessuna (solo conteggio)")
