'''
Created on 15 feb 2018

@author: Serena Sensini; Enzo Cocca <enzo.ccc@gmail.com>
'''
from sqlalchemy import Table, Column, Integer, String, Text, MetaData, create_engine, UniqueConstraint

from modules.db.pyarchinit_conn_strings import Connection


class Site_table:

    metadata = MetaData()

    # define tables
    site_table = Table('site_table', metadata,
                       Column('id_sito', Integer, primary_key=True),
                       Column('sito', Text),
                       Column('nazione', String(100)),
                       Column('regione', String(100)),
                       Column('comune', String(100)),
                       Column('descrizione', Text),
                       Column('provincia', Text),
                       Column('definizione_sito', Text),
                       Column('sito_path', Text),
                       Column('find_check', Integer),
                       Column('entity_uuid', Text),
                       Column('fotografo', Text),
                       Column('fotografo_orcid', Text),
                       Column('licenza', Text),

                       # explicit/composite unique constraint.  'name' is optional.
                       UniqueConstraint('sito', name='ID_sito_unico')
                       )

    # DO NOT create tables at module import time!


    # metadata.create_all(engine)  # This line was causing connection errors
