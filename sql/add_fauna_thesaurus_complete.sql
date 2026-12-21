-- =====================================================
-- Thesaurus della scheda Fauna (13.1–13.16), 11 lingue:
-- IT, EN, DE, FR, ES, AR, CA, RO, PT, EL, PL
-- Generato da modules/db/thesaurus_data/forms_<lingua>.json (5.30.0):
-- le stesse voci che gli updater aggiungono ai database. Prima le righe
-- non italiane erano senza accenti e, dal 13.11, disallineate dalle sigle.
-- Ripetibile su SQLite e PostgreSQL: una voce si salta se nella stessa
-- lingua, lista e codice c'è già la stessa sigla o lo stesso testo.
-- =====================================================

-- ===== 13.1 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contesto domestico', 'Contesto residenziale/abitativo', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='IT' AND (sigla='DOMESTICO' OR sigla_estesa='Contesto domestico'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Contesto rituale', 'Contesto cerimoniale/rituale', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='IT' AND (sigla='RITUALE' OR sigla_estesa='Contesto rituale'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contesto funerario', 'Contesto sepolcrale/funerario', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='IT' AND (sigla='FUNERARIO' OR sigla_estesa='Contesto funerario'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Contesto produttivo', 'Contesto artigianale/industriale', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='IT' AND (sigla='PRODUTTIVO' OR sigla_estesa='Contesto produttivo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Deposito rifiuti', 'Scarico/deposito di rifiuti', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='IT' AND (sigla='RIFIUTI' OR sigla_estesa='Deposito rifiuti'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Domestic context', 'Domestic/residential context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EN' AND (sigla='DOMESTICO' OR sigla_estesa='Domestic context'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Ritual context', 'Ritual/ceremonial context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EN' AND (sigla='RITUALE' OR sigla_estesa='Ritual context'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Funerary context', 'Burial/funerary context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EN' AND (sigla='FUNERARIO' OR sigla_estesa='Funerary context'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Industrial context', 'Industrial/workshop context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EN' AND (sigla='PRODUTTIVO' OR sigla_estesa='Industrial context'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Refuse deposit', 'Waste/refuse deposit', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EN' AND (sigla='RIFIUTI' OR sigla_estesa='Refuse deposit'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Haushaltskontext', 'Wohn-/Haushaltskontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='DE' AND (sigla='DOMESTICO' OR sigla_estesa='Haushaltskontext'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Ritueller Kontext', 'Zeremonieller/ritueller Kontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='DE' AND (sigla='RITUALE' OR sigla_estesa='Ritueller Kontext'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Grabkontext', 'Bestattungs-/Grabkontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='DE' AND (sigla='FUNERARIO' OR sigla_estesa='Grabkontext'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Werkstattkontext', 'Industrieller/Werkstattkontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='DE' AND (sigla='PRODUTTIVO' OR sigla_estesa='Werkstattkontext'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Abfallablagerung', 'Abfall-/Müllablagerung', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='DE' AND (sigla='RIFIUTI' OR sigla_estesa='Abfallablagerung'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contexte domestique', 'Contexte résidentiel/d''habitat', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='FR' AND (sigla='DOMESTICO' OR sigla_estesa='Contexte domestique'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Contexte rituel', 'Contexte cérémoniel/rituel', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='FR' AND (sigla='RITUALE' OR sigla_estesa='Contexte rituel'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contexte funéraire', 'Contexte sépulcral/funéraire', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='FR' AND (sigla='FUNERARIO' OR sigla_estesa='Contexte funéraire'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Contexte de production', 'Contexte artisanal/industriel', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='FR' AND (sigla='PRODUTTIVO' OR sigla_estesa='Contexte de production'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Dépôt de déchets', 'Dépotoir/dépôt de déchets', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='FR' AND (sigla='RIFIUTI' OR sigla_estesa='Dépôt de déchets'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contexto doméstico', 'Contexto residencial/habitacional', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='ES' AND (sigla='DOMESTICO' OR sigla_estesa='Contexto doméstico'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Contexto ritual', 'Contexto ceremonial/ritual', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='ES' AND (sigla='RITUALE' OR sigla_estesa='Contexto ritual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contexto funerario', 'Contexto sepulcral/funerario', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='ES' AND (sigla='FUNERARIO' OR sigla_estesa='Contexto funerario'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Contexto productivo', 'Contexto artesanal/industrial', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='ES' AND (sigla='PRODUTTIVO' OR sigla_estesa='Contexto productivo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Depósito de desechos', 'Vertedero/depósito de desechos', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='ES' AND (sigla='RIFIUTI' OR sigla_estesa='Depósito de desechos'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'سياق منزلي', 'سياق سكني/منزلي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='AR' AND (sigla='DOMESTICO' OR sigla_estesa='سياق منزلي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'سياق طقسي', 'سياق احتفالي/طقسي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='AR' AND (sigla='RITUALE' OR sigla_estesa='سياق طقسي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'سياق جنائزي', 'سياق دفن/جنائزي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='AR' AND (sigla='FUNERARIO' OR sigla_estesa='سياق جنائزي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'سياق إنتاجي', 'سياق صناعي/حرفي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='AR' AND (sigla='PRODUTTIVO' OR sigla_estesa='سياق إنتاجي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'ترسب نفايات', 'ترسب نفايات/مخلفات', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='AR' AND (sigla='RIFIUTI' OR sigla_estesa='ترسب نفايات'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Context domèstic', 'Context residencial/d''habitatge', '13.1', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='CA' AND (sigla='DOMESTICO' OR sigla_estesa='Context domèstic'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Context ritual', 'Context cerimonial/ritual', '13.1', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='CA' AND (sigla='RITUALE' OR sigla_estesa='Context ritual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Context funerari', 'Context sepulcral/funerari', '13.1', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='CA' AND (sigla='FUNERARIO' OR sigla_estesa='Context funerari'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Context productiu', 'Context artesanal/industrial', '13.1', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='CA' AND (sigla='PRODUTTIVO' OR sigla_estesa='Context productiu'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Dipòsit de deixalles', 'Abocament/dipòsit de deixalles', '13.1', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='CA' AND (sigla='RIFIUTI' OR sigla_estesa='Dipòsit de deixalles'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Context domestic', 'Context rezidențial/domestic', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='DOMESTICO' OR sigla_estesa='Context domestic'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Context ritual', 'Context ceremonial/ritual', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='RITUALE' OR sigla_estesa='Context ritual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Context funerar', 'Context sepulcral/funerar', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='FUNERARIO' OR sigla_estesa='Context funerar'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Context productiv', 'Context meșteșugăresc/industrial', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='PRODUTTIVO' OR sigla_estesa='Context productiv'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Depozit de deșeuri', 'Depunere de deșeuri/resturi', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='RIFIUTI' OR sigla_estesa='Depozit de deșeuri'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contexto doméstico', 'Contexto residencial/doméstico', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='DOMESTICO' OR sigla_estesa='Contexto doméstico'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Contexto ritual', 'Contexto cerimonial/ritual', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='RITUALE' OR sigla_estesa='Contexto ritual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contexto funerário', 'Contexto sepulcral/funerário', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='FUNERARIO' OR sigla_estesa='Contexto funerário'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Contexto produtivo', 'Contexto artesanal/industrial', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='PRODUTTIVO' OR sigla_estesa='Contexto produtivo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Depósito de lixo', 'Depósito de detritos/lixo', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='RIFIUTI' OR sigla_estesa='Depósito de lixo'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Οικιακό πλαίσιο', 'Οικιστικό/οικιακό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='DOMESTICO' OR sigla_estesa='Οικιακό πλαίσιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Τελετουργικό πλαίσιο', 'Τελετουργικό/λατρευτικό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='RITUALE' OR sigla_estesa='Τελετουργικό πλαίσιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Ταφικό πλαίσιο', 'Ταφικό/νεκρικό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='FUNERARIO' OR sigla_estesa='Ταφικό πλαίσιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Παραγωγικό πλαίσιο', 'Βιοτεχνικό/εργαστηριακό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='PRODUTTIVO' OR sigla_estesa='Παραγωγικό πλαίσιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Απόθεση απορριμμάτων', 'Απόθεση απορριμμάτων/λυμάτων', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='RIFIUTI' OR sigla_estesa='Απόθεση απορριμμάτων'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Kontekst domowy', 'Kontekst mieszkalny/domowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='DOMESTICO' OR sigla_estesa='Kontekst domowy'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Kontekst rytualny', 'Kontekst obrzędowy/rytualny', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='RITUALE' OR sigla_estesa='Kontekst rytualny'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Kontekst grobowy', 'Kontekst sepulkralny/grobowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='FUNERARIO' OR sigla_estesa='Kontekst grobowy'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Kontekst produkcyjny', 'Kontekst rzemieślniczy/przemysłowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='PRODUTTIVO' OR sigla_estesa='Kontekst produkcyjny'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Depozyt odpadków', 'Wysypisko/depozyt odpadków', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='RIFIUTI' OR sigla_estesa='Depozyt odpadków'));

-- ===== 13.2 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Raccolta manuale', 'Recupero manuale durante lo scavo', '13.2', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='IT' AND (sigla='MANUALE' OR sigla_estesa='Raccolta manuale'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Setacciatura', 'Recupero mediante setacciatura', '13.2', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='IT' AND (sigla='SETACCIO' OR sigla_estesa='Setacciatura'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flottazione', 'Recupero mediante flottazione', '13.2', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='IT' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flottazione'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Manual collection', 'Manual recovery during excavation', '13.2', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EN' AND (sigla='MANUALE' OR sigla_estesa='Manual collection'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Sieving', 'Recovery by sieving', '13.2', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EN' AND (sigla='SETACCIO' OR sigla_estesa='Sieving'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotation', 'Recovery by flotation', '13.2', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EN' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotation'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Handaufsammlung', 'Manuelle Bergung während der Grabung', '13.2', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='DE' AND (sigla='MANUALE' OR sigla_estesa='Handaufsammlung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Siebung', 'Bergung durch Siebung', '13.2', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='DE' AND (sigla='SETACCIO' OR sigla_estesa='Siebung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotation', 'Bergung durch Flotation', '13.2', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='DE' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotation'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Collecte manuelle', 'Récupération manuelle pendant la fouille', '13.2', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='FR' AND (sigla='MANUALE' OR sigla_estesa='Collecte manuelle'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Tamisage', 'Récupération par tamisage', '13.2', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='FR' AND (sigla='SETACCIO' OR sigla_estesa='Tamisage'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flottation', 'Récupération par flottation', '13.2', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='FR' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flottation'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Recogida manual', 'Recuperación manual durante la excavación', '13.2', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='ES' AND (sigla='MANUALE' OR sigla_estesa='Recogida manual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Cribado', 'Recuperación mediante cribado', '13.2', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='ES' AND (sigla='SETACCIO' OR sigla_estesa='Cribado'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotación', 'Recuperación mediante flotación', '13.2', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='ES' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotación'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'جمع يدوي', 'استرجاع يدوي أثناء الحفر', '13.2', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='AR' AND (sigla='MANUALE' OR sigla_estesa='جمع يدوي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'غربلة', 'استرجاع بواسطة الغربلة', '13.2', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='AR' AND (sigla='SETACCIO' OR sigla_estesa='غربلة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'تعويم', 'استرجاع بواسطة التعويم', '13.2', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='AR' AND (sigla='FLOTTAZIONE' OR sigla_estesa='تعويم'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Recollida manual', 'Recuperació manual durant l''excavació', '13.2', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='CA' AND (sigla='MANUALE' OR sigla_estesa='Recollida manual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Garbellat', 'Recuperació mitjançant garbellat', '13.2', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='CA' AND (sigla='SETACCIO' OR sigla_estesa='Garbellat'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotació', 'Recuperació mitjançant flotació', '13.2', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='CA' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotació'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Colectare manuală', 'Recuperare manuală în timpul săpăturii', '13.2', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='RO' AND (sigla='MANUALE' OR sigla_estesa='Colectare manuală'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Cernere', 'Recuperare prin cernere', '13.2', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='RO' AND (sigla='SETACCIO' OR sigla_estesa='Cernere'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotație', 'Recuperare prin flotație', '13.2', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='RO' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotație'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Recolha manual', 'Recolha manual durante a escavação', '13.2', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PT' AND (sigla='MANUALE' OR sigla_estesa='Recolha manual'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Crivagem', 'Recolha por crivagem', '13.2', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PT' AND (sigla='SETACCIO' OR sigla_estesa='Crivagem'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flutuação', 'Recolha por flutuação', '13.2', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PT' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flutuação'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Χειρωνακτική συλλογή', 'Χειρωνακτική περισυλλογή κατά την ανασκαφή', '13.2', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EL' AND (sigla='MANUALE' OR sigla_estesa='Χειρωνακτική συλλογή'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Κοσκίνισμα', 'Περισυλλογή με κοσκίνισμα', '13.2', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EL' AND (sigla='SETACCIO' OR sigla_estesa='Κοσκίνισμα'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Επίπλευση', 'Περισυλλογή με επίπλευση', '13.2', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='EL' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Επίπλευση'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANUALE', 'Zbieranie ręczne', 'Ręczne zbieranie podczas eksploracji', '13.2', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PL' AND (sigla='MANUALE' OR sigla_estesa='Zbieranie ręczne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SETACCIO', 'Przesiewanie', 'Pozyskanie przez przesiewanie', '13.2', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PL' AND (sigla='SETACCIO' OR sigla_estesa='Przesiewanie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FLOTTAZIONE', 'Flotacja', 'Pozyskanie przez flotację', '13.2', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.2' AND lingua='PL' AND (sigla='FLOTTAZIONE' OR sigla_estesa='Flotacja'));

-- ===== 13.3 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Accumulo naturale', 'Accumulo per cause naturali', '13.3', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='IT' AND (sigla='NATURALE' OR sigla_estesa='Accumulo naturale'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Accumulo antropico', 'Accumulo per attività umana', '13.3', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='IT' AND (sigla='ANTROPICO' OR sigla_estesa='Accumulo antropico'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Accumulo misto', 'Accumulo di origine mista', '13.3', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='IT' AND (sigla='MISTO' OR sigla_estesa='Accumulo misto'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Natural accumulation', 'Accumulation due to natural causes', '13.3', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EN' AND (sigla='NATURALE' OR sigla_estesa='Natural accumulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Anthropic accumulation', 'Accumulation due to human activity', '13.3', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EN' AND (sigla='ANTROPICO' OR sigla_estesa='Anthropic accumulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Mixed accumulation', 'Accumulation of mixed origin', '13.3', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EN' AND (sigla='MISTO' OR sigla_estesa='Mixed accumulation'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Natürliche Akkumulation', 'Akkumulation durch natürliche Ursachen', '13.3', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='DE' AND (sigla='NATURALE' OR sigla_estesa='Natürliche Akkumulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Anthropogene Akkumulation', 'Akkumulation durch menschliche Aktivität', '13.3', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='DE' AND (sigla='ANTROPICO' OR sigla_estesa='Anthropogene Akkumulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Gemischte Akkumulation', 'Akkumulation gemischten Ursprungs', '13.3', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='DE' AND (sigla='MISTO' OR sigla_estesa='Gemischte Akkumulation'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Accumulation naturelle', 'Accumulation d''origine naturelle', '13.3', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='FR' AND (sigla='NATURALE' OR sigla_estesa='Accumulation naturelle'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Accumulation anthropique', 'Accumulation due à l''activité humaine', '13.3', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='FR' AND (sigla='ANTROPICO' OR sigla_estesa='Accumulation anthropique'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Accumulation mixte', 'Accumulation d''origine mixte', '13.3', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='FR' AND (sigla='MISTO' OR sigla_estesa='Accumulation mixte'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Acumulación natural', 'Acumulación por causas naturales', '13.3', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='ES' AND (sigla='NATURALE' OR sigla_estesa='Acumulación natural'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Acumulación antrópica', 'Acumulación por actividad humana', '13.3', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='ES' AND (sigla='ANTROPICO' OR sigla_estesa='Acumulación antrópica'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Acumulación mixta', 'Acumulación de origen mixto', '13.3', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='ES' AND (sigla='MISTO' OR sigla_estesa='Acumulación mixta'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'تراكم طبيعي', 'تراكم لأسباب طبيعية', '13.3', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='AR' AND (sigla='NATURALE' OR sigla_estesa='تراكم طبيعي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'تراكم بشري', 'تراكم بفعل النشاط البشري', '13.3', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='AR' AND (sigla='ANTROPICO' OR sigla_estesa='تراكم بشري'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'تراكم مختلط', 'تراكم ذو أصل مختلط', '13.3', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='AR' AND (sigla='MISTO' OR sigla_estesa='تراكم مختلط'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Acumulació natural', 'Acumulació per causes naturals', '13.3', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='CA' AND (sigla='NATURALE' OR sigla_estesa='Acumulació natural'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Acumulació antròpica', 'Acumulació per activitat humana', '13.3', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='CA' AND (sigla='ANTROPICO' OR sigla_estesa='Acumulació antròpica'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Acumulació mixta', 'Acumulació d''origen mixt', '13.3', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='CA' AND (sigla='MISTO' OR sigla_estesa='Acumulació mixta'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Acumulare naturală', 'Acumulare din cauze naturale', '13.3', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='RO' AND (sigla='NATURALE' OR sigla_estesa='Acumulare naturală'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Acumulare antropică', 'Acumulare prin activitate umană', '13.3', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='RO' AND (sigla='ANTROPICO' OR sigla_estesa='Acumulare antropică'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Acumulare mixtă', 'Acumulare de origine mixtă', '13.3', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='RO' AND (sigla='MISTO' OR sigla_estesa='Acumulare mixtă'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Acumulação natural', 'Acumulação por causas naturais', '13.3', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PT' AND (sigla='NATURALE' OR sigla_estesa='Acumulação natural'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Acumulação antrópica', 'Acumulação por atividade humana', '13.3', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PT' AND (sigla='ANTROPICO' OR sigla_estesa='Acumulação antrópica'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Acumulação mista', 'Acumulação de origem mista', '13.3', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PT' AND (sigla='MISTO' OR sigla_estesa='Acumulação mista'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Φυσική συσσώρευση', 'Συσσώρευση από φυσικά αίτια', '13.3', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EL' AND (sigla='NATURALE' OR sigla_estesa='Φυσική συσσώρευση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Ανθρωπογενής συσσώρευση', 'Συσσώρευση από ανθρώπινη δραστηριότητα', '13.3', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EL' AND (sigla='ANTROPICO' OR sigla_estesa='Ανθρωπογενής συσσώρευση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Μικτή συσσώρευση', 'Συσσώρευση μικτής προέλευσης', '13.3', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='EL' AND (sigla='MISTO' OR sigla_estesa='Μικτή συσσώρευση'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NATURALE', 'Nagromadzenie naturalne', 'Nagromadzenie z przyczyn naturalnych', '13.3', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PL' AND (sigla='NATURALE' OR sigla_estesa='Nagromadzenie naturalne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ANTROPICO', 'Nagromadzenie antropogeniczne', 'Nagromadzenie w wyniku działalności człowieka', '13.3', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PL' AND (sigla='ANTROPICO' OR sigla_estesa='Nagromadzenie antropogeniczne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MISTO', 'Nagromadzenie mieszane', 'Nagromadzenie o mieszanym pochodzeniu', '13.3', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.3' AND lingua='PL' AND (sigla='MISTO' OR sigla_estesa='Nagromadzenie mieszane'));

-- ===== 13.4 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Deposizione primaria', 'Deposizione in situ', '13.4', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='IT' AND (sigla='PRIMARIA' OR sigla_estesa='Deposizione primaria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Deposizione secondaria', 'Deposizione dopo spostamento', '13.4', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='IT' AND (sigla='SECONDARIA' OR sigla_estesa='Deposizione secondaria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Deposizione rimaneggiata', 'Deposizione disturbata', '13.4', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='IT' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Deposizione rimaneggiata'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Primary deposition', 'In situ deposition', '13.4', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EN' AND (sigla='PRIMARIA' OR sigla_estesa='Primary deposition'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Secondary deposition', 'Deposition after displacement', '13.4', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EN' AND (sigla='SECONDARIA' OR sigla_estesa='Secondary deposition'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Reworked deposition', 'Disturbed deposition', '13.4', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EN' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Reworked deposition'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Primäre Ablagerung', 'Ablagerung in situ', '13.4', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='DE' AND (sigla='PRIMARIA' OR sigla_estesa='Primäre Ablagerung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Sekundäre Ablagerung', 'Ablagerung nach Verlagerung', '13.4', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='DE' AND (sigla='SECONDARIA' OR sigla_estesa='Sekundäre Ablagerung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Umgelagerte Ablagerung', 'Gestörte Ablagerung', '13.4', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='DE' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Umgelagerte Ablagerung'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Dépôt primaire', 'Dépôt in situ', '13.4', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='FR' AND (sigla='PRIMARIA' OR sigla_estesa='Dépôt primaire'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Dépôt secondaire', 'Dépôt après déplacement', '13.4', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='FR' AND (sigla='SECONDARIA' OR sigla_estesa='Dépôt secondaire'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Dépôt remanié', 'Dépôt perturbé', '13.4', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='FR' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Dépôt remanié'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Deposición primaria', 'Deposición in situ', '13.4', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='ES' AND (sigla='PRIMARIA' OR sigla_estesa='Deposición primaria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Deposición secundaria', 'Deposición tras desplazamiento', '13.4', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='ES' AND (sigla='SECONDARIA' OR sigla_estesa='Deposición secundaria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Deposición removida', 'Deposición alterada', '13.4', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='ES' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Deposición removida'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'ترسيب أولي', 'ترسيب في الموضع', '13.4', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='AR' AND (sigla='PRIMARIA' OR sigla_estesa='ترسيب أولي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'ترسيب ثانوي', 'ترسيب بعد النقل', '13.4', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='AR' AND (sigla='SECONDARIA' OR sigla_estesa='ترسيب ثانوي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'ترسيب مقلّب', 'ترسيب مضطرب', '13.4', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='AR' AND (sigla='RIMANEGGIATA' OR sigla_estesa='ترسيب مقلّب'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Deposició primària', 'Deposició in situ', '13.4', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='CA' AND (sigla='PRIMARIA' OR sigla_estesa='Deposició primària'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Deposició secundària', 'Deposició després de desplaçament', '13.4', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='CA' AND (sigla='SECONDARIA' OR sigla_estesa='Deposició secundària'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Deposició remenada', 'Deposició alterada', '13.4', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='CA' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Deposició remenada'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Depunere primară', 'Depunere in situ', '13.4', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='RO' AND (sigla='PRIMARIA' OR sigla_estesa='Depunere primară'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Depunere secundară', 'Depunere după deplasare', '13.4', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='RO' AND (sigla='SECONDARIA' OR sigla_estesa='Depunere secundară'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Depunere remaniată', 'Depunere perturbată', '13.4', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='RO' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Depunere remaniată'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Deposição primária', 'Deposição in situ', '13.4', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PT' AND (sigla='PRIMARIA' OR sigla_estesa='Deposição primária'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Deposição secundária', 'Deposição após deslocação', '13.4', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PT' AND (sigla='SECONDARIA' OR sigla_estesa='Deposição secundária'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Deposição remexida', 'Deposição perturbada', '13.4', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PT' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Deposição remexida'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Πρωτογενής απόθεση', 'Απόθεση in situ', '13.4', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EL' AND (sigla='PRIMARIA' OR sigla_estesa='Πρωτογενής απόθεση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Δευτερογενής απόθεση', 'Απόθεση μετά από μετακίνηση', '13.4', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EL' AND (sigla='SECONDARIA' OR sigla_estesa='Δευτερογενής απόθεση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Διαταραγμένη απόθεση', 'Διαταραγμένη απόθεση', '13.4', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='EL' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Διαταραγμένη απόθεση'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRIMARIA', 'Depozycja pierwotna', 'Depozycja in situ', '13.4', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PL' AND (sigla='PRIMARIA' OR sigla_estesa='Depozycja pierwotna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SECONDARIA', 'Depozycja wtórna', 'Depozycja po przemieszczeniu', '13.4', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PL' AND (sigla='SECONDARIA' OR sigla_estesa='Depozycja wtórna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIMANEGGIATA', 'Depozycja przemieszana', 'Depozycja zaburzona', '13.4', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.4' AND lingua='PL' AND (sigla='RIMANEGGIATA' OR sigla_estesa='Depozycja przemieszana'));

-- ===== 13.5 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Integro', 'Osso completo', '13.5', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='IT' AND (sigla='INTEGRO' OR sigla_estesa='Integro'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Frammentato', 'Osso frammentato', '13.5', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='IT' AND (sigla='FRAMMENTATO' OR sigla_estesa='Frammentato'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parziale', 'Osso parzialmente conservato', '13.5', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='IT' AND (sigla='PARZIALE' OR sigla_estesa='Parziale'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Complete', 'Complete bone', '13.5', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EN' AND (sigla='INTEGRO' OR sigla_estesa='Complete'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmented', 'Fragmented bone', '13.5', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EN' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmented'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partial', 'Partially preserved bone', '13.5', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EN' AND (sigla='PARZIALE' OR sigla_estesa='Partial'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Vollständig', 'Vollständiger Knochen', '13.5', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='DE' AND (sigla='INTEGRO' OR sigla_estesa='Vollständig'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentiert', 'Fragmentierter Knochen', '13.5', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='DE' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentiert'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Teilweise', 'Teilweise erhaltener Knochen', '13.5', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='DE' AND (sigla='PARZIALE' OR sigla_estesa='Teilweise'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Entier', 'Os complet', '13.5', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='FR' AND (sigla='INTEGRO' OR sigla_estesa='Entier'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmenté', 'Os fragmenté', '13.5', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='FR' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmenté'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partiel', 'Os partiellement conservé', '13.5', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='FR' AND (sigla='PARZIALE' OR sigla_estesa='Partiel'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Íntegro', 'Hueso completo', '13.5', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='ES' AND (sigla='INTEGRO' OR sigla_estesa='Íntegro'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentado', 'Hueso fragmentado', '13.5', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='ES' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentado'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Hueso parcialmente conservado', '13.5', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='ES' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'سليم', 'عظم كامل', '13.5', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='AR' AND (sigla='INTEGRO' OR sigla_estesa='سليم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'مجزأ', 'عظم مجزأ', '13.5', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='AR' AND (sigla='FRAMMENTATO' OR sigla_estesa='مجزأ'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'جزئي', 'عظم محفوظ جزئيا', '13.5', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='AR' AND (sigla='PARZIALE' OR sigla_estesa='جزئي'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Íntegre', 'Os complet', '13.5', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='CA' AND (sigla='INTEGRO' OR sigla_estesa='Íntegre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentat', 'Os fragmentat', '13.5', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='CA' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentat'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Os parcialment conservat', '13.5', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='CA' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Întreg', 'Os complet', '13.5', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='RO' AND (sigla='INTEGRO' OR sigla_estesa='Întreg'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentat', 'Os fragmentat', '13.5', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='RO' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentat'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parțial', 'Os parțial conservat', '13.5', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='RO' AND (sigla='PARZIALE' OR sigla_estesa='Parțial'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Íntegro', 'Osso completo', '13.5', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PT' AND (sigla='INTEGRO' OR sigla_estesa='Íntegro'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentado', 'Osso fragmentado', '13.5', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PT' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentado'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Osso parcialmente conservado', '13.5', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PT' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Ακέραιο', 'Ακέραιο οστό', '13.5', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EL' AND (sigla='INTEGRO' OR sigla_estesa='Ακέραιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Θραυσματικό', 'Θραυσματικό οστό', '13.5', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EL' AND (sigla='FRAMMENTATO' OR sigla_estesa='Θραυσματικό'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Μερικό', 'Οστό μερικώς σωζόμενο', '13.5', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='EL' AND (sigla='PARZIALE' OR sigla_estesa='Μερικό'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTEGRO', 'Kompletna', 'Kość kompletna', '13.5', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PL' AND (sigla='INTEGRO' OR sigla_estesa='Kompletna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FRAMMENTATO', 'Fragmentaryczna', 'Kość pofragmentowana', '13.5', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PL' AND (sigla='FRAMMENTATO' OR sigla_estesa='Fragmentaryczna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Częściowa', 'Kość częściowo zachowana', '13.5', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.5' AND lingua='PL' AND (sigla='PARZIALE' OR sigla_estesa='Częściowa'));

-- ===== 13.6 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Buono', 'Buono stato di conservazione', '13.6', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='IT' AND (sigla='BUONO' OR sigla_estesa='Buono'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mediocre', 'Stato di conservazione mediocre', '13.6', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='IT' AND (sigla='MEDIOCRE' OR sigla_estesa='Mediocre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Cattivo', 'Cattivo stato di conservazione', '13.6', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='IT' AND (sigla='CATTIVO' OR sigla_estesa='Cattivo'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Good', 'Good state of preservation', '13.6', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EN' AND (sigla='BUONO' OR sigla_estesa='Good'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Fair', 'Fair state of preservation', '13.6', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EN' AND (sigla='MEDIOCRE' OR sigla_estesa='Fair'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Poor', 'Poor state of preservation', '13.6', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EN' AND (sigla='CATTIVO' OR sigla_estesa='Poor'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Gut', 'Guter Erhaltungszustand', '13.6', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='DE' AND (sigla='BUONO' OR sigla_estesa='Gut'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mäßig', 'Mäßiger Erhaltungszustand', '13.6', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='DE' AND (sigla='MEDIOCRE' OR sigla_estesa='Mäßig'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Schlecht', 'Schlechter Erhaltungszustand', '13.6', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='DE' AND (sigla='CATTIVO' OR sigla_estesa='Schlecht'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Bon', 'Bon état de conservation', '13.6', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='FR' AND (sigla='BUONO' OR sigla_estesa='Bon'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Médiocre', 'État de conservation médiocre', '13.6', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='FR' AND (sigla='MEDIOCRE' OR sigla_estesa='Médiocre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Mauvais', 'Mauvais état de conservation', '13.6', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='FR' AND (sigla='CATTIVO' OR sigla_estesa='Mauvais'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Bueno', 'Buen estado de conservación', '13.6', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='ES' AND (sigla='BUONO' OR sigla_estesa='Bueno'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mediocre', 'Estado de conservación mediocre', '13.6', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='ES' AND (sigla='MEDIOCRE' OR sigla_estesa='Mediocre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Malo', 'Mal estado de conservación', '13.6', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='ES' AND (sigla='CATTIVO' OR sigla_estesa='Malo'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'جيد', 'حالة حفظ جيدة', '13.6', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='AR' AND (sigla='BUONO' OR sigla_estesa='جيد'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'متوسط الجودة', 'حالة حفظ متوسطة', '13.6', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='AR' AND (sigla='MEDIOCRE' OR sigla_estesa='متوسط الجودة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'سيئ', 'حالة حفظ سيئة', '13.6', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='AR' AND (sigla='CATTIVO' OR sigla_estesa='سيئ'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Bo', 'Bon estat de conservació', '13.6', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='CA' AND (sigla='BUONO' OR sigla_estesa='Bo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mediocre', 'Estat de conservació mediocre', '13.6', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='CA' AND (sigla='MEDIOCRE' OR sigla_estesa='Mediocre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Dolent', 'Mal estat de conservació', '13.6', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='CA' AND (sigla='CATTIVO' OR sigla_estesa='Dolent'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Bun', 'Stare bună de conservare', '13.6', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='RO' AND (sigla='BUONO' OR sigla_estesa='Bun'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mediocru', 'Stare de conservare mediocră', '13.6', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='RO' AND (sigla='MEDIOCRE' OR sigla_estesa='Mediocru'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Rău', 'Stare proastă de conservare', '13.6', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='RO' AND (sigla='CATTIVO' OR sigla_estesa='Rău'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Bom', 'Bom estado de conservação', '13.6', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PT' AND (sigla='BUONO' OR sigla_estesa='Bom'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Medíocre', 'Estado de conservação medíocre', '13.6', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PT' AND (sigla='MEDIOCRE' OR sigla_estesa='Medíocre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Mau', 'Mau estado de conservação', '13.6', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PT' AND (sigla='CATTIVO' OR sigla_estesa='Mau'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Καλή', 'Καλή κατάσταση διατήρησης', '13.6', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EL' AND (sigla='BUONO' OR sigla_estesa='Καλή'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Μέτρια', 'Μέτρια κατάσταση διατήρησης', '13.6', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EL' AND (sigla='MEDIOCRE' OR sigla_estesa='Μέτρια'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Κακή', 'Κακή κατάσταση διατήρησης', '13.6', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='EL' AND (sigla='CATTIVO' OR sigla_estesa='Κακή'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BUONO', 'Dobry', 'Dobry stan zachowania', '13.6', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PL' AND (sigla='BUONO' OR sigla_estesa='Dobry'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIOCRE', 'Mierny', 'Mierny stan zachowania', '13.6', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PL' AND (sigla='MEDIOCRE' OR sigla_estesa='Mierny'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CATTIVO', 'Zły', 'Zły stan zachowania', '13.6', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.6' AND lingua='PL' AND (sigla='CATTIVO' OR sigla_estesa='Zły'));

-- ===== 13.7 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Alta affidabilità', 'Alta affidabilità stratigrafica', '13.7', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='IT' AND (sigla='ALTA' OR sigla_estesa='Alta affidabilità'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Media affidabilità', 'Media affidabilità stratigrafica', '13.7', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='IT' AND (sigla='MEDIA' OR sigla_estesa='Media affidabilità'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Bassa affidabilità', 'Bassa affidabilità stratigrafica', '13.7', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='IT' AND (sigla='BASSA' OR sigla_estesa='Bassa affidabilità'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'High reliability', 'High stratigraphic reliability', '13.7', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EN' AND (sigla='ALTA' OR sigla_estesa='High reliability'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Medium reliability', 'Medium stratigraphic reliability', '13.7', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EN' AND (sigla='MEDIA' OR sigla_estesa='Medium reliability'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Low reliability', 'Low stratigraphic reliability', '13.7', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EN' AND (sigla='BASSA' OR sigla_estesa='Low reliability'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Hohe Zuverlässigkeit', 'Hohe stratigraphische Zuverlässigkeit', '13.7', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='DE' AND (sigla='ALTA' OR sigla_estesa='Hohe Zuverlässigkeit'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Mittlere Zuverlässigkeit', 'Mittlere stratigraphische Zuverlässigkeit', '13.7', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='DE' AND (sigla='MEDIA' OR sigla_estesa='Mittlere Zuverlässigkeit'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Geringe Zuverlässigkeit', 'Geringe stratigraphische Zuverlässigkeit', '13.7', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='DE' AND (sigla='BASSA' OR sigla_estesa='Geringe Zuverlässigkeit'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Fiabilité élevée', 'Fiabilité stratigraphique élevée', '13.7', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='FR' AND (sigla='ALTA' OR sigla_estesa='Fiabilité élevée'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Fiabilité moyenne', 'Fiabilité stratigraphique moyenne', '13.7', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='FR' AND (sigla='MEDIA' OR sigla_estesa='Fiabilité moyenne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Fiabilité faible', 'Fiabilité stratigraphique faible', '13.7', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='FR' AND (sigla='BASSA' OR sigla_estesa='Fiabilité faible'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Fiabilidad alta', 'Fiabilidad estratigráfica alta', '13.7', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='ES' AND (sigla='ALTA' OR sigla_estesa='Fiabilidad alta'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Fiabilidad media', 'Fiabilidad estratigráfica media', '13.7', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='ES' AND (sigla='MEDIA' OR sigla_estesa='Fiabilidad media'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Fiabilidad baja', 'Fiabilidad estratigráfica baja', '13.7', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='ES' AND (sigla='BASSA' OR sigla_estesa='Fiabilidad baja'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'موثوقية عالية', 'موثوقية طبقية عالية', '13.7', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='AR' AND (sigla='ALTA' OR sigla_estesa='موثوقية عالية'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'موثوقية متوسطة', 'موثوقية طبقية متوسطة', '13.7', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='AR' AND (sigla='MEDIA' OR sigla_estesa='موثوقية متوسطة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'موثوقية منخفضة', 'موثوقية طبقية منخفضة', '13.7', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='AR' AND (sigla='BASSA' OR sigla_estesa='موثوقية منخفضة'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Fiabilitat alta', 'Fiabilitat estratigràfica alta', '13.7', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='CA' AND (sigla='ALTA' OR sigla_estesa='Fiabilitat alta'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Fiabilitat mitjana', 'Fiabilitat estratigràfica mitjana', '13.7', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='CA' AND (sigla='MEDIA' OR sigla_estesa='Fiabilitat mitjana'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Fiabilitat baixa', 'Fiabilitat estratigràfica baixa', '13.7', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='CA' AND (sigla='BASSA' OR sigla_estesa='Fiabilitat baixa'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Fiabilitate ridicată', 'Fiabilitate stratigrafică ridicată', '13.7', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='RO' AND (sigla='ALTA' OR sigla_estesa='Fiabilitate ridicată'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Fiabilitate medie', 'Fiabilitate stratigrafică medie', '13.7', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='RO' AND (sigla='MEDIA' OR sigla_estesa='Fiabilitate medie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Fiabilitate scăzută', 'Fiabilitate stratigrafică scăzută', '13.7', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='RO' AND (sigla='BASSA' OR sigla_estesa='Fiabilitate scăzută'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Fiabilidade alta', 'Fiabilidade estratigráfica alta', '13.7', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PT' AND (sigla='ALTA' OR sigla_estesa='Fiabilidade alta'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Fiabilidade média', 'Fiabilidade estratigráfica média', '13.7', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PT' AND (sigla='MEDIA' OR sigla_estesa='Fiabilidade média'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Fiabilidade baixa', 'Fiabilidade estratigráfica baixa', '13.7', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PT' AND (sigla='BASSA' OR sigla_estesa='Fiabilidade baixa'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Υψηλή αξιοπιστία', 'Υψηλή στρωματογραφική αξιοπιστία', '13.7', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EL' AND (sigla='ALTA' OR sigla_estesa='Υψηλή αξιοπιστία'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Μέση αξιοπιστία', 'Μέση στρωματογραφική αξιοπιστία', '13.7', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EL' AND (sigla='MEDIA' OR sigla_estesa='Μέση αξιοπιστία'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Χαμηλή αξιοπιστία', 'Χαμηλή στρωματογραφική αξιοπιστία', '13.7', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='EL' AND (sigla='BASSA' OR sigla_estesa='Χαμηλή αξιοπιστία'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ALTA', 'Wysoka wiarygodność', 'Wysoka wiarygodność stratygraficzna', '13.7', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PL' AND (sigla='ALTA' OR sigla_estesa='Wysoka wiarygodność'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MEDIA', 'Średnia wiarygodność', 'Średnia wiarygodność stratygraficzna', '13.7', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PL' AND (sigla='MEDIA' OR sigla_estesa='Średnia wiarygodność'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSA', 'Niska wiarygodność', 'Niska wiarygodność stratygraficzna', '13.7', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.7' AND lingua='PL' AND (sigla='BASSA' OR sigla_estesa='Niska wiarygodność'));

-- ===== 13.8 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Assenti', 'Nessuna traccia di combustione', '13.8', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='IT' AND (sigla='ASSENTI' OR sigla_estesa='Assenti'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Presenti', 'Tracce di combustione presenti', '13.8', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='IT' AND (sigla='PRESENTI' OR sigla_estesa='Presenti'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Diffuse', 'Tracce di combustione diffuse', '13.8', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='IT' AND (sigla='DIFFUSE' OR sigla_estesa='Diffuse'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Absent', 'No traces of burning', '13.8', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EN' AND (sigla='ASSENTI' OR sigla_estesa='Absent'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Present', 'Traces of burning present', '13.8', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EN' AND (sigla='PRESENTI' OR sigla_estesa='Present'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Widespread', 'Widespread traces of burning', '13.8', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EN' AND (sigla='DIFFUSE' OR sigla_estesa='Widespread'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Fehlend', 'Keine Brandspuren', '13.8', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='DE' AND (sigla='ASSENTI' OR sigla_estesa='Fehlend'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Vorhanden', 'Brandspuren vorhanden', '13.8', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='DE' AND (sigla='PRESENTI' OR sigla_estesa='Vorhanden'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Ausgedehnt', 'Ausgedehnte Brandspuren', '13.8', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='DE' AND (sigla='DIFFUSE' OR sigla_estesa='Ausgedehnt'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Absentes', 'Aucune trace de combustion', '13.8', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='FR' AND (sigla='ASSENTI' OR sigla_estesa='Absentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Présentes', 'Traces de combustion présentes', '13.8', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='FR' AND (sigla='PRESENTI' OR sigla_estesa='Présentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Diffuses', 'Traces de combustion diffuses', '13.8', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='FR' AND (sigla='DIFFUSE' OR sigla_estesa='Diffuses'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Ausentes', 'Ninguna huella de combustión', '13.8', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='ES' AND (sigla='ASSENTI' OR sigla_estesa='Ausentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Presentes', 'Huellas de combustión presentes', '13.8', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='ES' AND (sigla='PRESENTI' OR sigla_estesa='Presentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Difusas', 'Huellas de combustión difusas', '13.8', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='ES' AND (sigla='DIFFUSE' OR sigla_estesa='Difusas'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'غائبة', 'لا توجد آثار احتراق', '13.8', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='AR' AND (sigla='ASSENTI' OR sigla_estesa='غائبة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'موجودة', 'آثار احتراق موجودة', '13.8', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='AR' AND (sigla='PRESENTI' OR sigla_estesa='موجودة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'منتشرة', 'آثار احتراق منتشرة', '13.8', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='AR' AND (sigla='DIFFUSE' OR sigla_estesa='منتشرة'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Absents', 'Cap traça de combustió', '13.8', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='CA' AND (sigla='ASSENTI' OR sigla_estesa='Absents'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Presents', 'Traces de combustió presents', '13.8', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='CA' AND (sigla='PRESENTI' OR sigla_estesa='Presents'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Difuses', 'Traces de combustió difuses', '13.8', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='CA' AND (sigla='DIFFUSE' OR sigla_estesa='Difuses'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Absente', 'Nicio urmă de ardere', '13.8', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='RO' AND (sigla='ASSENTI' OR sigla_estesa='Absente'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Prezente', 'Urme de ardere prezente', '13.8', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='RO' AND (sigla='PRESENTI' OR sigla_estesa='Prezente'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Difuze', 'Urme de ardere difuze', '13.8', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='RO' AND (sigla='DIFFUSE' OR sigla_estesa='Difuze'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Ausentes', 'Nenhum vestígio de combustão', '13.8', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PT' AND (sigla='ASSENTI' OR sigla_estesa='Ausentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Presentes', 'Vestígios de combustão presentes', '13.8', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PT' AND (sigla='PRESENTI' OR sigla_estesa='Presentes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Difusas', 'Vestígios de combustão difusos', '13.8', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PT' AND (sigla='DIFFUSE' OR sigla_estesa='Difusas'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Απόντα', 'Κανένα ίχνος καύσης', '13.8', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EL' AND (sigla='ASSENTI' OR sigla_estesa='Απόντα'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Παρόντα', 'Υπάρχουν ίχνη καύσης', '13.8', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EL' AND (sigla='PRESENTI' OR sigla_estesa='Παρόντα'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Διάχυτα', 'Διάχυτα ίχνη καύσης', '13.8', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='EL' AND (sigla='DIFFUSE' OR sigla_estesa='Διάχυτα'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASSENTI', 'Brak', 'Brak śladów spalenia', '13.8', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PL' AND (sigla='ASSENTI' OR sigla_estesa='Brak'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRESENTI', 'Obecne', 'Obecne ślady spalenia', '13.8', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PL' AND (sigla='PRESENTI' OR sigla_estesa='Obecne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIFFUSE', 'Rozległe', 'Rozległe ślady spalenia', '13.8', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.8' AND lingua='PL' AND (sigla='DIFFUSE' OR sigla_estesa='Rozległe'));

-- ===== 13.9 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonizzazione', 'Combustione con carbonizzazione', '13.9', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='IT' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonizzazione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcinazione', 'Combustione con calcinazione', '13.9', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='IT' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcinazione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parziale', 'Combustione parziale', '13.9', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='IT' AND (sigla='PARZIALE' OR sigla_estesa='Parziale'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonization', 'Burning with carbonization', '13.9', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EN' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonization'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcination', 'Burning with calcination', '13.9', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EN' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcination'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partial', 'Partial burning', '13.9', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EN' AND (sigla='PARZIALE' OR sigla_estesa='Partial'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Verkohlung', 'Verbrennung mit Verkohlung', '13.9', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='DE' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Verkohlung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Kalzinierung', 'Verbrennung mit Kalzinierung', '13.9', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='DE' AND (sigla='CALCINAZIONE' OR sigla_estesa='Kalzinierung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Teilweise', 'Teilweise Verbrennung', '13.9', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='DE' AND (sigla='PARZIALE' OR sigla_estesa='Teilweise'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonisation', 'Combustion avec carbonisation', '13.9', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='FR' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonisation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcination', 'Combustion avec calcination', '13.9', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='FR' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcination'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partielle', 'Combustion partielle', '13.9', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='FR' AND (sigla='PARZIALE' OR sigla_estesa='Partielle'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonización', 'Combustión con carbonización', '13.9', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='ES' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonización'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcinación', 'Combustión con calcinación', '13.9', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='ES' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcinación'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Combustión parcial', '13.9', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='ES' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'تفحم', 'احتراق مع تفحم', '13.9', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='AR' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='تفحم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'تكلس', 'احتراق مع تكلس', '13.9', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='AR' AND (sigla='CALCINAZIONE' OR sigla_estesa='تكلس'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'جزئي', 'احتراق جزئي', '13.9', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='AR' AND (sigla='PARZIALE' OR sigla_estesa='جزئي'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonització', 'Combustió amb carbonització', '13.9', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='CA' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonització'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcinació', 'Combustió amb calcinació', '13.9', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='CA' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcinació'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Combustió parcial', '13.9', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='CA' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonizare', 'Ardere cu carbonizare', '13.9', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='RO' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonizare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcinare', 'Ardere cu calcinare', '13.9', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='RO' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcinare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parțială', 'Ardere parțială', '13.9', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='RO' AND (sigla='PARZIALE' OR sigla_estesa='Parțială'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Carbonização', 'Combustão com carbonização', '13.9', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PT' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Carbonização'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Calcinação', 'Combustão com calcinação', '13.9', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PT' AND (sigla='CALCINAZIONE' OR sigla_estesa='Calcinação'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Combustão parcial', '13.9', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PT' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Απανθράκωση', 'Καύση με απανθράκωση', '13.9', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EL' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Απανθράκωση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Ασβεστοποίηση', 'Καύση με ασβεστοποίηση', '13.9', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EL' AND (sigla='CALCINAZIONE' OR sigla_estesa='Ασβεστοποίηση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Μερική', 'Μερική καύση', '13.9', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='EL' AND (sigla='PARZIALE' OR sigla_estesa='Μερική'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARBONIZZAZIONE', 'Zwęglenie', 'Spalenie ze zwęgleniem', '13.9', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PL' AND (sigla='CARBONIZZAZIONE' OR sigla_estesa='Zwęglenie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCINAZIONE', 'Kalcynacja', 'Spalenie z kalcynacją', '13.9', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PL' AND (sigla='CALCINAZIONE' OR sigla_estesa='Kalcynacja'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Częściowe', 'Częściowe spalenie', '13.9', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.9' AND lingua='PL' AND (sigla='PARZIALE' OR sigla_estesa='Częściowe'));

-- ===== 13.10 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'In connessione', 'Ossa in connessione anatomica', '13.10', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='IT' AND (sigla='SI' OR sigla_estesa='In connessione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Non in connessione', 'Ossa disarticolate', '13.10', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='IT' AND (sigla='NO' OR sigla_estesa='Non in connessione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parziale', 'Connessione anatomica parziale', '13.10', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='IT' AND (sigla='PARZIALE' OR sigla_estesa='Parziale'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'Articulated', 'Bones in anatomical articulation', '13.10', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EN' AND (sigla='SI' OR sigla_estesa='Articulated'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Disarticulated', 'Disarticulated bones', '13.10', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EN' AND (sigla='NO' OR sigla_estesa='Disarticulated'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partial', 'Partial anatomical articulation', '13.10', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EN' AND (sigla='PARZIALE' OR sigla_estesa='Partial'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'Im Verband', 'Knochen im anatomischen Verband', '13.10', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='DE' AND (sigla='SI' OR sigla_estesa='Im Verband'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Nicht im Verband', 'Disartikulierte Knochen', '13.10', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='DE' AND (sigla='NO' OR sigla_estesa='Nicht im Verband'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Teilweise', 'Teilweiser anatomischer Verband', '13.10', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='DE' AND (sigla='PARZIALE' OR sigla_estesa='Teilweise'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'En connexion', 'Os en connexion anatomique', '13.10', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='FR' AND (sigla='SI' OR sigla_estesa='En connexion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Non en connexion', 'Os désarticulés', '13.10', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='FR' AND (sigla='NO' OR sigla_estesa='Non en connexion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Partielle', 'Connexion anatomique partielle', '13.10', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='FR' AND (sigla='PARZIALE' OR sigla_estesa='Partielle'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'En conexión', 'Huesos en conexión anatómica', '13.10', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='ES' AND (sigla='SI' OR sigla_estesa='En conexión'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Sin conexión', 'Huesos desarticulados', '13.10', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='ES' AND (sigla='NO' OR sigla_estesa='Sin conexión'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Conexión anatómica parcial', '13.10', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='ES' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'في وضع تشريحي متصل', 'عظام في اتصال تشريحي', '13.10', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='AR' AND (sigla='SI' OR sigla_estesa='في وضع تشريحي متصل'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'غير متصل تشريحيا', 'عظام مفككة', '13.10', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='AR' AND (sigla='NO' OR sigla_estesa='غير متصل تشريحيا'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'جزئي', 'اتصال تشريحي جزئي', '13.10', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='AR' AND (sigla='PARZIALE' OR sigla_estesa='جزئي'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'En connexió', 'Ossos en connexió anatòmica', '13.10', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='CA' AND (sigla='SI' OR sigla_estesa='En connexió'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Sense connexió', 'Ossos desarticulats', '13.10', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='CA' AND (sigla='NO' OR sigla_estesa='Sense connexió'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Connexió anatòmica parcial', '13.10', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='CA' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'În conexiune', 'Oase în conexiune anatomică', '13.10', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='RO' AND (sigla='SI' OR sigla_estesa='În conexiune'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Fără conexiune', 'Oase dezarticulate', '13.10', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='RO' AND (sigla='NO' OR sigla_estesa='Fără conexiune'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parțială', 'Conexiune anatomică parțială', '13.10', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='RO' AND (sigla='PARZIALE' OR sigla_estesa='Parțială'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'Em conexão', 'Ossos em conexão anatómica', '13.10', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PT' AND (sigla='SI' OR sigla_estesa='Em conexão'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Sem conexão', 'Ossos desarticulados', '13.10', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PT' AND (sigla='NO' OR sigla_estesa='Sem conexão'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Parcial', 'Conexão anatómica parcial', '13.10', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PT' AND (sigla='PARZIALE' OR sigla_estesa='Parcial'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'Σε ανατομική σύνδεση', 'Οστά σε ανατομική σύνδεση', '13.10', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EL' AND (sigla='SI' OR sigla_estesa='Σε ανατομική σύνδεση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Εκτός ανατομικής σύνδεσης', 'Αποαρθρωμένα οστά', '13.10', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EL' AND (sigla='NO' OR sigla_estesa='Εκτός ανατομικής σύνδεσης'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Μερική σύνδεση', 'Μερική ανατομική σύνδεση', '13.10', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='EL' AND (sigla='PARZIALE' OR sigla_estesa='Μερική σύνδεση'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SI', 'W układzie anatomicznym', 'Kości w układzie anatomicznym', '13.10', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PL' AND (sigla='SI' OR sigla_estesa='W układzie anatomicznym'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NO', 'Poza układem anatomicznym', 'Kości rozczłonkowane', '13.10', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PL' AND (sigla='NO' OR sigla_estesa='Poza układem anatomicznym'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARZIALE', 'Częściowo w układzie', 'Częściowy układ anatomiczny', '13.10', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.10' AND lingua='PL' AND (sigla='PARZIALE' OR sigla_estesa='Częściowo w układzie'));

-- ===== 13.11 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Pecora domestica', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Capra domestica', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Maiale domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovicaprino indeterminato', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cervo', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavallo', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Cane domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indeterminato', 'Specie indeterminata', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='IT' AND (sigla='INDET' OR sigla_estesa='Indeterminato'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Domestic cattle', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Domestic sheep', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Domestic goat', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Domestic pig', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Sheep/Goat undetermined', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Red deer', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Horse', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Domestic dog', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indeterminate', 'Undetermined species', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EN' AND (sigla='INDET' OR sigla_estesa='Indeterminate'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Hausrind', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Hausschaf', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Hausziege', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Hausschwein', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Schaf/Ziege unbestimmt', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Rothirsch', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Pferd', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Haushund', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Unbestimmt', 'Unbestimmte Art', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='DE' AND (sigla='INDET' OR sigla_estesa='Unbestimmt'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bœuf domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Mouton domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Chèvre domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porc domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Capriné indéterminé', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cerf élaphe', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cheval', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Chien domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indéterminé', 'Espèce indéterminée', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='FR' AND (sigla='INDET' OR sigla_estesa='Indéterminé'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino doméstico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Oveja doméstica', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Cabra doméstica', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Cerdo doméstico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovicaprino indeterminado', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Ciervo', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Caballo', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Perro doméstico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indeterminado', 'Especie indeterminada', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='ES' AND (sigla='INDET' OR sigla_estesa='Indeterminado'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'ماشية منزلية', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'خروف منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'ماعز منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'خنزير منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'أغنام/ماعز غير محددة', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'أيل', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'حصان', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'كلب منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'غير محدد', 'نوع غير محدد', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='AR' AND (sigla='INDET' OR sigla_estesa='غير محدد'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Boví domèstic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Ovella domèstica', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Cabra domèstica', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porc domèstic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovicaprí indeterminat', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cérvol', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavall', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Gos domèstic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indeterminat', 'Espècie indeterminada', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='CA' AND (sigla='INDET' OR sigla_estesa='Indeterminat'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovină domestică', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Oaie domestică', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Capră domestică', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porc domestic', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Oaie/capră nedeterminată', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cerb', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cal', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Câine domestic', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Nedeterminat', 'Specie nedeterminată', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='INDET' OR sigla_estesa='Nedeterminat'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino doméstico', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Ovelha doméstica', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Cabra doméstica', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porco doméstico', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovelha/cabra indeterminada', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Veado', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavalo', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Cão doméstico', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Indeterminado', 'Espécie indeterminada', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='INDET' OR sigla_estesa='Indeterminado'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Κατοικίδιο βοοειδές', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Κατοικίδιο πρόβατο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Κατοικίδια αίγα', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Κατοικίδιος χοίρος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Αιγοπρόβατο απροσδιόριστο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Ελάφι', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Άλογο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Κατοικίδιος σκύλος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Απροσδιόριστο', 'Απροσδιόριστο είδος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='INDET' OR sigla_estesa='Απροσδιόριστο'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bydło domowe', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Owca domowa', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Koza domowa', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Świnia domowa', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Owca/koza nieoznaczona', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Jeleń szlachetny', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Koń', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Pies domowy', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDET', 'Nieoznaczony', 'Gatunek nieoznaczony', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='INDET' OR sigla_estesa='Nieoznaczony'));

-- ===== 13.12 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Cranio', 'Cranio/elementi craniali', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='CRANIO' OR sigla_estesa='Cranio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandibola', 'Mandibola/mascella', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandibola'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertebre', 'Elementi vertebrali', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='VERTEBRE' OR sigla_estesa='Vertebre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Coste', 'Costole', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='COSTE' OR sigla_estesa='Coste'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapola', 'Scapola', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='SCAPOLA' OR sigla_estesa='Scapola'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Omero', 'Omero', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='OMERO' OR sigla_estesa='Omero'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radio', 'Radio', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='RADIO' OR sigla_estesa='Radio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvi', 'Bacino', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='PELVI' OR sigla_estesa='Pelvi'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Femore', 'Femore', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='FEMORE' OR sigla_estesa='Femore'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='TIBIA' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metapodio', 'Metacarpo/Metatarso', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='METAPODIO' OR sigla_estesa='Metapodio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falangi', 'Falangi', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='IT' AND (sigla='FALANGI' OR sigla_estesa='Falangi'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Skull', 'Skull/cranial elements', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='CRANIO' OR sigla_estesa='Skull'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandible', 'Mandible/maxilla', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandible'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertebrae', 'Vertebral elements', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='VERTEBRE' OR sigla_estesa='Vertebrae'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Ribs', 'Ribs', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='COSTE' OR sigla_estesa='Ribs'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapula', 'Scapula', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='SCAPOLA' OR sigla_estesa='Scapula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Humerus', 'Humerus', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='OMERO' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radius', 'Radius', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='RADIO' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvis', 'Hip bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='PELVI' OR sigla_estesa='Pelvis'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Femur', 'Femur', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='FEMORE' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='TIBIA' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metapodial', 'Metacarpus/Metatarsus', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='METAPODIO' OR sigla_estesa='Metapodial'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Phalanges', 'Phalanges', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EN' AND (sigla='FALANGI' OR sigla_estesa='Phalanges'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Schädel', 'Schädel/kraniale Elemente', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='CRANIO' OR sigla_estesa='Schädel'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Unterkiefer', 'Unterkiefer/Oberkiefer', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='MANDIBOLA' OR sigla_estesa='Unterkiefer'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Wirbel', 'Wirbelelemente', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='VERTEBRE' OR sigla_estesa='Wirbel'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Rippen', 'Rippen', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='COSTE' OR sigla_estesa='Rippen'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapula', 'Scapula', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='SCAPOLA' OR sigla_estesa='Scapula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Humerus', 'Humerus', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='OMERO' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radius', 'Radius', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='RADIO' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvis', 'Becken', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='PELVI' OR sigla_estesa='Pelvis'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Femur', 'Femur', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='FEMORE' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='TIBIA' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metapodium', 'Metacarpus/Metatarsus', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='METAPODIO' OR sigla_estesa='Metapodium'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Phalangen', 'Phalangen', '13.12', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='DE' AND (sigla='FALANGI' OR sigla_estesa='Phalangen'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Crâne', 'Crâne/éléments crâniens', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='CRANIO' OR sigla_estesa='Crâne'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandibule', 'Mandibule/maxillaire', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandibule'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertèbres', 'Éléments vertébraux', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='VERTEBRE' OR sigla_estesa='Vertèbres'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Côtes', 'Côtes', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='COSTE' OR sigla_estesa='Côtes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapula', 'Scapula', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='SCAPOLA' OR sigla_estesa='Scapula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Humérus', 'Humérus', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='OMERO' OR sigla_estesa='Humérus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radius', 'Radius', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='RADIO' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Bassin', 'Bassin', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='PELVI' OR sigla_estesa='Bassin'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Fémur', 'Fémur', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='FEMORE' OR sigla_estesa='Fémur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='TIBIA' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Métapode', 'Métacarpe/métatarse', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='METAPODIO' OR sigla_estesa='Métapode'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Phalanges', 'Phalanges', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='FR' AND (sigla='FALANGI' OR sigla_estesa='Phalanges'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Cráneo', 'Cráneo/elementos craneales', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='CRANIO' OR sigla_estesa='Cráneo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandíbula', 'Mandíbula/maxilar', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandíbula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vértebras', 'Elementos vertebrales', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='VERTEBRE' OR sigla_estesa='Vértebras'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Costillas', 'Costillas', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='COSTE' OR sigla_estesa='Costillas'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Escápula', 'Escápula', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='SCAPOLA' OR sigla_estesa='Escápula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Húmero', 'Húmero', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='OMERO' OR sigla_estesa='Húmero'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radio', 'Radio', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='RADIO' OR sigla_estesa='Radio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvis', 'Pelvis', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='PELVI' OR sigla_estesa='Pelvis'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Fémur', 'Fémur', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='FEMORE' OR sigla_estesa='Fémur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='TIBIA' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metápodo', 'Metacarpo/metatarso', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='METAPODIO' OR sigla_estesa='Metápodo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falanges', 'Falanges', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='ES' AND (sigla='FALANGI' OR sigla_estesa='Falanges'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'جمجمة', 'جمجمة/عناصر قحفية', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='CRANIO' OR sigla_estesa='جمجمة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'فك سفلي', 'فك سفلي/فك علوي', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='MANDIBOLA' OR sigla_estesa='فك سفلي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'فقرات', 'عناصر فقرية', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='VERTEBRE' OR sigla_estesa='فقرات'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'أضلاع', 'أضلاع', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='COSTE' OR sigla_estesa='أضلاع'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'لوح الكتف', 'لوح الكتف', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='SCAPOLA' OR sigla_estesa='لوح الكتف'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'عظم العضد', 'عظم العضد', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='OMERO' OR sigla_estesa='عظم العضد'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'عظم الكعبرة', 'عظم الكعبرة', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='RADIO' OR sigla_estesa='عظم الكعبرة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'عظم الزند', 'عظم الزند', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='ULNA' OR sigla_estesa='عظم الزند'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'حوض', 'عظم الحوض', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='PELVI' OR sigla_estesa='حوض'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'عظم الفخذ', 'عظم الفخذ', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='FEMORE' OR sigla_estesa='عظم الفخذ'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'عظم الظنبوب', 'عظم الظنبوب', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='TIBIA' OR sigla_estesa='عظم الظنبوب'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'عظم مشطي', 'مشط اليد/مشط القدم', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='METAPODIO' OR sigla_estesa='عظم مشطي'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'سلاميات', 'سلاميات', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='AR' AND (sigla='FALANGI' OR sigla_estesa='سلاميات'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Crani', 'Crani/elements cranials', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='CRANIO' OR sigla_estesa='Crani'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandíbula', 'Mandíbula/maxil·la', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandíbula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vèrtebres', 'Elements vertebrals', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='VERTEBRE' OR sigla_estesa='Vèrtebres'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Costelles', 'Costelles', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='COSTE' OR sigla_estesa='Costelles'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Escàpula', 'Escàpula', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='SCAPOLA' OR sigla_estesa='Escàpula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Húmer', 'Húmer', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='OMERO' OR sigla_estesa='Húmer'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radi', 'Radi', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='RADIO' OR sigla_estesa='Radi'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvis', 'Coxal', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='PELVI' OR sigla_estesa='Pelvis'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Fèmur', 'Fèmur', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='FEMORE' OR sigla_estesa='Fèmur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tíbia', 'Tíbia', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='TIBIA' OR sigla_estesa='Tíbia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metàpode', 'Metacarp/Metatars', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='METAPODIO' OR sigla_estesa='Metàpode'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falanges', 'Falanges', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='CA' AND (sigla='FALANGI' OR sigla_estesa='Falanges'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Craniu', 'Craniu/elemente craniene', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='CRANIO' OR sigla_estesa='Craniu'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandibulă', 'Mandibulă/maxilar', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandibulă'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertebre', 'Elemente vertebrale', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='VERTEBRE' OR sigla_estesa='Vertebre'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Coaste', 'Coaste', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='COSTE' OR sigla_estesa='Coaste'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapulă', 'Scapulă', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='SCAPOLA' OR sigla_estesa='Scapulă'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Humerus', 'Humerus', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='OMERO' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radius', 'Radius', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='RADIO' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulnă', 'Ulnă', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='ULNA' OR sigla_estesa='Ulnă'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Bazin', 'Bazin', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='PELVI' OR sigla_estesa='Bazin'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Femur', 'Femur', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='FEMORE' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibie', 'Tibie', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='TIBIA' OR sigla_estesa='Tibie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metapod', 'Metacarp/Metatars', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='METAPODIO' OR sigla_estesa='Metapod'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falange', 'Falange', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='FALANGI' OR sigla_estesa='Falange'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Crânio', 'Crânio/elementos cranianos', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='CRANIO' OR sigla_estesa='Crânio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandíbula', 'Mandíbula/maxila', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='MANDIBOLA' OR sigla_estesa='Mandíbula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vértebras', 'Elementos vertebrais', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='VERTEBRE' OR sigla_estesa='Vértebras'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Costelas', 'Costelas', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='COSTE' OR sigla_estesa='Costelas'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Escápula', 'Escápula', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='SCAPOLA' OR sigla_estesa='Escápula'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Úmero', 'Úmero', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='OMERO' OR sigla_estesa='Úmero'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Rádio', 'Rádio', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='RADIO' OR sigla_estesa='Rádio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='ULNA' OR sigla_estesa='Ulna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pélvis', 'Bacia', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='PELVI' OR sigla_estesa='Pélvis'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Fémur', 'Fémur', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='FEMORE' OR sigla_estesa='Fémur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tíbia', 'Tíbia', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='TIBIA' OR sigla_estesa='Tíbia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Metápode', 'Metacarpo/Metatarso', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='METAPODIO' OR sigla_estesa='Metápode'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falanges', 'Falanges', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='FALANGI' OR sigla_estesa='Falanges'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Κρανίο', 'Κρανίο/κρανιακά στοιχεία', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='CRANIO' OR sigla_estesa='Κρανίο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Κάτω γνάθος', 'Κάτω γνάθος/άνω γνάθος', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='MANDIBOLA' OR sigla_estesa='Κάτω γνάθος'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Σπόνδυλοι', 'Σπονδυλικά στοιχεία', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='VERTEBRE' OR sigla_estesa='Σπόνδυλοι'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Πλευρές', 'Πλευρές', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='COSTE' OR sigla_estesa='Πλευρές'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Ωμοπλάτη', 'Ωμοπλάτη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='SCAPOLA' OR sigla_estesa='Ωμοπλάτη'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Βραχιόνιο', 'Βραχιόνιο', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='OMERO' OR sigla_estesa='Βραχιόνιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Κερκίδα', 'Κερκίδα', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='RADIO' OR sigla_estesa='Κερκίδα'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ωλένη', 'Ωλένη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='ULNA' OR sigla_estesa='Ωλένη'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Λεκάνη', 'Λεκάνη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='PELVI' OR sigla_estesa='Λεκάνη'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Μηριαίο', 'Μηριαίο', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='FEMORE' OR sigla_estesa='Μηριαίο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Κνήμη', 'Κνήμη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='TIBIA' OR sigla_estesa='Κνήμη'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Μεταπόδιο', 'Μετακάρπιο/Μετατάρσιο', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='METAPODIO' OR sigla_estesa='Μεταπόδιο'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Φάλαγγες', 'Φάλαγγες', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='FALANGI' OR sigla_estesa='Φάλαγγες'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Czaszka', 'Czaszka/elementy czaszki', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='CRANIO' OR sigla_estesa='Czaszka'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Żuchwa', 'Żuchwa/szczęka', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='MANDIBOLA' OR sigla_estesa='Żuchwa'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Kręgi', 'Elementy kręgosłupa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='VERTEBRE' OR sigla_estesa='Kręgi'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTE', 'Żebra', 'Żebra', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='COSTE' OR sigla_estesa='Żebra'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Łopatka', 'Łopatka', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='SCAPOLA' OR sigla_estesa='Łopatka'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Kość ramienna', 'Kość ramienna', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='OMERO' OR sigla_estesa='Kość ramienna'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Kość promieniowa', 'Kość promieniowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='RADIO' OR sigla_estesa='Kość promieniowa'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Kość łokciowa', 'Kość łokciowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='ULNA' OR sigla_estesa='Kość łokciowa'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Miednica', 'Miednica', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='PELVI' OR sigla_estesa='Miednica'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Kość udowa', 'Kość udowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='FEMORE' OR sigla_estesa='Kość udowa'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Piszczel', 'Piszczel', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='TIBIA' OR sigla_estesa='Piszczel'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METAPODIO', 'Kości śródręcza/śródstopia', 'Kość śródręcza/śródstopia', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='METAPODIO' OR sigla_estesa='Kości śródręcza/śródstopia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Paliczki', 'Paliczki', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='FALANGI' OR sigla_estesa='Paliczki'));

-- ===== 13.13 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Omero', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Radio', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Femore', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarpo', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatarso', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astragalo', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcagno', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Prima falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Seconda falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Terza falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='IT' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Upper arm bone', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Forearm bone (radius)', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Thigh bone', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarpal bone', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatarsal bone', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Ankle bone (talus)', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Heel bone', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'First phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Second phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Third phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EN' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Oberarmknochen', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Speiche', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Oberschenkelknochen', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Mittelhandknochen', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Mittelfußknochen', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Sprungbein', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Fersenbein', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Erste Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Zweite Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Dritte Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='DE' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Humérus', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Radius', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Fémur', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Métacarpe', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Métatarse', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astragale', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcanéum', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Première phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Deuxième phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Troisième phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='FR' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Húmero', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Radio', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Fémur', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarpo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatarso', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astrágalo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcáneo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Primera falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Segunda falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Tercera falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='ES' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'عظم العضد', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'عظم الكعبرة', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'عظم الفخذ', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'عظم الظنبوب', 'عظم الظنبوب', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='TIB' OR sigla_estesa='عظم الظنبوب'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'مشط اليد', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'مشط القدم', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'عظم الكاحل', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'عظم العقب', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'السلامية الأولى', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'السلامية الثانية', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'السلامية الثالثة', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='AR' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Húmer', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Radi', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Fèmur', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tíbia', 'Tíbia', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='TIB' OR sigla_estesa='Tíbia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarp', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatars', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astràgal', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcani', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Primera falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Segona falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Tercera falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='CA' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Humerus', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Radius', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Femur', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibie', 'Tibie', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='TIB' OR sigla_estesa='Tibie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarp', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatars', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astragal', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcaneu', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Prima falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'A doua falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'A treia falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Úmero', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Rádio', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Fémur', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tíbia', 'Tíbia', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='TIB' OR sigla_estesa='Tíbia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Metacarpo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Metatarso', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Astrágalo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Calcâneo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Primeira falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Segunda falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Terceira falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Βραχιόνιο', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Κερκίδα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Μηριαίο', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Μετακάρπιο', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Μετατάρσιο', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Αστράγαλος', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Πτέρνα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Πρώτη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Δεύτερη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Τρίτη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUM', 'Humerus', 'Kość ramienna', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='HUM' OR sigla_estesa='Humerus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RAD', 'Radius', 'Kość promieniowa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='RAD' OR sigla_estesa='Radius'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEM', 'Femur', 'Kość udowa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='FEM' OR sigla_estesa='Femur'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='TIB' OR sigla_estesa='Tibia'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTC', 'Metacarpus', 'Kość śródręcza', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='MTC' OR sigla_estesa='Metacarpus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MTT', 'Metatarsus', 'Kość śródstopia', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='MTT' OR sigla_estesa='Metatarsus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AST', 'Astragalus', 'Kość skokowa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='AST' OR sigla_estesa='Astragalus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAL', 'Calcaneus', 'Kość piętowa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='CAL' OR sigla_estesa='Calcaneus'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHI', 'Phalanx I', 'Paliczek bliższy', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PHI' OR sigla_estesa='Phalanx I'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHII', 'Phalanx II', 'Paliczek środkowy', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PHII' OR sigla_estesa='Phalanx II'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHIII', 'Phalanx III', 'Paliczek dalszy', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PHIII' OR sigla_estesa='Phalanx III'));

-- ===== 13.14 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Tracce di macellazione', 'Segni di taglio e frattura intenzionale', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF01' OR sigla_estesa='Tracce di macellazione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Tracce di rosicchiamento', 'Segni di attività di roditori o carnivori', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF02' OR sigla_estesa='Tracce di rosicchiamento'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Tracce di calpestio', 'Segni di trampling', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF03' OR sigla_estesa='Tracce di calpestio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Weathering', 'Esposizione atmosferica', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF04' OR sigla_estesa='Weathering'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasione', 'Segni di abrasione meccanica', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF05' OR sigla_estesa='Abrasione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Radici', 'Tracce di radici', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF06' OR sigla_estesa='Radici'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concrezioni', 'Depositi calcarei o ferrosi', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF07' OR sigla_estesa='Concrezioni'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Nessuno', 'Assenza di segni tafonomici evidenti', '13.14', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='IT' AND (sigla='STF08' OR sigla_estesa='Nessuno'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Butchery marks', 'Cut marks and intentional fractures', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF01' OR sigla_estesa='Butchery marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Gnawing marks', 'Marks of rodent or carnivore activity', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF02' OR sigla_estesa='Gnawing marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Trampling marks', 'Trampling marks', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF03' OR sigla_estesa='Trampling marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Weathering', 'Atmospheric exposure', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF04' OR sigla_estesa='Weathering'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasion', 'Mechanical abrasion marks', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF05' OR sigla_estesa='Abrasion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Roots', 'Root marks', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF06' OR sigla_estesa='Roots'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concretions', 'Calcareous or ferruginous deposits', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF07' OR sigla_estesa='Concretions'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'None', 'No evident taphonomic marks', '13.14', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EN' AND (sigla='STF08' OR sigla_estesa='None'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Schlachtspuren', 'Schnittspuren und absichtliche Brüche', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF01' OR sigla_estesa='Schlachtspuren'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Nagespuren', 'Spuren von Nagetier- oder Raubtieraktivität', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF02' OR sigla_estesa='Nagespuren'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Trittspuren', 'Trampling-Spuren', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF03' OR sigla_estesa='Trittspuren'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Verwitterung', 'Witterungseinfluss', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF04' OR sigla_estesa='Verwitterung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasion', 'Spuren mechanischer Abrasion', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF05' OR sigla_estesa='Abrasion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Wurzeln', 'Wurzelspuren', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF06' OR sigla_estesa='Wurzeln'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Konkretionen', 'Kalk- oder Eisenablagerungen', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF07' OR sigla_estesa='Konkretionen'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Keine', 'Keine erkennbaren taphonomischen Spuren', '13.14', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='DE' AND (sigla='STF08' OR sigla_estesa='Keine'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Traces de boucherie', 'Traces de découpe et de fracturation intentionnelle', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF01' OR sigla_estesa='Traces de boucherie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Traces de rongement', 'Traces d''activité de rongeurs ou de carnivores', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF02' OR sigla_estesa='Traces de rongement'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Traces de piétinement', 'Traces de trampling', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF03' OR sigla_estesa='Traces de piétinement'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Weathering', 'Exposition aux agents atmosphériques', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF04' OR sigla_estesa='Weathering'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasion', 'Traces d''abrasion mécanique', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF05' OR sigla_estesa='Abrasion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Racines', 'Traces de racines', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF06' OR sigla_estesa='Racines'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concrétions', 'Dépôts calcaires ou ferrugineux', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF07' OR sigla_estesa='Concrétions'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Aucune', 'Absence de traces taphonomiques évidentes', '13.14', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='FR' AND (sigla='STF08' OR sigla_estesa='Aucune'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Huellas de carnicería', 'Marcas de corte y fractura intencional', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF01' OR sigla_estesa='Huellas de carnicería'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Huellas de roído', 'Marcas de actividad de roedores o carnívoros', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF02' OR sigla_estesa='Huellas de roído'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Huellas de pisoteo', 'Marcas de trampling', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF03' OR sigla_estesa='Huellas de pisoteo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Meteorización', 'Exposición atmosférica', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF04' OR sigla_estesa='Meteorización'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasión', 'Marcas de abrasión mecánica', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF05' OR sigla_estesa='Abrasión'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Raíces', 'Huellas de raíces', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF06' OR sigla_estesa='Raíces'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concreciones', 'Depósitos calcáreos o ferruginosos', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF07' OR sigla_estesa='Concreciones'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Ninguno', 'Ausencia de marcas tafonómicas evidentes', '13.14', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='ES' AND (sigla='STF08' OR sigla_estesa='Ninguno'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'آثار الذبح والتقطيع', 'علامات قطع وكسر متعمد', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF01' OR sigla_estesa='آثار الذبح والتقطيع'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'آثار القرض', 'علامات نشاط القوارض أو اللواحم', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF02' OR sigla_estesa='آثار القرض'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'آثار الدوس', 'علامات الدوس (trampling)', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF03' OR sigla_estesa='آثار الدوس'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'التجوية', 'التعرض للعوامل الجوية', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF04' OR sigla_estesa='التجوية'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'سحج', 'علامات سحج ميكانيكي', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF05' OR sigla_estesa='سحج'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'جذور', 'آثار الجذور', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF06' OR sigla_estesa='جذور'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'ترسبات متصلبة', 'ترسبات كلسية أو حديدية', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF07' OR sigla_estesa='ترسبات متصلبة'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'لا شيء', 'غياب علامات تافونومية واضحة', '13.14', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='AR' AND (sigla='STF08' OR sigla_estesa='لا شيء'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Traces de carnisseria', 'Marques de tall i fractura intencional', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF01' OR sigla_estesa='Traces de carnisseria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Traces de rosegament', 'Marques d''activitat de rosegadors o carnívors', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF02' OR sigla_estesa='Traces de rosegament'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Traces de trepig', 'Marques de trampling', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF03' OR sigla_estesa='Traces de trepig'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Meteorització', 'Exposició atmosfèrica', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF04' OR sigla_estesa='Meteorització'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasió', 'Marques d''abrasió mecànica', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF05' OR sigla_estesa='Abrasió'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Arrels', 'Traces d''arrels', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF06' OR sigla_estesa='Arrels'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concrecions', 'Dipòsits calcaris o ferruginosos', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF07' OR sigla_estesa='Concrecions'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Cap', 'Absència de marques tafonòmiques evidents', '13.14', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='CA' AND (sigla='STF08' OR sigla_estesa='Cap'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Urme de tranșare', 'Urme de tăiere și fracturare intenționată', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF01' OR sigla_estesa='Urme de tranșare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Urme de roadere', 'Urme ale activității rozătoarelor sau carnivorelor', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF02' OR sigla_estesa='Urme de roadere'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Urme de călcare', 'Urme de trampling', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF03' OR sigla_estesa='Urme de călcare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Weathering', 'Expunere la intemperii', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF04' OR sigla_estesa='Weathering'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abraziune', 'Urme de abraziune mecanică', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF05' OR sigla_estesa='Abraziune'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Rădăcini', 'Urme de rădăcini', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF06' OR sigla_estesa='Rădăcini'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concrețiuni', 'Depuneri calcaroase sau feroase', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF07' OR sigla_estesa='Concrețiuni'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Niciunul', 'Absența urmelor tafonomice evidente', '13.14', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='RO' AND (sigla='STF08' OR sigla_estesa='Niciunul'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Marcas de carniçaria', 'Marcas de corte e fratura intencional', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF01' OR sigla_estesa='Marcas de carniçaria'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Marcas de roedura', 'Marcas de atividade de roedores ou carnívoros', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF02' OR sigla_estesa='Marcas de roedura'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Marcas de pisoteio', 'Marcas de trampling', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF03' OR sigla_estesa='Marcas de pisoteio'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Weathering', 'Exposição atmosférica', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF04' OR sigla_estesa='Weathering'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrasão', 'Marcas de abrasão mecânica', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF05' OR sigla_estesa='Abrasão'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Raízes', 'Marcas de raízes', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF06' OR sigla_estesa='Raízes'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Concreções', 'Depósitos calcários ou ferruginosos', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF07' OR sigla_estesa='Concreções'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Nenhum', 'Ausência de marcas tafonómicas evidentes', '13.14', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PT' AND (sigla='STF08' OR sigla_estesa='Nenhum'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Ίχνη σφαγής', 'Ίχνη κοπής και σκόπιμης θραύσης', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF01' OR sigla_estesa='Ίχνη σφαγής'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Ίχνη δαγκωμάτων', 'Ίχνη δραστηριότητας τρωκτικών ή σαρκοφάγων', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF02' OR sigla_estesa='Ίχνη δαγκωμάτων'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Ίχνη ποδοπατήματος', 'Ίχνη ποδοπατήματος (trampling)', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF03' OR sigla_estesa='Ίχνη ποδοπατήματος'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Αποσάθρωση', 'Έκθεση σε ατμοσφαιρικούς παράγοντες', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF04' OR sigla_estesa='Αποσάθρωση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Απόξεση', 'Ίχνη μηχανικής απόξεσης', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF05' OR sigla_estesa='Απόξεση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Ρίζες', 'Ίχνη ριζών', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF06' OR sigla_estesa='Ρίζες'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Επικαθίσεις', 'Ασβεστολιθικές ή σιδηρούχες επικαθίσεις', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF07' OR sigla_estesa='Επικαθίσεις'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Κανένα', 'Απουσία εμφανών ταφονομικών ιχνών', '13.14', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='EL' AND (sigla='STF08' OR sigla_estesa='Κανένα'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF01', 'Ślady rzeźnicze', 'Ślady cięcia i celowego łamania', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF01' OR sigla_estesa='Ślady rzeźnicze'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF02', 'Ślady obgryzania', 'Ślady działalności gryzoni lub drapieżników', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF02' OR sigla_estesa='Ślady obgryzania'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF03', 'Ślady wydeptywania', 'Ślady wydeptywania (trampling)', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF03' OR sigla_estesa='Ślady wydeptywania'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF04', 'Wietrzenie', 'Ekspozycja na czynniki atmosferyczne', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF04' OR sigla_estesa='Wietrzenie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF05', 'Abrazja', 'Ślady abrazji mechanicznej', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF05' OR sigla_estesa='Abrazja'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF06', 'Korzenie', 'Ślady korzeni', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF06' OR sigla_estesa='Korzenie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF07', 'Konkrecje', 'Osady wapienne lub żelaziste', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF07' OR sigla_estesa='Konkrecje'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'STF08', 'Brak', 'Brak wyraźnych śladów tafonomicznych', '13.14', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.14' AND lingua='PL' AND (sigla='STF08' OR sigla_estesa='Brak'));

-- ===== 13.15 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Cut marks - disarticolazione', 'Segni di taglio per separare le articolazioni', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF01' OR sigla_estesa='Cut marks - disarticolazione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Cut marks - scuoiamento', 'Segni di taglio per rimozione della pelle', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF02' OR sigla_estesa='Cut marks - scuoiamento'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Cut marks - scarnificazione', 'Segni di taglio per rimozione della carne', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF03' OR sigla_estesa='Cut marks - scarnificazione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Chop marks', 'Segni di colpo con strumento pesante', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF04' OR sigla_estesa='Chop marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Impact fractures', 'Fratture da impatto per estrazione midollo', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF05' OR sigla_estesa='Impact fractures'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Gnaw marks - roditori', 'Rosicchiamento da roditori', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF06' OR sigla_estesa='Gnaw marks - roditori'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Gnaw marks - carnivori', 'Rosicchiamento da carnivori', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF07' OR sigla_estesa='Gnaw marks - carnivori'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestione', 'Corrosione da acidi digestivi', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF08' OR sigla_estesa='Digestione'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Root etching', 'Corrosione da acidi delle radici', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF09' OR sigla_estesa='Root etching'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Weathering stadio 1', 'Cracking superficiale parallelo alle fibre', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF10' OR sigla_estesa='Weathering stadio 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Weathering stadio 2-3', 'Exfoliazione e cracking profondo', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF11' OR sigla_estesa='Weathering stadio 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Weathering stadio 4-5', 'Disgregazione avanzata', '13.15', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='IT' AND (sigla='CTF12' OR sigla_estesa='Weathering stadio 4-5'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Cut marks - disarticulation', 'Cut marks from separating the joints', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF01' OR sigla_estesa='Cut marks - disarticulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Cut marks - skinning', 'Cut marks from removing the skin', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF02' OR sigla_estesa='Cut marks - skinning'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Cut marks - filleting', 'Cut marks from removing the meat', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF03' OR sigla_estesa='Cut marks - filleting'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Chop marks', 'Blow marks from a heavy tool', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF04' OR sigla_estesa='Chop marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Impact fractures', 'Impact fractures for marrow extraction', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF05' OR sigla_estesa='Impact fractures'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Gnaw marks - rodents', 'Rodent gnawing', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF06' OR sigla_estesa='Gnaw marks - rodents'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Gnaw marks - carnivores', 'Carnivore gnawing', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF07' OR sigla_estesa='Gnaw marks - carnivores'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestion', 'Corrosion by digestive acids', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF08' OR sigla_estesa='Digestion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Root etching', 'Corrosion by root acids', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF09' OR sigla_estesa='Root etching'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Weathering stage 1', 'Superficial cracking parallel to the fibers', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF10' OR sigla_estesa='Weathering stage 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Weathering stage 2-3', 'Exfoliation and deep cracking', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF11' OR sigla_estesa='Weathering stage 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Weathering stage 4-5', 'Advanced disintegration', '13.15', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EN' AND (sigla='CTF12' OR sigla_estesa='Weathering stage 4-5'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Schnittspuren - Zerlegung', 'Schnittspuren vom Trennen der Gelenke', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF01' OR sigla_estesa='Schnittspuren - Zerlegung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Schnittspuren - Häutung', 'Schnittspuren vom Abziehen des Fells', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF02' OR sigla_estesa='Schnittspuren - Häutung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Schnittspuren - Entfleischung', 'Schnittspuren vom Ablösen des Fleisches', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF03' OR sigla_estesa='Schnittspuren - Entfleischung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Hackspuren', 'Hiebspuren eines schweren Werkzeugs', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF04' OR sigla_estesa='Hackspuren'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Schlagfrakturen', 'Schlagbrüche zur Markgewinnung', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF05' OR sigla_estesa='Schlagfrakturen'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Nagespuren - Nagetiere', 'Nagespuren von Nagetieren', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF06' OR sigla_estesa='Nagespuren - Nagetiere'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Verbissspuren - Raubtiere', 'Verbiss durch Raubtiere', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF07' OR sigla_estesa='Verbissspuren - Raubtiere'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Verdauung', 'Korrosion durch Verdauungssäuren', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF08' OR sigla_estesa='Verdauung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Wurzelätzung', 'Korrosion durch Wurzelsäuren', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF09' OR sigla_estesa='Wurzelätzung'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Verwitterungsstadium 1', 'Oberflächliche Risse parallel zur Faser', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF10' OR sigla_estesa='Verwitterungsstadium 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Verwitterungsstadium 2-3', 'Abblättern und tiefe Rissbildung', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF11' OR sigla_estesa='Verwitterungsstadium 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Verwitterungsstadium 4-5', 'Fortgeschrittener Zerfall', '13.15', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='DE' AND (sigla='CTF12' OR sigla_estesa='Verwitterungsstadium 4-5'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Stries de découpe - désarticulation', 'Stries de découpe pour séparer les articulations', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF01' OR sigla_estesa='Stries de découpe - désarticulation'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Stries de découpe - dépouillement', 'Stries de découpe pour retirer la peau', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF02' OR sigla_estesa='Stries de découpe - dépouillement'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Stries de découpe - décharnement', 'Stries de découpe pour retirer la viande', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF03' OR sigla_estesa='Stries de découpe - décharnement'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Traces de tranchoir', 'Traces de coup porté avec un outil lourd', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF04' OR sigla_estesa='Traces de tranchoir'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Fractures par percussion', 'Fractures par percussion pour l''extraction de la moelle', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF05' OR sigla_estesa='Fractures par percussion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Traces de rongement - rongeurs', 'Rongement par des rongeurs', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF06' OR sigla_estesa='Traces de rongement - rongeurs'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Traces de rongement - carnivores', 'Rongement par des carnivores', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF07' OR sigla_estesa='Traces de rongement - carnivores'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestion', 'Corrosion par les acides digestifs', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF08' OR sigla_estesa='Digestion'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Vermiculures de racines', 'Corrosion par les acides des racines', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF09' OR sigla_estesa='Vermiculures de racines'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Weathering stade 1', 'Fissuration superficielle parallèle aux fibres', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF10' OR sigla_estesa='Weathering stade 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Weathering stade 2-3', 'Desquamation et fissuration profonde', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF11' OR sigla_estesa='Weathering stade 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Weathering stade 4-5', 'Désagrégation avancée', '13.15', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='FR' AND (sigla='CTF12' OR sigla_estesa='Weathering stade 4-5'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Marcas de corte - desarticulación', 'Marcas de corte para separar las articulaciones', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF01' OR sigla_estesa='Marcas de corte - desarticulación'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Marcas de corte - desollado', 'Marcas de corte para retirar la piel', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF02' OR sigla_estesa='Marcas de corte - desollado'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Marcas de corte - descarnado', 'Marcas de corte para retirar la carne', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF03' OR sigla_estesa='Marcas de corte - descarnado'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Marcas de tajo', 'Marcas de golpe con instrumento pesado', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF04' OR sigla_estesa='Marcas de tajo'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Fracturas por impacto', 'Fracturas por impacto para extraer la médula', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF05' OR sigla_estesa='Fracturas por impacto'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Marcas de roído - roedores', 'Roído por roedores', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF06' OR sigla_estesa='Marcas de roído - roedores'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Marcas de roído - carnívoros', 'Roído por carnívoros', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF07' OR sigla_estesa='Marcas de roído - carnívoros'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestión', 'Corrosión por ácidos digestivos', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF08' OR sigla_estesa='Digestión'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Marcas de raíces', 'Corrosión por ácidos de las raíces', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF09' OR sigla_estesa='Marcas de raíces'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Meteorización estadio 1', 'Agrietamiento superficial paralelo a las fibras', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF10' OR sigla_estesa='Meteorización estadio 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Meteorización estadio 2-3', 'Exfoliación y agrietamiento profundo', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF11' OR sigla_estesa='Meteorización estadio 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Meteorización estadio 4-5', 'Disgregación avanzada', '13.15', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='ES' AND (sigla='CTF12' OR sigla_estesa='Meteorización estadio 4-5'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'علامات قطع - فصل المفاصل', 'علامات قطع لفصل المفاصل', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF01' OR sigla_estesa='علامات قطع - فصل المفاصل'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'علامات قطع - سلخ', 'علامات قطع لنزع الجلد', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF02' OR sigla_estesa='علامات قطع - سلخ'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'علامات قطع - نزع اللحم', 'علامات قطع لنزع اللحم', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF03' OR sigla_estesa='علامات قطع - نزع اللحم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'علامات ضرب', 'علامات ضرب بأداة ثقيلة', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF04' OR sigla_estesa='علامات ضرب'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'كسور الصدم', 'كسور صدم لاستخراج النخاع', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF05' OR sigla_estesa='كسور الصدم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'علامات قرض - قوارض', 'قرض بواسطة القوارض', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF06' OR sigla_estesa='علامات قرض - قوارض'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'علامات قرض - لواحم', 'قرض بواسطة اللواحم', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF07' OR sigla_estesa='علامات قرض - لواحم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'هضم', 'تآكل بأحماض الهضم', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF08' OR sigla_estesa='هضم'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'حفر الجذور', 'تآكل بأحماض الجذور', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF09' OR sigla_estesa='حفر الجذور'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'التجوية المرحلة 1', 'تشققات سطحية موازية للألياف', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF10' OR sigla_estesa='التجوية المرحلة 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'التجوية المرحلة 2-3', 'تقشر وتشققات عميقة', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF11' OR sigla_estesa='التجوية المرحلة 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'التجوية المرحلة 4-5', 'تفتت متقدم', '13.15', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='AR' AND (sigla='CTF12' OR sigla_estesa='التجوية المرحلة 4-5'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Marques de tall - desarticulació', 'Marques de tall per separar les articulacions', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF01' OR sigla_estesa='Marques de tall - desarticulació'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Marques de tall - escorxament', 'Marques de tall per retirar la pell', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF02' OR sigla_estesa='Marques de tall - escorxament'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Marques de tall - descarnament', 'Marques de tall per retirar la carn', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF03' OR sigla_estesa='Marques de tall - descarnament'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Marques de colp', 'Marques de colp amb eina pesant', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF04' OR sigla_estesa='Marques de colp'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Fractures d''impacte', 'Fractures d''impacte per extreure el moll de l''os', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF05' OR sigla_estesa='Fractures d''impacte'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Marques de rosegament - rosegadors', 'Rosegament per rosegadors', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF06' OR sigla_estesa='Marques de rosegament - rosegadors'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Marques de rosegament - carnívors', 'Rosegament per carnívors', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF07' OR sigla_estesa='Marques de rosegament - carnívors'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestió', 'Corrosió per àcids digestius', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF08' OR sigla_estesa='Digestió'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Marques d''arrels', 'Corrosió per àcids de les arrels', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF09' OR sigla_estesa='Marques d''arrels'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Meteorització estadi 1', 'Esquerdes superficials paral·leles a les fibres', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF10' OR sigla_estesa='Meteorització estadi 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Meteorització estadi 2-3', 'Exfoliació i esquerdes profundes', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF11' OR sigla_estesa='Meteorització estadi 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Meteorització estadi 4-5', 'Disgregació avançada', '13.15', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='CA' AND (sigla='CTF12' OR sigla_estesa='Meteorització estadi 4-5'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Cut marks - dezarticulare', 'Urme de tăiere pentru separarea articulațiilor', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF01' OR sigla_estesa='Cut marks - dezarticulare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Cut marks - jupuire', 'Urme de tăiere pentru îndepărtarea pielii', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF02' OR sigla_estesa='Cut marks - jupuire'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Cut marks - descărnare', 'Urme de tăiere pentru îndepărtarea cărnii', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF03' OR sigla_estesa='Cut marks - descărnare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Chop marks', 'Urme de lovire cu un instrument greu', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF04' OR sigla_estesa='Chop marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Impact fractures', 'Fracturi de impact pentru extragerea măduvei', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF05' OR sigla_estesa='Impact fractures'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Gnaw marks - rozătoare', 'Roadere de către rozătoare', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF06' OR sigla_estesa='Gnaw marks - rozătoare'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Gnaw marks - carnivore', 'Roadere de către carnivore', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF07' OR sigla_estesa='Gnaw marks - carnivore'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestie', 'Coroziune prin acizi digestivi', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF08' OR sigla_estesa='Digestie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Root etching', 'Coroziune prin acizii rădăcinilor', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF09' OR sigla_estesa='Root etching'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Weathering stadiul 1', 'Fisurare superficială paralelă cu fibrele', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF10' OR sigla_estesa='Weathering stadiul 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Weathering stadiul 2-3', 'Exfoliere și fisurare profundă', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF11' OR sigla_estesa='Weathering stadiul 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Weathering stadiul 4-5', 'Dezagregare avansată', '13.15', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='RO' AND (sigla='CTF12' OR sigla_estesa='Weathering stadiul 4-5'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Cut marks - desarticulação', 'Marcas de corte para separar as articulações', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF01' OR sigla_estesa='Cut marks - desarticulação'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Cut marks - esfola', 'Marcas de corte para remoção da pele', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF02' OR sigla_estesa='Cut marks - esfola'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Cut marks - descarnação', 'Marcas de corte para remoção da carne', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF03' OR sigla_estesa='Cut marks - descarnação'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Chop marks', 'Marcas de golpe com instrumento pesado', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF04' OR sigla_estesa='Chop marks'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Impact fractures', 'Fraturas de impacto para extração do tutano', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF05' OR sigla_estesa='Impact fractures'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Gnaw marks - roedores', 'Roedura por roedores', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF06' OR sigla_estesa='Gnaw marks - roedores'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Gnaw marks - carnívoros', 'Roedura por carnívoros', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF07' OR sigla_estesa='Gnaw marks - carnívoros'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Digestão', 'Corrosão por ácidos digestivos', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF08' OR sigla_estesa='Digestão'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Root etching', 'Corrosão por ácidos das raízes', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF09' OR sigla_estesa='Root etching'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Weathering estádio 1', 'Fissuração superficial paralela às fibras', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF10' OR sigla_estesa='Weathering estádio 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Weathering estádio 2-3', 'Esfoliação e fissuração profunda', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF11' OR sigla_estesa='Weathering estádio 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Weathering estádio 4-5', 'Desagregação avançada', '13.15', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PT' AND (sigla='CTF12' OR sigla_estesa='Weathering estádio 4-5'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Ίχνη κοπής - αποάρθρωση', 'Ίχνη κοπής για τον διαχωρισμό των αρθρώσεων', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF01' OR sigla_estesa='Ίχνη κοπής - αποάρθρωση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Ίχνη κοπής - εκδορά', 'Ίχνη κοπής για την αφαίρεση του δέρματος', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF02' OR sigla_estesa='Ίχνη κοπής - εκδορά'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Ίχνη κοπής - αφαίρεση σάρκας', 'Ίχνη κοπής για την αφαίρεση της σάρκας', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF03' OR sigla_estesa='Ίχνη κοπής - αφαίρεση σάρκας'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Ίχνη τεμαχισμού', 'Ίχνη χτυπήματος με βαρύ εργαλείο', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF04' OR sigla_estesa='Ίχνη τεμαχισμού'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Θραύσεις από κρούση', 'Θραύσεις από κρούση για εξαγωγή μυελού', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF05' OR sigla_estesa='Θραύσεις από κρούση'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Ίχνη δαγκωμάτων - τρωκτικά', 'Ροκάνισμα από τρωκτικά', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF06' OR sigla_estesa='Ίχνη δαγκωμάτων - τρωκτικά'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Ίχνη δαγκωμάτων - σαρκοφάγα', 'Δαγκώματα από σαρκοφάγα', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF07' OR sigla_estesa='Ίχνη δαγκωμάτων - σαρκοφάγα'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Πέψη', 'Διάβρωση από πεπτικά οξέα', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF08' OR sigla_estesa='Πέψη'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Διάβρωση από ρίζες', 'Διάβρωση από οξέα των ριζών', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF09' OR sigla_estesa='Διάβρωση από ρίζες'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Αποσάθρωση στάδιο 1', 'Επιφανειακές ρωγμές παράλληλες προς τις ίνες', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF10' OR sigla_estesa='Αποσάθρωση στάδιο 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Αποσάθρωση στάδιο 2-3', 'Απολέπιση και βαθιές ρωγμές', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF11' OR sigla_estesa='Αποσάθρωση στάδιο 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Αποσάθρωση στάδιο 4-5', 'Προχωρημένη αποσάθρωση', '13.15', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='EL' AND (sigla='CTF12' OR sigla_estesa='Αποσάθρωση στάδιο 4-5'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF01', 'Ślady cięcia - dezartykulacja', 'Ślady cięcia przy rozdzielaniu stawów', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF01' OR sigla_estesa='Ślady cięcia - dezartykulacja'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF02', 'Ślady cięcia - zdejmowanie skóry', 'Ślady cięcia przy zdejmowaniu skóry', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF02' OR sigla_estesa='Ślady cięcia - zdejmowanie skóry'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF03', 'Ślady cięcia - oddzielanie mięsa', 'Ślady cięcia przy oddzielaniu mięsa', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF03' OR sigla_estesa='Ślady cięcia - oddzielanie mięsa'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF04', 'Ślady rąbania', 'Ślady uderzenia ciężkim narzędziem', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF04' OR sigla_estesa='Ślady rąbania'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF05', 'Złamania udarowe', 'Złamania udarowe przy pozyskiwaniu szpiku', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF05' OR sigla_estesa='Złamania udarowe'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF06', 'Ślady zębów - gryzonie', 'Obgryzanie przez gryzonie', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF06' OR sigla_estesa='Ślady zębów - gryzonie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF07', 'Ślady zębów - drapieżniki', 'Obgryzanie przez drapieżniki', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF07' OR sigla_estesa='Ślady zębów - drapieżniki'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF08', 'Trawienie', 'Korozja kwasami trawiennymi', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF08' OR sigla_estesa='Trawienie'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF09', 'Wytrawienia korzeniowe', 'Korozja kwasami korzeni', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF09' OR sigla_estesa='Wytrawienia korzeniowe'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF10', 'Wietrzenie stadium 1', 'Powierzchniowe pęknięcia równoległe do włókien', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF10' OR sigla_estesa='Wietrzenie stadium 1'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF11', 'Wietrzenie stadium 2-3', 'Złuszczanie i głębokie pęknięcia', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF11' OR sigla_estesa='Wietrzenie stadium 2-3'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CTF12', 'Wietrzenie stadium 4-5', 'Zaawansowany rozpad', '13.15', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.15' AND lingua='PL' AND (sigla='CTF12' OR sigla_estesa='Wietrzenie stadium 4-5'));

-- ===== 13.16 =====
-- Italiano
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Pochissimi (<5)', 'Meno di 5 resti', '13.16', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='IT' AND (sigla='NSR01' OR sigla_estesa='Pochissimi (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Pochi (5-20)', 'Da 5 a 20 resti', '13.16', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='IT' AND (sigla='NSR02' OR sigla_estesa='Pochi (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderato (21-50)', 'Da 21 a 50 resti', '13.16', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='IT' AND (sigla='NSR03' OR sigla_estesa='Moderato (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Numerosi (51-100)', 'Da 51 a 100 resti', '13.16', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='IT' AND (sigla='NSR04' OR sigla_estesa='Numerosi (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Molto numerosi (>100)', 'Più di 100 resti', '13.16', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='IT' AND (sigla='NSR05' OR sigla_estesa='Molto numerosi (>100)'));
-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Very few (<5)', 'Fewer than 5 remains', '13.16', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EN' AND (sigla='NSR01' OR sigla_estesa='Very few (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Few (5-20)', 'From 5 to 20 remains', '13.16', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EN' AND (sigla='NSR02' OR sigla_estesa='Few (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderate (21-50)', 'From 21 to 50 remains', '13.16', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EN' AND (sigla='NSR03' OR sigla_estesa='Moderate (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Numerous (51-100)', 'From 51 to 100 remains', '13.16', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EN' AND (sigla='NSR04' OR sigla_estesa='Numerous (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Very numerous (>100)', 'More than 100 remains', '13.16', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EN' AND (sigla='NSR05' OR sigla_estesa='Very numerous (>100)'));
-- Deutsch
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Sehr wenige (<5)', 'Weniger als 5 Reste', '13.16', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='DE' AND (sigla='NSR01' OR sigla_estesa='Sehr wenige (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Wenige (5-20)', '5 bis 20 Reste', '13.16', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='DE' AND (sigla='NSR02' OR sigla_estesa='Wenige (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Mäßig viele (21-50)', '21 bis 50 Reste', '13.16', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='DE' AND (sigla='NSR03' OR sigla_estesa='Mäßig viele (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Zahlreich (51-100)', '51 bis 100 Reste', '13.16', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='DE' AND (sigla='NSR04' OR sigla_estesa='Zahlreich (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Sehr zahlreich (>100)', 'Mehr als 100 Reste', '13.16', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='DE' AND (sigla='NSR05' OR sigla_estesa='Sehr zahlreich (>100)'));
-- Français
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Très rares (<5)', 'Moins de 5 restes', '13.16', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='FR' AND (sigla='NSR01' OR sigla_estesa='Très rares (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Rares (5-20)', 'De 5 à 20 restes', '13.16', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='FR' AND (sigla='NSR02' OR sigla_estesa='Rares (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Modéré (21-50)', 'De 21 à 50 restes', '13.16', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='FR' AND (sigla='NSR03' OR sigla_estesa='Modéré (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Nombreux (51-100)', 'De 51 à 100 restes', '13.16', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='FR' AND (sigla='NSR04' OR sigla_estesa='Nombreux (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Très nombreux (>100)', 'Plus de 100 restes', '13.16', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='FR' AND (sigla='NSR05' OR sigla_estesa='Très nombreux (>100)'));
-- Español
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Muy escasos (<5)', 'Menos de 5 restos', '13.16', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='ES' AND (sigla='NSR01' OR sigla_estesa='Muy escasos (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Escasos (5-20)', 'De 5 a 20 restos', '13.16', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='ES' AND (sigla='NSR02' OR sigla_estesa='Escasos (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderado (21-50)', 'De 21 a 50 restos', '13.16', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='ES' AND (sigla='NSR03' OR sigla_estesa='Moderado (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Numerosos (51-100)', 'De 51 a 100 restos', '13.16', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='ES' AND (sigla='NSR04' OR sigla_estesa='Numerosos (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Muy numerosos (>100)', 'Más de 100 restos', '13.16', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='ES' AND (sigla='NSR05' OR sigla_estesa='Muy numerosos (>100)'));
-- العربية
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'قليلة جدا (<5)', 'أقل من 5 بقايا', '13.16', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='AR' AND (sigla='NSR01' OR sigla_estesa='قليلة جدا (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'قليلة (5-20)', 'من 5 إلى 20 بقية', '13.16', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='AR' AND (sigla='NSR02' OR sigla_estesa='قليلة (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'متوسطة (21-50)', 'من 21 إلى 50 بقية', '13.16', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='AR' AND (sigla='NSR03' OR sigla_estesa='متوسطة (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'كثيرة (51-100)', 'من 51 إلى 100 بقية', '13.16', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='AR' AND (sigla='NSR04' OR sigla_estesa='كثيرة (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'كثيرة جدا (>100)', 'أكثر من 100 بقية', '13.16', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='AR' AND (sigla='NSR05' OR sigla_estesa='كثيرة جدا (>100)'));
-- Català
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Molt pocs (<5)', 'Menys de 5 restes', '13.16', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='CA' AND (sigla='NSR01' OR sigla_estesa='Molt pocs (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Pocs (5-20)', 'De 5 a 20 restes', '13.16', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='CA' AND (sigla='NSR02' OR sigla_estesa='Pocs (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderat (21-50)', 'De 21 a 50 restes', '13.16', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='CA' AND (sigla='NSR03' OR sigla_estesa='Moderat (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Nombrosos (51-100)', 'De 51 a 100 restes', '13.16', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='CA' AND (sigla='NSR04' OR sigla_estesa='Nombrosos (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Molt nombrosos (>100)', 'Més de 100 restes', '13.16', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='CA' AND (sigla='NSR05' OR sigla_estesa='Molt nombrosos (>100)'));
-- Română
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Foarte puține (<5)', 'Mai puțin de 5 resturi', '13.16', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='RO' AND (sigla='NSR01' OR sigla_estesa='Foarte puține (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Puține (5-20)', 'Între 5 și 20 de resturi', '13.16', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='RO' AND (sigla='NSR02' OR sigla_estesa='Puține (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderat (21-50)', 'Între 21 și 50 de resturi', '13.16', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='RO' AND (sigla='NSR03' OR sigla_estesa='Moderat (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Numeroase (51-100)', 'Între 51 și 100 de resturi', '13.16', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='RO' AND (sigla='NSR04' OR sigla_estesa='Numeroase (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Foarte numeroase (>100)', 'Peste 100 de resturi', '13.16', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='RO' AND (sigla='NSR05' OR sigla_estesa='Foarte numeroase (>100)'));
-- Português
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Muito poucos (<5)', 'Menos de 5 restos', '13.16', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PT' AND (sigla='NSR01' OR sigla_estesa='Muito poucos (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Poucos (5-20)', 'De 5 a 20 restos', '13.16', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PT' AND (sigla='NSR02' OR sigla_estesa='Poucos (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Moderado (21-50)', 'De 21 a 50 restos', '13.16', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PT' AND (sigla='NSR03' OR sigla_estesa='Moderado (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Numerosos (51-100)', 'De 51 a 100 restos', '13.16', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PT' AND (sigla='NSR04' OR sigla_estesa='Numerosos (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Muito numerosos (>100)', 'Mais de 100 restos', '13.16', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PT' AND (sigla='NSR05' OR sigla_estesa='Muito numerosos (>100)'));
-- Ελληνικά
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Ελάχιστα (<5)', 'Λιγότερα από 5 κατάλοιπα', '13.16', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EL' AND (sigla='NSR01' OR sigla_estesa='Ελάχιστα (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Λίγα (5-20)', 'Από 5 έως 20 κατάλοιπα', '13.16', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EL' AND (sigla='NSR02' OR sigla_estesa='Λίγα (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Μέτρια (21-50)', 'Από 21 έως 50 κατάλοιπα', '13.16', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EL' AND (sigla='NSR03' OR sigla_estesa='Μέτρια (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Πολυάριθμα (51-100)', 'Από 51 έως 100 κατάλοιπα', '13.16', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EL' AND (sigla='NSR04' OR sigla_estesa='Πολυάριθμα (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Πολύ πολυάριθμα (>100)', 'Περισσότερα από 100 κατάλοιπα', '13.16', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='EL' AND (sigla='NSR05' OR sigla_estesa='Πολύ πολυάριθμα (>100)'));
-- Polski
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR01', 'Bardzo nieliczne (<5)', 'Mniej niż 5 szczątków', '13.16', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PL' AND (sigla='NSR01' OR sigla_estesa='Bardzo nieliczne (<5)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR02', 'Nieliczne (5-20)', 'Od 5 do 20 szczątków', '13.16', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PL' AND (sigla='NSR02' OR sigla_estesa='Nieliczne (5-20)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR03', 'Umiarkowane (21-50)', 'Od 21 do 50 szczątków', '13.16', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PL' AND (sigla='NSR03' OR sigla_estesa='Umiarkowane (21-50)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR04', 'Liczne (51-100)', 'Od 51 do 100 szczątków', '13.16', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PL' AND (sigla='NSR04' OR sigla_estesa='Liczne (51-100)'));
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NSR05', 'Bardzo liczne (>100)', 'Ponad 100 szczątków', '13.16', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.16' AND lingua='PL' AND (sigla='NSR05' OR sigla_estesa='Bardzo liczne (>100)'));
