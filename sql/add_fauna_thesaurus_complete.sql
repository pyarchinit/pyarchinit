-- =====================================================
-- Complete Thesaurus entries for Fauna table
-- Languages: IT, EN, DE, ES, FR, AR, CA, PL, RO, PT, EL
-- Codes: 13.1 - 13.13
-- =====================================================

-- =====================================================
-- 13.1 - CONTESTO (Context)
-- =====================================================

-- Italian
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contesto domestico', 'Contesto residenziale/abitativo', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DOMESTICO' AND tipologia_sigla='13.1' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUALE', 'Contesto rituale', 'Contesto cerimoniale/rituale', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RITUALE' AND tipologia_sigla='13.1' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contesto funerario', 'Contesto sepolcrale/funerario', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FUNERARIO' AND tipologia_sigla='13.1' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTTIVO', 'Contesto produttivo', 'Contesto artigianale/industriale', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PRODUTTIVO' AND tipologia_sigla='13.1' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIFIUTI', 'Deposito rifiuti', 'Scarico/deposito di rifiuti', '13.1', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RIFIUTI' AND tipologia_sigla='13.1' AND lingua='IT');

-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTIC', 'Domestic context', 'Domestic/residential context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DOMESTIC' AND tipologia_sigla='13.1' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUAL', 'Ritual context', 'Ritual/ceremonial context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RITUAL' AND tipologia_sigla='13.1' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARY', 'Funerary context', 'Burial/funerary context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FUNERARY' AND tipologia_sigla='13.1' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INDUSTRIAL', 'Industrial context', 'Industrial/workshop context', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='INDUSTRIAL' AND tipologia_sigla='13.1' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'REFUSE', 'Refuse deposit', 'Waste/refuse deposit', '13.1', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='REFUSE' AND tipologia_sigla='13.1' AND lingua='EN');

-- German
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HAUSHALT', 'Haushaltskontext', 'Wohn-/Haushaltskontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HAUSHALT' AND tipologia_sigla='13.1' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUELL', 'Ritueller Kontext', 'Zeremonieller/ritueller Kontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RITUELL' AND tipologia_sigla='13.1' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'GRAB', 'Grabkontext', 'Bestattungs-/Grabkontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='GRAB' AND tipologia_sigla='13.1' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'WERKSTATT', 'Werkstattkontext', 'Industrieller/Werkstattkontext', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='WERKSTATT' AND tipologia_sigla='13.1' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ABFALL', 'Abfallablagerung', 'Abfall-/Müllablagerung', '13.1', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ABFALL' AND tipologia_sigla='13.1' AND lingua='DE');

-- Spanish
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contexto domestico', 'Contexto residencial/domestico', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DOMESTICO' AND tipologia_sigla='13.1' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUAL', 'Contexto ritual', 'Contexto ceremonial/ritual', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RITUAL' AND tipologia_sigla='13.1' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contexto funerario', 'Contexto sepulcral/funerario', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FUNERARIO' AND tipologia_sigla='13.1' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUCTIVO', 'Contexto productivo', 'Contexto industrial/artesanal', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PRODUCTIVO' AND tipologia_sigla='13.1' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASURA', 'Deposito de basura', 'Deposito de desechos/basura', '13.1', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BASURA' AND tipologia_sigla='13.1' AND lingua='ES');

-- French
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTIQUE', 'Contexte domestique', 'Contexte residentiel/domestique', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DOMESTIQUE' AND tipologia_sigla='13.1' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUEL', 'Contexte rituel', 'Contexte ceremoniel/rituel', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RITUEL' AND tipologia_sigla='13.1' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERAIRE', 'Contexte funeraire', 'Contexte sepulcral/funeraire', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FUNERAIRE' AND tipologia_sigla='13.1' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUCTIF', 'Contexte productif', 'Contexte industriel/artisanal', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PRODUCTIF' AND tipologia_sigla='13.1' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DECHETS', 'Depot de dechets', 'Depot de dechets/ordures', '13.1', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DECHETS' AND tipologia_sigla='13.1' AND lingua='FR');

-- Arabic
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANZILI', 'سياق منزلي', 'سياق سكني/منزلي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANZILI' AND tipologia_sigla='13.1' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TAQSI', 'سياق طقسي', 'سياق احتفالي/طقسي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TAQSI' AND tipologia_sigla='13.1' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'JANAZI', 'سياق جنائزي', 'سياق دفن/جنائزي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='JANAZI' AND tipologia_sigla='13.1' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'INTAJI', 'سياق إنتاجي', 'سياق صناعي/حرفي', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='INTAJI' AND tipologia_sigla='13.1' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'NIFAYAT', 'ترسب نفايات', 'ترسب نفايات/مخلفات', '13.1', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='NIFAYAT' AND tipologia_sigla='13.1' AND lingua='AR');

-- =====================================================
-- 13.11 - SPECIE (Species)
-- =====================================================

-- Italian
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Pecora domestica', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Capra domestica', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Maiale domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Cinghiale', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cervo', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPREOLUS', 'Capreolus capreolus', 'Capriolo', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPREOLUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavallo', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_ASINUS', 'Equus asinus', 'Asino', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_ASINUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Cane domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FELIS_CATUS', 'Felis catus', 'Gatto domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FELIS_CATUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'GALLUS_DOMESTICUS', 'Gallus gallus domesticus', 'Pollo domestico', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='GALLUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ORYCTOLAGUS', 'Oryctolagus cuniculus', 'Coniglio', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ORYCTOLAGUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'LEPUS', 'Lepus europaeus', 'Lepre', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='LEPUS' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovicaprino indeterminato', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AVES_INDET', 'Aves indet.', 'Uccello indeterminato', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='AVES_INDET' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PISCES_INDET', 'Pisces indet.', 'Pesce indeterminato', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PISCES_INDET' AND tipologia_sigla='13.11' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MAMMALIA_INDET', 'Mammalia indet.', 'Mammifero indeterminato', '13.11', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MAMMALIA_INDET' AND tipologia_sigla='13.11' AND lingua='IT');

-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Domestic cattle', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Domestic sheep', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Domestic goat', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Domestic pig', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Wild boar', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Red deer', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPREOLUS', 'Capreolus capreolus', 'Roe deer', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPREOLUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Horse', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_ASINUS', 'Equus asinus', 'Donkey', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_ASINUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Domestic dog', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FELIS_CATUS', 'Felis catus', 'Domestic cat', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FELIS_CATUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'GALLUS_DOMESTICUS', 'Gallus gallus domesticus', 'Domestic chicken', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='GALLUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ORYCTOLAGUS', 'Oryctolagus cuniculus', 'Rabbit', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ORYCTOLAGUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'LEPUS', 'Lepus europaeus', 'Hare', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='LEPUS' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Sheep/Goat undetermined', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'AVES_INDET', 'Aves indet.', 'Bird undetermined', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='AVES_INDET' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PISCES_INDET', 'Pisces indet.', 'Fish undetermined', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PISCES_INDET' AND tipologia_sigla='13.11' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MAMMALIA_INDET', 'Mammalia indet.', 'Mammal undetermined', '13.11', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MAMMALIA_INDET' AND tipologia_sigla='13.11' AND lingua='EN');

-- German
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Hausrind', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Hausschaf', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Hausziege', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Hausschwein', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Wildschwein', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Pferd', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Haushund', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Schaf/Ziege unbestimmt', '13.11', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='DE');

-- =====================================================
-- 13.12 - PARTI SCHELETRICHE / PSI (Skeletal Parts)
-- =====================================================

-- Italian
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Cranio', 'Ossa del cranio', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CRANIO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBOLA', 'Mandibola', 'Mandibola', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANDIBOLA' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MASCELLARE', 'Mascellare', 'Osso mascellare', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MASCELLARE' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DENTI', 'Denti', 'Elementi dentari', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DENTI' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertebre', 'Colonna vertebrale', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='VERTEBRE' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTOLE', 'Costole', 'Coste/Costole', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='COSTOLE' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA', 'Scapola', 'Scapola', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SCAPOLA' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO', 'Omero', 'Omero', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OMERO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radio', 'Radio', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ULNA' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CARPO', 'Carpo', 'Ossa carpali', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CARPO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPO', 'Metacarpo', 'Metacarpo', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVI', 'Pelvi', 'Bacino/Pelvi', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PELVI' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE', 'Femore', 'Femore', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMORE' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FIBULA', 'Fibula', 'Fibula/Perone', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FIBULA' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASTRAGALO', 'Astragalo', 'Astragalo/Talo', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ASTRAGALO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCAGNO', 'Calcagno', 'Calcagno', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CALCAGNO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSO', 'Metatarso', 'Metatarso', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSO' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGI', 'Falangi', 'Falangi', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGI' AND tipologia_sigla='13.12' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CORNO', 'Corno', 'Cavicchia ossea/corno', '13.12', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CORNO' AND tipologia_sigla='13.12' AND lingua='IT');

-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SKULL', 'Skull', 'Cranial bones', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SKULL' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBLE', 'Mandible', 'Mandible/Lower jaw', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANDIBLE' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MAXILLA', 'Maxilla', 'Upper jaw', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MAXILLA' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TEETH', 'Teeth', 'Dental elements', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TEETH' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRAE', 'Vertebrae', 'Vertebral column', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='VERTEBRAE' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RIBS', 'Ribs', 'Rib bones', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RIBS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPULA', 'Scapula', 'Shoulder blade', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SCAPULA' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS', 'Humerus', 'Upper arm bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIUS', 'Radius', 'Forearm bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIUS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ULNA', 'Ulna', 'Forearm bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ULNA' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPUS', 'Metacarpus', 'Metacarpal bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPUS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVIS', 'Pelvis', 'Hip bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PELVIS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Femur', 'Thigh bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Shin bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSUS', 'Metatarsus', 'Metatarsal bone', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSUS' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANGES', 'Phalanges', 'Toe/Finger bones', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANGES' AND tipologia_sigla='13.12' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HORNCORE', 'Horn core', 'Horn core', '13.12', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HORNCORE' AND tipologia_sigla='13.12' AND lingua='EN');

-- =====================================================
-- 13.13 - ELEMENTO ANATOMICO (Anatomical Element for Measurements)
-- =====================================================

-- Italian
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO_DX', 'Omero destro', 'Omero lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OMERO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMERO_SX', 'Omero sinistro', 'Omero lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OMERO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO_DX', 'Radio destro', 'Radio lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO_SX', 'Radio sinistro', 'Radio lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE_DX', 'Femore destro', 'Femore lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMORE_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMORE_SX', 'Femore sinistro', 'Femore lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMORE_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_DX', 'Tibia destra', 'Tibia lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_SX', 'Tibia sinistra', 'Tibia lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPO_DX', 'Metacarpo destro', 'Metacarpo lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPO_SX', 'Metacarpo sinistro', 'Metacarpo lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSO_DX', 'Metatarso destro', 'Metatarso lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSO_SX', 'Metatarso sinistro', 'Metatarso lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASTRAGALO_DX', 'Astragalo destro', 'Astragalo lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ASTRAGALO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASTRAGALO_SX', 'Astragalo sinistro', 'Astragalo lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ASTRAGALO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCAGNO_DX', 'Calcagno destro', 'Calcagno lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CALCAGNO_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CALCAGNO_SX', 'Calcagno sinistro', 'Calcagno lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CALCAGNO_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA_DX', 'Scapola destra', 'Scapola lato destro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SCAPOLA_DX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPOLA_SX', 'Scapola sinistra', 'Scapola lato sinistro', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SCAPOLA_SX' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_1', 'Prima falange', 'Prima falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_1' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_2', 'Seconda falange', 'Seconda falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_2' AND tipologia_sigla='13.13' AND lingua='IT');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_3', 'Terza falange', 'Terza falange', '13.13', 'IT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_3' AND tipologia_sigla='13.13' AND lingua='IT');

-- English
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_R', 'Right humerus', 'Humerus right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_L', 'Left humerus', 'Humerus left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIUS_R', 'Right radius', 'Radius right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIUS_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIUS_L', 'Left radius', 'Radius left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIUS_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_R', 'Right femur', 'Femur right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_L', 'Left femur', 'Femur left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_R', 'Right tibia', 'Tibia right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_L', 'Left tibia', 'Tibia left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPUS_R', 'Right metacarpus', 'Metacarpus right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPUS_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METACARPUS_L', 'Left metacarpus', 'Metacarpus left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METACARPUS_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSUS_R', 'Right metatarsus', 'Metatarsus right side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSUS_R' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'METATARSUS_L', 'Left metatarsus', 'Metatarsus left side', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='METATARSUS_L' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_1', 'First phalanx', 'First phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_1' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_2', 'Second phalanx', 'Second phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_2' AND tipologia_sigla='13.13' AND lingua='EN');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_3', 'Third phalanx', 'Third phalanx', '13.13', 'EN'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_3' AND tipologia_sigla='13.13' AND lingua='EN');

-- =====================================================
-- ADDITIONAL LANGUAGES FOR 13.11 - SPECIE (Species)
-- Spanish, French, Arabic, Catalan
-- =====================================================

-- Spanish (ES)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino domestico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Oveja domestica', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Cabra domestica', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Cerdo domestico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Jabali', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Ciervo', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Caballo', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Perro domestico', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Oveja/Cabra indeterminado', '13.11', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='ES');

-- French (FR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovin domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Mouton domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Chevre domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porc domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Sanglier', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cerf', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cheval', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Chien domestique', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Mouton/Chevre indetermine', '13.11', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='FR');

-- Arabic (AR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'ماشية منزلية', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'خروف منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'ماعز منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'خنزير منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'خنزير بري', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'أيل', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'حصان', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'كلب منزلي', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'خروف/ماعز غير محدد', '13.11', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='AR');

-- Catalan (CA)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovi domestic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BOS_TAURUS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Ovella domestica', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_ARIES' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Cabra domestica', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CAPRA_HIRCUS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Porc domestic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_DOMESTICUS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Senglar', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SUS_SCROFA' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cervo', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CERVUS_ELAPHUS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavall', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='EQUUS_CABALLUS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Gos domestic', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CANIS_FAMILIARIS' AND tipologia_sigla='13.11' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovella/Cabra indeterminat', '13.11', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='OVIS_CAPRA' AND tipologia_sigla='13.11' AND lingua='CA');

-- =====================================================
-- ADDITIONAL LANGUAGES FOR 13.12 - PARTI SCHELETRICHE (Skeletal Parts)
-- Spanish, French, Arabic, Catalan
-- =====================================================

-- Spanish (ES)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANEO', 'Craneo', 'Huesos del craneo', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CRANEO' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBULA', 'Mandibula', 'Mandibula', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANDIBULA' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DIENTES', 'Dientes', 'Elementos dentales', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DIENTES' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRAS', 'Vertebras', 'Columna vertebral', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='VERTEBRAS' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTILLAS', 'Costillas', 'Costillas', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='COSTILLAS' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ESCAPULA', 'Escapula', 'Escapula', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ESCAPULA' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERO', 'Humero', 'Humero', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERO' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Radio', 'Radio', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIO' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVIS', 'Pelvis', 'Pelvis', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PELVIS' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Femur', 'Femur', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA' AND tipologia_sigla='13.12' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGES', 'Falanges', 'Falanges', '13.12', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGES' AND tipologia_sigla='13.12' AND lingua='ES');

-- French (FR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANE', 'Crane', 'Os du crane', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CRANE' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBULE', 'Mandibule', 'Mandibule', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANDIBULE' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DENTS', 'Dents', 'Elements dentaires', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DENTS' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRES', 'Vertebres', 'Colonne vertebrale', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='VERTEBRES' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COTES', 'Cotes', 'Cotes', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='COTES' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPULA', 'Scapula', 'Omoplate', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SCAPULA' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS', 'Humerus', 'Humerus', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIUS', 'Radius', 'Radius', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADIUS' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BASSIN', 'Bassin', 'Bassin', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='BASSIN' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Femur', 'Femur', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA' AND tipologia_sigla='13.12' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANGES', 'Phalanges', 'Phalanges', '13.12', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANGES' AND tipologia_sigla='13.12' AND lingua='FR');

-- Arabic (AR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'JUMJUMA', 'جمجمة', 'عظام الجمجمة', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='JUMJUMA' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FAK_SUFLI', 'فك سفلي', 'الفك السفلي', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FAK_SUFLI' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ASNAN', 'أسنان', 'عناصر الأسنان', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ASNAN' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FIQARAT', 'فقرات', 'العمود الفقري', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FIQARAT' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DILUA', 'ضلوع', 'الضلوع', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DILUA' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KATIF', 'كتف', 'عظم الكتف', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='KATIF' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ADHUD', 'عضد', 'عظم العضد', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ADHUD' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KUAA', 'كعب', 'عظم الكعب', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='KUAA' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HAUD', 'حوض', 'عظم الحوض', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HAUD' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FAKHIDH', 'فخذ', 'عظم الفخذ', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FAKHIDH' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'QASABA', 'قصبة', 'عظم الساق', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='QASABA' AND tipologia_sigla='13.12' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SULAMIYYAT', 'سلاميات', 'عظام السلاميات', '13.12', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SULAMIYYAT' AND tipologia_sigla='13.12' AND lingua='AR');

-- Catalan (CA)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANI', 'Crani', 'Ossos del crani', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='CRANI' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBULA', 'Mandibula', 'Mandibula', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='MANDIBULA' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DENTS', 'Dents', 'Elements dentals', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='DENTS' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRES', 'Vertebres', 'Columna vertebral', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='VERTEBRES' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTELLES', 'Costelles', 'Costelles', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='COSTELLES' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ESCAPULA', 'Escapula', 'Escapula', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ESCAPULA' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMER', 'Humer', 'Humer', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMER' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADI', 'Radi', 'Radi', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='RADI' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVIS', 'Pelvis', 'Pelvis', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PELVIS' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Femur', 'Femur', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA' AND tipologia_sigla='13.12' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGES', 'Falanges', 'Falanges', '13.12', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGES' AND tipologia_sigla='13.12' AND lingua='CA');

-- =====================================================
-- ADDITIONAL LANGUAGES FOR 13.13 - ELEMENTO ANATOMICO (Anatomical Element for Measurements)
-- German, Spanish, French, Arabic, Catalan
-- =====================================================

-- German (DE)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_R', 'Rechter Humerus', 'Humerus rechte Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_R' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_L', 'Linker Humerus', 'Humerus linke Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_L' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_R', 'Rechter Femur', 'Femur rechte Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_R' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_L', 'Linker Femur', 'Femur linke Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_L' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_R', 'Rechte Tibia', 'Tibia rechte Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_R' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_L', 'Linke Tibia', 'Tibia linke Seite', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_L' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_1', 'Erste Phalanx', 'Erste Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_1' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_2', 'Zweite Phalanx', 'Zweite Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_2' AND tipologia_sigla='13.13' AND lingua='DE');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANX_3', 'Dritte Phalanx', 'Dritte Phalanx', '13.13', 'DE'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANX_3' AND tipologia_sigla='13.13' AND lingua='DE');

-- Spanish (ES)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERO_DX', 'Humero derecho', 'Humero lado derecho', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERO_DX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERO_SX', 'Humero izquierdo', 'Humero lado izquierdo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERO_SX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_DX', 'Femur derecho', 'Femur lado derecho', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_DX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_SX', 'Femur izquierdo', 'Femur lado izquierdo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_SX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_DX', 'Tibia derecha', 'Tibia lado derecho', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_DX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_SX', 'Tibia izquierda', 'Tibia lado izquierdo', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_SX' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_1', 'Primera falange', 'Primera falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_1' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_2', 'Segunda falange', 'Segunda falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_2' AND tipologia_sigla='13.13' AND lingua='ES');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_3', 'Tercera falange', 'Tercera falange', '13.13', 'ES'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_3' AND tipologia_sigla='13.13' AND lingua='ES');

-- French (FR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_D', 'Humerus droit', 'Humerus cote droit', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_D' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_G', 'Humerus gauche', 'Humerus cote gauche', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMERUS_G' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_D', 'Femur droit', 'Femur cote droit', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_D' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_G', 'Femur gauche', 'Femur cote gauche', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_G' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_D', 'Tibia droit', 'Tibia cote droit', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_D' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_G', 'Tibia gauche', 'Tibia cote gauche', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_G' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANGE_1', 'Premiere phalange', 'Premiere phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANGE_1' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANGE_2', 'Deuxieme phalange', 'Deuxieme phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANGE_2' AND tipologia_sigla='13.13' AND lingua='FR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PHALANGE_3', 'Troisieme phalange', 'Troisieme phalange', '13.13', 'FR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='PHALANGE_3' AND tipologia_sigla='13.13' AND lingua='FR');

-- Arabic (AR)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ADHUD_AYMAN', 'عضد أيمن', 'عضد الجانب الأيمن', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ADHUD_AYMAN' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ADHUD_AYSAR', 'عضد أيسر', 'عضد الجانب الأيسر', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='ADHUD_AYSAR' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FAKHIDH_AYMAN', 'فخذ أيمن', 'فخذ الجانب الأيمن', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FAKHIDH_AYMAN' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FAKHIDH_AYSAR', 'فخذ أيسر', 'فخذ الجانب الأيسر', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FAKHIDH_AYSAR' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'QASABA_AYMAN', 'قصبة يمنى', 'قصبة الجانب الأيمن', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='QASABA_AYMAN' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'QASABA_AYSAR', 'قصبة يسرى', 'قصبة الجانب الأيسر', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='QASABA_AYSAR' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SULAMIYYA_1', 'السلامية الأولى', 'السلامية الأولى', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SULAMIYYA_1' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SULAMIYYA_2', 'السلامية الثانية', 'السلامية الثانية', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SULAMIYYA_2' AND tipologia_sigla='13.13' AND lingua='AR');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SULAMIYYA_3', 'السلامية الثالثة', 'السلامية الثالثة', '13.13', 'AR'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='SULAMIYYA_3' AND tipologia_sigla='13.13' AND lingua='AR');

-- Catalan (CA)
INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMER_DX', 'Humer dret', 'Humer costat dret', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMER_DX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMER_SX', 'Humer esquerre', 'Humer costat esquerre', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='HUMER_SX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_DX', 'Femur dret', 'Femur costat dret', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_DX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_SX', 'Femur esquerre', 'Femur costat esquerre', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FEMUR_SX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_DX', 'Tibia dreta', 'Tibia costat dret', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_DX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_SX', 'Tibia esquerra', 'Tibia costat esquerre', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='TIBIA_SX' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_1', 'Primera falange', 'Primera falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_1' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_2', 'Segona falange', 'Segona falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_2' AND tipologia_sigla='13.13' AND lingua='CA');

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_3', 'Tercera falange', 'Tercera falange', '13.13', 'CA'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND sigla='FALANGE_3' AND tipologia_sigla='13.13' AND lingua='CA');

-- =====================================================
-- Polish, Romanian, Portuguese, Greek (5.28.0)
-- Same codes as Spanish/French. NOT EXISTS on both unique keys
-- (sigla and sigla_estesa): safe to run again, never overwrites
-- =====================================================

-- Polish (PL)

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMOWY', 'Kontekst domowy', 'Kontekst mieszkalny/domowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='DOMOWY' OR sigla_estesa='Kontekst domowy'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RYTUALNY', 'Kontekst rytualny', 'Kontekst obrzędowy/rytualny', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='RYTUALNY' OR sigla_estesa='Kontekst rytualny'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'GROBOWY', 'Kontekst grobowy', 'Kontekst sepulkralny/grobowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='GROBOWY' OR sigla_estesa='Kontekst grobowy'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUKCYJNY', 'Kontekst produkcyjny', 'Kontekst rzemieślniczy/przemysłowy', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='PRODUKCYJNY' OR sigla_estesa='Kontekst produkcyjny'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ODPADKI', 'Depozyt odpadków', 'Wysypisko/depozyt odpadków', '13.1', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PL' AND (sigla='ODPADKI' OR sigla_estesa='Depozyt odpadków'));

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
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Dzik', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='SUS_SCROFA' OR sigla_estesa='Sus scrofa'));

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
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Owca/koza nieoznaczona', '13.11', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PL' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CZASZKA', 'Czaszka', 'Kości czaszki', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='CZASZKA' OR sigla_estesa='Czaszka'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ZUCHWA', 'Żuchwa', 'Żuchwa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='ZUCHWA' OR sigla_estesa='Żuchwa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ZEBY', 'Zęby', 'Elementy uzębienia', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='ZEBY' OR sigla_estesa='Zęby'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KREGI', 'Kręgi', 'Kręgosłup', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='KREGI' OR sigla_estesa='Kręgi'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ZEBRA', 'Żebra', 'Żebra', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='ZEBRA' OR sigla_estesa='Żebra'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'LOPATKA', 'Łopatka', 'Łopatka', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='LOPATKA' OR sigla_estesa='Łopatka'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_RAMIENNA', 'Kość ramienna', 'Kość ramienna', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='KOSC_RAMIENNA' OR sigla_estesa='Kość ramienna'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_PROMIENIOWA', 'Kość promieniowa', 'Kość promieniowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='KOSC_PROMIENIOWA' OR sigla_estesa='Kość promieniowa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MIEDNICA', 'Miednica', 'Miednica', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='MIEDNICA' OR sigla_estesa='Miednica'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_UDOWA', 'Kość udowa', 'Kość udowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='KOSC_UDOWA' OR sigla_estesa='Kość udowa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PISZCZEL', 'Piszczel', 'Kość piszczelowa', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='PISZCZEL' OR sigla_estesa='Piszczel'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PALICZKI', 'Paliczki', 'Paliczki', '13.12', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PL' AND (sigla='PALICZKI' OR sigla_estesa='Paliczki'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_RAMIENNA_P', 'Kość ramienna prawa', 'Kość ramienna strona prawa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='KOSC_RAMIENNA_P' OR sigla_estesa='Kość ramienna prawa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_RAMIENNA_L', 'Kość ramienna lewa', 'Kość ramienna strona lewa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='KOSC_RAMIENNA_L' OR sigla_estesa='Kość ramienna lewa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_UDOWA_P', 'Kość udowa prawa', 'Kość udowa strona prawa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='KOSC_UDOWA_P' OR sigla_estesa='Kość udowa prawa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KOSC_UDOWA_L', 'Kość udowa lewa', 'Kość udowa strona lewa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='KOSC_UDOWA_L' OR sigla_estesa='Kość udowa lewa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PISZCZEL_P', 'Piszczel prawa', 'Piszczel strona prawa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PISZCZEL_P' OR sigla_estesa='Piszczel prawa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PISZCZEL_L', 'Piszczel lewa', 'Piszczel strona lewa', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PISZCZEL_L' OR sigla_estesa='Piszczel lewa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PALICZEK_1', 'Paliczek bliższy', 'Pierwszy paliczek', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PALICZEK_1' OR sigla_estesa='Paliczek bliższy'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PALICZEK_2', 'Paliczek środkowy', 'Drugi paliczek', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PALICZEK_2' OR sigla_estesa='Paliczek środkowy'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PALICZEK_3', 'Paliczek dalszy', 'Trzeci paliczek', '13.13', 'PL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PL' AND (sigla='PALICZEK_3' OR sigla_estesa='Paliczek dalszy'));

-- Romanian (RO)

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTIC', 'Context domestic', 'Context rezidențial/domestic', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='DOMESTIC' OR sigla_estesa='Context domestic'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUAL', 'Context ritual', 'Context ceremonial/ritual', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='RITUAL' OR sigla_estesa='Context ritual'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERAR', 'Context funerar', 'Context sepulcral/funerar', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='FUNERAR' OR sigla_estesa='Context funerar'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUCTIV', 'Context productiv', 'Context industrial/meșteșugăresc', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='PRODUCTIV' OR sigla_estesa='Context productiv'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DESEURI', 'Depozit de deșeuri', 'Depunere de deșeuri/resturi', '13.1', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='RO' AND (sigla='DESEURI' OR sigla_estesa='Depozit de deșeuri'));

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
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Mistreț', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='SUS_SCROFA' OR sigla_estesa='Sus scrofa'));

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
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Oaie/capră nedeterminată', '13.11', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='RO' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIU', 'Craniu', 'Oasele craniului', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='CRANIU' OR sigla_estesa='Craniu'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBULA', 'Mandibulă', 'Mandibulă', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='MANDIBULA' OR sigla_estesa='Mandibulă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DINTI', 'Dinți', 'Elemente dentare', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='DINTI' OR sigla_estesa='Dinți'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRE', 'Vertebre', 'Coloana vertebrală', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='VERTEBRE' OR sigla_estesa='Vertebre'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COASTE', 'Coaste', 'Coaste', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='COASTE' OR sigla_estesa='Coaste'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SCAPULA', 'Scapulă', 'Scapulă', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='SCAPULA' OR sigla_estesa='Scapulă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS', 'Humerus', 'Humerus', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='HUMERUS' OR sigla_estesa='Humerus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIUS', 'Radius', 'Radius', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='RADIUS' OR sigla_estesa='Radius'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BAZIN', 'Bazin', 'Bazin', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='BAZIN' OR sigla_estesa='Bazin'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Femur', 'Femur', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='FEMUR' OR sigla_estesa='Femur'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tibie', 'Tibie', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='TIBIA' OR sigla_estesa='Tibie'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE', 'Falange', 'Falange', '13.12', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='RO' AND (sigla='FALANGE' OR sigla_estesa='Falange'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_DR', 'Humerus drept', 'Humerus partea dreaptă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='HUMERUS_DR' OR sigla_estesa='Humerus drept'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'HUMERUS_ST', 'Humerus stâng', 'Humerus partea stângă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='HUMERUS_ST' OR sigla_estesa='Humerus stâng'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_DR', 'Femur drept', 'Femur partea dreaptă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FEMUR_DR' OR sigla_estesa='Femur drept'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_ST', 'Femur stâng', 'Femur partea stângă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FEMUR_ST' OR sigla_estesa='Femur stâng'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_DR', 'Tibie dreaptă', 'Tibie partea dreaptă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='TIBIA_DR' OR sigla_estesa='Tibie dreaptă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_ST', 'Tibie stângă', 'Tibie partea stângă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='TIBIA_ST' OR sigla_estesa='Tibie stângă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGA_1', 'Prima falangă', 'Prima falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FALANGA_1' OR sigla_estesa='Prima falangă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGA_2', 'A doua falangă', 'A doua falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FALANGA_2' OR sigla_estesa='A doua falangă'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGA_3', 'A treia falangă', 'A treia falangă', '13.13', 'RO'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='RO' AND (sigla='FALANGA_3' OR sigla_estesa='A treia falangă'));

-- Portuguese (PT)

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DOMESTICO', 'Contexto doméstico', 'Contexto residencial/doméstico', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='DOMESTICO' OR sigla_estesa='Contexto doméstico'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RITUAL', 'Contexto ritual', 'Contexto cerimonial/ritual', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='RITUAL' OR sigla_estesa='Contexto ritual'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FUNERARIO', 'Contexto funerário', 'Contexto sepulcral/funerário', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='FUNERARIO' OR sigla_estesa='Contexto funerário'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PRODUTIVO', 'Contexto produtivo', 'Contexto industrial/artesanal', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='PRODUTIVO' OR sigla_estesa='Contexto produtivo'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'LIXO', 'Depósito de lixo', 'Depósito de detritos/lixo', '13.1', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='PT' AND (sigla='LIXO' OR sigla_estesa='Depósito de lixo'));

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
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Javali', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='SUS_SCROFA' OR sigla_estesa='Sus scrofa'));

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
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovelha/cabra indeterminada', '13.11', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='PT' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CRANIO', 'Crânio', 'Ossos do crânio', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='CRANIO' OR sigla_estesa='Crânio'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MANDIBULA', 'Mandíbula', 'Mandíbula', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='MANDIBULA' OR sigla_estesa='Mandíbula'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DENTES', 'Dentes', 'Elementos dentários', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='DENTES' OR sigla_estesa='Dentes'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VERTEBRAS', 'Vértebras', 'Coluna vertebral', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='VERTEBRAS' OR sigla_estesa='Vértebras'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'COSTELAS', 'Costelas', 'Costelas', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='COSTELAS' OR sigla_estesa='Costelas'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'ESCAPULA', 'Escápula', 'Escápula', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='ESCAPULA' OR sigla_estesa='Escápula'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'UMERO', 'Úmero', 'Úmero', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='UMERO' OR sigla_estesa='Úmero'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'RADIO', 'Rádio', 'Rádio', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='RADIO' OR sigla_estesa='Rádio'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PELVE', 'Pélvis', 'Pélvis', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='PELVE' OR sigla_estesa='Pélvis'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR', 'Fémur', 'Fémur', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='FEMUR' OR sigla_estesa='Fémur'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA', 'Tíbia', 'Tíbia', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='TIBIA' OR sigla_estesa='Tíbia'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGES', 'Falanges', 'Falanges', '13.12', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='PT' AND (sigla='FALANGES' OR sigla_estesa='Falanges'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'UMERO_DIR', 'Úmero direito', 'Úmero lado direito', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='UMERO_DIR' OR sigla_estesa='Úmero direito'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'UMERO_ESQ', 'Úmero esquerdo', 'Úmero lado esquerdo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='UMERO_ESQ' OR sigla_estesa='Úmero esquerdo'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_DIR', 'Fémur direito', 'Fémur lado direito', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FEMUR_DIR' OR sigla_estesa='Fémur direito'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FEMUR_ESQ', 'Fémur esquerdo', 'Fémur lado esquerdo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FEMUR_ESQ' OR sigla_estesa='Fémur esquerdo'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_DIR', 'Tíbia direita', 'Tíbia lado direito', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='TIBIA_DIR' OR sigla_estesa='Tíbia direita'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TIBIA_ESQ', 'Tíbia esquerda', 'Tíbia lado esquerdo', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='TIBIA_ESQ' OR sigla_estesa='Tíbia esquerda'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_1', 'Primeira falange', 'Primeira falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FALANGE_1' OR sigla_estesa='Primeira falange'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_2', 'Segunda falange', 'Segunda falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FALANGE_2' OR sigla_estesa='Segunda falange'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALANGE_3', 'Terceira falange', 'Terceira falange', '13.13', 'PT'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='PT' AND (sigla='FALANGE_3' OR sigla_estesa='Terceira falange'));

-- Greek (EL)

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OIKIAKO', 'Οικιακό πλαίσιο', 'Οικιστικό/οικιακό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='OIKIAKO' OR sigla_estesa='Οικιακό πλαίσιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TELETOURGIKO', 'Τελετουργικό πλαίσιο', 'Τελετουργικό/λατρευτικό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='TELETOURGIKO' OR sigla_estesa='Τελετουργικό πλαίσιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'TAFIKO', 'Ταφικό πλαίσιο', 'Ταφικό/νεκρικό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='TAFIKO' OR sigla_estesa='Ταφικό πλαίσιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PARAGOGIKO', 'Παραγωγικό πλαίσιο', 'Βιοτεχνικό/εργαστηριακό πλαίσιο', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='PARAGOGIKO' OR sigla_estesa='Παραγωγικό πλαίσιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'APORRIMMATA', 'Απόθεση απορριμμάτων', 'Απόθεση απορριμμάτων/λυμάτων', '13.1', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.1' AND lingua='EL' AND (sigla='APORRIMMATA' OR sigla_estesa='Απόθεση απορριμμάτων'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Οικόσιτο βοοειδές', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='BOS_TAURUS' OR sigla_estesa='Bos taurus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Οικόσιτο πρόβατο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='OVIS_ARIES' OR sigla_estesa='Ovis aries'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Οικόσιτη αίγα', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CAPRA_HIRCUS' OR sigla_estesa='Capra hircus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Οικόσιτος χοίρος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='SUS_DOMESTICUS' OR sigla_estesa='Sus domesticus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SUS_SCROFA', 'Sus scrofa', 'Αγριόχοιρος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='SUS_SCROFA' OR sigla_estesa='Sus scrofa'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Ελάφι', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CERVUS_ELAPHUS' OR sigla_estesa='Cervus elaphus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Άλογο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='EQUUS_CABALLUS' OR sigla_estesa='Equus caballus'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Οικόσιτος σκύλος', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='CANIS_FAMILIARIS' OR sigla_estesa='Canis familiaris'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Πρόβατο/αίγα απροσδιόριστο', '13.11', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.11' AND lingua='EL' AND (sigla='OVIS_CAPRA' OR sigla_estesa='Ovis/Capra'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KRANIO', 'Κρανίο', 'Οστά του κρανίου', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='KRANIO' OR sigla_estesa='Κρανίο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KATO_GNATHOS', 'Κάτω γνάθος', 'Κάτω γνάθος', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='KATO_GNATHOS' OR sigla_estesa='Κάτω γνάθος'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'DONTIA', 'Δόντια', 'Οδοντικά στοιχεία', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='DONTIA' OR sigla_estesa='Δόντια'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'SPONDYLOI', 'Σπόνδυλοι', 'Σπονδυλική στήλη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='SPONDYLOI' OR sigla_estesa='Σπόνδυλοι'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'PLEVRES', 'Πλευρές', 'Πλευρές', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='PLEVRES' OR sigla_estesa='Πλευρές'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'OMOPLATI', 'Ωμοπλάτη', 'Ωμοπλάτη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='OMOPLATI' OR sigla_estesa='Ωμοπλάτη'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VRACHIONIO', 'Βραχιόνιο', 'Βραχιόνιο οστό', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='VRACHIONIO' OR sigla_estesa='Βραχιόνιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KERKIDA', 'Κερκίδα', 'Κερκίδα', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='KERKIDA' OR sigla_estesa='Κερκίδα'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'LEKANI', 'Λεκάνη', 'Λεκάνη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='LEKANI' OR sigla_estesa='Λεκάνη'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MIRIAIO', 'Μηριαίο', 'Μηριαίο οστό', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='MIRIAIO' OR sigla_estesa='Μηριαίο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KNIMI', 'Κνήμη', 'Κνήμη', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='KNIMI' OR sigla_estesa='Κνήμη'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALAGGES', 'Φάλαγγες', 'Φάλαγγες', '13.12', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.12' AND lingua='EL' AND (sigla='FALAGGES' OR sigla_estesa='Φάλαγγες'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VRACHIONIO_D', 'Δεξί βραχιόνιο', 'Βραχιόνιο δεξιάς πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='VRACHIONIO_D' OR sigla_estesa='Δεξί βραχιόνιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'VRACHIONIO_A', 'Αριστερό βραχιόνιο', 'Βραχιόνιο αριστερής πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='VRACHIONIO_A' OR sigla_estesa='Αριστερό βραχιόνιο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MIRIAIO_D', 'Δεξί μηριαίο', 'Μηριαίο δεξιάς πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='MIRIAIO_D' OR sigla_estesa='Δεξί μηριαίο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'MIRIAIO_A', 'Αριστερό μηριαίο', 'Μηριαίο αριστερής πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='MIRIAIO_A' OR sigla_estesa='Αριστερό μηριαίο'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KNIMI_D', 'Δεξιά κνήμη', 'Κνήμη δεξιάς πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='KNIMI_D' OR sigla_estesa='Δεξιά κνήμη'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'KNIMI_A', 'Αριστερή κνήμη', 'Κνήμη αριστερής πλευράς', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='KNIMI_A' OR sigla_estesa='Αριστερή κνήμη'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALAGGA_1', 'Πρώτη φάλαγγα', 'Πρώτη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='FALAGGA_1' OR sigla_estesa='Πρώτη φάλαγγα'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALAGGA_2', 'Δεύτερη φάλαγγα', 'Δεύτερη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='FALAGGA_2' OR sigla_estesa='Δεύτερη φάλαγγα'));

INSERT INTO pyarchinit_thesaurus_sigle (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
SELECT 'fauna_table', 'FALAGGA_3', 'Τρίτη φάλαγγα', 'Τρίτη φάλαγγα', '13.13', 'EL'
WHERE NOT EXISTS (SELECT 1 FROM pyarchinit_thesaurus_sigle WHERE nome_tabella='fauna_table' AND tipologia_sigla='13.13' AND lingua='EL' AND (sigla='FALAGGA_3' OR sigla_estesa='Τρίτη φάλαγγα'));
