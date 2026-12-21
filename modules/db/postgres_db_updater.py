'''
PostgreSQL Database Updater for PyArchInit
Handles database schema updates and migrations for PostgreSQL databases

Created on 2024
@author: Enzo Cocca <enzo.ccc@gmail.com>
'''

from datetime import datetime

try:
    from qgis.PyQt.QtWidgets import QMessageBox
    from qgis.core import Qgis, QgsMessageLog
    QGIS_AVAILABLE = True
except:
    QGIS_AVAILABLE = False


class PostgresDbUpdater:
    def __init__(self, db_manager, parent=None):
        """
        Inizializza l'updater per PostgreSQL

        Args:
            db_manager: istanza di Pyarchinit_db_management
            parent: widget parent per i messaggi (opzionale)
        """
        self.db_manager = db_manager
        self.parent = parent
        self.updates_made = []

    def log_message(self, message, level=None):
        """Log dei messaggi tramite QgsMessageLog"""
        if QGIS_AVAILABLE:
            QgsMessageLog.logMessage(message, "PyArchInit DB Updater", level or Qgis.Info)
        self.updates_made.append(message)

    def run_essential_migrations(self):
        """
        Esegue migrazioni essenziali (leggere) necessarie per evitare errori.
        Questa funzione è pensata per essere veloce e sicura da eseguire ad ogni connessione.
        """
        try:
            # Aggiorna struttura_table con nuovi campi AR
            self.update_struttura_table()
            # Aggiorna la view pyarchinit_strutture_view con i nuovi campi
            self.update_strutture_view()
            # Crea fauna_table se non esiste
            self.update_fauna_table()
            # Aggiunge voci thesaurus per fauna_table
            self.update_fauna_thesaurus()
            # Aggiunge voci thesaurus per ut_table
            self.update_ut_thesaurus()
            # Fix thesaurus entries with display names instead of table names
            self.fix_thesaurus_nome_tabella()
            # Aggiorna ut_table con nuovi campi analisi (v4.9.67+)
            self.update_ut_table()
            # Aggiorna inventario_materiali_table con colonne mancanti (quota_usm, ecc.)
            self.update_inventario_materiali_table()
            # Crea inventario_lapidei_table se non esiste (richiesta dai SQL di concorrenza)
            self.update_inventario_lapidei_table()
            # Crea tabelle gestione sito (personale, presenze, attrezzature, budget, computo_metrico)
            self.update_personale_table()
            self.update_presenze_table()
            self.update_attrezzature_table()
            self.update_budget_table()
            self.update_computo_metrico_table()
            # Aggiunge voci thesaurus per tabelle gestione cantiere (14.x)
            self.update_site_management_thesaurus()
            # Vocabolario delle schede nelle 11 lingue (5.30.0)
            self.update_forms_thesaurus()
            # Aggiunge colonne us_table mancanti (es. other_locations, yE-F)
            self.update_us_table()
            # Aggiunge node_uuid (bridge s3dgraphy, Phase 1) se mancante
            self.update_node_uuid_columns()
            # Provenienza dei media per il deposito StratiGraph (5.23.0)
            self.update_media_provenance_columns()
        except Exception as e:
            self.log_message(f"Errore durante migrazioni essenziali: {e}")

    def update_us_table(self):
        """Aggiunge le colonne us_table mancanti richieste dall'ORM.

        yE-F multi-folder paradata (yed-f-multifolder-5.9.0-alpha) introduced
        ``us_table.other_locations``; the ORM selects it, so a DB that predates
        the yE-F migration errors on open until the column exists.
        """
        try:
            if self.table_exists('us_table'):
                self.add_column_if_missing('us_table', 'other_locations', 'TEXT')
        except Exception as e:
            self.log_message(f"update_us_table: {e}")

    def update_node_uuid_columns(self):
        """Aggiunge node_uuid (bridge s3dgraphy, Phase 1) alle tabelle target.

        Stesso schema della migrazione manuale
        scripts/migrations/2026_05_node_uuid_backfill.py (colonna TEXT +
        indice UNIQUE parziale con lo stesso nome, così la migrazione resta
        idempotente). Qui si aggiunge solo la colonna: il backfill dei
        valori uuid7 resta a carico della migrazione manuale o del sync
        yEd, che tollerano i NULL (match su chiave naturale).
        """
        from sqlalchemy import text
        for table in ('us_table', 'inventario_materiali_table',
                      'periodizzazione_table'):
            try:
                if not self.table_exists(table):
                    continue
                self.add_column_if_missing(table, 'node_uuid', 'TEXT')
                with self.db_manager.engine.connect() as conn:
                    conn.execute(text(
                        f"CREATE UNIQUE INDEX IF NOT EXISTS "
                        f"ix_{table}_node_uuid ON {table}(node_uuid) "
                        f"WHERE node_uuid IS NOT NULL"))
                    conn.execute(text("COMMIT"))
            except Exception as e:
                self.log_message(f"update_node_uuid_columns({table}): {e}")

    def update_media_provenance_columns(self):
        """Provenienza dei media per il deposito StratiGraph (5.23.0):
        media_table autore/autore_orcid/licenza/data_acquisizione/fonte_url,
        site_table fotografo/fotografo_orcid/licenza — TEXT, vuote."""
        from .sqlite_db_updater import MEDIA_PROVENANCE_COLUMNS
        for table, cols in MEDIA_PROVENANCE_COLUMNS.items():
            try:
                if not self.table_exists(table):
                    continue
                for col in cols:
                    self.add_column_if_missing(table, col, 'TEXT')
            except Exception as e:
                self.log_message(f"update_media_provenance_columns({table}): {e}")

    def check_and_update_database(self):
        """Controlla e aggiorna il database PostgreSQL"""
        try:
            # FAST PATH: Run essential column migrations only (lightweight)
            # These are needed to prevent errors when accessing forms
            self.run_essential_migrations()

            # PERFORMANCE FIX: Skip heavy checks on connection
            # These should only run on explicit user request (menu "Update Database")
            self.log_message("Database check skipped for performance - use 'Update Database' menu if needed")
            return True

            # === DISABLED FOR PERFORMANCE ===
            # All the code below is disabled to speed up connection
            # Uncomment if you need to force database updates

            self.log_message("Controllo database PostgreSQL per aggiornamenti necessari...")

            # Quick check if views already exist with correct columns - skip heavy operations
            from sqlalchemy import text
            try:
                us_view_check = text("SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pyarchinit_us_view'")
                usm_view_check = text("SELECT COUNT(*) FROM information_schema.columns WHERE table_name = 'pyarchinit_usm_view'")
                us_cols = self.db_manager._execute_sql(us_view_check).scalar() or 0
                usm_cols = self.db_manager._execute_sql(usm_view_check).scalar() or 0
                views_exist = us_cols >= 80 and usm_cols >= 60  # Views have ~85 and ~66 columns
            except:
                views_exist = False

            # Aggiorna la tabella thesaurus
            self.update_thesaurus_table()

            # Aggiorna la tabella reperti
            self.update_reperti_table()

            # Skip heavy VIEW operations if they already exist
            if not views_exist:
                # Aggiorna la view pyarchinit_us_view
                self.update_us_view()

                # Aggiorna la view pyarchinit_usm_view
                self.update_usm_view()
            else:
                self.log_message("Views già esistenti e aggiornate - skip ricreazione")

            # Installa/aggiorna i trigger per il tracking delle attività
            self.update_activity_triggers()

            # Installa/aggiorna le voci thesaurus per Pottery
            self.update_pottery_thesaurus()

            # Aggiorna pottery_table con nuovi campi decorazione
            self.update_pottery_table()

            # Installa/aggiorna le funzioni per la sincronizzazione automatica dei GRANT
            self.install_grant_sync_functions()

            # Aggiorna inventario_materiali_table con nuovi campi photo_id e drawing_id
            self.update_inventario_materiali_table()

            # Aggiorna struttura_table con nuovi campi Architettura Rupestre
            self.update_struttura_table()

            # Crea indici di performance per query frequenti
            self.create_performance_indexes()

            if self.updates_made:
                message = f"Database PostgreSQL aggiornato con successo!\n\nModifiche effettuate:\n" + \
                         "\n".join(f"- {update}" for update in self.updates_made)
                if QGIS_AVAILABLE and self.parent:
                    QMessageBox.information(self.parent, "Aggiornamento Completato", message)
                else:
                    print(message)
            else:
                self.log_message("Nessun aggiornamento necessario per il database PostgreSQL")

            return True

        except Exception as e:
            error_msg = f"Errore durante l'aggiornamento del database PostgreSQL: {str(e)}"
            self.log_message(error_msg)
            if QGIS_AVAILABLE and self.parent:
                QMessageBox.critical(self.parent, "Errore Aggiornamento", error_msg)
            return False
    
    def column_exists(self, table_name, column_name):
        """Verifica se una colonna esiste nella tabella"""
        try:
            from sqlalchemy import text
            # Use direct query with values interpolated (safe for known table/column names)
            query = text(f"""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = '{table_name}'
                AND column_name = '{column_name}'
            """)
            result = self.db_manager._execute_sql(query)
            return result.fetchone() is not None
        except Exception as e:
            self.log_message(f"Errore verificando colonna {column_name} in {table_name}: {e}")
            return False
    
    def add_column_if_missing(self, table_name, column_name, column_type, default_value=None):
        """Aggiunge una colonna se non esiste"""
        if not self.column_exists(table_name, column_name):
            try:
                from sqlalchemy import text
                if default_value is not None:
                    sql = text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type} DEFAULT {default_value}")
                else:
                    sql = text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}")

                # Use connection context for proper transaction handling
                with self.db_manager.engine.connect() as conn:
                    conn.execute(sql)
                    conn.execute(text("COMMIT"))
                self.log_message(f"Aggiunta colonna {column_name} a tabella {table_name}")
                return True
            except Exception as e:
                self.log_message(f"Errore aggiungendo colonna {column_name} a {table_name}: {e}")
                return False
        return False

    def get_column_position(self, table_name, column_name):
        """Restituisce la posizione ordinale di una colonna"""
        try:
            from sqlalchemy import text
            # Use direct query with values interpolated (safe for known table/column names)
            query = text(f"""
                SELECT ordinal_position
                FROM information_schema.columns
                WHERE table_name = '{table_name}'
                AND column_name = '{column_name}'
            """)
            result = self.db_manager._execute_sql(query)
            row = result.fetchone()
            return row[0] if row else None
        except Exception as e:
            self.log_message(f"Errore verificando posizione colonna {column_name} in {table_name}: {e}")
            return None

    def reorder_pottery_datazione_column(self):
        """
        Riordina la colonna datazione nella pottery_table se si trova dopo i campi audit.
        La colonna datazione deve essere in posizione 36 (dopo decoration_position e prima di editing_by).
        """
        try:
            from sqlalchemy import text

            # Verifica se datazione esiste e se è dopo editing_by
            datazione_pos = self.get_column_position('pottery_table', 'datazione')
            editing_by_pos = self.get_column_position('pottery_table', 'editing_by')

            if datazione_pos is None:
                return False  # datazione non esiste ancora

            if editing_by_pos is None:
                return False  # audit fields non esistono ancora

            if datazione_pos < editing_by_pos:
                self.log_message("Colonna datazione già nella posizione corretta")
                return False  # datazione è già prima di editing_by

            self.log_message("Riordinamento colonna datazione in pottery_table...")

            # Esegui il riordinamento ricreando la tabella
            reorder_sql = text("""
                DO $$
                DECLARE
                    v_view_def TEXT;
                BEGIN
                    -- Salva la definizione della view se esiste
                    SELECT pg_get_viewdef('active_editing_sessions', true) INTO v_view_def;

                    -- Drop della view
                    DROP VIEW IF EXISTS active_editing_sessions;

                    -- Crea tabella temporanea con ordine corretto
                    CREATE TABLE pottery_table_reorder (
                        id_rep BIGINT NOT NULL,
                        id_number BIGINT,
                        sito text,
                        area text,
                        us TEXT,
                        box BIGINT,
                        photo text,
                        drawing text,
                        anno BIGINT,
                        fabric text,
                        percent text,
                        material text,
                        form text,
                        specific_form text,
                        ware text,
                        munsell text,
                        surf_trat text,
                        exdeco character varying(4),
                        intdeco character varying(4),
                        wheel_made character varying(4),
                        descrip_ex_deco text,
                        descrip_in_deco text,
                        note text,
                        diametro_max numeric(7,3),
                        qty BIGINT,
                        diametro_rim numeric(7,3),
                        diametro_bottom numeric(7,3),
                        diametro_height numeric(7,3),
                        diametro_preserved numeric(7,3),
                        specific_shape text,
                        bag BIGINT,
                        sector text,
                        decoration_type text,
                        decoration_motif text,
                        decoration_position text,
                        datazione text,
                        editing_by varchar(100),
                        editing_since timestamp,
                        version_number int4 DEFAULT 1,
                        last_modified_by varchar(100),
                        last_modified_timestamp timestamp,
                        audit_trail jsonb DEFAULT '[]'::jsonb
                    );

                    -- Copia i dati
                    INSERT INTO pottery_table_reorder
                    SELECT id_rep, id_number, sito, area, us, box, photo, drawing, anno,
                           fabric, percent, material, form, specific_form, ware, munsell,
                           surf_trat, exdeco, intdeco, wheel_made, descrip_ex_deco,
                           descrip_in_deco, note, diametro_max, qty, diametro_rim,
                           diametro_bottom, diametro_height, diametro_preserved,
                           specific_shape, bag, sector, decoration_type, decoration_motif,
                           decoration_position, datazione, editing_by, editing_since,
                           version_number, last_modified_by, last_modified_timestamp, audit_trail
                    FROM pottery_table;

                    -- Drop vecchia tabella
                    DROP TABLE pottery_table;

                    -- Rinomina nuova tabella
                    ALTER TABLE pottery_table_reorder RENAME TO pottery_table;

                    -- Ricrea constraints
                    ALTER TABLE pottery_table ADD PRIMARY KEY (id_rep);

                    -- Ricollega sequence se esiste
                    IF EXISTS (SELECT 1 FROM pg_sequences WHERE schemaname = 'public' AND sequencename = 'pottery_table_id_rep_seq') THEN
                        ALTER SEQUENCE pottery_table_id_rep_seq OWNED BY pottery_table.id_rep;
                        ALTER TABLE pottery_table ALTER COLUMN id_rep SET DEFAULT nextval('pottery_table_id_rep_seq');
                    END IF;

                    -- Ricrea unique constraint
                    ALTER TABLE pottery_table ADD CONSTRAINT ID_rep_unico UNIQUE (sito, id_number);

                    -- Ricrea la view
                    CREATE VIEW active_editing_sessions AS
                    SELECT 'pottery_table'::text AS table_name,
                        pottery_table.id_rep,
                        pottery_table.editing_by,
                        pottery_table.editing_since
                    FROM pottery_table
                    WHERE pottery_table.editing_by IS NOT NULL
                    UNION ALL
                    SELECT 'us_table'::text AS table_name,
                        us_table.id_us AS id_rep,
                        us_table.editing_by,
                        us_table.editing_since
                    FROM us_table
                    WHERE us_table.editing_by IS NOT NULL;

                    -- Sincronizza i permessi
                    PERFORM sync_grants_for_table('pottery_table');

                END $$;
            """)

            with self.db_manager.engine.connect() as conn:
                conn.execute(reorder_sql)
                conn.execute(text("COMMIT"))

            self.log_message("Colonna datazione riordinata correttamente in pottery_table")
            return True

        except Exception as e:
            self.log_message(f"Errore durante il riordinamento della colonna datazione: {e}")
            return False
    
    def update_thesaurus_table(self):
        """Aggiorna la tabella pyarchinit_thesaurus_sigle"""
        self.log_message("Controllo tabella pyarchinit_thesaurus_sigle...")
        
        try:
            # Verifica se la tabella esiste
            from sqlalchemy import text
            query = text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_name = 'pyarchinit_thesaurus_sigle' 
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()
            
            if not result:
                self.log_message("Tabella pyarchinit_thesaurus_sigle non trovata, skip")
                return
            
            # Aggiungi colonne mancanti
            updated = False
            
            # Colonne base che potrebbero mancare
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'lingua', 'VARCHAR(10)', "'it'")
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'order_layer', 'INTEGER', '0')
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'id_parent', 'INTEGER', 'NULL')
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'parent_sigla', 'VARCHAR(100)', 'NULL')
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'hierarchy_level', 'INTEGER', '0')
            
            # Colonne richieste dal codice PyArchInit
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'n_tipologia', 'INTEGER', 'NULL')
            updated |= self.add_column_if_missing('pyarchinit_thesaurus_sigle', 'n_sigla', 'INTEGER', 'NULL')
            
            if updated:
                self.log_message("Tabella pyarchinit_thesaurus_sigle aggiornata con successo")
            else:
                self.log_message("Tabella pyarchinit_thesaurus_sigle già aggiornata")
                
        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella thesaurus: {e}")
            raise
    
    def update_reperti_table(self):
        """Aggiorna la tabella pyarchinit_reperti"""
        self.log_message("Controllo tabella pyarchinit_reperti...")
        
        try:
            # Verifica se la tabella esiste
            from sqlalchemy import text
            query = text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_name = 'pyarchinit_reperti' 
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()
            
            if not result:
                self.log_message("Tabella pyarchinit_reperti non trovata, skip")
                return
            
            # Aggiungi campo quota se mancante
            updated = self.add_column_if_missing('pyarchinit_reperti', 'quota', 'REAL', 'NULL')
            
            if updated:
                self.log_message("Tabella pyarchinit_reperti aggiornata con successo")
                # Ricrea la view con il nuovo campo quota
                self._recreate_reperti_view()
            else:
                self.log_message("Tabella pyarchinit_reperti già aggiornata")
                # Controlla comunque se la view ha il campo quota
                self._check_and_update_reperti_view()
                
        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella reperti: {e}")
            raise
    
    def _recreate_reperti_view(self):
        """Ricrea la view pyarchinit_reperti_view con il campo quota"""
        try:
            from sqlalchemy import text
            
            # Drop existing view if any
            drop_query = text("DROP VIEW IF EXISTS pyarchinit_reperti_view CASCADE")
            self.db_manager._execute_sql(drop_query)
            
            # Create view with all fields including quota
            create_query = text("""
                CREATE VIEW pyarchinit_reperti_view AS 
                SELECT
                    a.gid,
                    a.the_geom,
                    a.id_rep,
                    a.siti,
                    a.quota,
                    b.id_invmat,
                    b.sito,
                    b.numero_inventario,
                    b.tipo_reperto,
                    b.criterio_schedatura,
                    b.definizione,
                    b.descrizione,
                    b.area::text,
                    b.us::text,
                    b.lavato,
                    b.nr_cassa,
                    b.luogo_conservazione,
                    b.stato_conservazione,
                    b.datazione_reperto,
                    b.elementi_reperto,
                    b.misurazioni,
                    b.rif_biblio,
                    b.tecnologie,
                    b.forme_minime,
                    b.forme_massime,
                    b.totale_frammenti,
                    b.corpo_ceramico,
                    b.rivestimento,
                    b.diametro_orlo,
                    b.peso,
                    b.tipo,
                    b.eve_orlo,
                    b.repertato,
                    b.diagnostico,
                    b.n_reperto,
                    b.tipo_contenitore,
                    b.struttura,
                    b.years::text as years,
                    b.schedatore,
                    b.date_scheda,
                    b.punto_rinv,
                    b.negativo_photo,
                    b.diapositiva
                FROM pyarchinit_reperti a
                JOIN inventario_materiali_table b ON 
                    a.siti = b.sito AND 
                    a.id_rep = b.numero_inventario
            """)
            self.db_manager._execute_sql(create_query)
            
            self.log_message("Ricreata view pyarchinit_reperti_view con campo quota")
            self.updates_made.append("pyarchinit_reperti_view")
            
        except Exception as e:
            self.log_message(f"Errore ricreando pyarchinit_reperti_view: {e}")
    
    def _check_and_update_reperti_view(self):
        """Controlla se la view ha il campo quota e la ricrea se necessario"""
        try:
            from sqlalchemy import text
            
            # Check if view exists and has quota field
            check_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'pyarchinit_reperti_view'
                AND column_name = 'quota'
            """)
            result = self.db_manager._execute_sql(check_query).fetchone()
            
            if not result:
                self.log_message("Campo quota mancante nella view, ricreazione...")
                self._recreate_reperti_view()
            
        except Exception as e:
            self.log_message(f"Errore controllando pyarchinit_reperti_view: {e}")
    
    def update_us_view(self):
        """Crea o aggiorna la view pyarchinit_us_view - gestisce colonne mancanti"""
        self.log_message("Controllo view pyarchinit_us_view...")

        try:
            from sqlalchemy import text

            # Prima verifica quali colonne esistono effettivamente
            check_columns_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'us_table' AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(check_columns_query)
            existing_us_columns = {row[0] for row in result}

            check_geo_columns_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'pyunitastratigrafiche' AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(check_geo_columns_query)
            existing_geo_columns = {row[0] for row in result}

            # Colonne obbligatorie dalla tabella geometrica
            geo_columns = [
                ('gid', 'pyunitastratigrafiche.gid::INTEGER as gid'),
                ('the_geom', 'pyunitastratigrafiche.the_geom'),
                ('tipo_us_s', 'pyunitastratigrafiche.tipo_us_s'),
                ('scavo_s', 'pyunitastratigrafiche.scavo_s'),
                ('area_s', 'pyunitastratigrafiche.area_s'),
                ('us_s', 'pyunitastratigrafiche.us_s'),
                ('stratigraph_index_us', 'pyunitastratigrafiche.stratigraph_index_us'),
            ]

            # Colonne dalla us_table - tutte opzionali
            us_columns = [
                'id_us', 'sito', 'area', 'us', 'struttura', 'd_stratigrafica',
                'd_interpretativa', 'descrizione', 'interpretazione', 'rapporti',
                'periodo_iniziale', 'fase_iniziale', 'periodo_finale', 'fase_finale',
                'attivita', 'anno_scavo', 'metodo_di_scavo', 'inclusi', 'campioni',
                'organici', 'inorganici', 'data_schedatura', 'schedatore', 'formazione',
                'stato_di_conservazione', 'colore', 'consistenza', 'unita_tipo',
                'settore', 'quad_par', 'ambient', 'saggio', 'elem_datanti',
                'funz_statica', 'lavorazione', 'spess_giunti', 'letti_posa', 'alt_mod',
                'un_ed_riass', 'reimp', 'posa_opera', 'quota_min_usm', 'quota_max_usm',
                'cons_legante', 'col_legante', 'aggreg_legante', 'con_text_mat',
                'col_materiale', 'inclusi_materiali_usm', 'n_catalogo_generale',
                'n_catalogo_interno', 'n_catalogo_internazionale', 'soprintendenza',
                'quota_relativa', 'quota_abs', 'ref_tm', 'ref_ra', 'ref_n', 'posizione',
                'criteri_distinzione', 'modo_formazione', 'componenti_organici',
                'componenti_inorganici', 'lunghezza_max', 'altezza_max', 'altezza_min',
                'profondita_max', 'profondita_min', 'larghezza_media', 'quota_max',
                'quota_min', 'piante', 'documentazione', 'scavato', 'cont_per',
                'order_layer', 'rapporti2', 'sing_doc', 'unita_edilizie',
                'quantificazioni', 'doc_usv'
            ]

            # Costruisci la lista di colonne disponibili
            select_parts = []

            # Aggiungi colonne geometriche esistenti
            for col_name, col_expr in geo_columns:
                if col_name in existing_geo_columns:
                    select_parts.append(col_expr)

            # Aggiungi colonne us_table esistenti
            for col in us_columns:
                if col in existing_us_columns:
                    select_parts.append(f'us_table.{col}')

            if not select_parts:
                self.log_message("Errore: nessuna colonna disponibile per la view")
                return

            # Costruisci e esegui la query CREATE VIEW
            select_clause = ',\n                    '.join(select_parts)
            create_query = f"""
                CREATE OR REPLACE VIEW pyarchinit_us_view AS
                SELECT
                    {select_clause}
                FROM pyunitastratigrafiche
                JOIN us_table ON
                    pyunitastratigrafiche.scavo_s = us_table.sito AND
                    pyunitastratigrafiche.area_s::text = us_table.area AND
                    pyunitastratigrafiche.us_s = us_table.us
                ORDER BY us_table.order_layer ASC, pyunitastratigrafiche.stratigraph_index_us ASC
            """

            self.db_manager._execute_sql(text(create_query))
            self.log_message(f"View pyarchinit_us_view creata/aggiornata con successo ({len(select_parts)} colonne)")

        except Exception as e:
            self.log_message(f"Errore creando/aggiornando pyarchinit_us_view: {e}")

    def update_usm_view(self):
        """Crea o aggiorna la view pyarchinit_usm_view - gestisce colonne mancanti"""
        self.log_message("Controllo view pyarchinit_usm_view...")

        try:
            from sqlalchemy import text

            # Prima verifica quali colonne esistono effettivamente
            check_columns_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'us_table' AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(check_columns_query)
            existing_us_columns = {row[0] for row in result}

            check_geo_columns_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'pyunitastratigrafiche_usm' AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(check_geo_columns_query)
            existing_geo_columns = {row[0] for row in result}

            # Colonne obbligatorie dalla tabella geometrica USM
            geo_columns = [
                ('gid', 'pyunitastratigrafiche_usm.gid::INTEGER as gid'),
                ('the_geom', 'pyunitastratigrafiche_usm.the_geom'),
                ('tipo_us_s', 'pyunitastratigrafiche_usm.tipo_us_s'),
                ('scavo_s', 'pyunitastratigrafiche_usm.scavo_s'),
                ('area_s', 'pyunitastratigrafiche_usm.area_s'),
                ('us_s', 'pyunitastratigrafiche_usm.us_s'),
                ('stratigraph_index_us', 'pyunitastratigrafiche_usm.stratigraph_index_us'),
            ]

            # Colonne dalla us_table - tutte opzionali
            us_columns = [
                'id_us', 'sito', 'area', 'us', 'struttura', 'd_stratigrafica',
                'd_interpretativa', 'descrizione', 'interpretazione', 'rapporti',
                'periodo_iniziale', 'fase_iniziale', 'periodo_finale', 'fase_finale',
                'attivita', 'anno_scavo', 'metodo_di_scavo', 'inclusi', 'campioni',
                'data_schedatura', 'schedatore', 'formazione', 'stato_di_conservazione',
                'colore', 'consistenza', 'unita_tipo', 'settore', 'quad_par', 'ambient',
                'saggio', 'elem_datanti', 'funz_statica', 'lavorazione', 'spess_giunti',
                'letti_posa', 'alt_mod', 'un_ed_riass', 'reimp', 'posa_opera',
                'quota_min_usm', 'quota_max_usm', 'cons_legante', 'col_legante',
                'aggreg_legante', 'con_text_mat', 'col_materiale', 'inclusi_materiali_usm',
                'n_catalogo_generale', 'n_catalogo_interno', 'n_catalogo_internazionale',
                'soprintendenza', 'quota_relativa', 'quota_abs', 'documentazione',
                'scavato', 'cont_per', 'order_layer', 'rapporti2', 'doc_usv'
            ]

            # Costruisci la lista di colonne disponibili
            select_parts = []

            # Aggiungi colonne geometriche esistenti
            for col_name, col_expr in geo_columns:
                if col_name in existing_geo_columns:
                    select_parts.append(col_expr)

            # Aggiungi colonne us_table esistenti
            for col in us_columns:
                if col in existing_us_columns:
                    select_parts.append(f'us_table.{col}')

            if not select_parts:
                self.log_message("Errore: nessuna colonna disponibile per la view USM")
                return

            # Costruisci e esegui la query CREATE VIEW
            select_clause = ',\n                    '.join(select_parts)
            create_query = f"""
                CREATE OR REPLACE VIEW pyarchinit_usm_view AS
                SELECT
                    {select_clause}
                FROM pyunitastratigrafiche_usm
                JOIN us_table ON
                    pyunitastratigrafiche_usm.scavo_s::text = us_table.sito AND
                    pyunitastratigrafiche_usm.area_s::text = us_table.area AND
                    pyunitastratigrafiche_usm.us_s = us_table.us
                ORDER BY us_table.order_layer ASC, pyunitastratigrafiche_usm.stratigraph_index_us ASC
            """

            self.db_manager._execute_sql(text(create_query))
            self.log_message(f"View pyarchinit_usm_view creata/aggiornata con successo ({len(select_parts)} colonne)")

        except Exception as e:
            self.log_message(f"Errore creando/aggiornando pyarchinit_usm_view: {e}")

    def update_activity_triggers(self):
        """Installa/aggiorna i trigger per il tracking delle attività"""
        self.log_message("Controllo trigger per tracking attività...")

        try:
            import os
            import re
            from sqlalchemy import text

            # Path to trigger SQL file
            trigger_file = os.path.join(os.path.dirname(__file__), os.pardir, os.pardir,
                                       'sql', 'create_activity_triggers.sql')

            if not os.path.exists(trigger_file):
                self.log_message(f"File trigger non trovato: {trigger_file}")
                return

            # Read the trigger SQL file
            with open(trigger_file, 'r', encoding='utf-8') as f:
                trigger_sql = f.read()

            # Execute the entire SQL file as a single transaction
            # PL/pgSQL functions use $$ delimiters so we can't split by ;
            with self.db_manager.engine.connect() as conn:
                try:
                    # Execute the entire script at once
                    conn.execute(text(trigger_sql))
                    conn.execute(text("COMMIT"))
                    self.log_message("Trigger per tracking attività installati/aggiornati")
                except Exception as exec_error:
                    error_str = str(exec_error).lower()
                    # Ignore "already exists" errors
                    if 'already exists' in error_str or 'già esiste' in error_str:
                        self.log_message("Trigger per tracking attività già presenti")
                    else:
                        self.log_message(f"Warning eseguendo trigger: {str(exec_error)[:200]}")

        except Exception as e:
            self.log_message(f"Errore installando trigger attività: {e}")

    def update_pottery_table(self):
        """Aggiorna la tabella pottery_table con i nuovi campi decorazione"""
        self.log_message("Controllo tabella pottery_table...")

        try:
            # Verifica se la tabella esiste
            from sqlalchemy import text
            query = text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_name = 'pottery_table'
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()

            if not result:
                self.log_message("Tabella pottery_table non trovata, skip")
                return

            # Aggiungi colonne mancanti per la decorazione
            updated = False
            updated |= self.add_column_if_missing('pottery_table', 'decoration_type', 'TEXT')
            updated |= self.add_column_if_missing('pottery_table', 'decoration_motif', 'TEXT')
            updated |= self.add_column_if_missing('pottery_table', 'decoration_position', 'TEXT')
            updated |= self.add_column_if_missing('pottery_table', 'datazione', 'TEXT')

            # Se datazione è stata aggiunta ma si trova dopo i campi audit, riordina
            self.reorder_pottery_datazione_column()

            if updated:
                self.log_message("Tabella pottery_table aggiornata con nuovi campi (decorazione, datazione)")
            else:
                self.log_message("Tabella pottery_table già aggiornata")

        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella pottery: {e}")

    def update_pottery_thesaurus(self):
        """Installa/aggiorna le voci thesaurus per la tabella Pottery"""
        self.log_message("Controllo voci thesaurus Pottery...")

        try:
            import os
            from sqlalchemy import text

            # Check if new decoration thesaurus entries exist (11.14, 11.15, 11.16)
            check_query = text("""
                SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle
                WHERE nome_tabella = 'Pottery' AND tipologia_sigla IN ('11.14', '11.15', '11.16')
            """)
            result = self.db_manager._execute_sql(check_query)
            count = result.fetchone()[0]

            if count >= 30:  # Expected ~31 entries for decoration fields
                self.log_message(f"Voci thesaurus Pottery decorazione già presenti ({count} voci)")
                return

            # Path to pottery thesaurus SQL file
            thesaurus_file = os.path.join(os.path.dirname(__file__), os.pardir, os.pardir,
                                          'sql', 'pottery_thesaurus.sql')

            if not os.path.exists(thesaurus_file):
                self.log_message(f"File thesaurus pottery non trovato: {thesaurus_file}")
                return

            # Read and execute the thesaurus SQL
            with open(thesaurus_file, 'r', encoding='utf-8') as f:
                thesaurus_sql = f.read()

            # Execute the SQL script - split by semicolons
            statements = thesaurus_sql.split(';')
            inserted_count = 0

            # Use connection context for proper transaction handling
            with self.db_manager.engine.connect() as conn:
                for stmt in statements:
                    stmt = stmt.strip()
                    if stmt and not stmt.startswith('--') and 'INSERT' in stmt.upper():
                        try:
                            conn.execute(text(stmt))
                            inserted_count += 1
                        except Exception as stmt_error:
                            # Skip errors for duplicate entries
                            if 'duplicate' not in str(stmt_error).lower() and 'conflict' not in str(stmt_error).lower():
                                self.log_message(f"Warning inserendo voce thesaurus: {str(stmt_error)[:100]}")

                # Commit all inserts
                conn.execute(text("COMMIT"))

            if inserted_count > 0:
                self.log_message(f"Voci thesaurus Pottery installate ({inserted_count} voci)")

        except Exception as e:
            self.log_message(f"Errore installando voci thesaurus Pottery: {e}")

    def install_grant_sync_functions(self):
        """
        Installa le funzioni e l'event trigger per la sincronizzazione automatica dei GRANT.
        Quando una tabella viene ricreata (DROP + CREATE), i permessi GRANT vengono
        automaticamente ripristinati dalla tabella pyarchinit_permissions.
        """
        try:
            from sqlalchemy import text

            # Verifica se le tabelle necessarie esistono
            check_tables = text("""
                SELECT COUNT(*) FROM information_schema.tables
                WHERE table_name IN ('pyarchinit_permissions', 'pyarchinit_users')
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(check_tables)
            table_count = result.fetchone()[0]

            if table_count < 2:
                # Le tabelle dei permessi non esistono ancora
                return

            # Verifica se l'event trigger esiste già
            check_trigger = text("""
                SELECT 1 FROM pg_event_trigger WHERE evtname = 'trg_sync_grants_on_create'
            """)
            result = self.db_manager._execute_sql(check_trigger)
            trigger_exists = result.fetchone() is not None

            if trigger_exists:
                # Le funzioni sono già installate
                return

            self.log_message("Installazione funzioni sincronizzazione GRANT...")

            # Funzione 1: sync_grants_for_table - sincronizza i GRANT per una singola tabella
            func1_sql = text("""
                CREATE OR REPLACE FUNCTION sync_grants_for_table(p_table_name TEXT)
                RETURNS void AS $func$
                DECLARE
                    perm_record RECORD;
                    grant_perms TEXT;
                    v_username TEXT;
                BEGIN
                    FOR perm_record IN
                        SELECT u.username, p.can_view, p.can_insert, p.can_update, p.can_delete
                        FROM pyarchinit_permissions p
                        JOIN pyarchinit_users u ON u.id = p.user_id
                        WHERE p.table_name = p_table_name
                    LOOP
                        v_username := perm_record.username;

                        IF EXISTS (SELECT 1 FROM pg_user WHERE usename = v_username) THEN
                            grant_perms := '';

                            IF perm_record.can_view THEN
                                grant_perms := 'SELECT';
                            END IF;

                            IF perm_record.can_insert THEN
                                IF grant_perms <> '' THEN grant_perms := grant_perms || ', '; END IF;
                                grant_perms := grant_perms || 'INSERT';
                            END IF;

                            IF perm_record.can_update THEN
                                IF grant_perms <> '' THEN grant_perms := grant_perms || ', '; END IF;
                                grant_perms := grant_perms || 'UPDATE';
                            END IF;

                            IF perm_record.can_delete THEN
                                IF grant_perms <> '' THEN grant_perms := grant_perms || ', '; END IF;
                                grant_perms := grant_perms || 'DELETE';
                            END IF;

                            IF grant_perms <> '' THEN
                                EXECUTE format('GRANT %s ON %I TO %I', grant_perms, p_table_name, v_username);
                            END IF;
                        END IF;
                    END LOOP;
                END;
                $func$ LANGUAGE plpgsql
            """)
            self.db_manager._execute_sql(func1_sql)

            # Funzione 2: sync_all_grants - sincronizza tutti i GRANT
            func2_sql = text("""
                CREATE OR REPLACE FUNCTION sync_all_grants()
                RETURNS void AS $func$
                DECLARE
                    table_rec RECORD;
                BEGIN
                    FOR table_rec IN
                        SELECT DISTINCT table_name FROM pyarchinit_permissions
                    LOOP
                        IF EXISTS (SELECT 1 FROM information_schema.tables
                                   WHERE table_name = table_rec.table_name AND table_schema = 'public') THEN
                            PERFORM sync_grants_for_table(table_rec.table_name);
                        END IF;
                    END LOOP;
                END;
                $func$ LANGUAGE plpgsql
            """)
            self.db_manager._execute_sql(func2_sql)

            # Funzione 3: on_table_created - event trigger function
            func3_sql = text("""
                CREATE OR REPLACE FUNCTION on_table_created()
                RETURNS event_trigger AS $func$
                DECLARE
                    obj record;
                    v_table_name TEXT;
                BEGIN
                    FOR obj IN SELECT * FROM pg_event_trigger_ddl_commands() WHERE command_tag = 'CREATE TABLE'
                    LOOP
                        v_table_name := split_part(obj.object_identity, '.', 2);
                        IF v_table_name IS NULL OR v_table_name = '' THEN
                            v_table_name := obj.object_identity;
                        END IF;

                        IF EXISTS (SELECT 1 FROM pyarchinit_permissions WHERE table_name = v_table_name) THEN
                            PERFORM sync_grants_for_table(v_table_name);
                        END IF;
                    END LOOP;
                END;
                $func$ LANGUAGE plpgsql
            """)
            self.db_manager._execute_sql(func3_sql)

            # Crea l'event trigger
            create_trigger_sql = text("""
                CREATE EVENT TRIGGER trg_sync_grants_on_create
                ON ddl_command_end
                WHEN TAG IN ('CREATE TABLE')
                EXECUTE FUNCTION on_table_created()
            """)
            self.db_manager._execute_sql(create_trigger_sql)

            # Aggiungi commenti
            self.db_manager._execute_sql(text(
                "COMMENT ON FUNCTION sync_grants_for_table(TEXT) IS "
                "'Sincronizza i GRANT PostgreSQL da pyarchinit_permissions per una tabella specifica'"
            ))
            self.db_manager._execute_sql(text(
                "COMMENT ON FUNCTION sync_all_grants() IS "
                "'Sincronizza tutti i GRANT PostgreSQL da pyarchinit_permissions'"
            ))
            self.db_manager._execute_sql(text(
                "COMMENT ON EVENT TRIGGER trg_sync_grants_on_create IS "
                "'Sincronizza automaticamente i GRANT quando una tabella viene creata'"
            ))

            self.log_message("Funzioni sincronizzazione GRANT installate")

        except Exception as e:
            self.log_message(f"Errore installando funzioni sincronizzazione GRANT: {e}")

    def update_inventario_materiali_table(self):
        """Aggiorna la tabella inventario_materiali_table con colonne mancanti"""
        self.log_message("Controllo tabella inventario_materiali_table...")

        try:
            # Verifica se la tabella esiste
            from sqlalchemy import text
            query = text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_name = 'inventario_materiali_table'
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()

            if not result:
                self.log_message("Tabella inventario_materiali_table non trovata, skip")
                return

            # Aggiungi nuove colonne se mancanti
            updated = False

            updated |= self.add_column_if_missing('inventario_materiali_table', 'schedatore', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'date_scheda', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'punto_rinv', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'negativo_photo', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'diapositiva', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'quota_usm', 'NUMERIC(10,3)', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'unita_misura_quota', 'VARCHAR(20)', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'photo_id', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'drawing_id', 'TEXT', 'NULL')
            updated |= self.add_column_if_missing('inventario_materiali_table', 'entity_uuid', 'TEXT', 'NULL')

            # sub_inv: suffisso opzionale (es. "a", "b1", "bis") applicato a
            # numero_inventario e n_reperto. Quando aggiunto, gli indici UNIQUE
            # vanno estesi per includerlo altrimenti non e' possibile avere
            # "1" e "1a" come record distinti.
            sub_inv_added = self.add_column_if_missing(
                'inventario_materiali_table', 'sub_inv', 'VARCHAR(8)', 'NULL')
            updated |= sub_inv_added
            if sub_inv_added:
                self._rebuild_invmat_unique_constraints()

            if updated:
                self.log_message(f"Tabella inventario_materiali_table aggiornata")
                self.updates_made.append("inventario_materiali_table: colonne mancanti aggiunte")
            else:
                self.log_message("Tabella inventario_materiali_table già aggiornata")

        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella inventario_materiali: {e}")

    def _rebuild_invmat_unique_constraints(self):
        """Ricrea UNIQUE ID_invmat_unico e indice idx_n_reperto per includere sub_inv.

        Serve per permettere record con stesso (sito, numero_inventario) ma
        sub_inv differente (es. "1" e "1a"). PostgreSQL ignora righe con
        NULL nei vincoli UNIQUE multi-colonna di default, quindi per i record
        senza sub_inv i vecchi vincoli rimangono effettivi.
        """
        from sqlalchemy import text
        try:
            self.db_manager._execute_sql(text(
                'ALTER TABLE public.inventario_materiali_table '
                'DROP CONSTRAINT IF EXISTS "ID_invmat_unico"'))
            self.db_manager._execute_sql(text(
                'ALTER TABLE public.inventario_materiali_table '
                'ADD CONSTRAINT "ID_invmat_unico" '
                'UNIQUE (sito, numero_inventario, sub_inv)'))
            self.db_manager._execute_sql(text(
                'DROP INDEX IF EXISTS idx_n_reperto'))
            self.db_manager._execute_sql(text(
                'CREATE UNIQUE INDEX idx_n_reperto '
                'ON inventario_materiali_table(sito, n_reperto, sub_inv)'))
            self.log_message("Ricostruiti vincoli UNIQUE con sub_inv")
        except Exception as e:
            self.log_message(f"Avviso: impossibile ricostruire UNIQUE invmat: {e}")

    def update_struttura_table(self):
        """Aggiorna la tabella struttura_table con i nuovi campi Architettura Rupestre (AR)"""
        self.log_message("Controllo tabella struttura_table...")

        try:
            # Verifica se la tabella esiste
            from sqlalchemy import text
            query = text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_name = 'struttura_table'
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()

            if not result:
                self.log_message("Tabella struttura_table non trovata, skip")
                return

            # Aggiungi nuove colonne Architettura Rupestre (AR) se mancanti
            updated = False

            # Campi generali
            updated |= self.add_column_if_missing('struttura_table', 'data_compilazione', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'nome_compilatore', 'TEXT')

            # Stato conservazione (JSON: [[stato, grado, fattori_agenti], ...])
            updated |= self.add_column_if_missing('struttura_table', 'stato_conservazione', 'TEXT')

            # Dati generali architettura
            updated |= self.add_column_if_missing('struttura_table', 'quota', 'REAL')
            updated |= self.add_column_if_missing('struttura_table', 'relazione_topografica', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'prospetto_ingresso', 'TEXT')  # JSON
            updated |= self.add_column_if_missing('struttura_table', 'orientamento_ingresso', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'articolazione', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'n_ambienti', 'INTEGER')
            updated |= self.add_column_if_missing('struttura_table', 'orientamento_ambienti', 'TEXT')  # JSON
            updated |= self.add_column_if_missing('struttura_table', 'sviluppo_planimetrico', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'elementi_costitutivi', 'TEXT')  # JSON
            updated |= self.add_column_if_missing('struttura_table', 'motivo_decorativo', 'TEXT')

            # Dati archeologici
            updated |= self.add_column_if_missing('struttura_table', 'potenzialita_archeologica', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'manufatti', 'TEXT')  # JSON
            updated |= self.add_column_if_missing('struttura_table', 'elementi_datanti', 'TEXT')
            updated |= self.add_column_if_missing('struttura_table', 'fasi_funzionali', 'TEXT')  # JSON

            if updated:
                self.log_message("Tabella struttura_table aggiornata con nuovi campi Architettura Rupestre")
                self.updates_made.append("struttura_table: campi AR aggiunti")
            else:
                self.log_message("Tabella struttura_table già aggiornata")

        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella struttura: {e}")

    def update_ut_table(self):
        """Aggiorna la tabella ut_table con i nuovi campi analisi (v4.9.67+)"""
        self.log_message("Controllo tabella ut_table per campi analisi...")

        try:
            from sqlalchemy import text

            # Verifica se la tabella esiste
            query = text("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_name = 'ut_table'
                AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query).fetchone()

            if not result:
                self.log_message("Tabella ut_table non trovata, skip")
                return

            # Aggiungi nuove colonne analisi se mancanti
            updated = False

            # Analysis fields (v4.9.67+)
            updated |= self.add_column_if_missing('ut_table', 'potential_score', 'NUMERIC(5,2)')
            updated |= self.add_column_if_missing('ut_table', 'risk_score', 'NUMERIC(5,2)')
            updated |= self.add_column_if_missing('ut_table', 'potential_factors', 'TEXT')
            updated |= self.add_column_if_missing('ut_table', 'risk_factors', 'TEXT')
            updated |= self.add_column_if_missing('ut_table', 'analysis_date', 'VARCHAR(100)')
            updated |= self.add_column_if_missing('ut_table', 'analysis_method', 'VARCHAR(100)')

            if updated:
                self.log_message("Tabella ut_table aggiornata con nuovi campi analisi")
                self.updates_made.append("ut_table: campi analisi aggiunti")
            else:
                self.log_message("Tabella ut_table già aggiornata con campi analisi")

        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della tabella ut_table: {e}")

    def update_strutture_view(self):
        """Aggiorna/ricrea la view pyarchinit_strutture_view con i nuovi campi AR"""
        self.log_message("Controllo view pyarchinit_strutture_view...")

        try:
            from sqlalchemy import text

            # Verifica se la view esiste e se ha i nuovi campi AR
            check_query = text("""
                SELECT column_name
                FROM information_schema.columns
                WHERE table_name = 'pyarchinit_strutture_view'
                AND column_name = 'data_compilazione'
            """)
            result = self.db_manager._execute_sql(check_query).fetchone()

            if result:
                self.log_message("View pyarchinit_strutture_view già aggiornata con campi AR")
                return

            # Verifica se le tabelle necessarie esistono
            check_tables = text("""
                SELECT COUNT(*) FROM information_schema.tables
                WHERE table_name IN ('pyarchinit_strutture_ipotesi', 'struttura_table')
                AND table_schema = 'public'
            """)
            table_count = self.db_manager._execute_sql(check_tables).scalar()

            if table_count < 2:
                self.log_message("Tabelle necessarie per la view non trovate, skip")
                return

            # Ricrea la view con i nuovi campi AR
            create_view_sql = text("""
                CREATE OR REPLACE VIEW public.pyarchinit_strutture_view AS
                SELECT a.gid,
                    a.sito,
                    a.id_strutt,
                    a.per_iniz,
                    a.per_fin,
                    a.dataz_ext,
                    a.fase_iniz,
                    a.fase_fin,
                    a.descrizione,
                    a.the_geom,
                    a.sigla_strut,
                    a.nr_strut,
                    b.id_struttura,
                    b.sito AS sito_1,
                    b.sigla_struttura,
                    b.numero_struttura,
                    b.categoria_struttura,
                    b.tipologia_struttura,
                    b.definizione_struttura,
                    b.descrizione AS descrizione_1,
                    b.interpretazione,
                    b.periodo_iniziale,
                    b.fase_iniziale,
                    b.periodo_finale,
                    b.fase_finale,
                    b.datazione_estesa,
                    b.materiali_impiegati,
                    b.elementi_strutturali,
                    b.rapporti_struttura,
                    b.misure_struttura,
                    b.data_compilazione,
                    b.nome_compilatore,
                    b.stato_conservazione,
                    b.quota,
                    b.relazione_topografica,
                    b.prospetto_ingresso,
                    b.orientamento_ingresso,
                    b.articolazione,
                    b.n_ambienti,
                    b.orientamento_ambienti,
                    b.sviluppo_planimetrico,
                    b.elementi_costitutivi,
                    b.motivo_decorativo,
                    b.potenzialita_archeologica,
                    b.manufatti,
                    b.elementi_datanti,
                    b.fasi_funzionali
                FROM pyarchinit_strutture_ipotesi a
                JOIN struttura_table b ON a.sito::text = b.sito
                    AND a.sigla_strut::text = b.sigla_struttura
                    AND a.nr_strut = b.numero_struttura
            """)

            with self.db_manager.engine.connect() as conn:
                conn.execute(create_view_sql)
                conn.execute(text("COMMIT"))

            self.log_message("View pyarchinit_strutture_view aggiornata con campi AR")
            self.updates_made.append("pyarchinit_strutture_view: aggiornata con campi AR")

        except Exception as e:
            self.log_message(f"Errore durante l'aggiornamento della view strutture: {e}")

    def table_exists(self, table_name):
        """Verifica se una tabella esiste nel database"""
        try:
            from sqlalchemy import text
            query = text(f"""
                SELECT 1 FROM information_schema.tables
                WHERE table_name = '{table_name}' AND table_schema = 'public'
            """)
            result = self.db_manager._execute_sql(query)
            return result.fetchone() is not None
        except Exception as e:
            self.log_message(f"Errore verificando esistenza tabella {table_name}: {e}")
            return False

    def update_fauna_table(self):
        """Crea fauna_table se non esiste (v4.9.21+); collega le schede alla US."""
        if self.table_exists('fauna_table'):
            # UUID della US (5.27.6): id_us vale solo in questo database
            self.add_column_if_missing('fauna_table', 'us_uuid', 'TEXT')
            self.backfill_fauna_us_link()
            return

        self.log_message("Creazione tabella fauna_table...")

        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS fauna_table (
                    id_fauna BIGSERIAL PRIMARY KEY,
                    id_us BIGINT,
                    sito TEXT,
                    area TEXT,
                    saggio TEXT,
                    us TEXT,
                    datazione_us TEXT,
                    responsabile_scheda TEXT,
                    data_compilazione DATE,
                    documentazione_fotografica TEXT,
                    metodologia_recupero TEXT,
                    contesto TEXT,
                    descrizione_contesto TEXT,
                    resti_connessione_anatomica TEXT,
                    tipologia_accumulo TEXT,
                    deposizione TEXT,
                    numero_stimato_resti TEXT,
                    numero_minimo_individui INTEGER,
                    specie TEXT,
                    parti_scheletriche TEXT,
                    specie_psi TEXT,
                    misure_ossa TEXT,
                    stato_frammentazione TEXT,
                    tracce_combustione TEXT,
                    combustione_altri_materiali_us BOOLEAN,
                    tipo_combustione TEXT,
                    segni_tafonomici_evidenti TEXT,
                    caratterizzazione_segni_tafonomici TEXT,
                    stato_conservazione TEXT,
                    alterazioni_morfologiche TEXT,
                    note_terreno_giacitura TEXT,
                    campionature_effettuate TEXT,
                    affidabilita_stratigrafica TEXT,
                    classi_reperti_associazione TEXT,
                    osservazioni TEXT,
                    interpretazione TEXT,
                    us_uuid TEXT,
                    UNIQUE (sito, area, us, id_fauna)
                )
            """)

            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))

            self.log_message("Tabella fauna_table creata con successo")
            self.updates_made.append("CREATE TABLE fauna_table")

        except Exception as e:
            self.log_message(f"Errore creando fauna_table: {e}")

    def backfill_fauna_us_link(self):
        """Collega le schede fauna vecchie alla loro US (id_us e us_uuid).

        Stesso SQL di SQLite (``fauna_us_link_statements``): solo valori vuoti
        e solo dove sito + area + us indicano una sola US, quindi ripetibile.
        """
        try:
            if not self.table_exists('us_table'):
                return
            from sqlalchemy import text
            from .sqlite_db_updater import fauna_has_cascade_fk, fauna_us_link_statements
            with_uuid = (self.column_exists('us_table', 'entity_uuid')
                         and self.column_exists('fauna_table', 'us_uuid'))
            changed = 0
            with self.db_manager.engine.begin() as conn:
                cascade = fauna_has_cascade_fk(conn)
                if cascade:
                    self.log_message("fauna_table ha una chiave esterna id_us ON DELETE CASCADE: "
                                     "id_us non si compila, solo us_uuid")
                for sql in fauna_us_link_statements(with_uuid, with_id_us=not cascade):
                    changed += max(conn.execute(text(sql)).rowcount or 0, 0)
            if changed:
                self.log_message(f"fauna_table collegata alla US: {changed} valori")
        except Exception as e:
            self.log_message(f"Errore collegando fauna_table alla US: {e}")

    def update_fauna_thesaurus(self):
        """Installa/aggiorna le voci thesaurus per la tabella fauna_table (v4.9.21+)"""
        try:
            from sqlalchemy import text

            # Check if fauna thesaurus entries exist
            check_query = text("""
                SELECT COUNT(*) FROM pyarchinit_thesaurus_sigle
                WHERE nome_tabella = 'fauna_table'
            """)
            result = self.db_manager._execute_sql(check_query)
            fauna_count = result.fetchone()[0]

            if fauna_count >= 50:  # Expected ~65 entries for fauna fields
                return

            self.log_message("Aggiunta voci thesaurus per fauna_table...")

            # Fauna thesaurus entries
            fauna_entries = [
                # 13.1 - Contesto
                ('fauna_table', 'DOMESTICO', 'Contesto domestico', 'Contesto residenziale/abitativo', '13.1', 'IT'),
                ('fauna_table', 'RITUALE', 'Contesto rituale', 'Contesto cerimoniale/rituale', '13.1', 'IT'),
                ('fauna_table', 'FUNERARIO', 'Contesto funerario', 'Contesto sepolcrale/funerario', '13.1', 'IT'),
                ('fauna_table', 'PRODUTTIVO', 'Contesto produttivo', 'Contesto artigianale/industriale', '13.1', 'IT'),
                ('fauna_table', 'RIFIUTI', 'Deposito rifiuti', 'Scarico/deposito di rifiuti', '13.1', 'IT'),
                # 13.2 - Metodologia Recupero
                ('fauna_table', 'MANUALE', 'Raccolta manuale', 'Recupero manuale durante lo scavo', '13.2', 'IT'),
                ('fauna_table', 'SETACCIO', 'Setacciatura', 'Recupero mediante setacciatura', '13.2', 'IT'),
                ('fauna_table', 'FLOTTAZIONE', 'Flottazione', 'Recupero mediante flottazione', '13.2', 'IT'),
                # 13.3 - Tipologia Accumulo
                ('fauna_table', 'NATURALE', 'Accumulo naturale', 'Accumulo per cause naturali', '13.3', 'IT'),
                ('fauna_table', 'ANTROPICO', 'Accumulo antropico', 'Accumulo per attività umana', '13.3', 'IT'),
                ('fauna_table', 'MISTO', 'Accumulo misto', 'Accumulo di origine mista', '13.3', 'IT'),
                # 13.4 - Deposizione
                ('fauna_table', 'PRIMARIA', 'Deposizione primaria', 'Deposizione in situ', '13.4', 'IT'),
                ('fauna_table', 'SECONDARIA', 'Deposizione secondaria', 'Deposizione dopo spostamento', '13.4', 'IT'),
                ('fauna_table', 'RIMANEGGIATA', 'Deposizione rimaneggiata', 'Deposizione disturbata', '13.4', 'IT'),
                # 13.5 - Stato Frammentazione
                ('fauna_table', 'INTEGRO', 'Integro', 'Osso completo', '13.5', 'IT'),
                ('fauna_table', 'FRAMMENTATO', 'Frammentato', 'Osso frammentato', '13.5', 'IT'),
                ('fauna_table', 'PARZIALE', 'Parziale', 'Osso parzialmente conservato', '13.5', 'IT'),
                # 13.6 - Stato Conservazione
                ('fauna_table', 'BUONO', 'Buono', 'Buono stato di conservazione', '13.6', 'IT'),
                ('fauna_table', 'MEDIOCRE', 'Mediocre', 'Stato di conservazione mediocre', '13.6', 'IT'),
                ('fauna_table', 'CATTIVO', 'Cattivo', 'Cattivo stato di conservazione', '13.6', 'IT'),
                # 13.7 - Affidabilità Stratigrafica
                ('fauna_table', 'ALTA', 'Alta affidabilità', 'Alta affidabilità stratigrafica', '13.7', 'IT'),
                ('fauna_table', 'MEDIA', 'Media affidabilità', 'Media affidabilità stratigrafica', '13.7', 'IT'),
                ('fauna_table', 'BASSA', 'Bassa affidabilità', 'Bassa affidabilità stratigrafica', '13.7', 'IT'),
                # 13.8 - Tracce Combustione
                ('fauna_table', 'ASSENTI', 'Assenti', 'Nessuna traccia di combustione', '13.8', 'IT'),
                ('fauna_table', 'PRESENTI', 'Presenti', 'Tracce di combustione presenti', '13.8', 'IT'),
                ('fauna_table', 'DIFFUSE', 'Diffuse', 'Tracce di combustione diffuse', '13.8', 'IT'),
                # 13.9 - Tipo Combustione
                ('fauna_table', 'CARBONIZZAZIONE', 'Carbonizzazione', 'Combustione con carbonizzazione', '13.9', 'IT'),
                ('fauna_table', 'CALCINAZIONE', 'Calcinazione', 'Combustione con calcinazione', '13.9', 'IT'),
                ('fauna_table', 'PARZIALE', 'Parziale', 'Combustione parziale', '13.9', 'IT'),
                # 13.10 - Connessione Anatomica
                ('fauna_table', 'SI', 'In connessione', 'Ossa in connessione anatomica', '13.10', 'IT'),
                ('fauna_table', 'NO', 'Non in connessione', 'Ossa disarticolate', '13.10', 'IT'),
                ('fauna_table', 'PARZIALE', 'Parziale', 'Connessione anatomica parziale', '13.10', 'IT'),
                # 13.11 - Specie
                ('fauna_table', 'BOS_TAURUS', 'Bos taurus', 'Bovino domestico', '13.11', 'IT'),
                ('fauna_table', 'OVIS_ARIES', 'Ovis aries', 'Pecora domestica', '13.11', 'IT'),
                ('fauna_table', 'CAPRA_HIRCUS', 'Capra hircus', 'Capra domestica', '13.11', 'IT'),
                ('fauna_table', 'SUS_DOMESTICUS', 'Sus domesticus', 'Maiale domestico', '13.11', 'IT'),
                ('fauna_table', 'OVIS_CAPRA', 'Ovis/Capra', 'Ovicaprino indeterminato', '13.11', 'IT'),
                ('fauna_table', 'CERVUS_ELAPHUS', 'Cervus elaphus', 'Cervo', '13.11', 'IT'),
                ('fauna_table', 'EQUUS_CABALLUS', 'Equus caballus', 'Cavallo', '13.11', 'IT'),
                ('fauna_table', 'CANIS_FAMILIARIS', 'Canis familiaris', 'Cane domestico', '13.11', 'IT'),
                ('fauna_table', 'INDET', 'Indeterminato', 'Specie indeterminata', '13.11', 'IT'),
                # 13.12 - Parti Scheletriche (PSI)
                ('fauna_table', 'CRANIO', 'Cranio', 'Cranio/elementi craniali', '13.12', 'IT'),
                ('fauna_table', 'MANDIBOLA', 'Mandibola', 'Mandibola/mascella', '13.12', 'IT'),
                ('fauna_table', 'VERTEBRE', 'Vertebre', 'Elementi vertebrali', '13.12', 'IT'),
                ('fauna_table', 'COSTE', 'Coste', 'Costole', '13.12', 'IT'),
                ('fauna_table', 'SCAPOLA', 'Scapola', 'Scapola', '13.12', 'IT'),
                ('fauna_table', 'OMERO', 'Omero', 'Omero', '13.12', 'IT'),
                ('fauna_table', 'RADIO', 'Radio', 'Radio', '13.12', 'IT'),
                ('fauna_table', 'ULNA', 'Ulna', 'Ulna', '13.12', 'IT'),
                ('fauna_table', 'PELVI', 'Pelvi', 'Bacino', '13.12', 'IT'),
                ('fauna_table', 'FEMORE', 'Femore', 'Femore', '13.12', 'IT'),
                ('fauna_table', 'TIBIA', 'Tibia', 'Tibia', '13.12', 'IT'),
                ('fauna_table', 'METAPODIO', 'Metapodio', 'Metacarpo/Metatarso', '13.12', 'IT'),
                ('fauna_table', 'FALANGI', 'Falangi', 'Falangi', '13.12', 'IT'),
                # 13.13 - Elemento Anatomico
                ('fauna_table', 'HUM', 'Humerus', 'Omero', '13.13', 'IT'),
                ('fauna_table', 'RAD', 'Radius', 'Radio', '13.13', 'IT'),
                ('fauna_table', 'FEM', 'Femur', 'Femore', '13.13', 'IT'),
                ('fauna_table', 'TIB', 'Tibia', 'Tibia', '13.13', 'IT'),
                ('fauna_table', 'MTC', 'Metacarpus', 'Metacarpo', '13.13', 'IT'),
                ('fauna_table', 'MTT', 'Metatarsus', 'Metatarso', '13.13', 'IT'),
                ('fauna_table', 'AST', 'Astragalus', 'Astragalo', '13.13', 'IT'),
                ('fauna_table', 'CAL', 'Calcaneus', 'Calcagno', '13.13', 'IT'),
                ('fauna_table', 'PHI', 'Phalanx I', 'Prima falange', '13.13', 'IT'),
                ('fauna_table', 'PHII', 'Phalanx II', 'Seconda falange', '13.13', 'IT'),
                ('fauna_table', 'PHIII', 'Phalanx III', 'Terza falange', '13.13', 'IT'),
            ]

            inserted_count = 0
            with self.db_manager.engine.connect() as conn:
                for entry in fauna_entries:
                    try:
                        insert_sql = text("""
                            INSERT INTO pyarchinit_thesaurus_sigle
                            (nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
                            VALUES (:nome_tabella, :sigla, :sigla_estesa, :descrizione, :tipologia_sigla, :lingua)
                            ON CONFLICT DO NOTHING
                        """)
                        conn.execute(insert_sql, {
                            'nome_tabella': entry[0],
                            'sigla': entry[1],
                            'sigla_estesa': entry[2],
                            'descrizione': entry[3],
                            'tipologia_sigla': entry[4],
                            'lingua': entry[5]
                        })
                        inserted_count += 1
                    except Exception as e:
                        pass  # Ignore duplicates

                conn.execute(text("COMMIT"))

            if inserted_count > 0:
                self.log_message(f"Voci thesaurus fauna_table inserite ({inserted_count} voci)")
                self.updates_made.append(f"fauna_table thesaurus ({inserted_count} voci)")

        except Exception as e:
            self.log_message(f"Errore aggiungendo voci thesaurus fauna: {e}")

    def _seed_thesaurus(self, entries):
        """Aggiunge a pyarchinit_thesaurus_sigle solo le voci predefinite che
        mancano; ritorna quante ne ha scritte.

        Un solo INSERT ... SELECT, ripetibile: una voce si salta se nella
        stessa lingua, tabella e codice c'è già la stessa sigla O la stessa
        sigla estesa, i due vincoli unici della tabella. Così un DB vecchio
        riceve le lingue nuove senza doppioni né errori, e una voce
        ritoccata a mano non si duplica né si sovrascrive. Gli id sono
        MAX + n come li scrive la scheda Thesaurus (il contatore può essere
        indietro), poi il contatore si rimette in pari."""
        from sqlalchemy import text

        rows, params = [], {}
        for i, entry in enumerate(entries):
            keys = [f'{c}{i}' for c in ('t', 's', 'e', 'd', 'c', 'l')]
            rows.append('(' + ', '.join(f'CAST(:{k} AS TEXT)' for k in keys) + ')')
            params.update(zip(keys, entry))
        if not rows:
            return 0

        insert_sql = text(f"""
            INSERT INTO pyarchinit_thesaurus_sigle
                (id_thesaurus_sigle, nome_tabella, sigla, sigla_estesa,
                 descrizione, tipologia_sigla, lingua)
            SELECT (SELECT COALESCE(MAX(id_thesaurus_sigle), 0)
                      FROM pyarchinit_thesaurus_sigle) + ROW_NUMBER() OVER (),
                   v.nome_tabella, v.sigla, v.sigla_estesa,
                   v.descrizione, v.tipologia_sigla, v.lingua
            FROM (VALUES {', '.join(rows)})
                AS v(nome_tabella, sigla, sigla_estesa, descrizione, tipologia_sigla, lingua)
            WHERE NOT EXISTS (
                SELECT 1 FROM pyarchinit_thesaurus_sigle t
                WHERE t.lingua = v.lingua
                  AND t.nome_tabella = v.nome_tabella
                  AND t.tipologia_sigla = v.tipologia_sigla
                  AND (t.sigla = v.sigla OR t.sigla_estesa = v.sigla_estesa))
        """)

        with self.db_manager.engine.begin() as conn:
            inserted_count = conn.execute(insert_sql, params).rowcount or 0
            if inserted_count > 0:
                try:
                    from ..utility.db_sequences import sync_sequence
                    sync_sequence(conn, 'pyarchinit_thesaurus_sigle', 'id_thesaurus_sigle')
                except Exception as seq_error:
                    self.log_message(f"Contatore thesaurus non rimesso in pari: {seq_error}")
        return inserted_count

    def update_ut_thesaurus(self):
        """Voci del thesaurus della scheda UT (12.1-12.7), 11 lingue.

        Stessa fonte di SQLite (``ut_thesaurus``). Niente più uscita quando
        c'erano già 100 voci: i DB vecchi non avrebbero mai ricevuto le
        lingue nuove; ``_seed_thesaurus`` scrive solo quelle che mancano."""
        try:
            from .ut_thesaurus import UT_THESAURUS

            inserted_count = self._seed_thesaurus(UT_THESAURUS)
            if inserted_count > 0:
                self.log_message(f"Voci thesaurus ut_table inserite ({inserted_count} voci)")
                self.updates_made.append(f"ut_table thesaurus ({inserted_count} voci)")

        except Exception as e:
            self.log_message(f"Errore aggiungendo voci thesaurus UT: {e}")

    def update_forms_thesaurus(self):
        """Il vocabolario delle schede nelle 11 lingue (5.30.0), con la regola
        di SQLite: una lista entra in una lingua solo se quella lingua non ne
        ha nessuna voce (``forms_thesaurus.missing_entries``)."""
        try:
            from sqlalchemy import text
            from .forms_thesaurus import PRESENT_SQL, missing_entries, present_lists
            with self.db_manager.engine.connect() as conn:
                rows = conn.execute(text(PRESENT_SQL)).fetchall()
            missing = missing_entries(present_lists(rows))
            if not missing:
                return
            inserted = self._seed_thesaurus(missing)
            if inserted:
                self.log_message(f"Voci thesaurus delle schede inserite ({inserted} voci)")
                self.updates_made.append(f"thesaurus schede ({inserted} voci)")
        except Exception as e:
            self.log_message(f"Errore aggiungendo il thesaurus delle schede: {e}")

    def update_site_management_thesaurus(self):
        """Voci del thesaurus della gestione cantiere (14.1-14.7), 11 lingue.

        Stessa fonte di SQLite (``site_management_thesaurus``). Prima qui
        c'era una copia ridotta (14.4-14.7 solo IT/en_US) e ogni INSERT
        passava i parametri a ``_execute_sql`` come dict posizionale: un
        TypeError taciuto, su PostgreSQL non entrava nessuna voce."""
        try:
            from .site_management_thesaurus import SITE_MANAGEMENT_THESAURUS

            inserted_count = self._seed_thesaurus(SITE_MANAGEMENT_THESAURUS)
            if inserted_count > 0:
                self.log_message(f"Aggiunte {inserted_count} voci thesaurus gestione cantiere (14.x) per PostgreSQL")
                self.updates_made.append(f"cantiere thesaurus ({inserted_count} voci)")

        except Exception as e:
            self.log_message(f"Errore aggiungendo voci thesaurus cantiere: {e}")

    def fix_thesaurus_nome_tabella(self):
        """Fix thesaurus entries that have display names instead of actual table names.

        This migration fixes a bug where the Thesaurus form was saving entries with
        display names (e.g., 'Fauna') instead of actual table names (e.g., 'fauna_table').
        Forms query using actual table names, so entries with display names were not found.
        """
        try:
            from sqlalchemy import text

            # Mapping from display names to actual table names
            display_to_table = {
                'Fauna': 'fauna_table',
                'US': 'us_table',
                'USM': 'us_table_usm',
                'Sito': 'site_table',
                'Periodizzazione': 'periodizzazione_table',
                'Inventario Materiali': 'inventario_materiali_table',
                'Inventario Lapidei': 'inventario_lapidei_table',
                'Struttura': 'struttura_table',
                'Tomba': 'tomba_table',
                'Campioni': 'campioni_table',
                'UT': 'ut_table',
                'Tafonomia': 'tafonomia_table',
                'Individui': 'individui_table',
                'Pottery': 'pottery_table',
                'Archeozoologia': 'archeozoo_table',
            }

            total_fixed = 0
            with self.db_manager.engine.connect() as conn:
                for display_name, table_name in display_to_table.items():
                    try:
                        update_sql = text("""
                            UPDATE pyarchinit_thesaurus_sigle
                            SET nome_tabella = :table_name
                            WHERE nome_tabella = :display_name
                        """)
                        result = conn.execute(update_sql, {
                            'table_name': table_name,
                            'display_name': display_name
                        })
                        rows_updated = result.rowcount
                        if rows_updated > 0:
                            total_fixed += rows_updated
                            self.log_message(f"Fixed {rows_updated} thesaurus entries: '{display_name}' -> '{table_name}'")
                    except Exception as e:
                        self.log_message(f"Error fixing '{display_name}': {e}")

                conn.execute(text("COMMIT"))

            if total_fixed > 0:
                self.log_message(f"Thesaurus nome_tabella fix: {total_fixed} entries corrected")
                self.updates_made.append(f"thesaurus nome_tabella fix ({total_fixed} voci)")

        except Exception as e:
            self.log_message(f"Error fixing thesaurus nome_tabella: {e}")

    def create_performance_indexes(self):
        """Crea indici di performance per query frequenti"""
        self.log_message("Controllo indici di performance...")

        try:
            from sqlalchemy import text

            # Lista degli indici da creare con formato: (nome_indice, tabella, colonne)
            indexes = [
                # Indici principali per ricerche per sito
                ('idx_us_table_sito', 'us_table', 'sito'),
                ('idx_inventario_sito', 'inventario_materiali_table', 'sito'),
                ('idx_site_table_sito', 'site_table', 'sito'),
                ('idx_thesaurus_tipologia', 'pyarchinit_thesaurus_sigle', 'tipologia_sigla'),
                ('idx_quote_sito', 'pyarchinit_quote', 'sito_q, area_q, us_q'),
                ('idx_reperti_siti', 'pyarchinit_reperti', 'siti'),

                # Indici aggiuntivi per query comuni
                ('idx_us_table_area', 'us_table', 'area'),
                ('idx_us_table_sito_area', 'us_table', 'sito, area'),
                ('idx_inventario_area', 'inventario_materiali_table', 'area'),
                ('idx_tomba_sito', 'tomba_table', 'sito'),
                ('idx_periodizzazione_sito', 'periodizzazione_table', 'sito'),
                ('idx_struttura_sito', 'struttura_table', 'sito'),
                ('idx_documentazione_sito', 'documentazione_table', 'sito'),
                ('idx_campioni_sito', 'campioni_table', 'sito'),
            ]

            indexes_created = 0

            with self.db_manager.engine.connect() as conn:
                for idx_name, table_name, columns in indexes:
                    try:
                        # Verifica se la tabella esiste
                        check_table = text("""
                            SELECT 1 FROM information_schema.tables
                            WHERE table_name = :table_name AND table_schema = 'public'
                        """)
                        result = conn.execute(check_table, {'table_name': table_name})
                        if not result.fetchone():
                            continue  # Tabella non esiste, skip

                        # Verifica se l'indice esiste già
                        check_idx = text("""
                            SELECT 1 FROM pg_indexes
                            WHERE indexname = :idx_name AND schemaname = 'public'
                        """)
                        result = conn.execute(check_idx, {'idx_name': idx_name})
                        if result.fetchone():
                            continue  # Indice già esiste, skip

                        # Crea l'indice
                        create_sql = f"CREATE INDEX {idx_name} ON {table_name}({columns})"
                        conn.execute(text(create_sql))
                        indexes_created += 1

                    except Exception as idx_error:
                        # Ignora errori per singoli indici (es. colonna non esiste)
                        pass

                if indexes_created > 0:
                    conn.execute(text("COMMIT"))
                    self.log_message(f"Creati {indexes_created} indici di performance")

                    # Esegui ANALYZE sulle tabelle principali
                    analyze_tables = ['us_table', 'inventario_materiali_table', 'site_table',
                                     'pyarchinit_thesaurus_sigle', 'tomba_table', 'periodizzazione_table']
                    for table in analyze_tables:
                        try:
                            conn.execute(text(f"ANALYZE {table}"))
                        except:
                            pass
                    conn.execute(text("COMMIT"))

        except Exception as e:
            self.log_message(f"Errore creando indici di performance: {e}")


    def update_personale_table(self):
        """Crea personale_table se non esiste"""
        if self.table_exists('personale_table'):
            return
        self.log_message("Creazione tabella personale_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS personale_table (
                    id_personale BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    nome TEXT,
                    cognome TEXT,
                    ruolo TEXT,
                    qualifica TEXT,
                    codice_fiscale TEXT,
                    email TEXT,
                    telefono TEXT,
                    data_nascita TEXT,
                    indirizzo TEXT,
                    tipo_contratto TEXT,
                    data_inizio_contratto TEXT,
                    data_fine_contratto TEXT,
                    tariffa_oraria DOUBLE PRECISION,
                    tariffa_giornaliera DOUBLE PRECISION,
                    iban TEXT,
                    note TEXT,
                    attivo INTEGER DEFAULT 1,
                    entity_uuid TEXT,
                    UNIQUE(sito, codice_fiscale)
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella personale_table creata con successo")
            self.updates_made.append("CREATE TABLE personale_table")
        except Exception as e:
            self.log_message(f"Errore creando personale_table: {e}")

    def update_presenze_table(self):
        """Crea presenze_table se non esiste"""
        if self.table_exists('presenze_table'):
            return
        self.log_message("Creazione tabella presenze_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS presenze_table (
                    id_presenza BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    id_personale INTEGER DEFAULT 0,
                    data TEXT,
                    ora_ingresso TEXT,
                    ora_uscita TEXT,
                    ore_ordinarie DOUBLE PRECISION,
                    ore_straordinario DOUBLE PRECISION,
                    tipo_giornata TEXT,
                    turno TEXT,
                    area_lavoro TEXT,
                    note TEXT,
                    costo_giornata DOUBLE PRECISION,
                    entity_uuid TEXT,
                    UNIQUE(sito, id_personale, data, turno)
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella presenze_table creata con successo")
            self.updates_made.append("CREATE TABLE presenze_table")
        except Exception as e:
            self.log_message(f"Errore creando presenze_table: {e}")

    def update_attrezzature_table(self):
        """Crea attrezzature_table se non esiste"""
        if self.table_exists('attrezzature_table'):
            return
        self.log_message("Creazione tabella attrezzature_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS attrezzature_table (
                    id_attrezzatura BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    codice_inventario TEXT,
                    nome TEXT,
                    categoria TEXT,
                    marca TEXT,
                    modello TEXT,
                    numero_serie TEXT,
                    proprieta TEXT,
                    data_acquisto TEXT,
                    costo_acquisto DOUBLE PRECISION,
                    costo_noleggio_giorno DOUBLE PRECISION,
                    stato TEXT,
                    assegnato_a INTEGER DEFAULT 0,
                    data_ultima_manutenzione TEXT,
                    data_prossima_manutenzione TEXT,
                    note TEXT,
                    entity_uuid TEXT,
                    UNIQUE(sito, codice_inventario)
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella attrezzature_table creata con successo")
            self.updates_made.append("CREATE TABLE attrezzature_table")
        except Exception as e:
            self.log_message(f"Errore creando attrezzature_table: {e}")

    def update_budget_table(self):
        """Crea budget_table se non esiste"""
        if self.table_exists('budget_table'):
            return
        self.log_message("Creazione tabella budget_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS budget_table (
                    id_budget BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    anno INTEGER DEFAULT 0,
                    categoria TEXT,
                    descrizione TEXT,
                    importo_previsto DOUBLE PRECISION,
                    importo_effettivo DOUBLE PRECISION,
                    data_registrazione TEXT,
                    data_spesa TEXT,
                    fornitore TEXT,
                    numero_fattura TEXT,
                    note TEXT,
                    entity_uuid TEXT
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella budget_table creata con successo")
            self.updates_made.append("CREATE TABLE budget_table")
        except Exception as e:
            self.log_message(f"Errore creando budget_table: {e}")

    def update_computo_metrico_table(self):
        """Crea computo_metrico_table se non esiste"""
        if self.table_exists('computo_metrico_table'):
            return
        self.log_message("Creazione tabella computo_metrico_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS computo_metrico_table (
                    id_computo BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    nome_calcolo TEXT,
                    tipo_calcolo TEXT,
                    dem_pre TEXT,
                    dem_post TEXT,
                    layer_poligono TEXT,
                    area_mq DOUBLE PRECISION,
                    volume_mc DOUBLE PRECISION,
                    quota_min DOUBLE PRECISION,
                    quota_max DOUBLE PRECISION,
                    data_calcolo TEXT,
                    fase_scavo TEXT,
                    note TEXT,
                    entity_uuid TEXT
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella computo_metrico_table creata con successo")
            self.updates_made.append("CREATE TABLE computo_metrico_table")
        except Exception as e:
            self.log_message(f"Errore creando computo_metrico_table: {e}")


    def update_inventario_lapidei_table(self):
        """Crea inventario_lapidei_table se non esiste (richiesta dai SQL di concorrenza)"""
        if self.table_exists('inventario_lapidei_table'):
            return
        self.log_message("Creazione tabella inventario_lapidei_table...")
        try:
            from sqlalchemy import text
            create_sql = text("""
                CREATE TABLE IF NOT EXISTS inventario_lapidei_table (
                    id_invlap BIGSERIAL PRIMARY KEY,
                    sito TEXT,
                    scheda_numero INTEGER,
                    collocazione TEXT,
                    oggetto TEXT,
                    tipologia TEXT,
                    materiale TEXT,
                    d_letto_posa NUMERIC(4,2),
                    d_letto_attesa NUMERIC(4,2),
                    toro NUMERIC(4,2),
                    spessore NUMERIC(4,2),
                    larghezza NUMERIC(4,2),
                    lunghezza NUMERIC(4,2),
                    h NUMERIC(4,2),
                    descrizione TEXT,
                    lavorazione_e_stato_di_conservazione TEXT,
                    confronti TEXT,
                    cronologia TEXT,
                    bibliografia TEXT,
                    compilatore TEXT,
                    entity_uuid TEXT,
                    UNIQUE(sito, scheda_numero)
                )
            """)
            with self.db_manager.engine.connect() as conn:
                conn.execute(create_sql)
                conn.execute(text("COMMIT"))
            self.log_message("Tabella inventario_lapidei_table creata con successo")
            self.updates_made.append("CREATE TABLE inventario_lapidei_table")
        except Exception as e:
            self.log_message(f"Errore creando inventario_lapidei_table: {e}")


def check_and_update_postgres_db(db_manager, parent=None):
    """
    Funzione di utilità per controllare e aggiornare un database PostgreSQL
    
    Args:
        db_manager: istanza di Pyarchinit_db_management
        parent: widget parent per i messaggi (opzionale)
    
    Returns:
        bool: True se l'aggiornamento è riuscito, False altrimenti
    """
    updater = PostgresDbUpdater(db_manager, parent)
    return updater.check_and_update_database()