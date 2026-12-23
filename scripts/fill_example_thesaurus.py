#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Riempie il thesaurus del DATABASE D'ESEMPIO nelle 11 lingue.

    python3 scripts/fill_example_thesaurus.py [resources/dbfiles/pyarchinit_db.sqlite]

Aggiunge le liste d'esempio che in una lingua mancano del tutto, con la sigla
che la stessa voce ha già lì; ripetibile. È il solo posto da cui quelle voci
entrano in un database: il plugin non le scrive mai da sé.
"""
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from modules.db.thesaurus_example import entries_missing_in  # noqa: E402

DEFAULT = ROOT / "resources" / "dbfiles" / "pyarchinit_db.sqlite"


def fill(path):
    conn = sqlite3.connect(str(path))
    try:
        rows = conn.execute("SELECT nome_tabella, tipologia_sigla, sigla, sigla_estesa, lingua "
                            "FROM pyarchinit_thesaurus_sigle").fetchall()
        missing = entries_missing_in(rows)
        conn.executemany(
            "INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, "
            "descrizione, tipologia_sigla, lingua) VALUES (?, ?, ?, ?, ?, ?)", missing)
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        return len(missing)
    finally:
        conn.close()


if __name__ == "__main__":
    print(fill(sys.argv[1] if len(sys.argv) > 1 else DEFAULT), "voci aggiunte")
