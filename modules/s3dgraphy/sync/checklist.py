# -*- coding: utf-8 -*-
"""``us_table.documentazione`` as documents of the graph, and back.

The checklist («Photographs: Yes») is a document per ticked entry, named like
the entry. s3dgraphy does it for the answers it knows (it, en, de, fr) and
drops the rest: a Spanish «Sí», a reference («Fotografie: Tav. 3»). It writes
the answer back as «Si» in every language, and reads only the documents whose
id begins with the unit's own, so an entry said by a document that several
units share was lost. Here: every answer goes, every document is read.
"""
from __future__ import annotations

import ast
import re
from collections import Counter
from typing import Any, Dict, List, Tuple

#: the answer, and the entries that tell the language: the US form's lists,
#: thesaurus 2.19 and the example database.
_LANGUAGES = {
    "it": ("Si", "Fotografie Fotografia Planimetrie Pianta Sezioni Sezione Diapositive Fotopiano "
                 "Prospetto ICCD-Piante ICCD-Piante-Sezioni ICCD-Sezioni ICCD-Prospetti ICCD-Foto"),
    "en": ("Yes", "Photographs Photograph Photo Plans Plan Maps Sections Section Slides Photoplans "
                  "Elevations Elevation"),
    "de": ("Ja", "Fotografien Fotografie Foto Pläne Plan Pflanzen Schnitte Sektionen Profil Dias "
                 "Fotopläne Ansicht Prospekte"),
    "es": ("Sí", "Fotografías Fotografía Planimetrías Planta Secciones Sección Diapositivas "
                 "Fotoplanos Alzado"),
    "fr": ("Oui", "Photographies Photographie Plans Plan Coupes Coupe Diapositives Photoplans Élévation"),
    "ar": ("نعم", "صور_فوتوغرافية صورة_فوتوغرافية مخططات مسقط_أفقي مقاطع مقطع شرائح "
                  "مخططات_فوتوغرافية واجهة"),
    "ca": ("Sí", "Fotografies Fotografia Planimetries Planta Seccions Secció Diapositives "
                 "Fotoplànols Alçat"),
    "ro": ("Da", "Fotografii Fotografie Planimetrii Plan Secțiuni Secțiune Diapozitive "
                 "Fotoplanuri Elevație"),
    "pt": ("Sim", "Fotografias Fotografia Planimetrias Planta Secções Corte Diapositivos "
                  "Fotoplanos Alçado"),
    "el": ("Ναι", "Φωτογραφίες Φωτογραφία Κατόψεις Κάτοψη Τομές Τομή Διαφάνειες Φωτοσχέδια Όψη"),
    "pl": ("Tak", "Fotografie Zdjęcie Plany Plan Przekroje Przekrój Slajdy Fotoplany Widok"),
}
_ENTRIES = {lang: frozenset(w.replace("_", " ").casefold() for w in words.split())
            for lang, (_yes, words) in _LANGUAGES.items()}


def pairs(value: Any) -> List[List[str]]:
    """The rows of the column, ``[]`` when it is empty or cannot be read."""
    if isinstance(value, str):
        try:
            value = ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return []
    return [[str(c) for c in row] for row in value or [] if isinstance(row, (list, tuple)) and row] \
        if isinstance(value, (list, tuple)) else []


_TICKED = {"si", "sì", "y", "true", "1", "x"} | {yes.casefold() for yes, _w in _LANGUAGES.values()}
#: how s3dgraphy describes the document of a ticked entry
_PRESENT = "pyArchInit documentation present: "


def ticked(answer: str) -> bool:
    return answer.strip().casefold() in _TICKED


def _slug(text: str) -> str:
    """s3dgraphy's own slug, else (Greek, Arabic) one with the letters."""
    return (re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
            or re.sub(r"\W+", "_", text.lower()).strip("_"))


def write_documents(graph) -> int:
    """The checklists still in ``data``, as documents of their units: the id
    and the description s3dgraphy gives them, or the reference when the answer
    is not a plain yes. Returns how many units had one."""
    from s3dgraphy.nodes.document_node import DocumentNode
    from s3dgraphy.nodes.stratigraphic_node import StratigraphicNode
    done = 0
    for node in list(getattr(graph, "nodes", None) or []):
        if not isinstance(node, StratigraphicNode):
            continue
        bags = [b for b in (getattr(node, "data", None), getattr(node, "attributes", None))
                if isinstance(b, dict) and b.get("documentazione")]
        rows = [(r[0].strip(), (r[1] if len(r) > 1 else "").strip())
                for r in pairs(bags[0]["documentazione"])] if bags else []
        rows = [(entry, answer) for entry, answer in rows if entry and answer]
        if not rows:
            continue
        for entry, answer in rows:
            plain = ticked(answer)
            doc_id = f"{node.node_id}_doc_{_slug(entry)}" + ("" if plain else "_" + _slug(answer))
            if graph.find_node_by_id(doc_id) is None:
                graph.add_node(DocumentNode(
                    node_id=doc_id, name=entry,
                    description=_PRESENT + entry if plain else answer,
                    content_nature="2d_object"))
            edge_id = f"{node.node_id}_has_documentation_{doc_id}"
            if graph.find_edge_by_id(edge_id) is None:
                graph.add_edge(edge_id, node.node_id, doc_id, "has_documentation")
        for bag in bags:
            bag.pop("documentazione", None)
        done += 1
    return done


def entries_of(graph) -> Dict[str, List[Tuple[str, str]]]:
    """``{unit id: [(entry, reference or "")]}``, from the shared documents too."""
    documents = {}
    for n in getattr(graph, "nodes", None) or []:
        if getattr(n, "node_type", None) == "document" and "_doc_" in str(n.node_id):
            said = str(getattr(n, "description", "") or "").strip()
            own_words = said.startswith("pyArchInit documentation") or said == str(n.name)
            documents[str(n.node_id)] = (str(getattr(n, "name", "") or "").strip(),
                                         "" if own_words else said)
    out: Dict[str, List[Tuple[str, str]]] = {}
    for edge in getattr(graph, "edges", None) or []:
        entry = documents.get(str(edge.edge_target))
        if entry and entry[0] and edge.edge_type == "has_documentation":
            found = out.setdefault(str(edge.edge_source), [])
            if entry not in found:
                found.append(entry)
    return out


def yes_of(entries) -> str:
    """How the language of these entries (a whole site's) says yes; «Si» when
    none is known."""
    known = Counter()
    for entry, n in Counter(e.casefold() for e in entries).items():
        for lang, words in _ENTRIES.items():
            if entry in words:
                known[lang] += n
    return _LANGUAGES[known.most_common(1)[0][0]][0] if known else "Si"


def checklists(graph) -> Dict[str, str]:
    """``{unit id: value of the column}``."""
    found = entries_of(graph)
    yes = yes_of(e for entries in found.values() for e, _ref in entries)
    return {unit: str([[e, ref or yes] for e, ref in entries]) for unit, entries in found.items()}


def keep_answers(new: Any, old: Any) -> Any:
    """``new`` with the yes and the order the record already has: the graph
    says that an entry is ticked, not how the record writes it."""
    before = pairs(old)
    if not before or not pairs(new):
        return new
    rows = []
    for row in pairs(new):
        same = next((b for b in before if b == row or (
            b[0] == row[0] and ticked(b[-1]) and ticked(row[-1]))), None)
        rows.append((before.index(same) if same else len(before), same or row))
    return str([row for _i, row in sorted(rows, key=lambda r: r[0])])
