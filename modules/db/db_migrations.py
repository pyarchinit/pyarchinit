#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Database migrations for PyArchInit
Handles automatic creation of new tables and thesaurus entries
"""

from sqlalchemy import text, inspect
from sqlalchemy.orm import sessionmaker


class DatabaseMigrations:
    """Handle database migrations for PyArchInit"""

    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.engine = db_manager.engine

    def check_and_migrate(self):
        """Run all necessary migrations"""
        migrations_run = []

        # Check and create fauna_table
        if self.migrate_fauna_table():
            migrations_run.append('fauna_table')

        return migrations_run

    def table_exists(self, table_name):
        """Check if a table exists in the database"""
        inspector = inspect(self.engine)
        return table_name in inspector.get_table_names()

    def migrate_fauna_table(self):
        """Create fauna_table if it doesn't exist"""
        if self.table_exists('fauna_table'):
            return False

        # Determine database type
        dialect = self.engine.dialect.name

        if dialect == 'postgresql':
            create_sql = """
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
            );
            """
        else:  # SQLite
            create_sql = """
            CREATE TABLE IF NOT EXISTS fauna_table (
                id_fauna INTEGER PRIMARY KEY AUTOINCREMENT,
                id_us INTEGER,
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
                combustione_altri_materiali_us INTEGER,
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
            );
            """

        try:
            with self.engine.begin() as conn:
                conn.execute(text(create_sql))
            return True
        except Exception as e:
            print(f"[PyArchInit] Error creating fauna_table: {e}")
            return False


def run_migrations(db_manager):
    """Run all database migrations"""
    try:
        migrations = DatabaseMigrations(db_manager)
        result = migrations.check_and_migrate()
        if result:
            print(f"[PyArchInit] Database migrations completed: {', '.join(result)}")
        return result
    except Exception as e:
        print(f"[PyArchInit] Error running migrations: {e}")
        return []
