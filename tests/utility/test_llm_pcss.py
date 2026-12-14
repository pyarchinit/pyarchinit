"""PCSS «LLM as a service» come fornitore AI (Marcin Krystek a Emanuel,
2026-12-02: LiteLLM compatibile con OpenAI, per T7.4 di StratiGraph).

Si prova che la chiave PCSS vada a llm.hpc.psnc.pl e mai a OpenAI, che
l'elenco dei modelli venga da /v1/models senza embedding né parlato, e che
gli embedding del servizio siano usati quando ci sono."""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from modules.utility import llm_providers as lp  # noqa: E402

P = lp.LLMProvider.PCSS
BASE = "https://llm.hpc.psnc.pl/v1"


def _risposta(payload):
    class _Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False
    return _Resp(json.dumps(payload).encode("utf-8"))


_ELENCO = {"data": [
    {"id": "llama3:70b"}, {"id": "bielik:11b"}, {"id": "qwen2.5-vl:72b"},
    {"id": "bge-m3"}, {"id": "nomic-embed-text"}, {"id": "whisper-large-v3"},
]}


def test_pcss_e_un_fornitore_cloud_con_chiave_al_suo_indirizzo():
    d = lp.PROVIDER_DEFAULTS[P]
    assert d["base_url"] == BASE                      # psnc, non pcss: quello è il sito
    assert d["needs_api_key"] and not d["is_local"]
    cfg = lp.LLMConfig(provider=P, model="bielik:11b", api_key="k")
    assert cfg.base_url == BASE and cfg.uses_own_endpoint
    assert not lp.LLMConfig(provider=lp.LLMProvider.OPENAI).uses_own_endpoint
    assert not lp.LLMConfig(provider=lp.LLMProvider.ANTHROPIC).uses_own_endpoint
    assert lp.LLMConfig(provider=lp.LLMProvider.OLLAMA).uses_own_endpoint


def test_il_client_va_a_psnc_e_usa_max_tokens(monkeypatch):
    creati = []

    class _Client:
        def __init__(self, **kw):
            creati.append(kw)
            self.chat = self
            self.completions = self

        def create(self, **kw):
            creati.append(kw)
            return iter(())

    import types
    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=_Client))
    cfg = lp.LLMConfig(provider=P, model="bielik:11b", api_key="chiave-pcss")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "ciao"}], max_tokens=20) == ""
    assert creati[0] == {"api_key": "chiave-pcss", "base_url": BASE}
    assert creati[1]["max_tokens"] == 20 and "max_completion_tokens" not in creati[1]


def test_la_chiave_sta_in_un_file_suo(monkeypatch, tmp_path):
    monkeypatch.setattr(lp, "pyarchinit_home_bin", lambda: str(tmp_path))
    monkeypatch.setattr(lp, "legacy_pyarchinit_home", lambda: str(tmp_path / "vecchia"))
    lp.LLMProviderManager.save_api_key(P, " chiave-pcss \n")
    assert (tmp_path / "pcss_api_key.txt").read_text() == "chiave-pcss"
    assert lp.LLMProviderManager.get_api_key(P) == "chiave-pcss"
    assert lp.LLMProviderManager.get_api_key(lp.LLMProvider.OPENAI) == ""


def test_con_la_chiave_l_elenco_viene_da_v1_models_senza_embedding(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: "k"))
    visti = []

    def finto_urlopen(req, timeout=None):
        visti.append((req.full_url, {k.lower(): v for k, v in req.header_items()}))
        return _risposta(_ELENCO)
    monkeypatch.setattr(lp, "urlopen", finto_urlopen)

    modelli = lp.LLMProviderManager.discover_models(P)
    assert modelli == ["bielik:11b", "llama3:70b", "qwen2.5-vl:72b"]
    assert visti[0][0] == BASE + "/models"
    assert visti[0][1]["authorization"] == "Bearer k"

    assert lp.LLMProviderManager.discover_embedding_models(P) == ["bge-m3", "nomic-embed-text"]
    assert lp.LLMProviderManager.filter_vision_models(P, modelli) == ["qwen2.5-vl:72b"]


def test_senza_chiave_restano_i_modelli_della_documentazione(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: ""))
    chiamate = []
    monkeypatch.setattr(lp, "urlopen", lambda *a, **k: chiamate.append(a))
    assert lp.LLMProviderManager.discover_models(P) == ["Bielik-11B-v3.0-Instruct", "Mistral-Small-3.2:24b"]
    assert lp.LLMProviderManager.discover_embedding_models(P) == []
    assert chiamate == []


def test_gli_embedding_usano_il_modello_pcss_e_mai_la_chiave_altrove(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: "k"))
    monkeypatch.setattr(lp, "urlopen", lambda req, timeout=None: _risposta(_ELENCO))
    presi = []

    class _Emb:
        def __init__(self, **kw):
            presi.append(kw)

    import types
    monkeypatch.setitem(sys.modules, "langchain_openai",
                        types.SimpleNamespace(OpenAIEmbeddings=_Emb))
    cfg = lp.LLMConfig(provider=P, model="bielik:11b", api_key="chiave-pcss")
    lp.LLMProviderManager.build_embeddings(cfg)
    assert presi == [{"api_key": "chiave-pcss", "base_url": BASE, "model": "bge-m3"}]
    assert lp.LLMProviderManager.embeddings_signature(cfg) == f"local:{BASE}|bge-m3"


def test_il_selettore_e_le_catene_langchain_conoscono_pcss():
    widget = (_ROOT / "modules" / "utility" / "llm_selector_widget.py").read_text(encoding="utf-8")
    assert "LLMProvider.PCSS" in widget
    us = (_ROOT / "tabs" / "US_USM.py").read_text(encoding="utf-8")
    # ChatOpenAI costruito a mano: l'indirizzo va dato a ogni fornitore che
    # non è OpenAI, altrimenti la chiave PCSS finisce a api.openai.com.
    assert us.count("uses_own_endpoint") == 3
    assert 'if cfg.is_local:\n            kwargs["base_url"]' not in us


# ── 5.23.2: il servizio vero (chiave arrivata il 2026-12-14) ──────────────────

_MODELS = {"data": [{"id": i} for i in (
    "Bielik-11B-v3.0-Instruct", "Qwen3.8-27B", "Nanonets-OCR-s", "Z-Image-Turbo", "pl1131-02",
    "basal-omni-1.0-ultra-FP8", "Qwen3-Embedding-0.6B", "bge-reranker-v2-m3", "whisper-large-v3-turbo:0.8b")]}
_INFO = {"data": [{"model_name": n, "model_info": {"mode": m}} for n, m in (
    ("Bielik-11B-v3.0-Instruct", None), ("Qwen3.8-27B", None), ("Nanonets-OCR-s", None),
    ("Z-Image-Turbo", "image_generation"), ("basal-omni-1.0-ultra-FP8", "decisions"),
    ("Qwen3-Embedding-0.6B", "embedding"), ("bge-reranker-v2-m3", "rerank"),
    ("whisper-large-v3-turbo:0.8b", "audio_transcription"))]}


def test_l_elenco_tiene_solo_i_modelli_da_chat_serviti_per_la_chiave(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: "k"))
    monkeypatch.setattr(lp, "urlopen", lambda req, timeout=None: _risposta(
        _INFO if req.full_url.endswith("/model/info") else _MODELS))
    # niente OCR, immagini, «decisions», modelli non serviti (pl1131-02), nomi di ripiego
    assert lp.LLMProviderManager.discover_models(P) == ["Bielik-11B-v3.0-Instruct", "Qwen3.8-27B"]
    # il reranker non è un modello di embedding
    assert lp.LLMProviderManager.discover_embedding_models(P) == ["Qwen3-Embedding-0.6B"]


def _stream_client(monkeypatch, rounds):
    """A fake OpenAI client: each create() plays the next round of chunks."""
    import types
    calls = []

    def chunk(text=None, reasoning=None, finish=None):
        delta = types.SimpleNamespace(content=text, reasoning_content=reasoning)
        return types.SimpleNamespace(choices=[types.SimpleNamespace(delta=delta, finish_reason=finish)])

    class _Client:
        def __init__(self, **kw):
            self.chat = self
            self.completions = self

        def create(self, **kw):
            calls.append(kw)
            return iter([chunk(**c) for c in rounds[len(calls) - 1]])
    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=_Client))
    return calls


def test_un_modello_che_ragiona_senza_scrivere_viene_richiesto_senza_ragionamento(monkeypatch):
    calls = _stream_client(monkeypatch, [
        [{"reasoning": "hmm"}, {"reasoning": "…", "finish": "length"}],
        [{"text": "Una US è "}, {"text": "uno strato.", "finish": "stop"}]])
    cfg = lp.LLMConfig(provider=P, model="Qwen3.8-27B", api_key="k")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "US?"}], max_tokens=50) \
        == "Una US è uno strato."
    assert "extra_body" not in calls[0]
    assert calls[1]["extra_body"] == {"chat_template_kwargs": {"enable_thinking": False}}


def test_se_resta_senza_risposta_lo_dice(monkeypatch):
    import pytest
    _stream_client(monkeypatch, [[{"reasoning": "…", "finish": "length"}]] * 2)
    cfg = lp.LLMConfig(provider=P, model="Qwen3.8-27B", api_key="k")
    with pytest.raises(Exception, match="ragionare"):
        lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "US?"}], max_tokens=50)


def test_un_modello_che_risponde_non_viene_richiesto(monkeypatch):
    calls = _stream_client(monkeypatch, [[{"text": "ok", "finish": "stop"}]])
    cfg = lp.LLMConfig(provider=P, model="Mistral-Small-3.2:24b", api_key="k")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "x"}]) == "ok"
    assert len(calls) == 1


def test_le_finestre_delle_immagini_vedono_anche_ocr_e_gemma(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: "k"))
    elenco = {"data": [{"id": i} for i in (
        "Bielik-11B-v3.0-Instruct", "Nanonets-OCR-s", "Qwen3-VL-235B-A22B-Instruct-FP8",
        "gemma-4-26B-A4B-it", "Z-Image-Turbo")]}
    monkeypatch.setattr(lp, "urlopen", lambda req, timeout=None: _risposta(
        {"data": []} if req.full_url.endswith("/model/info") else elenco))
    # /model/info vuoto = il servizio non lo dice: vale il nome
    tutti = lp.LLMProviderManager.discover_models(P, vision=True)
    assert lp.LLMProviderManager.filter_vision_models(P, tutti) == [
        "Nanonets-OCR-s", "Qwen3-VL-235B-A22B-Instruct-FP8", "gemma-4-26B-A4B-it"]
    assert "Nanonets-OCR-s" not in lp.LLMProviderManager.discover_models(P)


def test_la_finestra_immagini_si_fida_di_cio_che_pcss_dichiara(monkeypatch):
    monkeypatch.setattr(lp.LLMProviderManager, "get_api_key", staticmethod(lambda p: "k"))
    monkeypatch.setattr(lp, "_DECLARED_VISION", set())
    elenco = {"data": [{"id": i} for i in ("Qwen3.8-27B", "gpt-oss_120b", "GLM-5.3-Flash", "Nanonets-OCR-s")]}
    info = {"data": [
        {"model_name": "Qwen3.8-27B", "model_info": {"mode": None, "vision": True}},
        {"model_name": "gpt-oss_120b", "model_info": {"mode": None, "vision": False}},
        {"model_name": "GLM-5.3-Flash", "model_info": {"mode": None, "vision": True}},
        {"model_name": "Nanonets-OCR-s", "model_info": {"mode": None, "vision": True}}]}
    monkeypatch.setattr(lp, "urlopen", lambda req, timeout=None: _risposta(
        info if req.full_url.endswith("/model/info") else elenco))
    tutti = lp.LLMProviderManager.discover_models(P, vision=True)
    assert lp.LLMProviderManager.filter_vision_models(P, tutti) == [
        "GLM-5.3-Flash", "Nanonets-OCR-s", "Qwen3.8-27B"]


def test_la_lingua_della_domanda():
    d = lp.detect_language
    assert d("Tell me about US 8: what it is") == "English"
    assert d("Czym jest jednostka stratygraficzna?") == "Polish"
    assert d("Πόσες μονάδες έχει η θέση;") == "Greek"
    assert d("Quali US sono riempimenti?") == "Italian"
    assert d("US 8") is None
    assert "Write your whole answer in Polish" in lp.same_language_rule("Ile jednostek ma stanowisko?")


def test_text2sql_trova_la_query_anche_dopo_i_trattini():
    import types
    sys.modules.setdefault("qgis", types.ModuleType("qgis"))
    from modules.utility.textTosql import MakeSQL
    sql, expl = MakeSQL.split_sql_and_explanation(
        "---\nSELECT COUNT(*) FROM us_table WHERE unita_tipo = 'US';\n---\nThis query counts.")
    assert sql.startswith("SELECT COUNT(*)") and expl == "This query counts."
    sql, expl = MakeSQL.split_sql_and_explanation("SELECT 1;\n---\nSpiegazione")
    assert sql == "SELECT 1;" and expl == "Spiegazione"


def test_il_catalano_con_la_dieresi_non_e_tedesco():
    d = lp.detect_language
    assert d("proporcionen una seqüència cronològica coherent que permet reconstruir la història d’ús") == "Catalan"
    assert d("Die Einheit liegt über der Mauer und ist älter") == "German"


class _FakeStream:
    def __init__(self, chunks):
        self.chunks = chunks

    def __iter__(self):
        return iter(self.chunks)


def _chunk(text=None, finish=None):
    import types
    return types.SimpleNamespace(choices=[types.SimpleNamespace(
        delta=types.SimpleNamespace(content=text), finish_reason=finish)])


def test_gpt5_e_oltre_senza_temperature_e_con_margine(monkeypatch):
    seen = {}

    class Client:
        class chat:
            class completions:
                @staticmethod
                def create(**kw):
                    seen.update(kw)
                    return _FakeStream([_chunk("SELECT 1"), _chunk(None, "stop")])
    monkeypatch.setattr(lp.LLMProviderManager, "get_chat_client", staticmethod(lambda c: Client))
    cfg = lp.LLMConfig(provider=lp.LLMProvider.OPENAI, model="gpt-6.1-sol", api_key="k")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "q"}],
                                      max_tokens=1500, temperature=0.1) == "SELECT 1"
    assert "temperature" not in seen
    assert seen["max_completion_tokens"] == 1500 + lp.OPENAI_REASONING_HEADROOM
    seen.clear()
    cfg = lp.LLMConfig(provider=lp.LLMProvider.OPENAI, model="gpt-4o-mini", api_key="k")
    lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "q"}], max_tokens=1500, temperature=0.1)
    assert seen["temperature"] == 0.1 and seen["max_tokens"] == 1500


def test_risposta_vuota_per_token_finiti_lo_dice(monkeypatch):
    class Client:
        class chat:
            class completions:
                @staticmethod
                def create(**kw):
                    return _FakeStream([_chunk(None, "length")])
    monkeypatch.setattr(lp.LLMProviderManager, "get_chat_client", staticmethod(lambda c: Client))
    cfg = lp.LLMConfig(provider=lp.LLMProvider.OPENAI, model="gpt-6.1-sol", api_key="k")
    import pytest
    with pytest.raises(RuntimeError, match="token"):
        lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "q"}], max_tokens=10)


class _AnthStream:
    def __init__(self, text):
        self.text_stream = iter([text])

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        import types
        return types.SimpleNamespace(stop_reason="end_turn")


def test_claude_5_senza_temperature(monkeypatch):
    calls = []

    class Client:
        class messages:
            @staticmethod
            def stream(**kw):
                calls.append(dict(kw))
                if "temperature" in kw:
                    raise RuntimeError("400 `temperature` is deprecated for this model.")
                return _AnthStream("ok")
    monkeypatch.setattr(lp.LLMProviderManager, "get_chat_client", staticmethod(lambda c: Client))
    cfg = lp.LLMConfig(provider=lp.LLMProvider.ANTHROPIC, model="claude-sonnet-5-5", api_key="k")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "q"}], temperature=0.1) == "ok"
    assert len(calls) == 1 and "temperature" not in calls[0]
    # a model not in the list that refuses it anyway: one retry without
    calls.clear()
    cfg = lp.LLMConfig(provider=lp.LLMProvider.ANTHROPIC, model="claude-next-9", api_key="k")
    assert lp.LLMProviderManager.chat(cfg, [{"role": "user", "content": "q"}], temperature=0.1) == "ok"
    assert len(calls) == 2 and "temperature" not in calls[1]
    assert lp.fixed_temperature_model(lp.LLMProvider.ANTHROPIC, "claude-fable-5-2")
    assert not lp.fixed_temperature_model(lp.LLMProvider.ANTHROPIC, "claude-sonnet-4-6")
