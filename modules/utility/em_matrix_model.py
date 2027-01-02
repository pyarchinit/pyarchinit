"""Quello che serve per disegnare la matrice, letto da un em.json.

Il pannello della matrice parte dal **file**, non dal grafo in memoria:
così quello che l'archeologo vede dentro QGIS è esattamente quello che
viaggia nell'em.json e che aprirebbe EMStudio. Se il file è sbagliato si
vede subito, invece di scoprirlo altrove.

Forma e colori di ogni tipo di nodo vengono dalle regole visive della
libreria (``ext_libs/s3dgraphy/JSON_config/em_visual_rules.json``), che
sono la simbologia canonica dell'Extended Matrix: una tabella nostra
prima o poi divergerebbe da quella di EMStudio.

Questo modulo non importa Qt: si prova headless, e la vista disegna
quello che l'impaginatore decide a partire da qui.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .em_matrix_glyphs import rules_path

#: I tipi di arco che sono rapporti stratigrafici, cioè le frecce della
#: matrice. Tutto il resto (proprietà, documentazione, aree, autori,
#: epoche) descrive l'unità, non la sua posizione nella sequenza.
STRATIGRAPHIC_KINDS = frozenset({
    "overlies", "covers", "cuts", "fills", "abuts", "leans_on",
    "is_after", "equals", "bonded_to", "has_same_time",
    "is_physically_equal_to", "is_bonded_to", "generic_connection",
    "extracted_from", "combines", "has_data_provenance", "contrasts_with",
    "changed_from", "has_property",
})

#: I rapporti dei paradati: non dicono chi sta sopra, dicono da dove
#: viene un dato. Si disegnano con la linea della libreria — mai piena —
#: così non si confondono con una sovrapposizione (Enzo, 12 ottobre 2026:
#: «property, combinar, extractor e doc dovrebbero avere archi dot line»).
PARADATA_KINDS = frozenset({
    "extracted_from", "combines", "has_data_provenance", "has_property",
    "generic_connection", "contrasts_with", "changed_from",
})

#: I nodi dei paradati: un arco che ne tocca uno è un arco di paradati,
#: qualunque sia il suo tipo.
PARADATA_NODE_TYPES = frozenset({"document", "extractor", "combiner",
                                 "property"})

#: Il taglio: la linea punteggiata verde. Nel file delle regole non c'è uno
#: stile per `cuts`; questo è nostro, e vale in tutte le lingue perché
#: guarda il tipo dell'arco e non la definizione stratigrafica.
CUT_KIND = "cuts"
CUT_COLOR = "#2F8F4E"

#: Il bordo di una muratura: il tipo del nodo è «US» per tutte le unità
#: della scheda, e a distinguerle è `data.unita_tipo` — USM in italiano,
#: WSU, MSE, UEM, USZ, ΤΣΜ, JSM nelle altre lingue.
USM_BORDER = "#7A4B1D"

#: L'arco che dice in quale epoca è nata l'unità.
FIRST_EPOCH_KIND = "has_first_epoch"

#: L'arco che dice in quali altre epoche l'unità vive ancora.
SURVIVE_EPOCH_KIND = "survive_in_epoch"

#: Il tipo del nodo di continuità nel file delle regole.
CONTINUITY_TYPE = "BR"

#: I nostri ``node_type`` contro le sigle di em_visual_rules.json.
_STYLE_ALIASES = {
    "document": "DOC", "extractor": "EXT", "combiner": "COMB",
    "property": "PROP", "EpochNode": "EP", "author": "AUTH",
    "geo_position": "GEO",
}

#: I tipi che non sono unità da disegnare come caselle della matrice.
_NOT_A_UNIT = frozenset({
    "EpochNode", "LocationNodeGroup", "ActivityNodeGroup",
    "ParadataNodeGroup", "TimeBranchNodeGroup",
    "RepresentationModelNodeGroup", "geo_position", "author", "GraphNode",
    # La narrativa e l'autore AI che la scrive (2026-10-12): reggono il
    # racconto, non la sequenza.
    "narrative", "author_ai",
})

#: Gli estrattori che registrano i prompt della narrativa: con
#: `extracted_from` verso i documenti sarebbero disegnati come paradati.
_PROMPT_EXTRACTOR_PREFIX = "EXT.prompt."


@dataclass(frozen=True)
class Style:
    """Come si disegna un tipo di nodo."""
    shape: str
    fill: str
    stroke: str
    dash: str = "solid"
    width: float = 2.0


#: Quando il tipo non è in tabella: un rettangolo neutro, mai un'eccezione.
_FALLBACK = Style(shape="rectangle", fill="#FFFFFF", stroke="#8C8C8C")

_RULES_CACHE: Dict[str, Style] = {}


def _load_rules() -> Dict[str, Style]:
    if _RULES_CACHE:
        return _RULES_CACHE
    try:
        raw = json.loads(rules_path().read_text(encoding="utf-8"))
        styles = raw.get("node_styles") or {}
    except Exception:                               # noqa: BLE001
        styles = {}                                 # senza regole si disegna lo stesso
    for tipo, blocco in styles.items():
        s = (blocco or {}).get("style") or {}
        if not s.get("shape"):
            continue
        _RULES_CACHE[tipo] = Style(
            shape=str(s.get("shape")),
            fill=str(s.get("fill_color") or _FALLBACK.fill),
            stroke=str(s.get("border_color") or _FALLBACK.stroke),
            dash=str(s.get("border_style") or "solid"),
            width=float(s.get("border_width") or 2.0),
        )
    return _RULES_CACHE


def style_for(node_type: str) -> Style:
    """Forma e colori del tipo, o il ripiego neutro se non si sa."""
    rules = _load_rules()
    chiave = _STYLE_ALIASES.get(node_type, node_type)
    return rules.get(chiave) or rules.get(node_type) or _FALLBACK


@dataclass(frozen=True)
class EdgeStyle:
    """Come si disegna un tipo di arco, dal file delle regole."""
    color: str
    line: str = "solid"
    width: float = 1.4


_EDGE_RULES_CACHE: Dict[str, EdgeStyle] = {}


def _load_edge_rules() -> Dict[str, EdgeStyle]:
    if _EDGE_RULES_CACHE:
        return _EDGE_RULES_CACHE
    try:
        raw = json.loads(rules_path().read_text(encoding="utf-8"))
        stili = raw.get("edge_style") or {}
    except Exception:                               # noqa: BLE001
        stili = {}
    for tipo, blocco in stili.items():
        s = (blocco or {}).get("style") or {}
        if not s.get("color"):
            continue
        _EDGE_RULES_CACHE[tipo] = EdgeStyle(
            color=str(s.get("color")),
            line=str(s.get("line_style") or "solid"),
            width=float(s.get("width") or 1.4))
    return _EDGE_RULES_CACHE


def edge_style_for(kind: str) -> Optional[EdgeStyle]:
    """Lo stile che la libreria dichiara per questo tipo di arco, se c'è."""
    return _load_edge_rules().get(kind)


def _wall_abbrevs() -> frozenset:
    try:
        from .pyarchinit_i18n_stratigraphic import ALL_USM_ABBREVS
        return frozenset(ALL_USM_ABBREVS)
    except Exception:                               # noqa: BLE001
        return frozenset({"USM"})


def is_wall_unit(data: Dict[str, Any]) -> bool:
    """La riga è una muratura? Lo dice `unita_tipo` della scheda."""
    sigla = str((data or {}).get("unita_tipo") or "").strip()
    return bool(sigla) and sigla in _wall_abbrevs()


@dataclass(frozen=True)
class Unit:
    node_id: str
    label: str
    node_type: str
    epoch_id: Optional[str]
    description: str = ""
    data: Dict[str, Any] = field(default_factory=dict)
    #: L'unità non è fra quelle che si stanno guardando: sta nel disegno
    #: solo perché un rapporto la cita, e si disegna sbiadita. Senza di
    #: lei il rapporto sparirebbe e la sequenza sembrerebbe rotta;
    #: disegnata come le altre, sembrerebbe visibile sulla mappa.
    dimmed: bool = False

    @property
    def style(self) -> Style:
        base = style_for(self.node_type)
        if is_wall_unit(self.data):
            # Stessa casella della US, bordo bruno: muratura.
            return Style(shape=base.shape, fill=base.fill, stroke=USM_BORDER,
                         dash=base.dash, width=base.width)
        return base


@dataclass(frozen=True)
class Epoch:
    node_id: str
    name: str
    start: float
    end: float
    color: str = "#F5F5F5"


@dataclass(frozen=True)
class Relation:
    source: str
    target: str
    kind: str


@dataclass
class MatrixModel:
    units: List[Unit]
    epochs: List[Epoch]
    relations: List[Relation]
    title: str = ""
    warnings: List[str] = field(default_factory=list)

    def unit_by_id(self) -> Dict[str, Unit]:
        return {u.node_id: u for u in self.units}


def summary_text(model: "MatrixModel") -> str:
    """«114 unità · 739 paradati · 3 epoche · 90 rapporti»: le unità e i
    paradati a parte, e i rapporti fra unità — quelli dei paradati stanno
    nei loro gruppi (17 ottobre 2026: TempluMare diceva «853 unità · 1072
    rapporti»). Senza paradati la riga di sempre."""
    paradati = {u.node_id for u in model.units if u.node_type in PARADATA_NODE_TYPES}
    unita = len(model.units) - len(paradati)
    rapporti = sum(1 for r in model.relations
                   if r.source not in paradati and r.target not in paradati)
    if paradati:
        return "%d unità · %d paradati · %d epoche · %d rapporti" % (
            unita, len(paradati), len(model.epochs), rapporti)
    return "%d unità · %d epoche · %d rapporti" % (unita, len(model.epochs), rapporti)


def _ends(edge) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    return (edge.get("source") or edge.get("edge_source"),
            edge.get("target") or edge.get("edge_target"),
            edge.get("type") or edge.get("edge_type"))


def read_em_json(source) -> MatrixModel:
    """Il modello della matrice da un em.json (percorso o dizionario).

    Solleva ``ValueError`` se il file non si legge o non è un em.json:
    chi chiama lo dice all'utente in una frase.
    """
    if isinstance(source, dict):
        raw = source
        titolo = ""
    else:
        percorso = Path(source)
        try:
            raw = json.loads(percorso.read_text(encoding="utf-8"))
        except Exception as e:                      # noqa: BLE001
            raise ValueError(
                "«%s» non si legge come em.json: %s" % (percorso.name, e)
            ) from e
        titolo = percorso.stem
    grafi = raw.get("graphs") if isinstance(raw, dict) else None
    if not isinstance(grafi, dict) or not grafi:
        raise ValueError("Il file non è un em.json: manca la sezione «graphs».")
    avvisi: List[str] = []
    attivo = raw.get("active_graph_id")
    nome_grafo = attivo if attivo in grafi else sorted(grafi)[0]
    if attivo and attivo not in grafi:
        # Disegnare un grafo col nome di un altro è peggio che dirlo.
        avvisi.append(
            "Il file indica «%s» come grafo attivo, ma non c'è: disegno «%s»."
            % (attivo, nome_grafo))
    for nome, g in grafi.items():
        if not isinstance(g, dict):
            raise ValueError(
                "Il grafo «%s» non è leggibile: non è una sezione em.json."
                % nome)

    # Un file può portare **più grafi**: è il caso dell'esportazione per
    # saggi, dove ogni saggio è un grafo e i rapporti che escono dal
    # saggio viaggiano in `links`. La matrice li unisce tutti: disegnarne
    # uno solo vorrebbe dire mostrare un quarto dello scavo senza dirlo,
    # e la stratigrafia non si legge a pezzi.
    nodi, archi = [], []
    visti = set()
    for nome in sorted(grafi):
        grafo = grafi[nome]
        for n in (grafo.get("nodes") or []):
            chiave = n.get("id") if isinstance(n, dict) else None
            if chiave is not None and chiave in visti:
                continue
            if chiave is not None:
                visti.add(chiave)
            nodi.append(n)
        archi.extend(grafo.get("edges") or [])
        # Un `link` è un rapporto che esce dal saggio: la sua destinazione
        # è `{"graph_id": …, "node_id": …}`, e dentro la matrice unita
        # quel nodo c'è, quindi diventa un arco come gli altri.
        for collegamento in (grafo.get("links") or []):
            if not isinstance(collegamento, dict):
                continue
            destinazione = collegamento.get("target")
            if isinstance(destinazione, dict):
                collegamento = dict(collegamento)
                collegamento["target"] = destinazione.get("node_id")
            archi.append(collegamento)
    if len(grafi) > 1:
        titolo = str(titolo or "")
        # il nome del sito sta nel suo luogo, o nel nodo dello studio (che da
        # s3dgraphy dev256 porta il nome del saggio); l'id è uno slug (dev219+)
        comune = next((str(n.get("name")) for n in nodi if isinstance(n, dict)
                       and n.get("node_type") == "LocationNodeGroup" and n.get("name")
                       and (n.get("data") or {}).get("level") == "sito"), None) \
            or next((str(n.get("name")) for n in nodi if isinstance(n, dict)
                       and n.get("node_type") == "graph" and n.get("name")),
                      sorted(grafi)[0].split("|")[0])
        titolo = comune or titolo
        avvisi.append(
            "Il file porta %d grafi (%s): la matrice li disegna uniti."
            % (len(grafi), ", ".join(
                sorted(str(g.get("name") or str(x).split("|")[-1])
                       for x, g in grafi.items()))))
    else:
        titolo = str(nome_grafo or titolo or "")
    if not isinstance(nodi, list) or not isinstance(archi, list):
        raise ValueError(
            "Il grafo «%s» non è leggibile: «nodes» e «edges» devono essere "
            "elenchi." % nome_grafo)

    epoche: List[Epoch] = []
    unita_grezze: Dict[str, Dict[str, Any]] = {}
    # What a unit's row says, written as nodes since s3dgraphy dev143
    # (`unit_row`): its properties (d_interpretativa, attività, struttura) and
    # the documents of its checklist hang from the unit — they belong to it,
    # they are not rows of the matrix. A node with its own node_uuid is a row.
    nati_da_riga = {str(n.get("id")) for n in nodi if isinstance(n, dict)
                    and isinstance(n.get("data"), dict) and n["data"].get("node_uuid")}
    # Lo stesso per la posizione e la data dello studio (dev253).
    dello_studio = {str(n.get("id")) for n in nodi if isinstance(n, dict)
                    and n.get("node_type") in ("graph", "study")}
    della_riga = {str(e.get("target")) for e in archi if isinstance(e, dict)
                  and e.get("edge_type") in ("has_property", "has_documentation")
                  and str(e.get("source")) in nati_da_riga | dello_studio} - nati_da_riga
    for posizione, n in enumerate(nodi):
        if not isinstance(n, dict):
            raise ValueError(
                "Il grafo «%s» contiene un nodo che non è leggibile "
                "(posizione %d)." % (nome_grafo, posizione))
        tipo = str(n.get("node_type") or "")
        dati = n.get("data")
        if not isinstance(dati, dict):
            dati = {}
        # Un nodo senza id non deve inghiottirne un altro: la posizione
        # nel file gli fa da chiave.
        chiave = str(n.get("id") or "").strip() or "#%d" % posizione
        if tipo == "EpochNode":
            epoche.append(Epoch(
                node_id=chiave,
                name=str(n.get("name") or "epoca"),
                start=_anno_di(dati.get("start_time")),
                end=_anno_di(dati.get("end_time")),
                color=str(dati.get("color") or "#F5F5F5")))
        elif tipo == "extractor" and chiave.startswith(_PROMPT_EXTRACTOR_PREFIX):
            continue      # il prompt di una narrativa non è un paradato della matrice
        elif tipo == "property" and str(dati.get("property_type") or "") == "footprint":
            # s3dgraphy dev113 scrive l'impronta GIS di sito e saggi come
            # catena property/extractor/document: abita la mappa, non la
            # matrice — disegnata, sarebbe una riga cliccabile senza media.
            continue
        elif tipo == "extractor" and str(dati.get("extractor_type") or "") == "gis_analysis":
            continue      # l'estrattore che legge il layer GIS dell'impronta
        elif chiave in della_riga or (tipo == "document" and chiave not in nati_da_riga
                                      and (chiave.startswith("doc::path::") or "_doc_" in chiave)):
            continue      # a field of a unit's row, as a node (s3dgraphy unit_row)
        elif tipo not in _NOT_A_UNIT:
            if chiave in unita_grezze:
                avvisi.append("Due nodi con lo stesso id «%s»: ne disegno uno."
                              % chiave)
            unita_grezze[chiave] = dict(n, id=chiave, data=dati)

    prima_epoca: Dict[str, str] = {}
    sopravvive: Dict[str, List[str]] = {}
    relazioni: List[Relation] = []
    # Lo stesso rapporto può arrivare più volte. Nell'esportazione divisa
    # per saggi i nodi **condivisi** — epoche, documenti, e le catene dei
    # paradati (extractor, combiner, property) — sono copiati in **ogni**
    # grafo, e con loro i rapporti che li legano: misurati sul sito di
    # esempio, **sette** rapporti presenti in tutti e quattro i grafi,
    # cioè 28 occorrenze per 7 rapporti. Senza questa memoria la matrice
    # contava 114 rapporti dove ne ha 93. (I 32 `links` fra saggi, invece,
    # non duplicano niente: nessuno dei 32 ripete un arco.)
    rapporti_visti = set()
    id_epoche = {e.node_id for e in epoche}
    for e in archi:
        if not isinstance(e, dict):
            raise ValueError(
                "Il grafo «%s» contiene un rapporto che non è leggibile."
                % nome_grafo)
        s, t, k = _ends(e)
        if not s or not t or not k:
            continue
        if k == FIRST_EPOCH_KIND and t in id_epoche:
            prima_epoca.setdefault(s, t)
        elif k == SURVIVE_EPOCH_KIND and t in id_epoche:
            sopravvive.setdefault(s, []).append(t)
        elif k in STRATIGRAPHIC_KINDS and s in unita_grezze and t in unita_grezze:
            if (s, k, t) in rapporti_visti:
                continue
            rapporti_visti.add((s, k, t))
            relazioni.append(Relation(source=s, target=t, kind=k))

    # Si disegna chi è una riga della scheda (``data.us``) o chi partecipa
    # a un rapporto: un documento appeso a una US con «has_documentation»
    # è decorazione della scheda, non un nodo della matrice. Senza questa
    # stretta le cinque voci di spunta del sito di esempio (Fotografie,
    # Planimetrie…) comparirebbero fra le unità.
    in_relazione = {r.source for r in relazioni} | {r.target for r in relazioni}
    scartati = [n for i, n in unita_grezze.items()
                if not (n.get("data") or {}).get("us")
                and i not in in_relazione]
    if scartati:
        avvisi.append(
            "%d nodi non entrano nella matrice perché non sono righe della "
            "scheda e nessun rapporto li tocca (%s)."
            % (len(scartati), ", ".join(
                sorted(str(n.get("name") or n.get("id")) for n in scartati)[:5])))
    # La fascia di un nodo è quella in cui nasce — tranne la continuità.
    # «La continuità indica fino a che periodo l'unità esiste» (Enzo, 12
    # ottobre 2026): il rombo va nella fascia **più recente** fra quelle
    # in cui l'unità vive, che per dati sani è il periodo finale. Nella
    # fascia di nascita, accanto alla sua unità, non diceva niente.
    epoca_di = {e.node_id: e for e in epoche}

    def fascia(i, n):
        prima = prima_epoca.get(i)
        if str(n.get("node_type") or "") != CONTINUITY_TYPE:
            return prima
        candidate = [epoca_di[x] for x in ([prima] if prima else [])
                     + sopravvive.get(i, []) if x in epoca_di]
        if not candidate:
            return prima
        return max(candidate, key=lambda e: (e.start, e.end)).node_id

    unita = [
        Unit(node_id=i,
             label=str(n.get("name") or i),
             node_type=str(n.get("node_type") or ""),
             epoch_id=fascia(i, n),
             description=str(n.get("description") or ""),
             data=dict(n.get("data") or {}))
        for i, n in unita_grezze.items()
        if (n.get("data") or {}).get("us") or i in in_relazione
    ]
    # Le fasce si leggono dall'alto come la stratigrafia: la più recente
    # in cima, come fanno EMStudio e la matrice di pyArchInit.
    # Le fasce si leggono dall'alto, la più recente in cima; quelle senza
    # date vanno in fondo invece di infilarsi fra due secoli.
    epoche.sort(key=lambda e: (e.start != 0.0 or e.end != 0.0, e.start, e.end),
                reverse=True)
    return MatrixModel(units=unita, epochs=epoche, relations=relazioni,
                       title=titolo, warnings=avvisi)


def _anno_di(valore) -> float:
    """L'anno di un'epoca, o 0 se il file non lo dice in modo leggibile."""
    if isinstance(valore, (int, float)):
        return float(valore)
    try:
        return float(str(valore).strip())
    except (TypeError, ValueError):
        return 0.0
