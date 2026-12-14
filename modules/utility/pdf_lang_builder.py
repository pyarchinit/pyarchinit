# -*- coding: utf-8 -*-
"""Pick the PDF builder for the user's language (14 Dec 2026).

The PDF modules name their builders ``build_X`` (Italian), ``build_X_de``,
``build_X_en``, and for some sheets ``build_X_fr`` … ``build_X_pl``. The forms
used to test the language with ``if L == 'it' / elif L == 'de' / …`` and
several languages reached no branch at all: the box list, the box labels and
the photo lists were silently skipped. ``pdf_builder`` returns the builder of
the language when the module has one, otherwise the English one, so every
language always gets a PDF.
"""


def pdf_lang(lang):
    """Two-letter, lower-case language code ('en' when unknown)."""
    lang = str(lang or 'en').strip().lower()[:2]
    return lang or 'en'


def pdf_builder(obj, name, lang):
    """The bound builder ``name`` of ``obj`` for ``lang``.

    Italian is the builder without suffix; another language is
    ``name + '_' + lang``; a language without its own builder falls back to
    ``name + '_en'`` and, last, to ``name``.
    """
    lang = pdf_lang(lang)
    names = [name] if lang == 'it' else ['{}_{}'.format(name, lang)]
    names += ['{}_en'.format(name), name]
    for candidate in names:
        fn = getattr(obj, candidate, None)
        if callable(fn):
            return fn
    raise AttributeError('{} has no PDF builder {}'.format(type(obj).__name__, name))


# Short messages shown by the forms after a PDF export.
PDF_MESSAGES = {
    'done': {
        'it': 'Esportazione PDF completata in pyarchinit_PDF_folder',
        'en': 'PDF export completed in pyarchinit_PDF_folder',
        'de': 'PDF-Export abgeschlossen in pyarchinit_PDF_folder',
        'fr': 'Export PDF terminé dans pyarchinit_PDF_folder',
        'es': 'Exportación PDF completada en pyarchinit_PDF_folder',
        'ca': 'Exportació PDF completada a pyarchinit_PDF_folder',
        'ro': 'Export PDF finalizat în pyarchinit_PDF_folder',
        'pt': 'Exportação PDF concluída em pyarchinit_PDF_folder',
        'el': 'Η εξαγωγή PDF ολοκληρώθηκε στο pyarchinit_PDF_folder',
        'ar': 'اكتمل تصدير PDF في pyarchinit_PDF_folder',
        'pl': 'Eksport PDF zakończony w pyarchinit_PDF_folder',
    },
    'failed': {
        'it': 'Esportazione PDF non riuscita',
        'en': 'PDF export failed',
        'de': 'PDF-Export fehlgeschlagen',
        'fr': "Échec de l'export PDF",
        'es': 'Error en la exportación PDF',
        'ca': "Error en l'exportació PDF",
        'ro': 'Exportul PDF a eșuat',
        'pt': 'A exportação PDF falhou',
        'el': 'Η εξαγωγή PDF απέτυχε',
        'ar': 'فشل تصدير PDF',
        'pl': 'Eksport PDF nie powiódł się',
    },
    'empty': {
        'it': 'Nessun record da esportare',
        'en': 'No records to export',
        'de': 'Keine Datensätze zum Exportieren',
        'fr': 'Aucun enregistrement à exporter',
        'es': 'No hay registros para exportar',
        'ca': 'No hi ha registres per exportar',
        'ro': 'Nu există înregistrări de exportat',
        'pt': 'Não há registos para exportar',
        'el': 'Δεν υπάρχουν εγγραφές για εξαγωγή',
        'ar': 'لا توجد سجلات للتصدير',
        'pl': 'Brak rekordów do eksportu',
    },
}


def pdf_message(kind, lang):
    """'done', 'failed' or 'empty' in ``lang`` (English when missing)."""
    texts = PDF_MESSAGES[kind]
    return texts.get(pdf_lang(lang), texts['en'])
