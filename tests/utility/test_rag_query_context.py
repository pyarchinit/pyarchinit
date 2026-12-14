"""AI Query (RAG): the context is chosen from the user's question, not from
the instructions wrapped around it (14 Dec 2026, found trying PCSS).

The instructions say «tutte le risposte» and «statistiche»: matched against
them, every question became a «give me everything» one and the model got
only number/area/year of each unit, never the retrieved records. The
wrapper lives inside RAGQueryWorker.run, so this reads the source."""
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[2]
SRC = (SRC_DIR / "tabs" / "US_USM.py").read_text(encoding="utf-8")
WRAP_ALL = SRC[SRC.index("class SimpleGPT5Wrapper"):SRC.index("    def load_all_database_data(self):")]
WRAP = SRC[SRC.index("class SimpleGPT5Wrapper"):SRC.index('response = agent.invoke({"input": enhanced_prompt})')]


def test_le_parole_chiave_e_la_ricerca_guardano_la_domanda():
    assert 'search_q = str(getattr(self.parent_thread, "query", "") or query)' in WRAP
    assert "query_lower = search_q.lower()" in WRAP
    assert "query_lower = query.lower()" not in WRAP
    assert "similarity_search(search_q, k=k_docs)" in WRAP
    assert "_materials_summary(query)" not in WRAP


def test_le_istruzioni_farebbero_scattare_tutto():
    # why it matters: the wrapped prompt itself contains the trigger words
    prompt = SRC[SRC.index("enhanced_prompt = f\"\"\""):SRC.index('response = agent.invoke({"input": enhanced_prompt})')]
    assert "statistic" in prompt.lower()   # «statistic» is a materials-summary keyword


def test_la_scheda_della_us_nominata_entra_nel_contesto():
    assert WRAP.count("context = context + self._us_record_context(us_num)") == 2
    assert "def _us_record_context(self, us_num)" in WRAP


def test_la_chiave_openai_serve_solo_con_openai():
    body = SRC[SRC.index("    def execute_query(self):"):SRC.index("    def append_streaming_response(self, token):")]
    assert "cfg.needs_api_key" in body
    assert "Please set your OpenAI API key" not in body
    # the US form's «Apikey gpt» prompt only for OpenAI
    assert "cfg.provider == LLMProvider.OPENAI and self.parent and hasattr(self.parent, 'apikey_gpt')" in body
    assert body.index("cfg = self.llm_selector.get_config()") < body.index("apikey_gpt()")


# ── answers in the language the user writes in (14 Dec 2026) ─────────────────

def test_nessuna_finestra_ai_impone_l_italiano():
    t2s = (SRC_DIR / "modules" / "utility" / "textTosql.py").read_text(encoding="utf-8").lower()
    assert "in italiano" not in t2s and "in italian" not in t2s
    assert "usa sempre l'italiano" not in WRAP_ALL.lower()
    assert "risposta strutturata in italiano" not in WRAP_ALL.lower()
    assert WRAP_ALL.count("{same_language_rule(") >= 3


def test_la_regola_dice_la_lingua_della_domanda(monkeypatch):
    import sys
    sys.path.insert(0, str(SRC_DIR))
    from modules.utility import llm_providers as lp
    monkeypatch.setattr(lp, "ui_language", lambda: "Polish")
    rule = lp.same_language_rule()
    assert "same language the user wrote the question in" in rule and "Polish" in rule
    assert lp.LANGUAGE_NAMES["pl"] == "Polish" and lp.LANGUAGE_NAMES["el"] == "Greek"


def test_il_report_si_scrive_anche_in_polacco_catalano_romeno():
    for label in ("'Polski'", "'Català'", "'Română'"):
        assert label in SRC
    import ast
    tree = ast.parse(SRC)
    names = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                 and getattr(n.targets[0], "id", "") == "REPORT_LANGUAGE_NAMES")
    names = ast.literal_eval(names)
    assert names["Polski"] == "Polish" and names["Deutsch"] == "German"
    # le domande d'analisi delle lingue senza traduzione non sono più in italiano
    assert "Answer in {_ln}." in SRC


def test_il_report_chiede_la_chiave_openai_solo_con_openai():
    assert ("self.apikey_gpt() if llm_config.provider == LLMProvider.OPENAI else" in SRC)


def _report_helpers():
    import ast
    tree = ast.parse(SRC)
    keep = [n for n in tree.body if (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in
            ("REPORT_LANGUAGE_NAMES", "REPORT_SECTION_TITLES")) or (isinstance(n, ast.FunctionDef) and n.name in
            ("report_language_name", "report_section_title", "report_section_aliases"))]
    ns = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "US_USM", "exec"), ns)
    return ns


def test_i_titoli_del_report_nella_lingua_del_report():
    ns = _report_helpers()
    t = ns["report_section_title"]
    assert t("CONCLUSIONI", "English (UK)") == "CONCLUSIONS"
    assert t("INTRODUZIONE", "Polski") == "WSTĘP"
    assert t("CONCLUSIONI", "Italiano") == "CONCLUSIONI"
    assert ns["report_section_aliases"]()["ΣΥΜΠΕΡΑΣΜΑΤΑ"] == "CONCLUSIONI"
    for titles in ns["REPORT_SECTION_TITLES"].values():
        assert len(titles) == 7


def test_il_report_prende_solo_il_sito_e_le_us_come_numeri():
    assert "sito=None if table_name == 'site_table' else current_site" in SRC
    assert "lo <= _num(getattr(r, range_field, '')) <= hi" in SRC


def test_i_blocchi_di_claude_diventano_testo():
    import ast
    tree = ast.parse(SRC)
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "lc_text")
    ns = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "US_USM", "exec"), ns)
    t = ns["lc_text"]
    assert t([{"type": "thinking", "thinking": "hm"}, {"type": "text", "text": "US 8 "},
              {"type": "text", "text": "is a fill"}]) == "US 8 is a fill"
    assert t("plain") == "plain" and t(None) == ""
    assert 'chunk_text = lc_text(getattr(chunk, "content", ""))' in SRC


def test_ogni_chiamata_del_report_ripete_la_lingua():
    assert 'agent.language_name = report_language_name(dialog.get_selected_language())' in SRC
    assert 'LANGUAGE: write your whole answer in {_lang}' in SRC
