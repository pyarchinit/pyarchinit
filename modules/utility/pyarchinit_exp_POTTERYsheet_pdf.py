import datetime
from datetime import date
from xml.sax.saxutils import escape as _xml_escape
from .pdf_page_label import page_label, lang_canvas, label_font
from reportlab.lib import colors
from reportlab.lib.pagesizes import (A4)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, PageBreak, SimpleDocTemplate, Spacer, TableStyle, Image
from reportlab.platypus.paragraph import Paragraph
from .pyarchinit_OS_utility import *
from ..db.pyarchinit_conn_strings import Connection
from .pdf_arabic import arabic_ready, ar_markup, ar_text, ar_string, ar_style, AR_FONT_BOLD

# Font for the Polish sheet: the default Helvetica has no glyphs for
# ą ć ę ł ń ś ź ż, so the Polish version uses Cambria (as the other sheets
# do), registered under its own family name to leave the global 'Cambria'
# family mapping of the other modules untouched.
POLISH_FONT = 'Helvetica'
try:
    from reportlab.pdfbase import pdfmetrics as _pl_pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont as _PL_TTFont
    _pl_pdfmetrics.registerFont(_PL_TTFont('Cambria_PL', 'Cambria.ttc'))
    try:
        _pl_pdfmetrics.registerFont(_PL_TTFont('Cambria_PL_Bd', 'cambriab.ttf'))
        _pl_bold = 'Cambria_PL_Bd'
    except Exception:
        _pl_bold = 'Cambria_PL'
    _pl_pdfmetrics.registerFontFamily('Cambria_PL', normal='Cambria_PL', bold=_pl_bold,
                                      italic='Cambria_PL', boldItalic=_pl_bold)
    POLISH_FONT = 'Cambria_PL'
except Exception:
    pass

# The photo lists are drawn in 'Cambria', which only the other PDF modules
# registered: imported on its own this module could not build them. Same
# registration as pyarchinit_exp_pdf_utility, only when still missing.
try:
    from reportlab.pdfbase import pdfmetrics as _pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont as _TTFont
    try:
        _pdfmetrics.getFont('Cambria')
    except KeyError:
        _pdfmetrics.registerFont(_TTFont('Cambria', 'Cambria.ttc'))
        _pdfmetrics.registerFontFamily('Cambria', normal='Cambria')
except Exception:
    pass

# Pottery sheet in Romanian, Portuguese and Greek (15 Dec 2026): until then
# these three languages got the English sheet. The labels drive the layout
# of the Polish sheet (create_sheet_labels), in Cambria.
POTTERY_LABELS = {
    'ro': {
        'header': 'Prospecțiune arheologică subacvatică - FIȘĂ CERAMICĂ',
        'dive_id': 'ID scufundare',
        'artefact_id': 'ID artefact',
        'site': 'Sit',
        'area': 'Zonă',
        'fabric': 'Pastă',
        'form': 'Formă',
        'part': 'Parte a vasului',
        'category': 'Categorie',
        'typology': 'Tipologie',
        'depth': 'Adâncime',
        'retrieved': 'Recuperat',
        'percent': 'Procent incluziuni',
        'provenance': 'Proveniență',
        'munsell': 'Munsell pastă',
        'munsell_surf': 'Munsell suprafețe',
        'surf_trat': 'Tratarea suprafeței',
        'conservation': 'Conservare',
        'period': 'Perioadă',
        'state': 'Stare',
        'samples': 'Probe',
        'd_max': 'Diametru max.',
        'd_rim': 'Diametru buză',
        'd_bottom': 'Diametru fund',
        'h_total': 'Înălțime totală',
        'h_preserved': 'Înălțime păstrată',
        'h_base': 'Înălțime bază',
        'th_min': 'Grosime min.',
        'th_max': 'Grosime max.',
        'description': 'Descriere',
        'date': 'Data',
        'year': 'An',
        'photographed': 'Fotografiat',
        'drawing': 'Desen',
        'wheel_made': 'Lucrat la roată',
        'file': 'Fisa_Ceramica.pdf',
    },
    'pt': {
        'header': 'Prospeção arqueológica subaquática - FICHA DE CERÂMICA',
        'dive_id': 'ID mergulho',
        'artefact_id': 'ID artefacto',
        'site': 'Sítio',
        'area': 'Área',
        'fabric': 'Pasta',
        'form': 'Forma',
        'part': 'Parte do recipiente',
        'category': 'Categoria',
        'typology': 'Tipologia',
        'depth': 'Profundidade',
        'retrieved': 'Recuperado',
        'percent': 'Percentagem de inclusões',
        'provenance': 'Proveniência',
        'munsell': 'Munsell pasta',
        'munsell_surf': 'Munsell superfícies',
        'surf_trat': 'Tratamento de superfície',
        'conservation': 'Conservação',
        'period': 'Período',
        'state': 'Estado',
        'samples': 'Amostras',
        'd_max': 'Diâmetro máx.',
        'd_rim': 'Diâmetro do bordo',
        'd_bottom': 'Diâmetro do fundo',
        'h_total': 'Altura total',
        'h_preserved': 'Altura conservada',
        'h_base': 'Altura da base',
        'th_min': 'Espessura mín.',
        'th_max': 'Espessura máx.',
        'description': 'Descrição',
        'date': 'Data',
        'year': 'Ano',
        'photographed': 'Fotografado',
        'drawing': 'Desenho',
        'wheel_made': 'Feito ao torno',
        'file': 'Ficha_Ceramica.pdf',
    },
    'el': {
        'header': 'Υποβρύχια αρχαιολογική έρευνα - ΔΕΛΤΙΟ ΚΕΡΑΜΙΚΗΣ',
        'dive_id': 'Κωδ. κατάδυσης',
        'artefact_id': 'Κωδ. αντικειμένου',
        'site': 'Θέση',
        'area': 'Περιοχή',
        'fabric': 'Πηλός',
        'form': 'Σχήμα',
        'part': 'Τμήμα αγγείου',
        'category': 'Κατηγορία',
        'typology': 'Τυπολογία',
        'depth': 'Βάθος',
        'retrieved': 'Ανασύρθηκε',
        'percent': 'Ποσοστό εγκλεισμάτων',
        'provenance': 'Προέλευση',
        'munsell': 'Munsell πηλού',
        'munsell_surf': 'Munsell επιφανειών',
        'surf_trat': 'Επεξεργασία επιφάνειας',
        'conservation': 'Συντήρηση',
        'period': 'Περίοδος',
        'state': 'Κατάσταση',
        'samples': 'Δείγματα',
        'd_max': 'Μέγ. διάμετρος',
        'd_rim': 'Διάμετρος χείλους',
        'd_bottom': 'Διάμετρος βάσης',
        'h_total': 'Συνολικό ύψος',
        'h_preserved': 'Σωζόμενο ύψος',
        'h_base': 'Ύψος βάσης',
        'th_min': 'Ελάχ. πάχος',
        'th_max': 'Μέγ. πάχος',
        'description': 'Περιγραφή',
        'date': 'Ημερομηνία',
        'year': 'Έτος',
        'photographed': 'Φωτογραφήθηκε',
        'drawing': 'Σχέδιο',
        'wheel_made': 'Τροχήλατο',
        'file': 'Deltio_Keramikis.pdf',
    },
}


def _v(value):
    """A record value as Paragraph text: escaped, None (or 'None') -> ''."""
    if value is None or str(value) == 'None':
        return ''
    return _xml_escape(str(value))


# Labels of the pottery photo lists and of the pottery index in every
# language (15 Dec 2026): they were English only. Arabic is shaped through
# pdf_arabic when it can, else it gets the English labels.
POTTERY_LIST_LABELS = {
    'en': {'title_thumb': 'List Photo Pottery', 'title': 'List photo pottery', 'site': 'Site', 'date': 'Date',
           'pottery_id': 'Pottery ID', 'area': 'Area', 'su': 'SU', 'sector': 'Sector', 'year': 'Year',
           'note': 'Note', 'photo_id': 'Photo ID', 'photo': 'Photo', 'drawing': 'Drawing', 'na': 'n/a',
           'index_title': 'Pottery', 'file_thumb': 'List photo thumbnail pottery', 'file': 'List photo pottery',
           'index_file': 'Pottery_list.pdf'},
    'it': {'title_thumb': 'Elenco foto ceramica con miniature', 'title': 'Elenco foto ceramica', 'site': 'Sito',
           'date': 'Data', 'pottery_id': 'ID cer.', 'area': 'Area', 'su': 'US', 'sector': 'Settore',
           'year': 'Anno', 'note': 'Note', 'photo_id': 'ID foto', 'photo': 'Foto', 'drawing': 'Disegno',
           'na': 'n.d.', 'index_title': 'Ceramica', 'file_thumb': 'Elenco foto miniature ceramica',
           'file': 'Elenco foto ceramica', 'index_file': 'Elenco_Ceramica.pdf'},
    'de': {'title_thumb': 'Fotoliste Keramik mit Miniaturen', 'title': 'Fotoliste Keramik', 'site': 'Fundort',
           'date': 'Datum', 'pottery_id': 'Ker.-ID', 'area': 'Bereich', 'su': 'SE', 'sector': 'Sektor',
           'year': 'Jahr', 'note': 'Notiz', 'photo_id': 'Foto-ID', 'photo': 'Foto', 'drawing': 'Zeichnung',
           'na': 'k. A.', 'index_title': 'Keramik', 'file_thumb': 'Fotoliste Miniaturen Keramik',
           'file': 'Fotoliste Keramik', 'index_file': 'Keramikliste.pdf'},
    'fr': {'title_thumb': 'Liste des photos de céramique avec miniatures', 'title': 'Liste des photos de céramique',
           'site': 'Site', 'date': 'Date', 'pottery_id': 'ID cér.', 'area': 'Zone', 'su': 'US',
           'sector': 'Secteur', 'year': 'Année', 'note': 'Note', 'photo_id': 'ID photo', 'photo': 'Photo',
           'drawing': 'Dessin', 'na': 'n.d.', 'index_title': 'Céramique',
           'file_thumb': 'Liste photos miniatures ceramique', 'file': 'Liste photos ceramique',
           'index_file': 'Liste_Ceramique.pdf'},
    'es': {'title_thumb': 'Lista de fotos de cerámica con miniaturas', 'title': 'Lista de fotos de cerámica',
           'site': 'Sitio', 'date': 'Fecha', 'pottery_id': 'ID cer.', 'area': 'Área', 'su': 'UE',
           'sector': 'Sector', 'year': 'Año', 'note': 'Nota', 'photo_id': 'ID foto', 'photo': 'Foto',
           'drawing': 'Dibujo', 'na': 'n.d.', 'index_title': 'Cerámica',
           'file_thumb': 'Lista fotos miniaturas ceramica', 'file': 'Lista fotos ceramica',
           'index_file': 'Lista_Ceramica.pdf'},
    'ca': {'title_thumb': 'Llista de fotos de ceràmica amb miniatures', 'title': 'Llista de fotos de ceràmica',
           'site': 'Jaciment', 'date': 'Data', 'pottery_id': 'ID cer.', 'area': 'Àrea', 'su': 'UE',
           'sector': 'Sector', 'year': 'Any', 'note': 'Nota', 'photo_id': 'ID foto', 'photo': 'Foto',
           'drawing': 'Dibuix', 'na': 'n.d.', 'index_title': 'Ceràmica',
           'file_thumb': 'Llista fotos miniatures ceramica', 'file': 'Llista fotos ceramica',
           'index_file': 'Llista_Ceramica.pdf'},
    'ro': {'title_thumb': 'Lista fotografiilor ceramicii cu miniaturi', 'title': 'Lista fotografiilor ceramicii',
           'site': 'Sit', 'date': 'Data', 'pottery_id': 'ID cer.', 'area': 'Zonă', 'su': 'US',
           'sector': 'Sector', 'year': 'An', 'note': 'Notă', 'photo_id': 'ID foto', 'photo': 'Foto',
           'drawing': 'Desen', 'na': 'n.d.', 'index_title': 'Ceramică',
           'file_thumb': 'Lista foto miniaturi ceramica', 'file': 'Lista foto ceramica',
           'index_file': 'Lista_Ceramica.pdf'},
    'pt': {'title_thumb': 'Lista de fotografias de cerâmica com miniaturas',
           'title': 'Lista de fotografias de cerâmica', 'site': 'Sítio', 'date': 'Data',
           'pottery_id': 'ID cer.', 'area': 'Área', 'su': 'UE', 'sector': 'Setor', 'year': 'Ano',
           'note': 'Nota', 'photo_id': 'ID foto', 'photo': 'Foto', 'drawing': 'Desenho', 'na': 'n.d.',
           'index_title': 'Cerâmica', 'file_thumb': 'Lista fotos miniaturas ceramica',
           'file': 'Lista fotos ceramica', 'index_file': 'Lista_Ceramica.pdf'},
    'el': {'title_thumb': 'Κατάλογος φωτογραφιών κεραμικής με μικρογραφίες',
           'title': 'Κατάλογος φωτογραφιών κεραμικής', 'site': 'Θέση', 'date': 'Ημερομηνία',
           'pottery_id': 'ID κερ.', 'area': 'Περιοχή', 'su': 'ΣΜ', 'sector': 'Τομέας', 'year': 'Έτος',
           'note': 'Σημείωση', 'photo_id': 'ID φωτογρ.', 'photo': 'Φωτογρ.', 'drawing': 'Σχέδιο', 'na': '—',
           'index_title': 'Κεραμική', 'file_thumb': 'Katalogos fotografion mikrografies keramikis',
           'file': 'Katalogos fotografion keramikis', 'index_file': 'Katalogos_Keramikis.pdf'},
    'pl': {'title_thumb': 'Wykaz zdjęć ceramiki z miniaturami', 'title': 'Wykaz zdjęć ceramiki',
           'site': 'Stanowisko', 'date': 'Data', 'pottery_id': 'ID cer.', 'area': 'Obszar', 'su': 'JS',
           'sector': 'Sektor', 'year': 'Rok', 'note': 'Uwagi', 'photo_id': 'ID zdjęcia', 'photo': 'Zdjęcie',
           'drawing': 'Rysunek', 'na': 'b.d.', 'index_title': 'Ceramika',
           'file_thumb': 'Wykaz zdjec miniatury ceramiki', 'file': 'Wykaz zdjec ceramiki',
           'index_file': 'Wykaz_Ceramiki.pdf'},
    'ar': {'title_thumb': 'قائمة صور الفخار مع الصور المصغرة', 'title': 'قائمة صور الفخار', 'site': 'الموقع',
           'date': 'التاريخ', 'pottery_id': 'رقم الفخار', 'area': 'المنطقة', 'su': 'الوحدة الطبقية',
           'sector': 'القطاع', 'year': 'السنة', 'note': 'ملاحظة', 'photo_id': 'رقم الصورة', 'photo': 'صورة',
           'drawing': 'رسم', 'na': '—', 'index_title': 'الفخار',
           'file_thumb': 'List photo thumbnail pottery', 'file': 'List photo pottery',
           'index_file': 'Pottery_list.pdf'},
}


def _list_lang(lang):
    """Language of a pottery list: *lang*, else the QGIS one; Arabic only
    when pdf_arabic can shape it, a language without labels -> English."""
    if not lang:
        from .pdf_page_label import current_language
        lang = current_language()
    lang = str(lang).strip().lower()[:2]
    if lang == 'ar' and not arabic_ready():
        return 'en'
    return lang if lang in POTTERY_LIST_LABELS else 'en'


def _label_size(label, width, size, font):
    """Font size at which the longest word of *label* fits in *width*: the
    list columns are narrow, and ReportLab would cut the word («Potter|y»)."""
    try:
        from reportlab.pdfbase.pdfmetrics import stringWidth
        words = [ar_string(w) for w in str(label).split()]
        widest = max(stringWidth(w, font, size) for w in words)
    except Exception:
        return size
    if widest <= width:
        return size
    return max(4.0, int(size * width / widest * 2) / 2.0)


def _list_cell(lang, label, text, style, width, value_markup=False):
    """'<b>label</b><br/>value' for a list cell; *text* is a raw value
    (escaped here) unless *value_markup* (already safe markup)."""
    if lang == 'ar':
        raw = '' if text is None or str(text) == 'None' else str(text)
        value = text if value_markup else ar_text(raw, width, style.fontSize)
        size = _label_size(label, width, style.fontSize, AR_FONT_BOLD)
        return Paragraph('<font size="%s"><b>%s</b></font><br/>%s'
                         % (size, ar_text(label, width, size, font=AR_FONT_BOLD), value), style)
    value = text if value_markup else _v(text)
    size = _label_size(label, width, style.fontSize, style.fontName)
    if size != style.fontSize:
        return Paragraph('<font size="%s"><b>%s</b></font><br/>%s' % (size, label, value), style)
    return Paragraph('<b>%s</b><br/>%s' % (label, value), style)


class NumberedCanvas_USsheet(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
    def define_position(self, pos):
        self.page_position(pos)
    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
    def draw_page_number(self, page_count):
        self.setFont(label_font(getattr(self, "pdf_lang", None), "Helvetica"), 8)
        self.drawRightString(200*mm, 20*mm, page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None))) #scheda us verticale 200mm x 20 mm
class NumberedCanvas_USindex(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self._saved_page_states = []
    def define_position(self, pos):
        self.page_position(pos)
    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()
    def save(self):
        """add page info to each page (page x of y)"""
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_number(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)
    def draw_page_number(self, page_count):
        self.setFont(label_font(getattr(self, "pdf_lang", None), "Helvetica"), 8)
        self.drawRightString(270*mm, 10*mm, page_label(self._pageNumber, page_count, getattr(self, 'pdf_lang', None))) #scheda us verticale 200mm x 20 mm
class single_pottery_pdf_sheet:
    def __init__(self, data):
        #self.id_dive=data[0]
        self.divelog_id=data[0]                                 
        self.artefact_id=data[1]
        self.sito=data[2]   
        self.area=data[3]   
        self.fabric=data[4] 
        self.specific_shape=data[5] 
        self.specific_part=data[6]  
        self.category=data[7]
        self.typology=data[8]   
        self.depth=data[9]
        self.retrieved=data[10] 
        self.percent=data[11]
        self.provenience=data[12]   
        self.munsell=data[13]
        self.munsell_surf=data[14]
        self.surf_trat=data[15] 
        self.treatment=data[16]
        self.storage_=data[17]  
        self.period=data[18]
        self.state=data[19]
        self.samples=data[20]                                        
        self.washed=data[21]                    
        self.diametro_max=data[22]  
        self.diametro_rim=data[23]
        self.diametro_bottom=data[24]   
        self.total_height=data[25]
        self.preserved_height=data[26]  
        self.base_height=data[27]   
        self.thickmin=data[28]  
        self.thickmax=data[29]
        self.data_=data[30] 
        self.anno=data[31]
        self.description=data[32]
        self.photographed=data[33]                                       
        self.drawing=data[34]
        self.wheel_made=data[35]    
    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today
    def create_sheet(self):
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT    
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT    
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the other sheets: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Archaeological Underwater Survey - POTTERY FORM<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        ##      if test_image.drawWidth < 800:
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        ##      if test_image.drawWidth < 800:
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>Dive ID</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>Artefact ID</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Site</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Area</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Form</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Specific Part</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Category</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Typology</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Depth</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Retrieved</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Percent of inclusion</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Provenance</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Clay</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Surfaces</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Surface Treatment</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Conservation</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Period</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>State</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Samples</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Diameter Max</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diameter Rim</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diameter Bottom</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Total Height</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Preserved Height</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Base Height</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Thickness Min</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Thickness Max</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Description</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Date</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Year</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Photographed</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Drawing</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Wheel Made</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        #00, 01, 02, 03, 04, 05, 06, 07, 08, 09 rows
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'], #0 row ok
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'], #1 row ok
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'], #2 row ok
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'], #2 row ok
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'], #2 row ok
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'], #2 row ok
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'], #2 row ok
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'], #2 row ok
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'], #2 row ok
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'], #2 row ok
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'], #2 row ok
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'], #2 row ok
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'], #8 row ok
                       
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    #0 row
                    ('SPAN', (0,0),(1,0)),  #logo2
                    ('SPAN', (2,0),(15,0)),  #intestazione
                    ('SPAN', (16,0),(17,0)),  #logo
                    
                    ('SPAN', (0,1),(8,1)),  #sito
                    ('SPAN', (9,1),(17,1)),#divelogid
                    
                    ('SPAN', (0,2),(5,2)),  #diver1
                    ('SPAN', (6,2),(11,2)),  #date_
                    ('SPAN', (12,2),(17,2)),  #area_id
                    
                    ('SPAN', (0,3),(5,3)),  #diver2
                    ('SPAN', (6,3),(11,3)),  #date_
                    ('SPAN', (12,3),(17,3)),  #area_id
                    
                    ('SPAN', (0,4),(5,4)),  #diver2
                    ('SPAN', (6,4),(11,4)),  #date_
                    ('SPAN', (12,4),(17,4)),  #area_id
                    
                    ('SPAN', (0,5),(5,5)),  #diver2
                    ('SPAN', (6,5),(11,5)),  #date_
                    ('SPAN', (12,5),(17,5)),  #area_id
                    
                    ('SPAN', (0,6),(5,6)),  #diver2
                    ('SPAN', (6,6),(11,6)),  #date_
                    ('SPAN', (12,6),(17,6)),  #area_id
                    
                    ('SPAN', (0,7),(5,7)),  #diver2
                    ('SPAN', (6,7),(11,7)),  #date_
                    ('SPAN', (12,7),(17,7)),  #area_id
                    
                    ('SPAN', (0,8),(5,8)),  #diver2
                    ('SPAN', (6,8),(11,8)),  #date_
                    ('SPAN', (12,8),(15,8)),  #area_id
                    ('SPAN', (16,8),(17,8)),  #area_id
                    
                    ('SPAN', (0,9),(5,9)),  #diver2
                    ('SPAN', (6,9),(11,9)),  #date_
                    ('SPAN', (12,9),(17,9)),  #area_id
                    
                    ('SPAN', (0,10),(5,10)),  #diver2
                    ('SPAN', (6,10),(11,10)),  #date_
                    ('SPAN', (12,10),(17,10)),  #area_id
                    
                    ('SPAN', (0,11),(5,11)),  #diver2
                    ('SPAN', (6,11),(11,11)),  #date_
                    ('SPAN', (12,11),(17,11)),  #area_id
                    
                    ('SPAN', (0,12),(17,12)),  #standby
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t
    def makeStyles(self):
        styles =TableStyle([('GRID',(0,0),(-1,-1),0.0,colors.black),('VALIGN', (0,0), (-1,-1), 'TOP')
        ])  #finale
        return styles

    def create_sheet_it(self):
        """Italian version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the Polish sheet: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Ricognizione Archeologica Subacquea - SCHEDA CERAMICA<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>ID Immersione</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Reperto</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Sito</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Area</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Inclusi</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Parte Specifica</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Categoria</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Tipologia</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Profondità</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Recuperato</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Percentuale inclusi</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Provenienza</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Argilla</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Superfici</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Trattamento Superficie</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Conservazione</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Periodo</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>Stato</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Campioni</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Diametro Max</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diametro Orlo</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diametro Fondo</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Altezza Totale</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Altezza Conservata</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Altezza Base</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Spessore Min</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Spessore Max</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Descrizione</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Anno</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografato</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Disegno</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Tornito</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_de(self):
        """German version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the other sheets: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Archäologische Unterwasservermessung - KERAMIK FORMULAR<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>Tauch-ID</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>Artefakt-ID</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Fundort</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Bereich</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Einschlüsse</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Form</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Spezifisches Teil</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Kategorie</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Typologie</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Tiefe</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Geborgen</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Prozent Einschlüsse</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Herkunft</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Ton</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Oberfläche</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Oberflächenbehandlung</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Erhaltung</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Periode</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>Zustand</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Proben</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Max Durchmesser</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Randdurchmesser</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Bodendurchmesser</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Gesamthöhe</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Erhaltene Höhe</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Basishöhe</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Min Dicke</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Max Dicke</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Beschreibung</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Datum</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Jahr</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiert</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Zeichnung</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Scheibengedreht</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_en(self):
        """English version of Pottery sheet - same as create_sheet"""
        return self.create_sheet()

    def create_sheet_fr(self):
        """French version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the other sheets: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Prospection Archéologique Sous-marine - FICHE CÉRAMIQUE<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>ID Plongée</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefact</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Site</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Zone</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Forme</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Partie Spécifique</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Catégorie</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Typologie</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Profondeur</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Récupéré</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Pourcentage inclusions</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Provenance</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Argile</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Surfaces</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Traitement Surface</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Conservation</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Période</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>État</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Échantillons</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Diamètre Max</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diamètre Bord</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diamètre Fond</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Hauteur Totale</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Hauteur Conservée</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Hauteur Base</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Épaisseur Min</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Épaisseur Max</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Description</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Date</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Année</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Photographié</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Dessin</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Tourné</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_es(self):
        """Spanish version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the other sheets: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Prospección Arqueológica Subacuática - FICHA CERÁMICA<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>ID Inmersión</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefacto</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Sitio</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Área</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Inclusiones</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Parte Específica</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Categoría</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Tipología</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Profundidad</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Recuperado</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Porcentaje inclusiones</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Procedencia</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Arcilla</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Superficies</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Tratamiento Superficie</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Conservación</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Período</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>Estado</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Muestras</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Diámetro Máx</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diámetro Borde</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diámetro Fondo</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Altura Total</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Altura Conservada</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Altura Base</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Espesor Mín</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Espesor Máx</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Descripción</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Fecha</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Año</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiado</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Dibujo</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Torneado</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_ar(self):
        """Arabic pottery sheet: same grid, labels and values shaped and
        right-aligned by pdf_arabic (drawn as before when it cannot)."""
        if not arabic_ready():
            return self._create_sheet_ar_raw()
        styleSheet = getSampleStyleSheet()
        styInt = ar_style(styleSheet['Normal'], name='PotteryIntAr', align_right=False)
        styInt.fontSize = 8
        styInt.alignment = 1
        styNormal = ar_style(styleSheet['Normal'], name='PotteryNormalAr')
        styNormal.fontSize = 6
        styNormal.leading = 8
        widths = (15,) + (30,) * 17

        def cell(label, value, first, last):
            """Label over value; the cell spans columns first..last."""
            width = sum(widths[first:last + 1]) - 12
            value = '' if value is None else str(value)
            return Paragraph('<b>%s</b><br/>%s' % (ar_text(label, width, 6, font=AR_FONT_BOLD),
                                                   ar_text(value, width, 6)), styNormal)

        intestazione = Paragraph(ar_markup("<b>المسح الأثري تحت الماء - بطاقة الفخار</b>"), styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo = Image('{}{}{}'.format(home_DB_path, os.sep, 'logo.png'))
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo2 = Image('{}{}{}'.format(home_DB_path, os.sep, 'logo2.png'))
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        sito = cell("الموقع", self.sito, 0, 8)
        artefact_id = cell("رقم القطعة", self.artefact_id, 9, 17)
        divelog_id = cell("رقم الغوص", self.divelog_id, 0, 5)
        area = cell("المنطقة", self.area, 6, 11)
        anno = cell("السنة", self.anno, 12, 17)
        fabric = cell("الشوائب", self.fabric, 0, 5)
        specific_part = cell("الجزء المحدد", self.specific_part, 6, 11)
        category = cell("الفئة", self.category, 12, 17)
        specific_shape = cell("الشكل", self.specific_shape, 0, 5)
        typology = cell("النمط", self.typology, 6, 11)
        depth = cell("العمق", self.depth, 12, 17)
        retrieved = cell("مُنتشَل", self.retrieved, 0, 5)
        percent = cell("نسبة الشوائب", self.percent, 6, 11)
        provenience = cell("المصدر", self.provenience, 12, 17)
        munsell = cell("لون الطين (مونسل)", self.munsell, 0, 5)
        munsell_surf = cell("لون السطح (مونسل)", self.munsell_surf, 6, 11)
        surf_trat = cell("معالجة السطح", self.surf_trat, 12, 17)
        treatment = cell("الحفظ", self.treatment, 0, 5)
        period = cell("الفترة", self.period, 6, 11)
        state = cell("الحالة", self.state, 12, 17)
        samples = cell("العينات", self.samples, 0, 5)
        photographed = cell("مصوَّر", self.photographed, 6, 11)
        drawing = cell("مرسوم", self.drawing, 12, 15)
        wheel_made = cell("مصنوع بالدولاب", self.wheel_made, 16, 17)
        diametro_max = cell("القطر الأقصى", self.diametro_max, 0, 5)
        diametro_rim = cell("قطر الحافة", self.diametro_rim, 6, 11)
        diametro_bottom = cell("قطر القاع", self.diametro_bottom, 12, 17)
        total_height = cell("الارتفاع الكلي", self.total_height, 0, 5)
        preserved_height = cell("الارتفاع المحفوظ", self.preserved_height, 6, 11)
        base_height = cell("ارتفاع القاعدة", self.base_height, 12, 17)
        thickmin = cell("السماكة الدنيا", self.thickmin, 0, 5)
        thickmax = cell("السماكة القصوى", self.thickmax, 6, 11)
        data_ = cell("التاريخ", self.data_, 12, 17)
        description = cell("الوصف", self.description, 0, 17)
        cell_schema = [
            [logo2, '01', intestazione, '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', logo, '17'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', artefact_id, '10', '11', '12', '13', '14', '15', '16', '17'],
            [divelog_id, '01', '02', '03', '04', '05', area, '07', '08', '09', '10', '11', anno, '13', '14', '15', '16', '17'],
            [fabric, '01', '02', '03', '04', '05', specific_part, '07', '08', '09', '10', '11', category, '13', '14', '15', '16', '17'],
            [specific_shape, '01', '02', '03', '04', '05', typology, '07', '08', '09', '10', '11', depth, '13', '14', '15', '16', '17'],
            [retrieved, '01', '02', '03', '04', '05', percent, '07', '08', '09', '10', '11', provenience, '13', '14', '15', '16', '17'],
            [munsell, '01', '02', '03', '04', '05', munsell_surf, '07', '08', '09', '10', '11', surf_trat, '13', '14', '15', '16', '17'],
            [treatment, '01', '02', '03', '04', '05', period, '07', '08', '09', '10', '11', state, '13', '14', '15', '16', '17'],
            [samples, '01', '02', '03', '04', '05', photographed, '07', '08', '09', '10', '11', drawing, '13', '14', '15', wheel_made, '17'],
            [diametro_max, '01', '02', '03', '04', '05', diametro_rim, '07', '08', '09', '10', '11', diametro_bottom, '13', '14', '15', '16', '17'],
            [total_height, '01', '02', '03', '04', '05', preserved_height, '07', '08', '09', '10', '11', base_height, '13', '14', '15', '16', '17'],
            [thickmin, '01', '02', '03', '04', '05', thickmax, '07', '08', '09', '10', '11', data_, '13', '14', '15', '16', '17'],
            [description, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
        ]
        table_style = [('GRID', (0, 0), (-1, -1), 0.5, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                       ('SPAN', (0, 0), (1, 0)), ('SPAN', (2, 0), (15, 0)), ('SPAN', (16, 0), (17, 0)),
                       ('SPAN', (0, 1), (8, 1)), ('SPAN', (9, 1), (17, 1)), ('SPAN', (0, 12), (17, 12))]
        for row in range(2, 12):
            table_style += [('SPAN', (0, row), (5, row)), ('SPAN', (6, row), (11, row))]
            table_style += [('SPAN', (12, row), (15, row)), ('SPAN', (16, row), (17, row))] if row == 8 \
                else [('SPAN', (12, row), (17, row))]
        return Table(cell_schema, colWidths=widths, rowHeights=None, style=table_style)

    def _create_sheet_ar_raw(self):
        """The Arabic sheet as drawn before pdf_arabic (labels unshaped)."""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        intestazione = Paragraph("<b>المسح الأثري تحت الماء - بطاقة الفخار<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>رقم الغوص</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>رقم القطعة</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>الموقع</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>المنطقة</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>الشوائب</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>الشكل</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>الجزء المحدد</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>الفئة</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>التصنيف</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>العمق</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>مسترجع</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>نسبة الشوائب</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>المصدر</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>مونسل الطين</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>مونسل السطح</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>معالجة السطح</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>الحفظ</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>الفترة</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>الحالة</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>العينات</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>القطر الأقصى</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>قطر الحافة</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>قطر القاع</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>الارتفاع الكلي</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>الارتفاع المحفوظ</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>ارتفاع القاعدة</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>السماكة الدنيا</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>السماكة القصوى</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>الوصف</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>التاريخ</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>السنة</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>مصور</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>رسم</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>مصنوع بالدولاب</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_ca(self):
        """Catalan version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        # Cambria (15 Dec 2026) like the other sheets: Helvetica drew Polish,
        # Romanian or Greek letters of the values as empty boxes
        for sty in (stylogo, styInt, styNormal, styDescrizione, styUnitaTipo, styTitoloComponenti):
            sty.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Prospecció Arqueològica Subaquàtica - FITXA CERÀMICA<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>ID Immersió</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID Artefacte</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Jaciment</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Àrea</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Inclusions</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Part Específica</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Categoria</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Tipologia</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Profunditat</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Recuperat</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Percentatge inclusions</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Procedència</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell Argila</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell Superfícies</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Tractament Superfície</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Conservació</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Període</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>Estat</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Mostres</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Diàmetre Màx</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Diàmetre Vora</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Diàmetre Fons</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Alçada Total</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Alçada Conservada</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Alçada Base</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Gruix Mín</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Gruix Màx</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Descripció</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Any</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Fotografiat</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Dibuix</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Tornejat</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_pl(self):
        """Polish version of Pottery sheet"""
        styleSheet = getSampleStyleSheet()
        stylogo = styleSheet['Normal']
        stylogo.spaceBefore = 20
        stylogo.spaceAfter = 20
        stylogo.alignment = 1  # LEFT
        stylogo.fontName = POLISH_FONT
        styleSheet = getSampleStyleSheet()
        styInt = styleSheet['Normal']
        styInt.spaceBefore = 20
        styInt.spaceAfter = 20
        styInt.fontSize = 8
        styInt.alignment = 1  # LEFT
        styInt.fontName = POLISH_FONT
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.fontSize = 6
        styNormal.alignment = 0  # LEFT
        styNormal.fontName = POLISH_FONT
        styleSheet = getSampleStyleSheet()
        styDescrizione = styleSheet['Normal']
        styDescrizione.spaceBefore = 20
        styDescrizione.spaceAfter = 20
        styDescrizione.fontSize = 6
        styDescrizione.alignment = 4  # Justified
        styDescrizione.fontName = POLISH_FONT
        styleSheet = getSampleStyleSheet()
        styUnitaTipo = styleSheet['Normal']
        styUnitaTipo.spaceBefore = 20
        styUnitaTipo.spaceAfter = 20
        styUnitaTipo.fontSize = 14
        styUnitaTipo.alignment = 1  # CENTER
        styUnitaTipo.fontName = POLISH_FONT
        styleSheet = getSampleStyleSheet()
        styTitoloComponenti = styleSheet['Normal']
        styTitoloComponenti.spaceBefore = 20
        styTitoloComponenti.spaceAfter = 20
        styTitoloComponenti.fontSize = 6
        styTitoloComponenti.alignment = 1  # CENTER
        styTitoloComponenti.fontName = POLISH_FONT
        intestazione = Paragraph("<b>Podwodna prospekcja archeologiczna - KARTA CERAMIKI<br/>" + "</b>", styInt)
        home = os.environ['PYARCHINIT_HOME']
        home_DB_path = '{}{}{}'.format(home, os.sep, 'pyarchinit_DB_folder')
        logo_path = '{}{}{}'.format(home_DB_path, os.sep, 'logo.png')
        logo = Image(logo_path)
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo_path2 = '{}{}{}'.format(home_DB_path, os.sep, 'logo2.png')
        logo2 = Image(logo_path2)
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch
        #1 row
        divelog_id = Paragraph("<b>ID nurkowania</b><br/>"  + _v(self.divelog_id), styNormal)
        artefact_id = Paragraph("<b>ID zabytku</b><br/>"  + _v(self.artefact_id), styNormal)
        sito = Paragraph("<b>Stanowisko</b><br/>"  + _v(self.sito), styNormal)
        area = Paragraph("<b>Obszar</b><br/>"  + _v(self.area), styNormal)
        fabric = Paragraph("<b>Masa ceramiczna</b><br/>"  + _v(self.fabric), styNormal)
        specific_shape = Paragraph("<b>Forma</b><br/>"  + _v(self.specific_shape), styNormal)
        specific_part = Paragraph("<b>Część naczynia</b><br/>"  + _v(self.specific_part), styNormal)
        category = Paragraph("<b>Kategoria</b><br/>"  + _v(self.category), styNormal)
        typology = Paragraph("<b>Typologia</b><br/>"  + _v(self.typology), styNormal)
        depth = Paragraph("<b>Głębokość</b><br/>"  + _v(self.depth), styNormal)
        retrieved = Paragraph("<b>Wydobyty</b><br/>"  + _v(self.retrieved), styNormal)
        percent = Paragraph("<b>Udział domieszek (%)</b><br/>"  + _v(self.percent) , styNormal)
        provenience=Paragraph("<b>Pochodzenie</b><br/>"  + _v(self.provenience), styNormal)
        munsell = Paragraph("<b>Munsell gliny</b><br/>"  + _v(self.munsell), styNormal)
        munsell_surf = Paragraph("<b>Munsell powierzchni</b><br/>"  + _v(self.munsell_surf), styNormal)
        surf_trat = Paragraph("<b>Obróbka powierzchni</b><br/>"  + _v(self.surf_trat), styNormal)
        treatment = Paragraph("<b>Konserwacja</b><br/>"  + _v(self.treatment), styNormal)
        period = Paragraph("<b>Okres</b><br/>"  + _v(self.period), styNormal)
        state = Paragraph("<b>Stan</b><br/>"  + _v(self.state), styNormal)
        samples = Paragraph("<b>Próbki</b><br/>"  + _v(self.samples), styNormal)
        diametro_max = Paragraph("<b>Średnica maks.</b><br/>"  + _v(self.diametro_max), styNormal)
        diametro_rim = Paragraph("<b>Średnica wylewu</b><br/>"  + _v(self.diametro_rim) , styNormal)
        diametro_bottom = Paragraph("<b>Średnica dna</b><br/>"  + _v(self.diametro_bottom), styNormal)
        total_height = Paragraph("<b>Wysokość całkowita</b><br/>"  + _v(self.total_height), styNormal)
        preserved_height = Paragraph("<b>Wysokość zachowana</b><br/>"  + _v(self.preserved_height), styNormal)
        base_height = Paragraph("<b>Wysokość podstawy</b><br/>"  + _v(self.base_height), styNormal)
        thickmin = Paragraph("<b>Grubość min.</b><br/>"  + _v(self.thickmin), styNormal)
        thickmax = Paragraph("<b>Grubość maks.</b><br/>"  + _v(self.thickmax), styNormal)
        description = Paragraph("<b>Opis</b><br/>"  + _v(self.description), styNormal)
        data_ = Paragraph("<b>Data</b><br/>"  + _v(self.data_), styNormal)
        anno = Paragraph("<b>Rok</b><br/>"  + _v(self.anno), styNormal)
        photographed = Paragraph("<b>Sfotografowany</b><br/>"  + _v(self.photographed), styNormal)
        drawing = Paragraph("<b>Rysunek</b><br/>"  + _v(self.drawing), styNormal)
        wheel_made = Paragraph("<b>Toczony na kole</b><br/>"  + _v(self.wheel_made), styNormal)
        #schema
        cell_schema =  [
                        [logo2, '01', intestazione,'03' , '04','05', '06', '07', '08', '09','10','11','12','13', '14','15',logo,'17'],
                        [sito, '01', '02', '03', '04','05', '06', '07', '08',artefact_id,'10','11','12','13', '14','15','16','17'],
                        [divelog_id, '01', '02', '03', '04','05', area, '07', '08', '09','10','11',anno,'13', '14','15','16','17'],
                        [fabric, '01', '02', '03', '04','05',specific_part, '07', '08', '09','10','11',category,'13', '14','15','16','17'],
                        [specific_shape, '01', '02', '03', '04','05',  typology, '07', '08', '09','10','11',depth,'13', '14','15','16','17'],
                        [retrieved, '01', '02', '03', '04','05', percent, '07', '08', '09','10','11',provenience,'13', '14','15','16','17'],
                        [munsell, '01', '02', '03', '04','05', munsell_surf, '07', '08', '09','10','11',surf_trat,'13', '14','15','16','17'],
                        [treatment, '01', '02', '03', '04','05',period, '07', '08', '09','10','11',state,'13', '14','15','16','17'],
                        [samples, '01', '02', '03', '04','05', photographed, '07', '08', '09','10','11',drawing,'13', '14','15',wheel_made,'17'],
                        [diametro_max, '01', '02', '03', '04','05', diametro_rim, '07', '08', '09','10','11',diametro_bottom,'13', '14','15','16','17'],
                        [total_height, '01', '02', '03', '04','05', preserved_height, '07', '08', '09','10','11',base_height,'13', '14','15','16','17'],
                        [thickmin, '01', '02', '03', '04','05',thickmax , '07', '08', '09','10','11',data_,'13', '14','15','16','17'],
                        [description, '01', '02', '03', '04','05', '06', '07', '08', '09','10','11','12','13', '14','15','16','17'],
                        ]
        #table style
        table_style=[
                    ('GRID',(0,0),(-1,-1),0.5,colors.black),
                    ('SPAN', (0,0),(1,0)),
                    ('SPAN', (2,0),(15,0)),
                    ('SPAN', (16,0),(17,0)),
                    ('SPAN', (0,1),(8,1)),
                    ('SPAN', (9,1),(17,1)),
                    ('SPAN', (0,2),(5,2)),
                    ('SPAN', (6,2),(11,2)),
                    ('SPAN', (12,2),(17,2)),
                    ('SPAN', (0,3),(5,3)),
                    ('SPAN', (6,3),(11,3)),
                    ('SPAN', (12,3),(17,3)),
                    ('SPAN', (0,4),(5,4)),
                    ('SPAN', (6,4),(11,4)),
                    ('SPAN', (12,4),(17,4)),
                    ('SPAN', (0,5),(5,5)),
                    ('SPAN', (6,5),(11,5)),
                    ('SPAN', (12,5),(17,5)),
                    ('SPAN', (0,6),(5,6)),
                    ('SPAN', (6,6),(11,6)),
                    ('SPAN', (12,6),(17,6)),
                    ('SPAN', (0,7),(5,7)),
                    ('SPAN', (6,7),(11,7)),
                    ('SPAN', (12,7),(17,7)),
                    ('SPAN', (0,8),(5,8)),
                    ('SPAN', (6,8),(11,8)),
                    ('SPAN', (12,8),(15,8)),
                    ('SPAN', (16,8),(17,8)),
                    ('SPAN', (0,9),(5,9)),
                    ('SPAN', (6,9),(11,9)),
                    ('SPAN', (12,9),(17,9)),
                    ('SPAN', (0,10),(5,10)),
                    ('SPAN', (6,10),(11,10)),
                    ('SPAN', (12,10),(17,10)),
                    ('SPAN', (0,11),(5,11)),
                    ('SPAN', (6,11),(11,11)),
                    ('SPAN', (12,11),(17,11)),
                    ('SPAN', (0,12),(17,12)),
                    ]
        colWidths = (15,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30,30)
        rowHeights = None
        t = Table(cell_schema, colWidths=colWidths, rowHeights=rowHeights, style=table_style)
        return t

    def create_sheet_labels(self, L):
        """Pottery sheet (layout of the Polish one) with the labels of *L*
        (POTTERY_LABELS), in Cambria; record values escaped."""
        base = getSampleStyleSheet()['Normal']
        styInt = ParagraphStyle('pottery_lbl_int', parent=base, spaceBefore=20, spaceAfter=20,
                                fontSize=8, alignment=1, fontName=POLISH_FONT)
        styNormal = ParagraphStyle('pottery_lbl_normal', parent=base, spaceBefore=20, spaceAfter=20,
                                   fontSize=6, alignment=0, fontName=POLISH_FONT)
        intestazione = Paragraph("<b>%s<br/></b>" % L['header'], styInt)
        home_DB_path = '{}{}{}'.format(os.environ['PYARCHINIT_HOME'], os.sep, 'pyarchinit_DB_folder')
        logo = Image('{}{}{}'.format(home_DB_path, os.sep, 'logo.png'))
        logo.drawHeight = 0.5*inch*logo.drawHeight / logo.drawWidth
        logo.drawWidth = 0.5*inch
        logo2 = Image('{}{}{}'.format(home_DB_path, os.sep, 'logo2.png'))
        logo2.drawHeight = 0.5*inch*logo2.drawHeight / logo2.drawWidth
        logo2.drawWidth = 0.5*inch

        def cell(key, value):
            value = '' if value is None else _xml_escape(str(value))
            return Paragraph("<b>%s</b><br/>%s" % (L[key], value), styNormal)

        divelog_id = cell('dive_id', self.divelog_id)
        artefact_id = cell('artefact_id', self.artefact_id)
        sito = cell('site', self.sito)
        area = cell('area', self.area)
        fabric = cell('fabric', self.fabric)
        specific_shape = cell('form', self.specific_shape)
        specific_part = cell('part', self.specific_part)
        category = cell('category', self.category)
        typology = cell('typology', self.typology)
        depth = cell('depth', self.depth)
        retrieved = cell('retrieved', self.retrieved)
        percent = cell('percent', self.percent)
        provenience = cell('provenance', self.provenience)
        munsell = cell('munsell', self.munsell)
        munsell_surf = cell('munsell_surf', self.munsell_surf)
        surf_trat = cell('surf_trat', self.surf_trat)
        treatment = cell('conservation', self.treatment)
        period = cell('period', self.period)
        state = cell('state', self.state)
        samples = cell('samples', self.samples)
        diametro_max = cell('d_max', self.diametro_max)
        diametro_rim = cell('d_rim', self.diametro_rim)
        diametro_bottom = cell('d_bottom', self.diametro_bottom)
        total_height = cell('h_total', self.total_height)
        preserved_height = cell('h_preserved', self.preserved_height)
        base_height = cell('h_base', self.base_height)
        thickmin = cell('th_min', self.thickmin)
        thickmax = cell('th_max', self.thickmax)
        description = cell('description', self.description)
        data_ = cell('date', self.data_)
        anno = cell('year', self.anno)
        photographed = cell('photographed', self.photographed)
        drawing = cell('drawing', self.drawing)
        wheel_made = cell('wheel_made', self.wheel_made)
        cell_schema = [
            [logo2, '01', intestazione, '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', logo, '17'],
            [sito, '01', '02', '03', '04', '05', '06', '07', '08', artefact_id, '10', '11', '12', '13', '14', '15', '16', '17'],
            [divelog_id, '01', '02', '03', '04', '05', area, '07', '08', '09', '10', '11', anno, '13', '14', '15', '16', '17'],
            [fabric, '01', '02', '03', '04', '05', specific_part, '07', '08', '09', '10', '11', category, '13', '14', '15', '16', '17'],
            [specific_shape, '01', '02', '03', '04', '05', typology, '07', '08', '09', '10', '11', depth, '13', '14', '15', '16', '17'],
            [retrieved, '01', '02', '03', '04', '05', percent, '07', '08', '09', '10', '11', provenience, '13', '14', '15', '16', '17'],
            [munsell, '01', '02', '03', '04', '05', munsell_surf, '07', '08', '09', '10', '11', surf_trat, '13', '14', '15', '16', '17'],
            [treatment, '01', '02', '03', '04', '05', period, '07', '08', '09', '10', '11', state, '13', '14', '15', '16', '17'],
            [samples, '01', '02', '03', '04', '05', photographed, '07', '08', '09', '10', '11', drawing, '13', '14', '15', wheel_made, '17'],
            [diametro_max, '01', '02', '03', '04', '05', diametro_rim, '07', '08', '09', '10', '11', diametro_bottom, '13', '14', '15', '16', '17'],
            [total_height, '01', '02', '03', '04', '05', preserved_height, '07', '08', '09', '10', '11', base_height, '13', '14', '15', '16', '17'],
            [thickmin, '01', '02', '03', '04', '05', thickmax, '07', '08', '09', '10', '11', data_, '13', '14', '15', '16', '17'],
            [description, '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17'],
        ]
        table_style = [('GRID', (0, 0), (-1, -1), 0.5, colors.black),
                       ('SPAN', (0, 0), (1, 0)), ('SPAN', (2, 0), (15, 0)), ('SPAN', (16, 0), (17, 0)),
                       ('SPAN', (0, 1), (8, 1)), ('SPAN', (9, 1), (17, 1))]
        for row in range(2, 12):
            table_style += [('SPAN', (0, row), (5, row)), ('SPAN', (6, row), (11, row))]
            table_style += ([('SPAN', (12, row), (15, row)), ('SPAN', (16, row), (17, row))] if row == 8
                            else [('SPAN', (12, row), (17, row))])
        table_style.append(('SPAN', (0, 12), (17, 12)))
        colWidths = (15, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30)
        return Table(cell_schema, colWidths=colWidths, rowHeights=None, style=table_style)

    def create_sheet_ro(self):
        return self.create_sheet_labels(POTTERY_LABELS['ro'])

    def create_sheet_pt(self):
        return self.create_sheet_labels(POTTERY_LABELS['pt'])

    def create_sheet_el(self):
        return self.create_sheet_labels(POTTERY_LABELS['el'])


class FOTO_index_pdf_sheet_2(object):
    """PDF sheet for pottery list WITH thumbnail"""
    THUMBNAIL = True

    def __init__(self, data, lang='en'):
        self.lang = lang
        self.sito = data[0]
        self.id_number = data[5]
        self.area = data[1]
        self.us = data[2]
        self.sector = data[3]
        self.anno = data[4]
        self.description = data[6]
        self.foto = data[7]
        self.thumbnail = data[8] if len(data) > 8 else ''
        self.photo = data[9] if len(data) > 9 else ''
        self.drawing = data[10] if len(data) > 10 else ''

    def _styles(self):
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0  # LEFT
        styNormal.fontSize = 6
        styNormal.fontName = 'Cambria'
        if self.lang == 'ar':
            styNormal = ar_style(styNormal, name='PotteryListAr')
        # Style for wordwrap on photo and drawing
        styWrap = ParagraphStyle('wrap', parent=styNormal, wordWrap='CJK', fontSize=5)
        return styNormal, styWrap

    def _lines(self, value, width, size):
        """Photo/drawing codes 'a; b' one per line, escaped (shaped in Arabic)."""
        if not value or str(value) == 'None':
            return ''
        parts = str(value).split('; ')
        if self.lang == 'ar':
            return '<br/>'.join(ar_text(p, width, size) for p in parts)
        return '<br/>'.join(_v(p) for p in parts)

    def getTable(self):
        L = POTTERY_LIST_LABELS[self.lang]
        styNormal, styWrap = self._styles()
        w = 70 if self.THUMBNAIL else 100

        conn = Connection()
        thumb_path = conn.thumb_path()
        thumb_path_str = thumb_path['thumb_path']

        narrow = (30 if self.THUMBNAIL else 35) - 12   # text width of a narrow column

        def cell(key, value, width=narrow, style=styNormal):
            return _list_cell(self.lang, L[key], value, style, width)

        id_number = cell('pottery_id', self.id_number)
        area = cell('area', self.area)
        us = cell('su', self.us)
        sector = cell('sector', self.sector)
        foto = cell('photo_id', self.foto)
        decription = cell('note', self.description, w - 12)
        anno = cell('year', self.anno)

        # Photo and Drawing with wordwrap
        pw = (65 if self.THUMBNAIL else 80) - 12
        photo = _list_cell(self.lang, L['photo'], self._lines(self.photo, pw, 5), styWrap, pw, True)
        drawing = _list_cell(self.lang, L['drawing'], self._lines(self.drawing, pw, 5), styWrap, pw, True)

        data = [id_number, area, us, sector, anno, decription, foto, photo, drawing]
        if self.THUMBNAIL:
            try:
                logo = Image(self.thumbnail)
                logo.drawHeight = 0.8 * inch * logo.drawHeight / logo.drawWidth
                logo.drawWidth = 0.8 * inch
                logo.hAlign = "CENTER"
                thumbnail = logo
            except Exception:  # thumbnail missing on disk: one row, not the whole list
                thumbnail = _list_cell(self.lang, 'IMG', L['na'], styNormal, 68)
            data.append(thumbnail)
        return data

    def makeStyles(self):
        styles = TableStyle([('GRID', (0, 0), (-1, -1), 0.0, colors.black), ('VALIGN', (0, 0), (-1, -1), 'TOP')
                             ])  # finale

        return styles


class FOTO_index_pdf_sheet(FOTO_index_pdf_sheet_2):
    """PDF sheet for pottery list WITHOUT thumbnail"""
    THUMBNAIL = False


class POTTERY_index_pdf:
    """One row of the pottery index: pottery ID, note, year."""

    def __init__(self, data, lang='en'):
        self.lang = lang
        self.id_number = data[0]
        self.note = data[1] if len(data) > 1 else ''
        self.anno = data[2] if len(data) > 2 else ''

    def getTable(self):
        L = POTTERY_LIST_LABELS[self.lang]
        styleSheet = getSampleStyleSheet()
        styNormal = styleSheet['Normal']
        styNormal.spaceBefore = 20
        styNormal.spaceAfter = 20
        styNormal.alignment = 0 #LEFT
        styNormal.fontSize = 8
        styNormal.fontName = 'Cambria'
        if self.lang == 'ar':
            styNormal = ar_style(styNormal, name='PotteryIndexAr')
        return [_list_cell(self.lang, L['pottery_id'], self.id_number, styNormal, 78),
                _list_cell(self.lang, L['note'], self.note, styNormal, 508),
                _list_cell(self.lang, L['year'], self.anno, styNormal, 48)]

    def makeStyles(self):
        styles =TableStyle([('GRID',(0,0),(-1,-1),0.0,colors.black),('VALIGN', (0,0), (-1,-1), 'TOP')
        ])  #finale
        return styles


class generate_POTTERY_pdf:
    HOME = os.environ['PYARCHINIT_HOME']
    PDF_path = '{}{}{}'.format(HOME, os.sep, "pyarchinit_PDF_folder")
    def datestrfdate(self):
        now = date.today()
        today = now.strftime("%d-%m-%Y")
        return today
    def build_POTTERY_sheets(self, records):
        """The builder without suffix is the Italian one (pdf_builder picks
        it for 'it'): until 15 Dec 2026 it drew the English sheet."""
        return self.build_POTTERY_sheets_it(records)

    def build_POTTERY_sheets_it(self, records):
        """Italian version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_it())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Scheda_Ceramica.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'it'))
        f.close()

    def build_POTTERY_sheets_de(self, records):
        """German version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_de())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Keramik_Formular.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'de'))
        f.close()

    def build_POTTERY_sheets_en(self, records):
        """English version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_en())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Pottery_Sheet.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'en'))
        f.close()

    def build_POTTERY_sheets_fr(self, records):
        """French version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_fr())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Fiche_Ceramique.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'fr'))
        f.close()

    def build_POTTERY_sheets_es(self, records):
        """Spanish version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_es())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Ficha_Ceramica.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'es'))
        f.close()

    def build_POTTERY_sheets_ar(self, records):
        """Arabic version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_ar())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Bitaqa_Fakhar.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'ar'))
        f.close()

    def build_POTTERY_sheets_ca(self, records):
        """Catalan version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_ca())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Fitxa_Ceramica.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'ca'))
        f.close()

    def build_POTTERY_sheets_pl(self, records):
        """Polish version"""
        elements = []
        for i in range(len(records)):
            single_POTTERY_sheet = single_pottery_pdf_sheet(records[i])
            elements.append(single_POTTERY_sheet.create_sheet_pl())
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, 'Karta_Ceramiki.pdf')
        f = open(filename, "wb")
        doc = SimpleDocTemplate(f, pagesize=A4)
        doc.build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, 'pl'))
        f.close()

    def _build_POTTERY_sheets_labels(self, records, lang):
        """Pottery sheets in *lang* (a POTTERY_LABELS language)."""
        elements = []
        for record in records:
            elements.append(single_pottery_pdf_sheet(record).create_sheet_labels(POTTERY_LABELS[lang]))
            elements.append(PageBreak())
        filename = ('%s%s%s') % (self.PDF_path, os.sep, POTTERY_LABELS[lang]['file'])
        with open(filename, "wb") as f:
            SimpleDocTemplate(f, pagesize=A4).build(elements, canvasmaker=lang_canvas(NumberedCanvas_USsheet, lang))
        return filename

    def build_POTTERY_sheets_ro(self, records):
        """Romanian version"""
        return self._build_POTTERY_sheets_labels(records, 'ro')

    def build_POTTERY_sheets_pt(self, records):
        """Portuguese version"""
        return self._build_POTTERY_sheets_labels(records, 'pt')

    def build_POTTERY_sheets_el(self, records):
        """Greek version"""
        return self._build_POTTERY_sheets_labels(records, 'el')

    # Blank sheet to fill in by hand (15 Dec 2026)
    BLANK_FILES = {'it': 'Scheda_Ceramica.pdf', 'de': 'Keramik_Formular.pdf', 'en': 'Pottery_Sheet.pdf',
                   'fr': 'Fiche_Ceramique.pdf', 'es': 'Ficha_Ceramica.pdf', 'ar': 'Bitaqa_Fakhar.pdf',
                   'ca': 'Fitxa_Ceramica.pdf', 'pl': 'Karta_Ceramiki.pdf'}

    def build_POTTERY_sheets_blank(self, lang):
        """The pottery sheet of ``lang`` with every field empty, filling the
        page: the description takes most of the free height, every other
        field at least one handwritten line. Written as
        «<sheet>_<blank>.pdf»; returns the path."""
        from .pdf_blank_sheet import FillFrame, Grow, HAND_LINE, blank_record, write_blank_pdf
        from .pdf_lang_builder import pdf_builder, pdf_lang
        lang = pdf_lang(lang)
        sheet = single_pottery_pdf_sheet(blank_record(36))
        sheet.datestrfdate = lambda: ''
        if lang == 'it':
            table = sheet.create_sheet_it()
        else:
            table = pdf_builder(sheet, 'create_sheet', lang)()
        name = self.BLANK_FILES.get(lang) or POTTERY_LABELS.get(lang, POTTERY_LABELS['ro'])['file']
        page = FillFrame([table], [Grow(rows=(-1,), floor=HAND_LINE + 13.5)])
        return write_blank_pdf(self.PDF_path, name, lang, [page],
                               lang_canvas(NumberedCanvas_USsheet, lang), pagesize=A4)

    def _list_heading(self, lang, title, sito=None):
        """Logo-less heading paragraph of a pottery list (title, site, date)."""
        L = POTTERY_LIST_LABELS[lang]
        styH1 = getSampleStyleSheet()['Heading3']
        styH1.fontName = 'Cambria'
        data = self.datestrfdate()
        if lang == 'ar':
            styH1 = ar_style(styH1, name='PotteryListTitleAr')
            if sito is None:
                second = ar_text('%s: %s' % (L['date'], data))
            else:
                second = ar_text('%s: %s،  %s: %s' % (L['site'], '' if sito is None else sito, L['date'], data))
            return Paragraph('<b>%s</b><br/><b>%s</b>' % (ar_text(title), second), styH1)
        if sito is None:
            return Paragraph("<b>%s</b><br/><b>%s: %s</b>" % (title, L['date'], data), styH1)
        return Paragraph("<b>%s</b><br/><b> %s: %s,  %s: %s</b>" % (title, L['site'], _v(sito), L['date'], data),
                         styH1)

    @staticmethod
    def _logo():
        home_DB_path = '{}{}{}'.format(os.environ['PYARCHINIT_HOME'], os.sep, 'pyarchinit_DB_folder')
        logo = Image('{}{}{}'.format(home_DB_path, os.sep, 'logo.jpg'))
        logo.drawHeight = 1.5 * inch * logo.drawHeight / logo.drawWidth
        logo.drawWidth = 1.5 * inch
        logo.hAlign = "LEFT"
        return logo

    def build_index_POTTERY(self, records, divelog_id, lang=None):
        """Pottery index (pottery ID, note, year) in *lang* (default: the
        QGIS language). It referred to attributes it never set and could not
        be built before 15 Dec 2026."""
        lang = _list_lang(lang)
        L = POTTERY_LIST_LABELS[lang]
        lst = [self._logo(), self._list_heading(lang, L['index_title'])]
        table_data1 = []
        for record in records:
            exp_index = POTTERY_index_pdf(record, lang)
            table_data1.append(exp_index.getTable())
        styles = exp_index.makeStyles()
        table_data1_formatted = Table(table_data1, [90, 520, 60], style=styles)
        table_data1_formatted.hAlign = "LEFT"
        lst.append(table_data1_formatted)
        lst.append(Spacer(0,2))
        filename = ('%s%s%s') % (self.PDF_path, os.sep, L['index_file'])
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=(29*cm, 21*cm), showBoundary=0)
            doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USindex, lang))
        return filename

    def _build_index_Foto(self, records, sito, lang, thumbnail):
        lang = _list_lang(lang)
        L = POTTERY_LIST_LABELS[lang]
        row_class = FOTO_index_pdf_sheet_2 if thumbnail else FOTO_index_pdf_sheet
        lst = [self._logo(),
               self._list_heading(lang, L['title_thumb'] if thumbnail else L['title'], sito)]

        table_data = []
        for record in records:
            exp_index = row_class(record, lang)
            table_data.append(exp_index.getTable())

        styles = exp_index.makeStyles()
        if thumbnail:
            # 10 columns: id_number, area, us, sector, anno, description, foto, photo, drawing, thumbnail
            colWidths = [30, 30, 30, 30, 30, 70, 30, 65, 65, 80]
        else:
            # 9 columns: id_number, area, us, sector, anno, description, foto, photo, drawing
            colWidths = [35, 35, 35, 35, 35, 100, 35, 80, 80]

        table_data_formatted = Table(table_data, colWidths, style=styles)
        table_data_formatted.hAlign = "LEFT"

        lst.append(table_data_formatted)
        lst.append(Spacer(0, 2))

        dt = datetime.datetime.now()
        filename = ('%s%s%s_%s_%s_%s_%s_%s_%s%s') % (
            self.PDF_path, os.sep, L['file_thumb'] if thumbnail else L['file'],
            dt.day, dt.month, dt.year, dt.hour, dt.minute, dt.second, ".pdf")
        with open(filename, "wb") as f:
            doc = SimpleDocTemplate(f, pagesize=A4)
            doc.build(lst, canvasmaker=lang_canvas(NumberedCanvas_USsheet, lang))
        return filename

    def build_index_Foto_2(self, records, sito, lang=None):
        """Pottery photo list with thumbnails, in *lang* (default: the QGIS
        language; until 15 Dec 2026 always English)."""
        return self._build_index_Foto(records, sito, lang, True)

    def build_index_Foto(self, records, sito, lang=None):
        """Pottery photo list without thumbnails, in *lang* (default: the
        QGIS language; until 15 Dec 2026 always English)."""
        return self._build_index_Foto(records, sito, lang, False)


def _add_list_builders():
    """build_index_Foto_<lang>, build_index_Foto_2_<lang> and
    build_index_POTTERY_<lang> for pdf_builder (the name without suffix
    follows the QGIS language, i.e. Italian for 'it')."""
    for code in POTTERY_LIST_LABELS:
        for name in ('build_index_Foto', 'build_index_Foto_2', 'build_index_POTTERY'):
            def builder(self, records, sito, _name=name, _code=code):
                return getattr(self, _name)(records, sito, _code)
            builder.__name__ = '%s_%s' % (name, code)
            setattr(generate_POTTERY_pdf, builder.__name__, builder)


_add_list_builders()
