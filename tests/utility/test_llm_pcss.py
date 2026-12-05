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
    assert lp.LLMProviderManager.discover_models(P) == ["bielik:11b", "llama3:70b"]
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
