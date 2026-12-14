'''
Created on 19 feb 2018

@author: Serena Sensini; Enzo Cocca <enzo.ccc@gmail.com>
'''
from sqlalchemy import Table, Column, Integer, String, Text, UniqueConstraint


# Table representing media files associated with archaeological records
class Media_table:
    @classmethod
    def define_table(cls, metadata):
        return Table('media_table', metadata,
                     # Unique identifier for each media record
                     Column('id_media', Integer, primary_key=True),

                     # Type of media (e.g., image, video, document)
                     Column('mediatype', Text),

                     # Name of the media file
                     Column('filename', Text),

                     # File extension/type (e.g., jpg, pdf, mp4)
                     Column('filetype', String(10)),

                     # Complete path to the media file
                     Column('filepath', Text),

                     # Description of the media content
                     Column('descrizione', Text),

                     # Keywords/tags for searching and categorizing media
                     Column('tags', Text),

                     # StratiGraph persistent identifier (UUID v4)
                     Column('entity_uuid', Text),

                     # Provenance of the file, sent with it to a StratiGraph
                     # room (profile em-bucket-dtc/1): who made it, under which
                     # licence, when it was captured, where it was retrieved from.
                     # Empty = the site's default, filled in at the first send.
                     Column('autore', Text),
                     Column('autore_orcid', Text),
                     Column('licenza', Text),
                     Column('data_acquisizione', Text),
                     Column('fonte_url', Text),

                     # Unique constraint ensuring the filepath is unique
                     UniqueConstraint('filepath', name='ID_media_unico')
                     )

