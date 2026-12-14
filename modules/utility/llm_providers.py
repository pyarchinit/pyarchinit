"""
Central LLM provider abstraction for PyArchInit.

Supports OpenAI, Anthropic Claude, PCSS (LLM as a service), Ollama and LM
Studio behind a single API. PCSS, Ollama and LM Studio expose an
OpenAI-compatible REST API, so we reuse the ``openai`` Python client and only
change the ``base_url``.

Public surface:
    - LLMProvider (enum)
    - LLMConfig (dataclass)
    - LLMProviderManager (static helpers: discover, factory, stream)

The manager intentionally avoids any QGIS UI dependency so that headless
scripts can also use it.
"""

import json
import os
import re
import socket
from .pyarchinit_home import legacy_pyarchinit_home, pyarchinit_home_bin
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Iterator
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class LLMProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"
    LMSTUDIO = "lmstudio"
    PCSS = "pcss"


PROVIDER_DEFAULTS = {
    LLMProvider.OPENAI: {
        "base_url": "https://api.openai.com/v1",
        "needs_api_key": True,
        "is_local": False,
        # Solo le ultime versioni (Enzo, 2026-10-12: «cambiando alle ultime
        # versioni… questi li puoi togliere»), fra quelle che /v1/models
        # elencava quel giorno e che rispondono su chat/completions (i «-pro»
        # no). Con la chiave l'elenco completo del fornitore arriva da
        # ``discover_models``: questo è il ripiego e la testa della tendina.
        "default_models": [
            "gpt-6.1-sol",
            "gpt-6-sol",
            "gpt-6-luna",
            "gpt-6-astra",
            "gpt-5.6-sol",
            "gpt-5.6-luna",
            "gpt-5.6-terra",
            "gpt-5.5",
        ],
        "vision_models": [
            "gpt-6.1-sol",
            "gpt-6-sol",
            "gpt-6-luna",
            "gpt-6-astra",
            "gpt-5.6-sol",
            "gpt-5.6-luna",
            "gpt-5.6-terra",
            "gpt-5.5",
        ],
    },
    LLMProvider.ANTHROPIC: {
        "base_url": "https://api.anthropic.com",
        "needs_api_key": True,
        "is_local": False,
        # Solo le ultime versioni (Enzo, 2026-10-12), dal più capace: la
        # famiglia 5.5 e Fable 5.1. Le precedenti arrivano dal fornitore con
        # la chiave. Tutti vedono le immagini.
        "default_models": [
            "claude-fable-5-1",
            "claude-opus-5-5",
            "claude-sonnet-5-5",
            "claude-haiku-5-5",
        ],
        "vision_models": [
            "claude-fable-5-1",
            "claude-opus-5-5",
            "claude-sonnet-5-5",
            "claude-haiku-5-5",
        ],
    },
    LLMProvider.OLLAMA: {
        "base_url": "http://localhost:11434/v1",
        "needs_api_key": False,
        "is_local": True,
        "default_models": [],
        "vision_models": [],
    },
    LLMProvider.LMSTUDIO: {
        "base_url": "http://localhost:1234/v1",
        "needs_api_key": False,
        "is_local": True,
        "default_models": [],
        "vision_models": [],
    },
    # PCSS (Poznań), «LLM as a service» per StratiGraph (Marcin Krystek,
    # 2026-12-02): LiteLLM compatibile con OpenAI. L'host dell'API è
    # llm.hpc.**psnc**.pl (llm.hpc.pcss.pl è la pagina di presentazione);
    # la chiave si prende su https://pcss.plcloud.pl → spazio → servizio
    # «AI models» → «Service Parameters». L'elenco vero dei modelli arriva
    # da /v1/models con la chiave (non tutti sono attivi per ogni servizio):
    # questi due (attivi il 2026-12-14) sono solo il ripiego senza rete o chiave.
    LLMProvider.PCSS: {
        "base_url": "https://llm.hpc.psnc.pl/v1",
        "needs_api_key": True,
        "is_local": False,
        "default_models": [
            "Bielik-11B-v3.0-Instruct",
            "Mistral-Small-3.2:24b",
        ],
        "vision_models": [],
    },
}


def uses_own_endpoint(provider: "LLMProvider") -> bool:
    """Se il fornitore va chiamato al proprio indirizzo con il client di
    OpenAI: tutti tranne OpenAI (indirizzo predefinito dell'SDK) e Anthropic
    (client suo). Chi costruisce ``ChatOpenAI`` a mano passa ``base_url`` per
    questi, non solo per i locali: altrimenti la chiave PCSS va a OpenAI."""
    return provider not in (LLMProvider.OPENAI, LLMProvider.ANTHROPIC)


#: Nomi che dicono «non è un modello da chat» negli elenchi OpenAI-compatibili
#: (PCSS serve anche embedding e parlato dallo stesso /v1/models).
_EMBEDDING_HINTS = ("embed", "bge", "e5-", "gte-", "nomic", "mxbai", "snowflake")
_NOT_EMBEDDING_HINTS = ("rerank",)
_NOT_CHAT_HINTS = _EMBEDDING_HINTS + ("whisper", "tts", "speech", "rerank", "ocr", "image")
#: Per le finestre che leggono immagini i modelli OCR servono (Nanonets-OCR-s).
_NOT_VISION_CHAT_HINTS = tuple(h for h in _NOT_CHAT_HINTS if h != "ocr")
#: Modi di LiteLLM (/v1/model/info) che sono chat; gli altri (embedding,
#: image_generation, audio_transcription, rerank, decisions…) no.
_CHAT_MODES = (None, "", "chat", "completion", "responses")


# OpenAI families that reject `max_tokens` and require `max_completion_tokens`
# instead — the GPT-5 family and o-series reasoning models. Match by prefix so
# dated snapshots (e.g. "gpt-5.5-2026-04-23") are caught too.
OPENAI_MAX_COMPLETION_TOKENS_PREFIXES = ("gpt-5", "gpt-6", "o1", "o3", "o4")


class _Entered:
    """Context manager around an already-entered one (so the retry above can
    choose the stream before the ``with``)."""

    def __init__(self, cm, value):
        self.cm, self.value = cm, value

    def __enter__(self):
        return self.value

    def __exit__(self, *exc):
        return self.cm.__exit__(*exc)


def _openai_token_param(model: str) -> str:
    """Return the right token-limit parameter name for an OpenAI model.

    Dalla famiglia GPT-5 in poi (e per gli o-series) vale
    ``max_completion_tokens``: si legge il numero di famiglia, così anche
    GPT-7 sarà giusto senza toccare l'elenco.
    """
    m = (model or "").lower()
    famiglia = re.match(r"^gpt-(\d+)", m)
    if famiglia and int(famiglia.group(1)) >= 5:
        return "max_completion_tokens"
    if re.match(r"^o\d", m):
        return "max_completion_tokens"
    return "max_tokens"


def openai_reasoning_model(model: str) -> bool:
    """GPT-5 and later, and the o-series, reason before answering: they take
    only the default temperature and spend part of the token limit thinking
    (14 Dec 2026: gpt-6.1-sol refused temperature 0.1 in AI Query, and
    Text2SQL came back empty)."""
    return _openai_token_param(model) == "max_completion_tokens"


def fixed_temperature_model(provider, model: str) -> bool:
    """Models that refuse a ``temperature`` (14 Dec 2026): OpenAI GPT-5+ and
    o-series (default only), Anthropic's 5 family and Fable («`temperature`
    is deprecated for this model», claude-sonnet-5-5)."""
    m = (model or "").lower()
    if provider == LLMProvider.OPENAI:
        return openai_reasoning_model(m)
    if provider == LLMProvider.ANTHROPIC:
        return bool(re.match(r"^claude-(fable|(opus|sonnet|haiku)-5)", m))
    return False


def _temperature_refused(err) -> bool:
    t = str(err).lower()
    return "temperature" in t and ("deprecated" in t or "unsupported" in t or "not support" in t)


#: Room left for the reasoning of those models, on top of the answer.
OPENAI_REASONING_HEADROOM = 8000


#: Pezzi di nome che dicono «non è un modello da chat/completions»: audio,
#: immagini, realtime, trascrizione, ricerca, codex, i «-pro» (solo
#: Responses API), i «chat-latest» (alias mobili).
_OPENAI_NOT_CHAT = ("audio", "image", "realtime", "transcribe", "tts", "search",
                    "codex", "live", "whisper", "instruct", "deep-research",
                    "chat-latest", "-pro")
_DATED_SNAPSHOT = re.compile(r"-\d{4}-\d{2}-\d{2}$")


def openai_is_chat_model(model_id: str) -> bool:
    """Un modello che risponde su chat/completions, senza snapshot datati."""
    low = str(model_id or "").lower()
    if not re.match(r"^(gpt-\d|o\d)", low):
        return False
    if _DATED_SNAPSHOT.search(low):
        return False
    return not any(t in low for t in _OPENAI_NOT_CHAT)


def _openai_family_key(model_id: str):
    """(famiglia, versione) per ordinare dal più nuovo: gpt-6.1 > gpt-6 >
    gpt-5.5 > … > o4 > o3."""
    low = str(model_id).lower()
    m = re.match(r"^gpt-(\d+(?:\.\d+)?)", low)
    if m:
        return (1, float(m.group(1)))
    m = re.match(r"^o(\d+)", low)
    if m:
        return (0, float(m.group(1)))
    return (-1, 0.0)


def cloud_vision_capable(provider: "LLMProvider", model_id: str) -> bool:
    """Se un modello cloud legge le immagini, dal nome: serve per gli
    elenchi che arrivano dal fornitore e non stanno in ``vision_models``."""
    low = str(model_id or "").lower()
    if provider == LLMProvider.ANTHROPIC:
        return low.startswith("claude-") and not low.startswith(("claude-2", "claude-instant"))
    if provider == LLMProvider.OPENAI:
        if low in ("o1-mini", "o3-mini") or low.startswith(("gpt-3", "gpt-4-0", "gpt-4-1")):
            return False
        if low == "gpt-4":
            return False
        return bool(re.match(r"^(gpt-4o|gpt-4\.1|gpt-4-turbo|gpt-5|gpt-6|gpt-\d{2}|o1|o3|o4)", low))
    if provider == LLMProvider.PCSS:
        # What the service declares (/v1/model/info «vision»), else the name.
        return model_id in _DECLARED_VISION or any(h in low for h in VISION_MODEL_HINTS)
    return False


#: Language names the models understand, by QGIS locale prefix.
LANGUAGE_NAMES = {
    "it": "Italian", "en": "English", "de": "German", "es": "Spanish", "fr": "French",
    "ar": "Arabic", "ca": "Catalan", "ro": "Romanian", "pt": "Portuguese", "el": "Greek",
    "pl": "Polish",
}


def ui_language() -> str:
    """The language of pyArchInit's interface (QGIS locale), as an English name."""
    try:
        from qgis.PyQt.QtCore import QSettings
        code = str(QSettings().value("locale/userLocale", "it") or "it")[:2].lower()
    except Exception:                               # noqa: BLE001 — outside QGIS
        code = "it"
    return LANGUAGE_NAMES.get(code, "English")


_SCRIPT_LANGUAGES = (("Arabic", re.compile(r"[\u0600-\u06FF]")),
                      ("Greek", re.compile(r"[\u0370-\u03FF\u1F00-\u1FFF]")))
#: letters that belong to one language only (among those pyArchInit meets)
_LETTER_LANGUAGES = (("Polish", "ąęłśźżćń"), ("Romanian", "ășțâî"), ("German", "äöß"),
                     ("Portuguese", "ãõ"), ("Catalan", "·"))
_WORD_LANGUAGES = {
    "English": "the is are of and what which how many does do about tell me give list show with from for",
    "Italian": "il lo la gli le di del della che è sono quali quante quanti dammi parlami mostra con per una un "
               "degli nella nelle questo questa anche più",
    "Spanish": "el los las del qué cuál cuáles cuántas cuántos tiene dame muestra con para una es",
    "French": "le les des du est sont quelle quel quelles quels combien donne montre avec pour une qu'est",
    "German": "der die das und ist sind welche wie viele hat gib zeige mit für eine",
    "Catalan": "els les del què quines quants quantes té dona'm mostra amb per una és dels seva seves "
               "aquest aquesta també són més així",
    "Portuguese": "os as do da dos das que quais quantas quantos tem dá mostra com para uma é",
    "Romanian": "și este sunt care câte câți are dă arată cu pentru o un din",
    "Polish": "jest są czym jak które ile ma daj pokaż z dla w się co",
}


#: word endings typical of one language (-ció Catalan, -ción Spanish, …)
_ENDINGS = (("Catalan", re.compile(r"\w(?:ció|cions|ència|ències|ògica|òria)\b")),
            ("Spanish", re.compile(r"\w(?:ción|ciones)\b")),
            ("Portuguese", re.compile(r"\w(?:ção|ções)\b")),
            ("Italian", re.compile(r"\w(?:zione|zioni)\b")))


def detect_language(text: str) -> Optional[str]:
    """The language a question is written in, as an English name, or None
    when it cannot be told (14 Dec 2026: the models followed the language of
    pyArchInit's Italian instructions, not the user's, unless told which)."""
    t = str(text or "").lower().replace("\u2019", "'")
    t = " " + re.sub(r"[^\w'·]+", " ", t) + " "
    if len(t.split()) < 2:
        return None
    for name, rx in _SCRIPT_LANGUAGES:
        if rx.search(t):
            return name
    for name, letters in _LETTER_LANGUAGES:
        if any(ch in t for ch in letters):
            return name
    scores = {name: sum(f" {w} " in t for w in words.split()) for name, words in _WORD_LANGUAGES.items()}
    for name, rx in _ENDINGS:
        scores[name] += len(rx.findall(t))
    best = max(scores.values())
    top = [n for n, v in scores.items() if v == best]
    return top[0] if best and len(top) == 1 else None


def same_language_rule(question: str = "") -> str:
    """One rule for every AI window (14 Dec 2026): answer in the language the
    user wrote in, not the language of pyArchInit's instructions or of the
    data. Without a written request, the interface language."""
    lang = detect_language(question)
    if lang:
        return (f"LANGUAGE: the user wrote in {lang}. Write your whole answer in {lang}, "
                "even though these instructions and the database records are in another language.")
    return ("LANGUAGE: write your answer in the same language the user wrote the "
            "question in — not the language of these instructions nor of the database "
            f"records. If there is no written question, use {ui_language()}.")


_ANTHROPIC_MODELS_URL = "https://api.anthropic.com/v1/models?limit=100"


def _anthropic_models(api_key: str, timeout: float) -> List[str]:
    req = Request(_ANTHROPIC_MODELS_URL,
                  headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"})
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    righe = [(str(m.get("created_at") or ""), str(m.get("id")))
             for m in data.get("data", []) if m.get("id")]
    righe.sort(reverse=True)
    return [mid for _quando, mid in righe]


def _openai_chat_models(api_key: str, base_url: str, timeout: float) -> List[str]:
    req = Request(base_url.rstrip("/") + "/models",
                  headers={"Authorization": "Bearer " + api_key})
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    ids = sorted({str(m.get("id")) for m in data.get("data", [])
                  if m.get("id") and openai_is_chat_model(m.get("id"))})
    ids.sort(key=_openai_family_key, reverse=True)       # stabile: a parità resta l'alfabetico
    return ids


#: Models the service itself declares as reading images (/v1/model/info «vision»).
_DECLARED_VISION: set = set()


def _model_modes(api_key: str, base_url: str, timeout: float) -> Optional[dict]:
    """``{id: mode}`` da /v1/model/info di LiteLLM: i modelli davvero serviti
    per questa chiave e a cosa servono. ``None`` se il servizio non lo dice."""
    try:
        req = Request(base_url.rstrip("/") + "/model/info",
                      headers={"Authorization": "Bearer " + api_key})
        with urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:                               # noqa: BLE001 — non tutti i LiteLLM lo espongono
        return None
    out = {}
    for m in data.get("data", []) or []:
        name = str(m.get("model_name") or "")
        if name:
            info = m.get("model_info") or {}
            out[name] = info.get("mode")
            # PCSS declares which models read images (14 Dec 2026)
            if info.get("vision") is True:
                _DECLARED_VISION.add(name)
            elif info.get("vision") is False:
                _DECLARED_VISION.discard(name)
    return out or None


def _compatible_models(api_key: str, base_url: str, timeout: float,
                       embeddings: bool = False, vision: bool = False) -> List[str]:
    """Gli id di /models di un servizio OpenAI-compatibile (PCSS): i modelli
    da chat, oppure — con ``embeddings`` — solo quelli di embedding. Dove
    LiteLLM dice il modo di ogni modello (/model/info) vale quello, e un id
    che lì non c'è non è servito per questa chiave; altrimenti, dal nome."""
    req = Request(base_url.rstrip("/") + "/models",
                  headers={"Authorization": "Bearer " + api_key})
    with urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    modes = _model_modes(api_key, base_url, timeout)
    out = set()
    for m in data.get("data", []):
        mid = str(m.get("id") or "")
        if not mid:
            continue
        low = mid.lower()
        if modes is not None and mid not in modes:
            continue
        mode = modes.get(mid) if modes is not None else None
        if embeddings:
            if mode == "embedding" or (mode is None and any(h in low for h in _EMBEDDING_HINTS)
                                       and not any(h in low for h in _NOT_EMBEDDING_HINTS)):
                out.add(mid)
        elif mode in _CHAT_MODES and not any(
                h in low for h in (_NOT_VISION_CHAT_HINTS if vision else _NOT_CHAT_HINTS)):
            out.add(mid)
    return sorted(out)


VISION_MODEL_HINTS = (
    "vision",
    "vl",
    "llava",
    "bakllava",
    "moondream",
    "minicpm-v",
    "internvl",
    "qwen-vl",
    "qwen2-vl",
    "qwen2.5-vl",
    "pixtral",
    "phi-3-vision",
    "phi-3.5-vision",
    "gemma3",
    "gemma-3",
    "gemma-4",
    "deepseek-vl",
    "ocr",
)


@dataclass
class LLMConfig:
    provider: LLMProvider
    model: str = ""
    api_key: str = ""
    base_url: str = ""
    extra: dict = field(default_factory=dict)

    def __post_init__(self):
        if not self.base_url:
            self.base_url = PROVIDER_DEFAULTS[self.provider]["base_url"]

    @property
    def is_local(self) -> bool:
        return PROVIDER_DEFAULTS[self.provider]["is_local"]

    @property
    def needs_api_key(self) -> bool:
        return PROVIDER_DEFAULTS[self.provider]["needs_api_key"]

    @property
    def uses_own_endpoint(self) -> bool:
        return uses_own_endpoint(self.provider)


class LLMProviderManager:
    SETTINGS_PREFIX = "pyArchInit/llm/"

    @staticmethod
    def is_provider_available(provider: LLMProvider, timeout: float = 1.5) -> bool:
        """Health check.

        Cloud providers always return True (we can only know once we make a real
        call). Local providers do a fast TCP connect to ``host:port``.
        """
        if not PROVIDER_DEFAULTS[provider]["is_local"]:
            return True
        base_url = PROVIDER_DEFAULTS[provider]["base_url"]
        parsed = urlparse(base_url)
        host = parsed.hostname or "localhost"
        port = parsed.port or (80 if parsed.scheme == "http" else 443)
        try:
            sock = socket.create_connection((host, port), timeout=timeout)
            sock.close()
            return True
        except (OSError, socket.timeout):
            return False

    @staticmethod
    def discover_models(provider: LLMProvider, timeout: float = 3.0,
                        vision: bool = False) -> List[str]:
        """Return the list of usable model IDs on the provider.

        - **LM Studio**: prefers the native ``/api/v0/models`` endpoint and
          returns only models with ``state == "loaded"`` — calling chat with
          a model that's merely *downloaded* (not loaded into RAM) returns a
          400 "No models loaded" error.
        - **Ollama**: returns all installed models (Ollama lazy-loads on
          first use, so any installed model is usable).
        - **OpenAI / Anthropic**: con la chiave, l'elenco vero del fornitore
          dal più nuovo (per OpenAI solo i modelli da chat: niente audio,
          immagini, realtime, «-pro», snapshot datati), seguito dai
          predefiniti che mancano (gli alias restano). Senza chiave o senza
          rete, i predefiniti (2026-10-12).
        """
        defaults = PROVIDER_DEFAULTS[provider]
        if not defaults["is_local"]:
            return LLMProviderManager._discover_cloud_models(provider, timeout, vision=vision)

        base_url = defaults["base_url"].rstrip("/")

        # LM Studio: prefer native endpoint with `state` field
        if provider == LLMProvider.LMSTUDIO:
            try:
                native_url = base_url.replace("/v1", "") + "/api/v0/models"
                with urlopen(native_url, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    loaded = []
                    for m in data.get("data", []):
                        mid = m.get("id", "")
                        if not mid or m.get("state") != "loaded":
                            continue
                        # Strip LM Studio instance suffix ":<n>" — the chat
                        # API accepts only the base id (e.g. "openai/gpt-oss-20b")
                        # not "openai/gpt-oss-20b:2".
                        loaded.append(mid.rsplit(":", 1)[0] if ":" in mid.rsplit("/", 1)[-1] else mid)
                    return sorted(set(loaded))
            except (URLError, socket.timeout, json.JSONDecodeError, ValueError):
                # Fall through to OpenAI-compat endpoint below
                pass

        # OpenAI-compatible endpoint
        url = f"{base_url}/models"
        try:
            req = Request(url, headers={"Authorization": "Bearer not-needed"})
            with urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m.get("id", "") for m in data.get("data", []) if m.get("id")]
                if models:
                    return sorted(set(models))
        except (URLError, socket.timeout, json.JSONDecodeError, ValueError):
            pass

        # Ollama fallback: native API
        if provider == LLMProvider.OLLAMA:
            try:
                native_url = base_url.replace("/v1", "") + "/api/tags"
                with urlopen(native_url, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    models = [m.get("name", "") for m in data.get("models", []) if m.get("name")]
                    return sorted(set(models))
            except (URLError, socket.timeout, json.JSONDecodeError, ValueError):
                pass

        return []

    @staticmethod
    def _discover_cloud_models(provider: LLMProvider, timeout: float = 3.0,
                               vision: bool = False) -> List[str]:
        curati = list(PROVIDER_DEFAULTS[provider]["default_models"])
        chiave = LLMProviderManager.get_api_key(provider)
        if not chiave:
            return curati
        try:
            if provider == LLMProvider.ANTHROPIC:
                trovati = _anthropic_models(chiave, timeout)
            elif provider == LLMProvider.PCSS:
                trovati = _compatible_models(
                    chiave, PROVIDER_DEFAULTS[provider]["base_url"], timeout, vision=vision)
            else:
                trovati = _openai_chat_models(
                    chiave, PROVIDER_DEFAULTS[provider]["base_url"], timeout)
        except Exception:                           # noqa: BLE001 — rete, chiave, formato
            return curati
        if not trovati:
            return curati
        if provider == LLMProvider.PCSS:
            return trovati          # l'elenco del servizio è quello vero: niente nomi di ripiego
        return trovati + [m for m in curati if m not in trovati]

    @staticmethod
    def discover_embedding_models(provider: LLMProvider, timeout: float = 3.0) -> List[str]:
        """Return loaded embedding model IDs on a local provider.

        Used by ``_get_embeddings`` to decide whether the chosen local server
        can serve ``/v1/embeddings`` calls — if not, callers should fall back
        to OpenAI cloud embeddings (whose vectors only need to be consistent
        within the FAISS index, not aligned with the chat model).
        """
        if provider == LLMProvider.LMSTUDIO:
            try:
                base_url = PROVIDER_DEFAULTS[provider]["base_url"].rstrip("/").replace(
                    "/v1", ""
                )
                with urlopen(base_url + "/api/v0/models", timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    out = []
                    for m in data.get("data", []):
                        mid = m.get("id", "")
                        if (
                            mid
                            and m.get("type") == "embeddings"
                            and m.get("state") == "loaded"
                        ):
                            out.append(mid.rsplit(":", 1)[0] if ":" in mid.rsplit("/", 1)[-1] else mid)
                    return sorted(set(out))
            except (URLError, socket.timeout, json.JSONDecodeError, ValueError):
                return []
        if provider == LLMProvider.PCSS:
            chiave = LLMProviderManager.get_api_key(provider)
            if not chiave:
                return []
            try:
                return _compatible_models(
                    chiave, PROVIDER_DEFAULTS[provider]["base_url"], timeout,
                    embeddings=True)
            except Exception:                       # noqa: BLE001 — rete, chiave, formato
                return []
        # Ollama doesn't expose model "type" — assume any installed model
        # whose name suggests embeddings is usable.
        if provider == LLMProvider.OLLAMA:
            installed = LLMProviderManager.discover_models(provider, timeout)
            hints = ("embed", "nomic", "bge", "mxbai", "snowflake")
            return [m for m in installed if any(h in m.lower() for h in hints)]
        return []

    # Offline fallback model id (ONNX, no torch, downloaded on first use).
    FASTEMBED_MODEL = "BAAI/bge-small-en-v1.5"

    @staticmethod
    def embeddings_signature(config: "LLMConfig") -> str:
        """Short tag identifying the embeddings backend, for cache keying.

        MUST mirror :meth:`build_embeddings` exactly: different backends emit
        vectors of different dimensionality, so switching provider has to
        invalidate a cached FAISS index (OpenAI ada-002 = 1536-d vs
        fastembed bge-small = 384-d).
        """
        try:
            if config.provider == LLMProvider.OPENAI and (config.api_key or ""):
                return "openai:text-embedding-ada-002"
            if getattr(config, "is_local", False) or (
                    config.provider == LLMProvider.PCSS and (config.api_key or "")):
                models = LLMProviderManager.discover_embedding_models(config.provider)
                if models:
                    return f"local:{config.base_url}|{models[0]}"
            # Non-OpenAI / local-without-embed -> OpenAI cloud if a key is saved.
            if LLMProviderManager.get_api_key(LLMProvider.OPENAI):
                return "openai:text-embedding-ada-002"
        except Exception:
            pass
        return f"fastembed:{LLMProviderManager.FASTEMBED_MODEL}"

    @staticmethod
    def build_embeddings(config: "LLMConfig", log=None):
        """Return a LangChain Embeddings honouring the chosen provider.

        - **OpenAI** (with a key) -> OpenAI cloud embeddings.
        - **Ollama / LM Studio** with an embedding model loaded, or **PCSS**
          with an embedding model enabled on the service -> that model.
        - **Anthropic** (no embeddings API), or a local server without an
          embedding model -> OpenAI cloud embeddings **if** an OpenAI key is
          saved (read independently of the chat provider; embeddings need not
          match the chat model), otherwise offline ``fastembed`` (local ONNX,
          no API key).

        Anthropic does NOT expose an embeddings endpoint, so the provider key
        must NEVER be handed to OpenAIEmbeddings (that produced the 401
        "Incorrect API key provided: sk-ant-..." when chatting with Claude).

        Raises ``RuntimeError`` with an actionable message only if the offline
        ``fastembed`` fallback is itself unavailable.
        """
        from langchain_openai import OpenAIEmbeddings

        if config.provider == LLMProvider.OPENAI and (config.api_key or ""):
            return OpenAIEmbeddings(api_key=config.api_key)

        if getattr(config, "is_local", False) or (
                config.provider == LLMProvider.PCSS and (config.api_key or "")):
            try:
                models = LLMProviderManager.discover_embedding_models(config.provider)
            except Exception:
                models = []
            if models:
                return OpenAIEmbeddings(
                    api_key=config.api_key or "not-needed",
                    base_url=config.base_url,
                    model=models[0],
                )

        # Non-OpenAI chat provider (e.g. Anthropic) or a local server without an
        # embedding model: use OpenAI cloud embeddings IF an OpenAI key is saved
        # (embeddings need not match the chat model). The key is read on its own
        # so the Anthropic key is never handed to OpenAI.
        _openai_key = LLMProviderManager.get_api_key(LLMProvider.OPENAI)
        if _openai_key:
            return OpenAIEmbeddings(api_key=_openai_key)

        # No OpenAI key either -> offline fastembed.
        # fastembed's image transforms reference PIL.Image.Resampling (Pillow >= 9.1);
        # some QGIS builds bundle an older Pillow -> shim it before importing fastembed.
        LLMProviderManager._ensure_pil_resampling()
        if log:
            try:
                log(f"Embeddings offline: fastembed ({LLMProviderManager.FASTEMBED_MODEL}).")
            except Exception:
                pass
        try:
            from langchain_community.embeddings import FastEmbedEmbeddings
            return FastEmbedEmbeddings(model_name=LLMProviderManager.FASTEMBED_MODEL)
        except Exception as e:
            raise RuntimeError(
                f"Il provider '{config.provider.value}' non fornisce embeddings "
                "(Anthropic non ha un'API di embeddings) e il fallback offline "
                "'fastembed' non e' disponibile. Reinstalla le dipendenze del "
                "plugin (fastembed + Pillow>=9.1), oppure usa OpenAI / Ollama / "
                f"LM Studio con un modello di embedding. Dettaglio: {e}"
            ) from e

    @staticmethod
    def _ensure_pil_resampling():
        """Back-compat shim for old Pillow (< 9.1) under fastembed.

        fastembed's image transforms use ``PIL.Image.Resampling`` (an enum added
        in Pillow 9.1). Some QGIS builds bundle an older Pillow where it is
        missing -> ``module 'PIL.Image' has no attribute 'Resampling'``. Expose a
        minimal ``Resampling`` enum mapped to the legacy module-level constants.
        Idempotent; silent on any failure (incl. Pillow absent).
        """
        try:
            from PIL import Image as _Img
            if hasattr(_Img, "Resampling"):
                return
            import enum
            members = {
                "NEAREST": getattr(_Img, "NEAREST", 0),
                "LANCZOS": getattr(_Img, "LANCZOS", getattr(_Img, "ANTIALIAS", 1)),
                "BILINEAR": getattr(_Img, "BILINEAR", 2),
                "BICUBIC": getattr(_Img, "BICUBIC", 3),
                "BOX": getattr(_Img, "BOX", 4),
                "HAMMING": getattr(_Img, "HAMMING", 5),
            }
            _Img.Resampling = enum.IntEnum("Resampling", members)
        except Exception:
            pass

    @staticmethod
    def discover_all_models(provider: LLMProvider, timeout: float = 3.0) -> List[dict]:
        """Return *all* models on a local provider with metadata.

        Each entry is ``{"id": str, "loaded": bool, "type": str}`` where
        ``type`` is ``"llm" / "vlm" / "embeddings"`` when reported by the
        backend, or ``""`` otherwise. Only meaningful for LM Studio (which
        distinguishes loaded vs downloaded). For Ollama all installed models
        are reported as loaded since Ollama auto-loads on demand.
        """
        defaults = PROVIDER_DEFAULTS[provider]
        if not defaults["is_local"]:
            return [{"id": m, "loaded": True, "type": ""} for m in defaults["default_models"]]
        base_url = defaults["base_url"].rstrip("/")

        if provider == LLMProvider.LMSTUDIO:
            try:
                native_url = base_url.replace("/v1", "") + "/api/v0/models"
                with urlopen(native_url, timeout=timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    return [
                        {
                            "id": m.get("id", ""),
                            "loaded": m.get("state") == "loaded",
                            "type": m.get("type", ""),
                        }
                        for m in data.get("data", [])
                        if m.get("id")
                    ]
            except (URLError, socket.timeout, json.JSONDecodeError, ValueError):
                return []

        # Ollama: all installed are usable
        return [{"id": m, "loaded": True, "type": ""} for m in
                LLMProviderManager.discover_models(provider, timeout)]

    @staticmethod
    def filter_vision_models(provider: LLMProvider, models: List[str]) -> List[str]:
        """Best-effort filter to keep only models likely to support images."""
        defaults = PROVIDER_DEFAULTS[provider]
        if not defaults["is_local"]:
            allow = set(defaults["vision_models"])
            return [m for m in models if m in allow or cloud_vision_capable(provider, m)]
        return [m for m in models if any(h in m.lower() for h in VISION_MODEL_HINTS)]

    @staticmethod
    def get_chat_client(config: LLMConfig):
        """Factory returning a configured client.

        OpenAI / Ollama / LM Studio share the ``openai.OpenAI`` client.
        Anthropic uses the dedicated ``anthropic.Anthropic`` client.
        """
        if config.provider == LLMProvider.ANTHROPIC:
            from anthropic import Anthropic

            return Anthropic(api_key=config.api_key)
        from openai import OpenAI

        # Local providers don't need a real key but the SDK refuses an empty one
        api_key = config.api_key or "not-needed"
        return OpenAI(api_key=api_key, base_url=config.base_url)

    @staticmethod
    def _validate_local_model(config: LLMConfig) -> None:
        """For local providers, raise a helpful error if the requested model
        isn't actually loaded on the server. Avoids the cryptic 400 from
        LM Studio's ``No models loaded`` and similar messages from Ollama.
        """
        if not config.is_local or not config.model:
            return
        try:
            usable = set(LLMProviderManager.discover_models(config.provider))
        except Exception:
            return  # discovery itself failed — let the upstream call surface its own error
        if not usable:
            raise RuntimeError(
                f"Nessun modello caricato su {config.provider.value} "
                f"({config.base_url}). Carica un modello prima di lanciare la query."
            )
        if config.model not in usable:
            available = ", ".join(sorted(usable)[:5])
            raise RuntimeError(
                f"Il modello '{config.model}' non è caricato su "
                f"{config.provider.value}. Caricati: {available}. "
                "Premi 'Aggiorna modelli' nel selettore e scegli uno dei caricati."
            )

    @staticmethod
    def _annotate_error(config: LLMConfig, exc: Exception) -> Exception:
        """Wrap a low-level error with provider/base_url/model context.

        Without this, an LLM error from a misconfigured client looks identical
        to an error from the right server, making debugging impossible.
        Returning a new exception keeps the stack but makes the cause obvious.

        We try to preserve the original exception type, but several SDK errors
        (e.g. ``anthropic.APIStatusError`` and subclasses, whose ``__init__`` is
        ``(message, *, response, body)``) cannot be rebuilt from a message
        alone; rebuilding them raised the cryptic
        ``__init__() missing 2 required keyword-only arguments: 'response' and
        'body'`` and *hid* the real cause. Fall back to ``RuntimeError`` in that
        case so the underlying message (and the chained cause) survive.
        """
        ctx = (
            f"[provider={config.provider.value} base_url={config.base_url} "
            f"model={config.model!r}]"
        )
        msg = f"{exc} {ctx}"
        try:
            return type(exc)(msg)
        except Exception:
            return RuntimeError(msg)

    @staticmethod
    def stream_chat(
        config: LLMConfig,
        messages: list,
        max_tokens: int = 4096,
        temperature: Optional[float] = None,
        meta: Optional[dict] = None,
    ) -> Iterator[str]:
        """Unified streaming generator yielding text chunks.

        Hides the Anthropic vs OpenAI streaming API difference. ``messages``
        follows the OpenAI shape ``[{"role": "system"|"user"|"assistant",
        "content": "..."}]``; for Anthropic the system message is extracted
        and passed via ``system=`` (Anthropic's required convention).

        If a mutable ``meta`` dict is passed, after the stream ends it is
        filled with ``finish_reason`` and ``truncated`` (True when the model
        stopped because it hit ``max_tokens``). Callers can use this to
        continue a cut-off generation. Existing callers that omit ``meta`` are
        unaffected.
        """
        LLMProviderManager._validate_local_model(config)
        client = LLMProviderManager.get_chat_client(config)

        if config.provider == LLMProvider.ANTHROPIC:
            system_msg = ""
            user_msgs = []
            for m in messages:
                if m["role"] == "system":
                    system_msg = m["content"]
                else:
                    user_msgs.append(m)
            kwargs = dict(
                model=config.model,
                max_tokens=max_tokens,
                system=system_msg or "You are a helpful assistant.",
                messages=user_msgs,
            )
            if temperature is not None and not fixed_temperature_model(config.provider, config.model):
                kwargs["temperature"] = temperature
            try:
                try:
                    stream_cm = client.messages.stream(**kwargs)
                    stream = stream_cm.__enter__()
                except Exception as first:
                    if "temperature" not in kwargs or not _temperature_refused(first):
                        raise
                    kwargs.pop("temperature")   # a model that takes none: once more without
                    stream_cm = client.messages.stream(**kwargs)
                    stream = stream_cm.__enter__()
                with _Entered(stream_cm, stream) as stream:
                    for text in stream.text_stream:
                        yield text
                    if meta is not None:
                        try:
                            fm = stream.get_final_message()
                            sr = getattr(fm, "stop_reason", None)
                            meta["finish_reason"] = sr
                            meta["truncated"] = (sr == "max_tokens")
                        except Exception:
                            pass
            except Exception as e:
                raise LLMProviderManager._annotate_error(config, e) from e
            return

        kwargs = dict(model=config.model, messages=messages, stream=True)
        reasoning_openai = (config.provider == LLMProvider.OPENAI
                            and openai_reasoning_model(config.model))
        if temperature is not None and not reasoning_openai:
            kwargs["temperature"] = temperature
        _create = client.chat.completions.create

        def _create_without_refused_temperature(**kw):
            try:
                return _create(**kw)
            except Exception as e:
                if "temperature" not in kw or not _temperature_refused(e):
                    raise
                kw = dict(kw); kw.pop("temperature")
                return _create(**kw)
        if max_tokens is not None and config.provider == LLMProvider.OPENAI:
            # GPT-5 family / o-series reject `max_tokens` — they require
            # `max_completion_tokens`. Local OpenAI-compatible backends
            # (Ollama, LM Studio) still expect `max_tokens`.
            kwargs[_openai_token_param(config.model)] = (
                max_tokens + OPENAI_REASONING_HEADROOM if reasoning_openai else max_tokens)
        elif max_tokens is not None:
            kwargs["max_tokens"] = max_tokens

        def _run(kw, state):
            response = _create_without_refused_temperature(**kw)
            for chunk in response:
                try:
                    choice = chunk.choices[0]
                    delta = choice.delta.content
                    if getattr(choice, "finish_reason", None):
                        state["finish"] = choice.finish_reason
                    if getattr(choice.delta, "reasoning_content", None) or getattr(
                            choice.delta, "reasoning", None):
                        state["reasoned"] = True
                except (AttributeError, IndexError):
                    delta = None
                if delta:
                    state["text"] = True
                    yield delta

        try:
            state = {"finish": None, "reasoned": False, "text": False}
            yield from _run(kwargs, state)
            if (not state["text"] and state["reasoned"] and state["finish"] == "length"
                    and config.provider == LLMProvider.PCSS):
                # A «thinking» model spent every token reasoning and wrote
                # nothing: once more with the reasoning off (vLLM chat
                # template switch; Mistral's tokenizer refuses it, but Mistral
                # does not think).
                state = {"finish": None, "reasoned": False, "text": False}
                yield from _run(dict(kwargs, extra_body={
                    "chat_template_kwargs": {"enable_thinking": False}}), state)
            if not state["text"] and (state["reasoned"] or state["finish"] == "length"):
                raise RuntimeError(
                    f"Il modello '{config.model}' ha usato tutti i token per ragionare e non ha "
                    "scritto una risposta: aumenta il limite di token o scegli un altro modello.")
            if meta is not None:
                meta["finish_reason"] = state["finish"]
                meta["truncated"] = (state["finish"] == "length")
        except Exception as e:
            raise LLMProviderManager._annotate_error(config, e) from e

    @staticmethod
    def chat(
        config: LLMConfig,
        messages: list,
        max_tokens: int = 4096,
        temperature: Optional[float] = None,
    ) -> str:
        """Non-streaming convenience wrapper. Concatenates all chunks."""
        return "".join(
            LLMProviderManager.stream_chat(
                config, messages, max_tokens=max_tokens, temperature=temperature
            )
        )

    # ------------------------------------------------------------------ keys

    @staticmethod
    def _key_file_path(provider: LLMProvider) -> Optional[str]:
        if provider == LLMProvider.OPENAI:
            return os.path.join(pyarchinit_home_bin(), "gpt_api_key.txt")
        if provider == LLMProvider.ANTHROPIC:
            return os.path.join(pyarchinit_home_bin(), "claude_api_key.txt")
        if provider == LLMProvider.PCSS:
            return os.path.join(pyarchinit_home_bin(), "pcss_api_key.txt")
        return None

    @staticmethod
    def get_api_key(provider: LLMProvider) -> str:
        """Read the saved API key for cloud providers (empty for local).

        Si guarda prima nella ``bin`` della casa attuale, poi — con gli
        stessi nomi — in quella della casa precedente (``~/pyarchinit``):
        le chiavi salvate prima del cambio di casa (2026-06-27) erano
        rimaste lì, e con Claude e GPT impostati nel profilo la narrativa
        diceva «Nessuna AI impostata» (trovato il 2026-10-12). Salvarne
        una nuova scrive nella casa attuale, che vince.
        """
        if PROVIDER_DEFAULTS[provider]["is_local"]:
            return ""
        path = LLMProviderManager._key_file_path(provider)
        if not path:
            return ""
        nomi = [os.path.basename(path)]
        if provider == LLMProvider.ANTHROPIC:
            nomi.append("anthropic_api_key.txt")      # Anthropic legacy filename
        cartelle = [os.path.dirname(path),
                    os.path.join(legacy_pyarchinit_home(), "bin")]
        for cartella in cartelle:
            for nome in nomi:
                candidato = os.path.join(cartella, nome)
                try:
                    if os.path.exists(candidato):
                        with open(candidato, "r") as fh:
                            chiave = fh.read().strip()
                        if chiave:
                            return chiave
                except OSError:
                    pass
        return ""

    @staticmethod
    def save_api_key(provider: LLMProvider, key: str) -> None:
        if PROVIDER_DEFAULTS[provider]["is_local"]:
            return
        path = LLMProviderManager._key_file_path(provider)
        if not path:
            return
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as fh:
            fh.write(key.strip())

    # -------------------------------------------------------------- settings

    @staticmethod
    def save_config(config: LLMConfig, scope: str = "default") -> None:
        """Persist config (provider, model, base_url) to QSettings.

        API keys are NOT saved here — they live in the dedicated key files.
        """
        from qgis.PyQt.QtCore import QSettings

        s = QSettings()
        prefix = f"{LLMProviderManager.SETTINGS_PREFIX}{scope}/"
        s.setValue(prefix + "provider", config.provider.value)
        s.setValue(prefix + "model", config.model)
        s.setValue(prefix + "base_url", config.base_url)

    @staticmethod
    def load_config(scope: str = "default") -> Optional[LLMConfig]:
        from qgis.PyQt.QtCore import QSettings

        s = QSettings()
        prefix = f"{LLMProviderManager.SETTINGS_PREFIX}{scope}/"
        provider_val = s.value(prefix + "provider", "", type=str)
        if not provider_val:
            return None
        try:
            provider = LLMProvider(provider_val)
        except ValueError:
            return None
        cfg = LLMConfig(
            provider=provider,
            model=s.value(prefix + "model", "", type=str),
            base_url=s.value(prefix + "base_url", "", type=str),
        )
        if cfg.needs_api_key:
            cfg.api_key = LLMProviderManager.get_api_key(provider)
        return cfg

    @staticmethod
    def resolve_config(
        scope: str = "default",
        fallback_provider: LLMProvider = LLMProvider.OPENAI,
    ) -> LLMConfig:
        """Return the saved config for ``scope``, or a sensible default.

        This is the single entry point callers should use when they just want
        "the AI config the user picked".
        """
        cfg = LLMProviderManager.load_config(scope)
        if cfg is None:
            cfg = LLMConfig(provider=fallback_provider)
            if cfg.needs_api_key:
                cfg.api_key = LLMProviderManager.get_api_key(fallback_provider)
            defaults = PROVIDER_DEFAULTS[fallback_provider]["default_models"]
            if defaults:
                cfg.model = defaults[0]
        return cfg
