"""pyArchInit's layer over the s3dgraphy ↔ SQL sync library.

The backend-agnostic (SQLite + PostgreSQL via SQLAlchemy) bridge
between s3dgraphy Graph objects and the relational tables used to live
here; it moved into the library as ``s3dgraphy.sync`` in s3dgraphy
1.6.0, after a Qt/QGIS decoupling pass (zalmoxes-laran/s3Dgraphy#10,
PR #11, merged 2026-06-03). This package re-exports the library's
public surface next to the pyArchInit modules listed below.

pyArchInit-local note
---------------------
One bridge (A5, spec 2026-10-07): the 20 modules measured identical or
reconciled now come ONLY from the library (``s3dgraphy.sync.*``;
``rapporti`` lives at ``s3dgraphy.rapporti``), and every caller imports
them there. This package holds just the pyArchInit layer:
``graph_projector`` (thin wrapper over the library's projector),
``graph_ingestor`` (synthetic guard, cross-site copy, node_uuid
identity, PG sequence resync — upstream candidates),
``continuity_generator``, ``paradata_edge_resolver``,
``vocab_provider`` (Qt-aware) and the continuity vocabulary below.

Public surface
==============

Vocabulary (Phase 1):
    VocabProviderCore, vocab dataclasses (EdgeType, Family,
    ParadataType, UnitType, VisualRule, VocabularyVersion)

DB handle (PG-Compat Foundation):
    DbHandle + exception hierarchy

Ingestion (GraphIngestor, the s3dgraphy ↔ SQL writer):
    GraphIngestor, IngestResult, ConflictRecord, ConflictResolution
    ConflictResolver
    YedOverrideResult, register_yed_override_hook,
    clear_yed_override_hook (Qt/GUI hook — host registers, library
    never imports Qt itself)

Projection (Graph ← SQL):
    GraphProjector, GroupProjector

Vocabulary (Qt — pyArchInit-local):
    get_vocab_provider (lazy Qt-aware singleton; not in upstream)

Errors:
    GraphSyncError, GraphIngestError, CycleDetectedError,
    SchemaMismatchError, UnknownUnitaTipoError, SiteMismatchError,
    MissingEpochError

Workspace configuration
-----------------------
The library's ``s3dgraphy.sync._workspace._resolve_workspace_root()``
reads only the ``PYARCHINIT_WORKSPACE_DIR`` env var and otherwise falls
back to the pyArchInit-4 folder ``~/pyarchinit/pyarchinit_DB_folder``
(no QSettings tier: the library stays Qt-free). pyArchInit therefore
always seeds the variable: the root ``__init__.py`` defaults it to the
data home (``~/pyarchinit_5/pyarchinit_DB_folder``), ``initGui`` copies
the QSettings override, and the config dialog re-mirrors it through
``modules.utility.pyarchinit_home.mirror_workspace`` — see
``modules/s3dgraphy/sync/README.md`` for the canonical wiring.

Dependency note
---------------
This subpackage requires SQLAlchemy 2.x. Install via the [sync]
extras::

    pip install s3dgraphy[sync]              # SQLite-only ingestion
    pip install s3dgraphy[sync,postgres]     # + Postgres backend

A friendly ``ImportError`` is raised on first use if SQLAlchemy is
missing.
"""
from __future__ import annotations

# Continuity vocabulary (Genera continuita, 2026-06-11): pyArchInit-only
# labels the library's rapporti does not carry (upstream candidate). They
# are grafted onto the library's rapporti modules, and registered into the
# SHARED shorthand dict so parse_rapporti recognises them everywhere.
CONTINUITY_LABELS: dict = {
    "it": ("Continuità successiva a", "Continuità precedente a"),
    "en": ("Subsequent continuity of", "Prior continuity of"),
    "de": ("Nachfolgende Kontinuität von", "Vorherige Kontinuität von"),
    "es": ("Continuidad posterior a", "Continuidad anterior a"),
    "fr": ("Continuité postérieure à", "Continuité antérieure à"),
    "pt": ("Continuidade posterior a", "Continuidade anterior a"),
    "ca": ("Continuïtat posterior a", "Continuïtat anterior a"),
    "ro": ("Continuitate ulterioară a", "Continuitate anterioară a"),
    "ar": ("استمرارية لاحقة لـ", "استمرارية سابقة لـ"),
    "el": ("Μεταγενέστερη συνέχεια του", "Προγενέστερη συνέχεια του"),
    "pl": ("Ciągłość późniejsza wobec", "Ciągłość wcześniejsza wobec"),
}


def continuity_label(lang: str, direction: str) -> str:
    """Return the continuity label for *lang* ('forward'|'reverse').
    Falls back to Italian for unknown languages."""
    pair = CONTINUITY_LABELS.get((lang or "it")[:2], CONTINUITY_LABELS["it"])
    return pair[0] if direction == "forward" else pair[1]


import s3dgraphy.rapporti as _rapporti
import s3dgraphy.sync.rapporti as _sync_rapporti
for _mod in (_rapporti, _sync_rapporti):
    _mod.CONTINUITY_LABELS = CONTINUITY_LABELS
    _mod.continuity_label = continuity_label
for _fwd, _rev in CONTINUITY_LABELS.values():
    _rapporti.RAPPORTI_SHORTHAND.setdefault(_fwd, ("is_after", False))
    _rapporti.RAPPORTI_SHORTHAND.setdefault(_fwd.lower(), ("is_after", False))
    _rapporti.RAPPORTI_SHORTHAND.setdefault(_rev, ("is_after", True))
    _rapporti.RAPPORTI_SHORTHAND.setdefault(_rev.lower(), ("is_after", True))

# Polish (pl, 11th pyArchInit language, Dec 2026): the library's table of
# relationship words (``_REL_TERMS_BY_LANG``) knows ten languages. Until
# upstream carries Polish too (upstream candidate), the words the Polish
# Scheda US writes — same indices, same order as the other languages, see
# ``modules/utility/pyarchinit_i18n_stratigraphic.RELATIONSHIPS`` — are
# grafted here so parse_rapporti and the inverse lookup recognise them.
POLISH_REL_TERMS = (
    "Równy", "Wiąże się z", "Przykrywa", "Przykryty przez",
    "Wypełnia", "Wypełniony przez", "Przecina", "Przecięty przez",
    "Opiera się o", "Jest oparty przez",
) + tuple(CONTINUITY_LABELS["pl"])


def _graft_polish_terms(rapporti_mod) -> None:
    terms_by_lang = getattr(rapporti_mod, "_REL_TERMS_BY_LANG", None)
    index_edge = getattr(rapporti_mod, "_REL_INDEX_EDGE_TYPE", None)
    if not (isinstance(terms_by_lang, dict) and index_edge):
        return
    terms_by_lang.setdefault("pl", POLISH_REL_TERMS[:len(index_edge)])
    for i, term in enumerate(terms_by_lang["pl"][:len(index_edge)]):
        rapporti_mod.RAPPORTI_TO_EDGE_TYPE.setdefault(term.lower(), index_edge[i])


def _graft_corrected_terms(rapporti_mod) -> None:
    """Spanish «Se le apoya» and Catalan «Es recolza en» / «Se li recolza»
    (15 Dec 2026, were «Le se apoya», «S’recolza en», «Li es recolza»; see
    ``pyarchinit_i18n_stratigraphic.LEGACY_RELATIONSHIPS``) into the library
    loaded now, until upstream carries them (upstream candidate): the
    current words become the voices the ingestor writes in a Spanish /
    Catalan row, and BOTH spellings parse to the same edge type, so a record
    with the old word and one with the new give the same graph (a room
    sees no difference). The old keys of ``RAPPORTI_TO_EDGE_TYPE`` are kept.
    Idempotent."""
    terms_by_lang = getattr(rapporti_mod, "_REL_TERMS_BY_LANG", None)
    index_edge = getattr(rapporti_mod, "_REL_INDEX_EDGE_TYPE", None)
    to_edge = getattr(rapporti_mod, "RAPPORTI_TO_EDGE_TYPE", None)
    if not (isinstance(terms_by_lang, dict) and index_edge and isinstance(to_edge, dict)):
        return
    try:
        from ...utility.pyarchinit_i18n_stratigraphic import (
            LEGACY_RELATIONSHIPS, RELATIONSHIPS)
    except Exception:                               # noqa: BLE001
        try:
            from modules.utility.pyarchinit_i18n_stratigraphic import (
                LEGACY_RELATIONSHIPS, RELATIONSHIPS)
        except Exception:                           # noqa: BLE001
            return
    for lang, by_index in LEGACY_RELATIONSHIPS.items():
        terms = terms_by_lang.get(lang)
        if not terms:
            continue
        terms = list(terms)
        for index, olds in by_index.items():
            if index >= len(terms) or index >= len(index_edge):
                continue
            new = RELATIONSHIPS[lang][index]
            edge = index_edge[index]
            for old in olds:
                to_edge.setdefault(old.lower(), edge)
            to_edge.setdefault(new.lower(), edge)
            terms[index] = new
        terms_by_lang[lang] = tuple(terms)


def _graft_polish_unit_codes(rapporti_mod) -> None:
    """Polish unit codes JS / JSM (``UNIT_TYPE_ABBREV['pl']``) next to the
    other languages' SU / SE / UE / ΣΜ … in the library's tables, until
    upstream carries them (upstream candidate): canonical form, the gating
    set, the name-prefix regex and the masonry kind."""
    extra = {"JS": "US", "JSM": "USM"}
    table = getattr(rapporti_mod, "UNITA_TIPO_CANONICAL", None)
    if not isinstance(table, dict):
        return
    for code, canonical in extra.items():
        table.setdefault(code, canonical)
    canonical_set = frozenset(table)
    rapporti_mod.CANONICAL_UNIT_TYPES = canonical_set
    from sys import modules as loaded_modules
    if "s3dgraphy.sync.graph_ingestor" not in loaded_modules:
        try:
            import s3dgraphy.sync.graph_ingestor  # noqa: F401
        except Exception:                           # noqa: BLE001
            pass
    ingestor = loaded_modules.get("s3dgraphy.sync.graph_ingestor")
    if ingestor is not None and hasattr(ingestor, "_CANONICAL_UNIT_TYPES"):
        ingestor._CANONICAL_UNIT_TYPES = canonical_set
    # the language a row's relations are said in, when the row has none yet:
    # read from its unit code (SU → en, UE → es …; JS / JSM → pl). Without
    # it a Polish row pulled from a room got «Copre».
    lang_of_code = getattr(ingestor, "_LANG_OF_CODE", None)
    if isinstance(lang_of_code, dict):
        lang_of_code.setdefault("JS", "pl")
        lang_of_code.setdefault("JSM", "pl")
    pattern = getattr(rapporti_mod, "_US_PREFIX_PATTERN", None)
    if pattern is not None and "JSM|JS|" not in pattern.pattern \
            and "UEM|USZ|" in pattern.pattern:
        import re as _re
        rapporti_mod._US_PREFIX_PATTERN = _re.compile(
            pattern.pattern.replace("UEM|USZ|", "JSM|UEM|USZ|", 1)
            .replace("US|SU|SE", "US|SU|SE|JS", 1), pattern.flags)
    # s3dgraphy.sync.rapporti copies the names of s3dgraphy.rapporti at
    # import: the two names rebound above must follow there too
    shim = loaded_modules.get("s3dgraphy.sync.rapporti")
    if shim is not None and shim is not rapporti_mod:
        shim.CANONICAL_UNIT_TYPES = rapporti_mod.CANONICAL_UNIT_TYPES
        if hasattr(rapporti_mod, "_US_PREFIX_PATTERN"):
            shim._US_PREFIX_PATTERN = rapporti_mod._US_PREFIX_PATTERN
    try:
        from s3dgraphy.nodes import stratigraphic_node as _sn
        masonry = getattr(_sn, "MASONRY", None)
        codes = _sn.KIND_TYPE_CODES.get(masonry)
        if codes is not None and "JSM" not in codes:
            _sn.KIND_TYPE_CODES[masonry] = tuple(codes) + ("JSM",)
            _sn.KIND_OF_CODE["JSM"] = masonry
        from s3dgraphy.utils import utils as _ut
        if hasattr(_ut, "MASONRY_TYPE_CODES"):
            _ut.MASONRY_TYPE_CODES = frozenset(_sn.KIND_TYPE_CODES[masonry])
        if hasattr(_ut, "KIND_OF_CODE") and _ut.KIND_OF_CODE is not _sn.KIND_OF_CODE:
            _ut.KIND_OF_CODE.setdefault("JSM", masonry)
    except Exception:                               # noqa: BLE001 — older library
        pass


def graft_polish() -> None:
    """Polish relationship words and unit codes into the s3dgraphy library
    loaded NOW (idempotent). Run at import; call it again after anything
    reloads s3dgraphy (the test suite purges and re-imports it)."""
    try:
        import s3dgraphy.rapporti as rapporti_mod
    except Exception:                               # noqa: BLE001
        return
    _graft_polish_terms(rapporti_mod)
    _graft_polish_unit_codes(rapporti_mod)
    _graft_corrected_terms(rapporti_mod)


graft_polish()
del _rapporti, _sync_rapporti, _fwd, _rev, _mod


# Lazy SQLAlchemy probe with a friendly error — happens on package
# import; users who don't touch s3dgraphy.sync pay nothing.
try:
    import sqlalchemy as _sa  # noqa: F401
except ImportError as _e:  # pragma: no cover
    raise ImportError(
        "s3dgraphy.sync requires SQLAlchemy. Install via:\n"
        "    pip install s3dgraphy[sync]\n"
        "(add [postgres] extra for the PostgreSQL backend)"
    ) from _e

from s3dgraphy.sync._db_handle import (
    DbHandle,
    DbHandleError,
    PgConnectionError,
    UnsupportedBackendError,
)
from s3dgraphy.sync.conflict_resolver import ConflictResolver
from .graph_ingestor import (
    CycleDetectedError,
    GraphIngestError,
    GraphIngestor,
    GraphSyncError,
    MissingEpochError,
    SchemaMismatchError,
    SiteMismatchError,
    UnknownUnitaTipoError,
    YedOverrideResult,
    clear_yed_override_hook,
    register_yed_override_hook,
)
from .graph_projector import GraphProjector
from s3dgraphy.sync.ingest_result import ConflictRecord, ConflictResolution, IngestResult
from s3dgraphy.sync.vocab_provider_core import VocabProviderCore
from s3dgraphy.sync.vocab_types import (
    EdgeType,
    Family,
    ParadataType,
    UnitType,
    VisualRule,
    VocabularyVersion,
)

__all__ = [
    # Vocabulary
    "VocabProviderCore",
    "EdgeType",
    "Family",
    "ParadataType",
    "UnitType",
    "VisualRule",
    "VocabularyVersion",
    # DB handle
    "DbHandle",
    "DbHandleError",
    "PgConnectionError",
    "UnsupportedBackendError",
    # Ingestion
    "GraphIngestor",
    "IngestResult",
    "ConflictRecord",
    "ConflictResolution",
    "ConflictResolver",
    # yEd override hook
    "YedOverrideResult",
    "register_yed_override_hook",
    "clear_yed_override_hook",
    # Projection
    "GraphProjector",
    # Vocabulary (Qt — pyArchInit-local)
    "get_vocab_provider",
    # Errors
    "GraphSyncError",
    "GraphIngestError",
    "CycleDetectedError",
    "SchemaMismatchError",
    "UnknownUnitaTipoError",
    "SiteMismatchError",
    "MissingEpochError",
]


# ---------------------------------------------------------------------------
# pyArchInit-local: Qt-aware vocabulary provider.
#
# The Qt wrapper (VocabProvider) lives in vocab_provider.py and is NOT part
# of upstream s3dgraphy.sync. It is imported lazily on first call so that
# pure-Python callers (tests, scripts, headless CLI) never pull Qt in at
# package-import time. ~7 pyArchInit call sites do
# ``from modules.s3dgraphy.sync import get_vocab_provider``.
# ---------------------------------------------------------------------------
def get_vocab_provider():
    """Return a process-wide Qt-aware VocabProvider singleton."""
    from .vocab_provider import get_default_provider
    return get_default_provider()
